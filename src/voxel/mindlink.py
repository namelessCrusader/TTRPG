"""The voxel mind link: the mind interface (src/mind) choosing for bodies in
the voxel world (docs/sim-mind-design.md 3.5, step M8).

The mind works with TASKS ("take the iron", "strike the defender"); the
voxel world works with per-limb menus, one decision a reaction time. This
file joins them, as src/rooms joins the inn, and keeps control inverted: the
world steps, and at each decision of a body the will layer calls the
policy's hooks (will.py `_decide`).

    VoxelBackend   the world as a Backend of the mind interface (api.py):
                   bind, rule_scores, self_state, percepts, beliefs, start,
                   and the job's life: its step tests and its interrupts
    MindPolicy     the policy a world is given (`w.policy`). Its hooks:
                   prepare   every change of state a decision needs, in order:
                             the running job's step test, an interrupt by
                             news, a question to the mind when the job is
                             over, and the step compiled into `p["intent"]`
                   limbs     the limbs the step needs, and no other: at most
                             one, so a woken decide never stops a walk
                   pick      PURE: it finds the row of the step BY PAYLOAD
                   on_restore  forgets what a restore undid

THE LINK NEEDS THE "onset" ATTENTION LAW (3.5). Under "latch" the first
percept commits a body and it stops deciding until its goal ends; a mind
must be asked again when its job ends, and when news comes.

A JOB is a catalog verb with its roles filled (api.Job). Its program on this
backend (verbs.yaml, `backends: voxel`) is a list of STEPS: the limb to ask,
the menu row to match, and the step test that ends the step. A step asks its
limb once a decide period until the act is carried out. The step test reads
TYPED EVENTS, the body's own since the step was first asked (3.0, ruling 5),
never a flag: "a `takes` event by me". A step whose act has not happened in
PERIODS decide periods fails the job, and the mind is asked again.

MATCHED BY PAYLOAD, NEVER BY LABEL. The words for a place change as a body
moves ("the door to the east", then "the door to the north-east"), so a
step finds its row by what the row is about: the goal cell of a walk, the
cell or the eid of a thing to take, the tag of a swing (will.py `_wants`).
`p["intent"]["want"]` keeps that row on the menu when the cap cuts it.

FALLING DECIDES GO TO THE REFLEX TABLE. A body in the air is asked how to
meet the ground (`_decide_falling`), with no prepare and no job; the reflex
table answers it. Then the second pick of `recall_check` changes nothing,
because `pick` is pure.

A STRIKE IS MADE FROM A STAND-OFF (step M10). The catalog says a strike's
target is in reach of a band the backend measures (`reach: strike_band`).
Here the band is where a swing lands a real blow (`STAND_OFF_M`), and it
depends on how the striker stands. A person out of it is still offered:
the job then starts with an APPROACH step, the legs walking to the spot the
band says (`intent["seek"]`, a `go:seek` row of the legs' menu, motion.py
`_places`), until the target is in the band (`in_reach`).

NEWS COMES WHEN IT HAPPENS, AND IS ANSWERED A REACTION LATER. A blow felt
wakes the body on the tick it lands (`intent["felt"]`, will.py `_attend`),
so the job stops and the mind is asked then; a job started for news the
will layer did not wait on (a row of what the body perceived) asks its
first limb only a reaction time after the news (`not_before`). A harmful
job that starts in view of others is a percept to them: a start percept
(`sees_attack`), as the inn has start records.

A REACTION IN STAGES IS ONE DECISION (will.py `_react`). A surprised body
first flinches (only the eyes are asked: the table answers), and a body
making sense of an alarm is asked again when its pre-movement is over (the
"go"): the link answers the percept once, at the stage in between, and the
legs do not leave before the "go".

THE MOTIVE IS A CHARACTER SHEET (3.5, "Motive in voxel"). Voxel bodies have
no traits; `p["sheet"] = {"harm": {name: weight}, "traits": {...}}` drives
the rule scores (`rule_scores`). Traits are not read yet: how they bias
strike against flee is question Q5, so the score of an average character
is the character's own.

NO GATE HIDES AN OPTION (step M12). `bind` filters only by fact: the doors
it has seen and has a route to, the things in reach, whom it can strike from
here or walk to strike. Whether the body wants any of it is the rule
scores': an act whose drives it does not have now scores NO_REASON, and a
calm man walks out, rarely, by choice. A mind with `MindConfig(menu="two")`
asks a scope first, then an act in it (src/mind/scope.py).

The rows a linked mind's body writes to `w.traces` say `by: "mind"`. They are
the steps of a job, matched by payload, not choices made over that menu, so
a harvest skips them (harvest.py). The mind's own decisions are `Mind.rows`,
and `record.Recorder` keeps their menus for the lab (`MindPolicy(record=True)`).
"""
from __future__ import annotations

import math

import numpy as np

from src.mind import core
from src.mind.api import Belief, Job, JobEvent, Percept, Ref, SelfState
from src.mind.loop import Mind, MindConfig
from src.mind.record import Recorder

from . import aidlaw, digestion as DG, energetics as EN
from .physiology import soreness
from .beliefs import HARM, view, _percept
from .bodyheat import EXERT_TAU_S
from . import exertion as _EX
from .events import _rid
from .materials import BODY, CHEST0, FLESH, TICK_S
from .policy import LIMBS, LINES, ORIENTING, WILL, TablePolicy, sheet

NAME = "voxel"                  # the key of this backend in the verb catalog
# A STEP FAILS when its act has not happened this many decide periods after
# its limb was first asked (3.5).
PERIODS = 3
# THE STAND-OFF BAND: how far apart two bodies stand, centre to centre in
# metres, when a swing started now lands at least half the energy of the
# best blow that swing can land. A swing builds speed through its arc, so
# nearer is a blow with nothing behind it (too close to cut), and further
# is no blow at all. tests/test_mindlink.py calibrates it: it moves where
# the defender of tests/test_wounds.py `_duel` stands, and reads the joules
# of the first blow. Measured at 5 cm, with the duel's iron:
#
#     side, held     0.55 m 15.9 J   0.60 21.3   0.65 27.0   0.70 38.6   0.75 none
#     square, held   0.25 m 17.4 J   0.30 20.7   ...         0.45 38.2   0.50 none
#     side, bare     0.45 m 12.9 J   0.50 19.1   0.55 25.0   0.60 30.4   0.65 none
#     square, bare   0.25 m 12.5 J   0.30 20.9   ...         0.45 30.5   0.50 none
#
# It depends on the STANCE (`_stance`): "square" is the chest along the
# line to the other body, "side" is the shoulders along it with the
# swinging arm's shoulder the nearer one. The arm then comes round in front
# of the chest and reaches 25-30 cm further. With the FAR arm the swing goes
# through the swinger's own body, so that stance has no band. It depends on
# WHAT THE HAND HOLDS (the second key): from the side, a thing in the fist
# reaches 10 cm further than the fist. And the other body's stance moves it
# by a cell: a defender squared up to the swing is met 5 cm nearer from the
# side. A band is where the blow holds for both ways the other can stand.
STAND_OFF_M = {("side", True): (0.60, 0.65), ("square", True): (0.30, 0.45),
               ("side", False): (0.50, 0.55), ("square", False): (0.30, 0.45)}
# SQUARE is a chest within 45 degrees of the line to the other body.
SQUARE_COS = math.sqrt(0.5)
# The rule scores of the verbs whose score is a number (3.5, the table of
# "Motive in voxel"). A drop is not in the table: nothing makes a body want
# to let go of what it holds, so it scores nothing.
SCORE = {"walk_to": 0.1, "wait": 0.2, "drop": 0.0}
# THE WAITING GRAIN (wave 16, E41, reply 16 answer 1b). A body that waits, with nothing to answer, asks its
# mind again after this long, not every second: a waiting body in a quiet room has nothing new to decide, and
# the world is folded across the wait (slowtime.py). News ends the wait at once (`advance`: a percept the wait's
# `interrupt_on` lists, or a need that has crossed the level the catalog feels it at). 300 s is about one turn
# of the inn the carried weights were learned in (lab/world2: 300 turns a day, a turn 288 s); it changes when a
# mind acts, not what the body does.
WAIT_GRAIN_S = 300.0
WAIT_GRAIN_TICKS = max(1, int(round(WAIT_GRAIN_S / TICK_S)))
# AN ACT WITH NO REASON (step M12). Every option is offered, whatever the
# body wants: a way out, a warning, a walk over to strike someone (the
# gates of M8 and M10 that hid them are gone: the engine does not choose for
# the character). What the character wants is in its rule scores. An act
# that serves a drive (catalog `serves`) scores from that drive; when the
# body has none of the drives it serves now, it scores NO_REASON: a calm man
# can still walk out of the door, by choice, rarely. Against a wait (0.2) at
# the rules' T = 0.2 one such option is drawn e^((-1.0 - 0.2) / 0.2) = 1/403
# as often as the wait. A walk out of the door here is a way out: it serves
# safety, as a flight does. (Offered with their old scores, a walk 0.1 or a
# strike 0 against a wait 0.2 was close to a coin: the duel's defender
# walked out, or over to punch the attacker, at about a third of his
# decisions, M8 and M10.)
NO_REASON = -1.0
LEAVE = frozenset({"walk_to", "flee_to"})       # every walk the link offers is to a way out
# The event that says a step's act was carried out, by the tag (or verb) of
# the row the step matches: the swing was swung, the thing taken.
ACT = {"take": "takes", "swing": "swings", "let_go": "releases",
       "say:fire": "says", "go": "goes", "go:seek": "goes",
       # a door is worked, or kicked (mechlaw: the events a mechanism raises
       # with the body as actor). 'jams' is the law's refusal: it is an answer too.
       "operate": ("opens", "closes", "locks", "unlocks", "picks", "forces", "jams"),
       "kick": ("kicks", "jams"),
       # first aid (aidlaw): the act is a 'holds' of the body's own, told apart by its result
       "press": ("holds",), "bind": ("holds",), "tourniquet": ("holds",),
       # a mouthful from a store in reach (stores.py): the act is a 'drinks' or an 'eats' of the
       # body's own, and its result says whether anything moved
       "drink": ("drinks",), "eat": ("eats",)}
# The result of that event when a mouthful moved; any other result ("empty", "far", "out") fails the step.
_SWALLOWED = frozenset({"drank", "ate"})
# the body's own numbers the link hands the mind (Seen.body), from digestion.signals: 0 to 1
BODY_SIGNALS = ("hunger", "thirst")
# w18 mind lane (reply 18 Q2): two more numbers of the body, 0 to 1, for a chooser that reads numbers: "safety" (the body's harm) and "rest" (its
# exertion), in Seen.body beside hunger and thirst. They are NOT in BODY_SIGNALS: the catalog's needs, the felt words, the fold watchpoints
# (watch_levels) and the rules chooser read BODY_SIGNALS only (the rules arm reads hunger and thirst only, as before), so adding them changes no
# score of the rules arm and no fold. THE MAPPING TO THE INN'S SCALE IS FIXED HERE, BEFORE ANY ROOM OUTCOME, and is never tuned on room results
# (PASS_RULE_MVP1_addendum3_DRAFT.txt). The inn is lab/world2/world.py (drives(): safety = max(fear, (10 - hp)/10, ail), rest = fatigue).
#   SAFETY. The body's FELT harm, in the engine's harm units: min(1, max(p["hurt"], soreness) + p["burn"]). p["hurt"] and p["burn"] are the engine's
#   tissue damage (injury.py reads them together against the same two thresholds) and never fall (no healing law yet, T10); SORENESS (E49, reply 19
#   Q4; physiology.soreness) is the acute felt pain of every absorbed blow and fall, even below the bruise threshold that hurt waits for, in the same
#   units (1.0 is BODY["hurt_J"] of absorbed joules), fading by one exponential (tau 3 d (u)) read exactly at the tick. Burn is added as before; the
#   max with hurt keeps the old reading for a body whose soreness has faded below its unhealed hurt. It is matched to the inn's safety by the two
#   events both worlds have: being knocked down (the inn: hp <= 4, safety 0.6; the engine: faint_burn 0.2) and the inn's safety saturating at hp 0,
#   short of death (hp <= -2) -> the engine's death_burn 0.45. So the map is the piecewise line through (0, 0), (faint_burn, 0.6), (death_burn, 1.0),
#   UNCHANGED from w18. (A 130 J kick felt: 0.052 -> safety 0.16, as the inn's one hp of a blow is 0.1.) The inn's FEAR (0.15 a blow, x0.98 a turn) has
#   no voxel body number and is not modelled.
#   REST (REPLACED in w22, N30, reply 20 Q1, PASS_RULE_MVP1_addendum3_2026-12-13.txt). The body's exertion is h["exert_Ms"] (bodyheat.py: the leaky integral
#   of the MET above rest, tau 15 min (u)). The w18 scale (the inn's flight, 0.02 for 576 s of running, 4.6e-6 per MET-second) made a kick move rest by
#   5e-5, invisible under the softmax. The scale is now FELT EFFORT AT A REAL SCALE, from human perceived-exertion data (library card 2026-12-11-mark1-drink-
#   meal-onset S5.1: constant-power cycling, 11 untrained students, peak power 313 W; Zinoubi 2018): the rating (6-20 scale) at minute 10 is 12.2 at 160 W and
#   16.5 at 240 W, and people stop near the ceiling (19-20). Rest is the rating's share of the scale, (RPE - 6) / 14: 0.443 at 160 W, 0.750 at 240 W.
#   The body's own number for the same two efforts: the mechanical power over the engine's muscle efficiency (energetics.ETA 0.22) over 1 MET of a 70 kg
#   body (1.22 W/kg, (u): the students' mass), so 160 W is 8.5 MET (7.5 above rest) and 240 W is 12.8 MET (11.8 above rest); 10 minutes of each gives
#   X = x tau (1 - e^(-600/tau)) MET-seconds of exertion. REST_PER_METS is the one number through the origin that fits the two points (least squares):
#   about 1.4e-4 per MET-second, 31 times the w18 scale, and it reads 0.47 at 160 W and 0.73 at 240 W (the data: 0.44 and 0.75). Steady states follow
#   from the same line: a steady walk reads about 0.3, a steady 8.5 MET about 0.9, and the ceiling 1.0 is the forced stop. The (u) of this scale is the
#   choice of one cycling study and of 70 kg; it is written here BEFORE any run and never tuned on room results. The inn's passive drift and its rest acts
#   (sit, sleep) have no voxel counterpart: a still body reads 0 and its exertion leaks away with tau.
RPE_LO, RPE_HI = 6.0, 20.0
RPE_AT_MIN10 = ((160.0, 12.2), (240.0, 16.5))        # (mechanical watts, rating at minute 10): Zinoubi 2018
_REF_KG = 70.0                                       # (u) the students' mass
_RPE_X = [((w / EN.ETA) / (EN.MET_W_PER_KG * _REF_KG) - 1.0) * EXERT_TAU_S * (1.0 - math.exp(-600.0 / EXERT_TAU_S)) for w, _r in RPE_AT_MIN10]
_RPE_R = [(r - RPE_LO) / (RPE_HI - RPE_LO) for _w, r in RPE_AT_MIN10]
REST_PER_METS = sum(x * r for x, r in zip(_RPE_X, _RPE_R)) / sum(x * x for x in _RPE_X)
# THE INNATE LEAST-EFFORT DEFAULT (w22, N30 (b), reply 20 Q1): every option carries the engine's own estimate of the metabolic joules the act would cost
# above rest (Option.features "effort_J"; `_effort_J` below, from energetics: the gait of a route at the speed the will layer walks or runs it, and the
# mechanical work of the act's stroke over the muscle efficiency), and a learner FEELS that cost before it has learned anything: a score
# (lab/mindL/seam_adapter.effort_score, FORM 2 of addendum 4: concave in the joules in units of STROKE_J, attenuated by the drive) less for it. Waiting and any act
# with no stroke cost 0 J above rest, so stillness is free. It is
# general (the same formula for every option, never a verb's name), innate and carried over (it is not a learned weight, so no childhood is re-run), and
# the same in every arm that reads effort (the rules arm does not read features).
LIFT_H_M = 0.5            # (u) a thing taken is raised about half a metre
STROKE_J = _EX.M_ARM_EFF_KG * EN.GRAV * LIFT_H_M / EN.ETA      # the engine's elemental stroke, 33.443 J: the unit of the learner's felt effort (seam_adapter.EFFORT_J0)
HARM_KNOTS = ((0.0, 0.0), (BODY["faint_burn"], 0.6), (BODY["death_burn"], 1.0))


def body_feels(p, tick):
    """(rest, safety) of a person's body on the inn's scale, 0 to 1 floats (the comment above fixes the mapping), at `tick`. A body with no heat record
    has no exertion: rest 0. Pure: it reads p["heat"]["exert_Ms"], p["hurt"], p["burn"] and p["sore"] and writes nothing."""
    h = p.get("heat") or {}
    rest = min(1.0, max(0.0, REST_PER_METS * float(h.get("exert_Ms", 0.0))))
    harm = min(1.0, max(0.0, max(float(p.get("hurt", 0.0)), soreness(p, tick)) + float(p.get("burn", 0.0))))
    return float(rest), float(np.interp(harm, *zip(*HARM_KNOTS)))
# What an 'operated' step counts as done: this body's own act on a mechanism is
# on the record. 'jams' is not among them: it FAILS the step, with the law's
# word (locked, held, barred, blocked) as the reason.
OPERATED = frozenset({"opens", "closes", "locks", "unlocks", "picks", "forces", "kicks"})
# THE RULE SCORES OF WORKING A DOOR (the person's taste, (u): ordered, not
# measured). A way out that lies through a door the body has not found stuck
# is worth what any way out is (safety). A body that has tried a door and been
# refused scores the replies to that refusal against the other ways it has
# (flee_to another exit scores safety x (1 - danger), up to 1; a wait 0.2):
# the right key first, then a kick, then the picks (which take long). With
# nothing to fear, or no refusal to answer, working a door is NO_REASON.
DOOR_REPLY = {"use_key": 0.9, "kick_in": 0.6, "pick_lock": 0.4}
# THE FIRST-AID VERBS of the catalog, and the order a person tries them in when it has no taste to
# go by ((u), ordered, not measured: direct pressure first, a band when a strap is to hand, the
# tourniquet when it must be: a wound it has pressed and that still bleeds, or an artery cut).
_AID_VERBS = frozenset({"press_wound", "bind_wound", "tourniquet_limb"})
AID_SCORE = {"press_wound": 0.5, "bind_wound": 0.45, "tourniquet_limb": 0.4}
_AIDED = frozenset(aidlaw.AIDED)
AID_TAG = {"press_wound": "press", "bind_wound": "bind", "tourniquet_limb": "tourniquet"}
_STORE_VERBS = frozenset({"drink", "eat"})
_DOOR_VERBS = frozenset({"open", "close_door", "use_key", "pick_lock", "bar_door",
                         "unbar_door", "kick_in"})
# The limbs each stage of a reaction asks (will.py `_decide`): a flinch the
# eyes, the "go" after a pre-movement the legs and hands. While a body still
# makes sense of an alarm ("premove") its legs stay where they are.
PHASE_LIMBS = {"flinch": frozenset({"eyes"}), "go": frozenset({"legs", "hands"}),
               "premove": frozenset(LIMBS) - {"legs"}}
# The INTERRUPT CLASS of a percept of the will layer (catalog
# `interrupts_known`). A percept not named here is news of the class "any".
# An ORIENTING percept (a noise) is never news to a job: it turns the head.
CLASS = {"sees_fire": "fire_seen", "scorched": "fire_seen",
         "hears_alarm": "alarm_heard"}
# The word a reason gives for news found in what a body perceived: being hit
# is being "struck" (the voxel test of the drive safety says so too).
WORD = {"harm_to_me": "struck", "violence_seen": "sees_violence",
        "alarm_heard": "hears_alarm", "fire_seen": "sees_fire"}
# Which news stops a job first, when two come in one decide.
FIRST = ("harm_to_me", "fire_seen", "alarm_heard", "violence_seen", "any")


def catalog():
    """The verb catalog, read once (the one the mind reads)."""
    return core.catalog()


def _refof(d):
    """A Ref-shaped dict of `beliefs.view` as a Ref, or None."""
    return None if d is None else Ref(d["kind"], d["id"], d["name"])


class VoxelBackend:
    """The voxel world as a Backend of the mind interface. `who` is a
    person's pid, as a string. The job a person runs is `p["job"]`, so a
    snapshot copies it with the person (it is plain data, api.Job)."""
    name = NAME

    def __init__(self, w, cat=None):
        self.w = w
        self.cat = cat or catalog()
        self.job_events = []    # each step in the life of each job
        # THE START RECORDS: a harmful job as it starts, and who saw it start
        # (`_seers`): {"t", "id", "who", "target", "verb", "text", "seen"}
        self.starts = []
        self._bound = {}        # who -> (tick, options, {key: payload}) of its last bind
        self._view = None       # (tick, pid, beliefs.View) of the last view
        test = self.cat.drive_test("safety", NAME) or {}
        self._safety = frozenset(test.get("percept_any", ()))
        caps = {c: self.cat.cap_test(c, NAME) for c in ("sharp", "heavy")}
        self._sharp = (caps["sharp"]["edge_gt_m2"], caps["sharp"]["edge_max_m2"])
        self._heavy_g = 1000.0 * caps["heavy"]["mass_min_kg"]
        # what a weapon is for: the drives the verb it is a weapon of serves
        self._armed = self.cat.verbs["strike"].serves

    # ------------------------------------------------------------ people
    def person(self, who):
        return self.w.persons[int(who)]

    def _cells(self, p):
        """The body's cells on the lattice, or None while it is in the air."""
        comp, sl = self.w._person_cells(p)
        if comp is None:
            return None
        cells = np.argwhere(comp)
        cells[:, 0] += sl[0].start
        cells[:, 1] += sl[1].start
        return cells

    def needs_decision(self):
        """(who, reason) for each body that can decide and runs no job. A
        world in motion asks at its own time (MindPolicy.prepare); this is
        the Backend protocol's view of the same fact."""
        return [(str(p["pid"]), self._reason(p.get("job")))
                for p in self.w.persons
                if p["alive"] and p["awake"] and not p["safe"]
                and (p.get("job") is None or p["job"].status != "running")]

    @staticmethod
    def _reason(job):
        """Why a body whose job is over chooses now."""
        if job is None:
            return "idle"
        if job.status == "done":
            return "done"
        return f"failed:{job.reason}" if job.status == "failed" else job.reason

    # ------------------------------------------------------------ what a body knows
    def _seen(self, p):
        """`beliefs.view` of `p`, built once a tick."""
        got = self._view
        if got is None or got[0] != self.w.tick or got[1] != p["pid"]:
            got = self._view = (self.w.tick, p["pid"], view(self.w, p))
        return got[2]

    def fears(self, p):
        """The percepts of the drive safety (its voxel test, `percept_any`)
        that this body has now: what it noticed in the last decide period,
        a blow it felt and still holds in mind ("struck"), and a fire it
        believes is burning."""
        w, m = self.w, self.w.minds[p["pid"]]
        got = set()
        if m.noticed is not None and w.tick - m.noticed[0] <= WILL["decide_every"]:
            got.add(m.noticed[1])
        if any(r.how == "felt" and r.verb in HARM for r in m.perceived):
            got.add("struck")
        if any(k[0] == "alight" and b[0] is not None for k, b in m.bel.items()):
            got.add("sees_fire")
        return got & self._safety

    def _harm(self, p):
        """{name: weight} of the sheet, for the people here, alive and in
        the world."""
        harm = (p.get("sheet") or {}).get("harm") or {}
        here = {q["name"] for q in self.w.persons
                if q is not p and q["alive"] and not q["safe"]}
        return {n: float(v) for n, v in harm.items() if n in here and v > 0}

    def self_state(self, who):
        w, p = self.w, self.person(who)
        holds = (p.get("dragging"),) if p.get("dragging") else ()
        holds += tuple(h[0].name for h in self._holds(p))
        afraid, harm = self.fears(p), self._harm(p)
        need = {n: self._need(p, n) for n in BODY_SIGNALS}
        feels = [word for word, on in (
            ("hurt", p["hurt"] > 0.0), ("short of breath", p["smoke"] > 0.05),
            ("bleeding", any(wd.get("open") for wd in p.get("wounds") or ())),
            ("pressed", any((wd.get("press") or {}).get("F_eff") for wd in p.get("wounds") or ())),
            ("bound", any(wd.get("bind") for wd in p.get("wounds") or ())),
            ("tourniqueted", bool(p.get("tourniquets"))),
            ("afraid", bool(afraid)),
            ("thirsty", need["thirst"] >= self._above("thirst")),
            ("hungry", need["hunger"] >= self._above("hunger"))) if on]
        if harm:
            feels.append("angry at " + " and ".join(sorted(harm)))
        drives = tuple(d for d, on in (("safety", bool(afraid)), ("harm", bool(harm)),
                                       ("thirst", "thirsty" in feels), ("hunger", "hungry" in feels))
                       if on)
        return SelfState(p["name"], holds=holds, feels=tuple(feels),
                         drives=tuple(d for d in self.cat.drives if d in drives))

    def _above(self, drive):
        """The level a need is felt at (the catalog's test of the drive on this backend)."""
        return (self.cat.drive_test(drive, NAME) or {}).get("above", 0.6)

    def percepts(self, who):
        """What the body perceived, in its own words (`beliefs.view`)."""
        out = []
        for x in self._seen(self.person(who))["percepts"]:
            out.append(Percept(x["t"], x["channel"], x["text"], x["source"], x["verb"],
                               _refof(x["actor"]), _refof(x["target"]), x["phase"],
                               x["kind"], x["salience"]))
        # and the starts it saw, in the order things happened
        out += [self._start_percept(s, int(who)) for s in self.starts if int(who) in s["seen"]]
        return tuple(sorted(out, key=lambda x: x.t))

    def _start_percept(self, s, me):
        """A start record as the body `me` saw it: "attacker raised a hand
        against you". A harmful act aimed at me is harm coming (harm_to_me),
        any other one is violence seen (catalog `interrupts_known`)."""
        w = self.w
        a, t = w.persons[s["who"]], w.persons[s["target"]] if s["target"] is not None else None
        names = {r: ("you" if r == "target" and s["target"] == me else n)
                 for r, n in s["roles"].items()}
        text = self.cat.verbs[s["verb"]].told_text(a["name"], names, start=True)
        return Percept(s["t"], "saw", text, s["id"], s["verb"],
                       Ref("person", str(a["pid"]), a["name"]),
                       None if t is None else Ref("person", str(t["pid"]), t["name"]),
                       "start", "harm_to_me" if s["target"] == me else "violence_seen", 1.0)

    def beliefs(self, who):
        """What the body believes (`beliefs.view`: where people and things
        are, who hurt whom, where a fire burns), and three beliefs of the
        link: each way out it has seen, and each place it tried and could
        not get to."""
        w, p = self.w, self.person(who)
        out = []
        for b in self._seen(p)["beliefs"]:
            v = b["value"]
            out.append(Belief(b["kind"], _refof(b["about"]),
                              _refof(v) if isinstance(v, dict) else str(v),
                              b["text"], b["source"], b["how"], b["t"]))
        for xy, name in self._doors(p):
            out.append(Belief("way_out", Ref("place", f"{xy[0]},{xy[1]}", name), "known",
                              f"{name} is a way out", "sight", "looked", 0))
        for xy, t in sorted((p.get("_baulked") or {}).items(), key=lambda kv: kv[1]):
            if w.tick - t >= WILL["baulk_for"]:
                continue                      # forgotten: the menu offers it again
            words = w._where_words(xy, p) or "close by"
            out.append(Belief("unreachable", Ref("place", f"{xy[0]},{xy[1]}", f"the spot {words}"),
                              "baulked", f"you could not get to the spot {words}", "own", "own",
                              int(t)))
        return tuple(out)

    def _doors(self, p):
        """((xy, name), ...): the exits this body has seen, named from where
        it stands, "the door to the east". Two that would be called the same
        are told apart by which is nearer, never in metres."""
        w = self.w
        ax, ay = p["anchor"]
        got = []
        for e in w.exits:
            xy = (int(e[0]), int(e[1]))
            if p["known"][xy]:
                way = w._bearing(xy[0] - ax, xy[1] - ay)
                got.append((max(abs(xy[0] - ax), abs(xy[1] - ay)), xy,
                            "the door " + ("here" if way == "here" else "to the " + way)))
        out, seen = [], {}
        for _, _, n in got:
            seen[n] = seen.get(n, 0) + 1
        nth = {}
        for d, xy, n in sorted(got):
            if seen[n] > 1:
                k = nth[n] = nth.get(n, 0) + 1
                n = n.replace("the door", f"the {_ORDINAL[min(k, len(_ORDINAL)) - 1]} door", 1)
            out.append((xy, n))
        return out

    # ------------------------------------------------------------ options
    def _rows(self, p, cells, limb, seek=None):
        """Every row of one limb's menu, uncut (the will layer's own
        legality sweep). Read-only: the count the sweep leaves behind is
        put back, and so is the intent a `seek` list stands in for (the
        spots to strike from that the legs are asked about, `_places`; and
        only those: not the one a running job asks for)."""
        w = self.w
        had = w.__dict__.get("_offered")
        intent = p.get("intent")
        if seek is not None:
            p["intent"] = dict(intent or {}, seek=seek)
        try:
            rows = w._menu(p, cells, None, limb, {}, cap=10 ** 6)
        finally:
            if seek is not None:
                if intent is None:
                    del p["intent"]
                else:
                    p["intent"] = intent
        if had is not None:
            w._offered = had
        return rows

    def _thing(self, cells=None, body=None):
        """(sharp, heavy) of a thing: its cells on the lattice, or the
        part of a flying body that is not flesh (a held thing mid-swing)."""
        w = self.w
        if cells is not None and len(cells):
            idx = tuple(np.asarray(cells).T)
            edges, grams = w.edge[idx], float(w.smass[idx].sum(dtype=np.float64))
        elif body is not None:
            s = body["mats"] != FLESH
            edges, grams = body["edges"][s], float(body["masses"][s].sum())
        else:
            return False, False
        lo, hi = self._sharp
        return bool(((edges > lo) & (edges <= hi)).any()), grams >= self._heavy_g

    def _holds(self, p):
        """[(Ref, sharp, heavy)] of every thing `p` has in its hands. A body
        has two hands, and the link counts what they hold as a list, so
        nothing here says "the one thing it holds". (The will layer gives a
        body one thing in a hand today, `p["held"]`, and a person it drags,
        which is not a thing; `self_state` lists both.)"""
        w = self.w
        if not p.get("held"):
            return []
        at = w._held_cells(p)
        if not p.get("held"):
            return []                         # (or it was, and it is gone)
        e = w._held_eid(p)
        name = w.name(e, "the " + p["held"]["label"], p)
        body = None
        if at is None:                        # in the air with the arm
            mine = [b for b in w.bodies if b.get("owner") == p["name"]]
            body = next((b for b in mine if b.get("part")), mine[0] if mine else None)
        x, y, z = p["held"]["cell"]
        tid = f"e{e}" if e else f"c{x},{y},{z}"
        return [(Ref("thing", tid, name),) + self._thing(at, body)]

    def _held_by_others(self, p):
        """The things other bodies hold: their eids, and their gripped cells."""
        w, eids, cells = self.w, set(), set()
        for q in w.persons:
            if q is p or not q.get("held"):
                continue
            e = w._held_eid(q)
            if e:
                eids.add(e)
            cells.add(tuple(int(c) for c in q["held"]["cell"]))
        return eids, cells

    # ------------------------------------------------------------ stand-off
    def _stance(self, p, cells, u):
        """How `p` stands to a swing toward the unit xy `u`: "square" (the
        chest along the line), "side" (the shoulders along it, the swinging
        arm's the nearer), or None (the swinging arm is the far one: the
        swing would go through its own body). The arm is the one the hands'
        menu would swing (will.py `_menu`): the one holding something, else
        a free hand."""
        w = self.w
        cx, cy = p.get("chest", CHEST0)
        if abs(cx * u[0] + cy * u[1]) >= SQUARE_COS:
            return "square"
        arm = (p.get("held") or {}).get("arm") or w._hand(p, cells, free=True) \
            or w._hand(p, cells)
        piv = w._pivot_of(p, arm) if arm is not None else None
        if piv is None:
            return None
        lo = cells.min(axis=0)
        sx = float(piv[0] + lo[0]) - float(cells[:, 0].mean())
        sy = float(piv[1] + lo[1]) - float(cells[:, 1].mean())
        return "side" if sx * u[0] + sy * u[1] > 0.0 else None

    def _reach(self, p, cells, q):
        """(the band `p` strikes `q` from now, or None; how far apart they
        stand, centre to centre, in metres; the unit xy from `p` to `q`)."""
        vox_m = 0.1 * self.w.scale
        dx, dy = q["anchor"][0] - p["anchor"][0], q["anchor"][1] - p["anchor"][1]
        n = math.hypot(dx, dy)
        if n < 1e-9:
            return None, 0.0, (1.0, 0.0)
        u = (dx / n, dy / n)
        stance = self._stance(p, cells, u)
        band = None if stance is None else STAND_OFF_M[stance, bool(p.get("held"))]
        return band, n * vox_m, u

    def _seek(self, p, cells, q):
        """The spot to strike `q` from, as the legs are asked for it
        (`intent["seek"]`, motion.py `_places`): who, where they stand, and
        the band to stand in from them, in cells -- the band of the stance
        the body has now. A body that walks free turns to face its way
        (`_square_up`), so it may arrive in another stance: it is asked
        again from there (`compile`). With its far arm toward them it has no
        band: free, it walks to the side band, and turns as it goes; holding
        something, it cannot turn, and has no spot to strike from (None)."""
        band = self._reach(p, cells, q)[0]
        if band is None:
            if p.get("held") or p.get("dragging"):
                return None
            band = STAND_OFF_M["side", False]
        vox_m = 0.1 * self.w.scale
        return {"who": q["name"], "pid": q["pid"],
                "at": [int(q["anchor"][0]), int(q["anchor"][1])],
                "band": [band[0] / vox_m, band[1] / vox_m]}

    def _in_band(self, p, q, cells=None):
        """Is `q` where `p` would strike it from, now: within its band, and
        in line along x or y? A swing comes round in the plane of one axis
        (pose.py `_swing`), beside the body, so a man a cell or two off that
        line is swung past (motion.py `_seek_spot`): the band was measured
        in line."""
        cells = self._cells(p) if cells is None else cells
        if cells is None:
            return False
        dx, dy = abs(q["anchor"][0] - p["anchor"][0]), abs(q["anchor"][1] - p["anchor"][1])
        if min(dx, dy) > 1:
            return False
        band, d, _ = self._reach(p, cells, q)
        return band is not None and band[0] - 1e-9 <= d <= band[1] + 1e-9

    def bind(self, who):
        """Every option of the catalog's voxel verbs for `who` now: a walk
        or a flight to each exit it has seen and has a route to, a take of
        each thing in reach that nobody holds (keyed by eid, or by cell for
        a thing with no name) while it has a free hand, a drop of each thing
        it holds, a strike at each person in the stand-off band, or with a
        route to a spot in it (with what it holds, when that is sharp or
        heavy), a warning shouted when it has the words, and waiting. Only
        facts filter: what it wants is its rule scores' business."""
        w, p = self.w, self.person(who)
        opts, pay = [], {}

        def add(verb, roles, payload, duration=None, held=()):
            o = self.cat.option(NAME, verb, roles, duration=duration)
            if o.key not in pay:
                e = self._effort_J(p, verb, payload, o.duration)
                o = self.cat.option(NAME, verb, roles, duration=duration, features=(("effort_J", round(e, 3)),) + tuple(held))
                opts.append(o)
                pay[o.key] = payload

        cells = self._cells(p)
        if cells is not None:
            vox_m = 0.1 * w.scale
            # EVERY WAY OUT IT HAS SEEN, as a walk and as a flight. Here a
            # walk to a door is not a walk across a room: the body goes out
            # (`safe`) and is gone from the scene. Whether it wants to is
            # its rule score (NO_REASON)
            doors = dict(self._doors(p))
            # WHOM IT COULD STRIKE, and from where: in the band now, or a
            # walk away from it (`_seek`), each walk asked of the legs' menu
            # in the same sweep as the doors
            near, seeks = {}, []
            for q in w.persons:
                if q is p or not q["alive"] or q["safe"]:
                    continue
                if self._in_band(p, q, cells):
                    near[q["pid"]] = None
                    continue
                s = self._seek(p, cells, q)
                if s is not None:
                    seeks.append(s)
            # WHERE IT COULD GET A MOUTHFUL, from a store it knows and cannot yet reach (E40):
            # the same walk-to-a-spot-in-reach the strike's approach uses, one per store
            at_store = {}
            if w.__dict__.get("stores"):
                seeks += self._store_seeks(p, cells)
                at_store = {s["who"]: s["sid"] for s in seeks if "sid" in s}
            legs = self._rows(p, cells, "legs", seek=seeks) if doors or seeks else ()
            whose = {s["who"]: s.get("pid") for s in seeks}
            walks = {}
            for r in legs:
                if r["verb"] != "go":
                    continue
                if r["tag"] == "go:seek":
                    if r["who"] in at_store:
                        walks[at_store[r["who"]]] = r
                    else:
                        near.setdefault(whose[r["who"]], len(r["route"]))
                    continue
                xy = tuple(int(c) for c in r.get("goal") or ())
                if xy not in doors:
                    continue
                place = Ref("place", f"{xy[0]},{xy[1]}", doors[xy])
                for verb, mps in (("walk_to", WILL["walk_mps"]), ("flee_to", WILL["run_mps"])):
                    ticks = max(1, int(math.ceil(len(r["route"]) * vox_m / (mps * TICK_S))))
                    add(verb, {"place": place}, {"goal": xy, "danger": float(r.get("danger", 0.0))},
                        duration=ticks)
            for sid, r in sorted(walks.items()):
                st = w.stores[sid]
                ticks = max(1, int(math.ceil(len(r["route"]) * vox_m / (WILL["walk_mps"] * TICK_S))))
                # WHAT THE PLACE HOLDS, as the inn's room offers it (lab/world2 `_goal`: goal food / goal drink): by the store's own contents, never its name
                held = ((("goal_drink" if st["kind"] == "water" else "goal_food"), 1.0),) if w.store_has(st) else ()
                add("walk_to", {"place": Ref("place", f"s{sid}", st["name"])},
                    {"goal": tuple(int(c) for c in r["goal"]), "danger": 0.0, "store": sid}, duration=ticks, held=held)
            if w.mech_menu and w.__dict__.get("mechs"):
                self._door_options(p, cells, add)
            if w.aid_menu:
                self._aid_options(p, cells, add)
            if w.__dict__.get("stores"):
                self._store_options(p, cells, add)
            holds = self._holds(p)
            # A FREE HAND TAKES (the catalog's `free_hand`), whatever the
            # other one holds; which things it is offered is the hands'
            # menu's business
            if w._hand(p, cells, free=True) is not None:
                eids, gripped = self._held_by_others(p)
                for r in self._rows(p, cells, "hands"):
                    if r["tag"] != "take":
                        continue
                    cell = tuple(int(c) for c in r["what"]["cell"])
                    e = w.entity_at(*cell)
                    at = w._object_at(*cell)
                    if (e and e in eids) or (gripped and gripped & set(map(tuple, at.tolist()))):
                        continue              # in someone's hand: not a thing to take
                    tid = f"e{e}" if e else f"c{cell[0]},{cell[1]},{cell[2]}"
                    sharp, heavy = self._thing(at)
                    add("take", {"target": Ref("thing", tid, r["key"][len("take hold of "):])},
                        {"cell": cell, "eid": e, "weapon": sharp or heavy,
                         "grams": float(w.smass[tuple(np.asarray(at).T)].sum(dtype=np.float64))})
            for h in holds:
                add("drop", {"target": h[0]}, {})
            # what it strikes with: a sharp thing before a heavy one
            weapon = max((h for h in holds if h[1] or h[2]), key=lambda h: (h[1], h[2]),
                         default=None)
            dur = self.cat.verbs["strike"].duration(NAME)
            for q in w.persons:
                if q["pid"] not in near:
                    continue
                roles = {"target": Ref("person", str(q["pid"]), q["name"])}
                if weapon is not None:
                    roles["instrument"] = weapon[0]
                route = near[q["pid"]]
                walk = 0 if route is None else int(math.ceil(
                    route * vox_m / (WILL["walk_mps"] * TICK_S)))
                add("strike", roles, {"pid": q["pid"], "approach": route is not None},
                    duration=dur + walk)
            # and A WARNING, when it has the words. A body that hears one
            # runs (`hears_alarm`); it serves safety, so with nothing to
            # fear it scores NO_REASON
            if (p.get("lines", LINES) or {}).get("fire"):
                add("shout_fire", {}, {})
        add("wait", {}, {}, duration=WAIT_GRAIN_TICKS if self._quiet_room(p) else None)
        self._bound[who] = (w.tick, tuple(opts), pay)
        return tuple(opts)

    def _effort_J(self, p, verb, payload, duration):
        """The engine's own estimate of the metabolic joules, above rest, that an option's act would cost this body (the innate least-effort default,
        see LIFT_H_M's comment). General over the catalog's own program for the verb on this backend, step by step, never by the verb's name:
          a step that walks to a goal (`until: arrived`): the route's seconds (the option's duration less the verb's own, or the whole of a walk) at the
            speed the will layer walks, or runs when the step flees: (MET(v) - 1) x 1.22 W/kg x mass x seconds (energetics.met_of_speed);
          a step that swings (`tag: swing`) or kicks (`tag: kick`): the mechanical joules of the person's own blow (exertion.strike) over the muscle
            efficiency; a step that takes a thing (`match: cell`): lifting its mass LIFT_H_M, over the efficiency;
          every step of the hands or the mouth moves the arm, exertion.M_ARM_EFF_KG (the arm and shoulder that move with a thing) raised LIFT_H_M, over the
            efficiency (33 J: a key, a press, a mouthful), so a mouthful costs a little and a wait, which has no limb step, costs nothing.
        A strike with an approach pays the walk to its target as well."""
        prog = self.cat.program(verb, NAME)
        if not isinstance(prog, list):
            return 0.0
        h = p.get("heat")
        mass = float(h["sheet"]["mass_kg"]) if h else 70.0
        own = self.cat.verbs[verb].duration(NAME)
        own = own if isinstance(own, int) else 0
        total = 0.0
        walked = False
        for step in prog:
            m = step.get("match")
            tag = m.get("tag") if isinstance(m, dict) else None
            if step.get("until") == "arrived":
                v = WILL["run_mps"] if step.get("flee") else WILL["walk_mps"]
                total += (EN.met_of_speed(v) - 1.0) * EN.MET_W_PER_KG * mass * max(duration - own, 0) * TICK_S
                walked = True
            elif step.get("limb") in ("hands", "mouth"):
                total += STROKE_J
            if tag in ("swing", "kick"):
                kind = "kick" if tag == "kick" else "punch"
                total += _EX.strike(p, kind)["E_J"] / EN.ETA
            if m == "cell":
                total += payload.get("grams", 0.0) / 1000.0 * EN.GRAV * LIFT_H_M / EN.ETA
        if payload.get("approach") and not walked:
            total += (EN.met_of_speed(WILL["walk_mps"]) - 1.0) * EN.MET_W_PER_KG * mass * max(duration - own, 0) * TICK_S
        return float(total)

    def _door_options(self, p, cells, add):
        """An option for each mechanism the body can work: those in reach, by
        the rows its hands and legs would be offered (`mech_affords`: the same
        rows whether the door gives or not), and each closed door it has seen
        and could walk to (the `go:door` rows of the legs' menu), with the
        walk first. Only facts filter; what it wants is its rule scores."""
        w = self.w
        near = {mid: rec for _d, mid, rec in w.mech_near(p)}
        names = w.mech_names(p, [m for m, r in w.mechs.items()
                                 if (lc := w._cells_of(r["leaf"])) is not None
                                 and p["known"][lc[:, 0], lc[:, 1]].any()])
        verbs = {"open": "open", "close": "close_door", "key": "use_key",
                 "pick:light": "pick_lock", "kick": "kick_in"}
        legs = self._rows(p, cells, "legs")       # (also writes what lies beyond each door)
        db = p.get("_door_beyond") or {}
        db = db["by"] if db.get("t") == w.tick else {}
        for r in w.mech_affords(p):
            if r["verb"] == "shoulder" or r["mid"] not in names:
                continue
            op = r["op"]
            if op == "bar":
                verb = "unbar_door" if w.bar_seated(w.mechs[r["mid"]]) else "bar_door"
            else:
                verb = verbs.get(op)
            if verb is None:
                continue
            rec = w.mechs[r["mid"]]
            ref = Ref("thing", f"e{rec['leaf']}", names[r["mid"]])
            add(verb, {"target": ref}, {"mid": r["mid"], "op": op, "near": True,
                                        "goal": None,
                                        "beyond": tuple(b[0] for b in db.get(r["mid"], ())),
                                        "beyond_tags": tuple(b[1] for b in db.get(r["mid"], ()))},
                duration=self.cat.verbs[verb].duration(NAME))
        for r in legs:
            if r["tag"] != "go:door" or r["door"] in near or r["door"] not in names:
                continue
            rec = w.mechs[r["door"]]
            ref = Ref("thing", f"e{rec['leaf']}", names[r["door"]])
            pay = {"mid": r["door"], "op": "open", "near": False,
                   "goal": tuple(r["goal"]), "beyond": tuple(r["beyond"]),
                   "beyond_tags": tuple(r.get("beyond_tags", ()))}
            add("open", {"target": ref}, pay,
                duration=r["cost_ticks"] + self.cat.verbs["open"].duration(NAME))
            add("kick_in", {"target": ref}, dict(pay, op="kick"),
                duration=r["cost_ticks"] + self.cat.verbs["kick_in"].duration(NAME))

    def _aid_options(self, p, cells, add):
        """An option for each first-aid act the body's hands could do now, by the rows its
        hands would be offered (`aidlaw.rows`: the same rows whether the act would help or
        not): per person and verb the bone that bleeds most. Only facts filter; what it wants
        is its rule scores."""
        w = self.w
        best = {}
        for r in aidlaw.rows(w, p, cells):
            verb = {v: k for k, v in AID_TAG.items()}[r["tag"]]
            wt = aidlaw._flow_weight(w.persons[r["pid"]]["wounds"][r["wi"]])
            k = (r["pid"], verb)
            if k not in best or wt > best[k][0]:
                best[k] = (wt, r)
        for (pid, verb), (_wt, r) in sorted(best.items()):
            q = w.persons[pid]
            ref = Ref("person", str(pid), "yourself" if q is p else q["name"])
            add(verb, {"target": ref}, {"aid": {"pid": pid, "bone": r["bone"]}, "near": True,
                                        "goal": None},
                duration=self.cat.verbs[verb].duration(NAME))

    def _store_seeks(self, p, cells):
        """The spots to stand at to reach each store the body knows of and has not in reach: who
        (the store), where it is, and the band to stand in from it, centre to centre in cells (the
        arm's reach plus the body's own half-width, less a cell). Only facts filter (a store with
        nothing to take is not worth the walk; one in reach is drunk from, not walked to); what
        it wants is its rule scores."""
        w = self.w
        vox_m = 0.1 * w.scale
        R = max(int(round(w._reach_of(p) / max(vox_m, 1e-9))), 1)
        half = min(float(np.ptp(cells[:, 0])), float(np.ptp(cells[:, 1]))) / 2.0 + 0.5
        hi = max(int(math.floor(R + half)) - 1, 1)
        out = []
        for sid, st in sorted(w.stores.items()):
            x, y, _z = st["cell"]
            if not w.store_has(st) or not p["known"][x, y] or w._store_reach(p, st, cells):
                continue
            out.append({"who": f"s{sid}:{st['name']}", "sid": sid, "at": [x, y], "around": True,
                        "band": [max(1, hi - 2), hi]})
        return out

    def _store_options(self, p, cells, add):
        """A drink or a helping for each store in reach that has something to take, by the rows
        the mouth would be offered (`stores.store_rows`: the same rows whether the body is
        thirsty or not). Only facts filter; what it wants is its rule scores."""
        w = self.w
        for r in w.store_rows(p, cells):
            s = w.stores[r["sid"]]
            add(r["verb"], {"target": Ref("thing", f"s{r['sid']}", s["name"])},
                {"store": r["sid"], "near": True, "goal": None},
                duration=self.cat.verbs[r["verb"]].duration(NAME))

    def _need(self, p, name):
        """The body's own number for a need (0 to 1), or 0.0 for a body with no heat record."""
        h = p.get("heat")
        return 0.0 if h is None else float(DG.signals(h["stores"])[name])

    def _quiet_room(self, p):
        """Is the room quiet for `p`: every other body that is alive and awake is itself waiting (a running job of
        the null act)? Only then does a wait last WAIT_GRAIN_S; with anyone about who is doing something, a wait is
        the catalog's second (the duel's defender asks again as it always did)."""
        null = self.cat.null_act.id
        for q in self.w.persons:
            if q is p or not q["alive"] or q["safe"] or not q["awake"] or q.get("asleep"):
                continue
            j = q.get("job")
            if j is None or j.status != "running" or j.option.verb != null:
                return False
        return True

    def watch_levels(self, who=None):
        """{need: level} the catalog feels each of the body's needs at: the watchpoints a folded wait must
        not cross (slowtwins.NeedWatch)."""
        return {n: self._above(n) for n in BODY_SIGNALS}

    def _felt_needs(self, p):
        """The needs that are above their feeling level now (a sorted tuple of names)."""
        return tuple(n for n in BODY_SIGNALS if self._need(p, n) >= self._above(n))

    def body(self, who):
        """The body's own measures for a chooser that reads numbers (Seen.body, seam.py): the
        continuous 0 to 1 hunger and thirst of digestion.signals, plus its "rest" (exertion) and
        "safety" (harm) on the inn's scale (BODY_SIGNALS' comment), as (name, number) pairs sorted
        by name. A body with no heat record has none."""
        p = self.person(who)
        if p.get("heat") is None:
            return ()
        sig = DG.signals(p["heat"]["stores"])
        pairs = [(n, float(sig[n])) for n in BODY_SIGNALS]
        pairs += list(zip(("rest", "safety"), body_feels(p, self.w.tick)))
        return tuple(sorted(pairs))

    def _payload(self, who, option):
        when, _, pay = self._bound.get(who, (None, (), {}))
        if when != self.w.tick or option.key not in pay:
            raise ValueError(f"{option.text!r} is not an option of {who} now (bind again)")
        return pay[option.key]

    def rule_scores(self, who, options):
        """(prior, prior_avg, habit) of each option, from the sheet (3.5):

            strike X   harm[X] x (1.5 armed, else 0.5)
            take       0.8 x the drive the thing serves (a weapon serves
                       what a strike serves: harm and safety)
            flee       safety x (1 - the danger of the route)
            shout      safety, when others can hear
            walk 0.1, wait 0.2, drop 0

        safety is 1 while the body has a percept of the drive (`fears`),
        else 0. An act whose drives the body does not have now scores
        NO_REASON: a strike at X with no harm meant to X and nothing to
        fear, and a walk out, a flight or a warning with nothing to fear.
        Traits are not read (Q5), so prior_avg is prior. Habit is 0."""
        w, p = self.w, self.person(who)
        harm = (p.get("sheet") or {}).get("harm") or {}
        safety = 1.0 if self.fears(p) else 0.0
        drive = {"harm": max((float(v) for v in harm.values()), default=0.0), "safety": safety}
        heard = None
        out = []
        for o in options:
            v, pay = o.verb, self._payload(who, o)
            if v == "strike":
                want = float(harm.get(o.role("target").name, 0.0))
                s = want * (1.5 if o.role("instrument") else 0.5) if want > 0 or safety else NO_REASON
            elif v == "walk_to" and "store" in pay:
                s = self._need_score(p, "drink" if w.stores[pay["store"]]["kind"] == "water" else "eat")
            elif v in LEAVE and not safety:
                s = NO_REASON
            elif v == "shout_fire" and not safety:
                s = NO_REASON
            elif v in _DOOR_VERBS:
                s = self._door_score(p, v, pay, safety)
            elif v in _AID_VERBS:
                s = self._aid_score(p, v, pay)
            elif v in _STORE_VERBS:
                s = self._need_score(p, v)
            elif v == "take":
                s = 0.8 * max((drive.get(d, 0.0) for d in self._armed), default=0.0) \
                    if pay["weapon"] else 0.0
            elif v == "flee_to":
                s = safety * (1.0 - pay["danger"])
            elif v == "shout_fire":
                if heard is None:
                    eye = p.get("_eye", (*p["anchor"], 0.0))
                    heard = any(q is not p and q["alive"] and q["awake"]
                                and w._hears(eye, q.get("_eye", (*q["anchor"], eye[2])))
                                for q in w.persons)
                s = safety if heard else 0.0
            else:
                s = SCORE[v]
            out.append(s)
        prior = tuple(out)
        return prior, prior, (0.0,) * len(prior)

    def _need_score(self, p, verb):
        """The score of a mouthful: the body's own need it serves (thirst for a drink, hunger for
        a meal), when that is above the catalog's threshold for the drive on this backend; else
        NO_REASON (a body that is not hungry can still eat, by choice, rarely)."""
        drive = self.cat.verbs[verb].serves[0]
        above = (self.cat.drive_test(drive, NAME) or {}).get("above", 0.6)
        x = self._need(p, drive)
        return x if x >= above else NO_REASON

    def _aid_score(self, p, verb, pay):
        """The score of a first-aid act (AID_SCORE): a wound that still bleeds is a reason to
        tend it, and nothing else is. A tourniquet is worth more to a body that has already
        pressed that wound and seen it go on bleeding. A person that is not bleeding any more
        (every cut sealed, nothing open) is NO_REASON."""
        w = self.w
        q = w.persons[pay["aid"]["pid"]]
        hits = [x for x in q.get("wounds") or () if x.get("bone") == pay["aid"]["bone"]]
        if not any(x.get("open") or any(not c.get("sealed") for c in x.get("cuts") or ())
                   for x in hits):
            return NO_REASON
        if verb == "tourniquet_limb" and any((x.get("press") or {}).get("F_eff") for x in hits):
            return 0.6
        return AID_SCORE[verb]

    def _door_score(self, p, verb, pay, safety):
        """The score of working a door. See DOOR_REPLY. The refusal a body is
        answering is its OWN memory of the door (`_door_memory`), never the
        door's state."""
        w = self.w
        rec = w.mechs[pay["mid"]]
        refused = bool(w._door_memory(p["pid"], rec))
        if not safety:
            return NO_REASON
        if verb == "open":
            # a way out that goes through a door it has not found stuck
            return safety if (not refused and any(
                t == "go:exit" for t in pay.get("beyond_tags", ()))) else NO_REASON
        if verb in DOOR_REPLY and refused:
            return DOOR_REPLY[verb] * safety
        return NO_REASON

    # ------------------------------------------------------------ a job
    def start(self, who, option, why, menu=None, probs=None, probs_avg=None):
        """Start `option` as `who`'s job. It is checked again against the
        world as it is now: an option of a bind made in another tick is
        bound again. The program of the verb becomes the job's steps; a
        strike at someone out of the band starts with the walk to it."""
        w, p = self.w, self.person(who)
        if self._bound.get(who, (None,))[0] != w.tick:
            self.bind(who)
        pay = self._payload(who, option)
        if menu is not None and option not in menu.options:
            raise ValueError(f"{option.text!r} is not on the menu its chooser saw")
        dur = option.duration
        prog = list(self.cat.program(option.verb, NAME))
        if pay.get("near") and prog and prog[0].get("match") == "goal":
            prog = prog[1:]           # a door in reach needs no walk to it
        steps = [self._store_approach(pay["store"]) if "store" in pay and option.verb == "walk_to"
                 else self._step(p, option, pay, st, dur) for st in prog]
        if pay.get("approach"):
            steps.insert(0, self._approach(w.persons[pay["pid"]]))
        state = {"steps": steps, "i": 0, "checked": w.tick, "starts": len(self.starts),
                 "known": [self._noticed(p)] if self._noticed(p) else [],
                 "needs": self._felt_needs(p)}
        # AN ANSWER TAKES A REACTION TIME (rows P12-P16), counted from the
        # news. The will layer waits it out for its own percepts (`_react`);
        # news it did not wait on -- a blow felt, a start seen -- stopped the
        # last job on the tick it came, so the limbs wait here
        last = p.get("job")
        news_at = None if last is None or last.status != "stopped" or last.ended != w.tick \
            else last.state.get("news_at")
        if news_at is not None:
            due = news_at + w._ticks(sheet(p, "ready_s" if w._primed(p) else "surprise_s"))
            # (the answer to news it was already answering is not put off:
            # a second blow does not restart the reaction to the first)
            was = last.state.get("not_before")
            if was is not None and was > w.tick:
                due = min(due, was)
            if due > w.tick:
                state["not_before"] = due
        job = Job(why.decision, who, option, w.tick, why, state=state)
        p["job"] = job
        verb = self.cat.verbs[option.verb]
        said = ""
        if "loud" in verb.flags or "violent" in verb.flags:
            said = verb.told_text(p["name"], {r: ref.name for r, ref in option.roles}, start=True)
        self.job_events.append(JobEvent(w.tick, who, job.id, option.verb, "start", said, why.reason))
        # A HARMFUL ACT IS SEEN TO START: a raised arm, a step in. Whoever
        # has the actor in view now holds it as a start percept
        # (`sees_attack`), as the inn keeps start records
        if "harmful" in verb.flags:
            t = option.role("target")
            seen = frozenset(self._seers(p))
            self.starts.append({"t": w.tick, "id": f"start:{job.id}", "who": p["pid"],
                                "target": int(t.id) if t is not None and t.kind == "person"
                                else None, "verb": option.verb,
                                "roles": {r: ref.name for r, ref in option.roles},
                                "seen": seen})
            # and it is news to them now, not when their own jobs next look
            for q in w.persons:
                if q["pid"] in seen and q.get("intent") is not None:
                    q["intent"]["wake_at"] = min(q["intent"].get("wake_at", w.tick), w.tick)
        return job

    def _seers(self, p):
        """The pids of the bodies that have `p` in view now: awake, within
        sight (`see_m`), `p`'s head in their field of view, and a clear line
        from head to head (the will layer's own test of who sees whom,
        `_runners`)."""
        w = self.w
        eye = p.get("_eye")
        if eye is None:
            return ()
        far = WILL["see_m"] / max(0.1 * w.scale, 1e-9)
        cand = [q for q in w.persons
                if q is not p and q["alive"] and q["awake"] and not q["safe"]
                and not q.get("asleep") and q.get("_eye") is not None
                and math.hypot(q["_eye"][0] - eye[0], q["_eye"][1] - eye[1]) <= far
                and w._in_cone(q.get("gaze") or q.get("facing", (1.0, 0.0)), q["_eye"], eye)]
        if not cand:
            return ()
        ok = w.rays([q["_eye"] for q in cand], [eye] * len(cand),
                    skip=[(q["pid"], p["pid"]) for q in cand])
        return tuple(q["pid"] for q, seen in zip(cand, ok) if seen)

    def _approach(self, q):
        """The step that walks to the stand-off band of `q` (`in_reach`):
        the legs asked for the spot to strike from (`go:seek`), matched by
        whom it is about."""
        return {"limb": "legs", "until": "in_reach", "want": {"tag": "go:seek", "who": q["name"]},
                "take": None, "act": ACT["go:seek"], "aim": q["pid"], "flee": False,
                "dur": None, "ends": None, "asked": None, "last": None, "from": None,
                "acted": False}

    def _store_approach(self, sid):
        """The step that walks to where a store is in reach (`in_store_reach`): the legs asked for the
        spot to stand at (`go:seek`, from `_store_seeks`), matched by which store it is for."""
        return {"limb": "legs", "until": "in_store_reach", "want": {"tag": "go:seek", "who": f"s{sid}:{self.w.stores[sid]['name']}"},
                "take": None, "act": ACT["go:seek"], "aim": None, "store": sid, "flee": False,
                "dur": None, "ends": None, "asked": None, "last": None, "from": None,
                "acted": False}

    def _step(self, p, option, pay, st, dur):
        """One step of a program, as plain data the job keeps."""
        m, limb = st.get("match"), st["limb"]
        if m is not None and m not in ("goal", "cell") and not isinstance(m, dict):
            raise ValueError(f"voxel steps match no {m!r} yet")
        if st["until"] not in ("arrived", "took", "swung", "said", "wake", "operated", "aided", "consumed"):
            raise ValueError(f"voxel has no step test {st['until']!r} yet")
        want = take = None
        if m == "goal":
            want = {"verb": "go", "goal": pay["goal"]}
        elif m == "cell":
            take = pay["eid"] or pay["cell"]
            want = {"tag": "take", "eid": pay["eid"]} if pay["eid"] else \
                {"tag": "take", "cell": pay["cell"]}
        elif m is not None and "aid" in pay:
            # a first-aid row, matched by whom it is for and which bone (aidlaw row fields)
            want = {"tag": m["tag"], "pid": pay["aid"]["pid"], "bone": pay["aid"]["bone"]}
        elif m is not None and "store" in pay:
            # a mouth row, matched by which store it is about (stores.store_rows row fields)
            want = {"tag": m["tag"], "sid": pay["store"]}
        elif m is not None and "mid" in pay:
            # a mechanism row, matched by what it is about (mechlaw row fields)
            want = {"tag": m["tag"], "mid": pay["mid"], "op": pay["op"]}
        elif m is not None:
            want = m["tag"]
        aim = option.role(st["aim"]) if st.get("aim") else None
        return {"limb": limb, "until": st["until"], "want": want, "take": take,
                "act": None if limb is None else ACT[want if isinstance(want, str)
                                                     else want.get("tag", want.get("verb"))],
                "aim": None if aim is None else int(aim.id), "flee": bool(st.get("flee")),
                "dur": dur, "ends": None if limb is not None else self.w.tick + self._wake_after(option, dur),
                "asked": None, "last": None, "from": None, "acted": False}

    def _wake_after(self, option, dur):
        """How long a timed step lasts. A QUIET WAIT (the option the bind made with WAIT_GRAIN_TICKS) ends on
        the next tick of the shared grid, ((tick // G) + 1) * G, so the bodies of a quiet room wake together
        (wave 16, reply 17 fold cut a): the wake times no longer stagger by job phase, and the folded stretch
        between two wakes is a whole number of probe periods (G is a multiple of the probe period). It moves
        a mind's wake by under one grain; the laws are untouched. Only the quiet wait: every other duration
        is the verb's own."""
        if dur == WAIT_GRAIN_TICKS and option.verb == self.cat.null_act.id:
            return (self.w.tick // WAIT_GRAIN_TICKS + 1) * WAIT_GRAIN_TICKS - self.w.tick
        return dur

    def _noticed(self, p):
        """The will layer's percept of this tick and where it came from, as
        a key a job can remember, or None."""
        n = self.w.minds[p["pid"]].noticed
        if n is None or n[0] != self.w.tick or n[1] in ORIENTING:
            return None
        return [n[1], str(_rid(n[2]))]

    def _end(self, p, job, status, reason=""):
        w = self.w
        job.status, job.ended, job.reason = status, w.tick, reason
        text = ""
        if status == "done":
            text = self.cat.verbs[job.option.verb].told_text(
                p["name"], {r: ref.name for r, ref in job.option.roles})
        self.job_events.append(JobEvent(w.tick, job.who, job.id, job.option.verb, status, text,
                                        reason))

    def advance(self, p, percept, phase=None):
        """The running job's step test, then news that stops it. Returns why
        the body must choose now, or None while the job runs on."""
        job = p.get("job")
        if job is None:
            return "idle"
        if job.status == "running":
            self._test(p, job)
        if job.status == "running":
            news = self._news(p, job, percept, phase)
            if news is not None:
                self._end(p, job, "stopped", f"interrupt:{news}")
            elif self.cat.verbs[job.option.verb].null_act and \
                    any(n not in job.state["needs"] for n in self._felt_needs(p)):
                # A WAIT ENDS WHEN A NEED IS FELT that was not when it began (the waiting grain is long)
                self._end(p, job, "stopped", "interrupt:need")
        return None if job.status == "running" else self._reason(job)

    def _test(self, p, job):
        """Run the step tests of the running job, from its current step on."""
        w, st = self.w, job.state
        while job.status == "running":
            step = st["steps"][st["i"]]
            done, failed = self._done(p, step)
            if failed:
                self._end(p, job, "failed", failed)
                return
            if not done:
                if step["limb"] is not None and not step["acted"] and step["asked"] is not None \
                        and w.tick - step["asked"] >= PERIODS * WILL["decide_every"]:
                    self._end(p, job, "failed", f"no {step['until']} after asking")
                elif step["limb"] is not None and not step["acted"] and step["asked"] is None \
                        and step.get("refused") is not None \
                        and w.tick - step["refused"] >= PERIODS * WILL["decide_every"]:
                    # N29: refused for the whole window and never asked
                    self._end(p, job, "failed", f"no {step['until']} after asking")
                return
            st["i"] += 1
            if st["i"] >= len(st["steps"]):
                self._end(p, job, "done")

    def _pushing(self, me):
        """Is this body's push on a mechanism going on now (a swing takes
        longer than a decide period, and its 'opens' comes at the end)?"""
        tabs = self.w.__dict__.get("mechs")
        return bool(tabs) and any(q.get("pid") == me for rec in tabs.values()
                                  for q in rec["pushes"])

    def _done(self, p, step):
        """(done, why it failed or ""): the step test, read off the body's own
        events since its limb was first asked."""
        w, me = self.w, p["pid"]
        until = step["until"]
        if until == "in_reach":
            # IN REACH is a fact about two bodies, not an act: done the
            # moment the other is in the band and the legs are still,
            # however that came about
            q = w.persons[step["aim"]]
            if not q["alive"] or q["safe"]:
                return False, "gone"
            if p.get("goal") is None and self._in_band(p, q):
                return True, ""
            if step["from"] is None:
                return False, ""
            mine = [ev for ev in w.events.since(step["from"]) if ev.actor == me]
            step["acted"] = step["acted"] or any(ev.verb == step["act"] for ev in mine)
            return False, "gave up" if any(ev.verb == "gives_up" for ev in mine) else ""
        if until == "in_store_reach":
            # like IN REACH of a person: done the moment a mouthful is in reach and the legs are still
            st = w.stores[step["store"]]
            cells = self._cells(p)
            if cells is not None and p.get("goal") is None and w._store_reach(p, st, cells):
                return True, ""
            if not w.store_has(st):
                return False, "gone"
            if step["from"] is None:
                return False, ""
            mine = [ev for ev in w.events.since(step["from"]) if ev.actor == me]
            step["acted"] = step["acted"] or any(ev.verb == step["act"] for ev in mine)
            return False, "gave up" if any(ev.verb == "gives_up" for ev in mine) else ""
        if step["limb"] is not None:
            if step["from"] is None:
                return False, ""
            mine = [ev for ev in w.events.since(step["from"]) if ev.actor == me]
            if not step["acted"]:
                act = step["act"]
                act = act if isinstance(act, (tuple, list)) else (act,)
                step["acted"] = any(ev.verb in act for ev in mine) or (
                    until == "operated" and self._pushing(me))
            if not step["acted"]:
                return False, ""
        else:
            mine = ()
        if until == "operated":
            for ev in mine:
                if ev.verb == "jams":
                    return False, str(ev.result or "jammed")
            return any(ev.verb in OPERATED for ev in mine), ""
        if until == "consumed":
            for ev in mine:
                if ev.verb in ("drinks", "eats"):
                    return (True, "") if ev.result in _SWALLOWED else (False, f"nothing to take ({ev.result})")
            return False, ""
        if until == "aided":
            return any(ev.verb == "holds" and ev.result in _AIDED for ev in mine), ""
        if until == "wake":
            return w.tick >= step["ends"], ""
        if until == "took":
            return any(ev.verb == "takes" for ev in mine), ""
        if until == "swung":
            return any(ev.verb == "swings" and ev.result in ("swung", "thrown")
                       for ev in mine), ""
        if until == "said":
            return any(ev.verb == "says" for ev in mine), ""
        # arrived: at a door the body is out (`arrives`); at another place the
        # goal is put down with no event, so the walk is over when the goal is
        # gone and the legs did not give up on it
        if any(ev.verb == "gives_up" for ev in mine):
            return False, "gave up"
        return (any(ev.verb == "arrives" for ev in mine) or p.get("goal") is None), ""

    def _news(self, p, job, percept, phase=None):
        """The word of the first news that stops the job, or None. News is
        what the job has not met: a salient percept row (a blow felt, a fire
        or violence seen, an alarm heard) perceived since the job was last
        looked at, a harmful start seen since then (`sees_attack`), and a
        percept of the will layer whose source the job did not start with.
        A noise is not news to a job (ORIENTING), nor the percept of the
        "go" after a pre-movement: it was answered when the pre-movement
        began. A verb stops only for the classes its `interrupt_on` lists
        ("any": every one), and not at all once it is committed
        (`commit_after`). The tick of news found in a row is kept
        (`news_at`): the next job answers it a reaction time after it."""
        w, st, me = self.w, job.state, p["pid"]
        verb = self.cat.verbs[job.option.verb]
        on = set(verb.interrupt_on)
        if verb.commit_after is not None and isinstance(job.option.duration, int) \
                and w.tick - job.started >= verb.commit_after * job.option.duration:
            on = set()
        found = {}
        for r in w.minds[me].perceived:
            if r.tick <= st["checked"]:
                continue
            kind = _percept(w, r, p)["kind"]
            if kind:
                found.setdefault(kind, (WORD[kind], r.tick))
        # by index, not by tick: a start made later in this same tick, by a
        # body the will layer asked after this one, is still to come
        for s in self.starts[st.get("starts", 0):]:
            if me in s["seen"]:
                found.setdefault("harm_to_me" if s["target"] == me else "violence_seen",
                                 ("sees_attack", s["t"]))
        st["checked"], st["starts"] = w.tick, len(self.starts)
        key = self._noticed(p)
        if key is not None and key not in st["known"]:
            st["known"].append(key)
            if phase != "go":
                found.setdefault(CLASS.get(percept, "any"), (percept, None))
        for cls in FIRST:
            if cls in found and (cls in on or "any" in on):
                word, st["news_at"] = found[cls]
                return word
        return None

    def compile(self, p, percept, phase=None):
        """The job's current step, as the will layer reads it: `p["intent"]`
        (the row to keep, the thing to take, where to aim, the spot to
        strike from, whether it runs from something, when to be woken, and
        that a blow wakes it) and the limbs to ask now, at most one. A step
        asks its limb once a decide period until its act is done. A decide
        about a noise asks only the eyes, a "go" only the legs and hands,
        and a pre-movement never the legs: a step whose limb is not asked
        waits for the next decide. An approach asks the legs again when
        they stop short of the band, and stops them in it."""
        w, tick = self.w, self.w.tick
        intent, ask = {}, set()
        allowed = PHASE_LIMBS.get(phase, frozenset(LIMBS))
        if percept in ORIENTING:
            allowed = frozenset({"eyes"})
        job = p.get("job")
        if job is not None and job.status == "running":
            st = job.state["steps"][job.state["i"]]
            # A BLOW IS NEWS ON THE TICK IT LANDS (will.py `_attend`)
            intent["felt"] = True
            if any(s["flee"] for s in job.state["steps"]):
                intent["flee"] = True
            if st["limb"] is None:
                intent["wake_at"] = st["ends"]
            else:
                want = st["want"]
                due = st["last"] is None or tick - st["last"] >= WILL["decide_every"]
                if st["until"] in ("in_reach", "in_store_reach"):
                    if st["until"] == "in_reach":
                        q = w.persons[st["aim"]]
                        there = self._in_band(p, q)
                        s = None if there else self._seek(p, self._cells(p), q)
                    else:
                        cells = self._cells(p)
                        there = cells is not None and w._store_reach(p, w.stores[st["store"]], cells)
                        s = None if there or cells is None else next(
                            (x for x in self._store_seeks(p, cells) if x["sid"] == st["store"]), None)
                    if there:
                        want = "stay"                 # in it: the legs stop
                    elif s is not None:
                        intent["seek"] = [s]
                    # asked first, and again only when the legs are still
                    # short of it, or still going in it
                    due = due and (st["asked"] is None or (p.get("goal") is None) != there)
                else:
                    due = due and not st["acted"]
                intent["want"] = {st["limb"]: want}
                if st["take"] is not None:
                    intent["take"] = st["take"]
                if st["aim"] is not None:
                    q = w.persons[st["aim"]]
                    dx, dy = q["anchor"][0] - p["anchor"][0], q["anchor"][1] - p["anchor"][1]
                    n = math.hypot(dx, dy)
                    if n > 0:
                        intent["aim"] = (dx / n, dy / n)
                wait = job.state.get("not_before")
                if due and wait is not None and tick < wait:
                    intent["wake_at"] = wait          # still taking it in
                elif due and st["limb"] not in allowed:
                    if not (phase == "premove" and st["limb"] == "legs"):
                        intent["wake_at"] = tick + 1  # (the "go" asks the legs)
                        # N29: a step whose limb is refused with no ask made
                        # gives up after the same window an asked step has
                        # (`_test`), whatever the limb
                        st.setdefault("refused", tick)
                elif due:
                    st.pop("refused", None)
                    ask.add(st["limb"])
                    st["last"] = tick
                    if st["asked"] is None or st["until"] in ("in_reach", "in_store_reach"):
                        st["asked"], st["from"] = tick, w.events.next_id - 1
                        st["acted"] = False
                        if st["until"] == "wake":
                            st["ends"] = tick + st["dur"]
                # A WALKING BODY DECIDES ONLY ON NEWS, and the step test is
                # not news: so the job is looked at again a decide period
                # on, whatever the body is doing
                intent.setdefault("wake_at", tick + WILL["decide_every"])
        p["intent"] = intent
        return ask


_ORDINAL = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth")


class MindPolicy:
    """A world's policy that is the mind interface (see the top of this
    file). `mind` is a src.mind loop.Mind (reactive mode with the Rules
    chooser by default: 0 model calls). With `record`, the backend is a
    record.Recorder, and `backend.cases(mind.rows)` gives the lab's case
    rows."""
    name = "mind"

    def __init__(self, mind=None, config=None, record=False):
        self.mind = mind if mind is not None else Mind(config or MindConfig())
        self.cat = self.mind.cat
        self.table = TablePolicy()
        self.record = record
        self.backend = None
        self._ctx = None        # (world, tick, pid, name, limbs, want, phase) of the last prepare

    def link(self, w):
        """The backend of world `w`: made once, and again for another world."""
        b = self.backend
        if b is None or b.w is not w:
            b = VoxelBackend(w, self.cat)
            self.backend = b = Recorder(b) if self.record else b
        return b

    # ------------------------------------------------------------ the hooks
    def prepare(self, w, p, percept, phase=None):
        """Every change of state of one decision of body `p` (will.py
        `_decide`): the job's step test, an interrupt by news, a question to
        the mind when the job is over, and the step compiled into
        `p["intent"]`. After it, `limbs` and `pick` only read.

        `phase` is where the decision stands in answering its percept
        (will.py `_react`). A FLINCH changes nothing: the eyes go to the
        thing, as the table says, and the percept is answered at the next
        stage. The "go" after a pre-movement is not news again (`_news`)."""
        if w.attention != "onset":
            raise ValueError("the mind link needs the attention law 'onset' (3.5)")
        b = self.link(w)
        if phase == "flinch":
            self._ctx = (w, w.tick, p["pid"], p["name"], PHASE_LIMBS["flinch"], {}, phase)
            return
        self.mind.at(w.tick)
        reason = b.advance(p, percept, phase)
        if reason is not None:
            self.mind.decide(b, str(p["pid"]), reason)
        ask = b.compile(p, percept, phase)
        self._ctx = (w, w.tick, p["pid"], p["name"], frozenset(ask),
                     dict(p["intent"].get("want") or {}), phase)

    def limbs(self, w, p, percept):
        """The limbs the step needs now: at most one, often none (a
        flinch: the eyes)."""
        c = self._ctx
        if c is None or c[1] != w.tick or c[2] != p["pid"]:
            return set()
        return set(c[4])

    def pick(self, sit, menu):
        """PURE. A falling body's question, and a flinch, go to the reflex
        table. Else the row of the step's limb that matches the step BY
        PAYLOAD (`World._wants`), or the null act when there is none."""
        if sit.get("falling") or sit.get("phase") == "flinch":
            return self.table.pick(sit, menu)
        c = self._ctx
        if c is None or c[1] != sit["tick"] or c[3] != sit["who"]:
            return 0
        want = c[5].get(sit["limb"])
        if want is None:
            return 0
        return next((i for i, o in enumerate(menu) if c[0]._wants(o, want)), 0)

    def on_restore(self, w):
        """A restore takes the world back to a tick that has not happened
        yet: what was asked at or after it is forgotten (the rows, the
        request ids, the job events), so the run from there asks the same
        questions with the same ids and draws the same answers. The jobs
        are the persons' own (`p["job"]`) and come back with them."""
        self._ctx = None
        b = self.backend
        if b is None or b.w is not w:
            return
        inner = b.backend if self.record else b
        m = self.mind
        gone = [r for r in m.rows if r["t"] >= w.tick]
        m.rows = [r for r in m.rows if r["t"] < w.tick]
        m._ids.difference_update(r["id"] for r in gone)
        m.remote = {t: n for t, n in m.remote.items() if t < w.tick}
        m.jobs = {str(p["pid"]): p["job"] for p in w.persons if p.get("job") is not None}
        inner.job_events[:] = [e for e in inner.job_events if e.t < w.tick]
        inner.starts[:] = [s for s in inner.starts if s["t"] < w.tick]
        inner._bound.clear()
        inner._view = None
        if self.record:
            for r in gone:
                b.menus.pop(r["id"], None)


def link(w, config=None, mind=None, record=False):
    """Give world `w` a mind: its policy becomes a MindPolicy, and its
    attention law "onset", which the link needs (3.5). Returns the policy."""
    w.attention = "onset"
    w.policy = pol = MindPolicy(mind=mind, config=config, record=record)
    pol.link(w)
    return pol
