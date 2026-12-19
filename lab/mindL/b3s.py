"""mindL6 stage B3S: B3R's fixed2 re-run with the two F3 repairs (f3_keep, f3_neg); rule PASS_RULE_B3S.txt (written before any run it judges).
    python -m lab.mindL.b3s adult <arm> <seed>      one household's 90 adult nights from the stored B3R Z childhoods (skipped if its file exists)
    python -m lab.mindL.b3s drive [par]             every missing (arm, seed) file, `par` (2) processes at once; take lab.lock ONCE around this call
    python -m lab.mindL.b3s analyze
Arms: Z_fixkeep (fixed2 + f3_keep + f3_neg, f4_k 3), Z_fixkeep_k0 (the same with f4_k 0), Z_fixkeep_rep (noise floor: Z_fixkeep, seeds 11-15, tie-break generator
default_rng([7001, crc32(name)]) after loading). fixed2 reused from B3R, fixed from B3, rules from B2.
"""
import argparse
import json
import os
import pickle
import subprocess
import sys
import time
import zlib
from pathlib import Path

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")
from lab.mindL import b2 as B2
from lab.mindL import b3 as B3
from lab.mindL import b3r as R

SCR = Path(os.environ.get("MARK1_WORK") or os.path.expanduser("~/.cache/mark1-build")) / "mindL6/B3S"
CH = R.CH                                   # the stored B3R Z childhoods (made with the B3R mind; the repairs act in the adult only)
RES = Path(__file__).resolve().parents[1] / "results" / "mindL6" / "B3S"
SEEDS, NIGHTS, PEOPLE = B2.SEEDS, B2.NIGHTS, B2.PEOPLE
REP_SEEDS = (11, 12, 13, 14, 15)
KEEP = dict(f3_keep=True, f3_neg=True)
ARMS = {"Z_fixkeep": {**R.FIX2, **KEEP},
        "Z_fixkeep_k0": {**R.FIX2, **KEEP, "f4_k": 0.0},
        "Z_fixkeep_rep": {**R.FIX2, **KEEP}}


def _tiebreak(pol):
    """Noise floor: after the childhood's generator state is loaded, replace the choice generator by default_rng([7001, crc32(name)])."""
    agent = pol.agent

    def ag(p):
        new = p.name not in pol.agents
        a = agent(p)
        if new:
            a.rng = np.random.default_rng([7001, zlib.crc32(p.name.encode())])
        return a
    pol.agent = ag


def adult(arm, seed, nights, ch_dir=CH, cfg=None):
    from lab.mindL import childhood as C
    from lab.mindL import household as H
    rec = B3.Rec(nights)

    def hk(pol):
        B3._age_fix(pol)
        if arm == "Z_fixkeep_rep":
            _tiebreak(pol)
        rec.attach(pol)
    pre = {p: pickle.loads((ch_dir / f"childZ_{seed}_{p.replace(' ', '_')}_{B2.CHILD_NIGHTS}.pkl").read_bytes())["blob"] for p in PEOPLE}
    r = H.run_full(seed, nights, arm="cn2", lethal=True, res=True, drinks=True, flows=True, extra={**C.ADULT, **(ARMS[arm] if cfg is None else cfg)}, wflags=("body2",),
                   preload=pre, pol_hook=hk)
    return dict(deaths=r["deaths"], res=r["res"], drinks=r["drinks"], flows=r["flows"], seconds=r["seconds"], rec=rec.dump())


def seeds_of(arm):
    return REP_SEEDS if arm == "Z_fixkeep_rep" else SEEDS


def todo():
    return [(a, s) for a in ARMS for s in seeds_of(a) if not (SCR / f"b3s_{a}_{s}.json").exists()]


def run_adult(arm, seed):
    out = SCR / f"b3s_{arm}_{seed}.json"
    if out.exists():
        print("kept", out)
        return
    r = adult(arm, seed, NIGHTS)
    SCR.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(r))
    tmp.rename(out)
    print(f"adult {arm} seed {seed}: {r['seconds']} s deaths {len(r['deaths'])}", flush=True)


def drive(par=2):
    jobs, running = todo(), []
    print(f"{len(jobs)} runs to do, {par} at once", flush=True)
    env = {**os.environ}
    while jobs or running:
        running = [pr for pr in running if pr.poll() is None]
        while jobs and len(running) < par:
            a, s = jobs.pop(0)
            running.append(subprocess.Popen([sys.executable, "-m", "lab.mindL.b3s", "adult", a, str(s)], env=env))
        time.sleep(5)
    print("drive done; missing:", todo(), flush=True)


def load(arm, seeds):
    if arm.startswith("Z_"):
        return {s: json.loads((SCR / f"b3s_{arm}_{s}.json").read_text()) for s in seeds if (SCR / f"b3s_{arm}_{s}.json").exists()}
    return R.load(arm, seeds)


# ------------------------------------------------------------------------------------------ continuous measures (S, W, R, N), per living person-night
def cont(r):
    """Counts of one household: living person-nights (alive at the night's start: not dead at the end of the night before), stillness-lock nights (min reserve < 0.5, zero
    drinks, zero walks), walks, reversals (all and with relief offered), near-death nights (min < 0.15 and survived the night), and the lock deaths (a death whose last 3 nights,
    the death night and the two before it, were all stillness-lock nights). None when the stored run has no recorder fields."""
    rec, res, dr = r.get("rec"), r["res"], r["drinks"]
    if rec is None:
        return None
    living = still = walks = rev = off = near = 0
    lock = {m: [] for m in PEOPLE}
    for n in range(len(res)):
        for m in PEOPLE:
            if n > 0 and res[n - 1][m]["dead"]:
                lock[m].append(False)
                continue
            living += 1
            L = rec["L"][n].get(m, [0, 0, 0])
            walks += L[0]
            rev += L[1]
            off += L[2]
            x = res[n][m]
            s = x["min"] < 0.5 and dr[n].get(m, 0) == 0 and L[0] == 0
            still += int(s)
            near += int(x["min"] < 0.15 and not x["dead"])
            lock[m].append(s)
    ld = 0
    for m, v in r["deaths"].items():
        d = v["night"]
        ld += int(d >= 2 and all(lock[m][d - 2:d + 1]) and len(lock[m][d - 2:d + 1]) == 3)
    return dict(living=living, still=still, walks=walks, rev=rev, off=off, near=near, lockdeaths=ld)


def analyze():
    ci, cl_n, fp = B3.ci, B3.cl_n, lambda t, d=3: f"{t[0]:.{d}f} [{t[1]:.{d}f}, {t[2]:.{d}f}]"
    fm = lambda t, d=3: f"{t[0]:+.{d}f} [{t[1]:+.{d}f}, {t[2]:+.{d}f}]"
    names = ("rules", "full", "fixed", "fixed2", "Z_fixkeep", "Z_fixkeep_k0")
    A = {a: load(a, SEEDS) for a in names}
    arms = [a for a in names if A[a]]
    seeds = [s for s in SEEDS if all(s in A[a] for a in arms)]
    bt = B3._boot(len(seeds))
    cl = lambda v: ci(v, bt)
    S = {a: {s: B2.seed_stats(A[a][s]) for s in seeds} for a in arms}
    col = lambda a, k: np.array([S[a][s][k] for s in seeds], float)
    C = {a: {s: cont(A[a][s]) for s in seeds} for a in arms}
    haveC = {a: all(C[a][s] is not None for s in seeds) for a in arms}
    cc = lambda a, f: np.array([f(C[a][s]) for s in seeds], float)
    rate = {"stillrate": lambda c: c["still"] / max(1, c["living"]), "walkrate": lambda c: c["walks"] / max(1, c["living"]),
            "revrate": lambda c: c["rev"] / max(1, c["living"]), "offrate": lambda c: c["off"] / max(1, c["living"]),
            "nearrate": lambda c: c["near"] / max(1, c["living"])}
    for a in arms:
        if haveC[a]:
            for k, f in rate.items():
                for s in seeds:
                    S[a][s][k] = f(C[a][s])
            for s in seeds:
                S[a][s]["still"], S[a][s]["lockdeaths"] = C[a][s]["still"], C[a][s]["lockdeaths"]
    out, J = [], {}
    P = out.append
    P(f"MINDL6 B3S TABLES. {len(seeds)} seeds, {7 * len(seeds)} lives an arm, lethal family inn, body2, adult-only from the B3R Z childhoods. Intervals: seed bootstrap 95 percent "
      f"(numpy default_rng(2026), 2000 draws). Arms: {arms}. Continuous measures per person-night alive at the night's start (not dead at the end of the night before).")
    P("")
    P("M1 DEATHS")
    for a in arms:
        causes, who = {}, []
        for s in seeds:
            for n, v in A[a][s]["deaths"].items():
                causes[v["cause"]] = causes.get(v["cause"], 0) + 1
                who.append((s, n, v["cause"], v["night"]))
        th, de = cl(col(a, "thirst")), cl(col(a, "dead"))
        P(f"{a:13s} dead {col(a, 'dead').mean():.3f} thirst {col(a, 'thirst').mean():.3f} hunger {col(a, 'hunger').mean():.3f} other {col(a, 'other').mean():.3f}  thirst/seed {fp(th)}  dead/seed {fp(de)}  median first {np.median(col(a, 'first')):.0f}  all-dead households {int(col(a, 'allDead').sum())}  causes {causes}")
        if a.startswith("Z_"):
            P(f"    deaths (seed, person, cause, night): {who}")
        J[a] = dict(dead=de, thirst=th, causes=causes)
    P("")
    P("M2 THE FOOD STEP (per household, mean over seeds)")
    for a in arms:
        t = {k: cl(col(a, k)) for k in ("dep", "burn", "x1", "x2")}
        P(f"{a:13s} depletion {fp(t['dep'], 4)}  burn {fp(t['burn'], 4)}  X1 {fp(t['x1'], 2)}  X2 {fp(t['x2'], 4)}  drinks/living night {col(a, 'drinks').mean():.2f}")
        J[a].update(t)
    P("")
    P("CONTINUOUS MEASURES (per living person-night; arm mean with seed interval)")
    for a in arms:
        if not haveC[a]:
            P(f"{a:13s} NOT AVAILABLE (stored run has no recorder fields; not guessed)")
            continue
        t = {k: cl(col(a, k)) for k in ("stillrate", "walkrate", "revrate", "offrate", "nearrate")}
        sn, ld = int(sum(C[a][s]["still"] for s in seeds)), int(sum(C[a][s]["lockdeaths"] for s in seeds))
        lv = int(sum(C[a][s]["living"] for s in seeds))
        P(f"{a:13s} S lock nights {sn} of {lv} living person-nights (share {fp(t['stillrate'], 4)}), lock deaths {ld} of {int(sum(len(A[a][s]['deaths']) for s in seeds))}; "
          f"W walks {fp(t['walkrate'], 2)}; R reversals {fp(t['revrate'], 4)} (with relief offered {fp(t['offrate'], 4)}); N near-death {fp(t['nearrate'], 4)}")
        J[a].update(t, lockNights=sn, lockDeaths=ld, living=lv)
    P("")
    P("PAIRED DIFFERENCES (first minus second, by seed)")
    pairs = [x for x in (("Z_fixkeep", "rules"), ("Z_fixkeep", "fixed2"), ("Z_fixkeep", "fixed"), ("Z_fixkeep_k0", "Z_fixkeep"), ("Z_fixkeep_k0", "rules"), ("fixed2", "rules"), ("fixed", "rules"))
             if x[0] in arms and x[1] in arms]
    meas = (("thirst", "thirst share"), ("dead", "dead share"), ("dep", "depletion"), ("burn", "burn"), ("x1", "X1"), ("x2", "X2"), ("share", "kin share"),
            ("stillrate", "S stillness-lock share"), ("walkrate", "W walks"), ("revrate", "R reversals"), ("nearrate", "N near-death"))
    for k, nm in meas:
        P(f"  {nm}")
        for x, y in pairs:
            if k in rate and not (haveC[x] and haveC[y]):
                continue
            t = cl(col(x, k) - col(y, k))
            P(f"    {x:13s} minus {y:13s} {fm(t, 4):34s} {'excludes 0' if (t[1] > 0 or t[2] < 0) else 'includes 0'}")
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
        P(f"  {a:13s} family acts {F_}, lodger acts {L_}; share {fp(sh)}; ratio {fp(rc, 2)}; {'testable' if ok else 'NOT TESTABLE'}")
        J[a].update(share=sh, ratio=rc, testable=ok)
    P("")
    P("M4 households that all died: " + ", ".join(f"{a} {int(col(a, 'allDead').sum())}" for a in arms))
    P("")
    P("THE OWNER'S BAR (AQ4)")
    for a in ("Z_fixkeep", "Z_fixkeep_k0", "fixed2", "fixed"):
        if a not in arms:
            continue
        dep, dd, f = J[f"d_dep_{a}_rules"], J[f"d_dead_{a}_rules"], J[a]
        bdep, bdead = dep[2] < 0, dd[1] <= 0
        bkin = bool(f["testable"] and f["ratio"][1] > 1 and f["share"][1] > 0.5)
        P(f"  [{a}] B-DEP depletion minus rules {fm(dep, 4)}: entirely below 0? {bdep}")
        P(f"  [{a}] B-DEAD dead share minus rules {fm(dd, 4)}: lower bound at or below 0? {bdead}")
        P(f"  [{a}] B-KIN ratio {fp(f['ratio'], 2)} (lower > 1), share {fp(f['share'])} (lower > 0.5), testable {f['testable']}: {bkin}")
        P(f"  [{a}] VERDICT: {'YES' if (bdep and bdead and bkin) else 'NO'}" + ("" if (bdep and bdead and bkin) else "; failed: " + ", ".join(n for n, ok in (("B-DEP", bdep), ("B-DEAD", bdead), ("B-KIN", bkin)) if not ok)))
        J[f"bar_{a}"] = dict(bdep=bool(bdep), bdead=bool(bdead), bkin=bkin)
    P("")
    P("NOISE FLOOR (Z_fixkeep_rep minus Z_fixkeep, per seed on seeds 11-15; tie-break seed 7001; with 5 seeds the floor is crude)")
    Rp = load("Z_fixkeep_rep", REP_SEEDS)
    floor = {}
    if len(Rp) == len(REP_SEEDS) and "Z_fixkeep" in arms:
        rs = {s: B2.seed_stats(Rp[s]) for s in REP_SEEDS}
        rc_ = {s: cont(Rp[s]) for s in REP_SEEDS}
        for s in REP_SEEDS:
            for k, f in rate.items():
                rs[s][k] = f(rc_[s])
        for k, nm in (("dead", "dead share"), ("dep", "depletion"), ("burn", "burn"), ("walkrate", "W walks"), ("stillrate", "S stillness-lock share")):
            d = np.array([rs[s][k] - S["Z_fixkeep"][s][k] for s in REP_SEEDS], float)
            floor[k] = float(np.abs(d).max())
            P(f"  {nm:24s} diff per seed {[round(float(x), 4) for x in d]}  mean {d.mean():+.4f}  range [{d.min():+.4f}, {d.max():+.4f}]  largest abs {floor[k]:.4f}")
        J["noise_floor"] = floor
        P("  reading: a difference is 'above noise' only if its per-seed MEAN on seeds 11-15 exceeds the largest absolute replicate difference on that measure; else 'within noise'.")
        for x, y in (("Z_fixkeep", "fixed2"), ("Z_fixkeep_k0", "Z_fixkeep")):
            if x in arms and y in arms:
                ix = [seeds.index(s) for s in REP_SEEDS if s in seeds]
                for k, nm in (("dead", "dead share"), ("dep", "depletion"), ("burn", "burn"), ("walkrate", "W walks"), ("stillrate", "S stillness-lock share")):
                    if k in rate and not (haveC[x] and haveC[y]):
                        continue
                    d = float((col(x, k) - col(y, k))[ix].mean())
                    P(f"  {x} minus {y} on seeds 11-15, {nm}: mean {d:+.4f} vs floor {floor[k]:.4f}: {'ABOVE NOISE' if abs(d) > floor[k] else 'within noise'}")
                    J[f"noise_{k}_{x}_{y}"] = dict(mean=d, floor=floor[k], above=bool(abs(d) > floor[k]))
    else:
        P("  NOT AVAILABLE (replicate runs missing)")
    P("")
    P("READINGS (none a gate)")
    if "Z_fixkeep" in arms:
        d = J["Z_fixkeep"]["dead"]
        P(f"  (T) Z_fixkeep dead share {fp(d)} against 0.01-0.03; point inside: {0.01 <= d[0] <= 0.03}")
        P("  (W) burn and X1: " + "; ".join(f"{a} burn {J[a]['burn'][0]:.3f} X1 {J[a]['x1'][0]:.1f}" for a in ("Z_fixkeep", "Z_fixkeep_k0", "fixed2", "fixed", "rules") if a in J))
    P("  NEXT QUESTION (rule, whatever B3S shows): the phantom thirst relief learned by the world model for wait and gossip (main cause, diag.md), extrapolation beyond the trained range (secondary); cross-need subtraction in F1 was found NOT a cause.")
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "tables.txt").write_text("\n".join(out))
    (RES / "tables.json").write_text(json.dumps(J, default=float))
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["adult", "drive", "analyze"])
    ap.add_argument("arm", nargs="?", default="")
    ap.add_argument("seed", nargs="?", type=int, default=0)
    a = ap.parse_args()
    if a.stage == "adult":
        run_adult(a.arm, a.seed)
    elif a.stage == "drive":
        drive(int(a.arm) if a.arm else 2)
    else:
        analyze()
