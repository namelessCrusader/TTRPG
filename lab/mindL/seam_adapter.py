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
                              request id), so it does not depend on the requests before it. The terms of habit, valence, partner, episodic, curiosity and
                              the destination are NOT in this slice (they read per-room and per-person state the link does not give yet). Learning is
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
    t = o.role("target")
    target = "none" if t is None else (t.name if t.kind == "person" and t.name in reader.TI else "room" if t.kind == "place" else "none")
    f, dropped = {}, []
    for k, x in o.features:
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
        self._enc = (rows, menu, pos)
        return rows, menu, pos, need

    def terms(self, seen):
        """{'actor': n numbers, 'world': n numbers} over the WHOLE typed menu (an unmapped option has its verb's scalar `uw` in the actor term, 0 until
        moved, and 0 in the world term: no row), and the mapped positions."""
        n = len(seen.menu.options)
        actor, world = np.zeros(n), np.zeros(n)
        rows, menu, pos, need = self.encode(seen)
        for i, verb in self._un:
            actor[i] = self.uw.get(verb, 0.0)
        if rows:
            actor[pos] = self.mind.ac.scores(menu)
            world[pos] = self.mind.cfg["b_wm"] * self.D.drop(self.kind, need, self.mind.wm.predict(menu))
        return dict(actor=actor, world=world), pos, need

    def tau(self, need):
        c = self.mind.cfg
        return self.mind.tau / (1.0 + c["f4_k"] * float(self.D.D(self.kind, need))) if c["f4"] and not c["b3_bugs"] else self.mind.tau

    def probs(self, seen):
        T, pos, need = self.terms(seen)
        z = (T["actor"] + T["world"]) / self.tau(need)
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
