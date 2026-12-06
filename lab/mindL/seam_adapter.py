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

Zero model calls: nothing here imports a model library; `model_calls` stays 0 and a test checks it. Every pick is appended to `log` as a typed delta
(a plain dict with kind "pick").
"""
from __future__ import annotations

import zlib

import numpy as np

from lab.mindL import reader
from lab.mindL.mind import Mind
from src.mind.api import Decision
from src.mind.choosers import seed_of
from src.mind.seam import Seen

# THE B3U MIND (PASS_RULE_B3U.txt, b3u.py CFG): FIX2 + f3_keep + f3_neg + f4_k = 0 + watch_icpt; nothing else added.
B3U_CFG = dict(f1=True, f2=True, f3=True, f4=True, f5=True, f3_keep=True, f3_neg=True, f4_k=0.0, watch_icpt=True)
# the adult learner's option set (childhood.LEARNER without concerns), so a carried blob has the same matrices
ADULT = dict(drives2="SCBDW", d2={"dial": True}, watch_age=True, taste=True, concerns=False)
THRESHOLD = 0.6            # the catalog's "above" for hunger and thirst (src/mind/data/verbs.yaml)
FEELS = {"hungry": "energy", "thirsty": "thirst"}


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
        self.unknown, self.unmapped, self.coarse = {}, {}, 0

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
                    v[names[FEELS[word]]] = THRESHOLD
        return v

    def encode(self, seen):
        """(rows, Menu of the mapped options, their positions in the menu, need). Counts the unmapped verbs and dropped keys."""
        need, rows, pos = self.needs(seen), [], []
        for i, o in enumerate(seen.menu.options):
            r, dropped = lab_option(o)
            for k in dropped:
                self.unknown[k] = self.unknown.get(k, 0) + 1
            if r is None:
                self.unmapped[o.verb] = self.unmapped.get(o.verb, 0) + 1
                continue
            rows.append(r)
            pos.append(i)
        menu = reader.encode(rows, need, extra=int(self.mind.use_dest)) if rows else None
        return rows, menu, pos, need

    def terms(self, seen):
        """{'actor': n numbers, 'world': n numbers} over the WHOLE typed menu (an unmapped option has 0 in both), and the mapped positions."""
        n = len(seen.menu.options)
        actor, world = np.zeros(n), np.zeros(n)
        rows, menu, pos, need = self.encode(seen)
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


class Household:
    """A `TypedChooser`: one `Learner` per body, made on its first request. `blobs`: {who: bytes} carried (Mind.dump). Learning is off."""
    name = "learner"

    def __init__(self, seed=0, kinds=None, blobs=None, **cfg):
        self.seed, self.kinds, self.blobs, self.cfg = seed, dict(kinds or {}), dict(blobs or {}), cfg
        self.agents, self.log, self.model_calls = {}, [], 0

    def agent(self, who):
        if who not in self.agents:
            self.agents[who] = Learner(who, self.kinds.get(who), self.seed, self.blobs.get(who), **self.cfg)
        return self.agents[who]

    def decide(self, req, seen):
        a = self.agent(req.who)
        T, p, need = a.probs(seen)
        p = tuple(float(x) for x in p)
        rng = np.random.default_rng(seed_of(self.seed, req.who, req.id))
        i = int(rng.choice(len(p), p=np.asarray(p)))
        o = seen.menu.options[i]
        self.log.append(dict(kind="pick", request=req.id, who=req.who, key=o.key, pick=i, p=p[i],
                             terms={k: [round(float(x), 9) for x in v] for k, v in T.items()}, need=[round(float(x), 9) for x in need]))
        return Decision(req.id, i, self.name, p)

    def average(self, req):
        return None

    def save(self):
        return {who: a.mind.dump() for who, a in self.agents.items()}
