"""M-Lab 3a drivers: gates V1-V7 and tests T1-T8 of PASS_RULE_M3A.txt (core in m3a_chiral.py).
Usage: python lab/magicL/m3a_drive.py <task> [args]; every task writes lab/results/magicL/M3/3a_<task>.json and resumes."""
import sys, os, json, time
import numpy as np
from scipy.integrate import quad
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m3a_chiral import *

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'magicL', 'M3')
os.makedirs(RES, exist_ok=True)
ZH = np.array([0, 0, 1.0])
GEO = {'G1': 0.8, 'G2': 0.5, 'G3': 0.3}


def jdump(name, obj):
    with open(os.path.join(RES, name), 'w') as f:
        json.dump(obj, f, indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))


def jload(name):
    p = os.path.join(RES, name)
    return json.load(open(p)) if os.path.exists(p) else None


def slab(geo='G1', dp=1.0, theta=0.8, **kw):
    """confined slab (L3_DESIGN 2.2): lateral 2p, thickness d = dp * p, h = p/Np (Np = 20 G1, 32 G2, 52 G3)."""
    eps = GEO[geo]; Np = {'G1': 20, 'G2': 32, 'G3': 52}[geo]
    h = 2 * np.pi / Np
    Nz = int(round(dp * Np)) - 1
    return Box((2 * Np, 2 * Np, Nz), h, eps, theta, **kw)


def uniform_state(b):
    return np.broadcast_to(uniaxial_c(ZH)[:, None, None, None], (5,) + b.N).copy()


def positions(b):
    Nx, Ny, Nz = b.N
    x = (np.arange(Nx) - Nx / 2 + 0.5) * b.h; y = (np.arange(Ny) - Ny / 2 + 0.5) * b.h
    z = (np.arange(1, Nz + 1) - (Nz + 1) / 2) * b.h
    return np.stack(np.meshgrid(x, y, z, indexing='ij'))


def hopf_start(b, D_over_p, bg=0.0):
    """Hopf-map start of diameter D = D_over_p * p (D = 2 x midplane radius of n_z = 0, = 2(1+sqrt2) rho0), blended to
    the uniform vertical state outside r > 2.2 rho0."""
    rho = D_over_p * 2 * np.pi / (2 * (1 + np.sqrt(2)))
    X = positions(b)
    n = -hopf_texture(X, rho)  # background +z
    r = np.sqrt((X ** 2).sum(0)) / rho
    g = np.clip((3.2 - r) / 1.0, 0, 1)
    g = g * g * (3 - 2 * g)
    nz = np.zeros_like(n); nz[2] = 1
    m = g * n + (1 - g) * nz
    m = m / np.linalg.norm(m, axis=0)
    return uniaxial_c(m), n


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


# =====================================================================================================
def V1():
    rng = np.random.default_rng(1)
    out = []
    for geo, th, sg, Cf in [('G1', 0.5, 1, 0), ('G1', 0.95, 1, 0), ('G1', 0.5, -1, 0), ('G1', 0.95, -1, 0),
                            ('G1', 0.5, 1, 0.8), ('G1', 0.95, -1, 0.8), ('G2', 0.8, 1, 0.5)]:
        b = slab(geo, 1.0, th, sgn=sg, Cf=Cf, afield=(1, 0.3, 0.2))
        errs = []
        for _ in range(20):
            c = uniform_state(b) + 0.4 * rng.standard_normal((5,) + b.N)
            E, F = b.EF(c)
            v = rng.standard_normal(c.shape); d = 2e-3 / np.abs(v).max()
            f_ = lambda m: b.EF(c + m * d * v)[0]
            fd = (8 * (f_(1) - f_(-1)) - (f_(2) - f_(-2))) / (12 * d)  # 4th-order central difference
            an = (F * v).sum() * b.h ** 3
            errs.append(abs(fd - an) / abs(an))
        T, dec = b.decomposition(c)
        out.append(dict(geo=geo, theta=th, sgn=sg, Cf=Cf, max_rel_err=max(errs), decomposition_rel=dec))
        log('V1', out[-1])
    ok = all(o['max_rel_err'] < 1e-7 and o['decomposition_rel'] < 1e-12 for o in out)
    jdump('3a_V1.json', dict(rows=out, PASS=ok)); return ok


def helix_energy_density(q, theta=0.8, eps=0.1, sgn=1, Np=100, ntw=4):
    """relax a helix of ntw turns of wavenumber q in a periodic z box; returns (energy density, c)."""
    L = ntw * 2 * np.pi / q
    N = ntw * Np
    h = L / N
    b = Box((1, 1, N), h, eps, theta, zper=True, sgn=sgn)
    z = (np.arange(N) + 0.5) * h
    n = np.stack([np.cos(q * z), np.sin(q * z), 0 * z])[:, None, None, :]
    c = uniaxial_c(n)
    c, E, fm, nit = b.relax(c, gtol=1e-8)
    return E / b.vol, fm, c, b


def V2():
    res = {}
    for sgn in (1, -1):
        qs = np.array([0.97, 0.985, 1.0, 1.015, 1.03]) * sgn
        es = []
        for q in qs:
            e, fm, c, b = helix_energy_density(q, sgn=sgn)
            es.append(e)
        # also negative q (opposite handedness) check
        pa = np.polyfit(qs, es, 2); qstar = -pa[1] / (2 * pa[0])
        # unwinding the sign: energy at q = -1
        e_neg, *_ = helix_energy_density(-1.0 * sgn, sgn=sgn)
        # uniaxial ansatz minimum
        S0, A, Bc = landau_params(0.8)
        lam = (S0 / 0.4) ** 2 / 0.1 ** 2
        from scipy.optimize import minimize_scalar
        r = minimize_scalar(lambda s: lam * (A * s * s - Bc * s ** 3 + s ** 4) - s * s, bounds=(0.3, 1.5), method='bounded',
                            options=dict(xatol=1e-12))
        e1 = es[2]
        e_neg = e_neg
        res[str(sgn)] = dict(qstar=qstar, e_q1=e1, e_neg_q=e_neg, e_ansatz=r.fun, rel_e=(e1 - r.fun) / abs(r.fun), pitch_err=qstar - 1.0,
                             S_helix_mid=float(np.sqrt(1.5 * np.sum(Q_from_c(c) ** 2, axis=(0, 1))).mean()))
        log('V2', sgn, res[str(sgn)])
    p, m = res['1'], res['-1']
    ok = abs(abs(p['qstar']) - 1) < 0.01 and abs(abs(m['qstar']) - 1) < 0.01 and abs(p['rel_e']) < 0.02 and abs(m['rel_e']) < 0.02
    hand = p['qstar'] > 0 > m['qstar'] and p['e_neg_q'] > p['e_q1'] and m['e_neg_q'] > m['e_q1']  # opposite signs of the twist minimise
    jdump('3a_V2.json', dict(res=res, handedness_reverses=bool(hand), PASS=bool(ok and hand))); return ok and hand


def bp_energy(rho_h):
    h = 1.0 / rho_h; Nn = int(round(64 * rho_h)) + 1
    x = (np.arange(Nn) - (Nn - 1) / 2) * h
    X, Y = np.meshgrid(x, x, indexing='ij')
    r = np.sqrt(X ** 2 + Y ** 2) + 1e-300
    t = 2 * np.arctan(1.0 / r)
    nvec = np.stack([np.sin(t) * X / r, np.sin(t) * Y / r, np.cos(t)])
    E = 0.0
    for ax in (1, 2):
        a = nvec; bnd = np.roll(nvec, -1, ax)
        d = (a * bnd).sum(0)
        sl = [slice(None)] * 2; sl[ax - 1] = slice(0, Nn - 1)
        E += (1 - d ** 2)[tuple(sl)].sum()
    return E


def bp_ref(Lh):
    def inner(x):
        a2 = x * x + 1.0
        f = lambda y: y / (2 * a2 * (a2 + y * y)) + np.arctan(y / np.sqrt(a2)) / (2 * a2 ** 1.5)
        return 8 * 2 * f(Lh)
    return quad(inner, -Lh, Lh, epsabs=1e-13, epsrel=1e-13)[0]


def V3():
    ref = bp_ref(32.0)
    rows = []
    for rh in (4, 8, 16, 32):
        E = bp_energy(rh); rows.append(dict(rho_over_h=rh, E=E, ref=ref, rel=(E - ref) / ref))
        log('V3', rows[-1])
    err = [abs(r['rel']) for r in rows]
    order = [np.log(err[i] / err[i + 1]) / np.log(2) for i in range(3)]
    ok = err[2] < 1e-3 and all(1.8 <= o <= 2.2 for o in order)
    jdump('3a_V3.json', dict(rows=rows, orders=order, disc_formula_4pi_K=8 * np.pi, PASS=bool(ok))); return ok


def V4():
    rows = {}
    rho = 16.0; h = 1.0
    N = 96
    x = (np.arange(N) - (N - 1) / 2) * h
    X = np.stack(np.meshgrid(x, x, x, indexing='ij'))
    cases = dict(hopf=hopf_texture(X, rho), mirror=hopf_texture(X * np.array([-1, 1, 1])[:, None, None, None], rho),
                 uniform=np.stack([0 * X[0], 0 * X[0], 1 + 0 * X[0]]), hopf2=hopf_texture(X, rho, p=2, q=1))
    want = dict(hopf=1, mirror=-1, uniform=0, hopf2=2)
    ok = True
    for k, n in cases.items():
        idx, raw, ns = hopf_index(n, h, periodic=(False, False, False))
        ab = hopf_AB(n, h)
        rows[k] = dict(index=idx, raw=raw, nseg=ns, AB=ab, want=want[k], AB_err=abs(abs(ab) - abs(want[k])))
        ok &= (idx == want[k]) and (rows[k]['AB_err'] < 2e-2)
        log('V4', k, rows[k])
    jdump('3a_V4.json', dict(rows=rows, PASS=bool(ok))); return ok


def V5():
    L = 40.0; N = 800; h = L / N; z = (np.arange(N) + 0.5) * h
    rows = []
    for Cf in (1.6, 2.0, 2.4, 2.8, 3.2, 3.6):
        b = Box((1, 1, N), h, 0.1, 0.8, zper=True, Cf=Cf, afield=(1, 0, 0))
        # uniform along a
        cu = uniaxial_c(np.array([1.0, 0, 0]))[:, None, None, None] * np.ones((5, 1, 1, N))
        cu, Eu, *_ = b.relax(cu, gtol=1e-9)
        phi = np.pi * 0.5 * (1 + np.tanh((z - L / 2) / 0.8))
        n = np.stack([np.cos(phi), np.sin(phi), 0 * z])[:, None, None, :]
        # periodicity: phi from 0 to pi, n ~ -n: Q periodic
        cw, Ew, fm, nit = b.relax(uniaxial_c(n), gtol=1e-9)
        rows.append(dict(Cf=Cf, Ewall=Ew - Eu, fmax=fm))
        log('V5', rows[-1])
    C = np.array([r['Cf'] for r in rows]); W = np.array([r['Ewall'] for r in rows])
    # E_wall = a sqrt(C) - b: linear in sqrt C
    pa = np.polyfit(np.sqrt(C), W, 1); sqrt_c = -pa[1] / pa[0]; Cc = sqrt_c ** 2
    # direct zero by interpolation
    Cdirect = np.interp(0.0, W, C) if W[0] < 0 < W[-1] or W[0] > 0 > W[-1] else None
    S0, A, Bc = landau_params(0.8)
    Cth = np.pi ** 2 / 4
    ok = abs(Cc / Cth - 1) < 0.05
    jdump('3a_V5.json', dict(rows=rows, Cc_fit_sqrt=Cc, Cc_theory=Cth, Cc_interp=Cdirect, rel_dev=Cc / Cth - 1, PASS=bool(ok)))
    return ok


def V6():
    b = slab('G1', 1.0)
    rows = []
    rng = np.random.default_rng(6)
    Ds = np.linspace(0.5, 1.5, 10)
    dt = 0.02; ok = True
    for D in Ds:
        c0, nref = hopf_start(b, D)
        out = {}
        for tag, step, n in (('dt', dt, 150), ('dt/2', dt / 2, 300)):
            c = c0.copy(); E0 = b.EF(c)[0]
            c, info = b.flow(c, dt=step, nsteps=n, adapt=False)
            out[tag] = dict(rises=info['rises'], dE=E0 - info['E'], diss=info['diss'], rel=abs(info['diss'] - (E0 - info['E'])) / abs(E0 - info['E']))
        # the Hopf index along the flow
        c = c0.copy(); nprev = nref; idxs = []; minS = []
        for k in range(8):
            c, info = b.flow(c, dt=dt, nsteps=40, adapt=False)
            n_ = director(c, nprev); nprev = n_
            idx, raw, _ = hopf_index(n_, b.h)
            idxs.append((idx, round(abs(raw - idx), 3))); minS.append(float(b.Sfield(c).min()))
        # control: 20 x stable step
        cc, infoc = b.flow(c0.copy(), dt=20 * dt, nsteps=60, adapt=False)
        rows.append(dict(D_over_p=D, flow=out, idx=idxs, minS=minS, control_rises=infoc['rises']))
        ok &= out['dt']['rises'] == 0 and out['dt/2']['rises'] == 0 and out['dt']['rel'] < 1e-4
        log('V6', rows[-1])
    ctl = any(r['control_rises'] > 0 for r in rows)
    jdump('3a_V6.json', dict(rows=rows, control_can_fail=bool(ctl), PASS=bool(ok and ctl))); return ok and ctl



# =====================================================================================================
# edge tracking, knot analysis, T1, T2
# =====================================================================================================
def rms(a, b): return float(np.sqrt(np.mean((a - b) ** 2)))


def edge_track(b, mk, lam_lo, lam_hi, cA, cB, nbis=28, max_steps=2500, thr=0.08, chunk=20, dtmax=1.0, budget=None, state=None, tag='', classify=None):
    """Edge tracking (L3_DESIGN 2.2 (1)): bisect lam in [lam_lo -> basin A, lam_hi -> basin B]; the flow of the lam nearest
    the edge dwells at the saddle. Returns dict with the saddle energy (energy at the minimum of max|F| along the
    dwelling trajectory), the two last bracketing lam, the dwell gradient. Resumable through `state` (dict)."""
    dAB = rms(cA, cB) if cB is not None else 1.0
    st = state if state is not None else dict(lo=lam_lo, hi=lam_hi, it=0, best=None, log=[])
    t0 = time.time()

    def trial(lam):
        c = mk(lam); dt = 0.05; mn = (1e9, None, None); steps = 0
        while steps < max_steps:
            c, info = b.flow(c, dt=dt, nsteps=chunk, dtmax=dtmax); dt = info['dt']; steps += chunk
            if info['fmax'] < mn[0]: mn = (info['fmax'], info['E'], c.copy())
            if classify is not None:
                k_ = classify(c, info['E'])
                if k_: return k_, mn, steps
            else:
                if rms(c, cA) < thr * dAB: return 'A', mn, steps
                if rms(c, cB) < thr * dAB: return 'B', mn, steps
            if info['fmax'] < 1e-7: break
        return 'dwell', mn, steps
    while st['it'] < nbis:
        lam = 0.5 * (st['lo'] + st['hi'])
        out, mn, steps = trial(lam)
        st['it'] += 1
        st['log'].append(dict(lam=lam, out=out, steps=steps, minF=mn[0], E=mn[1]))
        if out == 'A': st['lo'] = lam
        elif out == 'B': st['hi'] = lam
        else: st['lo'] = lam
        if st['best'] is None or mn[0] < st['best']['minF']:
            st['best'] = dict(minF=mn[0], E=mn[1], lam=lam)
            np.save(os.path.join(RES, f'ckpt_edge_{tag}.npy'), mn[2])
        log('edge', tag, st['it'], f'lam={lam:.10g}', out, steps, f'minF={mn[0]:.3g}', f"E={mn[1]:.8g}")
        if st['hi'] - st['lo'] < 1e-9 * max(1, abs(st['hi'])): break
        if st['best']['minF'] < 3e-5 and st['it'] >= 12: break
        if budget and time.time() - t0 > budget: st['unfinished'] = True; return st
    st['unfinished'] = False
    return st


def knot_info(b, c, nref):
    n = director(c, nref)
    idx, raw, nseg = hopf_index(n, b.h)
    S = b.Sfield(c)
    Nx, Ny, Nz = b.N
    k = Nz // 2
    nz = n[2][:, :, k]
    i0, j0 = np.unravel_index(np.argmin(nz), nz.shape)
    rad = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        prev = nz[i0, j0]
        for s_ in range(1, Nx // 2):
            v = nz[(i0 + dx * s_) % Nx, (j0 + dy * s_) % Ny]
            if v >= 0 > prev or (v >= 0 and s_ == 1 and prev < 0):
                rad.append((s_ - 1 + (-prev) / (v - prev)) * b.h if v != prev else s_ * b.h); break
            prev = v
    D = 2 * float(np.mean(rad)) if rad else float('nan')
    return dict(index=idx, raw=raw, D=D, D_over_p=D / (2 * np.pi), minS=float(S.min()), nz_min=float(nz.min()))


def relax_state(b, c, nref, nflow=150):
    c, info = b.flow(c, dt=0.05, nsteps=nflow, dtmax=1.0)
    c, E, fm, nit = b.relax(c, gtol=1e-6, maxiter=6000)
    return c, E, fm, nit


def state_dir(c):  # n of a field with continuity gauge unknown: used only for fresh minima
    return director(c)


def T1(geo='G1', dps='0.8,1.0,1.2', Ds='0.5,0.75,1.0,1.5'):
    name = f'3a_T1_{geo}.json'
    res = jload(name) or dict(rows=[], E0={})
    done = {(r['dp'], r['D']) for r in res['rows']}
    for dp in [float(x) for x in dps.split(',')]:
        b = slab(geo, dp)
        if str(dp) not in res['E0']:
            c0 = uniform_state(b)
            E0, F0 = b.EF(c0)
            lo, _ = b.hess_low(c0, k=4, maxit=300, tol=1e-6)
            res['E0'][str(dp)] = dict(E0=E0, fmax=float(np.abs(F0).max()), hess_low=lo.tolist(), Nz=b.N[2])
            log('T1 E0', dp, res['E0'][str(dp)])
        E0 = res['E0'][str(dp)]['E0']
        for D in [float(x) for x in Ds.split(',')]:
            if (dp, D) in done: continue
            t0 = time.time()
            c, nref = hopf_start(b, D)
            ci = knot_info(b, c, nref)
            c, E, fm, nit = relax_state(b, c, nref)
            kn = knot_info(b, c, nref)
            row = dict(dp=dp, D=D, E=E, dE_over_Kp=(E - E0) / (4 * np.pi), fmax=fm, nit=nit, init=ci, final=kn, secs=time.time() - t0)
            # unknotted?
            row['unknotted'] = bool(abs(E - E0) < 1e-6 * abs(E0)) or kn['index'] == 0
            np.save(os.path.join(RES, f'ckpt_T1_{geo}_{dp}_{D}.npy'), c)
            res['rows'].append(row); jdump(name, res)
            log('T1', {k: v for k, v in row.items() if k != 'init'})
    return True


def T1b(geo='G1'):
    """Hessian spectra + 0.05 S0 perturbation test of each knot minimum found in T1."""
    res = jload(f'3a_T1_{geo}.json'); out = jload(f'3a_T1b_{geo}.json') or dict(rows=[])
    done = {(r['dp'], r['D']) for r in out['rows']}
    rng = np.random.default_rng(11)
    for r in res['rows']:
        if r['unknotted'] or r['final']['index'] == 0 or (r['dp'], r['D']) in done: continue
        b = slab(geo, r['dp'])
        c = np.load(os.path.join(RES, f"ckpt_T1_{geo}_{r['dp']}_{r['D']}.npy"))
        nref = director(c)
        w, V = b.hess_low(c, k=8, maxit=1500, tol=1e-7)
        cp = c + 0.05 * rng.standard_normal(c.shape)
        cp, E, fm, nit = relax_state(b, cp, nref, nflow=300)
        kn = knot_info(b, cp, director(c))
        row = dict(dp=r['dp'], D=r['D'], eig=w.tolist(), E=r['E'], E_pert=E, dE_pert=E - r['E'], pert_index=kn['index'], fmax_pert=fm,
                   n_neg=int((w < -1e-5).sum()), n_zero=int((np.abs(w) < 1e-5).sum()))
        out['rows'].append(row); jdump(f'3a_T1b_{geo}.json', out); log('T1b', row)
    return True



def T2(geo='G1', dp='1.0', fam='shrink', nbis='26', budget='1000'):
    """lowest saddle between the relaxed knot of T1 (diameter family) and the unknotted state, edge tracking."""
    dp = float(dp); b = slab(geo, dp)
    t1 = jload(f'3a_T1_{geo}.json'); E0 = t1['E0'][str(dp)]['E0']
    kn = [r for r in t1['rows'] if r['dp'] == dp and not r['unknotted']]
    un = [r for r in t1['rows'] if r['dp'] == dp and r['unknotted']]
    name = f'3a_T2_{geo}_{dp}_{fam}.json'
    st = jload(name)
    cA0 = uniform_state(b)
    if not kn:
        log('T2: no knot minimum at', dp); return False
    kb = min(kn, key=lambda r: r['E'])
    ck = np.load(os.path.join(RES, f"ckpt_T1_{geo}_{dp}_{kb['D']}.npy")); nk = director(ck)
    if fam == 'shrink':
        # lam = diameter / p; lo -> unknotted (A), hi -> knot (B)
        lo = max([r['D'] for r in un if r['D'] < kb['D']], default=0.25); hi = kb['D']
        mk = lambda lam: relax_start_hopf(b, lam)
        cA, cB = cA0, ck
    elif fam == 'mix':
        # lam = 0 knot (A) ... 1 unknotted (B): A is the knot
        lo, hi = 0.0, 1.0; cA, cB = ck, cA0
        mk = lambda lam: (1 - lam) * ck + lam * cA0
    else:  # seeded perturbation of amplitude lam in a smooth random field, A = knot; B = unknotted
        rng = np.random.default_rng(int(fam[4:]) if fam[4:] else 1)
        eta = rng.standard_normal(ck.shape)
        from scipy.ndimage import gaussian_filter
        eta = gaussian_filter(eta, sigma=(0, 2, 2, 1), mode='wrap'); eta /= np.sqrt(np.mean(eta ** 2))
        lo, hi = 0.0, 1.5; cA, cB = ck, cA0
        mk = lambda lam: ck + lam * eta
    st = edge_track(b, mk, lo, hi, cA, cB, nbis=int(nbis), budget=float(budget), state=(st or {}).get('state'), tag=f'{geo}_{dp}_{fam}')
    E_s = st['best']['E']
    out = dict(geo=geo, dp=dp, family=fam, E0=E0, E_knot=kb['E'], D_knot=kb['D'], E_saddle=E_s, minF=st['best']['minF'], state=st,
               c_ret=(E_s - kb['E']) / (4 * np.pi), E_knot_over_Kp=(kb['E'] - E0) / (4 * np.pi),
               unfinished=bool(st.get('unfinished')))
    jdump(name, out); log('T2', {k: v for k, v in out.items() if k != 'state'})
    return True


def relax_start_hopf(b, D):
    return hopf_start(b, D)[0]


# =====================================================================================================
# T4 twisted cell, T5 quench, T6 avalanche
# =====================================================================================================
def twist_box(geo='G1', theta=0.8, **kw):
    eps = GEO[geo]; Np = {'G1': 20, 'G2': 32, 'G3': 52}[geo]; h = 2 * np.pi / Np
    b = Box((2 * Np, 2 * Np, 2 * Np - 1), h, eps, theta, Qb0=uniaxial_c([1, 0, 0]), Qb1=uniaxial_c([1, 0, 0]), **kw)
    return b


def set_twist(b, Th):
    b.set_planes(Qb1=uniaxial_c([np.cos(Th), np.sin(Th), 0.0]))


def virgin_twist(b, q=1.0):
    Nz = b.N[2]; z = (np.arange(1, Nz + 1)) * b.h
    n = np.stack([np.cos(q * z), np.sin(q * z), 0 * z])[:, None, None, :] * np.ones((3, b.N[0], b.N[1], Nz))
    return uniaxial_c(n)


def T4(geo='G1', sign='1', nstep='60', budget='1000'):
    """quasi-static loading of the twisted cell d = 2p; resumable; releases at 10 values in T4r."""
    sign = float(sign); nstep = int(nstep)
    name = f'3a_T4_{geo}_{int(sign):+d}.json'
    st = jload(name) or dict(rows=[], virgin=None)
    b = twist_box(geo)
    rng = np.random.default_rng(4)
    Ths = np.linspace(0, 6 * np.pi, nstep + 1) * sign
    t0 = time.time()
    if st['virgin'] is None:
        set_twist(b, 0.0)
        c = virgin_twist(b, q=sign * 0 + 1.0)
        c, E, fm, nit = b.relax(c, gtol=1e-6, maxiter=6000)
        st['virgin'] = dict(E=E, fmax=fm, nit=nit, vol=b.vol)
        np.save(os.path.join(RES, f'ckpt_T4_{geo}_virgin.npy'), c)
        log('T4 virgin', st['virgin'])
        jdump(name, st)
    c = np.load(os.path.join(RES, f'ckpt_T4_{geo}_{int(sign):+d}_cur.npy')) if os.path.exists(os.path.join(RES, f'ckpt_T4_{geo}_{int(sign):+d}_cur.npy')) and st['rows'] else np.load(os.path.join(RES, f'ckpt_T4_{geo}_virgin.npy'))
    E_v = st['virgin']['E']
    k0 = len(st['rows'])
    for k in range(k0 + 1 if k0 else 1, nstep + 1):
        Th = Ths[k]
        set_twist(b, Th)
        c0 = c + 1e-3 * rng.standard_normal(c.shape)
        c, E, fm, nit = b.relax(c0, gtol=1e-6, maxiter=1500)
        dm = defect_summary(c, b.h)
        S = b.Sfield(c)
        row = dict(k=k, Theta=Th, E=E, fmax=fm, nit=nit, u=(E - E_v) / b.vol, defect_cells=dm['cells'], defect_len=dm['length'], minS=float(S.min()),
                   max_nz=float(np.abs(director(c)[2]).max()), twist_top=float(np.arctan2(c[2][:, :, -1].mean(), c[0][:, :, -1].mean())))
        st['rows'].append(row); np.save(os.path.join(RES, f'ckpt_T4_{geo}_{int(sign):+d}_cur.npy'), c)
        np.save(os.path.join(RES, f'ckpt_T4_{geo}_{int(sign):+d}_k{k}.npy'), c.astype(np.float32))
        jdump(name, st); log('T4', row)
        if time.time() - t0 > float(budget): break
    return len(st['rows']) >= nstep


def T4r(geo='G1', sign='1', ks='5,10,15,20,25,30,35,40,45,50', nflow='8000', budget='1000'):
    """release the loaded state k to Theta = 0 and relax with the flow; classify spring back / scar."""
    sign = float(sign); name = f'3a_T4r_{geo}_{int(sign):+d}.json'
    out = jload(name) or dict(rows=[])
    st = jload(f'3a_T4_{geo}_{int(sign):+d}.json'); E_v = st['virgin']['E']
    cv = np.load(os.path.join(RES, f'ckpt_T4_{geo}_virgin.npy'))
    b = twist_box(geo); set_twist(b, 0.0)
    done = {r['k'] for r in out['rows']}; t0 = time.time()
    for k in [int(x) for x in ks.split(',')]:
        if k in done or k > len(st['rows']): continue
        c = np.load(os.path.join(RES, f'ckpt_T4_{geo}_{int(sign):+d}_k{k}.npy')).astype(float)
        c, info = b.flow(c, dt=0.1, nsteps=int(nflow), dtmax=1.0, gstop=1e-6)
        c, E, fm, nit = b.relax(c, gtol=1e-6, maxiter=3000)
        dm = defect_summary(c, b.h)
        same = abs(E - E_v) < 1e-6 * abs(E_v) and dm['cells'] == 0
        row = dict(k=k, Theta=st['rows'][k - 1]['Theta'], E=E, dE=E - E_v, fmax=fm, flow_t=info['t'], defect=dm, springs_back=bool(same),
                   scar=bool((dm['cells'] > 0 or abs(E - E_v) > 1e-6 * abs(E_v)) and fm <= 1e-6), dist_to_virgin=rms(c, cv))
        out['rows'].append(row); jdump(name, out); log('T4r', row)
        if time.time() - t0 > float(budget): break
    return True



def quench_box(geo='G1', theta=0.8):
    Np = {'G1': 20, 'G2': 32, 'G3': 52}[geo]
    return Box((2 * Np,) * 3, 2 * np.pi / Np, GEO[geo], theta, zper=True)


def T5q(geo='G1', seeds='0,1,2,3,4,5,6,7,8,9,10,11', nflow='8000', budget='1000'):
    """quench ensemble: random Q (component sigma 0.3 S0), flow at theta = 0.8; resumable inside a seed."""
    b = quench_box(geo); t0 = time.time(); nflow = int(nflow)
    name = f'3a_T5q_{geo}.json'; out = jload(name) or dict(rows=[])
    done = {r['seed'] for r in out['rows']}
    for sd in [int(x) for x in seeds.split(',')]:
        if sd in done: continue
        ck = os.path.join(RES, f'ckpt_T5q_{geo}_{sd}.npz')
        if os.path.exists(ck):
            z = np.load(ck, allow_pickle=True); c = z['c']; n0 = int(z['n']); t = float(z['t']); hist = list(z['hist']); dt = float(z['dt'])
        else:
            c = 0.3 * np.random.default_rng(1000 + sd).standard_normal((5,) + b.N); n0 = 0; t = 0.0; hist = []; dt = 0.05
        conv = False
        while n0 < nflow:
            c, info = b.flow(c, dt=dt, nsteps=250, dtmax=1.0, gstop=1e-6); n0 += info['nsteps']; t += info['t']; dt = info['dt']
            dm = defect_summary(c, b.h)
            hist.append((t, info['E'], info['fmax'], dm['length'] / b.vol, dm['cells']))
            log('T5q', sd, n0, f"t={t:.1f}", f"E={info['E']:.6f}", f"F={info['fmax']:.2e}", 'len', round(dm['length'], 2), 'cells', dm['cells'])
            if info['fmax'] < 1e-6: conv = True; break
            np.savez(ck, c=c, n=n0, t=t, hist=np.array(hist), dt=dt)
            if time.time() - t0 > float(budget): return False
        c, E, fm, nit = b.relax(c, gtol=1e-6, maxiter=4000)
        dm = defect_summary(c, b.h)
        row = dict(seed=sd, E=E, fmax=fm, t=t, steps=n0, defect=dm, arrested=bool(dm['length'] >= 0.5 * 2 * np.pi and fm <= 1e-5), converged=bool(fm <= 1e-6),
                   rho_t=hist[-1][3] if hist else None, hist=[list(map(float, h_)) for h_ in hist])
        np.save(os.path.join(RES, f'ckpt_T5q_{geo}_{sd}_final.npy'), c)
        out['rows'].append(row); jdump(name, out); log('T5q seed done', {k: v for k, v in row.items() if k != 'hist'})
        if os.path.exists(ck): os.remove(ck)
    return True


def anneal_edge(geo, seed, theta, fam, nbis='24', budget='1000'):
    """upper bound on the annealing barrier of an arrested state: edge tracking along a smooth random perturbation family
    (or the lowest Hessian mode, fam='hess'); basin B = any state of energy below the arrested one."""
    from scipy.ndimage import gaussian_filter
    seed = int(seed); theta = float(theta)
    b = quench_box(geo, theta)
    c8 = np.load(os.path.join(RES, f'ckpt_T5q_{geo}_{seed}_final.npy'))
    # continue the state in theta (same state, S_0 changing)
    cA, EA, fm, _ = b.relax(c8, gtol=1e-6, maxiter=4000)
    name = f'3a_T5a_{geo}_{seed}_{theta}_{fam}.json'
    prev = jload(name)
    if fam == 'hess':
        w, V = b.hess_low(cA, k=4, maxit=800, tol=1e-6); eta = V[:, 0].reshape(cA.shape); eta /= np.sqrt(np.mean(eta ** 2))
    else:
        rng = np.random.default_rng(int(fam[1:]) if fam[1:] else 0)
        eta = gaussian_filter(rng.standard_normal(cA.shape), sigma=(0, 2, 2, 2), mode='wrap'); eta /= np.sqrt(np.mean(eta ** 2))
    cls = lambda c, E: 'B' if E < EA - 1e-6 * abs(EA) - 1e-5 else ('A' if rms(c, cA) < 5e-4 else None)
    st = edge_track(b, lambda lam: cA + lam * eta, 0.0, 3.0, cA, None, nbis=int(nbis), max_steps=3000, budget=float(budget), state=(prev or {}).get('state'),
                    tag=f'a_{geo}_{seed}_{theta}_{fam}', classify=cls)
    Es = st['best']['E']; Tt = b.terms(cA)
    out = dict(geo=geo, seed=seed, theta=theta, fam=fam, E_arrested=EA, E_saddle=Es, minF=st['best']['minF'], barrier=Es - EA,
               c_a=(Es - EA) / (4 * np.pi), S0=b.S0, unfinished=bool(st.get('unfinished')), state=st, defect=defect_summary(cA, b.h), terms=Tt)
    jdump(name, out); log('T5a', {k: v for k, v in out.items() if k not in ('state', 'terms')})
    return True


def T6(geo='G1', run='0', sign='1', budget='1000', thetas_ratio='0.5,3.0', nrelax='100', dt='0.2'):
    """over-driven loading of the twisted cell from 0.5 Theta_s to 3 Theta_s over >= nrelax tau_relax; energy booking."""
    sign = float(sign); run = int(run); dt = float(dt)
    t4 = jload(f'3a_T4_{geo}_{int(sign):+d}.json')
    spin = jload(f'3a_T6_theta_s_{geo}.json')
    b = twist_box(geo); Th_s = spin['Theta_s']; r0, r1 = [float(x) for x in thetas_ratio.split(',')]
    tau = spin['tau_relax']; T_ramp = float(nrelax) * tau
    Th0, Th1 = r0 * Th_s * sign, r1 * Th_s * sign; Om = (Th1 - Th0) / T_ramp
    name = f'3a_T6_{geo}_{run}.json'; ck = os.path.join(RES, f'ckpt_T6_{geo}_{run}.npz')
    rng = np.random.default_rng(600 + run)
    if os.path.exists(ck):
        z = np.load(ck, allow_pickle=True); c = z['c']; t = float(z['t']); ser = list(z['ser']); W = float(z['W']); n = int(z['n'])
    else:
        # state at 0.5 Theta_s: nearest T4 checkpoint, plus the small random seed (0.01 S_0)
        k = int(np.argmin([abs(abs(r['Theta']) - abs(Th0)) for r in t4['rows']])); 
        c = np.load(os.path.join(RES, f'ckpt_T4_{geo}_{int(sign):+d}_k{t4["rows"][k]["k"]}.npy')).astype(float)
        Th_start = t4['rows'][k]['Theta']; set_twist(b, Th_start)
        c = c + 0.01 * rng.standard_normal(c.shape); t = 0.0; ser = []; W = 0.0; n = 0
        Th0 = Th_start; Om = (Th1 - Th0) / T_ramp
        jdump(f'3a_T6_{geo}_{run}_init.json', dict(Th0=Th0, Th1=Th1, Om=Om, T_ramp=T_ramp, tau_relax=tau, k=k))
    init = jload(f'3a_T6_{geo}_{run}_init.json'); Th0, Th1, Om = init['Th0'], init['Th1'], init['Om']
    E_start = None; t0 = time.time()
    set_twist(b, Th0 + Om * t)
    Ecur, F = b.EF(c)
    if not ser: ser.append((t, Ecur, float((F * F).sum() * b.h ** 3), W, Th0))
    E_init = ser[0][1]
    P0 = ser[-1][2]
    while t < T_ramp:
        Thn = Th0 + Om * (t + dt)
        # plate work: dE/dTheta at fixed c by central difference of the top-plate angle
        set_twist(b, Th0 + Om * t); dth = 1e-5
        set_twist(b, Th0 + Om * t + dth); Ep = b.terms(c)['total']; set_twist(b, Th0 + Om * t - dth); Em = b.terms(c)['total']
        dEdT_a = (Ep - Em) / (2 * dth)
        set_twist(b, Thn); _, F = b.EF(c)
        c = b.step(c, dt, F)
        set_twist(b, Thn)  # boundary for the new state
        t += dt; n += 1
        set_twist(b, Thn); Ecur, F = b.EF(c)
        P1 = float((F * F).sum() * b.h ** 3)
        set_twist(b, Thn + dth); Ep = b.terms(c)['total']; set_twist(b, Thn - dth); Em = b.terms(c)['total']; set_twist(b, Thn)
        dEdT_b = (Ep - Em) / (2 * dth)
        W += 0.5 * (dEdT_a + dEdT_b) * Om * dt
        ser.append((t, Ecur, P1, W, Thn))
        if n % 100 == 0:
            log('T6', run, n, f't={t:.1f}/{T_ramp:.0f}', f'E={Ecur:.5f} P={P1:.4g} W={W:.5f}')
            np.savez(ck, c=c, t=t, ser=np.array(ser), W=W, n=n)
        if time.time() - t0 > float(budget):
            np.savez(ck, c=c, t=t, ser=np.array(ser), W=W, n=n); return False
    ser = np.array(ser)
    np.save(os.path.join(RES, f'ckpt_T6_{geo}_{run}_series.npy'), ser)
    np.save(os.path.join(RES, f'ckpt_T6_{geo}_{run}_end.npy'), c.astype(np.float32))
    jdump(name, dict(done=True, T_ramp=T_ramp, n=n))
    if os.path.exists(ck): os.remove(ck)
    return True



def T4an(geo='G1', sign='1'):
    """spinodal, CR4, release classification, pass flags (rule T4 (a), (b), (d))."""
    sign = float(sign)
    st = jload(f'3a_T4_{geo}_{int(sign):+d}.json'); rl = jload(f'3a_T4r_{geo}_{int(sign):+d}.json') or dict(rows=[])
    rows = st['rows']; u = np.array([r['u'] for r in rows]); Th = np.array([abs(r['Theta']) for r in rows])
    ks = [r['k'] for r in rows]
    drop = [i for i in range(1, len(u)) if u[i] < u[i - 1] - 0.02 * max(1e-3, abs(u[i - 1]))]
    first_def = [i for i, r in enumerate(rows) if r['defect_cells'] > 0]
    tilt = [i for i, r in enumerate(rows) if r['max_nz'] > 0.05]
    cand = [i for i in (drop[:1] + first_def[:1])]
    i_s = min(cand) if cand else None
    Th_s = float(Th[i_s]) if i_s is not None else None
    out = dict(geo=geo, sign=sign, n_steps=len(rows), Theta_s=Th_s, i_s=i_s, drop_idx=drop[:3], first_defect_idx=first_def[:1],
               tilt_onset_Theta=float(Th[tilt[0]]) if tilt else None, u_at_tilt=float(u[tilt[0]]) if tilt else None)
    if i_s is not None:
        out['u_s'] = float(u[i_s - 1]) if i_s > 0 else float(u[0])  # stored density just below the transition
        out['CR4'] = out['u_s'] / 2.0  # K q0^2 = 2 E_u
    sp = [r for r in rl['rows']]
    below = [r for r in sp if Th_s is None or abs(r['Theta']) < Th_s]; above = [r for r in sp if Th_s is not None and abs(r['Theta']) > Th_s]
    out['releases'] = [dict(k=r['k'], Theta=r['Theta'], springs_back=r['springs_back'], scar=r['scar'], dE=r['dE'], defect_cells=r['defect']['cells']) for r in sp]
    out['n_below'] = len(below); out['n_below_spring'] = sum(r['springs_back'] for r in below)
    out['n_above'] = len(above); out['n_above_scar'] = sum(r['scar'] for r in above)
    ok_a = Th_s is not None and 0.05 < Th_s < 6 * np.pi and len(below) >= 6 and out['n_below_spring'] == len(below) and out['n_above_scar'] >= 2
    ok_b = out.get('CR4', 0) >= 0.1
    out['PASS_a'] = bool(ok_a); out['PASS_b'] = bool(ok_b); out['PASS_c'] = None; out['PASS_d'] = None
    jdump(f'3a_T4an_{geo}_{int(sign):+d}.json', out); log('T4an', out)
    return True


def T6prep(geo='G1', sign='1', Theta_s=None):
    """tau_relax from the lowest nonzero Hessian eigenvalue of the clean (virgin) cell; Theta_s from T4an unless given."""
    sign = float(sign)
    an = jload(f'3a_T4an_{geo}_{int(sign):+d}.json')
    Th_s = float(Theta_s) if Theta_s else an['Theta_s']
    b = twist_box(geo); set_twist(b, 0.0)
    cv = np.load(os.path.join(RES, f'ckpt_T4_{geo}_virgin.npy'))
    w, V = b.hess_low(cv, k=6, maxit=800, tol=1e-6)
    w_ = [x for x in w if x > 1e-7]
    tau = 1.0 / min(w_)
    jdump(f'3a_T6_theta_s_{geo}.json', dict(Theta_s=Th_s, eig=w.tolist(), tau_relax=tau, sign=sign))
    log('T6prep', Th_s, w, tau); return True


def T6an(geo='G1', runs='0,1,2,3,4,5,6,7'):
    """burst statistics of the T6 runs that exist (rule T6 (i)-(vi))."""
    rows = []
    sp = jload(f'3a_T6_theta_s_{geo}.json'); tau = sp['tau_relax']
    for r in [int(x) for x in runs.split(',')]:
        f = os.path.join(RES, f'ckpt_T6_{geo}_{r}_series.npy')
        if not os.path.exists(f): continue
        ser = np.load(f); t, E, P, W, Th = ser.T
        med = np.median(P); thr = 10 * med
        inb = P > thr
        # windows
        wins = []; i = 0
        while i < len(t):
            if inb[i]:
                j = i
                while j + 1 < len(t) and inb[j + 1]: j += 1
                dt_ = np.diff(t[i:j + 2]); Pm = 0.5 * (P[i:j + 1] + P[i + 1:j + 2]) if j + 1 < len(t) else P[i:j + 1]
                Eev = float(np.sum(0.5 * (P[i:j + 1] + P[i + 1:j + 2]) * dt_)) if j + 1 < len(t) else float(np.sum(P[i:j + 1]) * (t[1] - t[0]))
                wins.append(dict(i0=i, i1=j, t0=float(t[i]), t1=float(t[j]), dur=float(t[j] - t[i]), Eev=Eev, Pmax=float(P[i:j + 1].max())))
                i = j + 1
            else: i += 1
        # dissipated energy and booking
        D = float(np.sum(0.5 * (P[1:] + P[:-1]) * np.diff(t)))
        book = abs((E[-1] - E[0]) + D - W[-1]) / max(1e-12, abs(W[-1]))
        big = max(wins, key=lambda w: w['Eev']) if wins else None
        row = dict(run=r, nwin=len(wins), medP=float(med), Pmax=float(P.max()), burst=bool(wins), booking_rel_err=float(book), D=D, W=float(W[-1]), dE=float(E[-1] - E[0]), nonneg=bool((P >= 0).all()))
        if big:
            i0 = big['i0']
            stored = float(E[max(i0 - 1, 0)] - E[0] * 0 - np.load(os.path.join(RES, 'ckpt_T4_%s_virgin.npy' % geo)).mean() * 0)
            row.update(big=big, peak_to_median=big['Pmax'] / med, duration_over_tau=big['dur'] / tau)
        rows.append(row)
    jdump(f'3a_T6an_{geo}.json', dict(rows=rows, tau=tau)); log('T6an', rows); return True


if __name__ == '__main__':
    task = sys.argv[1]
    r = globals()[task](*sys.argv[2:])
    log(task, 'PASS' if r else 'FAIL')
