"""mindL6 stage B3: THE GENERIC FIXES AND CARE (rule: PASS_RULE_B3.txt, written before any run it judges).
    lab/.venv/bin/python -m lab.mindL.b3 run <fixed|fixed_nocn|full_rec|childhoods-fixed|childhoods-fixed_nocn>   (ONE worker, resumable)
    lab/.venv/bin/python -m lab.mindL.b3 smoke [seed] [nights]                                                    (a tiny end-to-end run in a scratch folder)
    lab/.venv/bin/python -m lab.mindL.b3 analyze
Arms rules and full are REUSED from B2 (their result files in WORK/mindL6/B2); fixed = full + F1-F5 + cn2 care with its own new childhood; fixed_nocn = fixed without concerns;
full_rec = the B2 full arm re-run with the recorder (only reads), for the loop check (L).
"""
import argparse
import json
import multiprocessing as mp
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
from lab.mindL import b2 as B2

SCR = Path(os.environ.get("MARK1_WORK") or os.path.expanduser("~/.cache/mark1-build")) / "mindL6/B3"
CH = SCR / "childhoods"
RES = Path(__file__).resolve().parents[1] / "results" / "mindL6" / "B3"
SEEDS, NIGHTS, CHILD_NIGHTS, PEOPLE, FAM, LOD = B2.SEEDS, B2.NIGHTS, B2.CHILD_NIGHTS, B2.PEOPLE, B2.FAM, B2.LOD
FIX = dict(f1=True, f2=True, f3=True, f4=True, f5=True, b3_bugs=True)         # the five generic fixes (constants: the mind's defaults, fixed in PASS_RULE_B3)
ARMS = ("rules", "full", "fixed", "fixed_nocn")
# variant -> (tag, learner_cfg of the childhood: replaces keys of childhood.LEARNER, teach, world flags of the childhood)
VAR = {"fixed": ("X", {**FIX, "concerns": "cn2"}, True, ("drives2", "body2")),
       "fixed_nocn": ("Y", dict(FIX), True, ("drives2", "body2"))}


class Rec:
    """The mechanism recorder: only READS (no draw of any generator). (L) reversals of the last walk while an option on offer in the room being left would have relieved the
    top need, per person and night; (C) turns laid up and serve acts (a brought drink, a served portion) done to a person who is down, per person and night."""

    def __init__(self, nights):
        self.n = nights
        self.L: dict = {}
        self.laid: dict = {}
        self.served: dict = {}
        self._last: dict = {}
        self._down: dict = {}

    def attach(self, pol):
        make, probs, night_end = pol.make, pol.probs, pol.night_end

        def mk(n, k):
            a = make(n, k)
            ap = a.after_pick

            def after_pick(w, p, opts, menu, i, ap=ap, a=a):
                ap(w, p, opts, menu, i)
                self._walk(a, w, p, opts, menu, i)
            a.after_pick = after_pick
            return a

        def pr(w, p, opts):
            self._down[w.t] = frozenset(q.name for q in w.people.values() if q.down and not q.dead)
            return probs(w, p, opts)

        def ne(w, night):
            night_end(w, night)
            self._scan(w, night)
        pol.make, pol.probs, pol.night_end = mk, pr, ne

    def _walk(self, a, w, p, opts, menu, i):
        from lab.mindL import reader
        o = opts[i]
        if not a.moves_me(o, p.room):
            return
        d = self.L.setdefault(w.night, {}).setdefault(p.name, [0, 0, 0])
        d[0] += 1
        last = self._last.get((w.night, p.name))
        self._last[(w.night, p.name)] = (p.room, o["target"])
        if last is None or last != (o["target"], p.room):
            return
        d[1] += 1
        raw, k = a.D.raw_needs(w, p), reader.KI["need"]
        err = a.D.errors(p.kind, a.step.need)
        if err.max() <= 0:
            return
        top = int(np.argmax(err))
        for j, oo in enumerate(opts):
            if not a.moves_me(oo, p.room):
                own = float(menu.Z[j, k])
                if own > 1e-9 and abs(raw[top] - own) < 1e-6:
                    d[2] += 1
                    return

    def _scan(self, w, night):
        names = set(PEOPLE)
        state, cur = {}, frozenset()
        for t in range(300):
            cur = self._down.get(t, cur)
            state[t] = cur
        lt = self.laid.setdefault(night, {})
        for t in range(300):
            for m in state[t]:
                if m in names:
                    lt[m] = lt.get(m, 0) + 1
        sv = self.served.setdefault(night, {})
        for e in w.log:
            if e["done"] and e["action"] == "serve" and e.get("target") in names and e["actor"] != e["target"] and e["target"] in state.get(int(e["t"]), ()):
                sv[e["target"]] = sv.get(e["target"], 0) + 1
        self._down = {}

    def dump(self):
        return dict(L=[self.L.get(n, {}) for n in range(self.n)], laid=[self.laid.get(n, {}) for n in range(self.n)], served=[self.served.get(n, {}) for n in range(self.n)])


# ---------------------------------------------------------------------------------------------- the runs
def _age_fix(pol):
    """Harness: a mind with concerns loaded from a childhood gets the person's real age as its concern clock at its first choice."""
    from lab.world2.world import FAMILY_AGE
    agent = pol.agent

    def ag(p):
        new = p.name not in pol.agents
        a = agent(p)
        if new and p.name in FAMILY_AGE and getattr(a, "cn", None) is not None and hasattr(a.cn, "age"):
            a.cn.age = float(FAMILY_AGE[p.name])
        return a
    pol.agent = ag


def adult(arm, seed, nights, ch_dir, scr):
    """One household of one arm: returns the result dict (deaths, res, drinks, flows, rec, seconds)."""
    from lab.mindL import childhood as C
    from lab.mindL import household as H
    rec = Rec(nights)

    def hk(pol):
        _age_fix(pol)
        rec.attach(pol)
    if arm == "full_rec":                 # the B2 full arm, bit for bit, with the recorder on
        pre = {p: pickle.loads((B2.CH / f"childF_{seed}_{p.replace(' ', '_')}_{CHILD_NIGHTS}.pkl").read_bytes())["blob"] for p in PEOPLE}
        r = H.run_full(seed, nights, arm="off", lethal=True, res=True, drinks=True, flows=True, extra=C.ADULT, wflags=("body2",), preload=pre, pol_hook=rec.attach)
    else:
        tag = VAR[arm][0]
        pre = {p: pickle.loads((ch_dir / f"child{tag}_{seed}_{p.replace(' ', '_')}_{CHILD_NIGHTS}.pkl").read_bytes())["blob"] for p in PEOPLE}
        r = H.run_full(seed, nights, arm="cn2" if arm == "fixed" else "off", lethal=True, res=True, drinks=True, flows=True, extra={**C.ADULT, **FIX}, wflags=("body2",),
                       preload=pre, pol_hook=hk)
    return dict(deaths=r["deaths"], res=r["res"], drinks=r["drinks"], flows=r["flows"], seconds=r["seconds"], rec=rec.dump())


def _child(a):
    arm, seed, person, ch_dir, cn = a
    from lab.mindL import childhood as C
    tag, cfg, teach, wf = VAR[arm]
    r = C.run_childhood(seed, person, cn, learner_cfg=cfg, tag=tag, teach=teach, wflags=wf, scr=ch_dir)
    return a[:3], r["seconds"]


def _adult(a):
    arm, seed, nights, ch_dir, scr = a
    out = scr / f"b3_{arm}_{seed}.json"
    if out.exists():
        return (arm, seed), "kept"
    r = adult(arm, seed, nights, ch_dir, scr)
    scr.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(r))
    return (arm, seed), r["seconds"]


def _pool(fn, items, label):
    t0 = time.perf_counter()
    ctx = mp.get_context("spawn")
    with ctx.Pool(1, maxtasksperchild=4) as pool:                        # ONE worker (the owner's machine has little free memory)
        for k, r in enumerate(pool.imap_unordered(fn, items)):
            print(f"[{label} {k + 1}/{len(items)} {time.perf_counter() - t0:.0f} s] {r}", flush=True)


def run(what):
    CH.mkdir(parents=True, exist_ok=True)
    if what.startswith("childhoods-"):
        arm = what.split("-", 1)[1]
        _pool(_child, [(arm, s, p, CH, CHILD_NIGHTS) for s in SEEDS for p in PEOPLE], what)
    else:
        _pool(_adult, [(what, s, NIGHTS, CH, SCR) for s in SEEDS], what)


def smoke(seed=11, nights=3):
    """One seed, `nights` nights per arm (the childhoods also `nights` long), in a scratch folder: proves the pipeline end to end; no verdict."""
    sc = SCR / "smoke"
    chd = sc / "childhoods"
    chd.mkdir(parents=True, exist_ok=True)
    global CHILD_NIGHTS
    CHILD_NIGHTS = nights
    for arm in ("fixed", "fixed_nocn"):
        t0 = time.perf_counter()
        for p in PEOPLE:
            _child((arm, seed, p, chd, nights))
        print(f"smoke childhoods {arm}: {time.perf_counter() - t0:.0f} s", flush=True)
        r = adult(arm, seed, nights, chd, sc)
        (sc / f"b3_{arm}_{seed}.json").write_text(json.dumps(r))
        rec = r["rec"]
        walks = sum(v[0] for n in rec["L"] for v in n.values())
        rev = sum(v[1] for n in rec["L"] for v in n.values())
        off = sum(v[2] for n in rec["L"] for v in n.values())
        print(f"smoke {arm}: {r['seconds']} s deaths {r['deaths']} drinks {sum(sum(d.values()) for d in r['drinks'])} walks {walks} reversals {rev} with relief offered {off} "
              f"laid turns {sum(sum(d.values()) for d in rec['laid'])} served laid {sum(sum(d.values()) for d in rec['served'])} flows {sum(r['flows'].values())}", flush=True)


# ---------------------------------------------------------------------------------------------- analysis
def _boot(n):
    rng = np.random.default_rng(2026)
    return [rng.integers(0, n, n) for _ in range(2000)]        # n = 15: the same resamples as B2's BOOT


def ci(v, bt):
    v = np.asarray(v, float)
    b = [np.nanmean(v[ix]) for ix in bt]
    return float(np.nanmean(v)), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def load(arm, seeds):
    d = B2.SCR if arm in ("rules", "full") else SCR
    name = f"b2_{arm}_{{}}.json" if arm in ("rules", "full") else f"b3_{arm}_{{}}.json"
    out = {}
    for s in seeds:
        f = d / name.format(s)
        if f.exists():
            out[s] = json.loads(f.read_text())
    return out


def mech(r):
    """(reversals, reversals with relief offered, walks, living person-nights, laid person-nights, served to laid) of one household."""
    rec, res = r.get("rec"), r["res"]
    if rec is None:
        return None
    alive = sum(1 for n in res for m in PEOPLE if not n[m]["dead"])
    w = sum(v[0] for n in rec["L"] for v in n.values())
    rv = sum(v[1] for n in rec["L"] for v in n.values())
    off = sum(v[2] for n in rec["L"] for v in n.values())
    lt = sum(sum(d.values()) for d in rec["laid"]) / 300.0
    sv = sum(sum(d.values()) for d in rec["served"])
    return dict(walks=w, rev=rv, off=off, alive=alive, laid=lt, served=sv)


def analyze():
    A = {a: load(a, SEEDS) for a in ("rules", "full", "full_rec", "fixed", "fixed_nocn")}
    arms = [a for a in A if A[a]]
    seeds = [s for s in SEEDS if all(s in A[a] for a in ("rules", "full", "fixed", "fixed_nocn") if A[a])]
    bt = _boot(len(seeds))
    cl = lambda v: ci(v, bt)
    fm = lambda t, d=3: f"{t[0]:+.{d}f} [{t[1]:+.{d}f}, {t[2]:+.{d}f}]"
    fp = lambda t, d=3: f"{t[0]:.{d}f} [{t[1]:.{d}f}, {t[2]:.{d}f}]"
    S = {a: {s: B2.seed_stats(A[a][s]) for s in seeds} for a in arms}
    col = lambda a, k: np.array([S[a][s][k] for s in seeds], float)
    out, J = [], {}
    P = out.append
    P(f"MINDL6 B3 TABLES. {len(seeds)} seeds {seeds[0] if seeds else ''}-{seeds[-1] if seeds else ''}, {7 * len(seeds)} lives an arm, lethal family inn, body2. Intervals: seed bootstrap 95 percent. Arms present: {arms}.")
    P("")
    P("M1 DEATHS (share of lives; thirst share per seed with interval; median first death night, none = 91)")
    P(f"{'arm':11s} {'dead':>7s} {'thirst':>7s} {'hunger':>7s} {'other':>7s}  thirst per seed (CI)          dead per seed (CI)            median first  households all dead")
    for a in arms:
        causes = {}
        for s in seeds:
            for v in A[a][s]["deaths"].values():
                causes[v["cause"]] = causes.get(v["cause"], 0) + 1
        th, de = cl(col(a, "thirst")), cl(col(a, "dead"))
        P(f"{a:11s} {col(a, 'dead').mean():7.3f} {col(a, 'thirst').mean():7.3f} {col(a, 'hunger').mean():7.3f} {col(a, 'other').mean():7.3f}  {fp(th):28s}  {fp(de):28s}  {np.median(col(a, 'first')):5.0f}   {int(col(a, 'allDead').sum())}   causes {causes}")
        J[a] = dict(dead=de, thirst=th, causes=causes)
    P("")
    P("M2 THE FOOD STEP (per household, mean over seeds)")
    P(f"{'arm':11s} {'depletion':28s} {'burn/living night':28s} {'X1':28s} {'X2':28s} drinks/living night")
    for a in arms:
        t = {k: cl(col(a, k)) for k in ("dep", "burn", "x1", "x2")}
        P(f"{a:11s} {fp(t['dep'], 4):28s} {fp(t['burn'], 4):28s} {fp(t['x1'], 3):28s} {fp(t['x2'], 4):28s} {col(a, 'drinks').mean():.2f}")
        J[a].update(t)
    P("")
    P("PAIRED DIFFERENCES (first minus second, by seed). A difference EXCLUDES 0 when its interval does.")
    pairs = [x for x in (("fixed", "rules"), ("fixed", "full"), ("fixed", "fixed_nocn"), ("fixed_nocn", "rules"), ("full", "rules")) if x[0] in arms and x[1] in arms]
    for k, nm in (("thirst", "thirst share"), ("dead", "dead share"), ("dep", "depletion"), ("burn", "burn"), ("x1", "X1"), ("x2", "X2")):
        P(f"  {nm}")
        for x, y in pairs:
            t = cl(col(x, k) - col(y, k))
            P(f"    {x:11s} minus {y:11s} {fm(t, 4):34s} {'excludes 0' if (t[1] > 0 or t[2] < 0) else 'includes 0'}")
            J[f"d_{k}_{x}_{y}"] = t
    P("")
    P(f"M3 KIN CARE (family actors; chance 0.5; testable at {B2.CARE_N} family-actor acts pooled)")
    for a in arms:
        F_, L_ = sum(S[a][s]["fam"] for s in seeds), sum(S[a][s]["lod"] for s in seeds)
        sh = cl(np.array([S[a][s]["share"] for s in seeds]))
        fam, lod = col(a, "fam"), col(a, "lod")
        rb = [fam[ix].sum() / max(1.0, lod[ix].sum()) for ix in bt]
        ratio = F_ / L_ if L_ else float("nan")
        rc = (ratio, float(np.percentile(rb, 2.5)), float(np.percentile(rb, 97.5)))
        ok = F_ + L_ >= B2.CARE_N
        P(f"  {a:11s} family acts {F_:6d}, lodger acts {L_:6d}; share {fp(sh)}; ratio {fp(rc, 2)}; {'testable' if ok else 'NOT TESTABLE'}")
        J[a].update(share=sh, ratio=rc, fam_acts=F_, lod_acts=L_, testable=ok)
    for a in arms:
        if a != "rules":
            t = cl(np.array([S[a][s]["share"] - S["rules"][s]["share"] for s in seeds]))
            P(f"  share {a} minus rules (paired) {fm(t)}")
    P("")
    P("M4 households that all died: " + ", ".join(f"{a} {int(col(a, 'allDead').sum())}" for a in arms))
    P("")
    P("THE OWNER'S BAR (AQ4)")
    for a in ("fixed", "full"):
        if a not in arms:
            continue
        dep, dd, f = J[f"d_dep_{a}_rules"], J[f"d_dead_{a}_rules"], J[a]
        bdep, bdead = dep[2] < 0, dd[1] <= 0
        bkin = bool(f["testable"] and f["ratio"][1] > 1 and f["share"][1] > 0.5)
        P(f"  [{a}] B-DEP depletion minus rules {fm(dep, 4)}: entirely below 0? {bdep}")
        P(f"  [{a}] B-DEAD dead share minus rules {fm(dd, 4)}: lower bound at or below 0? {bdead}")
        P(f"  [{a}] B-KIN ratio {fp(f['ratio'], 2)} (lower > 1), share {fp(f['share'])} (lower > 0.5), testable {f['testable']}: {bkin}")
        P(f"  [{a}] VERDICT: beats the rules: {'YES' if (bdep and bdead and bkin) else 'NO'}")
        J[f"bar_{a}"] = dict(bdep=bool(bdep), bdead=bool(bdead), bkin=bkin)
    P("")
    P("MECHANISM CHECKS")
    M = {a: {s: mech(A[a][s]) for s in seeds} for a in arms if all(A[a][s].get("rec") for s in seeds)}
    for a in M:
        rate = np.array([M[a][s]["off"] / max(1, M[a][s]["alive"]) for s in seeds])
        raw = np.array([M[a][s]["rev"] / max(1, M[a][s]["alive"]) for s in seeds])
        wk = np.array([M[a][s]["walks"] / max(1, M[a][s]["alive"]) for s in seeds])
        P(f"  (L) {a:11s} reversals with relief offered per living person-night {fp(cl(rate), 4)}; all reversals {fp(cl(raw), 4)}; walks {fp(cl(wk), 2)}")
        J[f"L_{a}"] = cl(rate)
    for y in ("full", "full_rec"):
        if "fixed" in M and y in M:
            t = cl(np.array([M["fixed"][s]["off"] / max(1, M["fixed"][s]["alive"]) - M[y][s]["off"] / max(1, M[y][s]["alive"]) for s in seeds]))
            P(f"  (L) fixed minus {y} (paired): {fm(t, 4)}   MET (interval entirely below 0)? {t[2] < 0}")
            J[f"L_fixed_{y}"] = t
    if "full" in arms and "full_rec" in arms:
        same = all(A["full"][s]["deaths"] == A["full_rec"][s]["deaths"] and A["full"][s]["res"] == A["full_rec"][s]["res"] for s in seeds)
        P(f"  full_rec identical to the stored B2 full (deaths and reserves, every seed): {same}")
    for a in ("fixed", "fixed_nocn"):
        if a in M:
            have = [s for s in seeds if M[a][s]["laid"] > 0]
            rt = np.array([M[a][s]["served"] / M[a][s]["laid"] for s in have]) if have else np.array([np.nan])
            P(f"  (C) {a:11s} serves to the laid up per laid-up person-night {fp(cl_n(rt), 3)} over {len(have)} seeds with laid-up time; laid person-nights {sum(M[a][s]['laid'] for s in seeds):.1f}, serves {sum(M[a][s]['served'] for s in seeds)}")
    if "fixed" in M and "fixed_nocn" in M:
        have = [s for s in seeds if M["fixed"][s]["laid"] > 0 and M["fixed_nocn"][s]["laid"] > 0]
        if have:
            ix = [seeds.index(s) for s in have]
            d = np.array([M["fixed"][s]["served"] / M["fixed"][s]["laid"] - M["fixed_nocn"][s]["served"] / M["fixed_nocn"][s]["laid"] for s in have])
            t = cl_n(d)
            P(f"  (C) fixed minus fixed_nocn (paired, {len(have)} seeds): {fm(t, 3)}   MET (interval entirely above 0)? {t[1] > 0}")
            J["C_fixed_nocn"] = t
        else:
            P("  (C) fixed minus fixed_nocn: no seed with laid-up time in both")
    if "fixed" in arms:
        d = J["fixed"]["dead"]
        P(f"  (T) reading, not a gate: fixed dead share {fp(d)} against the reviewer's 0.01-0.03; inside the range: {0.01 <= d[0] <= 0.03}")
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "tables.txt").write_text("\n".join(out))
    (RES / "tables.json").write_text(json.dumps(J, default=float))
    print("\n".join(out))


def cl_n(v):
    """Interval over a vector of any length (the seeds that have the value), the same generator."""
    v = np.asarray(v, float)
    return ci(v, _boot(len(v)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["run", "analyze", "smoke"])
    ap.add_argument("what", nargs="?", default="")
    ap.add_argument("nights", nargs="?", type=int, default=3)
    a = ap.parse_args()
    if a.stage == "analyze":
        analyze()
    elif a.stage == "smoke":
        smoke(int(a.what or 11), a.nights)
    else:
        run(a.what)
