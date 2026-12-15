"""MVP-1 slice 4: the B3U learner behind the chooser seam, learning OFF (docs/mvp1-plan.md, sections 2, 4, 7).

This module imports `src.mind` (never the other way). `Household` is a `src.mind.seam.TypedChooser`: wrap it as `Seam(Household(...))` and give it to
`src.mind.loop.Mind(npc=...)`. It reads the typed `Menu` and `SelfState` (and the body's numbers, `Seen.body`) and turns them into the learner's numbers:

  options -> lab option rows  verb: the catalog id with "_" as " " ("walk_to" -> "walk to"); target: the Ref of role "target" if it is a person the reader
                              knows, "room" for a place, else "none"; f: the numeric keys of Option.features that the reader knows (KEYS). A verb the
                              reader has no row for ("pick_lock") is UNMAPPED: it scores 0 (no known effect), and is counted. A feature key the reader
                              does not know is dropped and counted (`unknown`). Nothing is guessed.
  body    -> the needs        the lab's drive vector (drives2.DRIVES2: the seven, then thirst): energy = body "hunger", thirst = body "thirst", every
                              other drive = the body's number of that name, else 0; the felt part (felt gain x body "felt_thirst" / "felt_hunger") is
                              added as drives2 F does. No body numbers (a backend that gives none): a word of SelfState.feels ("hungry", "thirsty") sets
                              that need to the catalog threshold 0.6, else 0. This is the coarse fallback, said so in `coarse`.
  the pick                    softmax((actor + b_wm x predicted drop of the drive) / tau) over the mapped options; the draw is seeded from (seed, who,
                              request id), so it does not depend on the requests before it. The terms of habit, valence, partner, episodic and curiosity
                              are NOT in this slice (the destination's IS, since w22 dest) (they read per-room and per-person state the link does not give yet). Learning is
                              off: the matrices change only by `load` of a carried blob.

LEARNING (MVP-1 slice 5, PASS_RULE_MVP1_addendum2_2026-12-10.txt section 7): `Household(learn=True, clock=...)` closes each body's step at its NEXT
decision with the B3U update rules for what this module reads (lab/mindL/mind.py `Mind.learn` with traces off): the reward is the drop of the drive
between the two need vectors (no per-act reward exists anywhere), the world model's delta rule on the pick's row, the TD error, the critic and the
actor (tables W and U); `night_end` replays the day's steps with the largest |delta| (Mind.replay); `Learner.watch` is the watch update with
watch_icpt (z is the intercept only). Not updated, because nothing here reads them: valence, habit, episodic, curiosity, partner models, concerns.

UNMAPPED VERBS (w18, reply 18 Q2, PASS_RULE_MVP1_addendum3_DRAFT.txt): an option whose verb the reader has no row for (kick_in, shout_fire, close_door,
any future one) used to score 0 forever, because a pick of it had no row to update (a = None). Now each such verb has ONE learnable scalar actor weight
`Learner.uw[verb]`, starting at 0 (one per verb, not one shared), that is its actor score; the softmax `pi` is over the WHOLE typed menu, and the same
TD actor rule moves it: uw[v] += lr_a delta (1[the pick is an option of v] - sum of pi over the options of v), the gradient of log pi with respect to
that score; a pick of an unmapped verb also lowers the mapped options by the same rule (-lr_a delta pi_b on W and U) as every pick does. It has no
world-model term (there is no row), no feature column, and it is kept in the checkpoint (the Learner is pickled whole) and in the day record
(`weights()["unmapped_w"]`). Mapped verbs: a pick of a mapped option updates W and U by `ActorCritic.actor_update`, as before.

Zero model calls: nothing here imports a model library; `model_calls` stays 0 and a test checks it. Every pick is appended to `log` as a typed delta
(a plain dict with kind "pick").
"""
from __future__ import annotations

import random
import zlib

import numpy as np

from lab.mindL import reader
from lab.mindL.drives2 import IE, IT, watch_weight
from lab.mindL.mind import Mind
from src.mind.api import Decision
from src.mind.choosers import seed_of
from src.mind.seam import Seen

# THE B3U MIND (PASS_RULE_B3U.txt, b3u.py CFG): FIX2 + f3_keep + f3_neg + f4_k = 0 + watch_icpt; nothing else added.
B3U_CFG = dict(f1=True, f2=True, f3=True, f4=True, f5=True, f3_keep=True, f3_neg=True, f4_k=0.0, watch_icpt=True)
# the adult learner's option set (childhood.LEARNER without concerns), so a carried blob has the same matrices
ADULT = dict(drives2="SCBDW", d2={"dial": True}, watch_age=True, taste=True, concerns=False)
FEELS = {"hungry": "energy", "thirsty": "thirst"}
DRIVE_OF = {"hungry": "hunger", "thirsty": "thirst"}


def felt_level(word):
    """The level the catalog feels a need at on the voxel backend (src/mind/data/verbs.yaml: hunger 0.3, thirst 0.2 since reply 19 Q6; read, never copied)."""
    from src.mind.core import catalog
    return float(catalog().drive_test(DRIVE_OF[word], "voxel")["above"])
TURN_S = 86400.0 / 300.0     # the inn's turn (lab/world2: 300 turns a day): the unit of dt in the TD error
TICK_S = 0.025               # the voxel engine's tick (src/voxel/materials.TICK_S)
WATCH_WINDOW_TURNS = 40      # mind.py _watch: a watched act counts only if the last reading of the other is at most 40 turns old
SIGN_NOISE = 0.12            # lab/world2/world.py SIGN_NOISE: sd of a reading of another's signs (acuity 1, expressiveness 1)
# THE INNATE LEAST-EFFORT DEFAULT, FORM 2 (w22 mind2, reply 21 STOP-SHIP, PASS_RULE_MVP1_addendum4_2026-12-13.txt; supersedes the linear 10-per-kJ form of
# addendum 3 section 2, which cost a 187 J walk to the jug -1.87 against a drive advantage of +0.04: p(walk) 1e-4). The term `effort` of `terms` is
#       effort(option) = - EFFORT_C * ln(1 + J / EFFORT_J0) / (1 + EFFORT_K * D)   [SUPERSEDED by the w23 form below]
# with J the option's own Option.features["effort_J"] (the engine's estimate of the act's metabolic joules above rest, src/voxel/mindlink._effort_J; waiting and
# every act with no estimate: J = 0, so 0) and D the learner's own drive at the moment of the pick, self.D.D(kind, need) (0 sated, 0.24-0.45 at thirst or hunger
# 0.8, 0.44-0.74 at 1.0). Two general factors, neither per verb:
#   CONCAVE (Weber-Fechner: the felt size of an effort grows with the log of its size, so the second hundred joules of a walk are felt less than the first): the unit
#   EFFORT_J0 is the engine's own elemental stroke, the arm and shoulder raised half a metre, 33.443 J (mindlink.STROKE_J, which is what a mouthful, a key or a shout
#   costs): J0 is not a free number (a test holds it equal to the engine's). A mouthful is ln 2 = 0.69 unit, a 187 J walk 1.9, a blow 2.7, a kick 3.6.
#   ATTENUATED BY THE DRIVE (incentive motivation: effort is weighed against what the body wants, and a body in need discounts the cost of the way to its
#   relief; Niv et al. 2007 on tonic motivation and the cost of vigor): a sated body (D = 0) feels the whole cost; the cost is a fortieth of that at D = 0.24.
# w22 DEST (reply 22 Q1 (b)): with the destination's own term restored (GOAL_SERVES below) K is 60, not 160: K = 0 cannot be used (a 187 J walk is -1.9 against a dest
# gain of +0.19: no walk at any need), and the smallest K that keeps a FRESH learner (dest 0: its world model is empty) exploring the walk to the jug above the gate's 0.05
# with a margin is 60 (0.092-0.138 at thirst 0.8; 40 gives 0.063, 30 gives 0.038). C = 1 and J0 are kept. Table: w22/dest/report.md.
# (The next paragraph is the w22 mind2 derivation of C and K at the time, before the dest term; its numbers are for K = 160 and no dest.)
# TWO FREE NUMBERS, (u), set on the table of the REAL room menus (w22/mind2/probe_e.py: the three bodies' own B3U blobs, VoxelBackend.bind's menus with the walks to
# the jug and the bread at 66-356 J), never on a judged run. The learned scores are +-0.04 against a tau of 0.11, so a sated learner is near uniform over its menu
# and only a cost of a unit or so can make waiting win: EFFORT_C = 1.0 makes a sated body wait 0.995 of its picks (c = 0.4 left it a 0.08 shout a turn, and a shout is a
# 1,000-tick fine episode; c = 1.5 starts to cost the thirsty walk). EFFORT_K = 160 makes the cost a fortieth at thirst or hunger 0.8, where every carried body's
# p(walk_to the jug) is 0.17-0.22 and p(walk_to the bread, or eat it) 0.11-0.44 (the no-effort limit is 0.18-0.20: the learned world models cannot tell the jug from the
# bread, both are a walk to a thing, so what is left is the drive, not the default); k = 80 and 300 are within 0.02 at c = 1. Same formula in every learning arm; not
# learned (no childhood is re-run). The table is in addendum 4.
# w23 FORM (reply 23, record section 29; packet 14 option (i)): the easing is PER OPTION, by the relief that option itself promises, not by the body's drive:
#       effort_i = - EFFORT_C * ln(1 + J_i / EFFORT_J0) / (1 + EFFORT_KR * R_i),   R_i = max(0, world_i + dest_i)
# where world_i is the b_wm-scaled predicted drop of my drive from option i by MY OWN world model (the `world` term) and dest_i the destination's marginal relief (the
# `dest` term). R is clamped with np.maximum(0, R) BEFORE it meets K_r: the world term can be negative (an act the model predicts raises a drive), and 1 + K_r R must
# never fall to or below 0 (a division by zero or a flipped sign would turn a cost into a reward). No drive easing (K_e = 0, the w22 EFFORT_K removed). Same formula in
# every learning arm, nothing per verb, no childhood re-run. C = 1, J0 = 33.443 J, K_r = 100 as the probe of w22/probe14/p.py set them on the real room menus.
# STATED LIMITS (packet 14): A's hungry walk to the bread (carried weights give food almost no relief: p about 0.002) and a fresh learner's walk to the jug (no relief
# signal: p about 0) are not reached; strict xfails in test_mvp1_effort.py carry the numbers.
EFFORT_C = 1.0
EFFORT_KR = 100.0
EFFORT_J0 = 33.443          # J: the arm and shoulder raised LIFT_H_M (mindlink.STROKE_J); a test holds the two equal


def effort_score(J, R):
    """The score of acts of J joules above rest whose own predicted relief is R (elementwise; R = world + dest of the option, clamped at 0 here): the least-effort default."""
    R = np.maximum(0.0, np.asarray(R, float))
    return -EFFORT_C * np.log1p(np.asarray(J, float) / EFFORT_J0) / (1.0 + EFFORT_KR * R)

# THE DESTINATION'S OWN TERM (w22 dest, reply 22 Q1 (b)): B3U's mind.py (b_dest = 1, f1 marginal credit: lines 96-109, 423, 586) restored in the seam. A walk whose typed
# place advertises what it holds (the walk option's goal_drink / goal_food, set by the engine from the store's own contents) has the destination's relief
#       relief_at(dest) = max over the catalog's voxel verbs that SERVE the goal's drive (verbs.yaml `serves`) of the drop of MY drive predicted by MY OWN world model
#                         for that act as the room would offer it (the row of an in-reach mouthful: its verb, target none, no feature, the needs now)
#       dest(option)    = b_dest * max(0, gamma**dur * relief_at(dest) - b_dest * relief_here),  dur = the inn's walk (lab/world2 DUR["walk to"], 3 turns)
# relief_here = the best drop my world model predicts from the options not moving me (the same D.drop through the same model). relief_at(dest) also fills the menu's last
# column (mind.make_menu: menu.Z[i, -1]), which the carried actor and world model read. No verb is named here: the verbs come from the catalog's own `serves`. A fresh
# learner's world model is empty (zero rows), so its relief is 0 and its dest term 0: nothing is faked for it. A goal column that names no drive of the body (foe,
# loot, ...) has no relief. No memory of rooms (the inn's `_aff`, f3) is kept here: the room has no per-place memory in this slice.
GOAL_SERVES = {"goal_drink": "thirst", "goal_food": "hunger"}     # the two goal columns that name a body drive (lab/world2 `_goal`: food, drink)


def serving_verbs(drive):
    """The lab verbs the catalog says serve `drive` on the voxel backend (never a name of mine)."""
    from src.mind.core import catalog
    return tuple(sorted(v.id.replace("_", " ") for v in catalog().verbs.values() if drive in v.serves and "voxel" in v.runs_on and v.id.replace("_", " ") in reader.VI))
ADULT_AGE = 30.0             # the room's bodies are adults (the age the inn's adult learner watches at)


def use_family_cast():
    """Point the lab reader at the family inn's cast (lab.world2.world.FAMILY_CAST), the cast every B3U childhood blob was made under
    (childhood.run_childhood calls reader.use_cast(FAMILY_CAST)): its target axis has 10 columns, the default cast's 8. The reader is module state, so
    this is called ONCE per process before any Learner is made, for every arm alike (the carried and the fresh and the rules arm), never between
    learners. A carried blob made under it does not load under the default cast (`load_blob` refuses on the shape of ac.U, never misaligns the columns)."""
    from lab.world2.world import FAMILY_CAST
    reader.use_cast(FAMILY_CAST)
    return reader.NT


def lab_option(o):
    """One typed Option as the lab's option row, or None when its verb is unmapped. Also returns the dropped feature keys."""
    verb = o.verb.replace("_", " ")
    if verb not in reader.VI:
        return None, ()
    t = o.role("target") or o.role("place")      # the voxel backend names a walk's place role "place"; the inn's walk to a room is target "room"
    target = "none" if t is None else (t.name if t.kind == "person" and t.name in reader.TI else "room" if t.kind == "place" else "none")
    f, dropped = {}, []
    for k, x in o.features:
        if k == "effort_J":                     # read by `Learner.terms` as the innate least-effort default, not a column of the reader
            continue
        if k in reader.KI or (k == "goal" and isinstance(x, dict)):   # the reader reads goal as a mapping goal name -> weight
            f[k] = x
        else:
            dropped.append(k)
    return dict(verb=verb, target=target, f=f, obj=(o.roles[0][1].name if o.roles else None)), tuple(dropped)


class Learner:
    """One body's learner: the lab Mind (its world model, actor and drive), read only."""

    def __init__(self, name, kind=None, seed=0, blob=None, **cfg):
        import pickle
        if kind is None:       # the kind the carried mind grew up with, else the default
            kind = pickle.loads(blob)["kind"] if blob is not None else "peasant"
        self.name, self.kind, self.seed = name, kind, seed
        self.mind = Mind(name, kind, seed, **{**ADULT, **B3U_CFG, **cfg})
        self.carried_from = None
        if blob is not None:
            self.carried_from = self.load_blob(blob)
        self.D = self.mind.D
        self.uw = {}                      # verb -> the learnable scalar actor weight of an unmapped verb (0 until it is first moved)
        self.unknown, self.unmapped, self.coarse = {}, {}, 0
        self.step, self._enc, self.sign0, self.learned, self.watched_n = None, None, {}, 0, 0

    def load_blob(self, blob):
        """Load a carried blob (lab Mind.dump, e.g. B3U's concerns="cn2" childhood) into THIS body. Mind.load asserts the blob's person name and kind are
        the learner's own, which holds in the inn (the blob of Jon goes into Jon) and fails in the room, where the three bodies are named by the room
        (A, B, C). So the blob is the carried MIND of the household: its weights go in whole, the body keeps its own name, and the kind (which sets the
        drive function D.D(kind)) is the kind the mind grew up with unless the caller named another. Nothing in the blob is dropped (every one of
        Mind.PARTS is set, the concerns object included: this slice reads the actor and the world model only, so the concerns part is carried and unused);
        the shapes are checked, and a blob whose matrices do not match this learner's raises, never silently misaligns. Returns (blob's name, blob's kind)."""
        import pickle
        d = pickle.loads(blob)
        src = (d["name"], d["kind"])
        parts = d["parts"]
        missing = set(self.mind.PARTS) - set(parts)
        if missing:
            raise ValueError(f"the carried blob lacks parts {sorted(missing)}")
        for key in ("wm", "ac"):                                     # every matrix of the world model and the actor-critic
            theirs, mine = parts[key], getattr(self.mind, key)
            for attr, a in vars(theirs).items():
                b = getattr(mine, attr, None)
                if isinstance(a, np.ndarray) and isinstance(b, np.ndarray) and a.shape != b.shape:
                    raise ValueError(f"carried {key}.{attr} has shape {a.shape}, this learner's is {b.shape}: not loaded (a B3U blob needs seam_adapter.use_family_cast() before the learner is made)")
        d["name"], d["kind"] = self.name, self.kind
        self.mind.load(pickle.dumps(d))
        return src

    def needs(self, seen):
        """The drive vector of the lab from the body's numbers (or the coarse words)."""
        D, v = self.D, np.zeros(self.D.ND)
        names = {d: i for i, d in enumerate(D.DRIVES)}
        if seen.body:
            for k, x in seen.body:
                if k == "hunger":
                    v[names["energy"]] = x
                elif k in names:
                    v[names[k]] = x
            if D.felt:
                v[names["energy"]] += D.felt_gain * (seen.need("felt_hunger", 0.0) or 0.0)
                v[names["thirst"]] += D.felt_gain * (seen.need("felt_thirst", 0.0) or 0.0)
        else:
            self.coarse += 1
            for word in seen.state.feels:
                if word in FEELS:
                    v[names[FEELS[word]]] = felt_level(word)
        return v

    def encode(self, seen):
        """(rows, Menu of the mapped options, their positions in the menu, need). Counts the unmapped verbs and dropped keys."""
        need, rows, pos, self._un = self.needs(seen), [], [], []
        for i, o in enumerate(seen.menu.options):
            r, dropped = lab_option(o)
            for k in dropped:
                self.unknown[k] = self.unknown.get(k, 0) + 1
            if r is None:
                self.unmapped[o.verb] = self.unmapped.get(o.verb, 0) + 1
                self._un.append((i, o.verb))
                continue
            rows.append(r)
            pos.append(i)
        menu = reader.encode(rows, need, extra=int(self.mind.use_dest)) if rows else None
        self._rh, self._dest = 0.0, np.zeros(len(rows))
        if menu is not None and self.mind.use_dest:
            self._fill_dest(rows, menu, need)
        self._enc = (rows, menu, pos)
        return rows, menu, pos, need

    def relief_at(self, goals, need):
        """The relief my own world model expects from what a destination advertises (`goals`: its goal columns), for my needs now (comment at GOAL_SERVES)."""
        best = 0.0
        for g, x in goals.items():
            if g in GOAL_SERVES and x:
                vs = serving_verbs(GOAL_SERVES[g])
                if vs:
                    m = reader.encode([dict(verb=v, target="none", f={}, obj=None) for v in vs], need, extra=int(self.mind.use_dest))
                    best = max(best, float(self.D.drop(self.kind, need, self.mind.wm.predict(m)).max()))
        return max(0.0, best)

    def _fill_dest(self, rows, menu, need):
        """mind.make_menu for the room: relief_here from the options that do not move me, relief_at(dest) in the last column of each walk that advertises a goal."""
        moves = [r["target"] == "room" for r in rows]
        here = [i for i, mv in enumerate(moves) if not mv]
        if self.mind.cfg["f1"]:
            self._rh = float(max(0.0, self.D.drop(self.kind, need, self.mind.wm.predict(menu))[here].max())) if here else 0.0
        for i, mv in enumerate(moves):
            if mv and any(g in GOAL_SERVES for g in rows[i]["f"]):
                menu.Z[i, -1] = self.relief_at({g: x for g, x in rows[i]["f"].items()}, need)

    def terms(self, seen):
        """{'actor': n numbers, 'world': n numbers, 'dest': n numbers (the destination's marginal relief, >= 0), 'effort': n numbers (the innate least-effort default, <= 0)} over the WHOLE typed menu (an unmapped option has its verb's scalar `uw` in the actor term, 0 until
        moved, and 0 in the world term: no row), and the mapped positions."""
        n = len(seen.menu.options)
        actor, world, dest = np.zeros(n), np.zeros(n), np.zeros(n)
        rows, menu, pos, need = self.encode(seen)
        for i, verb in self._un:
            actor[i] = self.uw.get(verb, 0.0)
        if rows:
            actor[pos] = self.mind.ac.scores(menu)
            world[pos] = self.mind.cfg["b_wm"] * self.D.drop(self.kind, need, self.mind.wm.predict(menu))
            if self.mind.use_dest:                 # mind.terms: b_dest x gamma**dur x relief_at(dest), the marginal credit when f1
                c = self.mind.cfg
                t = c["b_dest"] * self.mind.gamma_walk * menu.Z[:, -1]
                if c["f1"]:
                    t = np.where(t != 0.0, np.maximum(0.0, t - c["b_dest"] * self._rh), 0.0)
                dest[pos] = t
        effort = effort_score([dict(o.features).get("effort_J", 0.0) for o in seen.menu.options], world + dest)     # R = the b_wm-scaled world term + dest
        return dict(actor=actor, world=world, dest=dest, effort=effort), pos, need

    def tau(self, need):
        c = self.mind.cfg
        return self.mind.tau / (1.0 + c["f4_k"] * float(self.D.D(self.kind, need))) if c["f4"] and not c["b3_bugs"] else self.mind.tau

    def probs(self, seen):
        T, pos, need = self.terms(seen)
        z = (T["actor"] + T["world"] + T["dest"] + T["effort"]) / self.tau(need)
        z = z - z.max()
        p = np.exp(z)
        return T, p / p.sum(), need

    # ------------------------------------------------------------ learning (slice 5)
    def state_vec(self, need):
        """The critic's state: bias, the needs, their weighted errors (drives2.Drives2.state); the inn's room, crowd, danger, wealth, clock and felt-depletion
        channels are 0 in the room (no such quantity is read)."""
        D, nd = self.D, self.D.ND
        s = np.zeros(D.SDIM)
        s[0] = 1.0
        s[1:1 + nd] = need
        s[1 + nd:1 + 2 * nd] = D.errors(self.kind, need)
        return s

    def open_step(self, p, i, need, t):
        """Remember the pick just made from `probs` (which ran `encode` on this seen): typed menu position `i`, probabilities `p` over the whole menu, the
        needs and the time `t` (seconds). An unmapped pick has no row in the lab menu: a = None (the critic still learns, the world model and actor cannot)."""
        rows, menu, pos = self._enc
        a = pos.index(i) if i in pos else None
        pi = np.asarray(p, float)[pos] if rows else np.zeros(0)
        un = tuple(v for _, v in self._un)                                           # the unmapped options, in menu order: their verbs, probabilities and the pick
        pu = np.asarray(p, float)[[j for j, _ in self._un]] if self._un else np.zeros(0)
        ku = next((k for k, (j, _) in enumerate(self._un) if j == i), -1)
        E = float(self.D.D(self.kind, need))
        self.step = dict(menu=menu, a=a, pi=pi, need=np.array(need, float), E=E, s=self.state_vec(need), t=float(t),
                         act=reader.key(rows[a]) if a is not None else None, u=(un, pu, ku))
        self.mind.decisions += 1

    def close_step(self, need1, t1, terminal=False):
        """Close the open step against the needs now (Mind.learn, traces off). Returns a typed delta (dict) or None when no step is open."""
        st = self.step
        if st is None:
            return None
        m, D = self.mind, self.D
        r = D.reward(st["E"], float(D.D(self.kind, need1)))            # the drop of the drive: the only reward
        s1 = self.state_vec(need1)
        dt = max(1, int(round((t1 - st["t"]) / TURN_S)))
        err = None
        if st["a"] is not None:
            err = m.wm.update(st["menu"].v[st["a"]], st["menu"].Z[st["a"]], np.asarray(need1, float) - st["need"])
        delta = m.ac.delta(r, st["s"], s1, dt, terminal)
        m.ac.critic_update(st["s"], delta)
        self.actor_update(st["menu"], st["a"], st["pi"], st["u"], delta)
        m.ep.tonight.append((st["menu"], st["a"], st["pi"], st["s"], s1, r, dt, terminal, "room", st["act"], st["u"]))
        self.step = None
        self.learned += 1
        return dict(kind="learn", who=self.name, r=float(r), delta=float(delta), dt=dt, terminal=bool(terminal), mapped=st["a"] is not None,
                    wm_err=None if err is None else float(err))

    def actor_update(self, menu, a, pi, u, delta, scale=1.0):
        """The TD actor rule over the whole typed menu. `menu`, `a`, `pi`: the mapped options (a None for an unmapped pick; pi the probabilities of
        the mapped options over the whole menu). `u` = (verbs, probabilities, pick index or -1) of the unmapped options. A mapped pick: exactly
        `ActorCritic.actor_update`. An unmapped pick: the mapped options lose lr delta pi_b (no option of theirs was picked). Every unmapped verb's
        scalar moves along grad log pi: lr delta (1[picked] - pi of its option)."""
        ac = self.mind.ac
        if a is not None:
            ac.actor_update(menu, a, pi, delta, scale)
        elif menu is not None:
            lr = scale * ac.lr_a * delta
            np.add.at(ac.W, menu.v, -lr * pi[:, None] * menu.Z)
            np.add.at(ac.U, (menu.v, menu.t), -lr * pi)
        verbs, pu, k = u
        lr = scale * ac.lr_a * delta
        for j, v in enumerate(verbs):
            self.uw[v] = self.uw.get(v, 0.0) + lr * ((1.0 if j == k else 0.0) - float(pu[j]))

    def replay(self):
        """Mind.replay (the largest |delta| steps again at replay_scale: critic, actor, habit if K), over every step of the day including the unmapped
        picks. With no unmapped option in a menu this is Mind.replay to the bit (a test)."""
        m, c = self.mind, self.mind.cfg
        steps = m.ep.tonight
        d = [abs(m.ac.delta(r, s0, s1, dt, term)) for (_, _, _, s0, s1, r, dt, term, _, _, _) in steps]
        k = max(1, int(round(c["replay"] * len(steps))))
        for j in sorted(range(len(steps)), key=lambda i: -d[i])[:k]:
            menu, a, pi, s0, s1, r, dt, term, room, act, u = steps[j]
            delta = m.ac.delta(r, s0, s1, dt, term)
            m.ac.critic_update(s0, delta, c["replay_scale"])
            self.actor_update(menu, a, pi, u, delta, c["replay_scale"])
            if "K" in m.mods and act is not None:
                m.habit.update(room, [act], act, c["replay_scale"])

    def night_end(self):
        """The day's replay (the inn's night): the largest |delta| steps again at replay_scale. The open step stays open."""
        m = self.mind
        if "E" in m.mods and m.ep.tonight:
            self.replay()
        m.ep.tonight = []

    def watch(self, verb, s0, s1, age=ADULT_AGE):
        """The watch update of Mind._learn_watched with watch_icpt: another's act `verb` and the change in its signs (dicts with hunger, thirst and
        optionally hurt and fear) teach the world model at weight watch_weight(age), on the intercept only. Returns True if it wrote."""
        m, c = self.mind, self.mind.cfg
        if verb not in reader.VI:
            return False
        nd = self.D.ND
        dv, mask = np.zeros(nd), np.zeros(nd)
        for d, key in ((IE, "hunger"), (IT, "thirst")):
            if key in s0 and key in s1:
                dv[d], mask[d] = s1[key] - s0[key], 1.0
        sf0, sf1 = max(s0.get("hurt", 0.0), s0.get("fear", 0.0)), max(s1.get("hurt", 0.0), s1.get("fear", 0.0))
        dv[1], mask[1] = sf1 - sf0, 1.0
        wt = c["w_obs"] if not c["watch_age"] else watch_weight(age)
        if wt <= 0.0:
            return False
        z = np.zeros(self.mind.zdim)
        z[0] = 1.0                                                    # watch_icpt: the intercept only
        m.wm.update(reader.VI[verb], z, dv, scale=min(1.0, wt), mask=mask)
        m.watched += 1
        self.watched_n += 1
        return True

    def observe_others(self, now, acts, t):
        """Mind._watch: `now` {other: signs read now}; `acts` {other: [verbs done by it since my last decision]}. An other whose act is the only one in the
        interval and whose signs I read last time (at most WATCH_WINDOW_TURNS ago) is learned from; then every reading is kept."""
        for X, vs in acts.items():
            if len(vs) == 1 and X in now and X in self.sign0:
                t0, s0 = self.sign0[X]
                if t - t0 <= WATCH_WINDOW_TURNS * TURN_S:
                    self.watch(vs[0], s0, now[X])
        self.sign0.update({X: (t, sg) for X, sg in now.items()})


def reading(seed, tick, observer, target, state):
    """A body's reading of another's signs (lab/world2 perceived_need: noise sd SIGN_NOISE, clipped to 0..1; expressiveness and acuity 1). The noise is a
    function of (seed, tick, observer, target), so a reading repeats."""
    r = random.Random(f"sign/{seed}/{tick}/{observer}/{target}")
    return {k: min(1.0, max(0.0, v + r.gauss(0.0, SIGN_NOISE))) for k, v in state.items()}


class Household:
    """A `TypedChooser`: one `Learner` per body, made on its first request. `blobs`: {who: bytes} carried (Mind.dump). Learning is off."""
    name = "learner"

    def __init__(self, seed=0, kinds=None, blobs=None, learn=False, clock=None, observer=None, **cfg):
        """`learn`: close each body's step at its next decision (slice 5). `clock()`: the engine's tick now (required with learn). `observer(who)`: optional,
        returns ({other: signs now}, {other: [verbs of the acts of others since who's last call]}) for the watch update."""
        self.seed, self.kinds, self.blobs, self.cfg = seed, dict(kinds or {}), dict(blobs or {}), cfg
        self.learn, self.clock, self.observer = bool(learn), clock, observer
        assert not learn or clock is not None, "learning needs the clock"
        self.agents, self.log, self.model_calls = {}, [], 0

    def agent(self, who):
        if who not in self.agents:
            self.agents[who] = Learner(who, self.kinds.get(who), self.seed, self.blobs.get(who), **self.cfg)
        return self.agents[who]

    def decide(self, req, seen):
        a = self.agent(req.who)
        t = self.clock() * TICK_S if self.learn else None
        if self.learn:                      # the step that ends here is learned from BEFORE this pick is scored (Agent.decide: learn, then pick)
            c0 = a.coarse
            need0 = a.needs(seen)
            a.coarse = c0
            if self.observer is not None:
                now, acts = self.observer(req.who)
                a.observe_others(now, acts, t)
            d = a.close_step(need0, t)
            if d is not None:
                d["t"] = int(self.clock())
                self.log.append(d)
        T, p, need = a.probs(seen)
        p = tuple(float(x) for x in p)
        rng = np.random.default_rng(seed_of(self.seed, req.who, req.id))
        i = int(rng.choice(len(p), p=np.asarray(p)))
        o = seen.menu.options[i]
        if self.learn:
            a.open_step(p, i, need, t)
        self.log.append(dict(kind="pick", request=req.id, who=req.who, key=o.key, pick=i, p=p[i],
                             terms={k: [round(float(x), 9) for x in v] for k, v in T.items()}, need=[round(float(x), 9) for x in need]))
        return Decision(req.id, i, self.name, p)

    def average(self, req):
        return None

    def finish(self, who, body=None, terminal=True):
        """A body that is dead: close its open step against its last body numbers `body` (Seen.body pairs; none: the needs it had at the pick, reward 0),
        terminal."""
        a = self.agents.get(who)
        if a is None or a.step is None:
            return None
        from src.mind.api import SelfState
        need = a.step["need"] if not body else a.needs(Seen(None, SelfState(who), tuple(body)))
        d = a.close_step(need, self.clock() * TICK_S, terminal)
        if d is not None:
            d["t"] = int(self.clock())
            self.log.append(d)
        return d

    def drop(self, who):
        """A body that LEFT the room (addendum 3): its open step is dropped, never learned from (the time after the exit is excluded). Logged as a typed delta."""
        a = self.agents.get(who)
        if a is None or a.step is None:
            return None
        a.step = None
        d = dict(kind="drop", who=who, t=int(self.clock()) if self.clock is not None else None)
        self.log.append(d)
        return d

    def night_end(self):
        """The end of a room-day: every body's replay."""
        for a in self.agents.values():
            a.night_end()

    def save(self):
        return {who: a.mind.dump() for who, a in self.agents.items()}
