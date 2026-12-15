"""TWINS: the closed form of a tick law's OWN recurrence, applied at jump time
(wave 13, T5, spec 3.9).

Why a twin and not a Process: `_breathe` writes blood_o2, met, smoke and cohb
every tick for every alive person who is not safe, so a persistent folded
process would have two owners while the world ticks. A twin is APPLIED AT JUMP
TIME ONLY. The person stays live, and the tick law keeps all the thresholds
(a man wakes by the existing wake_o2 line in `_law_life`, not because a
scheduler woke him).

The breath twin uses the tick law's OWN discrete factor, not the continuous
exp(): x_n = x* + (x0 - x*)(1 - r)^n. That is exact to float rounding (1.8e-12
over 432,000 ticks, measured), so golden stays SAME and nothing needs a
tolerance. The continuous exp() form would differ by 1.8e-7.

The constants are read from base18 `physiology.BREATH`, `materials.BODY` and
`materials.TICK_S` (read only). The mouth-air triple (gas, frac, smoke g/L) is
what `_law_life` computes before `_breathe`. Until the wiring extracts
`_mouth_air` (W3), `mouth_air()` here repeats that arithmetic; a test compares
it with a spy on `_breathe` during a real tick.

THE TWIN PROTOCOL
  keys                            person-dict keys this twin writes
  applicable(w, p) -> (ok, why)   the tier-0 test for this person
  enter(w, p) -> ctx              read the targets once
  horizon(w, p, ctx) -> [(k, tag)]   the first tick count k at which a fine-law
                                  threshold on these keys flips
  advance(w, p, ctx, n) -> fluxes write the keys at tick +n
  power_w(w, p, ctx) -> watts     heat this person puts into the room (tier 1)
A jump goes to k - 2 at most (the margin covers rounding) and the tick law
does the rest.

THE TWIN FRAMEWORK (wave 15, owner SC5; twinharness.py). The protocol above is
the contract of EVERY coarse version of the sim (night jumps, the coarse past,
offscreen knowledge, background life, speed-ups):
  applicable   may this person, room or world be coarsened at all, and why not;
  horizon      when fine detail is needed again: a threshold about to flip, an
               OBSERVER, a rare event (the tag names which);
  advance      go there coarsely with ALL LEDGERS BOOKED (the returned fluxes
               and the world's own books say where every joule and gram went);
  grade        EXACT (bit for bit with the tick law, to float rounding) or
               APPROXIMATE (checked on FACTS within a stated `budget`).
`grade` and `budget` are class attributes; a twin registered by another file
may be graded in the GRADES and BUDGETS tables below. `twinharness.compare`
runs a coarse version against the full law and prints the drift against the
budget: the ONE validation harness.

SLOT: the T7 body_heat twin (STEP class, implicit steps of 30-300 s) is
registered under "body_heat" by the body-heat lane with `register_twin`. Its
flux dict is {("E","heat","room"): J, ("mass","h2o","room"): g,
("mass","co2","room"): g, ("mass","o2","room"): -g, ("E","stores","body"): J}.
Nothing here depends on it; with none registered a living person is simply
whatever the breath twin says.
"""
import math

import numpy as np

from .faintrates import o2_target
from .materials import BODY, TICK_S
from .physiology import BREATH, PhysiologyMixin

LN2 = math.log(2.0)


def _pow1m(r, n):
    """(1 - r)^n without the rounding of forming 1 - r first: 1 - r for r near
    1e-6 has an absolute error of 1e-16, which n = 432,000 powers up to 5e-11.
    exp(n log1p(-r)) is exact to a few ulps. r >= 1 gives 0, r <= 0 gives 1."""
    if n <= 0 or r <= 0.0:
        return 1.0
    if r >= 1.0:
        return 0.0
    return math.exp(n * math.log1p(-r))


def geo_relax(x0, target, r, n):
    """The closed form of the discrete relaxation x <- x + (target - x) r
    applied n times: target + (x0 - target)(1 - r)^n. Generic: the breath
    twin's blood_o2 and met are this, so is any per-tick relaxation."""
    if n <= 0:
        return x0
    return target + (x0 - target) * _pow1m(r, n)


def geo_decay(x0, k, n):
    """x <- x (1 - k) applied n times (cohb, smoke)."""
    if n <= 0:
        return x0
    return x0 * _pow1m(k, n)


def first_tick(pred, n_max=1 << 28):
    """Smallest n in [1, n_max] with pred(n) true, or None. `pred` must be
    monotone from some point on (it is, for a relaxation toward a target):
    exponential search for a true value, then bisection on the integer tick."""
    if pred(1):
        return 1
    lo, hi = 1, 2
    while hi <= n_max and not pred(hi):
        lo, hi = hi, hi * 2
    if hi > n_max:
        if not pred(n_max):
            return None
        hi = n_max
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid
        else:
            lo = mid
    return hi


class _Pred(PhysiologyMixin):
    """The real predicate `_delivered_o2` without a World: it reads only
    BLEED and the person's own keys."""


_PRED = _Pred()


def delivered_o2(p):
    """What `_law_life` compares with wake_o2 and faint_o2, by the real code."""
    return _PRED._delivered_o2(p)


EXACT = "exact"
APPROX = "approximate"


class Twin:
    """Base class and protocol. Plain class: found by NAME in TWINS, never
    stored in a snapshot. `grade` is EXACT or APPROX; an APPROX twin states
    its `budget`: {fact name: (relative, absolute)} the facts it is checked on
    (twinharness.Fact) may drift by."""
    name = "twin"
    keys = ()
    grade = EXACT
    budget = {}

    def applicable(self, w, p):
        return False, "not implemented"

    def enter(self, w, p):
        return {}

    def horizon(self, w, p, ctx):
        return []

    def advance(self, w, p, ctx, n):
        return {}

    def power_w(self, w, p, ctx):
        return 0.0

    def o2_use_g(self, w, p, ctx, n):
        """Grams of O2 this person would use in n ticks (the V2 check)."""
        return 0.0


def mouth_air(w, p):
    """(gas, frac, smoke_gl) at this person's mouth: the arithmetic of
    `_law_life` before it calls `_breathe`, read only. None when the body has
    no flesh on the lattice."""
    flesh, sl = w._person_cells(p)
    if flesh is None or not flesh.any():
        return None
    return w._mouth_air(p, flesh, sl)


class BreathTwin(Twin):
    """blood_o2, met, smoke and cohb for a person in clean still air, by the
    discrete recurrences of `physiology._breathe`."""
    name = "breath"
    keys = ("blood_o2", "met", "smoke", "cohb")
    grade = EXACT                   # the tick law's own discrete factor: 1.8e-12 over 432,000 ticks (docstring)
    budget = {k: (1e-9, 1e-12) for k in keys}

    def applicable(self, w, p):
        if not p["alive"] or p["safe"]:
            return True, "dead or safe: nothing runs"
        if w.o2 is None:
            return False, "the first step has not been taken"
        if any(x.get("open") for x in (p.get("wounds") or ())):
            return False, "bleeding"
        if p["awake"] and not p.get("asleep"):
            ok, why = idle_wait(w, p)               # E41: an awake body on an idle wait breathes as a still one
            if not ok:
                return False, "awake: " + why
        if p.get("skin", 0.0) > BODY["hurt_T"] or p["burn"] >= 1.0:
            return False, "burn integral rising"
        if any(f.get("warm") for f in ((p.get("body") or {}).get("skin") or {}).values()):
            return False, "a skin face is still settling"
        if (p.get("ko_until", 0) > w.tick or p.get("organ_dead")
                or p.get("vagal") or p.get("pain_acute") or p.get("pool_left_ml")):
            return False, "an injury clock is running"
        eye, last = p.get("_eye"), p.get("_met_at")
        if p["awake"] and (last is None or eye is None
                           or (float(eye[0]), float(eye[1])) != tuple(last)):
            return False, "moving"
        air = mouth_air(w, p)
        if air is None:
            return False, "no flesh on the lattice"
        gas, frac, sm = air
        if not gas:
            return False, "no gas at the mouth"
        if sm > 0.0:
            return False, "smoke at the mouth"
        return True, ""

    def enter(self, w, p):
        gas, frac, sm = mouth_air(w, p)
        dt = TICK_S
        want = BREATH["out_met"] if not p["awake"] else \
            (3.5 + 0.1 * 0.0) / 3.5
        return {"x": o2_target(frac),
                "r_b": dt / BREATH["tau_s"],
                "want": want,
                "r_m": min(dt / BREATH["met_s"], 1.0),
                "f_s": 0.5 ** (dt / BREATH["cough_half_s"]),
                "k_c": min(max(LN2 * dt / (BREATH["co_half_min"] * 60.0), 0.0), 1.0)}

    def _keys_at(self, p, ctx, n):
        b = geo_relax(p["blood_o2"], ctx["x"], ctx["r_b"], n)
        c = geo_decay(p.get("cohb", 0.0), ctx["k_c"], n)
        return b, c

    def horizon(self, w, p, ctx):
        """First tick count at which a threshold in `_law_life` flips. The
        predicate is the REAL `_delivered_o2` on a copy of the person's keys."""
        if not p["alive"] or p["safe"]:
            return []
        q = dict(p)
        out = []

        def at(n):
            q["blood_o2"], q["cohb"] = self._keys_at(p, ctx, n)
            return delivered_o2(q)
        if not p["awake"]:
            k = first_tick(lambda n: at(n) > BODY["wake_o2"])
            if k is not None:
                out.append((k, "wakes"))
        else:
            k = first_tick(lambda n: at(n) < BODY["faint_o2"])
            if k is not None:
                out.append((k, "faints"))
        k = first_tick(lambda n: at(n) < BODY["death_o2"])
        if k is not None:
            out.append((k, "dies"))
        return sorted(out)

    def advance(self, w, p, ctx, n):
        if n <= 0:
            return {}
        b, c = self._keys_at(p, ctx, n)
        p["blood_o2"] = b
        p["cohb"] = float(min(max(c, 0.0), 1.0))
        p["met"] = geo_relax(p.get("met", 1.0), ctx["want"], ctx["r_m"], n)
        p["smoke"] = max(0.0, p["smoke"] * _pow1m(1.0 - ctx["f_s"], n))
        return {}


class ConstSourceTwin(Twin):
    """A TEST DOUBLE for the T7 body_heat twin: a person is a constant source
    of heat and an O2 sink. 80 W and 0.25 L O2 per minute for a sleeper. It
    writes no person key. Register it under any name with register_twin."""
    name = "const_source"
    keys = ()

    def __init__(self, watts=80.0, o2_l_min=0.25, co2_l_min=0.2, name="const_source"):
        self.watts, self.o2_l_min, self.co2_l_min = watts, o2_l_min, co2_l_min
        self.name = name

    def applicable(self, w, p):
        if not p["alive"] or p["safe"]:
            return True, ""
        return True, ""

    def enter(self, w, p):
        return {}

    def power_w(self, w, p, ctx):
        return self.watts if (p["alive"] and not p["safe"]) else 0.0

    def o2_use_g(self, w, p, ctx, n):
        if not p["alive"] or p["safe"]:
            return 0.0
        return self.o2_l_min / 60.0 * n * TICK_S * 1.429

    def advance(self, w, p, ctx, n):
        if not p["alive"] or p["safe"] or n <= 0:
            return {}
        s = n * TICK_S
        return {("E", "heat", "room"): self.watts * s,
                ("mass", "o2", "room"): -self.o2_l_min / 60.0 * s * 1.429,
                ("mass", "co2", "room"): self.co2_l_min / 60.0 * s * 1.977}


# ------------------------------------------------------------ E41: the awake wait --
# AN IDLE WAIT (reply 16, answer 1a). A body that is awake and whose running job is the null act's step (no
# limb asked, a wake time ahead), standing where it stood, with nothing pending (checked by quiet.gate_persons:
# no percept, no reflex, no chosen-act stamp), does nothing a closed form cannot do: the tick laws breathe it,
# turn its gaze round the sweep, put its place in the trail and stamp its decision every `decide_every` ticks.
# Those are the keys the AttendTwin writes. Everything it perceives is the world, which the gates hold still.
WAIT_STILL_TICKS = 13        # will.WILL_TRAIL + 1: the trail must show the body in one place this long


def hold_is_still(w, p):
    """(ok, why not): is the thing in this body's hand a STILL one, so that a held thing adds nothing to what an idle
    wait writes each tick? (W20 item 3.) With the grip law off, a hold costs the tick laws nothing but what they
    read: the thing is where the hand put it (the cell is that thing's, the solver has not taken it), nobody drags
    it, and the one per-tick law that reads a hold is the pain withdrawal (physiology `_withdraw`), which is silent
    while the interface temperature of skin and thing hurts at 0. The grip law's fatigue clock (`grip_law`) runs
    every tick and is not carried by any twin, so a world with it on keeps the body ticking. Read only."""
    if getattr(w, "grip_law", False):
        return False, "the grip law's fatigue clock runs"
    held = p.get("held")
    cell = held.get("cell")
    if cell is None:
        return False, "a hold with no cell"
    x, y, z = (int(v) for v in cell)
    nx, ny, nz = w.shape
    if not (0 <= x < nx and 0 <= y < ny and 0 <= z < nz):
        return False, "the held cell is off the lattice"
    if w.moving[x, y, z] or int(w.mat[x, y, z]) != held.get("mat"):
        return False, "the held thing is in flight or gone"
    e = held.get("eid")
    if e and int(w.eid[x, y, z]) != int(e):
        return False, "the held thing is not the grip's"
    if any(b.get("owner") == p["name"] for b in w.bodies):
        return False, "an arm in the air"
    from . import injury as IJ
    T = w.T_at((np.array([x]), np.array([y]), np.array([z])))
    if IJ.hold_pain(int(w.mat[x, y, z]), float(T[0])) > 0.0:
        return False, "the held thing hurts the hand"
    return True, ""


def idle_wait(w, p):
    """(ok, why not): is this awake person on an idle wait, a body the fold may carry as it carries a sleeper?
    Read only. A walk, an act in hand, a goal, a flight, a fall, a carried body or a trail that shows it moved
    all say no."""
    if not p["alive"] or p["safe"] or not p["awake"] or p.get("asleep"):
        return False, "not awake"
    job = p.get("job")
    if job is None or getattr(job, "status", None) != "running":
        return False, "no job running"
    st = job.state
    try:
        step = st["steps"][st["i"]]
    except (KeyError, IndexError, TypeError):
        return False, "no step"
    if step.get("limb") is not None or step.get("until") != "wake":
        return False, "the job's step asks a limb"
    if step.get("ends") is None or step["ends"] <= w.tick:
        return False, "the wait is over"
    # `_path` is read only by the legs (`_stride`, called under a goal): a route left behind by a walk that
    # ended (the job's walk to a store leaves one) is inert while there is no goal, and it kept the room ticking
    # for the whole of the wait that followed a meal (w16/folds)
    if p.get("goal") is not None:
        return False, "walking"
    if p.get("emergency") or p.get("fleeing") or p.get("falling") or p.get("dragging"):
        return False, "an emergency, a fall or a drag"
    if p.get("held"):
        ok, why = hold_is_still(w, p)
        if not ok:
            return False, why
    if (p.get("intent") or {}).get("flee"):
        return False, "fleeing"
    eye, last = p.get("_eye"), p.get("_met_at")
    if eye is None or last is None or (float(eye[0]), float(eye[1])) != tuple(last):
        return False, "moving"
    trail = p.get("_trail") or ()
    if len(trail) < WAIT_STILL_TICKS or trail[-1][0] < w.tick - 1:
        return False, "the trail is not long enough"
    if any(t[1] != trail[-1][1] or t[2] != trail[-1][2] for t in trail[-WAIT_STILL_TICKS:]):
        return False, "the trail shows it moved"
    return True, ""


# THE EYES HAVE SETTLED (w16/nethold, Q6). What a body believes of another body's place is what its eyes last found,
# and the gaze takes one sweep (8 steps of `scan_every` ticks, then a look) to come round to a body that has moved
# since: a belief right after a walk is not yet the belief the quiet room will hold, and the first probe of the
# fold, which compares the state at the start of its period with the end, found `minds[i].bel` changed (the belief of
# a body that had walked off, refreshed at the sweep) and was run again. That is real perception, not noise, and the
# probe was right to fail; the fault was asking before the eyes had had their sweep. So an awake idle body is not
# carried until one sweep has gone by since any body last moved (the movement events of the log), and the probe
# that follows starts from beliefs that have converged. A gate only ever keeps the world ticking longer, which is
# the definition, so it cannot make a fold wrong.
MOVE_VERBS = frozenset({"steps", "falls", "lands"})


def eyes_span_ticks():
    """Ticks of one full gaze sweep and the look that follows its last step."""
    from .policy import GAZE_SWEEP, WILL
    return len(GAZE_SWEEP) * int(WILL["scan_every"]) + int(WILL["look_every"])


def eyes_settled(w):
    """(ok, why not): has the gaze had a whole sweep since a body last moved (a movement event within
    `eyes_span_ticks`)? Read only."""
    lo = int(w.tick) - eyes_span_ticks()
    for ev in reversed(w.events.rows):
        if ev.tick < lo:
            break
        if ev.verb in MOVE_VERBS:
            return False, "a body moved %d ticks ago" % (int(w.tick) - ev.tick)
    return True, ""


class AttendTwin(Twin):
    """The bookkeeping an idle awake body's tick laws write every tick (will.py): the gaze sweep (`gaze_i`,
    `gaze`), the trail, and the decision stamp. EXACT: the counters are the tick laws' own arithmetic
    (`tick % scan_every`, `tick - _decided >= decide_every`). A person who is not awake, or whose wait is not
    idle, has no effect from this twin. After a jump of n ticks from T the tick laws would have run at
    T .. T+n-1 (World.step adds 1 at its end)."""
    name = "attend"
    keys = ("gaze_i", "gaze", "_trail", "_decided")
    grade = EXACT

    def applicable(self, w, p):
        if not p["alive"] or p["safe"] or not p["awake"] or p.get("asleep"):
            return True, ""
        ok, why = idle_wait(w, p)
        return (True, "") if ok else (False, why)

    def enter(self, w, p):
        return {"active": bool(p["alive"] and not p["safe"] and p["awake"] and not p.get("asleep"))}

    def advance(self, w, p, ctx, n):
        if n <= 0 or not ctx.get("active"):
            return {}
        from .policy import GAZE_SWEEP, WILL
        t0, t1 = int(w.tick), int(w.tick) + n - 1               # the ticks the laws did not run
        se = int(WILL["scan_every"])
        scans = t1 // se - (t0 - 1) // se
        p["gaze_i"] = (p.get("gaze_i", 0) + scans) % len(GAZE_SWEEP)
        off = GAZE_SWEEP[p["gaze_i"]]
        fx, fy = p["facing"]
        cg, sg = np.cos(off), np.sin(off)
        p["gaze"] = (fx * cg - fy * sg, fx * sg + fy * cg)
        last = p["_trail"][-1]
        new = tuple((t, last[1], last[2]) for t in range(max(t0, t1 - WAIT_STILL_TICKS + 1), t1 + 1))
        p["_trail"] = (tuple(p["_trail"]) + new)[-WAIT_STILL_TICKS:]
        de = int(WILL["decide_every"])
        d0 = p.get("_decided")
        if d0 is not None and t1 >= d0 + de:
            p["_decided"] = d0 + de * ((t1 - d0) // de)
            st = p["job"].state
            if st.get("checked") is not None and st["checked"] >= d0:
                st["checked"] = p["_decided"]            # the link looks for news at each decision
        return {}




# Twins registered by a file that is not this one are graded here until they carry the attributes themselves.
# body_heat (slowbody.BodyHeatTwin, with the thermal net and the shut room's star): APPROXIMATE in WHERE the heat
# goes and how fast a body cools against the room, to these budgets (measured in tests/test_twin_star.py):
# the columns of "where the heat went" within 15 percent, the room air's rise within 25 percent, a core within
# 0.15 K, a mean skin within 0.4 K (the budgets the jump has always been checked against, now written once).
GRADES = {"body_heat": APPROX}
BUDGETS = {"body_heat": {"air_J": (0.15, 5.0), "wall_J": (0.15, 5.0), "shed_J": (0.15, 5.0),
                         "air_rise_K": (0.25, 0.02), "core_C": (0.0, 0.15), "skin_C": (0.0, 0.4)}}


def grade_of(twin):
    """EXACT or APPROX: the table entry for the twin's name, else its own attribute."""
    return GRADES.get(getattr(twin, "name", ""), getattr(twin, "grade", EXACT))


def budget_of(twin):
    return BUDGETS.get(getattr(twin, "name", ""), getattr(twin, "budget", {}))


TWINS = {"breath": BreathTwin()}
BODY_HEAT = "body_heat"             # the T7 slot: TWINS.get(BODY_HEAT) is None until T7


def register_twin(name, twin):
    TWINS[name] = twin
    return twin


def unregister_twin(name):
    TWINS.pop(name, None)


def person_twins(w, p):
    """[(name, twin, ctx)] for a person, or (None, reason) when any registered
    twin refuses. Dead and safe persons have no twin and are fine."""
    if not p["alive"] or p["safe"]:
        return [], ""
    out = []
    for name in sorted(TWINS, key=lambda n: (n != "breath", n)):      # the breath twin first, as it always was
        tw = TWINS[name]
        if tw is None:
            continue
        ok, why = tw.applicable(w, p)
        if not ok:
            return None, f"{name}: {why}"
        out.append((name, tw, tw.enter(w, p)))
    return out, ""


register_twin("attend", AttendTwin())


# THE REPLAY OF WHAT AN IDLE BODY PERCEIVES. Besides the gaze, an awake body's tick laws stamp what its eyes found:
# the beliefs it holds of the others it looked at (`minds[].bel`, each stamped with the tick it was last looked
# at and moved to the end of the dict) and `_watch` (since when each body has been in view without a break).
# Both depend on WHERE THE GAZE WAS at each tick, so they follow the sweep (8 directions, `scan_every` ticks each).
# A fold does not run the eyes. At its end the world RUNS THE PERCEIVING LAWS ONLY (`_law_perceive`, `_law_will`,
# between the usual tick open and close) over the last two sweeps, from the state a sweep ago, the real laws on
# the real world: whatever they stamp is what ticking would have stamped (every stamp in a quiet world is
# refreshed once a sweep; a run of seeing is at most seven steps long, so the second sweep is the exact one). The
# world's other laws are proven idle by the fold's gates, and the body's physiology was advanced by its twins over
# the whole jump, so these ticks do not run `_law_life`.
def replay_ticks():
    from .policy import GAZE_SWEEP, WILL
    return 2 * len(GAZE_SWEEP) * int(WILL["scan_every"])


def attend_persons(plan):
    """The persons of a jump plan that an attend twin carried."""
    return [p for p, twins in plan
            for name, _tw, ctx in twins if name == "attend" and ctx.get("active")]


def replay_attention_full(w, n, persons):
    """Run the perceiving laws over the last min(n, replay_ticks()) ticks of a jump that ended at w.tick, for the
    idle awake `persons` (see above). Leaves w.tick where it was. This is the DEFINITION of the replay: every
    tick of the last two sweeps. `replay_attention` runs only the ticks that can stamp something when it can
    prove that (and runs this otherwise)."""
    if not persons or n <= 0:
        return 0
    from .policy import GAZE_SWEEP, WILL
    se, de = int(WILL["scan_every"]), int(WILL["decide_every"])
    t_end = int(w.tick)
    k = min(replay_ticks(), int(n))
    t_s = t_end - k
    old = {}
    for p in persons:                                       # rewind each to the state a sweep or two ago
        scans = (t_end - 1) // se - (t_s - 1) // se
        p["gaze_i"] = (p.get("gaze_i", 0) - scans) % len(GAZE_SWEEP)
        d = p.get("_decided")
        if d is not None and d > t_s - 1:
            d -= de * (-(-(d - (t_s - 1)) // de))
            p["_decided"] = d
            st = p["job"].state
            if st.get("checked") is not None:
                st["checked"] = d
        last = p["_trail"][-1]
        p["_trail"] = tuple((t, last[1], last[2]) for t in range(t_s - WAIT_STILL_TICKS, t_s))
        old[p["pid"]] = p.get("_watch")
        p.pop("_watch", None)
    slow, w.slow = w.slow, None                             # the scheduler is not asked at these ticks
    try:
        for t in range(t_s, t_end):
            w.tick = t
            w._tick_start()
            w._law_perceive()
            w._law_will()
            w._tick_end()
    finally:
        w.tick = t_end
        w.slow = slow
    for p in persons:                                       # a run of seeing that filled the whole replay is older
        was = old[p["pid"]]
        now = p.get("_watch")
        if now is None:
            if was:
                p["_watch"] = {}
            elif was is not None:
                p["_watch"] = was
            continue
        for q, t0 in list(now.items()):
            if t0 == t_s and was and q in was:
                now[q] = was[q]
    return k


# THE SHORT REPLAY. In a world the fold's gates hold still, with bodies that stand where they stood, what the perceiving
# laws write on a tick is a function of the body's gaze alone (its sweep step), so a whole step of `scan_every` ticks
# writes what its first tick wrote, with two kinds of exception that are ticks of their own:
#   * `_watch` (since when each body has been in view without a break) is written from the tick the view changes,
#     which is the tick the gaze turns (a multiple of `scan_every`), and held from there: the first tick of a step;
#   * `Mind.bel` rows are stamped with the tick of the LAST look of the step (a look is every `look_every` ticks) and
#     moved to the end of the dict in the order of the looks' pairs, which one look and four hundred leave alike;
#   * the look itself (`_look_around`) writes the maps the body knows (`known`, `free`, `fz`: the same cells again for
#     the same gaze) and decays `danger` by a factor per look, which is a no-op only while `danger` is zero.
# So the short replay runs, per step, the first tick and the last look tick, plus the very last tick. It does only
# when it can see the conditions hold (below), and runs the full replay otherwise. `_decided`, the link's `checked`
# stamp and the trail are the attend twin's own (exact) closed form and the short replay does not touch them: the
# perceiving laws are run beside them with a trail that says the body stood still, and the stamps are put back.
def _short_ticks(w, n, persons):
    """The ticks the short replay runs (a sorted list), or None when a full replay is needed."""
    from .policy import WILL
    k = min(replay_ticks(), int(n))
    t_end = int(w.tick)
    t_s = t_end - k
    se, le = int(WILL["scan_every"]), int(WILL["look_every"])
    if getattr(w, "_fires", None) or getattr(w, "fused", True) is False:
        return None
    ids = {id(p) for p in persons}
    for q in w.persons:                                     # nobody else has eyes running
        if q["alive"] and q["awake"] and not q["safe"] and not q.get("asleep") and id(q) not in ids:
            return None
    for p in persons:
        if p.get("emergency") or p.get("goal") is not None:
            return None
        lk = p.get("look")
        if lk is not None and t_s - lk[2] < WILL["look_for"] + k:      # a chosen look holds the gaze (or has just let go)
            return None
        d = p.get("danger")
        if d is not None and bool(d.any()):                 # the decay of a remembered fire is a factor per look
            return None
    ticks = {t_s, t_end - 1}
    de = int(WILL["decide_every"])
    for p in persons:                                       # the ticks the body is due to decide on (the rewound stamp, then
        d = p.get("_decided")                               # every `decide_every`): the link's mind is asked there
        if d is None:
            return None
        if d > t_s - 1:
            d -= de * (-(-(d - (t_s - 1)) // de))
        ticks.update(range(max(d + de, t_s), t_end, de))
    bounds = [t_s] + [t for t in range(t_s + 1, t_end) if t % se == 0] + [t_end]
    for a, b in zip(bounds, bounds[1:]):
        ticks.add(a)                                        # the gaze turned here (a scan tick, or the replay's start)
        last = ((b - 1) // le) * le                         # the last look of the step
        if last >= a:
            ticks.add(last)
    return sorted(ticks)


SHORT_REPLAY = True      # False: every replay is the full one (the definition the short replay is proved against)


def replay_attention(w, n, persons):
    """`replay_attention_full` when it must be, else the short replay (see above): the same stamps, the same dict
    orders, for the ticks that can stamp them. Returns the number of ticks the replay covers."""
    if not persons or n <= 0:
        return 0
    ticks = _short_ticks(w, n, persons) if SHORT_REPLAY else None
    if ticks is None:
        return replay_attention_full(w, n, persons)
    from .policy import GAZE_SWEEP, WILL
    se, de = int(WILL["scan_every"]), int(WILL["decide_every"])
    t_end = int(w.tick)
    k = min(replay_ticks(), int(n))
    t_s = t_end - k
    old, keep = {}, {}
    for p in persons:
        scans = (t_end - 1) // se - (t_s - 1) // se
        p["gaze_i"] = (p.get("gaze_i", 0) - scans) % len(GAZE_SWEEP)
        d = p.get("_decided")
        if d is not None and d > t_s - 1:                   # rewound as the full replay rewinds it
            d -= de * (-(-(d - (t_s - 1)) // de))
            p["_decided"] = d
            st = p["job"].state
            if st.get("checked") is not None:
                st["checked"] = d
        keep[p["pid"]] = p["_trail"]
        old[p["pid"]] = p.get("_watch")
        p.pop("_watch", None)
    slow, w.slow = w.slow, None
    had = w.__dict__.get("burning")
    real_burning = w.burning                                # nothing writes E or matter in these ticks: where it
    lit = []                                                # burns is asked once (a fresh copy to each asker)

    def burning_once():
        if not lit:
            lit.append(real_burning())
        return lit[0].copy()
    w.burning = burning_once
    try:
        for t in ticks:
            for p in persons:                               # the body has stood still as long as the trail says
                last = p["_trail"][-1]
                p["_trail"] = tuple((u, last[1], last[2]) for u in range(t - WAIT_STILL_TICKS, t))
            w.tick = t
            w._tick_start()
            w._law_perceive()
            w._law_will()
            w._tick_end()
    finally:
        w.tick = t_end
        w.slow = slow
        if had is None:
            w.__dict__.pop("burning", None)
        else:
            w.burning = had
    for p in persons:
        p["_trail"] = keep[p["pid"]]
    for p in persons:                                       # a run of seeing that filled the whole replay is older
        was = old[p["pid"]]
        now = p.get("_watch")
        if now is None:
            if was:
                p["_watch"] = {}
            elif was is not None:
                p["_watch"] = was
            continue
        for q, t0 in list(now.items()):
            if t0 == t_s and was and q in was:
                now[q] = was[q]
    return k


# THE HORIZON MEMO (w21 speed1, a). `quiet.horizon` asks every twin when something will next cross a watchpoint, and
# the body twin answers by PROJECTING a copy of the stores 6 hours ahead in 60 s steps (`slowbody.watch_horizon`, 360
# steps of the digestion law, about 20 ms). The driver asks it again every few ticks while a body is awake, and the
# answer is the same until the stores, the rate the body law last measured, or what the mind reads change (the
# stores move once a body second, every 40 ticks). A twin that registers a KEY here (`HORIZON_KEYS[name](w, p, ctx)`:
# a bytes object that holds every input its `horizon` reads, or None for "do not memoize") has its answer kept by
# `quiet.horizon` for exactly the state that key names, per body, outside the world (like the lazy memo). A hit is
# EXACT: the projection is a deterministic function of its inputs, and the key is their exact bytes (floats pickled
# whole). With MARK1_AUDIT_LAZY=1 every hit is also worked out by the twin and a difference raises.
# tests/test_w21_speed1.py reads the names `watch_horizon` uses and fails if a new input appears that the key lacks.
HORIZON_KEYS = {}


def _body_heat_horizon_key(w, p, ctx):
    """Everything `slowbody.watch_horizon` reads: the stores (a copy is projected), the body's mass, the rate it last
    lost (`last`, or `p_total_w` when there is none), and the needs the mind reads (`need_levels`)."""
    if not ctx.get("active"):
        return None
    h = p.get("heat")
    if h is None:
        return None
    from . import slowbody
    import pickle
    last = h.get("last") or {}
    lv = slowbody.need_levels(w, p)
    return pickle.dumps((h["stores"], h["sheet"]["mass_kg"],
                         float(last.get("dt") or 1.0),
                         float(last.get("P_total_w", h.get("p_total_w", 100.0))),
                         last.get("sweat_g", 0.0), last.get("latent_J", 0.0), last.get("breath_lat_J", 0.0), h.get("watch_rate"),
                         sorted(lv.items())), 4)


HORIZON_KEYS["body_heat"] = _body_heat_horizon_key
