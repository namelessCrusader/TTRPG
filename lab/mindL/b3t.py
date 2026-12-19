"""mindL6 stage B3T: Z_fixkeep with the world model learning by Rescorla and Wagner (option rw); rule PASS_RULE_B3T.txt (written before any run it judges).
    python -m lab.mindL.b3t adult <arm> <seed>      one household's 90 adult nights (Z_rw_child: its 7 new childhoods first); skipped if its file exists
    python -m lab.mindL.b3t batch [par]             the next `par` (2) missing (arm, seed) jobs in parallel, then exit; take lab.lock around THIS call (one batch per hold)
    python -m lab.mindL.b3t todo                    the missing jobs
    python -m lab.mindL.b3t analyze                 tables.txt and tables.json in lab/results/mindL6/B3T/
Arms: Z_rw_adult (Z_fixkeep + rw, adult-only from the stored B3R Z childhoods), Z_rw_child (rw from birth: new childhoods, tag T, cached under scratch), Z_rw_adult_rep (noise
floor: Z_rw_adult on seeds 11-15, tie-break generator default_rng([7001, crc32(name)])), Z_fixkeep_mech (Z_fixkeep re-run, rw OFF, with the world-model snapshots only, to give the
mechanism check its seed-paired reference; its nights must equal the stored B3S Z_fixkeep nights exactly). Reused, not re-run: Z_fixkeep, Z_fixkeep_k0 (B3S), fixed2 (B3R), fixed (B3), full, rules (B2).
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

SCR = Path(os.environ.get("MARK1_WORK") or os.path.expanduser("~/.cache/mark1-build")) / "mindL6/B3T"
CHT = SCR / "childhoods"
RES = Path(__file__).resolve().parents[1] / "results" / "mindL6" / "B3T"
SEEDS, NIGHTS, PEOPLE, CN = B2.SEEDS, B2.NIGHTS, B2.PEOPLE, B2.CHILD_NIGHTS
REP_SEEDS = S.REP_SEEDS
RW = dict(rw=True)
BASE = {**R.FIX2, **S.KEEP}
ARMS = {"Z_rw_adult": {**BASE, **RW}, "Z_rw_child": {**BASE, **RW}, "Z_rw_adult_rep": {**BASE, **RW}, "Z_fixkeep_mech": dict(BASE)}
CHILD_CFG = {**BASE, **RW, "concerns": "cn2"}          # the childhood of Z_rw_child: B3R's fixed2 childhood + f3_keep + f3_neg + rw
TAG = "T"
VERBS = ("wait", "gossip", "drink", "eat", "serve")
MECH_NIGHT = 44                                         # the end of adult night index 44 = after 45 adult nights


def seeds_of(arm):
    return REP_SEEDS if arm == "Z_rw_adult_rep" else SEEDS


def todo():
    return [(a, s) for a in ARMS for s in seeds_of(a) if not (SCR / f"b3t_{a}_{s}.json").exists()]


# ------------------------------------------------------------------------------------------ the mechanism snapshot (reads only)
def snap_wm(wm):
    """Per verb: the thirst row of the world model: intercept and slope on felt thirst of M[v], the full read-out (M[v] z plus pk-weighted event terms; context excluded) at
    felt thirst 0 and 1 (other inputs 0), the verb's experience count, and, with rw, pk[v] and the event cues' thirst slopes."""
    from lab.mindL import reader
    from lab.mindL.drives2 import IT
    c0 = 1 + reader.NK
    zd = wm.M.shape[2]
    z0, z1 = np.zeros(zd), np.zeros(zd)
    z0[0] = z1[0] = 1.0
    z1[c0 + IT] = 1.0
    out = {}
    for v in VERBS:
        i = reader.VI[v]
        ro = wm.predict_vz(np.array([i, i]), np.stack([z0, z1]))[:, IT]
        d = dict(m_int=float(wm.M[i][IT, 0]), m_slope=float(wm.M[i][IT, c0 + IT]), ro0=float(ro[0]), ro1=float(ro[1]), cnt=float(wm.cnt[i]))
        if wm.rw:
            d["pk"] = [float(x) for x in wm.pk[i]]
        out[v] = d
    if wm.rw:
        out["_cues"] = dict(C_int=float(wm.C[IT, 0]), C_slope=float(wm.C[IT, c0 + IT]), E_int=[float(wm.E[k][IT, 0]) for k in range(len(wm.E))],
                            E_slope=[float(wm.E[k][IT, c0 + IT]) for k in range(len(wm.E))])
    return out


def snap_blob(blob):
    return snap_wm(pickle.loads(blob)["parts"]["wm"])


# ------------------------------------------------------------------------------------------ runs
def adult(arm, seed, nights, ch_dir, cfg=None):
    from lab.mindL import childhood as C
    from lab.mindL import household as H
    rec = B3.Rec(nights)
    box = {}
    tag = TAG if arm == "Z_rw_child" else "Z"
    cfg = ARMS[arm] if cfg is None else cfg

    def hk(pol):
        B3._age_fix(pol)
        if arm == "Z_rw_adult_rep":
            S._tiebreak(pol)
        rec.attach(pol)
        box["pol"] = pol
        ne = pol.night_end

        def ne2(w, night):
            ne(w, night)
            if night == MECH_NIGHT:
                box["n45"] = {n: snap_wm(a.wm) for n, a in pol.agents.items() if hasattr(a, "wm")}
        pol.night_end = ne2
    pre = {p: pickle.loads((ch_dir / f"child{tag}_{seed}_{p.replace(' ', '_')}_{CN}.pkl").read_bytes())["blob"] for p in PEOPLE}
    r = H.run_full(seed, nights, arm="cn2", lethal=True, res=True, drinks=True, flows=True, extra={**C.ADULT, **cfg}, wflags=("body2",), preload=pre, pol_hook=hk)
    mech = dict(child={p: snap_blob(pre[p]) for p in PEOPLE}, n45=box.get("n45"), end={n: snap_wm(a.wm) for n, a in box["pol"].agents.items() if hasattr(a, "wm")})
    return dict(deaths=r["deaths"], res=r["res"], drinks=r["drinks"], flows=r["flows"], seconds=r["seconds"], rec=rec.dump(), mech=mech)


def make_childhoods(seed):
    from lab.mindL import childhood as C
    CHT.mkdir(parents=True, exist_ok=True)
    for p in PEOPLE:
        t0 = time.perf_counter()
        r = C.run_childhood(seed, p, CN, learner_cfg=CHILD_CFG, tag=TAG, teach=True, wflags=("drives2", "body2"), scr=CHT)
        print(f"childhood Z_rw_child seed {seed} {p}: {r['seconds']} s (this call {time.perf_counter() - t0:.0f} s)", flush=True)


def run_adult(arm, seed):
    out = SCR / f"b3t_{arm}_{seed}.json"
    if out.exists():
        print("kept", out)
        return
    SCR.mkdir(parents=True, exist_ok=True)
    if arm == "Z_rw_child":
        make_childhoods(seed)
    r = adult(arm, seed, NIGHTS, CHT if arm == "Z_rw_child" else R.CH)
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(r))
    tmp.rename(out)
    print(f"adult {arm} seed {seed}: {r['seconds']} s deaths {len(r['deaths'])}", flush=True)


def batch(par=2):
    jobs = todo()[:par]
    print(f"batch: {jobs}", flush=True)
    ps = [subprocess.Popen([sys.executable, "-m", "lab.mindL.b3t", "adult", a, str(s)]) for a, s in jobs]
    for p in ps:
        p.wait()
    print("batch done; missing:", len(todo()), flush=True)


def load(arm, seeds):
    if arm in ARMS:
        return {s: json.loads((SCR / f"b3t_{arm}_{s}.json").read_text()) for s in seeds if (SCR / f"b3t_{arm}_{s}.json").exists()}
    return S.load(arm, seeds)


# ------------------------------------------------------------------------------------------ analysis
def analyze():
    ci, fp = B3.ci, lambda t, d=3: f"{t[0]:.{d}f} [{t[1]:.{d}f}, {t[2]:.{d}f}]"
    fm = lambda t, d=3: f"{t[0]:+.{d}f} [{t[1]:+.{d}f}, {t[2]:+.{d}f}]"
    names = ("rules", "full", "fixed", "fixed2", "Z_fixkeep", "Z_rw_adult", "Z_rw_child")
    A = {a: load(a, SEEDS) for a in names}
    arms = [a for a in names if A[a]]
    seeds = [s for s in SEEDS if all(s in A[a] for a in arms)]
    bt = B3._boot(len(seeds))
    cl = lambda v: ci(v, bt)
    St = {a: {s: B2.seed_stats(A[a][s]) for s in seeds} for a in arms}
    col = lambda a, k: np.array([St[a][s][k] for s in seeds], float)
    C = {a: {s: S.cont(A[a][s]) for s in seeds} for a in arms}
    haveC = {a: all(C[a][s] is not None for s in seeds) for a in arms}
    rate = {"stillrate": lambda c: c["still"] / max(1, c["living"]), "walkrate": lambda c: c["walks"] / max(1, c["living"]),
            "revrate": lambda c: c["rev"] / max(1, c["living"]), "offrate": lambda c: c["off"] / max(1, c["living"]),
            "nearrate": lambda c: c["near"] / max(1, c["living"])}
    for a in arms:
        if haveC[a]:
            for s in seeds:
                for k, f in rate.items():
                    St[a][s][k] = f(C[a][s])
                St[a][s]["still"], St[a][s]["lockdeaths"] = C[a][s]["still"], C[a][s]["lockdeaths"]
    out, J = [], {}
    P = out.append
    P(f"MINDL6 B3T TABLES. {len(seeds)} seeds, {7 * len(seeds)} lives an arm, lethal family inn, body2. Z_rw_adult: adult-only from the B3R Z childhoods; Z_rw_child: new childhoods with rw from "
      f"birth (with f3_keep and f3_neg on in the childhood too). Intervals: seed bootstrap 95 percent (numpy default_rng(2026), 2000 draws). Arms: {arms}.")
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
        J[a] = dict(dead=de, thirst=th, causes=causes, deaths=who)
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
    rwa = [a for a in ("Z_rw_adult", "Z_rw_child") if a in arms]
    pairs = [(x, y) for x in rwa for y in ("rules", "Z_fixkeep", "fixed2") if y in arms]
    if "Z_rw_child" in arms and "Z_rw_adult" in arms:
        pairs.append(("Z_rw_child", "Z_rw_adult"))
    pairs += [(x, y) for x, y in (("Z_fixkeep", "rules"), ("fixed2", "rules")) if x in arms and y in arms]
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
        F_, L_ = sum(St[a][s]["fam"] for s in seeds), sum(St[a][s]["lod"] for s in seeds)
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
    for a in rwa + [x for x in ("Z_fixkeep", "fixed2") if x in arms]:
        dep, dd, f = J[f"d_dep_{a}_rules"], J[f"d_dead_{a}_rules"], J[a]
        bdep, bdead = dep[2] < 0, dd[1] <= 0
        bkin = bool(f["testable"] and f["ratio"][1] > 1 and f["share"][1] > 0.5)
        P(f"  [{a}] B-DEP depletion minus rules {fm(dep, 4)}: entirely below 0? {bdep}")
        P(f"  [{a}] B-DEAD dead share minus rules {fm(dd, 4)}: lower bound at or below 0? {bdead}")
        P(f"  [{a}] B-KIN ratio {fp(f['ratio'], 2)} (lower > 1), share {fp(f['share'])} (lower > 0.5), testable {f['testable']}: {bkin}")
        P(f"  [{a}] VERDICT: {'YES' if (bdep and bdead and bkin) else 'NO'}" + ("" if (bdep and bdead and bkin) else "; failed: " + ", ".join(n for n, ok in (("B-DEP", bdep), ("B-DEAD", bdead), ("B-KIN", bkin)) if not ok)))
        J[f"bar_{a}"] = dict(bdep=bool(bdep), bdead=bool(bdead), bkin=bkin, yes=bool(bdep and bdead and bkin))
    P("  headline verdict: Z_rw_child (the change from birth); Z_rw_adult is the patch reading.")
    P("")
    # ---- noise floor
    P("NOISE FLOOR (Z_rw_adult_rep minus Z_rw_adult, per seed on seeds 11-15; tie-break seed 7001; with 5 seeds the floor is crude)")
    Rp = load("Z_rw_adult_rep", REP_SEEDS)
    floor = {}
    if len(Rp) == len(REP_SEEDS) and "Z_rw_adult" in arms:
        rs = {s: B2.seed_stats(Rp[s]) for s in REP_SEEDS}
        rc_ = {s: S.cont(Rp[s]) for s in REP_SEEDS}
        for s in REP_SEEDS:
            for k, f in rate.items():
                rs[s][k] = f(rc_[s])
        for k, nm in (("dead", "dead share"), ("dep", "depletion"), ("burn", "burn"), ("walkrate", "W walks"), ("stillrate", "S stillness-lock share")):
            d = np.array([rs[s][k] - St["Z_rw_adult"][s][k] for s in REP_SEEDS], float)
            floor[k] = float(np.abs(d).max())
            P(f"  {nm:24s} diff per seed {[round(float(x), 4) for x in d]}  mean {d.mean():+.4f}  range [{d.min():+.4f}, {d.max():+.4f}]  largest abs {floor[k]:.4f}")
        J["noise_floor"] = floor
        P("  reading: a difference is 'above noise' only if its per-seed MEAN on seeds 11-15 exceeds the largest absolute replicate difference on that measure; else 'within noise'.")
        ix = [seeds.index(s) for s in REP_SEEDS if s in seeds]
        for x, y in [(x, "Z_fixkeep") for x in rwa] + ([("Z_rw_child", "Z_rw_adult")] if len(rwa) == 2 else []):
            for k, nm in (("dead", "dead share"), ("dep", "depletion"), ("burn", "burn"), ("walkrate", "W walks"), ("stillrate", "S stillness-lock share")):
                if k in rate and not (haveC[x] and haveC[y]):
                    continue
                d = float((col(x, k) - col(y, k))[ix].mean())
                P(f"  {x} minus {y} on seeds 11-15, {nm}: mean {d:+.4f} vs floor {floor[k]:.4f}: {'ABOVE NOISE' if abs(d) > floor[k] else 'within noise'}")
                J[f"noise_{k}_{x}_{y}"] = dict(mean=d, floor=floor[k], above=bool(abs(d) > floor[k]))
    else:
        P("  NOT AVAILABLE (replicate runs missing)")
    P("")
    # ---- mechanism check
    P("MECHANISM CHECK (the world model's learned thirst weight of wait and gossip, read from the minds' saved matrices; per person-seed, then per seed mean, then seed interval)")
    P("  slope = M[v] thirst row on felt thirst; read-out at felt thirst 1.0 = M[v] z plus pk-weighted event terms (rw arms; the context cue excluded). Z_fixkeep reference from the "
      "rule: -0.118 (wait), -0.099 (gossip); threshold: magnitude at most half = 0.059, 0.050.")
    ref = load("Z_fixkeep_mech", SEEDS)
    P(f"  Z_fixkeep_mech (Z_fixkeep re-run with rw off and the recorder): {len(ref)} seeds; nights equal the stored Z_fixkeep: "
      f"{(all(all(ref[s][k] == A['Z_fixkeep'][s][k] for k in ('res', 'drinks', 'deaths')) for s in ref if s in A['Z_fixkeep']) if ref else 'n/a (none run yet)')}")
    M = {}

    def per_seed(src, point, verb, key):
        """seed -> mean over persons of the value (None if absent)."""
        o = {}
        for s, r in src.items():
            if s not in seeds or r.get("mech") is None:
                continue
            m = r["mech"].get(point)
            if not m:
                continue
            xs = [m[p][verb][key] for p in m if verb in m[p] and p in PEOPLE]
            if xs:
                o[s] = float(np.mean(xs))
        return o
    sources = {"Z_fixkeep": ref, "Z_rw_adult": A["Z_rw_adult"] if "Z_rw_adult" in arms else {}, "Z_rw_child": A["Z_rw_child"] if "Z_rw_child" in arms else {}}
    # childhood end: Z_fixkeep and Z_rw_adult share the stored B3R Z childhood; Z_rw_child its own
    pts = ("child", "n45", "end")
    for a, src in sources.items():
        for pt in pts:
            for v in ("wait", "gossip"):
                for key in ("m_slope", "ro1"):
                    M[(a, pt, v, key)] = per_seed(src, pt, v, key)
    met = {}
    for a in ("Z_rw_adult", "Z_rw_child"):
        if a not in arms:
            continue
        for pt in ("n45", "end"):
            ok_all = True
            for v, thr in (("wait", 0.059), ("gossip", 0.050)):
                x, r0 = M[(a, pt, v, "ro1")], M[("Z_fixkeep", pt, v, "ro1")]
                ss = [s for s in seeds if s in x and s in r0]
                if not ss:
                    ok_all = False
                    continue
                mean = float(np.mean([x[s] for s in ss]))
                d = cl_n_pair(np.array([x[s] - r0[s] for s in ss]))
                half = abs(mean) <= thr
                above = d[1] > 0
                ok_all &= bool(half and above)
                P(f"  [{a} at {pt}] {v}: arm mean read-out at thirst 1.0 {mean:+.4f} (limit magnitude {thr}: {half}); Z_fixkeep mean {np.mean([r0[s] for s in ss]):+.4f}; "
                  f"paired arm minus Z_fixkeep {fm(d, 4)} (interval entirely above 0: {above})")
                J[f"mech_{a}_{pt}_{v}"] = dict(mean=mean, half=bool(half), diff=d, above=bool(above), fixkeep=float(np.mean([r0[s] for s in ss])),
                                                slope=float(np.mean([M[(a, pt, v, 'm_slope')][s] for s in ss if s in M[(a, pt, v, 'm_slope')]] or [float('nan')])))
            met[(a, pt)] = ok_all
            P(f"  [{a} at {pt}] MECHANISM {'MET' if ok_all else 'NOT MET'} (both wait and gossip)")
        both = met.get((a, "n45"), False) and met.get((a, "end"), False)
        P(f"  [{a}] HEADLINE MECHANISM (MET at both adult night 45 and the end of the adult run): {'MET' if both else 'NOT MET'}")
        J[f"mech_{a}"] = dict(n45=bool(met.get((a, 'n45'))), end=bool(met.get((a, 'end'))), met=bool(both))
    P("  per-point means (slope of M[v] on felt thirst | read-out at thirst 1.0), mean over seeds of the per-seed mean over the persons:")
    for a in sources:
        for pt in pts:
            row = []
            for v in ("wait", "gossip"):
                ms, rs_ = M[(a, pt, v, "m_slope")], M[(a, pt, v, "ro1")]
                row.append(f"{v}: {np.mean(list(ms.values())) if ms else float('nan'):+.4f} | {np.mean(list(rs_.values())) if rs_ else float('nan'):+.4f}")
            P(f"    {a:11s} {pt:6s} " + "   ".join(row))
            J[f"mechrow_{a}_{pt}"] = row
    P("  rw arms: the learned frequency pk[v] (intake, served) and the cues, mean over person-seeds at the end of the adult run:")
    for a in ("Z_rw_adult", "Z_rw_child"):
        if a not in arms:
            continue
        for v in ("wait", "gossip", "drink", "eat", "serve"):
            pk = [A[a][s]["mech"]["end"][p][v]["pk"] for s in seeds for p in A[a][s]["mech"]["end"] if p in PEOPLE and v in A[a][s]["mech"]["end"][p]]
            ro = [A[a][s]["mech"]["end"][p][v]["ro1"] for s in seeds for p in A[a][s]["mech"]["end"] if p in PEOPLE and v in A[a][s]["mech"]["end"][p]]
            if pk:
                P(f"    {a:11s} {v:7s} pk intake {np.mean([x[0] for x in pk]):.3f} served {np.mean([x[1] for x in pk]):.3f}; read-out at thirst 1.0 {np.mean(ro):+.4f}")
                J[f"pk_{a}_{v}"] = dict(intake=float(np.mean([x[0] for x in pk])), served=float(np.mean([x[1] for x in pk])), ro1=float(np.mean(ro)))
        cu = [A[a][s]["mech"]["end"][p]["_cues"] for s in seeds for p in A[a][s]["mech"]["end"] if p in PEOPLE and "_cues" in A[a][s]["mech"]["end"][p]]
        if cu:
            P(f"    {a:11s} cues' thirst row, mean: C int {np.mean([c['C_int'] for c in cu]):+.4f} slope {np.mean([c['C_slope'] for c in cu]):+.4f}; "
              f"E_intake int {np.mean([c['E_int'][0] for c in cu]):+.4f} slope {np.mean([c['E_slope'][0] for c in cu]):+.4f}; "
              f"E_served int {np.mean([c['E_int'][1] for c in cu]):+.4f} slope {np.mean([c['E_slope'][1] for c in cu]):+.4f}")
    P("")
    P("READINGS (none a gate)")
    for a in rwa:
        d = J[a]["dead"]
        P(f"  (T) {a} dead share {fp(d)} against 0.01-0.03; point inside: {0.01 <= d[0] <= 0.03}")
    P("  (W) burn and X1: " + "; ".join(f"{a} burn {J[a]['burn'][0]:.3f} X1 {J[a]['x1'][0]:.1f}" for a in ("Z_rw_adult", "Z_rw_child", "Z_fixkeep", "fixed2", "rules") if a in J))
    RES.mkdir(parents=True, exist_ok=True)
    (RES / "tables.txt").write_text("\n".join(out))
    (RES / "tables.json").write_text(json.dumps(J, default=float))
    print("\n".join(out))


def cl_n_pair(v):
    """Interval over a vector of seed values: the same generator (default_rng(2026), 2000 draws)."""
    return B3.cl_n(v)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["adult", "batch", "todo", "analyze"])
    ap.add_argument("arm", nargs="?", default="")
    ap.add_argument("seed", nargs="?", type=int, default=0)
    a = ap.parse_args()
    if a.stage == "adult":
        run_adult(a.arm, a.seed)
    elif a.stage == "batch":
        batch(int(a.arm) if a.arm else 2)
    elif a.stage == "todo":
        print(todo())
    else:
        analyze()
