"""MVP-1 runner (PASS_RULE_MVP1.txt + addendum 1 + addendum 2 + addendum 3 + addendum 4, 2026-12-13): the one-room voxel transfer test, three arms, resumable by seed and day.

    # pure lab code (lab/.venv/bin/python): the inn blobs of a seed that B3U did not run (the three persons the carried arm takes)
    PYTHONHASHSEED=0 PYTHONPATH=. MEM_CAP=1500M flock lab/lab.lock nice -n 19 /home/nisargparikh/.cache/mark1-build/cap.sh lab/.venv/bin/python lab/mindL/mvp1_run.py blobs 10 17 18
    # anything that imports src/voxel (python3)
    ... python3 lab/mindL/mvp1_run.py arm SEED ARM [--days 6] [--day-turns 288] [--tag T] [--mechanics-only]   one (seed, arm), resumes from its last day
    ... python3 lab/mindL/mvp1_run.py seed SEED [...]                      the three arms of a seed one after the other
    ... python3 lab/mindL/mvp1_run.py run [--seeds 11-20] [--par 4]        N seeds as parallel processes, each under MEM_CAP (default 1500M); take lab.lock around THIS call
    ... python3 lab/mindL/mvp1_run.py status | check | outcomes [--tag T]   outcomes: LOST, LEFT and stayed per (seed, arm)

WHAT A RUN DOES. Every (seed, arm) builds the room (lab/mindL/mvp1_room), gives it the engine's slow-time scheduler and the sealed-air region as the engine's
own bench does, links the mind with the Rules chooser for a warm-up, and advances to the first multiple of the quiet-wait grid (12,000 ticks = 300 s): that
tick t0 is the START of room-day 1 and the start state is the same in the three arms. At t0 the arm's chooser is attached:
    carried  lab/mindL/seam_adapter.Household, B3U blob per body (body i = i-th of b2.PEOPLE[:3]), learning ON
    fresh    the same, empty weights, the same kinds, learning ON
    rules    src/mind Rules(seed), no learning
all behind the chooser seam (Seam(Tap(typed))). From t0 the world is advanced in whole turns of 300 s (slowtime.advance(approx=True)); a room-day is 288 turns
(--day-turns shrinks it for the mechanics check only). After each turn the runner reads the engine's typed events and the bodies' numbers (Probe); after each
day it replays the learners' day (Household.night_end), writes `day_NN.json` and a checkpoint (the world, the policy and mind, the household, the probe),
by write-then-rename. A crashed run resumes from the last checkpoint of that (seed, arm).

WHAT IT REFUSES (addendum 2 section 6). `--mechanics-only` waives (a) only, marks every file "judged": false.
  (a) E42 (satiety) has not landed: src/voxel/digestion.py does not name E42.
  (b) src/voxel or src/mind is not clean at the HEAD commit (checked without git: the loose commit and tree objects against the working files' blob hashes),
      or the repository holds packed objects the runner cannot read, or the commit is not the commit of the run's first file (results/run_commit.txt).

WHAT IT RECORDS per day (the measures of the pass rule): per turn end and per decision the continuous thirst and hunger of each body; per turn end the deficit
(percent of body mass and of total body water), water held, bladder, gut water, glycogen, fat, lean, the engine's energy books, alive, awake, the stores' grams;
the typed events 'drinks'/'eats' (grams, result, the signal at the decision that started the act), 'faints' (why), 'dies'; every pick (a typed delta) and every
learning step; the weights' summary; wall seconds and fine ticks. First-relief time T1, LOST, waste, X are computed from these by the report, never here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pickle
import subprocess
import sys
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

from src.mind.seam import Blind  # noqa: E402

WORK = Path(os.environ.get("MARK1_WORK") or os.path.expanduser("~/.cache/mark1-build"))
SCR = WORK / "mvp1"
RES = ROOT / "lab" / "results" / "mindL6" / "MVP1"
B3U_CH = WORK / "mindL6" / "B3U" / "childhoods"
CAP_SH = str(WORK / "cap.sh")
RULE = "PASS_RULE_MVP1 + addendum 1 (2026-12-06) + addendum 2 (2026-12-10) + addendum 3 (PASS_RULE_MVP1_addendum3_2026-12-13.txt) + addendum 4 (PASS_RULE_MVP1_addendum4_2026-12-13.txt: the effort form of section 2 superseded)"
SEEDS = tuple(range(11, 21))
SMOKE_SEED = 10
ARMS = ("carried", "fresh", "rules")
TURN_TICKS = 12000                 # mindlink.WAIT_GRAIN_TICKS: 300 s
DAY_TURNS = 288                    # 86,400 s a room-day
PERSONS = ("Jon", "Mara", "Pip")   # lab/mindL/b2.PEOPLE[:3]: carried body i (A, B, C) takes person i
CHECK_DIRS = ("src/voxel", "src/mind")
SIGNS = ("hunger", "thirst", "hurt")      # what one body reads of another (lab/world2 perceived_need): hurt = the other's safety number (addendum 3)
TICK_S = 0.025
RULES_HOOK = True                  # the rules arm's pick record (RulesLog); False is the arm as it was, for the bit-identity proof


class RefuseRun(RuntimeError):
    """A pre-run check failed: no arm starts and nothing is judged."""


# ================================================================== the engine commit and the cleanliness check (no git)
def read_commit(root=ROOT):
    """The commit .git/HEAD names (HEAD, then the ref file or packed-refs); git itself is never run."""
    head = (Path(root) / ".git" / "HEAD").read_text().strip()
    if not head.startswith("ref:"):
        return head
    ref = head.split(None, 1)[1]
    p = Path(root) / ".git" / ref
    if p.exists():
        return p.read_text().strip()
    for line in (Path(root) / ".git" / "packed-refs").read_text().splitlines():
        if line.strip().endswith(ref):
            return line.split()[0]
    raise RefuseRun(f"cannot resolve {ref}")


def _loose(root, sha):
    p = Path(root) / ".git" / "objects" / sha[:2] / sha[2:]
    if not p.exists():
        raise RefuseRun(f"git object {sha} is not a loose object (packed repository): cleanliness of {CHECK_DIRS} cannot be proved without running git")
    raw = zlib.decompress(p.read_bytes())
    hdr, body = raw.split(b"\0", 1)
    return hdr.split()[0].decode(), body


def _tree(root, sha):
    kind, body = _loose(root, sha)
    assert kind == "tree", (sha, kind)
    out, i = {}, 0
    while i < len(body):
        j = body.index(b" ", i)
        k = body.index(b"\0", j)
        mode, name, h = body[i:j].decode(), body[j + 1:k].decode(), body[k + 1:k + 21].hex()
        out[name] = (mode, h)
        i = k + 21
    return out


def _flatten(root, tree_sha, prefix=""):
    flat = {}
    for name, (mode, h) in _tree(root, tree_sha).items():
        if mode.startswith("40"):
            flat.update(_flatten(root, h, prefix + name + "/"))
        elif not mode.startswith("12"):                      # a symlink is not read
            flat[prefix + name] = h
    return flat


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def clean_report(root=ROOT, dirs=CHECK_DIRS):
    """{'commit', 'clean', 'modified': [...], 'missing': [...], 'untracked': [...]} for the working files of `dirs` against the HEAD commit's tree."""
    root = Path(root)
    commit = read_commit(root)
    kind, body = _loose(root, commit)
    assert kind == "commit"
    tree = next(line.split()[1] for line in body.decode(errors="replace").splitlines() if line.startswith("tree "))
    flat = _flatten(root, tree)
    mod, miss, untr = [], [], []
    for d in dirs:
        want = {k: v for k, v in flat.items() if k.startswith(d + "/")}
        for k, h in want.items():
            f = root / k
            if not f.exists():
                miss.append(k)
            elif blob_sha(f.read_bytes()) != h:
                mod.append(k)
        for f in (root / d).rglob("*.py"):
            rel = f.relative_to(root).as_posix()
            if "__pycache__" not in rel and rel not in want:
                untr.append(rel)
    return dict(commit=commit, clean=not (mod or miss or untr), modified=sorted(mod), missing=sorted(miss), untracked=sorted(untr))


def e42_landed(root=ROOT):
    """E42 (pre-absorptive satiety) is named in digestion.py, as the wave-16 changes name their numbers there (E38 is)."""
    return "E42" in (Path(root) / "src" / "voxel" / "digestion.py").read_text()


def ready(mechanics_only, tag):
    """The pre-run checks of addendum 2 section 6. Returns {'commit': ..., 'e42': bool}; raises RefuseRun."""
    rep = clean_report()
    if not rep["clean"]:
        raise RefuseRun(f"src is not clean at {rep['commit']}: modified {rep['modified']}, missing {rep['missing']}, untracked {rep['untracked']}")
    e42 = e42_landed()
    if not e42 and not mechanics_only:
        raise RefuseRun("E42 (satiety) has not landed: src/voxel/digestion.py does not name it (addendum 2 section 6 (a))")
    if tag == "runs" and not mechanics_only:
        RES.mkdir(parents=True, exist_ok=True)
        f = RES / "run_commit.txt"
        if f.exists() and f.read_text().strip() != rep["commit"]:
            raise RefuseRun(f"the run's first commit is {f.read_text().strip()}, HEAD is {rep['commit']}: one commit for all arms and seeds")
        if not f.exists():
            f.write_text(rep["commit"] + "\n")
    return dict(commit=rep["commit"], e42=e42)


# ================================================================== the inn blobs
def blob_file(seed, person):
    return B3U_CH / f"childU_{seed}_{person.replace(' ', '_')}_30.pkl"


def have_blobs(seed):
    return all(blob_file(seed, p).exists() for p in PERSONS)


def make_blobs(seed):
    """The B3U childhood of the three persons the carried arm takes (b3u.make_childhoods' own call, same constants), cached; for a seed B3U did not run."""
    from lab.mindL import b3u, childhood as C
    b3u.CHT.mkdir(parents=True, exist_ok=True)
    for p in PERSONS:
        t0 = time.perf_counter()
        r = C.run_childhood(seed, p, b3u.CN, learner_cfg=b3u.CHILD_CFG, tag=b3u.TAG, teach=True, wflags=("drives2", "body2"), scr=b3u.CHT)
        print(f"childhood seed {seed} {p}: {r['seconds']} s (this call {time.perf_counter() - t0:.0f} s)", flush=True)


def load_blobs(seed):
    """[(blob bytes, kind)] for bodies A, B, C."""
    out = []
    for p in PERSONS:
        d = pickle.loads(blob_file(seed, p).read_bytes())
        out.append((d["blob"], pickle.loads(d["blob"])["kind"]))
    return out


# ================================================================== what is recorded
class Clock:
    """The engine's tick, picklable (a lambda would not be)."""

    def __init__(self, w):
        self.w = w

    def __call__(self):
        return self.w.tick


class Probe:
    """Reads the engine's typed events and the bodies' numbers; keeps the day's records."""

    def __init__(self, room, seed):
        self.room, self.w, self.seed = room, room["w"], seed
        self.persons = room["persons"]
        self.names = {str(p["pid"]): p["name"] for p in self.persons}
        self.ptr = self.w.events.next_id - 1
        self.gaps = 0
        self.gap_rows = 0
        self.last = {}                 # who -> the body numbers at its last decision
        self.acts = []                 # (tick, who, 'drink'|'eat'): intake acts done, for the watch update
        self.obs_ptr = {}
        self.dead_done = set()
        self.arrived = {}              # who -> the tick of its 'arrives' event (it reached the exit)
        self.left = {}                 # who -> the tick it LEFT the room (exact when the event was read, else the turn end that showed safe); kept for the whole run
        self.left_done = set()
        self.new_day()

    def new_day(self):
        self.turns, self.picks, self.intake, self.faints, self.dies = [], [], [], [], []
        self.series = {who: [] for who in self.names}

    # ---- the events
    def drain(self):
        evs = self.w.events.since(self.ptr)
        if not evs:
            return
        if evs[0].id != self.ptr + 1:
            self.gaps += 1
            self.gap_rows += evs[0].id - self.ptr - 1
        self.ptr = evs[-1].id
        for e in evs:
            v = e.verb
            if v in ("drinks", "eats"):
                who = str(e.actor)
                self.intake.append(dict(tick=e.tick, who=who, verb=v, result=e.result, g=float(dict(e.data).get("g", 0.0)),
                                        sig=self.last.get(who)))
                if e.result in ("drank", "ate"):
                    self.acts.append((e.tick, who, "drink" if v == "drinks" else "eat"))
            elif v == "arrives":
                self.arrived[str(e.actor)] = e.tick
            elif v == "faints":
                self.faints.append(dict(tick=e.tick, who=str(e.actor), why=e.why))
            elif v == "dies":
                self.dies.append(dict(tick=e.tick, who=str(e.actor), cause=e.why, text=e.text))

    # ---- the numbers
    def numbers(self, p):
        from src.voxel import digestion as DG, mindlink as MLINK
        st = p["heat"]["stores"] if p.get("heat") else None
        if st is None:
            return None
        sig = DG.signals(st)
        gut = sum(it["water0"] * it["rem"] for it in st["gut"]) + st["si"].get("water", 0.0)
        b = st["books"]
        rest, safety = MLINK.body_feels(p, self.w.tick)
        return [round(float(sig["thirst"]), 9), round(float(sig["hunger"]), 9), float(DG.deficit_pct(st)), float(DG.deficit_tbw_pct(st)), float(st["water_ml"]),
                float(st["bladder_ml"]), float(gut), float(st["glyc_g"]), float(st["fat_g"]), float(st["lean_g"]), float(b["GE_in"]), float(b["heat_J"]),
                float(b["urine_J"]), float(b["faeces_J"]), int(bool(p["alive"])), int(bool(p["awake"])),
                round(rest, 9), round(safety, 9), int(bool(p.get("safe")))]

    TURN_COLS = ("thirst", "hunger", "deficit_pct", "deficit_tbw_pct", "water_ml", "bladder_ml", "gut_water_ml", "glyc_g", "fat_g", "lean_g",
                 "GE_in_J", "heat_J", "urine_J", "faeces_J", "alive", "awake", "rest", "safety", "safe")

    def turn_end(self):
        self.drain()
        row = []
        for p in self.persons:
            n = self.numbers(p)
            row.append(n)
            who = str(p["pid"])
            if p.get("safe") and who not in self.left:       # LEFT: the body reached the exit (the engine's `safe`); its tick, from the event if read
                self.left[who] = int(self.arrived.get(who, self.w.tick))
            if n is not None:
                self.series[who].append([self.w.tick, n[0], n[1]])
        self.turns.append([self.w.tick, row, float(self.w.stores_owned()["g"])])

    def pick(self, who, seen, decision):
        o = seen.menu.options[decision.pick]
        b = dict(seen.body)
        self.last[who] = dict(b)
        self.picks.append([self.w.tick, who, o.verb, o.key, round(float(decision.probs[decision.pick]), 6), b.get("thirst"), b.get("hunger"),
                           b.get("rest"), b.get("safety")])
        self.series[who].append([self.w.tick, b.get("thirst"), b.get("hunger")])

    # ---- what the watch update reads (the other bodies' signs, as the lab's perceived_need)
    def observer(self, who):
        from lab.mindL import seam_adapter as SA
        from src.voxel import mindlink as MLINK
        k = self.obs_ptr.get(who, 0)
        acts = {}
        for (_t, x, verb) in self.acts[k:]:
            if x != who:
                acts.setdefault(x, []).append(verb)
        self.obs_ptr[who] = len(self.acts)
        now = {}
        for q in self.persons:
            x = str(q["pid"])
            n = self.numbers(q) if x != who and q["alive"] and q["awake"] and not q.get("safe") else None
            if n is not None:
                now[x] = SA.reading(self.seed, self.w.tick, who, x, dict(zip(SIGNS, (n[1], n[0], MLINK.body_feels(q, self.w.tick)[1]))))
        return now, acts


class Tap:
    """A typed chooser that records every decision and passes it to the arm's own chooser (the seam's `decide`)."""

    def __init__(self, inner, probe):
        self.inner, self.probe, self.name = inner, probe, inner.name

    def decide(self, req, seen):
        self.probe.drain()                    # events so far belong to the body's previous pick
        d = self.inner.decide(req, seen)
        self.probe.pick(req.who, seen, d)
        return d

    def average(self, req):
        f = getattr(self.inner, "average", None)
        return f(req) if f else None


class RulesLog(Blind):
    """The rules arm's typed chooser with the household's pick record (w24/e52, N27): `log` gets the same {"kind": "pick", ...} rows the mind
    arms' Household writes (request, who, key, pick, p), so a driver that counts picks through `run.household.log` counts this arm too.
    LOGGING ONLY: the decision is the rules chooser's own object, returned untouched, so the arm's trajectory is the same with or without it.
    It stands in for the household in `Run` (finish, drop, night_end do nothing: a rules body learns nothing); `rules_only` keeps `weights()` at None."""
    rules_only = True

    def __init__(self, chooser, clock):
        super().__init__(chooser)
        self.log, self.agents, self.clock = [], {}, clock

    def decide(self, req, seen):
        d = super().decide(req, seen)
        o = seen.menu.options[d.pick]
        self.log.append(dict(kind="pick", request=req.id, who=req.who, key=o.key, pick=d.pick, p=float(d.probs[d.pick]) if d.probs else None, t=int(self.clock())))
        return d

    def finish(self, who, body=None, terminal=True):
        return None

    def drop(self, who):
        return None

    def night_end(self):
        return None


# ================================================================== one (seed, arm)
class Run:
    """Everything one (seed, arm) holds; this object is what a checkpoint pickles."""

    def __init__(self, seed, arm, day_turns):
        self.seed, self.arm, self.day_turns, self.day = seed, arm, day_turns, 0
        self.household = None

    # ---- build
    def build(self):
        from lab.mindL import mvp1_room as R, seam_adapter as SA
        from src.mind.choosers import Rules
        from src.mind.loop import Mind, MindConfig
        from src.mind.seam import Blind, Seam
        from src.voxel import mindlink, slowtime as ST
        from src.voxel.airsink_world import RegionSink
        SA.use_family_cast()
        room = R.build(seed=self.seed, n_bodies=3)
        R.settle(room)
        w = room["w"]
        w.slow = ST.Scheduler()
        k = R.WALL
        w.airsink = RegionSink(w, (slice(k, R.NX - k), slice(R.OUT_Y + k, R.NY - k), slice(1, 1 + R.IN_Z)))
        w.attention = "onset"
        pol = mindlink.link(w, mind=Mind(MindConfig(seed=self.seed)))
        pol.mind.npc = Rules(0, argmax=True)                 # the same warm-up chooser in every arm
        w.policy = pol
        for _ in range(200):
            w.step()
        self.t0 = -(-w.tick // TURN_TICKS) * TURN_TICKS      # the first grid tick: the START of room-day 1
        ST.advance(w, self.t0 - w.tick, approx=True, sched=w.slow)
        assert w.tick == self.t0, (w.tick, self.t0)
        self.room, self.w, self.pol = room, w, pol
        self.probe = Probe(room, self.seed)
        pids = [str(p["pid"]) for p in room["persons"]]
        if self.arm == "rules":
            typed = Blind(Rules(self.seed))
            if RULES_HOOK:
                self.household = typed = RulesLog(Rules(self.seed), Clock(w))
        else:
            blobs = load_blobs(self.seed)
            kinds = {pid: blobs[i][1] for i, pid in enumerate(pids)}
            carried = {pid: blobs[i][0] for i, pid in enumerate(pids)} if self.arm == "carried" else {}
            self.household = typed = SA.Household(seed=self.seed, kinds=kinds, blobs=carried, learn=True, clock=Clock(w), observer=self.probe.observer)
        pol.mind.npc = Seam(Tap(typed, self.probe))
        self.stats = dict(wall_s=0.0, stepped=0, jumped=0, turns=0, halts={})
        return self

    # ---- advance
    def turn(self):
        t = time.perf_counter()
        target = self.t0 + (self.stats["turns"] + 1) * TURN_TICKS
        from src.voxel import slowtime as ST
        rep = ST.advance(self.w, target - self.w.tick, approx=True, sched=self.w.slow)
        self.stats["wall_s"] += time.perf_counter() - t
        self.stats["stepped"] += rep.stepped
        self.stats["jumped"] += rep.jumped
        self.stats["halts"][rep.halted_by] = self.stats["halts"].get(rep.halted_by, 0) + 1
        self.stats["turns"] += 1
        if self.w.tick != target:
            self.stats["off_grid"] = self.stats.get("off_grid", 0) + 1
        self.probe.turn_end()
        if self.household is not None:                       # a body that died closes its step, terminal
            for p in self.room["persons"]:
                who = str(p["pid"])
                if not p["alive"] and who not in self.probe.dead_done:
                    self.probe.dead_done.add(who)
                    self.household.finish(who, self.pol.backend.body(who) if hasattr(self.pol.backend, "body") else None, terminal=True)
            for who in self.probe.left:                      # a body that LEFT: the time after the exit is not learned from (its open step is dropped)
                if who not in self.probe.left_done:
                    self.probe.left_done.add(who)
                    self.household.drop(who)

    def run_day(self):
        s0 = dict(self.stats, halts=dict(self.stats["halts"]))
        for _ in range(self.day_turns):
            self.turn()
        if self.household is not None:
            self.household.night_end()
        self.day += 1
        return s0

    # ---- the day's record
    def weights(self):
        if self.household is None or getattr(self.household, "rules_only", False):
            return None
        import numpy as np
        from lab.mindL import reader
        out = {}
        for who, a in self.household.agents.items():
            m, ac = a.mind.wm, a.mind.ac
            vi, ti = reader.VI["drink"], a.D.DRIVES.index("thirst")
            ei = reader.VI["eat"]
            col = 1 + reader.NK
            out[self.probe.names.get(who, who)] = dict(
                wm_l1=float(np.abs(m.M).sum()), ac_W_l1=float(np.abs(ac.W).sum()), ac_U_l1=float(np.abs(ac.U).sum()), ac_c_l1=float(np.abs(ac.c).sum()),
                drink_thirst_icpt=float(m.M[vi, ti, 0]), drink_thirst_slope=float(m.M[vi, ti, col + ti]), W_drink_thirst=float(ac.W[vi, col + ti]),
                eat_hunger_icpt=float(m.M[ei, a.D.DRIVES.index("energy"), 0]), W_eat_hunger=float(ac.W[ei, col + a.D.DRIVES.index("energy")]),
                drink_cnt=float(m.cnt[vi]), eat_cnt=float(m.cnt[ei]), learned=a.learned, watched=a.watched_n, decisions=a.mind.decisions,
                coarse=a.coarse, unmapped=dict(a.unmapped), unmapped_w={k: float(x) for k, x in sorted(a.uw.items())})
        return out

    def digest(self):
        """A hash of the state a resume must reproduce: the tick, the bodies' numbers and the weights' sums."""
        body = [self.w.tick] + [self.probe.numbers(p) for p in self.room["persons"]] + [self.weights()]
        return hashlib.sha256(json.dumps(body, sort_keys=True, default=repr).encode()).hexdigest()[:16]

    def day_record(self, s0, meta):
        pr = self.probe
        learn = []
        if self.household is not None:
            for x in self.household.log:
                if x["kind"] == "learn":
                    learn.append([x.get("t"), x["who"], round(x["r"], 9), round(x["delta"], 9), x["dt"], int(x["terminal"]), int(x["mapped"])])
            self.household.log.clear()
        d = self.stats
        return dict(seed=self.seed, arm=self.arm, day=self.day, day_turns=self.day_turns, t0=self.t0, tick_end=self.w.tick, rule=RULE, **meta,
                    names=pr.names, turn_cols=list(Probe.TURN_COLS), turns=pr.turns, picks=pr.picks, intake=pr.intake, faints=pr.faints, dies=pr.dies,
                    series=pr.series, left={k: int(v) for k, v in pr.left.items()}, learn=learn, weights=self.weights(), event_gaps=pr.gaps, event_gap_rows=pr.gap_rows,
                    wall_s=round(d["wall_s"] - s0["wall_s"], 2), fine_ticks=d["stepped"] - s0["stepped"], jumped_ticks=d["jumped"] - s0["jumped"],
                    off_grid_turns=d.get("off_grid", 0), digest=self.digest(), faint_why_thirst="thirst")


# ---- checkpoint: the world, policy, minds, household, probe; the verb catalog (it holds mappingproxy objects) is stored by name
def _pickler(f, cat):
    class P(pickle.Pickler):
        def persistent_id(self, o):
            return "catalog" if o is cat else None
    return P(f, protocol=5)


def save_ckpt(run, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        _pickler(f, run.pol.cat).dump(run)
    tmp.rename(path)


def load_ckpt(path):
    from src.voxel import mindlink
    cat = mindlink.catalog()

    class U(pickle.Unpickler):
        def persistent_load(self, pid):
            return cat
    from lab.mindL import seam_adapter as SA
    SA.use_family_cast()
    with open(path, "rb") as f:
        return U(f).load()


def paths(seed, arm, tag):
    return RES / tag / f"seed{seed}_{arm}", SCR / "ckpt" / tag / f"seed{seed}_{arm}.pkl"


def run_arm(seed, arm, days, day_turns, tag, mechanics_only, log=print):
    """Run (seed, arm) up to `days` days, resuming from its checkpoint. Returns a summary dict."""
    meta0 = ready(mechanics_only, tag)
    meta = dict(commit=meta0["commit"], judged=not mechanics_only, e42_landed=meta0["e42"], pass_rule=RULE)
    out, ck = paths(seed, arm, tag)
    out.mkdir(parents=True, exist_ok=True)
    resumed = None
    if ck.exists():
        run = load_ckpt(ck)
        if run.day_turns != day_turns:
            raise RefuseRun("the checkpoint was made with another day length")
        resumed = run.day
        log(f"seed {seed} {arm}: resumed at day {run.day}")
    else:
        t = time.perf_counter()
        run = Run(seed, arm, day_turns).build()
        log(f"seed {seed} {arm}: built, t0 {run.t0}, {time.perf_counter() - t:.1f} s")
    summary = dict(seed=seed, arm=arm, resumed_at=resumed, days=[])
    while run.day < days:
        w0 = time.perf_counter()
        s0 = run.run_day()
        rec = run.day_record(s0, meta)
        rec["resumed_at"] = resumed
        f = out / f"day_{run.day:02d}.json"
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, separators=(",", ":")))
        tmp.rename(f)
        run.probe.new_day()
        save_ckpt(run, ck)
        summary["days"].append(dict(day=run.day, wall_s=rec["wall_s"], fine_ticks=rec["fine_ticks"], jumped=rec["jumped_ticks"], digest=rec["digest"],
                                    intake=len(rec["intake"]), picks=len(rec["picks"]), learn=len(rec["learn"]), faints=len(rec["faints"]), dies=len(rec["dies"]),
                                    gaps=rec["event_gaps"], off_grid=rec["off_grid_turns"]))
        log(f"seed {seed} {arm}: day {run.day} done, {rec['wall_s']} s, fine ticks {rec['fine_ticks']}, intake {len(rec['intake'])}, picks {len(rec['picks'])}")
    if days >= 6 or tag != "runs":
        (out / "done.json").write_text(json.dumps(dict(seed=seed, arm=arm, days=run.day, commit=meta["commit"], judged=meta["judged"])))
    return summary


# ================================================================== outcomes: LOST, LEFT, stayed (addendum 3)
def body_outcomes(days):
    """The outcome of every body of ONE (seed, arm) from its day records (a list of the `day_NN.json` dicts in order).
    LOST (addendum 1: DEAD or a DEHYDRATION FAINT, a faint whose why is "thirst") and LEFT (the body reached the exit: the engine's `safe`) are two
    different outcomes. LOST wins only if it came first (a fainted body can be hauled out by another; it was lost before it left). A LEFT body is never
    counted as a 6-day survivor; `stayed` is a body that was neither, to the end of the last day. {who: dict(outcome, lost_tick, left_tick, room_s)};
    room_s is the time the body spent in the room (the time after its exit is excluded: the T-WASTE and X windows use it, see `in_room`)."""
    last = days[-1]
    t0 = last["t0"]
    cols = last["turn_cols"]
    lost, left = {}, {k: int(v) for k, v in last.get("left", {}).items()}
    for d in days:
        for f in d["faints"]:
            if f["why"] == "thirst":
                lost.setdefault(f["who"], int(f["tick"]))
        for f in d["dies"]:
            lost.setdefault(f["who"], int(f["tick"]))
    end = int(last["tick_end"])
    out = {}
    for who in last["names"]:
        lt, ex = lost.get(who), left.get(who)
        if lt is not None and (ex is None or lt <= ex):
            oc = "LOST"
        elif ex is not None:
            oc = "LEFT"
        else:
            oc = "stayed"
        out[who] = dict(name=last["names"][who], outcome=oc, lost_tick=lt, left_tick=ex, room_s=round(((ex if ex is not None else end) - t0) * TICK_S, 3))
    return out


def in_room(rec, who, tick):
    """True while `who` is in the room at `tick` (before its exit): the filter every per-body-day measure of T-WASTE and X applies (turn rows, intake
    events, picks). A body that never left is always in."""
    ex = rec.get("left", {}).get(who)
    return ex is None or tick <= int(ex)


def cmd_outcomes(a):
    """Per arm, over the seeds that have records: bodies, LOST, LEFT, stayed (LEFT is printed beside LOST, never inside it)."""
    tag = a.tag
    tot = {arm: dict(n=0, LOST=0, LEFT=0, stayed=0, room_days=0.0) for arm in ARMS}
    for s in SEEDS + (SMOKE_SEED,):
        for arm in ARMS:
            out, _ = paths(s, arm, tag)
            files = sorted(out.glob("day_*.json")) if out.exists() else []
            if not files:
                continue
            oc = body_outcomes([json.loads(f.read_text()) for f in files])
            row = "  ".join(f"{v['name']}:{v['outcome']}" for v in oc.values())
            print(f"seed {s} {arm}: {len(files)} days  {row}")
            for v in oc.values():
                t = tot[arm]
                t["n"] += 1
                t[v["outcome"]] += 1
                t["room_days"] += v["room_s"] / 86400.0
    for arm, t in tot.items():
        print(f"{arm}: bodies {t['n']}  LOST {t['LOST']}  LEFT {t['LEFT']}  stayed {t['stayed']}  body-days in the room {t['room_days']:.2f}")


# ================================================================== commands
def parse_seeds(txt):
    out = []
    for part in txt.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return tuple(out)


def seed_done(seed, tag="runs"):
    return all((paths(seed, a, tag)[0] / "done.json").exists() for a in ARMS)


def cmd_run(a):
    ready(a.mechanics_only, a.tag)
    seeds = [s for s in parse_seeds(a.seeds) if not seed_done(s, a.tag)]
    py = ROOT / "lab" / ".venv" / "bin" / "python"
    for s in seeds:
        if not have_blobs(s):                                # the same code that made B3U's; one seed after the other
            subprocess.run([CAP_SH, str(py), str(Path(__file__)), "blobs", str(s)], env={**os.environ, "MEM_CAP": os.environ.get("MEM_CAP", "1500M")}, check=True)
    pending, running = list(seeds), {}
    print(f"run: seeds {seeds}, par {a.par}", flush=True)
    while pending or running:
        while pending and len(running) < a.par:
            s = pending.pop(0)
            cmd = [CAP_SH, sys.executable, str(Path(__file__)), "seed", str(s), "--days", str(a.days), "--day-turns", str(a.day_turns), "--tag", a.tag]
            if a.mechanics_only:
                cmd.append("--mechanics-only")
            running[s] = subprocess.Popen(cmd, env={**os.environ, "MEM_CAP": os.environ.get("MEM_CAP", "1500M")})
        time.sleep(5)
        for s, p in list(running.items()):
            if p.poll() is not None:
                print(f"seed {s} finished with {p.returncode}", flush=True)
                del running[s]
    print("run done; missing:", [s for s in seeds if not seed_done(s, a.tag)], flush=True)


def cmd_status(a):
    for s in SEEDS:
        row = []
        for arm in ARMS:
            out, _ = paths(s, arm, "runs")
            n = len(list(out.glob("day_*.json"))) if out.exists() else 0
            row.append(f"{arm} {n}/6" + (" done" if (out / "done.json").exists() else ""))
        print(f"seed {s}: blobs {'yes' if have_blobs(s) else 'NO'}; " + "; ".join(row))
    print("commit", read_commit(), "e42", e42_landed())


def cmd_check(a):
    """The short mechanics check (seed 10, `--days` segments of `--day-turns` turns an arm, the committed engine without E42): not judged. The arms run one
    after the other in this process; a later call with a larger --days resumes each from its checkpoint (a new process, so a real resume)."""
    seed, tag = SMOKE_SEED, "check"
    res = dict(seed=seed, tag=tag, days=a.days, day_turns=a.day_turns, arms={}, note="mechanics only: nothing here is judged; E42 not landed")
    for arm in ARMS:
        t = time.perf_counter()
        res["arms"][arm] = run_arm(seed, arm, a.days, a.day_turns, tag, True)
        res["arms"][arm]["wall_total_s"] = round(time.perf_counter() - t, 1)
    (RES / "check").mkdir(parents=True, exist_ok=True)
    (RES / "check" / f"check_summary_{a.days}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("blobs")
    b.add_argument("seeds", nargs="+", type=int)
    for name in ("arm", "seed", "run", "check"):
        p = sub.add_parser(name)
        if name == "arm":
            p.add_argument("seed", type=int)
            p.add_argument("arm", choices=ARMS)
        if name == "seed":
            p.add_argument("seed", type=int)
        if name == "run":
            p.add_argument("--seeds", default="11-20")
            p.add_argument("--par", type=int, default=4)
        p.add_argument("--days", type=int, default=6)
        p.add_argument("--day-turns", type=int, default=DAY_TURNS)
        p.add_argument("--tag", default="runs")
        p.add_argument("--mechanics-only", action="store_true")
    sub.add_parser("status")
    o = sub.add_parser("outcomes")
    o.add_argument("--tag", default="runs")
    a = ap.parse_args(argv)
    if a.cmd == "blobs":
        for s in a.seeds:
            make_blobs(s)
    elif a.cmd == "arm":
        run_arm(a.seed, a.arm, a.days, a.day_turns, a.tag, a.mechanics_only)
    elif a.cmd == "seed":
        for arm in ARMS:
            run_arm(a.seed, arm, a.days, a.day_turns, a.tag, a.mechanics_only)
    elif a.cmd == "run":
        cmd_run(a)
    elif a.cmd == "status":
        cmd_status(a)
    elif a.cmd == "outcomes":
        cmd_outcomes(a)
    elif a.cmd == "check":
        a.day_turns = a.day_turns if a.day_turns != DAY_TURNS else 12
        a.days = a.days if a.days != 6 else 1
        cmd_check(a)


if __name__ == "__main__":
    try:
        main()
    except RefuseRun as e:
        print("REFUSED:", e, file=sys.stderr)
        sys.exit(3)
