"""M-Lab 3b drivers (PASS_RULE_M3B.txt, frozen). `python m3b_checks.py NAME [args]`; each run writes
lab/results/magicL/M3/3b_NAME.json and prints a summary. Run under the lab lock, one process."""
import sys, os, json, time
import numpy as np
from scipy.optimize import brentq
from scipy.special import k1
from scipy.interpolate import CubicSpline
sys.path.insert(0, os.path.dirname(__file__))
from m3b_gl import *

OUT = os.path.join(os.path.dirname(__file__), '..', 'results', 'magicL', 'M3')
KB = 1 / np.sqrt(2)


def save(name, d):
    os.makedirs(OUT, exist_ok=True)
    conv = lambda o: o.tolist() if hasattr(o, 'tolist') else float(o)
    json.dump(d, open(os.path.join(OUT, f'3b_{name}.json'), 'w'), indent=1, default=conv)
    print(json.dumps(d, default=conv)[:6000])


def vortex2d(kappa, h, R, W=1, maxiter=30000, **kw):
    g, st, (X, Y) = vortex_box(kappa, R, h, W=W, **kw)
    t = time.time()
    (psi, tx, ty), E, nit = g.minimize(*st, maxiter=maxiter)
    eps = E + 0.5 * g.area
    return dict(g=g, psi=psi, tx=tx, ty=ty, X=X, Y=Y, eps=eps, nit=nit, grad=g.maxgrad(psi, tx, ty),
                flux=g.flux(tx, ty) / TWO_PI, t=time.time() - t, terms=g.terms(psi, tx, ty))


# ------------------------------------------------------------------ A4
def a4(kappas=(0.3, KB, 2.0), hs=(0.25, 0.125, 0.0625), Rfun=lambda k: max(8.0, 6 * k), tag=''):
    out = {}
    for k in kappas:
        rad = radial(k, 1)
        row = dict(radial_eps=rad['eps'], radial_status=rad["status"], radial_tol=rad["tol"], levels=[])
        R = Rfun(k)
        for h in hs:
            if (2 * R / h) ** 2 > 1.3e6: break
            r = vortex2d(k, h, R)
            rr = np.hypot(r['X'], r['Y']); f = np.interp(rr, rad['r'], rad['f'])
            sup = float(np.abs(np.abs(r['psi']) - f).max())
            row['levels'].append(dict(h=h, eps=r['eps'], nit=r['nit'], grad=r['grad'], flux=r['flux'], sup=sup, t=r['t']))
            print(k, h, r['eps'], rad['eps'], sup, r['t'], flush=True)
            if tag: out[f'{k:.4f}'] = row; save('a4' + tag, out)
        e = [l['eps'] for l in row['levels']]
        if len(e) == 3 and abs(e[1] - e[2]) > 0: row['order'] = float(np.log2((e[0] - e[1]) / (e[1] - e[2])))
        row['rel_err_finest'] = (e[-1] - rad['eps']) / rad['eps']
        out[f'{k:.4f}'] = row
    save('a4' + tag, out)


def a4_k10():
    a4(kappas=(10.0,), hs=(0.5, 0.25, 0.125), tag='_k10')


def a4_slope():
    out = {}
    for k in (20.0, 100.0, 1000.0):
        rad = radial(k, 1, r0=1e-4, R=min(12 * k, 400.0)); r = rad['r']; m = (r > 1e-3) & (r < 5e-3)
        slope = float(np.polyfit(r[m], rad['f'][m], 1)[0])
        out[str(k)] = dict(slope=slope, status=int(rad['status']), tol=rad['tol'], in_interval=bool(0.582 <= slope <= 0.584))
    save('a4_slope', out)


# ------------------------------------------------------------------ A5
def a5():
    out = {}
    r1 = radial(KB, 1); r2 = radial(KB, 2)
    out['eps1'] = r1['eps']; out['eps1_over_2pi'] = r1['eps'] / TWO_PI
    out['eps2'] = r2['eps']; out['eps2_over_4pi'] = r2['eps'] / (2 * TWO_PI)
    d = lambda k: radial(k, 2)['eps'] - 2 * radial(k, 1)['eps']
    out['d_0.5'] = d(0.5); out['d_1.0'] = d(1.0)
    out['kappa_cross'] = brentq(d, 0.6, 0.85, xtol=1e-5)
    # two-vortex 2D at separation s: total energy 4 pi (no interaction)
    out['two'] = {}
    for h in (0.125, 0.0625):
        for sp in (6.0, 10.0):
            g, st, _ = vortex_box(KB, 14.0, h, W=2, centres=((-sp / 2, 0.0), (sp / 2, 0.0)))
            (psi, tx, ty), E, nit = g.minimize(*st, maxiter=30000)
            eps = E + 0.5 * g.area
            X = (np.arange(g.N[0]) - (g.N[0] - 1) / 2) * h
            core = np.abs(psi) < 0.5; XX, YY = np.meshgrid(X, X, indexing='ij')
            xl = XX[core & (XX < 0)].mean(); xr = XX[core & (XX > 0)].mean()
            out['two'][f'{h}_{sp}'] = dict(eps=eps, over_4pi=eps / (2 * TWO_PI), flux=g.flux(tx, ty) / TWO_PI, nit=nit, grad=g.maxgrad(psi, tx, ty), sep_final=float(xr - xl))
            print(h, sp, out['two'][f'{h}_{sp}'], flush=True)
    save('a5', out)


# ------------------------------------------------------------------ A6, B1  (1D planar, continuum BVP)
# The 1D lattice strip with Dirichlet-B ends needs A(right) - A(left) = total flux (unknown), and its
# chain is ill-conditioned for kappa < 0.3 (kappa = 0.05 took 8 min for one grid); the 1D box therefore uses the
# same functional as a boundary-value problem (psi real, gauge A_x = 0): psi'' = -a_s psi + psi^3 + A^2 psi,
# A'' = A psi^2 / kappa^2, B = A'. Ends: psi' = 0; B = H on the left, B = 0 on the right. Grid study = tolerance/domain.
def _cont(rhs, bc, x, y, tol):
    """continuation in the tolerance: 1e-3 -> tol (each stage starts from the last mesh and solution)."""
    for tl in [t for t in (1e-3, 1e-5, 1e-7) if t > tol] + [tol]:
        sol = solve_bvp(rhs, bc, x, y, tol=tl, max_nodes=100000); x, y = sol.x, sol.y
    return sol


def strip_bvp(kappa, H, L1, L2, step=True, tol=1e-9):
    k2 = kappa ** 2
    def seg(y, a):  # y = psi, psi', A, A'
        p, dp, A, dA = y
        return np.vstack([dp, -a * p + p ** 3 + A ** 2 * p, dA, A * p ** 2 / k2])
    if step:
        def rhs(s, y): return np.vstack([L1 * seg(y[:4], -1.0), L2 * seg(y[4:], 1.0)])
        def bc(ya, yb):  # seg1: s=0 is x=-L1, s=1 is x=0 ; seg2: s=0 is x=0, s=1 is x=L2
            return np.array([ya[1], ya[3] - H, yb[0] - ya[4], yb[1] - ya[5], yb[2] - ya[6], yb[3] - ya[7], yb[5], yb[7]])
        s = np.linspace(0, 1, 400); x2 = s * L2
        p2 = np.tanh(x2 / np.sqrt(2))
        y0 = np.vstack([1e-3 + 0 * s, 0 * s, H * L1 * (s - 1), H + 0 * s, p2, np.gradient(p2, x2), 0 * s, 0 * s])
        y0[3] = H * (1 - 0 * s); y0[7] = 0
        y0[6] = 0.0
        sol = _cont(rhs, bc, s, y0, tol)
        ss = np.linspace(0, 1, 40001); y = sol.sol(ss)
        x = np.concatenate([-L1 * (1 - ss), L2 * ss]); P = np.concatenate([y[0], y[4]]); dP = np.concatenate([y[1], y[5]])
        A = np.concatenate([y[2], y[6]]); B = np.concatenate([y[3], y[7]]); a = np.where(x < 0, -1.0, 1.0)
    else:
        def rhs(x, y): return seg(y, 1.0)
        def bc(ya, yb): return np.array([ya[1], ya[3] - H, yb[1], yb[3]])
        x0 = np.linspace(0, L2, 400)
        y0 = np.vstack([1 - 0.1 * np.exp(-x0), 0 * x0, 0 * x0, H * np.exp(-x0 / kappa)])
        sol = _cont(rhs, bc, x0, y0, tol)
        x = np.linspace(0, L2, 80001); y = sol.sol(x); P, dP, A, B = y; a = np.ones_like(x)
    f = -a * P ** 2 + P ** 4 / 2 + dP ** 2 + A ** 2 * P ** 2 + k2 * B ** 2 - 2 * k2 * H * B
    sigma = float(np.trapezoid(f + 0.5, x))
    return dict(x=x, psi=P, B=B, sigma=sigma, status=int(sol.status), nodes=len(sol.x))


def wall_classic(kappa, L1=10.0, L2=None, tol=1e-7):
    """Classical NS wall (uniform a < 0 everywhere; the N half is the psi = 0 state held by the field): the wall slides
    freely at H = H_c, so H is an unknown parameter fixed by psi(0) = 1/2 (a phase condition). Returns sigma, H, status."""
    L2 = L2 or 12 * max(1.0, kappa); k2 = kappa ** 2
    def rhs(x, y, p):
        P, dP, A, dA = y
        return np.vstack([dP, -P + P ** 3 + A ** 2 * P, dA, A * P ** 2 / k2])
    def bc(ya, yb, p):
        return np.array([ya[1], ya[3] - p[0], yb[1], yb[3], 0.0 * ya[0]])
    # psi(0) = 1/2 is imposed through a mid-point condition: split the domain at x = 0 (two segments, 8 unknowns)
    def rhs2(s, y, p):
        return np.vstack([L1 * rhs(None, y[:4], p), L2 * rhs(None, y[4:], p)])
    def bc2(ya, yb, p):
        return np.array([ya[1], ya[3] - p[0], yb[0] - ya[4], yb[1] - ya[5], yb[2] - ya[6], yb[3] - ya[7], yb[5], yb[7], yb[0] - 0.5])
    s = np.linspace(0, 1, 300)
    x1 = -L1 * (1 - s); x2 = L2 * s
    P1 = 0.5 * np.exp(x1 / np.sqrt(2)); P2 = 1 - 0.5 * np.exp(-x2 / np.sqrt(2)) * 1.0
    H0 = 1 / (np.sqrt(2) * kappa)
    B2 = H0 * np.exp(-x2 / max(kappa, 0.3) * 1.0)
    y0 = np.vstack([P1, np.gradient(P1, x1), -H0 * (-x1) * 0 - H0 * np.minimum(-x1, 3) * 0, H0 + 0 * s,
                    P2, np.gradient(P2, x2), 0 * s, B2])
    y0[2] = np.cumsum(np.r_[0, np.diff(x1)] * H0) - 0.0   # A rises with B = H0 to the interface
    y0[2] = y0[2] - y0[2][-1]
    for tl in [t for t in (1e-3, 1e-5) if t > tol] + [tol]:
        sol = solve_bvp(rhs2, bc2, s, y0, p=[H0], tol=tl, max_nodes=100000); s, y0 = sol.x, sol.y
    ss = np.linspace(0, 1, 40001); y = sol.sol(ss)
    x = np.concatenate([-L1 * (1 - ss), L2 * ss]); P = np.concatenate([y[0], y[4]]); dP = np.concatenate([y[1], y[5]])
    A = np.concatenate([y[2], y[6]]); B = np.concatenate([y[3], y[7]]); H = float(sol.p[0])
    f = -P ** 2 + P ** 4 / 2 + dP ** 2 + A ** 2 * P ** 2 + k2 * B ** 2 - 2 * k2 * H * B
    return dict(sigma=float(np.trapezoid(f + 0.5, x)), H=H, Hc=float(H0), status=int(sol.status), nodes=len(sol.x))


def a6():
    out = {}
    ks = [0.05, 0.1, 0.2, 0.3, 0.5, 0.6, 0.65, 0.7, KB, 0.75, 0.8, 1.0, 2.0]
    for k in ks:
        res = []
        for tol, fac in ((1e-6, 1.0), (1e-7, 1.0), (1e-7, 1.5)):
            L1 = min(10.0, max(3.0, 8 / np.sqrt(KB / k))) * fac
            r = wall_classic(k, L1, 12 * max(1.0, k) * fac, tol); res.append(r)
        out[f'{k:.4f}'] = res
        print(k, [r['sigma'] for r in res], [r['H'] / r['Hc'] for r in res], [r['status'] for r in res], flush=True)
    sg = {float(k): v[1]['sigma'] for k, v in out.items()}
    kk = sorted(sg); cs = CubicSpline(kk, [sg[k] for k in kk])
    try: kc = brentq(lambda k: float(cs(k)), 0.6, 0.85)
    except Exception: kc = float('nan')
    out['kappa_c'] = kc
    p = np.polyfit([0.05, 0.1, 0.2], [sg[0.05], sg[0.1], sg[0.2]], 2)
    q = np.polyfit(np.sqrt([0.05, 0.1, 0.2]), [sg[0.05], sg[0.1], sg[0.2]], 2)
    out['sigma0_extrap_sqrt_kappa'] = float(q[-1])   # added after seeing sigma(0.05..0.2) ~ 0.943 - 1.04 sqrt(kappa); disclosed in the report
    out['sigma0_extrap'] = float(p[-1]); out['sigma0_exact'] = 2 * np.sqrt(2) / 3
    save('a6', out)


def b1():
    out = {}
    for k in (0.3, 0.5, KB, 1.0, 2.0, 5.0, 10.0):
        row = {}
        for tag, step in (('step', True), ('vac', False)):
            res = []
            for tol, fac in ((1e-6, 1.0), (1e-7, 1.0), (1e-7, 1.5)):
                H = 0.3 * KB / k
                L1 = 10.0 * fac; L2 = 12 * max(1.0, k) * fac
                r = strip_bvp(k, H, L1, L2, step, tol)
                x, p, B = r['x'], r['psi'], r['B']
                m = x >= 0; xs = x[m]; ps = p[m]; pb = ps[-1]
                def cross(fr):
                    j = np.where(ps >= fr * pb)[0][0]
                    return xs[j - 1] + (fr * pb - ps[j - 1]) / (ps[j] - ps[j - 1]) * (xs[j] - xs[j - 1]) if j > 0 else xs[0]
                w = cross(0.9) - cross(0.1)
                sel = m & (x >= 2 * k) & (x <= 5 * k) & (B > 0)
                lamB = -1 / np.polyfit(x[sel], np.log(B[sel]), 1)[0]
                res.append(dict(tol=tol, fac=fac, w_psi=float(w), lamB=float(lamB), psi_surface=float(ps[0]), pb=float(pb), status=r['status'], sigma=r['sigma']))
            row[tag] = res
            print(k, tag, res[-1], flush=True)
        out[f'{k:.4f}'] = row
    save('b1', out)


# ------------------------------------------------------------------ A8, B2 (radial)
def a8_b2():
    out = {}
    for k in (0.3, 0.5, KB, 1.0, 2.0, 5.0, 10.0, 20.0):
        row = {}
        for W in (1, 2, 3, 5, 10):
            if k not in (0.3, 0.5, KB, 1.0, 2.0, 5.0, 10.0) and W > 1: continue
            R = 12 * max(1.0, k) + 4 * np.sqrt(W) * max(1.0, k ** 0.5)
            try:
                r = radial(k, W, R=R)
                rowW = dict(eps=r['eps'], status=int(r['status']), tol=r['tol'], terms=r['terms'])
                if W == 1:
                    Fr = r['g']; i = np.searchsorted(Fr, 0.99)
                    rowW['r99'] = float(np.interp(0.99, Fr[:i + 2], r['r'][:i + 2]))
                    rowW['r99_over_lam'] = rowW['r99'] / k
                    rowW['eps_units_phi2_mu_lam2'] = r['eps'] / (8 * np.pi ** 2)
                    rowW['london'] = float(TWO_PI * (np.log(k) + 0.497)) if k >= 10 else None
                row[str(W)] = rowW
            except Exception as e:
                row[str(W)] = dict(error=str(e))
        out[f'{k:.4f}'] = row
        print(k, {w: (v.get('eps'), v.get('r99_over_lam')) for w, v in row.items()}, flush=True)
    xr = brentq(lambda x: 1 - x * k1(x) - 0.99, 2, 12)
    out['london_r99_over_lambda'] = xr
    save('a8_b2', out)


# ------------------------------------------------------------------ A7
def _lattice_state(kind, kappa, b, N0):
    B = b
    if kind == 'sq':
        L = np.sqrt(TWO_PI / B); Nx = N0; Ny = N0
        return abrikosov_cell(kappa, b, 1, Nx, Ny, L, L, c=[1.0])
    a = np.sqrt(2 * TWO_PI / (np.sqrt(3) * B)); Nx = N0; Ny = int(round(np.sqrt(3) * N0))
    best = None
    for c in ([1, 1j], [1, 1], [1, -1]):
        g, st = abrikosov_cell(kappa, b, 2, Nx, Ny, a, np.sqrt(3) * a, c=c)
        (psi, tx, ty), E, nit = g.minimize(*st, maxiter=8000)
        if best is None or E < best[0]: best = (E, c, (psi, tx, ty), g)
    return best


def a7(Ns=(12, 24), tag=''):
    out = {}
    for kappa in (1.0, 2.0, 5.0):
        for kind in ('sq', 'tri'):
            for N0 in Ns:
                rows = []
                for b in (0.90, 0.94, 0.97, 0.99):
                    if kind == 'sq':
                        g, st = _lattice_state('sq', kappa, b, N0)
                        (psi, tx, ty), E, nit = g.minimize(*st, maxiter=20000)
                        fl = g.flux(tx, ty) / TWO_PI
                    else:
                        E, c, (psi, tx, ty), g = _lattice_state('tri', kappa, b, N0)
                        (psi, tx, ty), E, nit = g.minimize(psi, tx, ty, maxiter=20000)
                        fl = g.flux(tx, ty) / TWO_PI
                    n2 = np.abs(psi) ** 2
                    beta = float((n2 ** 2).mean() / n2.mean() ** 2)
                    f = E / g.area
                    cc = (kappa ** 2 * b ** 2 - f) / (1 - b) ** 2
                    rows.append(dict(b=b, beta=beta, f=f, c=float(cc), mean_n2=float(n2.mean()), flux=float(fl), nit=nit, grad=g.maxgrad(psi, tx, ty)))
                out[f'{kappa}_{kind}_{N0}'] = rows
                print(kappa, kind, N0, [(r['b'], round(r['beta'], 4), round(r['c'], 4), r['nit']) for r in rows], flush=True)
    save('a7' + tag, out)


def a7_48():
    a7((48,), '_48')


# ------------------------------------------------------------------ A9
def a9():
    rng = np.random.default_rng(9); out = {}
    for geom in ('cell', 'box'):
        viol = 0; fluxdev = 0.0; maxrise = 0.0; ctrl = []
        for s in range(10):
            if geom == 'cell':
                g, st = abrikosov_cell(1.0, 0.8, 1, 12, 12, np.sqrt(TWO_PI / 0.8), np.sqrt(TWO_PI / 0.8))
                psi = st[0] * (1 + 0.3 * (rng.standard_normal((12, 12)) + 1j * rng.standard_normal((12, 12))))
                tx = st[1] + 0.02 * rng.standard_normal((12, 12)); ty = st[2] + 0.02 * rng.standard_normal((12, 12))
            else:
                g, st, _ = vortex_box(1.0, 3.0, 0.5)
                psi = np.where(g.fp, st[0] * (1 + 0.3 * (rng.standard_normal(g.N) + 1j * rng.standard_normal(g.N))), st[0])
                tx = st[1] + 0.02 * rng.standard_normal(g.N) * g.ftx; ty = st[2] + 0.02 * rng.standard_normal(g.N) * g.fty
            f0 = g.flux(tx, ty); Eprev = g.eg(psi, tx, ty)[0]; scale = max(1.0, abs(Eprev))
            p2, x2, y2, E0 = g.flow_step(psi, tx, ty, 0.01, sign=-1.0)       # control: reversed sign from the random start must rise
            ctrl.append(g.eg(p2, x2, y2)[0] - E0)
            for n in range(10000):
                psi, tx, ty, E = g.flow_step(psi, tx, ty, 0.5)
                En = g.eg(psi, tx, ty)[0]
                rise = En - Eprev; maxrise = max(maxrise, rise / scale)
                if rise > 1e-14 * scale: viol += 1
                Eprev = En
            fluxdev = max(fluxdev, abs(g.flux(tx, ty) - f0))
        out[geom] = dict(violations=viol, flux_dev=fluxdev, max_rel_rise=maxrise, control_rises=[float(c) for c in ctrl], control_all_positive=bool(min(ctrl) > 0))
        print(geom, out[geom], flush=True)
    # sigma control: same minimum
    g, st = abrikosov_cell(1.0, 0.8, 1, 12, 12, np.sqrt(TWO_PI / 0.8), np.sqrt(TWO_PI / 0.8))
    Es = {}
    for sg in (0.1, 1.0, 10.0):
        psi, tx, ty = [a.copy() for a in st]; n = 0
        while n < 300000:
            psi, tx, ty, E = g.flow_step(psi, tx, ty, 0.5 * min(1.0, sg), sigma=sg); n += 1
            if n % 2000 == 0 and g.maxgrad(psi, tx, ty) < 1e-6: break
        Es[sg] = dict(E=float(g.eg(psi, tx, ty)[0]), steps=n, grad=g.maxgrad(psi, tx, ty))
    out['sigma'] = Es
    vals = [v['E'] for v in Es.values()]
    out['sigma_spread'] = float(max(vals) - min(vals))
    print(out['sigma'], out['sigma_spread'])
    save('a9', out)


# ------------------------------------------------------------------ B3 pinning
def landscape(kappa, h, kind, rp, delta=0.0, npos=13):
    """E(d) of a winding-1 vortex held at the site nearest (d, 0) by psi = 0 there, pin at the origin. Positions are
    visited from the far end towards the pin and each minimisation starts from the previous state (warm start), so
    the winding is dragged with the constrained site; a cold start at every d lets the winding jump to the pin when
    the two zero regions are close (seen in the first run: a 3 a^2/b xi^2 jump in E(d), branch switching)."""
    dmax = 6 * max(1.0, kappa); R = 12 * max(1.0, kappa)   # rule: 13 positions out to 6 max(xi, lambda); box 6 max beyond
    ds = np.linspace(0, dmax, npos); E = np.zeros(npos); its = np.zeros(npos, int); prev = None
    N = int(round(2 * R / h)) + 1; N += N % 2
    x = (np.arange(N) - (N - 1) / 2) * h
    X, Y = np.meshgrid(x, x, indexing='ij'); rr = np.hypot(X, Y)
    a_s = np.ones((N, N)); hole = []
    if kind == 'hole': hole = [tuple(p) for p in np.argwhere(rr < rp)]
    elif kind == 'patch': a_s = np.where(rr < rp, 1 - delta, 1.0)
    i0 = int(np.argmin(np.abs(x - 0.0))); jy = i0 if abs(x[i0]) < abs(x[i0 - 1]) else i0 - 1
    for n in range(npos - 1, -1, -1):
        j = int(np.argmin(np.abs(x - ds[n]))); vs = (j, jy)
        g, st, _ = vortex_box(kappa, R, h, centres=((x[vs[0]], x[vs[1]]),), a_s=a_s, zero_sites=hole + [vs])
        if prev is not None: st = (np.where(g.fp, prev[0], g.psi0), prev[1], prev[2])
        (psi, tx, ty), Ev, nit = g.minimize(*st, maxiter=8000)
        prev = (psi, tx, ty); E[n] = Ev + 0.5 * g.area; its[n] = nit
    cs = CubicSpline(ds, E); dd = np.linspace(0, dmax, 600)
    return dict(d=ds, E=E, fp=float(np.abs(cs(dd, 1)).max()), U=float(E[-1] - E[0]), amp=float(E.max() - E.min()), nit=its)


def b3(k, h, sub=0):
    rows = {}
    cases = {'null': ('none', 1, 0), 'hole_0.25': ('hole', .25, 0), 'hole_0.5': ('hole', .5, 0), 'hole_1': ('hole', 1, 0), 'hole_2': ('hole', 2, 0),
             'patch_0.3': ('patch', 1, .3), 'patch_1.0': ('patch', 1, 1.0)}
    if sub: cases = {n: cases[n] for n in ('null', 'hole_1')}
    for name, (kind, rp, dl) in cases.items():
        t = time.time(); r = landscape(k, h, kind, rp, dl)
        r['t'] = time.time() - t; rows[name] = r
        print(k, h, name, r['fp'], r['U'], r['amp'], r['t'], flush=True)
        save(f'b3_{k}_{h}', rows)


# ------------------------------------------------------------------ B4 ring
def b4(L, tauQ, nreal=2000, T=0.05, seed=1):
    t = time.time(); dt = 0.05 if tauQ <= 80 else 0.1; nreal = int(nreal); seed = int(seed)
    r = ring_ensemble(L, tauQ, nreal, T, dt=dt, seed=seed)
    W = r['W']; var = float(W.var()); se = float(var * np.sqrt(2 / (len(W) - 1)))
    d = dict(L=L, tauQ=tauQ, T=T, dt=dt, nreal=nreal, varW=var, se_var=se, xi_hat=r['xi_hat'], C=var * r['xi_hat'] / L, amp2=r['amp2'], t=time.time() - t)
    fn = os.path.join(OUT, f'3b_ring_{int(L)}_{int(tauQ)}_T{T}.json'); os.makedirs(OUT, exist_ok=True)
    json.dump(d, open(fn, 'w'), default=float); print(d, flush=True)


if __name__ == '__main__':
    name = sys.argv[1]; args = [float(a) for a in sys.argv[2:]]
    {'a4': a4, 'a4_k10': a4_k10, 'a4_slope': a4_slope, 'a5': a5, 'a6': a6, 'b1': b1, 'a8_b2': a8_b2, 'a7': a7, 'a7_48': a7_48, 'a9': a9, 'b3': b3, 'b4': b4}[name](*args)
