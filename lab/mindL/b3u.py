"""mindL6 stage B3U: the confirmation of the watch fix (option watch_icpt); rule PASS_RULE_B3U.txt (written before any run it judges).
    python -m lab.mindL.b3u adult <seed>   one household: 7 new 30-night childhoods (tag U, cached), then 90 adult nights; skipped if its file exists
    python -m lab.mindL.b3u batch [par]    the next `par` (2) missing seeds in parallel, then exit; take lab.lock around THIS call
    python -m lab.mindL.b3u todo | analyze  (analyze writes tables.txt / tables.json in lab/results/mindL6/B3U/)
Arm Z_eiv = FIX2 + f3_keep + f3_neg + f4_k = 0 + watch_icpt; rw off. Seeds 11-16.
"""
import argparse
import json
import os
import pickle
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
from lab.mindL import b2 as B2
from lab.mindL import b3 as B3
from lab.mindL import b3r as R
from lab.mindL import b3s as S
from lab.mindL import b3t as T

SCR = Path(os.environ.get("MARK1_WORK") or os.path.expanduser("~/.cache/mark1-build")) / "mindL6/B3U"
CHT = SCR / "childhoods"
RES = Path(__file__).resolve().parents[1] / "results" / "mindL6" / "B3U"
SEEDS = (11, 12, 13, 14, 15, 16)
NIGHTS, PEOPLE, CN = B2.NIGHTS, B2.PEOPLE, B2.CHILD_NIGHTS
TAG = "U"
CFG = {**R.FIX2, **S.KEEP, "f4_k": 0.0, "watch_icpt": True}
CHILD_CFG = {**CFG, "concerns": "cn2"}
VERBS = T.VERBS
MECH_NIGHT = T.MECH_NIGHT


def todo():
    return [s for s in SEEDS if not (SCR / f"b3u_{s}.json").exists()]


def adult(seed, nights, ch_dir):
    from lab.mindL import childhood as C
    from lab.mindL import household as H
    rec, box = B3.Rec(nights), {}

    def hk(pol):
        B3._age_fix(pol)
        rec.attach(pol)
        box["pol"] = pol
        ne = pol.night_end

        def ne2(w, night):
            ne(w, night)
            if night == MECH_NIGHT:
                box["n45"] = {n: T.snap_wm(a.wm) for n, a in pol.agents.items() if hasattr(a, "wm")}
        pol.night_end = ne2
    pre = {p: pickle.loads((ch_dir / f"child{TAG}_{seed}_{p.replace(' ', '_')}_{CN}.pkl").read_bytes())["blob"] for p in PEOPLE}
    r = H.run_full(seed, nights, arm="cn2", lethal=True, res=True, drinks=True, flows=True, extra={**C.ADULT, **CFG}, wflags=("body2",), preload=pre, pol_hook=hk)
    mech = dict(child={p: T.snap_blob(pre[p]) for p in PEOPLE}, n45=box.get("n45"), end={n: T.snap_wm(a.wm) for n, a in box["pol"].agents.items() if hasattr(a, "wm")})
    return dict(deaths=r["deaths"], res=r["res"], drinks=r["drinks"], flows=r["flows"], seconds=r["seconds"], rec=rec.dump(), mech=mech)


def make_childhoods(seed):
    from lab.mindL import childhood as C
    CHT.mkdir(parents=True, exist_ok=True)
    for p in PEOPLE:
        t0 = time.perf_counter()
        r = C.run_childhood(seed, p, CN, learner_cfg=CHILD_CFG, tag=TAG, teach=True, wflags=("drives2", "body2"), scr=CHT)
        print(f"childhood Z_eiv seed {seed} {p}: {r['seconds']} s (this call {time.perf_counter() - t0:.0f} s)", flush=True)


def run_adult(seed):
    out = SCR / f"b3u_{seed}.json"
    if out.exists():
        print("kept", out)
        return
    SCR.mkdir(parents=True, exist_ok=True)
    make_childhoods(seed)
    r = adult(seed, NIGHTS, CHT)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(r))
    tmp.rename(out)
    print(f"adult Z_eiv seed {seed}: {r['seconds']} s deaths {len(r['deaths'])}", flush=True)


def batch(par=2):
    jobs = todo()[:par]
    print(f"batch: {jobs}", flush=True)
    ps = [subprocess.Popen([sys.executable, "-m", "lab.mindL.b3u", "adult", str(s)]) for s in jobs]
    for p in ps:
        p.wait()
    print("batch done; missing:", len(todo()), flush=True)


def load():
    return {s: json.loads((SCR / f"b3u_{s}.json").read_text()) for s in SEEDS if (SCR / f"b3u_{s}.json").exists()}


def analyze():
    A = load()
    seeds = sorted(A)
    fp = lambda t, d=3: f"{t[0]:.{d}f} [{t[1]:.{d}f}, {t[2]:.{d}f}]"
    fm = lambda t, d=3: f"{t[0]:+.{d}f} [{t[1]:+.{d}f}, {t[2]:+.{d}f}]"
    out, J = [], {}
    P = out.append
    P(f"MINDL6 B3U TABLES (Z_eiv: FIX2 + f3_keep + f3_neg + f4_k 0 + watch_icpt; rw off). {len(seeds)} seeds {seeds}, {7 * len(seeds)} lives. Intervals: seed bootstrap 95 percent "
      f"(default_rng(2026), 2000 draws) over per-seed means.")
    P("")
    P("MECHANISM (gate): m_slope = slope on felt thirst of M[v] at the thirst drive, per life with cnt >= 1; point = mean over lives; interval over per-seed means. "
      "CLEAN iff |mean| <= 0.02 and the interval inside [-0.04, +0.04]. MET iff wait and gossip CLEAN at child end, adult night 45 and the end.")
    ok_all = True
    for v in ("wait", "gossip"):
        for pt in ("child", "n45", "end"):
            lives, per = [], []
            for s in seeds:
                m = A[s]["mech"].get(pt)
                xs = [m[p][v]["m_slope"] for p in m if p in PEOPLE and v in m[p] and m[p][v]["cnt"] >= 1] if m else []
                lives += xs
                if xs:
                    per.append(float(np.mean(xs)))
            if not lives:
                P(f"  {v:7s} {pt:5s} NO DATA")
                ok_all = False
                continue
            mean = float(np.mean(lives))
            lo, hi = B3.cl_n(np.array(per))[1:]
            clean = abs(mean) <= 0.02 and lo >= -0.04 and hi <= 0.04
            ok_all &= bool(clean)
            P(f"  {v:7s} {pt:5s} mean {mean:+.4f} over {len(lives)} lives; seed interval [{lo:+.4f}, {hi:+.4f}]; CLEAN {clean}")
            J[f"mech_{v}_{pt}"] = dict(mean=mean, lo=lo, hi=hi, n=len(lives), clean=bool(clean))
    P(f"  MECHANISM {'MET' if ok_all else 'NOT MET'}")
    J["mechanism_met"] = bool(ok_all)
    P("  references (not re-run): B3S Z_fixkeep wait -0.159, gossip -0.147; B3T Z_rw_child end of childhood wait -0.041, gossip -0.057.")
    P("")
    P("READINGS (none a gate): read-out at felt need 1.0 (ro1) and slope, mean over lives with cnt >= 1")
    for v in T.VERBS:
        row = []
        for pt in ("child", "n45", "end"):
            xs = [A[s]["mech"][pt][p][v] for s in seeds if A[s]["mech"].get(pt) for p in A[s]["mech"][pt] if p in PEOPLE and v in A[s]["mech"][pt][p] and A[s]["mech"][pt][p][v]["cnt"] >= 1]
            row.append(f"{pt}: slope {np.mean([x['m_slope'] for x in xs]):+.3f} ro1 {np.mean([x['ro1'] for x in xs]):+.3f} (n {len(xs)})" if xs else f"{pt}: n/a")
        P(f"  {v:7s} " + " | ".join(row))
    dead = np.array([len(A[s]["deaths"]) / 7 for s in seeds])
    causes = {}
    for s in seeds:
        for n, d in A[s]["deaths"].items():
            causes[d["cause"]] = causes.get(d["cause"], 0) + 1
    P(f"  deaths {sum(len(A[s]['deaths']) for s in seeds)} of {7 * len(seeds)}: dead share {fp(B3.cl_n(dead))} (against 0.01-0.03); causes {causes}")
    try:
        St = {s: B2.seed_stats(A[s]) for s in seeds}
        C = {s: S.cont(A[s]) for s in seeds}
        for k, nm in (("dep", "depletion"), ("burn", "burn"), ("x1", "X1"), ("x2", "X2")):
            P(f"  {nm}: {fp(B3.cl_n(np.array([St[s][k] for s in seeds])), 4)}")
        if all(C[s] is not None for s in seeds):
            lv = sum(C[s]["living"] for s in seeds)
            P(f"  S stillness-lock nights {sum(C[s]['still'] for s in seeds)} of {lv} living person-nights, lock deaths {sum(C[s]['lockdeaths'] for s in seeds)}; "
              f"walks per living person-night {sum(C[s]['walks'] for s in seeds) / max(1, lv):.3f}")
    except Exception as ex:                      # readings only: a failure here never touches the gate
        P(f"  (food-step / lock readings unavailable: {ex!r})")
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "tables.txt").write_text("\n".join(out))
    (RES / "tables.json").write_text(json.dumps(J, default=float))
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["adult", "batch", "todo", "analyze"])
    ap.add_argument("arg", nargs="?", default="")
    a = ap.parse_args()
    if a.stage == "adult":
        run_adult(int(a.arg))
    elif a.stage == "batch":
        batch(int(a.arg) if a.arg else 2)
    elif a.stage == "todo":
        print(todo())
    else:
        analyze()
