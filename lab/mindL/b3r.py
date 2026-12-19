"""mindL6 stage B3R: B3 re-run with the three bugs corrected (rule: PASS_RULE_B3R.txt, written before any run it judges).
    lab/.venv/bin/python -m lab.mindL.b3r child <fixed2|fixed2_nocn> <seed>    (the 7 childhoods of one household, ONE process; resumable: cached files kept)
    lab/.venv/bin/python -m lab.mindL.b3r adult <fixed2|fixed2_nocn> <seed>    (one household's 90 adult nights; skipped if its result file exists)
    lab/.venv/bin/python -m lab.mindL.b3r analyze
Arms rules, full: REUSED from B2; fixed: REUSED from B3 (buggy F2/F3/F4, replayable with b3_bugs); fixed2 = fixed with the corrected options, a NEW childhood (tag Z);
fixed2_nocn = fixed2 without concerns (tag V). One seed per process, so lab.lock is taken per seed run.
"""
import argparse
import json
import os
import pickle
import sys
import time
from pathlib import Path

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
from lab.mindL import b2 as B2
from lab.mindL import b3 as B3

SCR = Path(os.environ.get("MARK1_WORK") or os.path.expanduser("~/.cache/mark1-build")) / "mindL6/B3R"
CH = SCR / "childhoods"
RES = Path(__file__).resolve().parents[1] / "results" / "mindL6" / "B3R"
SEEDS, NIGHTS, CHILD_NIGHTS, PEOPLE = B2.SEEDS, B2.NIGHTS, B2.CHILD_NIGHTS, B2.PEOPLE
FIX2 = dict(f1=True, f2=True, f3=True, f4=True, f5=True)       # corrected f2, f3, f4 (b3_bugs off, f4_k = 3 from the mind's defaults)
VAR = {"fixed2": ("Z", {**FIX2, "concerns": "cn2"}, True, ("drives2", "body2")),
       "fixed2_nocn": ("V", dict(FIX2), True, ("drives2", "body2"))}


def adult(arm, seed, nights, ch_dir):
    from lab.mindL import childhood as C
    from lab.mindL import household as H
    rec = B3.Rec(nights)

    def hk(pol):
        B3._age_fix(pol)
        rec.attach(pol)
    tag = VAR[arm][0]
    pre = {p: pickle.loads((ch_dir / f"child{tag}_{seed}_{p.replace(' ', '_')}_{CHILD_NIGHTS}.pkl").read_bytes())["blob"] for p in PEOPLE}
    r = H.run_full(seed, nights, arm="cn2" if arm == "fixed2" else "off", lethal=True, res=True, drinks=True, flows=True, extra={**C.ADULT, **FIX2}, wflags=("body2",),
                   preload=pre, pol_hook=hk)
    return dict(deaths=r["deaths"], res=r["res"], drinks=r["drinks"], flows=r["flows"], seconds=r["seconds"], rec=rec.dump())


def child(arm, seed):
    from lab.mindL import childhood as C
    tag, cfg, teach, wf = VAR[arm]
    CH.mkdir(parents=True, exist_ok=True)
    for p in PEOPLE:
        t0 = time.perf_counter()
        r = C.run_childhood(seed, p, CHILD_NIGHTS, learner_cfg=cfg, tag=tag, teach=teach, wflags=wf, scr=CH)
        print(f"childhood {arm} seed {seed} {p}: {r['seconds']} s (this call {time.perf_counter() - t0:.0f} s)", flush=True)


def run_adult(arm, seed):
    out = SCR / f"b3r_{arm}_{seed}.json"
    if out.exists():
        print("kept", out)
        return
    r = adult(arm, seed, NIGHTS, CH)
    SCR.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(r))
    print(f"adult {arm} seed {seed}: {r['seconds']} s deaths {len(r['deaths'])}", flush=True)


def load(arm, seeds):
    d, name = (B2.SCR, f"b2_{arm}_{{}}.json") if arm in ("rules", "full") else (B3.SCR, "b3_fixed_{}.json") if arm == "fixed" else (SCR, f"b3r_{arm}_{{}}.json")
    return {s: json.loads((d / name.format(s)).read_text()) for s in seeds if (d / name.format(s)).exists()}


def analyze():
    ci, cl_n, fp = B3.ci, B3.cl_n, lambda t, d=3: f"{t[0]:.{d}f} [{t[1]:.{d}f}, {t[2]:.{d}f}]"
    fm = lambda t, d=3: f"{t[0]:+.{d}f} [{t[1]:+.{d}f}, {t[2]:+.{d}f}]"
    A = {a: load(a, SEEDS) for a in ("rules", "full", "fixed", "fixed2", "fixed2_nocn")}
    arms = [a for a in A if A[a]]
    seeds = [s for s in SEEDS if all(s in A[a] for a in arms)]
    bt = B3._boot(len(seeds))
    cl = lambda v: ci(v, bt)
    S = {a: {s: B2.seed_stats(A[a][s]) for s in seeds} for a in arms}
    col = lambda a, k: np.array([S[a][s][k] for s in seeds], float)
    out, J = [], {}
    P = out.append
    P(f"MINDL6 B3R TABLES. {len(seeds)} seeds, {7 * len(seeds)} lives an arm, lethal family inn, body2. Intervals: seed bootstrap 95 percent (numpy default_rng(2026), 2000 draws). Arms: {arms}.")
    P("")
    P("M1 DEATHS (share of lives; thirst share per seed; median first death night, none = 91)")
    for a in arms:
        causes, who = {}, []
        for s in seeds:
            for n, v in A[a][s]["deaths"].items():
                causes[v["cause"]] = causes.get(v["cause"], 0) + 1
                who.append((s, n, v["cause"], v["night"]))
        th, de = cl(col(a, "thirst")), cl(col(a, "dead"))
        P(f"{a:11s} dead {col(a, 'dead').mean():.3f} thirst {col(a, 'thirst').mean():.3f} hunger {col(a, 'hunger').mean():.3f} other {col(a, 'other').mean():.3f}  thirst/seed {fp(th)}  dead/seed {fp(de)}  median first {np.median(col(a, 'first')):.0f}  all-dead households {int(col(a, 'allDead').sum())}  causes {causes}")
        if a.startswith("fixed2"):
            P(f"    deaths (seed, person, cause, night): {who}")
        J[a] = dict(dead=de, thirst=th, causes=causes)
    P("")
    P("M2 THE FOOD STEP (per household, mean over seeds)")
    for a in arms:
        t = {k: cl(col(a, k)) for k in ("dep", "burn", "x1", "x2")}
        P(f"{a:11s} depletion {fp(t['dep'], 4)}  burn {fp(t['burn'], 4)}  X1 {fp(t['x1'], 2)}  X2 {fp(t['x2'], 4)}  drinks/living night {col(a, 'drinks').mean():.2f}")
        J[a].update(t)
    P("")
    P("PAIRED DIFFERENCES (first minus second, by seed)")
    pairs = [x for x in (("fixed2", "rules"), ("fixed2", "fixed"), ("fixed2", "full"), ("fixed2", "fixed2_nocn"), ("fixed", "rules")) if x[0] in arms and x[1] in arms]
    for k, nm in (("thirst", "thirst share"), ("dead", "dead share"), ("dep", "depletion"), ("burn", "burn"), ("x1", "X1"), ("x2", "X2"), ("share", "kin share")):
        P(f"  {nm}")
        for x, y in pairs:
            t = cl(col(x, k) - col(y, k))
            P(f"    {x:11s} minus {y:11s} {fm(t, 4):34s} {'excludes 0' if (t[1] > 0 or t[2] < 0) else 'includes 0'}")
            J[f"d_{k}_{x}_{y}"] = t
    P("")
    P(f"M3 KIN CARE (chance 0.5; testable at {B2.CARE_N} family-actor acts pooled)")
    for a in arms:
        F_, L_ = sum(S[a][s]["fam"] for s in seeds), sum(S[a][s]["lod"] for s in seeds)
        sh = cl(col(a, "share"))
        fam, lod = col(a, "fam"), col(a, "lod")
        rb = [fam[ix].sum() / max(1.0, lod[ix].sum()) for ix in bt]
        ratio = F_ / L_ if L_ else float("nan")
        rc = (ratio, float(np.percentile(rb, 2.5)), float(np.percentile(rb, 97.5)))
        ok = F_ + L_ >= B2.CARE_N
        P(f"  {a:11s} family acts {F_}, lodger acts {L_}; share {fp(sh)}; ratio {fp(rc, 2)}; {'testable' if ok else 'NOT TESTABLE'}")
        J[a].update(share=sh, ratio=rc, testable=ok)
    P("")
    P("M4 households that all died: " + ", ".join(f"{a} {int(col(a, 'allDead').sum())}" for a in arms))
    P("")
    P("THE OWNER'S BAR (AQ4)")
    for a in ("fixed2", "fixed"):
        if a not in arms:
            continue
        dep, dd, f = J[f"d_dep_{a}_rules"], J[f"d_dead_{a}_rules"], J[a]
        bdep, bdead = dep[2] < 0, dd[1] <= 0
        bkin = bool(f["testable"] and f["ratio"][1] > 1 and f["share"][1] > 0.5)
        P(f"  [{a}] B-DEP depletion minus rules {fm(dep, 4)}: entirely below 0? {bdep}")
        P(f"  [{a}] B-DEAD dead share minus rules {fm(dd, 4)}: lower bound at or below 0? {bdead}")
        P(f"  [{a}] B-KIN ratio {fp(f['ratio'], 2)} (lower > 1), share {fp(f['share'])} (lower > 0.5), testable {f['testable']}: {bkin}")
        P(f"  [{a}] VERDICT: {'YES' if (bdep and bdead and bkin) else 'NO'}")
        J[f"bar_{a}"] = dict(bdep=bool(bdep), bdead=bool(bdead), bkin=bkin)
    P("")
    P("MECHANISM READINGS")
    M = {a: {s: B3.mech(A[a][s]) for s in seeds} for a in arms if all(A[a][s].get("rec") for s in seeds)}
    rate = lambda a, s: M[a][s]["off"] / max(1, M[a][s]["alive"])
    for a in M:
        raw = np.array([M[a][s]["rev"] / max(1, M[a][s]["alive"]) for s in seeds])
        wk = np.array([M[a][s]["walks"] / max(1, M[a][s]["alive"]) for s in seeds])
        t = cl(np.array([rate(a, s) for s in seeds]))
        P(f"  (L) {a:11s} reversals with relief offered per living person-night {fp(t, 4)}; all reversals {fp(cl(raw), 3)}; walks {fp(cl(wk), 2)}")
    if "fixed2" in M and "fixed" in M:
        t = cl(np.array([rate("fixed2", s) - rate("fixed", s) for s in seeds]))
        P(f"  (L) fixed2 minus fixed (paired): {fm(t, 4)}   MET (entirely below 0)? {t[2] < 0}")
        J["L_fixed2_fixed"] = t
    for a in ("fixed2", "fixed2_nocn"):
        if a in M:
            have = [s for s in seeds if M[a][s]["laid"] > 0]
            P(f"  (C) {a:11s} laid-up person-nights {sum(M[a][s]['laid'] for s in seeds):.1f}, serves to laid up {sum(M[a][s]['served'] for s in seeds)}, seeds with laid-up time {len(have)}")
    if "fixed2" in M and "fixed2_nocn" in M:
        have = [s for s in seeds if M["fixed2"][s]["laid"] > 0 and M["fixed2_nocn"][s]["laid"] > 0]
        if have:
            d = np.array([M["fixed2"][s]["served"] / M["fixed2"][s]["laid"] - M["fixed2_nocn"][s]["served"] / M["fixed2_nocn"][s]["laid"] for s in have])
            t = cl_n(d)
            P(f"  (C) fixed2 minus fixed2_nocn (paired, {len(have)} seeds): {fm(t, 3)}   MET (entirely above 0)? {t[1] > 0}")
        else:
            P("  (C) NOT TESTABLE: no seed with laid-up time in both arms")
    elif "fixed2_nocn" not in arms:
        P("  (C) NOT TESTED: fixed2_nocn was not run")
    if "fixed2" in arms:
        d = J["fixed2"]["dead"]
        P(f"  (T) reading: fixed2 dead share {fp(d)} against 0.01-0.03; point inside: {0.01 <= d[0] <= 0.03}")
        P("  (W) the waste, fixed2 against fixed (B3) and rules: " + "; ".join(f"{a} burn {J[a]['burn'][0]:.3f} X1 {J[a]['x1'][0]:.1f}" for a in ("fixed2", "fixed", "rules") if a in J))
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "tables.txt").write_text("\n".join(out))
    (RES / "tables.json").write_text(json.dumps(J, default=float))
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["child", "adult", "analyze"])
    ap.add_argument("arm", nargs="?", default="")
    ap.add_argument("seed", nargs="?", type=int, default=0)
    a = ap.parse_args()
    {"child": lambda: child(a.arm, a.seed), "adult": lambda: run_adult(a.arm, a.seed), "analyze": analyze}[a.stage]()
