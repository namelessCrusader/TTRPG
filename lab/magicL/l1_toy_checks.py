"""M-Lab 2, PART 2: the check drivers, one per pass-rule check (C1-C8, G2a-g) plus the scope checks R1, R2 of the addendum.
The laws are in l1_toy.py and are called as L.<name> at call time (so a test can replace one law with a broken copy and see the check
fail).  Each driver returns a dict (id, passed, max relative residual, tolerance, draws, refused, paid, control, worst draw, notes,
parts).  A failure is a finding against a Level 1 law; the toy is never tuned to pass.  Run:  python l1_toy_checks.py [--out DIR]."""
from __future__ import annotations
import math
import os
import sys
import time
import numpy as np
import l1_toy as L
from l1_toy import CL, GRAV, KB, ECAP, RCAP, ETA_B, KPAIR, WTH, GEM, MAG, dot, nrm, resid, rel

N_DRAWS = 20000


def rng(seed):
    return np.random.default_rng(seed)


def logu(r, lo, hi, n):
    return np.exp(r.uniform(np.log(lo), np.log(hi), n))


def unitv(r, n):
    v = r.normal(size=(n, 3))
    return v / nrm(v)[:, None]


def rotm(r, n):
    q = r.normal(size=(n, 4))
    q /= np.linalg.norm(q, axis=1)[:, None]
    a, b, c, d = q.T
    r0 = np.stack([a*a+b*b-c*c-d*d, 2*(b*c-a*d), 2*(b*d+a*c)], -1)
    r1 = np.stack([2*(b*c+a*d), a*a-b*b+c*c-d*d, 2*(c*d-a*b)], -1)
    r2 = np.stack([2*(b*d-a*c), 2*(c*d+a*b), a*a-b*b-c*c+d*d], -1)
    return np.stack([r0, r1, r2], 1)


def res_rec(id, title, passed, resid_max, tol, draws, refused, paid, control=None, worst='', notes=None, implicates='', parts=None):
    return dict(id=id, title=title, passed=bool(passed), resid=float(resid_max), tol=tol, draws=draws, refused=int(refused),
                paid=int(paid), control=control, worst=worst, notes=notes or [], implicates=implicates, parts=parts or {})


def branch_ok(n_ref, n_paid, n):
    return n_ref >= 0.01 * n and n_paid >= 0.01 * n


# ============================== C1  M-1 pulse in a wire with an N gradient ==================================================
def _root(f, lo, hi):
    """Root of f on (lo, hi) with f(lo) > 0 > f(hi): Illinois (regula falsi), to machine precision."""
    flo, fhi, side = f(lo), f(hi), 0
    if fhi >= 0:
        return hi
    if flo <= 0:
        return lo
    x = lo
    for _ in range(200):
        x = (lo * fhi - hi * flo) / (fhi - flo)
        fx = f(x)
        if fx == 0 or hi - lo <= 4e-16 * hi:
            return x
        if fx > 0:
            lo, flo = x, fx
            if side == 1:
                fhi *= 0.5
            side = 1
        else:
            hi, fhi = x, fx
            if side == -1:
                flo *= 0.5
            side = -1
    return x


def c1(seed=1, ncfg=4, nwire=6):
    """Wire of nwire cells between two big reservoirs.  A face moves d carriers across; Ohm's law d^2/kappa = Joule heat gives the
    exact discrete form of sigma |E - grad(mu_n + pi_p)/q|^2.  G = carrier free energy f_n + pulse a*omega(N).  Mode 'full' drives on
    eta_n = mu_n + pi_p (the sheet); mode 'mu' drives on mu_n alone (the control: the v1.5 text as first written)."""
    r = rng(seed)
    A_, W2_, kT, nc = 1.0, 1e6, 1.0, 1e6

    def dFn(Nn, V, dn):                                         # exact change of V f_n, f_n = kT n (ln(n/nc) - 1)
        return kT * (dn * math.log(Nn / (V * nc)) + (Nn + dn) * math.log1p(dn / Nn) - dn)

    def dEp(Nn, V, a, dn):                                      # a [omega(N + dn/V) - omega(N)], omega = sqrt(A N + W2)
        if a == 0.0:
            return 0.0
        N0 = Nn / V
        return a * (A_ * dn / V) / (math.sqrt(A_ * N0 + W2_) + math.sqrt(A_ * (N0 + dn / V) + W2_))

    class Wire:
        def __init__(s, a, nsw):
            s.a, s.nsw, s.ev = a, nsw, []
            s.V = [1e6] + [1.0] * nsw + [1e6]
            s.Nn = [1e18] + [1e6] * nsw + [1e18]                # reservoirs: fixed density 3 nc, never depleted

        def Ep(s):
            return sum(s.a[i] * math.sqrt(A_ * (s.Nn[i] / s.V[i]) + W2_) for i in range(s.nsw + 2))

        def wire(s, k):
            return 1 <= k <= s.nsw

        def fnc(s, k, dn):
            return dFn(s.Nn[k], s.V[k], dn) if s.wire(k) else kT * dn * math.log(3.0)

        def parts(s, p, q, d):
            fn = s.fnc(p, -d) + s.fnc(q, d)
            ep = dEp(s.Nn[p], s.V[p], s.a[p], -d) + dEp(s.Nn[q], s.V[q], s.a[q], d)
            return fn, ep

        def face(s, i, w0, kap, mode):
            def psi(p, q, sg, d):
                fn, ep = s.parts(p, q, d)
                return sg * w0 - (fn + (ep if mode == 'full' else 0.0)) / d - d / kap
            d0 = 1e-9 * min(s.Nn[i], s.Nn[i + 1])
            f1, f2 = psi(i, i + 1, 1, d0), psi(i + 1, i, -1, d0)
            if f1 > 0:
                p, q, sg, ps0 = i, i + 1, 1, f1
            elif f2 > 0:
                p, q, sg, ps0 = i + 1, i, -1, f2
            else:
                return 0.0
            d = _root(lambda x: psi(p, q, sg, x), d0, min(s.Nn[p] * (1 - 1e-12), 2 * d0 + kap * ps0))
            fn, ep = s.parts(p, q, d)
            Wf = sg * w0 * d
            fnw = (s.fnc(p, -d) if s.wire(p) else 0.0) + (s.fnc(q, d) if s.wire(q) else 0.0)
            Qh = d * d / kap
            res, S = resid(ep, fnw, fn - fnw, Qh, -Wf)
            s.ev.append((float(ep + fn + Qh - Wf), float(S), Qh, ep))
            if s.wire(p):
                s.Nn[p] -= d
            if s.wire(q):
                s.Nn[q] += d
            return d

        def sweeps(s, n, w0, kap, mode, tol=0.0):
            for _ in range(n):
                dm = max(s.face(i, w0, kap, mode) for i in range(s.nsw + 1))
                if tol and dm < tol:
                    break

    out = dict(max_rel=0.0, minQ=0.0, nev=0, gain=[], ep0=[], ctrl=0.0, dEp=0.0, loop=0.0, ctrl_ep=0.0)
    worst = ''
    for c in range(ncfg):
        ramp = np.linspace(1.0, r.uniform(1.5, 2.5), nwire) * r.uniform(0.3, 0.5) * 2 * math.sqrt(1e6) / A_
        a = [0.0] + list(ramp) + [0.0]
        w0d = r.uniform(0.5, 4.0)
        W = Wire(a, nwire)
        W.sweeps(2000, 0.0, 1e7, 'full', 1e-8)
        Ep0, eq, ev0 = W.Ep(), list(W.Nn), list(W.ev)
        for mode in ('full', 'mu'):
            W = Wire(a, nwire)
            W.Nn = list(eq)
            W.sweeps(60, w0d, 2e4, mode)
            Epd = W.Ep()
            W.sweeps(2000, 0.0, 1e7, mode, 1e-8)
            Epr = W.Ep()
            evs = W.ev + (ev0 if mode == 'full' else [])
            rels = [abs(e[0]) / e[1] for e in evs if e[1] > 0]
            if mode == 'full':
                out['max_rel'] = max(out['max_rel'], max(rels))
                out['minQ'] = min(out['minQ'], min(e[2] for e in evs))
                out['nev'] += len(evs)
                out['gain'].append(Epd - Ep0)
                out['ep0'].append(Ep0)
                out['dEp'] = max(out['dEp'], abs(Epr - Ep0) / Ep0)
                out['loop'] = max(out['loop'], abs(sum(e[0] for e in evs)) / max(e[1] for e in evs))
                worst = f'cfg {c}: w0={w0d:.3f}, max event rel {max(rels):.2e}'
            else:
                out['ctrl'] = max(out['ctrl'], max(rels))
                out['ctrl_ep'] = max(out['ctrl_ep'], abs(Epr - Ep0) / Ep0)
    live = min(abs(g_) / e_ for g_, e_ in zip(out['gain'], out['ep0'])) > 1e-6
    ok = out['max_rel'] <= 1e-12 and out['minQ'] >= 0 and out['dEp'] <= 1e-9 and out['ctrl'] > 1e-6 and live
    return res_rec('C1', 'M-1 pulse in a wire with an N gradient', ok, out['max_rel'], 1e-12, ncfg, 0, out['nev'],
                   control=dict(max_event_rel=out['ctrl'], pulse_energy_after_relax_rel_change=out['ctrl_ep'], needed='event residual > 1e-6 of S'),
                   worst=worst,
                   notes=[f"face events {out['nev']}, min Joule heat {out['minQ']:.3g}, pulse energy change during the drive {min(out['gain']):.3g} to {max(out['gain']):.3g} J (non-zero: the test is live)",
                          f"pulse energy after the carriers relax vs before: max rel change {out['dEp']:.2e} (tol 1e-9; the reservoirs hold a fixed density); whole-run ledger {out['loop']:.2e} of S_max (tol 1e-9)",
                          'wire = 6 cells + 2 reservoirs, 4 seeded configs (a deterministic PDE check, not a 20,000-draw check); Joule heat per face is d^2/kappa, the exact discrete form of sigma|E - grad(mu+pi)/q|^2'],
                   implicates='IR2 / L3 (pi_p in j_n, Q, the pair force, reservoir)')


# ============================== C2  Fresnel split at a moving face ==========================================================
def fermi(r, n, nb=300):
    """Chain of bounces of one pulse between two finite-mass mirror faces that approach (or recede); each bounce is L.reflect_s and
    its energy row is closed against L.kin1.  Total energy J + K_A + K_B and total momentum must be conserved over the whole chain."""
    MA, MB = logu(r, 1, 1e4, n), logu(r, 1, 1e4, n)
    sgn = lambda: np.where(r.random(n) < 0.5, -1.0, 1.0)
    vA, vB = sgn() * r.uniform(0, 50, n), sgn() * r.uniform(0, 50, n)
    J = logu(r, 1e-3, 1e6, n)
    vph = CL / r.uniform(1, 200, n)
    J0, dirn = J.copy(), 1.0
    E0 = J + MA * vA ** 2 / 2 + MB * vB ** 2 / 2
    P0 = MA * vA + MB * vB + dirn * J / vph
    worst, Smax = np.zeros(n), np.zeros(n)
    for _ in range(nb):
        for hit_B in (True, False):
            v, M = (vB, MB) if hit_B else (vA, MA)
            s = L.reflect_s(J, v * dirn / vph, 1 / (M * 2 * vph ** 2))
            Jp = s - J
            p = s / vph * dirn
            res, S = resid(J, -Jp, -L.kin1(p, v, 1 / M))
            worst, Smax = np.maximum(worst, rel(res, S)), np.maximum(Smax, S)
            v = v + p / M
            if hit_B:
                vB = v
            else:
                vA = v
            J, dirn = Jp, -dirn
    E1 = J + MA * vA ** 2 / 2 + MB * vB ** 2 / 2
    P1 = MA * vA + MB * vB + dirn * J / vph
    chain = np.abs(E1 - E0) / (J0 + J + MA * vA ** 2 / 2 + MB * vB ** 2 / 2 + E0)
    mom = np.abs(P1 - P0) / np.maximum.reduce([np.abs(MA * vA), np.abs(MB * vB), np.abs(P0), np.abs(J / vph)])
    return dict(event=worst.max(), chain=chain.max(), mom=mom.max(), neg=int((J <= 0).sum()), gain=(J / J0).max(), loss=(J / J0).min())


def c2(seed=2, N=N_DRAWS):
    """C2, Fresnel split at a face with v != 0 (sheet errata 2, reply 13 Q2).  FRAME: the split is solved in the inertial frame moving at the face's
    MEAN velocity v_e = (v + v')/2 = v + p/(2M), v' = v + p/M.  There the face moves at -p/(2M) before and +p/(2M) after, so its kinetic energy is
    unchanged and the lossless Fresnel ratios (R_F, T_F, A_F of energy) hold with no free parameter; boosted back, the face gains p.v_e =
    p.v + |p|^2/(2M) in the lab (exactly L1, the same L.kin1 every body uses).  p is fixed by momentum, v_e depends on p: a fixed point (face()).
    Pulse lab energies are E'/(1 + u1), E'/(1 - u2); a pulse's momentum is E/v_ph in every frame."""
    r = rng(seed)
    n1, n2 = logu(r, 1, 200, N), logu(r, 1, 200, N)
    n2 = np.where(r.random(N) < 0.1, n1 * (1 + 1e-6 * r.random(N)), n2)
    v1, v2 = CL / n1, CL / n2
    aF = -np.expm1(-r.uniform(0, 3, N))
    RF = ((n1 - n2) / (n1 + n2)) ** 2
    J = logu(r, 1e-3, 1e6, N)
    iM = np.where(r.random(N) < 0.2, 0.0, 1 / logu(r, 1, 1e4, N))
    mode = r.random(N)
    sg = np.where(r.random(N) < 0.5, -1, 1)
    v = np.where(mode < 0.9, sg * r.uniform(0, 50, N), np.where(mode < 0.95, sg * r.uniform(0.3, 0.95, N) * v1, r.uniform(1.0, 3.0, N) * v1))
    f = L.face(J, v, v1, v2, RF, aF, iM)
    ok = f['ok']
    JR, JT, A, p = (np.where(ok, f[k], 0.0) for k in ('JR', 'JT', 'A', 'p'))
    en, S = resid(J, -JR, -JT, -A, -L.kin1(p, v, iM))           # the face solve never sees kin1: closure is a result
    rr = rel(np.where(ok, en, 0.0), S)
    pin = J / v1
    mom = np.where(ok, np.abs(pin + JR / v1 - JT / v2 - p) / np.maximum(np.abs(pin), 1e-300), 0.0)
    nonneg = bool((JR[ok] >= 0).all() and (JT[ok] >= 0).all() and (A[ok] >= -1e-12 * J[ok]).all())
    k = 600
    z = np.zeros(k)
    TF = (1 - RF[:k]) * (1 - aF[:k])
    f0 = L.face(J[:k], z, v1[:k], v2[:k], RF[:k], aF[:k], z)
    d0 = max((np.abs(f0['JR'] - RF[:k] * J[:k]) / J[:k]).max(), (np.abs(f0['JT'] - TF * J[:k]) / J[:k]).max())
    vr = np.where(np.abs(v[:k]) < 0.9 * v1[:k], v[:k], 0.0)
    fr = L.face(J[:k], vr, v1[:k], v1[:k], np.ones(k), np.zeros(k), iM[:k])
    sref = L.reflect_s(J[:k], vr / v1[:k], iM[:k] / (2 * v1[:k] ** 2))
    dm = (np.abs(fr['JR'] - (sref - J[:k])) / J[:k]).max()
    fc = fermi(r, 4000)
    npaid = int(ok.sum())
    nref = N - npaid
    rmax, i = rr.max(), int(rr.argmax())
    passed = (rmax <= 1e-12 and mom.max() <= 1e-9 and nonneg and d0 <= 1e-12 and dm <= 1e-9 and branch_ok(nref, npaid, N)
              and fc['event'] <= 1e-12 and fc['chain'] <= 1e-9 and fc['mom'] <= 1e-9 and fc['neg'] == 0)
    return res_rec('C2', 'Fresnel split at a face with v != 0', passed, rmax, 1e-12, N, nref, npaid,
                   worst=f'draw {i}: J={J[i]:.3g}, v={v[i]:.3g}, n1={n1[i]:.3g}, n2={n2[i]:.3g}, 1/M={iM[i]:.3g}',
                   notes=[f'energy row J - J_R - J_T - A - kin1(p) worst {rmax:.2e} of S (tol 1e-12).  The face solve uses the midpoint velocity ve = v + p/(2M) and never calls kin1, so this is a closure result, not a definition (a kin1 without p^2/2M fails it: test_mutation)',
                          f'momentum row {mom.max():.2e} (tol 1e-9): the face impulse p is DEFINED by momentum (structural, as in the sheet)',
                          f'J_R, J_T, absorbed >= 0 on all paid draws: {nonneg}; v = 0, M = inf vs R_F J, T_F J: {d0:.2e}; mirror limit (R_F = 1) of face() vs the closed-form reflect_s: {dm:.2e} (tol 1e-9)',
                          f"Fermi chain, 4000 chains of 600 bounces between two approaching/receding finite-mass mirrors: per bounce {fc['event']:.2e} of S (tol 1e-12), whole chain {fc['chain']:.2e} (1e-9), momentum {fc['mom']:.2e} (1e-9), pulse energy ratio J_end/J_0 from {fc['loss']:.3g} to {fc['gain']:.3g}, negative pulses {fc['neg']}",
                          'refused = face outruns the incident or transmitted pulse (u >= 1, probes) or nothing positive: the 5% probes'],
                   implicates='Section 2 Fresnel rule / L1 face term (SQ1: the finite-M reading)',
                   parts=dict(energy=rmax <= 1e-12, fermi=fc['chain'] <= 1e-9))


# ============================== C3  Doppler loop ============================================================================
def c3(seed=3, N=N_DRAWS):
    r = rng(seed)
    M = logu(r, 1, 1e4, N)
    iM = 1 / M
    vph = r.choice([CL, CL / 137, CL / 200], N)
    k = unitv(r, N)
    J = logu(r, 1e-3, 1e6, N)
    mode = r.random(N)
    sp = np.where(mode < 0.7, r.uniform(0, 50, N), np.where(mode < 0.9, r.uniform(0, 0.5, N) * vph, 0))
    v = sp[:, None] * unitv(r, N)
    probe = mode >= 0.9
    v = np.where(probe[:, None], (r.uniform(1.2, 3.0, N) * vph)[:, None] * k, v)
    p1, R = L.launch(J, k, vph, v, iM)
    refused = R < 0
    v1 = v + p1 * iM[:, None]
    s = L.reflect_s(J, dot(v1, k) / vph, iM / (2 * vph ** 2))
    Jp = s - J
    p2 = (s / vph)[:, None] * k
    v2 = v1 + p2 * iM[:, None]
    p3 = -(Jp / vph)[:, None] * k
    H = Jp - L.kin(p3, v2, iM)
    v3 = v2 + p3 * iM[:, None]
    pay = ~refused
    net = nrm(p1 + p2 + p3) / np.maximum(np.maximum(nrm(p1), nrm(p2)), 1e-300)
    vret = nrm(v3 - v) / np.maximum(nrm(v), nrm(p1) * iM)
    hr = np.abs(H - R) / J
    u = dot(v, k) / vph
    refcorrect = (refused == (probe & (u > 1))) | (refused & ~probe & (u > 1))
    Rpos = bool((R[pay & ~probe] > 0).all() and (H[pay] >= -1e-12 * J[pay]).all())
    i = int(np.where(pay, hr, 0).argmax())
    npaid, nref = int(pay.sum()), int(refused.sum())
    habs = float(np.abs(H - R)[pay].max())
    passed = (net[pay].max() <= 1e-9 and vret[pay].max() <= 1e-9 and hr[pay].max() <= 1e-12 and Rpos and bool(refcorrect.all())
              and branch_ok(nref, npaid, N))
    return res_rec('C3', 'Doppler loop at v != 0', passed, hr[pay].max(), 1e-12, N, nref, npaid,
                   worst=f'draw {i}: J={J[i]:.3g}, M={M[i]:.3g}, vph={vph[i]:.3g}, u={u[i]:.3g}, |H-R|/J={hr[i]:.2e}',
                   notes=[f'net impulse max {net[pay].max():.2e} (tol 1e-9), v return max {vret[pay].max():.2e} (tol 1e-9); |H-R|/J max {hr[pay].max():.2e} (sheet quotes 8e-16)',
                          f'R > 0 on all paid nominal draws and H >= 0: {Rpos}; Cherenkov probes (u > 1) refused exactly: {bool(refcorrect.all())}',
                          'SQ2: the sheet says a launch is NOT refusable and asserts R > 0; the rule says R < 0 is REFUSED.  The toy refuses (the source cannot emit). One text should change (Level 1 finding)',
                          f'SQ8: the rule text "abs(H-R) <= 1e-12 J" is read as 1e-12 times J (the pulse energy J); the literal absolute reading would need 1e-12 J absolute, the worst draw has {habs:.3g} J absolute (J up to 1e6 J: float64 roundoff alone is 1e-10 J there)'],
                   implicates='L1 launch / absorb / reflect')


# ============================== C4  Freeze-melt loop ========================================================================
def c4(seed=4, N=N_DRAWS):
    r = rng(seed)
    Lat = 3.8e4 * r.uniform(0.2, 3, N)
    Tm = 273.15
    T1, T2 = Tm * r.uniform(0.2, 3, N), Tm * r.uniform(0.2, 3, N)
    J = logu(r, 1e-3, 1e6, N)
    dJ = J * r.uniform(-0.03, 0.03, N)                           # pulse gain on freezing: a (w_s - w_l)
    Tmp = Tm * (1 - dJ / Lat)                                    # shifted melting point, independent restatement of the sheet
    # one-T loop: freeze under the pulse (unpaid), then melt at the same T with no pulse (a payer supplies the deficit)
    fz = L.transition(+1, Lat, T1, Tm, dJ, False)
    ml = L.transition(-1, Lat, T1, Tm, 0.0, True)
    run1 = ~fz['refused']
    en_f, S_f = resid(fz['e_cell'], fz['pg'], fz['heat'])        # cell + pulse + pool heat, payer 0
    en_m, S_m = resid(ml['e_cell'], ml['pg'], ml['heat'], -ml['W'])
    ee = np.where(run1, np.maximum(rel(en_f, S_f), rel(en_m, S_m)), 0.0)
    dS = fz['heat'] / T1 + fz['cell_dS'] + ml['heat'] / T1 + ml['cell_dS']        # entropy: pool + cell (payer and pulse carry none)
    Sabs = np.abs(fz['heat'] / T1) + np.abs(fz['cell_dS']) + np.abs(ml['heat'] / T1) + np.abs(ml['cell_dS'])
    work = fz['pg'] - ml['W']
    Sw = np.abs(fz['pg']) + ml['W']
    tie = np.abs(T1 - Tmp) < 1e-9 * Tm
    gate_ok = bool(((fz['refused'] == (T1 > Tmp)) | tie).all())
    mel = L.transition(-1, Lat, T1, Tm, -dJ, False)               # melt under the pulse: refused iff T < Tm'
    mr_ok = bool(((mel['refused'] == (T1 < Tmp)) | tie).all())
    # two reservoirs: freeze at T1 under the pulse, melt at T2 with no pulse
    f2 = L.transition(+1, Lat, T1, Tm, dJ, False)
    m2 = L.transition(-1, Lat, T2, Tm, 0.0, True)
    run2 = ~f2['refused']
    E1p, E2p = f2['heat'], m2['heat']
    Wout = f2['pg'] - m2['W']
    hot1 = T1 >= T2
    Th, Tc = np.where(hot1, T1, T2), np.where(hot1, T2, T1)
    Qh = -np.where(hot1, E1p, E2p)
    carnot = Qh * (1 - Tc / Th)
    Sc = np.abs(Qh) + np.abs(Wout)
    dStot = E1p / T1 + E2p / T2 + f2['cell_dS'] + m2['cell_dS']
    S2s = np.abs(E1p / T1) + np.abs(E2p / T2) + np.abs(f2['cell_dS']) + np.abs(m2['cell_dS'])
    e3, S3 = resid(f2['pg'], f2['heat'], m2['heat'], -m2['W'], f2['e_cell'], m2['e_cell'])
    c_ok = bool((Wout[run2] <= carnot[run2] + 1e-12 * Sc[run2]).all())
    ent_ok = bool((dStot[run2] >= -1e-12 * S2s[run2]).all())
    ent1 = bool((dS[run1] >= -1e-12 * Sabs[run1]).all())
    wk_ok = bool((work[run1] <= 1e-12 * Sw[run1]).all())
    en_all = max(ee.max(), rel(np.where(run2, e3, 0), S3).max())
    npaid = int(run1.sum())
    nref = N - npaid
    passed = (en_all <= 1e-12 and ent1 and wk_ok and c_ok and ent_ok and mr_ok and gate_ok and branch_ok(nref, npaid, N)
              and branch_ok(int((~run2).sum()), int(run2.sum()), N))
    i = int(np.where(run1, rel(en_f, S_f), 0).argmax())
    return res_rec('C4', 'Freeze-melt loop (L3 affinity, I1b gate)', passed, en_all, 1e-12, N, nref, npaid,
                   worst=f"draw {i}: L={Lat[i]:.3g}, T={T1[i]:.3g}, dJ={dJ[i]:.3g}, Tm'={Tmp[i]:.4g}",
                   notes=[f'ledger rows (cell, pulse, pool heat, payer) come from L.transition; the independent tests are the entropy sum (pool heat/T + cell entropy, payer and pulse carry none) and the shifted melting point T_m\' = T_m (1 - dJ/L): entropy >= 0 {ent1}; net work out into the pulse <= 0 {wk_ok} (max {np.max(work[run1] / Sw[run1]):.2e} of S)',
                          f'two reservoirs: work <= Carnot x heat from the hot pool {c_ok}; total entropy >= 0 {ent_ok}',
                          f"freeze refused exactly when T > T_m' {gate_ok}; melt under the pulse refused exactly when T < T_m' {mr_ok}",
                          'a transition without the pulse term in the affinity must fail the entropy row (test_mutation)'],
                   implicates='L3 affinity form / I1b gate')


# ============================== C5  Doorway crossings with finite anchors ==================================================
def _anch(r, n):
    typ = r.choice(3, n, p=[0.35, 0.35, 0.3])
    return typ, np.where(typ == 2, 0.0, 1 / logu(r, 1, 1e4, n))


def _vel(r, n):
    return r.uniform(0, 50, n)[:, None] * unitv(r, n)


def c5(seed=5, N=N_DRAWS):
    r = rng(seed)
    m = logu(r, 0.1, 100, N)
    notes = []
    mx = 0.0
    nref = npaid = 0
    # (a) single crossings
    vin, vA, vB = _vel(r, N), _vel(r, N), _vel(r, N)
    R = rotm(r, N)
    _, iMA = _anch(r, N)
    _, iMB = _anch(r, N)
    dz = r.uniform(-5, 5, N)
    W = np.floor(np.sqrt(WTH ** 2 + logu(r, 1, 1e6, N) / KPAIR))
    d = L.door(m, vin, vA, vB, R, iMA, iMB, dz, W)
    res, S = resid(d['dKt'], d['dPE'], d['XA'], d['XB'], d['dEp'], d['heat'])
    rr = rel(res, S)
    okk = d['ok']
    mom = nrm(m[:, None] * (d['vout'] - vin) + d['JA'] + d['JB']) / np.maximum.reduce(
        [nrm(m[:, None] * d['vout']), nrm(m[:, None] * vin), nrm(d['JA']), nrm(d['JB']), np.full(N, 1e-300)])
    avail = L.epair(W) - L.epair(WTH)                          # drawable energy: E_pair owns the whole ring, W_th is the floor (errata 3)
    refuse_ok = (okk == ~(d['C'] > avail)) | (np.abs(d['C'] - avail) < 1e-9 * avail)
    pv = dot(d['JA'], vA) + dot(d['JB'], vB)
    iden = np.abs(d['dKt'] + pv) / np.maximum(np.abs(d['dKt']) + np.abs(pv), 1e-300)          # notes C-1: p.v terms cancel
    XAx = dot(d['JA'], vA) + dot(d['JA'], d['JA']) * iMA / 2                                   # sheet formula, written out
    XBx = dot(d['JB'], vB) + dot(d['JB'], d['JB']) * iMB / 2
    xerr = np.maximum(np.abs(d['XA'] - XAx), np.abs(d['XB'] - XBx)) / np.maximum(np.abs(XAx) + np.abs(XBx), 1e-300)
    heat_neg = d['heat'] < -1e-12 * S
    clamp = int(((d['heat'] < 0) & ~heat_neg).sum())
    idr = int(rr.argmax())
    nref += int((~okk).sum())
    npaid += int(okk.sum())
    mx = max(mx, rr.max())
    worst = f"single draw {idr}: m={m[idr]:.3g}, 1/MA={iMA[idr]:.3g}, 1/MB={iMB[idr]:.3g}"
    ok_all = bool(iden.max() <= 1e-12 and rr.max() <= 1e-12 and mom.max() <= 1e-9 and refuse_ok.all() and not heat_neg.any()
                  and (d['quad'] >= 0).all() and xerr.max() <= 1e-12 and branch_ok(int((~okk).sum()), int(okk.sum()), N))
    notes.append(f'single crossings: dKE_traveller + J_A.v_A + J_B.v_B = 0 to {iden.max():.2e}; energy (traveller, PE, X_A, X_B, E_pair, heat) {rr.max():.2e}; X_A, X_B (L.kin1) vs the written-out sheet formula {xerr.max():.2e}; momentum {mom.max():.2e}; refused iff C > E_pair(W) - E_pair(W_th) (whole-energy form): {bool(refuse_ok.all())}; heat clamped {clamp}')
    # (b) closed cycles of 1-6 pairs: heights telescope, random W_max headroom, held/free/infinite anchors, IR9 creep between crossings
    npair = r.integers(1, 7, N)
    zpos = r.uniform(-5, 5, (N, 7))
    zpos[:, 0] = 0.0
    for kk in range(1, 7):
        zpos[:, kk] = np.where(kk <= npair, zpos[:, kk], 0.0)
    zpos[np.arange(N), npair] = 0.0
    Wc = np.floor(np.sqrt(WTH ** 2 + logu(r, 1e2, 1e8, N) / KPAIR))
    Wc0 = Wc.copy()
    Wmax = Wc * (1 + r.uniform(0, 0.05, N))
    ccr = logu(r, 1e-6, 1e-3, N)
    v = _vel(r, N)
    alive = np.ones(N, bool)
    tot, Sm, dEp, worst_ev, tcur = np.zeros(N), np.zeros(N), np.zeros(N), 0.0, np.zeros(N)
    creep_up = 0
    for kk in range(6):
        act = alive & (kk < npair)
        vA, vB = _vel(r, N), _vel(r, N)
        Rk = rotm(r, N)
        _, iMA = _anch(r, N)
        _, iMB = _anch(r, N)
        d = L.door(m, v, vA, vB, Rk, iMA, iMB, zpos[:, kk + 1] - zpos[:, kk], Wc, Wmax=Wmax)
        okk = d['ok'] & act
        res, S = resid(d['dKt'], d['dPE'], d['XA'], d['XB'], d['dEp'], d['heat'])
        worst_ev = max(worst_ev, rel(np.where(okk, res, 0), S).max())
        tot += np.where(okk, res, 0)
        Sm = np.maximum(Sm, np.where(okk, S, 0))
        dEp += np.where(okk, d['dEp'], 0)
        alive = alive & np.where(act, d['ok'], True)
        v = np.where(okk[:, None], d['vout'], v)
        Wc = np.where(okk, d['W2'], Wc)
        dt = logu(r, 1.0, 1e5, N)                                                    # time passes: the ring creeps (IR9)
        Wcr = np.minimum(Wc, L.creep_step(Wc, ccr, tcur, dt))
        creep_up += int((Wcr > Wc).sum() + (Wcr != np.floor(Wcr)).sum())
        dE = L.epair(Wcr) - L.epair(Wc)
        dEp += np.where(act, dE, 0)
        Sm = np.maximum(Sm, np.where(act, 2 * np.abs(dE), 0))
        Wc = np.where(act, Wcr, Wc)
        tcur = tcur + dt
    closed = alive
    cyc = rel(np.abs(tot), Sm)
    risen = dEp[closed] > 1e-9 * np.maximum(Sm[closed], 1e-300)
    nref += int((~closed).sum())
    npaid += int(closed.sum())
    ok_all &= bool(worst_ev <= 1e-12 and cyc[closed].max() <= 1e-9 and not risen.any() and creep_up == 0
                   and branch_ok(int((~closed).sum()), int(closed.sum()), N))
    notes.append(f'cycles (1-6 pairs, random W_max headroom 0-5%, creep c 1e-6..1e-3 between crossings): per-event {worst_ev:.2e}, whole-cycle {cyc[closed].max():.2e} of S_max (tol 1e-9), E_pair rises over a closed cycle: {int(risen.sum())}, W rises or non-integer under creep: {creep_up}, closed {int(closed.sum())}, aborted (refused mid-loop) {int((~closed).sum())}; mean W fall by creep {float(np.mean((Wc0 - Wc)[closed] / Wc0[closed])):.2e}')
    mx = max(mx, worst_ev)
    # (c) no mover difference: every pair has v_A = v_B = V, infinite masses, product of rotations = identity, one height
    nn = 5
    V = _vel(r, N)
    Rs = [rotm(r, N) for _ in range(nn - 1)]
    Rp = np.eye(3)[None].repeat(N, 0)
    for Rk in Rs:
        Rp = np.einsum('nij,njk->nik', Rk, Rp)
    Rs.append(np.transpose(Rp, (0, 2, 1)))
    v = _vel(r, N)
    v0 = v.copy()
    Wc = np.floor(np.sqrt(WTH ** 2 + np.full(N, 1e6) / KPAIR))
    Xs, Sx, dEp, z0 = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N)
    for kk in range(nn):
        d = L.door(m, v, V, V, Rs[kk], z0, z0, z0, Wc)
        Xs += d['XA'] + d['XB']
        Sx = np.maximum(Sx, np.abs(d['XA']) + np.abs(d['XB']) + np.abs(d['dKt']))
        dEp += d['dEp']
        v = d['vout']
    zero_ok = bool((np.abs(Xs) <= 1e-12 * Sx + 1e-300).all() and (dEp == 0).all()
                   and (nrm(v - v0) <= 1e-9 * np.maximum.reduce([nrm(v0), nrm(V), np.full(N, 1e-300)])).all())
    notes.append(f'v_A = v_B loop (5 pairs, infinite masses): net reservoir {np.max(np.abs(Xs) / np.where(Sx > 0, Sx, 1)):.2e} of S, E_pair change {np.abs(dEp).max():.1e}, traveller returns exactly: {zero_ok}')
    # (d) infinite-mass one-pair round trip A -> B -> A
    z = np.zeros(N)
    vin, vA, vB = _vel(r, N), _vel(r, N), _vel(r, N)
    R = rotm(r, N)
    dz = r.uniform(-5, 5, N)
    W0 = np.floor(np.sqrt(WTH ** 2 + np.full(N, 1e7) / KPAIR))
    d1 = L.door(m, vin, vA, vB, R, z, z, dz, W0)
    d2 = L.door(m, d1['vout'], vB, vA, np.transpose(R, (0, 2, 1)), z, z, -dz, d1['W2'])
    rt = nrm(d2['vout'] - vin) / np.maximum.reduce([nrm(vin), nrm(vA), nrm(vB), np.full(N, 1e-300)])
    Xr = d1['XA'] + d1['XB'] + d2['XA'] + d2['XB']
    Sr = np.abs(d1['XA']) + np.abs(d1['XB']) + np.abs(d2['XA']) + np.abs(d2['XB']) + np.abs(d1['dKt'])
    rt_ok = bool(rt.max() <= 1e-12 and (np.abs(Xr) <= 1e-12 * Sr).all())
    ok_all &= zero_ok and rt_ok
    notes.append(f'round trip (infinite masses): traveller velocity returns to {rt.max():.2e} relative, net reservoir {np.max(np.abs(Xr) / np.where(Sr > 0, Sr, 1)):.2e} of S')
    notes.append('SQ6: W_max has no value in the sheet; the cycle test draws it as 0-5% above the start, so credit headroom is arbitrary (Level 1 gap)')
    return res_rec('C5', 'Doorway crossings with finite anchors (D13b, E_pair)', ok_all, mx, 1e-12, N, nref, npaid, worst=worst, notes=notes,
                   implicates='T7 / P3 crossing books (G2)')


# ============================== C6  Store write, erase, overcharge =========================================================
def c6(seed=6, N=N_DRAWS):
    r = rng(seed)
    p = GEM
    notes = []
    mx = 0.0
    # (a) passive stepping at random field and temperature, through T_c: heat and |s| <= 1
    s = r.uniform(-1, 1, N)
    B = np.where(r.random(N) < 0.5, -1, 1) * logu(r, 1e-6, 5 * p['Bc0'], N)
    T0 = 300 * r.uniform(0.2, 3, N)
    worst_s, minQ, nrev, n_lim = 0.0, 0.0, 0, 0
    for step in range(60):
        T = np.where(r.random(N) < 0.5, T0, 300 + 600 * step / 59.0)
        dt = logu(r, 1e-9, 1e12, N)
        s2, Q, th = L.store_step(s, B, T, dt, p)
        S = np.abs(L.F(s, B, p)) + np.abs(L.F(s2, B, p))
        mx = max(mx, float(np.max(rel(np.minimum(Q, 0), S))))
        minQ = min(minQ, float(np.min(Q / np.where(S > 0, S, 1))))
        worst_s = max(worst_s, float(np.max(np.abs(s2))))
        n_lim += int((th < 1).sum())
        nrev += int((s * s2 < 0).sum())
        s = s2
    ok_a = worst_s <= 1 + 1e-12 and minQ >= -1e-12
    notes.append(f'passive: max |s| {worst_s:.15g} (<= 1), min Q/S {minQ:.2e} (>= -1e-12), limiter active {n_lim} times, sign reversals {nrev}')
    # (b) driven write -> erase cycle: total heat = total W_d
    s1 = np.where(r.random(N) < 0.5, -1, 1) * logu(r, 1e-4, 0.99, N)
    Bw = np.where(r.random(N) < 0.5, -1, 1) * logu(r, 1e-6, 100, N)
    eta = r.uniform(0.3, 1, N)
    z = np.zeros(N)
    dF1, W1, Q1 = L.drive(z, s1, Bw, p, eta)
    dF2, W2, Q2 = L.drive(s1, z, Bw, p, eta)
    res, S = resid(W1 + W2, -(Q1 + Q2), -(dF1 + dF2))
    cyc = rel(res, np.abs(W1) + np.abs(W2) + np.abs(dF1) + np.abs(dF2) + Q1 + Q2)
    ok_b = bool(cyc.max() <= 1e-12 and (Q1 >= -1e-12 * np.abs(W1)).all() and (Q2 >= -1e-12 * np.abs(W2)).all())
    mx = max(mx, cyc.max())
    notes.append(f'write-erase: sum W_d = sum Q to {cyc.max():.2e} of S; every driven Q = W_d - dF >= 0: {ok_b}')
    # (c) reversal past B_c: passive step with the field anti-aligned and d h >= 1
    s = logu(r, 1e-3, 1, N)
    Tr = 300 * r.uniform(0.2, 2.5, N)
    f = np.maximum(1 - Tr / p['Tc'], 0)
    Bn = -r.uniform(1.0, 3.0, N) * p['Bc0'] * f
    s2, Qr, th = L.store_step(s, Bn, Tr, 1e3, p)
    has = f > 0
    flipped = (s2 < 0) & has
    ok_c = bool((Qr >= -1e-12 * (np.abs(L.F(s, Bn, p)) + np.abs(L.F(s2, Bn, p)) + 1e-300)).all() and flipped.sum() > 0.01 * N and (np.abs(s2) <= 1 + 1e-12).all())
    notes.append(f'reversal past B_c: flipped sign in {int(flipped.sum())} of {int(has.sum())} sub-T_c draws, Q >= 0 on all: {ok_c}')
    # (d) overcharge: hold above 1 with W_d, release; Zeeman field work above 1 is zero; relaxation at the leak rate
    so = r.uniform(1.05, 1.9, N)
    Bo = np.where(r.random(N) < 0.5, -1, 1) * logu(r, 1e-6, 100, N)
    To = 300 * r.uniform(0.9, 1.1, N)
    dFo, Wo, Qo = L.drive(z + 1.0, so, Bo, p, eta)
    Gam, st = L.leak_rate(so, Bo, To, p)
    t = np.minimum(np.log(2.0) / Gam * r.uniform(0.01, 0.2, N), 1e12)
    s2 = st + (so - st) * np.exp(-Gam * t)
    ss, Qs, th = L.store_step(so, Bo, To, t, p)
    zee = lambda x: -(p['Ms'] / p['rho']) * Bo * np.clip(x, -1, 1)
    above = np.abs(ss) > 1
    zero_work = (np.abs(zee(so) - zee(ss)) == 0) | ~above
    leakerr = np.abs(ss - s2) / np.abs(so)
    ok_d = bool(zero_work.all() and leakerr.max() <= 1e-9 and (Qs >= -1e-12 * np.abs(L.F(so, Bo, p))).all()
                and (np.abs(Qs - p['e1'] * (so ** 2 - ss ** 2))[above] <= 1e-12 * p['e1'] * so[above] ** 2).all())
    notes.append(f'overcharge s in (1.05, 1.9): Zeeman work exactly 0 on the {int(above.sum())} draws that stay above 1: {bool(zero_work.all())}; relaxation vs exp(-Gamma t): {leakerr.max():.2e}; Q = e_1(s^2 - s\'^2); leak time at E_b0/kT = 40: {1e-9 * math.exp(40):.3g} s')
    # (e) the sheet's T5 numbers, against the rule's literal 1e-3 relative (NOT loosened)
    s65 = float(L.target(65e-6, 0.0, p)[0])
    s35 = float(L.target(0.35, 0.0, p)[0])
    s65_300 = float(L.target(65e-6, 300.0, p)[0])
    # v1.5.1 errata: the sheet now prints 1.354e-8 and 7.29e-5 (was 1.4e-8 and 7.3e-5, finding A); the tolerance stays the rule's literal 1e-3
    e65, e35 = abs(s65 - 1.354e-8) / 1.354e-8, abs(s35 - 7.29e-5) / 7.29e-5
    ok_law = abs(s65 - 65e-6 / p['Bc0']) / s65 < 1e-3 and abs(s35 - 0.35 / p['Bc0']) / s35 < 1e-3
    ok_digits = e65 <= 1e-3 and e35 <= 1e-3
    notes.append(f'T5 numbers against the rule\'s literal 1e-3 relative: s*(65 uT, T->0) = {s65:.4g} vs sheet 1.354e-8, relative gap {e65:.2e}; s*(0.35 T) = {s35:.5g} vs sheet 7.29e-5, gap {e35:.2e} (FAIL).  Both equal B/B_c0 (B_c0 = 4800 T) to 1e-3, so the IR5 law is internally consistent: the printed digits of T5 are the discrepancy, a Level 1 finding (SQ3).  At 300 K the same law gives {s65_300:.4g}')
    parts = dict(passive=ok_a, write_erase=ok_b, reversal=ok_c, overcharge=ok_d, t5_law=ok_law, t5_printed_digits=ok_digits)
    return res_rec('C6', 'Store write, erase, overcharge cycles (T5, IR5, IR6)', all(parts.values()), mx, 1e-12, N, int(n_lim), N * 60 - int(n_lim), notes=notes,
                   worst=f'passive limiter engaged {n_lim} times of {N * 60}; printed T5 digits off by {e65:.1e} and {e35:.1e}',
                   implicates='T5 printed numbers (sheet digits); IR5 target and barrier / clipped-moment split are consistent', parts=parts)


# ============================== C7  Ring quench ===========================================================================
def w_max_check(r, n):
    """B9 / errata 3: W_max = floor(L_ring j_c A_wire/Phi_0M): the current W Phi_0M/L_ring stays <= j_c A_wire; E_pair(W_max) <= L (j_c A)^2/2 < E_pair(W_max + 1)."""
    Lr, jc, A = logu(r, 1e-8, 1e-5, n), logu(r, 1e9, 1e11, n), logu(r, 1e-8, 1e-5, n)
    Wm = L.w_max(Lr, jc, A)
    kp = L.PHI0M ** 2 / (2 * Lr)
    Emax = Lr * (jc * A) ** 2 / 2
    ok = bool((L.epair(Wm, kp) <= Emax * (1 + 1e-12)).all() and (L.epair(Wm + 1, kp) > Emax * (1 - 1e-12)).all())
    ill = float(L.w_max(3.86e-7, 1e10, 1e-6))
    ok &= abs(ill - 1.87e12) <= 0.005 * 1.87e12
    return dict(ok=ok, note=f'W_max = floor(L j_c A/Phi_0M): E_pair(W_max) <= L (j_c A)^2/2 < E_pair(W_max + 1) on {n} draws: {ok}; the sheet illustration (3.86e-7 H, 1e10 A/m^2, 1 mm^2) gives {ill:.4g} (sheet 1.87e12)')


def _hand_close(r, n):
    """Addendum 3, C7 update: drain W_0 to W_m (paid work to a load), then break the ring by hand (L.break_ring).  Ledger: the cost of opening, written out here
    as k W_0^2 + tension W_0 L_rim, = drain work + break heat; the break heat >= the floor k W_th^2 + E_surg; a drain below W_th or above W_0 is refused."""
    kp = KPAIR / r.uniform(0.2, 3, n)
    W0 = np.floor(np.sqrt(WTH ** 2 + logu(r, 1, 1e8, n) / kp))
    tension, Lrim = logu(r, 1e-7, 1e-3, n), r.uniform(0.5, 5, n)
    share = r.dirichlet(np.ones(6), n)
    kind = r.integers(0, 3, n)
    Wm = np.where(kind == 0, W0, np.where(kind == 1, WTH, WTH + np.floor(r.uniform(0, 1, n) * (W0 - WTH))))
    Esurg = L.e_surg(W0, tension, Lrim)                         # paid at opening, fixed (K_rim = tension x W_0)
    W1, D, okd = L.drain_ring(W0, Wm, kp)
    heat = (L.break_ring(W1, kp, Esurg)[:, None] * share).sum(1)
    opening = kp * W0 * W0 + tension * W0 * Lrim
    res, S = resid(opening, -D, -heat)
    rr = rel(res, S)
    floor = kp * WTH ** 2 + Esurg
    left = L.ring_energy(0.0 * W1, kp, tension, Lrim)
    full = kind == 1
    ok_floor = bool((heat >= floor * (1 - 1e-12)).all() and (np.abs(heat[full] - floor[full]) <= 1e-12 * floor[full]).all())
    # refusals on extra targets: below W_th and above W_0
    Wlo, Whi = np.floor(r.uniform(0, 1, n) * WTH), W0 + 1 + np.floor(r.uniform(0, 1, n) * 100)
    _, Dlo, oklo = L.drain_ring(W0, Wlo, kp)
    _, Dhi, okhi = L.drain_ring(W0, Whi, kp)
    ok_ref = bool((~oklo).all() and (~okhi).all() and (Dlo == 0).all() and (Dhi == 0).all())
    # control: the break returns E_pair(W_m) as work instead of heat -> the heat ledger fails
    heat_c = (L.break_ring(W1, kp, Esurg) - L.epair(W1, kp))
    resc, Sc = resid(opening, -D, -heat_c)
    ctrl = int((rel(resc, Sc) > 1e-9).sum())
    ok = bool(rr.max() <= 1e-12 and okd.all() and (D >= 0).all() and ok_floor and (left == 0).all() and ok_ref and ctrl >= 0.01 * n
              and min((kind == 0).sum(), full.sum(), (kind == 2).sum()) >= 0.01 * n)
    return dict(ok=ok, resid=float(rr.max()), ctrl=ctrl, nfull=int(full.sum()), nref=int((~oklo).sum() + (~okhi).sum()),
                note=f'hand close (errata v1.5.2 item 3): drain W_0 to W_m (work D = k (W_0^2 - W_m^2) to a load) then break (E_pair(W_m) + E_surg to heat): k W_0^2 + E_surg = D + heat to {rr.max():.2e} of S; heat >= k W_th^2 + E_surg on every draw, equal on the {int(full.sum())} full-drain draws; a drain below W_th or above W_0 refused on {int((~oklo).sum() + (~okhi).sum())} of {2 * n} extra targets; control (the break returns E_pair(W_m) as work) fails closure in {ctrl} of {n} draws')


def c7(seed=7, N=N_DRAWS):
    r = rng(seed)
    kp = KPAIR / r.uniform(0.2, 3, N)
    W = np.floor(np.sqrt(WTH ** 2 + logu(r, 1, 1e8, N) / kp))
    tension, Lrim = logu(r, 1e-7, 1e-3, N), r.uniform(0.5, 5, N)
    Tp = 100.0
    Tr = Tp * r.uniform(0.2, 3, N)
    fr = r.uniform(0.1, 1.3, N)
    share = r.dirichlet(np.ones(6), N)
    W2, hc = L.quench(W, kp, tension, Lrim, Tr, Tp, fr, 1.0, share)
    fail = (Tr >= Tp) | (fr < 0.5)                               # the sheet's gate (i), restated here
    before = L.epair(W, kp) + L.e_surg(W, tension, Lrim)         # E_pair + E_surg, evaluated on the pre-state
    opening = kp * W * W + tension * W * Lrim                    # errata 3 written out here: opening pays E_pair(W_0) + E_surg
    heat = hc.sum(1)
    left = L.ring_energy(W2, kp, tension, Lrim)                  # masked terms evaluated on the post-state (zero at W = 0, no mask)
    res, S = resid(before, -heat, -left)
    rr = rel(res, S)
    wm = w_max_check(r, 4000)
    hcl = _hand_close(rng(seed + 100), N)
    one_law = bool((np.abs(heat[fail] - L.break_ring(W[fail], kp[fail], L.e_surg(W[fail], tension[fail], Lrim[fail]))) <= 1e-12 * before[fail]).all())
    t_only, n_only, both, none = (Tr >= Tp) & (fr >= 0.5), (Tr < Tp) & (fr < 0.5), (Tr >= Tp) & (fr < 0.5), ~fail
    ok = bool(rr.max() <= 1e-12 and ((W2 == 0) == fail).all() and (W2[~fail] == W[~fail]).all() and (left[fail] == 0).all()
              and (np.abs(heat[fail] - before[fail]) <= 1e-12 * before[fail]).all() and (np.abs(heat[fail] - opening[fail]) <= 1e-12 * opening[fail]).all()
              and (heat[~fail] == 0).all() and (hc >= 0).all() and wm['ok'] and hcl['ok'] and one_law
              and min(t_only.sum(), n_only.sum(), none.sum()) >= 0.01 * N)
    i = int(rr.argmax())
    return res_rec('C7', 'Ring quench (T7)', ok, rr.max(), 1e-12, N, int(none.sum()), int(fail.sum()),
                   worst=f'draw {i}: W={W[i]:.4g}, E_pair={L.epair(W[i], kp[i]):.3g}, E_surg={L.e_surg(W[i], tension[i], Lrim[i]):.3g}',
                   notes=[f'ledger: E_pair + E_surg (pre-state, L.epair, L.e_surg) = heat deposited in the 6 ring cells (L.quench) + masked terms left (L.ring_energy on the post-state): {rr.max():.2e}; W after = 0 on every quench and unchanged on every pass; gate restated independently in the check',
                          f'quench by T only {int(t_only.sum())}, by n_s only {int(n_only.sum())}, both {int(both.sum())}, gate passes (nothing happens) {int(none.sum())}; refused column = gate passes',
                          f'errata 3 (closes SQ10, finding C): E_pair = k W^2 owns the whole ring energy; quench heat = E_pair(W) + E_surg = the cost of opening, written out in the check as k W^2 + tension W L_rim: {float(np.max(np.abs(heat[fail] - opening[fail]) / opening[fail])):.2e} relative; no mask, no joule left at W = 0',
                          wm['note'], hcl['note'], f'one law: the quench heat equals L.break_ring on the same W on every failing draw: {one_law}'],
                   implicates='T7 gate / quench booking (L2); hand-close booking (errata v1.5.2 item 3)',
                   parts=dict(quench=bool(rr.max() <= 1e-12 and one_law and wm['ok']), hand_close=hcl['ok']))


# ============================== C8  The cart ==============================================================================
def cart(M, v0, J, v1, v2, RF, aF, fuel):
    n = len(M)
    iM = 1 / M
    k = np.zeros((n, 3))
    k[:, 0] = 1.0
    vv0 = np.zeros((n, 3))
    vv0[:, 0] = v0
    p1v, R = L.launch(J, k, v1, vv0, iM)
    p1 = p1v[:, 0]
    chem, hbody, okf = L.draw_fuel(R, fuel)
    vv = v0 + p1 * iM
    f = L.face(J, vv, v1, v2, RF, aF, iM)
    p2 = f['p']
    va = vv + p2 * iM
    p3 = -f['JR'] / v1
    dK1, dK2, dK3 = L.kin1(p1, v0, iM), L.kin1(p2, vv, iM), L.kin1(p3, va, iM)
    return dict(ok=okf & f['ok'], R=R, chem=chem, hbody=hbody, p1=p1, p2=p2, p3=p3, dK1=dK1, dK2=dK2, dK3=dK3, A=f['A'], H3=f['JR'] - dK3,
                JT=f['JT'], JR=f['JR'], vend=va + p3 * iM)


def _cart_draw(r, n, Jlo=1e-3):
    M = logu(r, 1, 1e4, n)
    v0 = r.uniform(-50, 50, n)
    J = logu(r, Jlo, 1e6, n)
    n1, n2 = logu(r, 1, 200, n), logu(r, 1, 200, n)
    RF = ((n1 - n2) / (n1 + n2)) ** 2
    opaque = r.random(n) < 0.5
    aF = np.where(opaque, 1.0, r.uniform(0, 0.9, n))
    return M, v0, J, n1, n2, CL / n1, CL / n2, RF, opaque, aF


def cart_chain(r, n, ncyc=60):
    """T8: ncyc cart cycles on a finite fuel store; the whole chain's energy ledger and the empty-store case."""
    M, v0, J, n1, n2, v1, v2, RF, opaque, aF = _cart_draw(r, n, 1e3)   # J >= 1e3 J: the explicit 1/2 M v^2 difference is ill-conditioned for a tiny J on a heavy fast cart
    fuel0 = J * ncyc / ETA_B * r.uniform(0.2, 1.5, n)
    out = {}
    for label, f0 in (('fed', fuel0), ('empty', np.zeros(n))):
        v, left = v0.copy(), f0.copy()
        acc = {k: np.zeros(n) for k in ('R', 'hb', 'JT', 'A', 'H3', 'chem')}
        nok = np.zeros(n)
        for _ in range(ncyc):
            c = cart(M, v, J, v1, v2, RF, aF, left)
            ok = c['ok']
            left = left - np.where(ok, c['chem'], 0)
            for kx, kc in (('R', 'R'), ('hb', 'hbody'), ('JT', 'JT'), ('A', 'A'), ('H3', 'H3'), ('chem', 'chem')):
                acc[kx] += np.where(ok, c[kc], 0)
            v = np.where(ok, c['vend'], v)
            nok += ok
        dK = 0.5 * M * (v ** 2 - v0 ** 2)
        res, S = resid(f0 - left, -acc['hb'], -acc['JT'], -acc['A'], -acc['H3'], -dK)
        out[label] = dict(rr=rel(res, S), left=left, v=v, nok=nok, dK=dK)
    return out, fuel0, v0


def c8(seed=8, N=N_DRAWS):
    r = rng(seed)
    M, v0, J, n1, n2, v1, v2, RF, opaque, aF = _cart_draw(r, N)
    c = cart(M, v0, J, v1, v2, RF, aF, np.full(N, np.inf))
    ok = c['ok']
    net = c['p1'] + c['p2'] + c['p3']
    thrust = -c['JT'] / v2
    err = np.abs(net - thrust) / np.maximum(np.abs(c['p2']), 1e-300)
    tot = net + c['JT'] / v2
    en, S = resid(c['R'], -c['dK1'], -c['dK2'], -c['dK3'], -c['JT'], -c['A'], -c['H3'])
    rr = rel(np.where(ok, en, 0), S)
    z0 = cart(M, v0, J, v1, v2, RF, aF, np.zeros(N))
    nofuel = bool((~z0['ok']).all())
    jt0 = opaque & ok
    n0 = np.abs(net[jt0]) / np.maximum(np.abs(c['p2'][jt0]), 1e-300)
    npaid, nref, i = int(ok.sum()), int((~z0['ok']).sum()), int(rr.argmax())
    ch, fuel0, v00 = cart_chain(r, 4000)
    fed, emp = ch['fed'], ch['empty']
    chain_ok = bool(fed['rr'].max() <= 1e-9 and (fed['left'] >= 0).all() and (emp['nok'] == 0).all() and (emp['v'] == v00).all() and (fed['nok'] > 0).mean() > 0.5)
    passed = bool(rr.max() <= 1e-12 and err[ok].max() <= 1e-9 and (np.abs(tot[ok]) <= 1e-9 * np.abs(c['p2'][ok])).all() and n0.max() <= 1e-9 and nofuel
                  and (c['H3'][ok] >= -1e-12 * J[ok]).all() and branch_ok(int(jt0.sum()), int((ok & ~opaque).sum()), N) and npaid > 0.5 * N and chain_ok)
    return res_rec('C8', 'The cart (M-2 + L1) and the T8 fuel chain', passed, rr.max(), 1e-12, N, nref, npaid,
                   worst=f'draw {i}: M={M[i]:.3g}, J={J[i]:.3g}, v0={v0[i]:.3g}, n1={n1[i]:.3g}, n2={n2[i]:.3g}',
                   notes=[f'energy R - dK_1 - dK_2 - dK_3 - J_T - A - H_3 (launch kin1, face kin1, reabsorb kin1 + the face closure): {rr.max():.2e} of S (tol 1e-12)',
                          f'cart net impulse vs -J_T/v2: max rel {err[ok].max():.2e}; cart + escaping pulse momentum {np.max(np.abs(tot[ok]) / np.abs(c["p2"][ok])):.2e} of the face impulse (structural); J_T = 0 (opaque plate) draws {int(jt0.sum())}: net {n0.max():.2e}',
                          f'fuel stopped: launch refused on all {N} draws, cart velocity unchanged: {nofuel}',
                          f"fuel chain (T8), 4000 carts x 60 cycles on a finite fuel store (J 1e3-1e6 J: the explicit 1/2 M v^2 difference is ill-conditioned for a tiny J on a heavy fast cart, roundoff 1e-9 J on 1.2e7 J): fuel drop = body heat + escaped J_T + A + H_3 + cart kinetic change {fed['rr'].max():.2e} of S (tol 1e-9; cart dK from 1/2 M v^2, independent of kin1), fuel never negative {bool((fed['left'] >= 0).all())}, carts that launched at least once {(fed['nok'] > 0).mean():.2f}; empty store: launches {int(emp['nok'].sum())}, velocity unchanged {bool((emp['v'] == v00).all())}"],
                   implicates='M-2 face impulse / L1 launch recoil / T8 fuel draw', parts=dict(single=bool(rr.max() <= 1e-12), chain=chain_ok))


# ============================== G2a  waterfall ============================================================================
def g2a(seed=11, N=N_DRAWS, ncyc=1000):
    r = rng(seed)
    m = logu(r, 0.1, 100, N)
    h = logu(r, 50, 5000, N)
    eta = r.uniform(0.1, 1.0, N)
    kp = 1e-4
    mgh = m * GRAV * h
    W0 = np.floor(np.sqrt(WTH ** 2 + mgh * ncyc * r.uniform(0.3, 1.3, N) / kp))

    def run(toll_on):
        W = W0.copy()
        alive = np.ones(N, bool)
        Wt, dEp, hq, ht, tot, Sm = (np.zeros(N) for _ in range(6))
        mn = np.full(N, np.inf)
        C = L.toll(m, 0.0, h) * toll_on                           # the height toll m g (z_B - z_A) in C
        for _ in range(ncyc):
            W2, drop, hh, ok = L.pair_step(W, C, kp)
            go = alive & ok
            alive &= ok
            wt = np.where(go, eta * mgh, 0.0)
            heat_t = np.where(go, (1 - eta) * mgh, 0.0)
            res, S = resid(np.where(go, mgh, 0), -np.where(go, drop, 0), np.where(go, hh, 0))         # crossing up to B
            res2, S2 = resid(np.where(go, -mgh, 0), wt, heat_t)                                          # the fall through the turbine
            tot += res + res2
            Sm = np.maximum(Sm, np.maximum(S, S2))
            Wt += wt
            dEp -= np.where(go, drop, 0)
            hq += np.where(go, hh, 0)
            ht += heat_t
            mn = np.minimum(mn, np.where(go, drop - wt, np.inf))
            W = np.where(go, W2, W)
        return dict(Wt=Wt, dEp=dEp, hq=hq, ht=ht, tot=tot, Sm=Sm, alive=alive, mn=mn)

    a, c = run(1.0), run(0.0)
    gain = a['Wt'] + a['dEp']
    Sg = a['Wt'] + np.abs(a['dEp']) + a['hq'] + a['ht']
    ok_gain = bool((gain <= 1e-9 * Sg).all())
    clos = rel(np.abs(a['tot']), a['Sm']).max()
    cg = (c['Wt'] + c['dEp']) / (c['Wt'] + np.abs(c['dEp']) + 1e-300)
    cclos = rel(np.abs(c['tot']), c['Sm'])
    nref = int((~a['alive']).sum())
    fin = np.isfinite(a['mn'])
    per_ok = bool((a['mn'][fin] >= -1e-12 * mgh[fin].max()).all())
    passed = ok_gain and clos <= 1e-9 and per_ok and cg.min() > 1e-9 and cclos.max() > 1e-9 and branch_ok(nref, N - nref, N)
    i = int(np.argmax(gain / np.maximum(Sg, 1e-300)))
    return res_rec('G2a', 'Waterfall (height toll)', passed, clos, 1e-9, N, nref, N - nref,
                   control=dict(min_gain_over_S=float(cg.min()), needed='> 1e-9', max_resid=float(cclos.max())),
                   worst=f'draw {i}: m={m[i]:.3g}, h={h[i]:.4g}, eta={eta[i]:.3g}, gain/S {gain[i] / Sg[i]:.2e}',
                   notes=[f'{ncyc} cycles per draw, whole-run closure {clos:.2e} of S_max; net gain (turbine out - E_pair spent) max/S {np.max(gain / Sg):.2e} (<= 1e-9); per-cycle turbine out <= E_pair drop: {per_ok}',
                          'refused column = draws whose ring ran down to W_th inside the 1000 cycles; control = height toll set to 0 (it gains m g h per cycle)'],
                   implicates='T7 height toll m g (z_B - z_A) in C')


# ============================== G2b  heat pump / engine on the throat ====================================================
def g2b(seed=12, N=N_DRAWS):
    r = rng(seed)
    Tc = r.uniform(200, 320, N)
    Th = Tc * (1 + r.uniform(0.02, 0.6, N))
    dm, cp, hm = logu(r, 1e-3, 100, N), r.uniform(700, 1100, N), r.uniform(0, 3000, N)
    kp = 1e-4
    W0 = np.floor(np.sqrt(WTH ** 2 + logu(r, 1e2, 1e9, N) / kp))
    eps = r.uniform(0, 1, N)
    mgh = dm * GRAV * hm
    Qh = dm * cp * (Th - Tc)
    dSp = dm * cp * np.log(Th / Tc)
    Wo = eps * (Qh - Tc * dSp)                                    # a reversible engine's exergy times eps <= 1
    Qrej = Qh - Wo
    W1, drop1, hq1, ok1 = L.pair_step(W0, -mgh, kp, W0 * 1.05)   # down through B (credit), back up (debit)
    W2, drop2, hq2, ok2 = L.pair_step(W1, mgh, kp)
    ok = ok1 & ok2
    e_cr, S_cr = resid(-mgh, -drop1, hq1)
    e_db, S_db = resid(mgh, -drop2, hq2)
    en, S = resid(-Qh, Qrej + hq1 + hq2, Wo, -drop1 - drop2)
    dS = -Qh / Th + (Qrej + hq1 + hq2) / Tc
    Sd = Qh / Th + (Qrej + hq1 + hq2) / Tc
    carn = Qh * (1 - Tc / Th)
    ok_c = bool((Wo[ok] <= carn[ok] + 1e-12 * Qh[ok]).all())
    ok_s = bool((dS[ok] >= -1e-12 * Sd[ok]).all())
    rr = np.where(ok, np.maximum(rel(en, S), np.maximum(rel(e_cr, S_cr), rel(e_db, S_db))), 0)
    cres, cS = resid(0 * Qh, Qrej + hq1 + hq2, Wo, -drop1 - drop2)                 # control: free enthalpy, no heat drawn from the room
    cg = cres / np.where(cS > 0, cS, 1)
    npaid = int(ok.sum())
    i = int(rr.argmax())
    passed = rr.max() <= 1e-12 and ok_c and ok_s and cg[ok].min() > 1e-9 and branch_ok(N - npaid, npaid, N)
    return res_rec('G2b', 'Heat pump / engine on the throat (Carnot)', passed, rr.max(), 1e-12, N, N - npaid, npaid,
                   control=dict(min_gain_over_S=float(cg[ok].min()), needed='> 1e-9'), worst=f'draw {i}: Tc={Tc[i]:.4g}, Th={Th[i]:.4g}, m={dm[i]:.3g}, eps={eps[i]:.3g}',
                   notes=[f'work <= Carnot x heat from the room: {ok_c} (margin min {np.min((carn[ok] - Wo[ok]) / Qh[ok]):.2e} of Q_h); entropy of both reservoirs + ring non-decreasing: {ok_s}',
                          'cycle: parcel crosses to the room (height credit), is heated there (Q_h from the room), a reversible engine runs it down to T_c (work <= exergy), it crosses back (height debit); ring surplus heat to the cold side',
                          'refused column = ring could not pay the return crossing; control = parcel booked at room temperature with no heat drawn (free enthalpy)'],
                   implicates='T7 / P3 crossing booking of the packet enthalpy')


# ============================== G2c  granite loop =========================================================================
def g2c(seed=13, N=N_DRAWS):
    r = rng(seed)
    p = GEM
    B = r.uniform(25e-6, 65e-6, N) * np.where(r.random(N) < 0.5, -1, 1)
    T = r.uniform(200, 330, N)
    s, tot, Sm = np.zeros(N), np.zeros(N), np.zeros(N)
    for _ in range(200):
        s2, Q, th = L.store_step(s, B, T, logu(r, 1e0, 1e12, N), p)
        res, S = resid(L.F(s2, B, p) - L.F(s, B, p), Q)
        tot += res
        Sm = np.maximum(Sm, S)
        s = s2
    st = L.target(B, T, p)[0]
    below = bool((np.abs(s) <= np.abs(st) * (1 + 1e-9)).all())
    smax = float(np.abs(s).max())
    clos = float(rel(np.abs(tot), Sm).max())
    _, _, _, okc = L.pair_step(np.zeros(N), np.full(N, 1.0), KPAIR)                # ring at W = 0 attempts a crossing: refused
    nref = int((~okc).sum())
    pc = dict(p)
    pc['e1'] = 1e-2
    pc['Bc0'] = 2 * pc['e1'] * pc['rho'] / pc['Ms']
    sc = np.zeros(N)
    for _ in range(200):
        sc, _, _ = L.store_step(sc, np.abs(B), T, 1e12, pc)
    s_amb = 65e-6 / p['Bc0']
    passed = below and smax <= 2e-8 and clos <= 1e-9 and nref == N and sc.max() > 1e3 * smax
    return res_rec('G2c', 'Granite loop (A2 quietness)', passed, clos, 1e-9, N, nref, 0,
                   control=dict(max_s_ctrl=float(sc.max()), needed='> 1e3 x the ambient maximum (a loose e_1 = 1e-2 J/kg)'),
                   worst=f'max |s| {smax:.4g} (T->0 slope 65 uT: {s_amb:.4g})',
                   notes=[f'200 relaxation steps at ambient 25-65 uT, 200-330 K: max |s| {smax:.4g} <= ambient target s*(T) on every draw: {below}; energy books close to {clos:.2e} of S_max',
                          'ring at W = 0: every crossing refused (gate ii); no fuel is drawn because nothing launches.  Left out: k_x leak and g_M (no pick, OQ15).  SQ3: at 290 K the same law gives up to 1.7e-8, so the pass is "never above s*(T)", not "below 1.4e-8"',
                          'refused column = ring crossings refused; control = a gem class with a loose dial: ambient charges it'],
                   implicates='A2 window dials (feeds l1_windows.py)')


# ============================== G2d  write-discharge ======================================================================
def g2d(seed=14, N=N_DRAWS):
    r = rng(seed)
    z = np.zeros(N)
    s1 = logu(r, 1e-4, 1.8, N)
    Bc = np.where(r.random(N) < 0.5, -1, 1) * logu(r, 1e-5, 100, N)
    T = 300 * r.uniform(0.7, 1.4, N)
    eta = 1 - logu(r, 1e-9, 1e-2, N)
    t = logu(r, 1, 1e10, N)

    def fld(s, B, p):                                             # field terms of F: self-field (e_dm) and Zeeman
        c = np.clip(s, -1, 1)
        return p['edm'] * c ** 2 - p['Ms'] / p['rho'] * B * c

    def cycle(p, pp):                                             # p = the true store, pp = the free energy the write is paid on
        dF1, W1, Q1 = L.drive(z, s1, Bc, pp, eta)
        sl, Ql, th = L.store_step(s1, Bc, T, t, pp)
        coil = fld(sl, Bc, p) - fld(z, Bc, p)
        heat_d = L.F(sl, Bc, pp) - coil
        cyc, Sc = resid(W1, -Q1, -Ql, -coil, -heat_d)
        en, S = resid(W1, -Q1, -dF1)
        en2, S2 = resid(L.F(s1, Bc, pp), -Ql, -L.F(sl, Bc, pp))
        gain = coil - W1
        Sg = np.abs(coil) + np.abs(W1)
        ok = bool((gain <= 1e-9 * Sg).all() and (coil <= W1 - Ql - Q1 + 1e-12 * Sg).all()
                  and (heat_d >= -1e-12 * np.abs(L.F(sl, Bc, pp))).all() and (Ql >= -1e-12 * np.abs(L.F(s1, Bc, pp))).all())
        return dict(rr=np.maximum.reduce([rel(cyc, Sc), rel(en, S), rel(en2, S2)]), gain=gain, Sg=Sg, ok=ok)

    g, m = cycle(GEM, GEM), cycle(MAG, MAG)
    c = cycle(MAG, dict(MAG, edm=0.0))                            # control: write paid without the e_dm term, coil still harvests the self-field
    ctrl_n = int((c['gain'] > 1e-9 * c['Sg']).sum())
    gem_ctrl = int((cycle(GEM, dict(GEM, edm=0.0))['gain'] > 1e-9 * g['Sg']).sum())
    mx = float(max(g['rr'].max(), m['rr'].max()))
    i = int(g['rr'].argmax())
    passed = mx <= 1e-12 and g['ok'] and m['ok'] and ctrl_n >= 0.01 * N
    return res_rec('G2d', 'Write-discharge through a coil', passed, mx, 1e-12, 2 * N, 0, 2 * N,
                   control=dict(draws_with_gain=ctrl_n, draws_total=N, gem_class_draws_with_gain=gem_ctrl, needed='>= 1% of draws (magnetite class)'),
                   worst=f'gem draw {i}: s1={s1[i]:.3g}, B={Bc[i]:.3g}, T={T[i]:.4g}',
                   notes=[f'closed cycle, coil out - W_d max/S: gem {np.max(g["gain"] / g["Sg"]):.2e}, magnetite {np.max(m["gain"] / m["Sg"]):.2e} (<= 1e-9); coil out <= W_d - leak heat - Q: {g["ok"] and m["ok"]}; whole-cycle ledger {mx:.2e} of S',
                          'coil takes the field terms (e_dm clip^2 - Zeeman) of the store; the e_1 s^2 part is heat.  The write loss eta = 1 - (1e-9..1e-2) is a driver property of the toy (SQ5: the sheet gives Q = W_d - dF but no W_d law)',
                          f'control = write paid on a free energy without e_dm while the coil still harvests the self-field.  It gains on magnetite (e_dm 9.3 > e_1 2.6 J/kg) and cannot on the gem class (e_dm 17 << e_1 4e5): gem-class control gains {gem_ctrl} draws'],
                   implicates='T5 e_dm clipped term / IR5 booking')


# ============================== G2e  crack release ========================================================================
def g2e(seed=15, N=N_DRAWS, nchain=100):
    r = rng(seed)
    p = GEM
    m = 0.1
    z = np.zeros(N)
    sc = math.sqrt(L.RCAP)
    B = np.where(r.random(N) < 0.5, -1, 1) * logu(r, 1e-6, 100, N)
    eta = r.uniform(0.3, 1, N)
    share = r.dirichlet(np.ones(4), N)
    # write the store to the cap in K ramp steps, each paid through the driver (the stored energy is the sum of the steps)
    K = 8
    s, stored, Wd_tot = z.copy(), z.copy(), z.copy()
    for k in range(1, K + 1):
        s2 = np.full(N, sc) * k / K
        dF, Wd, Q = L.drive(s, s2, B, p, eta)
        stored += m * dF
        Wd_tot += m * Wd
        s = s2
    s_after, hc = L.crack(s, B, p, m, share)
    heat = hc.sum(1)
    en, S = resid(stored, -heat, -m * L.F(s_after, B, p))
    ok1 = bool((np.abs(heat - stored) <= 1e-12 * np.abs(stored)).all() and (heat <= Wd_tot * (1 + 1e-12)).all() and (s_after == 0).all())
    s_below = s * (1 - 1e-6)
    s_nb, hnb = L.crack(s_below, B, p, m, share)
    ok_gate = bool((hnb == 0).all() and (s_nb == s_below).all())
    # chain: gem 0 cracks; its heat warms the next gem (fraction f); a gem pushed past T_c relaxes (IR5), its stored energy goes to heat
    cp = 800.0
    sg = r.uniform(0.2, 2.0, (N, nchain))
    sg[:, 0] = sc
    Bc = B[:, None] * np.ones(nchain)
    eta2 = r.uniform(0.3, 1, (N, nchain))
    Fg = L.F(sg, Bc, p)
    Wp = m * np.where(Fg > 0, Fg / eta2, Fg * eta2)
    f = r.uniform(0.2, 1.0, N)
    carry, inc = np.zeros(N), np.zeros(N, bool)
    heats = np.zeros((N, nchain))
    for j in range(nchain):
        if j == 0:
            heats[:, 0] = L.crack(sg[:, 0], B, p, m, share)[1].sum(1)
            carry = heats[:, 0]
            continue
        T = 300 + f * carry / (m * cp)
        s2, Q, th = L.store_step(sg[:, j], B, T, 1.0, p)
        heats[:, j] = m * Q
        carry = heats[:, j]
        inc |= np.abs(s2) > np.abs(sg[:, j]) * (1 + 1e-12)
    heat_tot = heats.sum(1)
    amp = bool((heat_tot <= np.maximum(Wp, 0).sum(1) * (1 + 1e-12)).all())
    zB = p['Ms'] / p['rho'] * Bc
    Fmin = L.F(np.clip(zB / (2 * (p['e1'] + p['edm'])), -1, 1), Bc, p)
    per = bool((heats <= m * (Fg - Fmin) * (1 + 1e-12) + 1e-300).all())
    ctrl_ratio = (nchain * m * ECAP) / Wd_tot                     # control: each crack pumps its neighbour's store to the cap for free
    passed = ok1 and ok_gate and amp and per and not inc.any() and ctrl_ratio.min() > 1.0
    return res_rec('G2e', 'Crack release and chain of gems', passed, float(np.max(rel(en, S))), 1e-12, N, 0, N,
                   control=dict(min_heat_over_pumped=float(ctrl_ratio.min()), needed='> 1'), worst=f'chain heat/pumped max {np.max(heat_tot / Wp.sum(1)):.4f}',
                   notes=[f'single crack: stored energy = sum of {K} paid write steps (L.drive); heat = L.crack deposit in 4 store cells; heat = stored to 1e-12, heat <= energy pumped in W_d, store gone: {ok1}; no crack just below the cap: {ok_gate}',
                          f'chain of {nchain}: total heat <= total pumped on every draw: {amp}; each gem heat <= m (F(s) - F_min(B)): {per}; a neighbour store raised above its own value: {int(inc.sum())} draws',
                          'neighbour model: crack heat warms the next gem (fraction f, c_p 800 J/kg/K); above T_c the store relaxes passively (IR5, Q >= 0).  SQ7.  Control = neighbours pumped to the cap for free'],
                   implicates='IR6 crack booking (O4: a crack is a heat dump)')


# ============================== G2f  cooling lava =========================================================================
def g2f(seed=16, N=N_DRAWS):
    r = rng(seed)
    p = MAG
    B = r.uniform(20e-6, 65e-6, N) * np.where(r.random(N) < 0.5, -1, 1)
    dt = logu(r, 1e0, 1e12, N)
    s, sm, sc, smc = (np.zeros(N) for _ in range(4))
    cap = np.abs(B) * p['Ms'] / ((p['e1'] + p['edm']) * p['rho'])
    Em, Emc = np.zeros(N), np.zeros(N)
    for T in np.arange(1000.0, 289.0, -1.0):
        s, Q, th = L.store_step(s, B, np.full(N, T), dt, p)
        sm = np.maximum(sm, np.abs(s))
        Em = np.maximum(Em, 1e6 * np.abs(L.F(s, B, p)))
        st, h, f = L.target(B, T, p)
        Gam, _ = L.leak_rate(sc, B, np.full(N, T), p)
        sc = sc + (st - sc) * (-np.expm1(-Gam * dt))                # control: the IR5 target with no Q >= 0 limiter
        smc = np.maximum(smc, np.abs(sc))
        Emc = np.maximum(Emc, 1e6 * np.abs(L.F(sc, B, p)))
    ok = bool((sm <= cap * (1 + 1e-9)).all() and (sm <= 5.1e-4).all() and (Em < 1.0).all())
    _, _, _, okc = L.pair_step(np.zeros(N), np.full(N, 1.0), KPAIR)
    cg = int((Emc > 1.0).sum())
    passed = ok and int(okc.sum()) == 0 and cg >= 0.01 * N
    return res_rec('G2f', 'Cooling lava through T_c in 65 uT', passed, float(sm.max()), 5.1e-4, N, 0, N,
                   control=dict(draws_with_stored_energy_over_1J=cg, max_s_ctrl=float(smc.max()), needed='>= 1% of draws'),
                   worst=f'max |s| {sm.max():.4g} (limiter 2u = {cap.max():.4g}); max stored energy {Em.max():.4g} J of 1e6 kg',
                   notes=['cooling 1000 K to 290 K in 1 K steps, step time 1 s to 1e12 s; magnetite e_1 2.6 J/kg, B_c0 0.056 T; |s| <= B m_1 n_c/(e_s rho) at every T; doorways: ring at W = 0 opens nothing',
                          'control = the IR5 target with no Q >= 0 limiter (the v1.1 store): s follows tanh near T_c'], implicates='IR5 limiter (theta) / T5 e_dm')


# ============================== G2g  gem through a coil ===================================================================
def g2g(seed=17, N=N_DRAWS, nst=400):
    """Moment mu = m(s) in the coil's axial field: E_X(r) = -mu B(r), r = x_gem - x_coil, B(r) = B0 (1 + (r/w)^2)^-3/2.  Two free bodies;
    the pair force uses the discrete gradient (Gonzalez), exact for energy and momentum at any dt.  sign = +1 is L3 (the coil takes
    the reaction); sign = -1 is the control (the coil is pushed the same way as the gem: Newton's third law broken)."""
    r = rng(seed)
    p = GEM
    mg = 0.1
    w, B0 = logu(r, 0.05, 0.5, N), logu(r, 0.01, 2.0, N)
    mu = p['Ms'] * mg / p['rho'] * np.clip(r.uniform(-1.5, 1.5, N), -1, 1)
    Mc, v = logu(r, 1, 1e3, N), logu(r, 5, 50, N)
    Lh = 4 * w
    dt = w / (20 * v)

    def Phi(r2, rr):                                              # (E(r2) - E(r1))/(r2 - r1) in closed form (f = a^-3/2, a = 1 + x^2)
        x1, x2 = rr / w, r2 / w
        a_, b_ = 1 + x1 * x1, 1 + x2 * x2
        return mu * B0 * (x1 + x2) * (a_ * a_ + a_ * b_ + b_ * b_) / (w * (a_ * b_) ** 1.5 * (a_ ** 1.5 + b_ ** 1.5))

    def free(sign):
        xg, vg, xc, vc = -Lh.copy(), v.copy(), np.zeros(N), np.zeros(N)
        P0 = mg * v
        tot, Sm, worst, Pm = (np.zeros(N) for _ in range(4))
        for _ in range(nst):
            rr = xg - xc
            dr = dt * (vg - vc)
            for _ in range(80):                                   # fixed point on the displacement dr = r2 - r1
                rn = dt * (vg - vc) - dt * dt / 2 * Phi(rr + dr, rr) * (1 / mg + sign / Mc)
                if np.max(np.abs(rn - dr) / np.maximum(np.abs(rn), 1e-300)) < 4e-16:
                    dr = rn
                    break
                dr = rn
            ph = Phi(rr + dr, rr)
            pg, pc = -dt * ph, sign * dt * ph
            vg2, vc2 = vg + pg / mg, vc + pc / Mc
            dKg, dKc = L.kin1(pg, vg, 1 / mg), L.kin1(pc, vc, 1 / Mc)
            res, S = resid(dKg, dKc, ph * dr)
            tot += dKg + dKc + ph * dr
            Sm = np.maximum(Sm, S)
            worst = np.maximum(worst, rel(res, S))
            xg += dt * (vg + vg2) / 2
            xc += dt * (vc + vc2) / 2
            vg, vc = vg2, vc2
            Pm = np.maximum(Pm, np.abs(mg * vg + Mc * vc - P0) / np.maximum.reduce([np.abs(mg * vg), np.abs(Mc * vc), np.abs(P0)]))
        return dict(worst=worst, tot=tot, Sm=Sm, Pm=Pm)

    def dragged(fixed):                                           # an agent drags the gem out and back (one lap) through the coil
        xg, xc, vc = -Lh.copy(), np.zeros(N), np.zeros(N)
        dtl = (4 * Lh / v) / nst
        iMc = 0.0 if fixed else 1 / Mc
        Wag, Sag, tot, Sm = (np.zeros(N) for _ in range(4))
        for k in range(nst):
            xg2 = xg + (1 if k < nst // 2 else -1) * v * dtl
            rr = xg - xc
            xc2 = xc + dtl * vc
            for _ in range(60):
                xn = xc + dtl * vc + dtl * dtl * iMc * Phi(xg2 - xc2, rr) / 2
                if np.max(np.abs(xn - xc2) / w) < 5e-16:
                    xc2 = xn
                    break
                xc2 = xn
            ph = Phi(xg2 - xc2, rr)
            vc2 = vc + dtl * iMc * ph
            dKc = L.kin1(dtl * ph, vc, iMc)
            Wa = ph * (xg2 - xg)
            dEx = ph * (xg2 - xc2 - rr)
            res, S = resid(Wa, -dKc, -dEx)
            tot += Wa - dKc - dEx
            Sm = np.maximum(Sm, S)
            Wag += Wa
            Sag += np.abs(Wa)
            xg, xc, vc = xg2, xc2, vc2
        return dict(Wag=Wag, Sag=Sag, tot=tot, Sm=Sm, Kc=0.5 * Mc * vc ** 2)

    a, c, lf, ld = free(1), free(-1), dragged(True), dragged(False)
    lapfix = np.abs(lf['Wag']) / np.maximum(lf['Sag'], 1e-300)
    ctrl = int((c['worst'] > 1e-6).sum())
    i = int(a['worst'].argmax())
    lapres = np.maximum(rel(np.abs(ld['tot']), ld['Sm']), rel(np.abs(lf['tot']), np.maximum(lf['Sm'], 1e-300)))
    passed = bool(a['worst'].max() <= 1e-12 and rel(np.abs(a['tot']), a['Sm']).max() <= 1e-9 and a['Pm'].max() <= 1e-9 and lapfix.max() <= 1e-9
                  and lapres.max() <= 1e-12 and (ld['Kc'] >= 0).all() and ctrl >= 0.01 * N)
    return res_rec('G2g', 'Gem through a coil (C30)', passed, float(a['worst'].max()), 1e-12, N, 0, N,
                   control=dict(draws_with_energy_gain=ctrl, needed='>= 1% of draws (residual > 1e-6 of S)', momentum_resid_max=float(c['Pm'].max())),
                   worst=f'draw {i}: mu B0={mu[i] * B0[i]:.3g} J, M_c={Mc[i]:.3g}, v={v[i]:.3g}',
                   notes=[f'free gem and coil, {nst} steps: per-step energy (K_gem + K_coil + E_X, kinetic terms from L.kin1) {a["worst"].max():.2e} (tol 1e-12 S), whole run {rel(np.abs(a["tot"]), a["Sm"]).max():.2e} (1e-9); total momentum drift max {a["Pm"].max():.2e} (tol 1e-9)',
                          f'closed lap, gem dragged out and back by an agent: ledger (agent work = K_coil + dE_X) {lapres.max():.2e}; coil held fixed: net agent work {lapfix.max():.2e} of S (conservative field: 0); coil kinetic energy >= 0',
                          'integrator = discrete gradient (Gonzalez) for the pair force: exact energy and momentum at any dt.  Control = coil pushed the same way as the gem'],
                   implicates='L3 force from E_X = -m B (reaction on the coil)')


# ============================== R1  ray-marched pulse in a dispersive medium on a body (scope: lens force, L1, dispersion) ======
def r1_ray(seed=21, N=2000, nsteps=3000):
    """omega^2 = omega_0^2(x - X) + c^2 k^2 through a Gaussian omega_0 bump carried by a body (mass M, velocity V).  The pulse
    (action a = J/omega) is marched by L.ray_step; the body takes the lens force.  Closure: J + K_body, over the whole run."""
    r = rng(seed)
    wa = 2 * np.pi * logu(r, 1e9, 1e11, N)
    g = r.uniform(0.2, 2.0, N)
    sig = logu(r, 0.2, 5, N)
    ratio = r.uniform(1.02, 2.2, N)
    M = logu(r, 1, 10, N)
    V = r.uniform(-50, 50, N)
    J0 = logu(r, 1e4, 1e6, N)            # the exchange J V/c is ~1e-7 J: J is kept large so it stays above roundoff
    med = (wa, g, sig)
    x0 = -5 * sig
    k0 = np.sqrt(np.maximum((ratio * wa) ** 2 - wa ** 2 * (1 + g * np.exp(-12.5)), 0)) / CL
    w0, _ = L.omega_ray(x0, k0, np.zeros(N), med)
    a = J0 / w0
    vg0 = CL * CL * k0 / w0
    T = 14 * sig / (0.3 * vg0)
    dt = T / nsteps
    out = {}
    for lens in (1.0, 2.0):
        st = (x0.copy(), k0.copy(), np.zeros(N), M * V)
        dK = np.zeros(N)
        for _ in range(nsteps):
            P0 = st[3]
            st = L.ray_step(st, a, 1 / M, dt, med, lens=lens)
            dK += L.kin1(st[3] - P0, P0 / M, 1 / M)
        x, k, X, P = st
        w1, _ = L.omega_ray(x, k, X, med)
        J1 = a * w1
        K0, K1 = M * V ** 2 / 2, P ** 2 / (2 * M)
        res, S = resid(J0, K0, -J1, -K1)
        out[lens] = dict(rr=rel(res, S), mom=np.abs(a * k + P - (a * k0 + M * V)) / np.maximum.reduce([np.abs(a * k), np.abs(P), np.abs(a * k0), np.abs(M * V), np.full(N, 1e-300)]),
                         kin=np.abs(dK - (K1 - K0)) / (np.abs(K0) + np.abs(K1)), y=x - X, dJ=np.abs(J1 - J0) / J0)
    g1, c = out[1.0], out[2.0]
    refl, trans = g1['y'] < -3 * sig, g1['y'] > 3 * sig
    stuck = int((~(refl | trans)).sum())
    vph_vg = np.abs((wa * ratio / k0) * vg0 / CL ** 2 - 1).max()
    live = (g1['dJ'][refl] > 1e-9).mean() if refl.any() else 0.0
    ctrl = int((c['rr'] > 1e-9).sum())
    nrefl, ntr = int(refl.sum()), int(trans.sum())
    passed = bool(g1['rr'].max() <= 1e-9 and g1['mom'].max() <= 1e-9 and g1['kin'].max() <= 1e-9 and stuck == 0 and branch_ok(nrefl, ntr, N)
                  and vph_vg <= 1e-12 and ctrl >= 0.01 * N and live > 0.5)
    i = int(g1['rr'].argmax())
    return res_rec('R1', 'Ray-marched dispersive pulse on a body (lens force, L1)', passed, g1['rr'].max(), 1e-9, N, nrefl, ntr,
                   control=dict(draws_failing_closure_with_a_2x_lens_force=ctrl, needed='>= 1% of draws (residual > 1e-9 of S)'),
                   worst=f'draw {i}: omega/omega_0 {ratio[i]:.3g}, g {g[i]:.3g}, V {V[i]:.3g}, J {J0[i]:.3g}',
                   notes=[f'{nsteps} RK4 steps per draw; J + K_body closes to {g1["rr"].max():.2e} of S = J0 + K0 + J1 + K1 (run tolerance 1e-9); sum of L.kin1 steps vs the explicit change of P^2/2M: {g1["kin"].max():.2e}',
                          f'momentum a k + P: {g1["mom"].max():.2e} (structural: the two slopes are the same number with opposite signs)',
                          f'reflected {nrefl}, transmitted {ntr}, unresolved {stuck}; pulse energy changes by more than 1e-9 J in {live:.2f} of the reflected draws (the exchange is live); v_ph v_g = c^2 on the dispersion to {vph_vg:.1e}',
                          'a 2x-wrong lens force on the body fails the closure in the control column.  Left out: diffraction, 3D, pulses in cells (the closure is the point).  J scaled to 1e4-1e6 J and M to 1-10 kg so the J V/c exchange sits above roundoff'],
                   implicates='L3 lens force F = (J/omega) grad(omega)|_k / L1 on a moving medium / dispersion')


# ============================== R2  resonator ring-up (T9 / IR11) ==========================================================
def r2_ringup(seed=22, N=N_DRAWS):
    r = rng(seed)
    wr = 2 * np.pi * logu(r, 1e9, 1e11, N)
    alpha, vg = logu(r, 1e-3, 1.0, N), CL * r.uniform(0.05, 1.0, N)
    Qloss = L.q_loss(wr, alpha, vg)
    Qrad = logu(r, 1e1, 1e6, N)
    Ql = 1 / (1 / Qloss + 1 / Qrad)
    Pd = logu(r, 1e-3, 1e6, N)
    delta = wr / (2 * Ql) * r.uniform(-3, 3, N)
    Pin = L.p_in(Pd, Ql, delta, wr)
    tau = Ql / wr
    T = tau * logu(r, 0.05, 20, N)
    E0 = np.where(r.random(N) < 0.5, 0.0, Pin * tau * r.uniform(0, 2, N))
    ET = L.ring_E(E0, Pin, wr, Ql, T)
    xs, ws = np.polynomial.legendre.leggauss(64)
    t = T[:, None] / 2 * (xs + 1)
    sh = lambda x: x[:, None]
    Et = L.ring_E(sh(E0), sh(Pin), sh(wr), sh(Ql), t)
    intE = T / 2 * (Et * ws).sum(1)
    heat_q, pulse_q = intE * wr / Qloss, intE * wr / Qrad
    res, S = resid(E0, Pin * T, -ET, -heat_q, -pulse_q)
    rr = rel(res, S)
    chem, hbody, okf = L.draw_fuel(Pin * T, np.inf)
    fres, fS = resid(chem, -hbody, -Pin * T)
    Z = np.zeros(N)
    tell = np.abs(L.ring_E(Z, Pin, wr, Ql, tau) / (Pin * tau) - (1 - math.exp(-1))).max()
    Ess = L.ring_E(Z, Pin, wr, Ql, 60 * tau)
    steady = np.abs(Ess * wr / Qloss + Ess * wr / Qrad - Pin) / Pin
    dh, dp = ET * Ql / Qloss, ET * Ql / Qrad
    dump = np.abs(dh + dp - ET) / np.maximum(ET, 1e-300)
    Enl = E0 + Pin * T                                            # control: no loss row, the resonator only accumulates
    Etn = E0[:, None] + sh(Pin) * t
    intn = T / 2 * (Etn * ws).sum(1)
    cres, cS = resid(E0, Pin * T, -Enl, -intn * wr / Qloss, -intn * wr / Qrad)
    cr = rel(cres, cS)
    ctrl = int((cr > 1e-9).sum())
    detuned = Pin < 0.5 * Pd
    ok = bool(rr.max() <= 1e-9 and rel(fres, fS).max() <= 1e-12 and tell <= 1e-12 and steady.max() <= 1e-9 and dump.max() <= 1e-12
              and (Pin <= Pd * (1 + 1e-15)).all() and (chem >= Pin * T).all() and (dh >= 0).all() and (dp >= 0).all()
              and branch_ok(int(detuned.sum()), int((~detuned).sum()), N) and ctrl >= 0.01 * N)
    i = int(rr.argmax())
    return res_rec('R2', 'Resonator ring-up and jerk dump (T9, IR11)', ok, rr.max(), 1e-9, N, int(detuned.sum()), int((~detuned).sum()),
                   control=dict(draws_failing_closure_with_no_loss_row=ctrl, needed='>= 1% of draws (residual > 1e-9 of S)'),
                   worst=f'draw {i}: omega_r {wr[i]:.3g}, Q_L {Ql[i]:.3g}, T/tau {T[i] / tau[i]:.3g}',
                   notes=[f'drive energy + E_0 = E_r(T) + heat + pulses, losses by 64-point Gauss-Legendre quadrature of E(t) omega_r/Q: {rr.max():.2e} of S (tol 1e-9)',
                          f'ring-up tell: E(tau) = (1 - 1/e) E* for tau = Q_L/omega_r to {tell:.1e}; steady state P_loss + P_rad = P_in to {steady.max():.1e}; P_in <= P_drive; fuel P_in/eta_b >= P_in',
                          f'jerk dump: heat (Q_L/Q_loss) + pulses (Q_L/Q_rad) = E_r to {dump.max():.1e}, both >= 0.  The split of the dump by the loss ratio is the toy\'s reading (SQ11: the sheet says "dumps as heat and pulses" and gives no split)',
                          'refused column = draws detuned to P_in < P_drive/2'],
                   implicates='IR11 loss rows / P2 draw P_in/eta_b / T9 masked E_r')


# ============================== C9  Paid charging of a store (W_d, errata 1) ==============================================
def _wd_setup(r, n):
    wr = 2 * np.pi * logu(r, 1e9, 1e11, n)
    Qloss = L.q_loss(wr, logu(r, 1e-3, 1.0, n), CL * r.uniform(0.05, 1.0, n))
    Qrad, Qch = logu(r, 1e1, 1e6, n), logu(r, 1e1, 1e5, n)
    x = np.where(r.random(n) < 0.1, 0.0, r.uniform(-20, 20, n))
    return wr, Qloss, Qrad, Qch, x * wr / (2 * Qch)


def _gl_int(E0, Pin, wr, kt, T):
    """Integral of E_r(t) dt over a tick, 64-point Gauss-Legendre, with the exit rates written out by the caller (independent of l1_toy)."""
    xs, ws = np.polynomial.legendre.leggauss(64)
    t = T[:, None] / 2 * (xs + 1)
    col = lambda a: a[:, None]
    return T / 2 * (L.ring_E(col(E0), col(Pin), col(wr), col(wr / kt), t) * ws).sum(1)


def c9_tick(seed=31, N=N_DRAWS):
    """(a) closure of one tick, to the event tolerance; quadrature, control (undetuned Q_L), branches."""
    r = rng(seed)
    wr, Qloss, Qrad, Qch, dels = _wd_setup(r, N)
    kl, kr, G, kt = L.ring_rates(wr, Qloss, Qrad, Qch, dels)
    Ql = wr / kt
    Pd = logu(r, 1e-3, 1e6, N)
    Pin = L.p_in(Pd, Ql, wr / (2 * Ql) * r.uniform(-3, 3, N), wr)
    tau = 1 / kt
    T = tau * logu(r, 0.05, 20, N)
    E0 = np.where(r.random(N) < 0.5, 0.0, Pin * tau * r.uniform(0, 2, N))
    m, eta = logu(r, 0.01, 1.0, N), r.uniform(0.05, 1.0, N)
    sg = np.where(r.random(N) < 0.5, -1.0, 1.0)
    u = eta * (E0 + Pin * T - L.ring_E(E0, Pin, wr, Ql, T)) * G / kt / (m * L.E1)              # s^2 gained if the whole share were written
    br = r.random(N)
    near = (br < 0.3) & (u > 1e-9)                                                             # near the crack: the tick cuts at e_cap; needs room above the IR6 tolerance (1e-12 of e_cap)
    s0sq = np.where(near, np.maximum(L.RCAP - u * r.uniform(0.05, 0.95, N), 0.0),
           np.where(br < 0.45, 0.0, np.where(br < 0.8, np.minimum(logu(r, 0.01, 100, N) * u, 3.9), r.uniform(1.0, 3.6, N))))
    s0 = sg * np.sqrt(np.minimum(s0sq, L.RCAP * (1 - 1e-9)))                                   # a state within the crack tolerance of e_cap would already have cracked (IR6)
    d = L.store_tick(E0, Pin, wr, Qloss, Qrad, Qch, dels, T, s0, m, eta)
    chem, hbody, okf = L.draw_fuel(Pin * T, np.inf)
    share = r.dirichlet(np.ones(4), N)
    s3, hc = L.crack(d['s2'], 0.0, GEM, m, share)                                             # IR6 in the store's own cells
    Qc = hc.sum(1)
    ES0, ES2 = m * L.F(s0, 0.0, GEM), m * L.F(s3, 0.0, GEM)
    res, S = resid(chem, -hbody, -d['Er2'], E0, -ES2, ES0, -d['Qw'], -Qc, -d['loss'], -d['rad'])
    rr = rel(res, S)
    # independent: the three exits by quadrature of rate x E_r(t) with the Lorentzian written out here
    Gq = (wr / Qch) / (1 + (2 * Qch * dels / wr) ** 2)
    klq, krq = wr / Qloss, wr / Qrad
    I = _gl_int(E0, Pin, wr, klq + krq + Gq, T)
    qres = np.maximum.reduce([np.abs(Gq * I - d['dWw']), np.abs(klq * I - d['loss']), np.abs(krq * I - d['rad'])]) / np.maximum(np.abs(chem), 1e-300)
    # control: the reply's form, undetuned wr/Q_ch in the loaded Q while the store receives only the detuned rate
    ktm = klq + krq + wr / Qch
    Im = _gl_int(E0, Pin, wr, ktm, T)
    Em = L.ring_E(E0, Pin, wr, wr / ktm, T)
    cres, cS = resid(E0, Pin * T, -Em, -klq * Im, -krq * Im, -Gq * Im)
    ctrl = int((rel(cres, cS) > 1e-9).sum())
    cut, over = d['cracked'], (np.abs(d['s2']) > 1) & ~d['cracked']
    detuned = Gq < 0.5 * wr / Qch
    inc = np.abs(d['s2']) ** 2 - np.abs(s0) ** 2
    sel = ~cut & (inc > 1e-6 * np.abs(d['s2']) ** 2)
    cf = np.abs(inc - eta * d['dWu'] / (m * L.E1))[sel] / np.maximum(inc[sel], 1e-300)           # the sheet's closed form (e_dm dropped)
    ecap_ok = bool(((GEM['e1'] * d['s2'] ** 2 >= L.ECAP * (1 - 1e-12)) == cut).all() and (np.abs(s3[cut]) == 0).all() and (Qc[~cut] == 0).all())
    i = int(rr.argmax())
    ok = bool(rr.max() <= 1e-12 and qres.max() <= 1e-9 and (d['Qw'] >= 0).all() and (Pin <= Pd * (1 + 1e-15)).all() and (chem >= Pin * T).all()
              and (d['Er2'] >= 0).all() and ecap_ok and (np.abs(d['s2']) >= np.abs(s0) - 1e-15).all() and cf.max() <= 1e-4
              and min(int(detuned.sum()), int(over.sum()), int(cut.sum())) >= 0.01 * N and ctrl >= 0.01 * N)
    return res_rec('C9a', 'Paid charging, one tick (W_d, C37)', ok, rr.max(), 1e-12, N, int(cut.sum()), N - int(cut.sum()),
                   control=dict(draws_failing_closure_with_undetuned_Q_ch=ctrl, needed='>= 1% of draws (residual > 1e-9 of S)'),
                   worst=f'draw {i}: omega_r {wr[i]:.3g}, Q_ch {Qch[i]:.3g}, delta_s/halfwidth {2 * Qch[i] * dels[i] / wr[i]:.3g}, eta_w {eta[i]:.3g}, s0 {s0[i]:.3g}',
                   notes=[f'closure: P_in T/eta_b = body heat + dE_r + dE_S + Q_write + crack heat + loss heat + pulses, S = sum of |every term| incl. E_r and E_S before and after: {rr.max():.2e} of S (event tol 1e-12)',
                          f'independent: store share, loss heat and pulses by 64-point quadrature of rate x E_r(t), Lorentzian written out in the check: {qres.max():.2e} of the fuel (tol 1e-9)',
                          f'Q_write >= 0 on all; P_in <= P_drive; remainder left in E_r >= 0; e_1 s^2 = e_cap exactly on the {int(cut.sum())} cut ticks and IR6 empties the store (heat in {share.shape[1]} cells, L.crack); s\' vs the sheet\'s closed form s^2 + eta dW_d/(m e_1) (the e_dm term is the only difference): worst relative {float(cf.max()):.1e} on {int(sel.sum())} draws',
                          f'branches: detuned (Gamma_ch < half resonant) {int(detuned.sum())}, overcharge |s\'| > 1 without crack {int(over.sum())}, cut at e_cap {int(cut.sum())}; refused column = cut ticks',
                          'addendum 4: gamma_ch reads the detuning against omega_store (ws, default omega_r) and takes a peak multiplier strength (default 1.0); every draw here is self-resonant, so the numbers are the same as before the change, and the omega_r != omega_store case is the LineConversion test (test_l1_toy.py), not a C9 draw',
                          'CONTROL: the loaded Q built from the undetuned omega_r/Q_ch (reply 13 as written) while the store receives Gamma_ch(delta_s): E_r drains faster than the exits receive, the difference has no owner'],
                   implicates='IR11 loaded Q and P_to_store (one detuned rate), IR5 driven row, IR6, P2 draw')


def c9_saturation(seed=32, N=2000, nstep=400):
    """(b) saturation where eta_w P_to_store = P_leak: leak-active gem (T 450-700 K, B = 0, target 0), resonator at steady state."""
    r = rng(seed)
    wr, Qloss, Qrad, Qch, dels = _wd_setup(r, N)
    kl, kr, G, kt = L.ring_rates(wr, Qloss, Qrad, Qch, dels)
    m, eta = logu(r, 0.01, 1.0, N), r.uniform(0.3, 1.0, N)
    Tg = r.uniform(450, 700, N)
    Gam = L.leak_rate(np.full(N, 0.5), 0.0, Tg, GEM)[0]
    dt = 0.05 / Gam
    st = np.where(r.random(N) < 0.25, r.uniform(1.05, 1.6, N), r.uniform(0.1, 0.95, N))
    Cc = np.where(st > 1, GEM['e1'], GEM['e1'] + GEM['edm'])
    Pleak = 2 * m * Gam * Cc * st ** 2                                                      # continuous leak power at the target charge
    Pin = Pleak * kt / (eta * G)
    Est = Pin / kt
    s = np.zeros(N)
    for _ in range(nstep):
        sprev = s
        d = L.store_tick(Est, Pin, wr, Qloss, Qrad, Qch, dels, dt, s, m, eta)
        s2, Q, th = L.store_step(d['s2'], 0.0, Tg, dt, GEM)
        s = s2
    written, leaked = eta * d['dWu'], m * Q
    bal = np.abs(written - leaked) / written
    still = np.abs(np.abs(s) - np.abs(sprev)) / np.abs(s)
    cont = np.abs(np.abs(d['s2']) - st) / st
    x = Gam * dt
    ok = bool(bal.max() <= 1e-9 and still.max() <= 1e-9 and cont.max() <= 3 * x.max() and (np.abs(d['s2']) < np.sqrt(L.RCAP)).all() and not d['cracked'].any())
    return res_rec('C9b', 'Paid charging, saturation (eta_w P_to_store = P_leak)', ok, bal.max(), 1e-9, N, int((st > 1).sum()), int((st <= 1).sum()),
                   worst=f'draw {int(bal.argmax())}: T_gem {Tg[bal.argmax()]:.4g} K, target s {st[bal.argmax()]:.3g}',
                   notes=[f'{nstep} ticks of Gamma_leak dt = {x.max():.2g} each, drive then L.store_step leak: energy written eta_w dW_d = energy booked by the leak in the converged tick: {bal.max():.2e} relative (tol 1e-9); s unchanged over the last tick: {still.max():.1e}',
                          f'continuous prediction eta_w P_to_store = P_leak(s) (target charge s*) vs the converged charge: {cont.max():.2e} relative; it differs only by the step size (tolerance 3 Gamma dt = {3 * x.max():.2g}; the exact discrete fixed point has the factor 1 - exp(-2 Gamma dt) in place of 2 Gamma dt)',
                          f'leak time at E_b0/kT = 40 and 300 K is {1e-9 * math.exp(40):.3g} s: only a leak-active store saturates below the crack; refused column = overcharge targets (|s| > 1, {int((st > 1).sum())} draws)'],
                   implicates='IR5 leak alongside the drive (saturation law)')


def c9_crack(seed=33, N=2000, kmax=400):
    """(c) overcharge then IR6 crack as a heat dump: driven tick after tick from s = 0 at 300 K (leak neglected, see (b))."""
    r = rng(seed)
    wr, Qloss, Qrad, Qch, dels = _wd_setup(r, N)
    kl, kr, G, kt = L.ring_rates(wr, Qloss, Qrad, Qch, dels)
    m, eta = logu(r, 0.01, 1.0, N), r.uniform(0.05, 1.0, N)
    tau = 1 / kt
    T = tau * r.uniform(0.5, 5, N)
    ntar = r.uniform(8, 60, N)
    Pin = m * L.ECAP / (eta * (G / kt) * T * ntar)
    Er, s = np.zeros(N), np.zeros(N)
    alive = np.ones(N, bool)
    chem_t, body_t, loss_t, rad_t, Qw_t, wr_t, Qc_t = (np.zeros(N) for _ in range(7))
    over, ncrack, nticks, remainder_ok = np.zeros(N, bool), np.zeros(N, int), np.zeros(N, int), True
    for _ in range(kmax):
        if not alive.any():
            break
        d = L.store_tick(Er, Pin, wr, Qloss, Qrad, Qch, dels, T, s, m, eta)
        chem, hbody, _ = L.draw_fuel(Pin * T, np.inf)
        s3, hc = L.crack(d['s2'], 0.0, GEM, m, np.full((N, 1), 1.0))
        a = alive
        chem_t += np.where(a, chem, 0)
        body_t += np.where(a, hbody, 0)
        loss_t += np.where(a, d['loss'], 0)
        rad_t += np.where(a, d['rad'], 0)
        Qw_t += np.where(a, d['Qw'], 0)
        wr_t += np.where(a, eta * d['dWu'], 0)
        Qc_t += np.where(a, hc.sum(1), 0)
        over |= a & (np.abs(d['s2']) > 1) & ~d['cracked']
        ncrack += (a & d['cracked']).astype(int)
        nticks += a.astype(int)
        remainder_ok &= bool((~(a & d['cracked']) | (d['Er2'] >= 0)).all())
        Er = np.where(a, d['Er2'], Er)
        s = np.where(a, s3, s)
        alive = a & ~d['cracked']
    res, S = resid(chem_t, -body_t, -Er, -m * L.F(s, 0.0, GEM), -Qw_t, -Qc_t, -loss_t, -rad_t)
    rr = rel(res, S)
    ramp = rel(np.abs(Qc_t - wr_t), np.maximum(Qc_t, 1e-300))
    ok = bool(not alive.any() and (ncrack == 1).all() and over.mean() >= 0.99 and rr.max() <= 1e-9 and ramp.max() <= 1e-9 and (s == 0).all() and remainder_ok)
    return res_rec('C9c', 'Paid charging, overcharge then crack', ok, rr.max(), 1e-9, N, N, N,
                   worst=f'draw {int(rr.argmax())}: {int(nticks[rr.argmax()])} ticks, eta_w {eta[rr.argmax()]:.3g}',
                   notes=[f'{N} gems driven from s = 0 to the crack in {int(nticks.min())}-{int(nticks.max())} ticks (mean {nticks.mean():.1f}); every run ends in exactly one crack: {bool((ncrack == 1).all())}; runs that pass |s| = 1 into overcharge before the crack: {int(over.sum())} of {N} (need >= 99%)',
                          f'whole-run fuel closure (fuel = body heat + E_r + write heat + crack heat + loss heat + pulses; the store ends empty): {rr.max():.2e} of S (tol 1e-9)',
                          f'crack heat (L.crack, summed over the gem cells) = sum of the written energies eta_w dW_d over the ramp: {ramp.max():.2e} relative (tol 1e-9): the crack dumps exactly what was written, the loss rows own the rest; the cut tick leaves its undrawn remainder in E_r (>= 0 on all); no draw after the crack (store gone, s = 0)',
                          'refused and paid columns = runs'],
                   implicates='IR6 crack after paid overcharge; cut at e_cap; remainder stays in E_r (ASSUMED)')


def c9(seed=31, N=N_DRAWS):
    parts = [c9_tick(seed, N), c9_saturation(), c9_crack()]
    ok = all(p['passed'] for p in parts)
    notes = [f"[{p['id']}] {'PASS' if p['passed'] else 'FAIL'} resid {p['resid']:.2e} (tol {fmt(p['tol'])}): " + p['notes'][0] for p in parts]
    for p in parts:
        notes += [f"[{p['id']}] {x}" for x in p['notes'][1:]]
    a = parts[0]
    return res_rec('C9', 'Paid charging of a store (W_d, errata 1)', ok, a['resid'], 1e-12, a['draws'], a['refused'], a['paid'], control=a['control'],
                   worst=a['worst'], notes=notes, implicates=a['implicates'], parts={p['id']: p['passed'] for p in parts})


# ============================== C10  Two-leg reversal of a store (errata v1.5.2 item 2) =====================================
def _fcf(s):
    """The contact gem's F per kg at B = 0, written out here (not L.F): (e_1 + e_dm) s^2 up to |s| = 1, e_1 s^2 + e_dm above."""
    return np.where(np.abs(s) <= 1, (GEM['e1'] + GEM['edm']) * s * s, GEM['e1'] * s * s + GEM['edm'])


def _fcf_inv(u):
    return np.where(u <= GEM['e1'] + GEM['edm'], np.sqrt(u / (GEM['e1'] + GEM['edm'])), np.sqrt(np.maximum(u - GEM['edm'], 0.0) / GEM['e1']))


def _c10_fail(d, s0, m, eta, share):
    """Per-draw failure of one reversal against addendum 3 (a), (b), (c): ledger closure 1e-12 S, Q_1 equals the independent m F(s_0) (1e-9 S), zero return."""
    s2, hc = L.crack(d['s2'], 0.0, GEM, m, share)
    ch = hc.sum(1)
    ES0, ES2 = m * _fcf(s0), m * _fcf(s2)
    res, S = resid(-d['Wd'], d['returned'], ES2, -ES0, d['Q1'], d['Q2'], ch)
    rr = rel(res, S)
    q1 = np.abs(d['Q1'] - m * _fcf(s0)) / np.maximum(np.abs(d['Q1']) + m * _fcf(s0), 1e-300)
    return (rr > 1e-12) | (q1 > 1e-9) | (d['returned'] != 0), rr, s2, ch, ES0, ES2


def c10(seed=41, N=N_DRAWS):
    r = rng(seed)
    m, eta = logu(r, 0.01, 1, N), r.uniform(0.05, 1, N)
    s0 = r.choice([-1.0, 1.0], N) * r.uniform(0.01, 1.9, N)
    share = r.dirichlet(np.ones(6), N)
    Woff = logu(r, 1e-4, 1.5, N) * m * (ECAP + GEM['edm']) / eta
    d = L.reverse_store(s0, Woff, m, eta)
    bad, rr, s2, ch, ES0, ES2 = _c10_fail(d, s0, m, eta, share)
    cut = d['cracked']
    # (b) independent values: the new-sign root, the cut branch at e_cap with crack heat m F(s_cap) = eta W_d
    root = -np.sign(s0) * _fcf_inv(eta * d['Wd'] / m)
    ok_root = bool((np.abs(d['s2'][~cut] - root[~cut]) <= 1e-9 * np.abs(root[~cut])).all()
                   and (np.abs(np.abs(d['s2'][cut]) - np.sqrt(RCAP)) <= 1e-12).all()
                   and (np.abs(ch[cut] - eta[cut] * d['Wd'][cut]) <= 1e-9 * np.abs(ch[cut] + ES0[cut])).all()
                   and (np.abs(L.F(s2, 0.0, GEM)[cut] * m[cut]) == 0).all())
    # (c) signs, zero return, remainder, new sign
    S1 = np.abs(d['Q1']) + np.abs(d['Q2'])
    ok_sign = bool((d['Q1'] >= 0).all() and (d['Q2'] >= -1e-12 * S1).all() and (ch >= 0).all() and (d['returned'] == 0).all()
                   and (d['remainder'] >= -1e-12 * Woff).all() and (np.sign(d['s2'][~cut]) == -np.sign(s0[~cut])).all())
    # (d) closed hysteresis cycle s0 -> -s1 -> s0
    s1 = r.uniform(0.01, 1.9, N)
    W1 = m * _fcf(s1) / eta
    a = L.reverse_store(s0, W1, m, eta)
    W2 = m * _fcf(s0) / eta
    b = L.reverse_store(a['s2'], W2, m, eta)
    fuel, heat = a['Wd'] + b['Wd'], a['Q1'] + a['Q2'] + b['Q1'] + b['Q2']
    resc, Sc = resid(fuel, -heat, -(m * _fcf(b['s2']) - ES0))
    rc = rel(resc, Sc)
    ok_cycle = bool(rc.max() <= 1e-9 and (np.abs(b['s2'] - s0) <= 1e-9 * np.abs(s0)).all() and (fuel >= 0).all() and (np.abs(fuel - heat) <= 1e-9 * Sc).all()
                    and (~a['cracked']).all() and (~b['cracked']).all())
    # (e) controls: leg 1 returns its energy (no heat), and returns it AND books it as heat
    dc1 = dict(d, returned=d['Q1'], Q1=0.0 * d['Q1'])
    dc2 = dict(d, returned=d['Q1'])
    f1 = int(_c10_fail(dc1, s0, m, eta, share)[0].sum())
    f2 = int(_c10_fail(dc2, s0, m, eta, share)[0].sum())
    n_over, n_small_eta, n_near0 = int((np.abs(s0) > 1).sum()), int((eta < 0.2).sum()), int((np.abs(s0) < 0.05).sum())
    ok = bool(not bad.any() and rr.max() <= 1e-12 and ok_root and ok_sign and ok_cycle and f1 >= 0.01 * N and f2 >= 0.01 * N
              and min(int(cut.sum()), n_over, n_small_eta, n_near0) >= 0.01 * N)
    i = int(rr.argmax())
    return res_rec('C10', 'Two-leg reversal of a store (errata v1.5.2 item 2)', ok, rr.max(), 1e-12, N, int(cut.sum()), N - int(cut.sum()),
                   control=dict(needed='>= 1% of draws each', draws_failing_when_leg1_returns_its_energy=f1, draws_failing_when_leg1_returns_and_books_heat=f2),
                   worst=f'draw {i}: s0={s0[i]:.4g}, eta={eta[i]:.3g}, m={m[i]:.3g}, Q1={d["Q1"][i]:.4g}, W_d={d["Wd"][i]:.4g}',
                   notes=[f'ledger -W_d + returned + E_S\' - E_S + Q_1 + Q_2 + crack heat = 0 (E_S from the check\'s own closed form): {rr.max():.2e} of S on {N} reversals; Q_1 = m F(s_0) (independent) to 1e-9; energy returned to the resonator is exactly 0 on every draw',
                          f'branches: overcharged s_0 (|s_0| > 1) {n_over}, leg 2 cut at e_cap with IR6 {int(cut.sum())} (refused column = cut), eta_w < 0.2 {n_small_eta}, |s_0| < 0.05 {n_near0}',
                          f'closed hysteresis cycle s_0 -> -s_1 -> s_0: fuel = heat to {rc.max():.2e} of S, fuel >= 0 (the loop loss is the two erasures plus the write heat); store returns to s_0 to 1e-9',
                          'independent values: new-sign root, cut branch at e_cap with crack heat m F(s_cap) = eta_w W_d: ' + str(ok_root) + '; signs, zero return, remainder >= 0: ' + str(ok_sign)],
                   implicates='the reversal law (errata v1.5.2 item 2) / T5 and IR5 booking; the IR5 barrier is not read here (passive relaxation only)',
                   parts=dict(closure=bool(rr.max() <= 1e-12), values=ok_root, signs=ok_sign, cycle=ok_cycle, controls=bool(f1 >= 0.01 * N and f2 >= 0.01 * N)))


CHECKS = [c1, c2, c3, c4, c5, c6, c7, c8, g2a, g2b, g2c, g2d, g2e, g2f, g2g, r1_ray, r2_ringup, c9, c10]


# ============================== report ====================================================================================
SHEET_QUESTIONS = [
 ("SQ1", "[CLOSED by errata 2, v1.5.1: v_e = v + p/(2M)] M-2 / section 2: 'solved in the face's rest frame and transformed back' does not say how a pulse's energy and momentum transform, nor which velocity is the face's when the face recoils.  Toy reading: the face frame is the MEAN velocity v + p/(2M) during the impulse; there the Doppler-shifted pulse J(1-u1) splits by energy into R_F, T_F, A_F; lab energies E'/(1+u1), E'/(1-u2); pulse momentum E/v_ph.  With that reading the split closes energy EXACTLY with no free parameter (C2).  The first pass of the toy used a free scale to force closure, which was circular and is gone.  The sheet needs this one line (mean velocity; momentum E/v_ph in every frame; R_F a fraction of energy)."),
 ("SQ2", "L1 launch: the sheet says a launch is NOT refusable and asserts R > 0; PASS_RULE_M2 C3 says R < 0 is REFUSED.  The toy refuses (the source cannot emit).  One of the two texts should change."),
 ("SQ3", "T5 / G2c: the printed 's = 1.4e-8 at 65 microtesla' and '7.3e-5 at 0.35 T' are 1.354e-8 and 7.2917e-5 from the sheet's own IR5 law (B_c0 = 4800 T): 3.3e-2 and 1.1e-3 relative.  Literal pass rule 1e-3: FAIL.  Either the digits or a constant of the gem class is off; the law is internally consistent.  Also G2c's 'stays at 1.4e-8' can only mean 'never above s*(T)' (at 300 K the target is 1.68e-8)."),
 ("SQ4", "IR5 'theta, the largest fraction in (0,1] with Q >= 0' is exact only while F is one parabola; across the |s| = 1 clip kink F is piecewise and not convex when 2 e_dm exceeds the Zeeman slope, so 'largest' is not unique.  The toy takes the closed form from the local parabola and halves until Q >= 0 on the true F."),
 ("SQ5", "[CLOSED by errata 1, v1.5.1: W_d through the resonant load channel; C9] IR5 driven writing: the sheet gives Q = W_d - dF but no law for W_d.  The toy uses a driver of efficiency eta <= 1.  Which loss law is meant is open; it enters no pass condition except Q >= 0."),
 ("SQ6", "T7 draw rule: 'a credit takes the largest W' <= W_max' (current at j_c A_wire, B9) has no value in the sheet.  The toy draws a headroom of 0-5% above the start (C5) and 5% (G2b).  Credit headroom is arbitrary until B9 gives a number; the no-gain results hold for any W_max but the size of the credits does not."),
 ("SQ7", "IR6 / G2e: 'pumps no neighbour store beyond that neighbour's own input' needs a rule for where crack heat goes.  Toy: a fraction warms the next gem (c_p 800 J/kg/K); a gem pushed past T_c relaxes passively (Q >= 0).  The sheet should say crack heat reaches neighbours only as heat (P1 cell pool), never as a field."),
 ("SQ8", "C3 rule text 'abs(H - R) <= 1e-12 J': read as 1e-12 times the pulse energy J.  The literal absolute reading cannot hold for J = 1e6 J in float64 (roundoff 1e-10 J).  The report prints both."),
 ("SQ9", "G2g / L3: the 'closed lap' is read as: gem dragged out and back by an agent with the coil held fixed (net work 0); for a free coil the agent work equals the coil's kinetic gain plus the change in E_X.  The sheet does not say whether the coil must also return."),
 ("SQ10", "[CLOSED by errata 3, v1.5.1: E_pair = k W^2, quench heat E_pair + E_surg; C7] T7 quench: E_pair = kp (W^2 - W_th^2) is relative to W_th.  'W goes to 0 and E_pair, E_surg go to heat' closes if the masked term is simply absent below W_th; if E_pair(0) is read off the formula, the heat must be E_pair + kp W_th^2 (the offset is real energy kp W_th^2 in the ring's field).  The sheet should say which."),
 ("SQ11", "IR11: 'an aim jerk detunes it: E_r dumps as heat and pulses' gives no split.  The toy splits by the loss ratio Q_L/Q_loss : Q_L/Q_rad (the two exits of the same ring-down)."),
]
FINDINGS = [
 "LEVEL 1 FINDING A (T5 printed numbers; RESOLVED by the v1.5.1 errata, which print 1.354e-8 and 7.29e-5): the sheet prints s = 1.4e-8 (65 uT) and 7.3e-5 (0.35 T); the IR5 law with the gem constants gives 1.354e-8 and 7.2917e-5 (3.3e-2 and 1.1e-3 relative).  The rule's 1e-3 is not met; the toy was NOT adjusted (the first pass had substituted half a unit of the last digit, which was a loosened threshold).  Fix at the sheet: print 1.35e-8 and 7.29e-5, or correct the constant.",
 "LEVEL 1 FINDING B (M-2 finite mass): section 2 does not define the face frame for a recoiling face.  At M = infinity the sheet's split closes exactly (verified with no free parameter).  At finite M closure needs the mean velocity ve = v + p/(2M); this is a reading, and it matches the closed-form reflection rule to 1e-9 (R_F = 1 limit).  C2 therefore passes under a stated reading, not under the sheet's words (SQ1).",
 "LEVEL 1 FINDING C (T7 quench offset): E_pair is relative to W_th; the quench booking is ambiguous by kp W_th^2 (SQ10).",
 "LEVEL 1 FINDING D (launch refusal): sheet and rule disagree on whether R < 0 refuses (SQ2).",
 "LEVEL 1 FINDING F (v1.5.2, ring state): T7 fixes K_rim at opening, so E_surg is state of the ring; after a drain (or a creep step) it is not tension x W of the current W.  The toy passes E_surg to L.break_ring as the number paid at opening; the quench path still uses tension x W of the ring's W because C7's draws never drain first.  The ring record needs E_surg (or K_rim) as its own number (notes 12.9).  Not a new dial.",
 "LEVEL 1 FINDING G (v1.5.2, erasure rate): leg 1 of a reversal (and so a discharge) has no coercive field or rate in the sheet: an opposite-sign drive of any size erases a stored gem in one step.  The release is bounded by the stored energy (never above what was pumped in), so C146 (i) holds, but it is a bomb on command at tick resolution.  Reading the IR5 barrier for the opposite direction would be a sheet change (notes 12.8).",
 "LEVEL 1 FINDING E (W_max has no value): the T7 credit rule needs W_max from B9; closed-cycle no-gain holds for every W_max tried, but G2a-style credit headroom is unanchored (SQ6).",
]
LIMITS = [
 "C2: the energy row is a result (the face solve never calls kin1) under the SQ1 midpoint reading; the momentum row is structural (p is defined by momentum).  What C2 cannot show is that the sheet's WORDS fix the finite-M rule: it does not (finding B).",
 "C4: the energy rows (cell, pulse, pool heat, payer) come from L.transition and sum to zero by its construction; the independent tests are the entropy sum, the shifted melting point and Carnot.  A transition without the pulse term fails the entropy row (test_mutation).",
 "C6: Q = F(s) - F(s') is the heat by definition, so the passive energy rows are exact; the substance is the limiter theta (Q >= 0), |s| <= 1, the leak rate and the T5 numbers (which failed before the v1.5.1 errata, finding A).",
 "C7 and G2e: heat is deposited by L.quench / L.crack into cells and compared with the pre-state terms and the post-state terms (C7) or with the stepwise paid write-ramp (G2e); a quench that leaves E_surg or a crack that leaves 10% of the store fails (test_mutation).  They cannot detect a wrong value of E_pair or e_cap, only wrong booking.",
 "G2b: W <= Carnot follows from W = eps x exergy with eps <= 1; the substance is that the doorway books the packet's own enthalpy and the ring only the height toll, which the control breaks.",
 "C1: the 'implicit Ohm' form makes Joule heat d^2/kappa exact per face; the test is that the drive and the heat include pi_p (the control omits it and double counts).",
 "R1: the momentum row is structural; the energy row tests the lens force and RK4 only to 1e-9 of S, so the p^2/2M term of kin1 (5e-12 of J at these scales) is not seen there (C2, C3, C5, C8, G2g see it).  Pulses are rays in 1D: no cells, no diffraction.",
 "C10: Q_1 = m F(s_0) is the definition of the erasure heat, so the ledger rows close by construction; the independent parts are the E_S terms written out in the check, the new-sign root, the exact zero return and the closed-cycle identity fuel = heat = m (F(s_0) + F(s_1))/eta_w.  The two controls (and three mutations in the tests) are what show it can see a returned or mis-booked erasure.  It cannot show that the erasure should be free of a coercive threshold (finding G).",
 "C7 hand close: drain work and break heat are books of one E_pair; the check cannot tell whether a real hand drain is slow enough to be work (the sheet says the mage pays the pace) and has no loss law for the load.",
 "R2: the exact ring-up solution is checked against an independent loss quadrature; it tests the booking of IR11, not whether the Q values are right.",
 "Anchor flux creep (IR9) is modelled as W falling in whole quanta by Anderson-Kim; U_0 has no sheet value (c is drawn).  The result is only that creep cannot raise E_pair.",
 "Not tested anywhere: planet and near-field momentum (OQ36), Q_ij and knots, P4 chemistry, spin sector T6, hiss, diffraction, 3D.  No pulse-in-cells ray march.",
]
DEV_LOG = [
 "FIX ROUND 1 (after a sceptic's review of the first pass).  What changed and why:",
 "C2: the first pass chose one scale on both outgoing pulses so that energy closed (tautological).  face() now uses the midpoint velocity and never sees kin1; closure is checked against kin1.  Added a Fermi chain of bounces and the reflection-limit cross-check.",
 "One impulse law: kin1 (core) is used by face checks, door anchors, the cart, the coil, the Fermi chain and the ray; the first pass hand-coded p.v + p^2/2M in several places.",
 "C7 / G2e / C4: the first pass set heat equal to the terms it then 'checked'.  Heat now comes from L.quench / L.crack / L.transition and is compared with independent evaluations (post-state terms, stepwise write ramp, entropy).",
 "C6: the T5 numbers are compared at the rule's literal 1e-3 (the first pass had loosened to half a unit of the last digit).  The failure was reported as a Level 1 finding and is resolved by the v1.5.1 errata.",
 "Scope added (addendum): R1 ray-marched dispersive pulse, R2 resonator ring-up and jerk dump, T8 fuel chain (C8), IR9 creep and random W_max (C5).",
 "Size: split into l1_toy.py (core laws) and l1_toy_checks.py (drivers) as the rule requires; one statement per line.",
 "v1.5.2 ROUND (2026-12-05): addendum 3 written first, then core laws L.reverse_store, L.drain_ring, L.break_ring (L.quench now = gate + break_ring, one booking), checks C10 and the C7 hand-close block, tests incl. 5 mutations.  One toy bug found by running: RCAP not imported into the drivers (NameError), fixed before any result was read.  Nothing tuned.",
 "Earlier toy bugs fixed in the first pass, each on evidence: C5 loop tests started at a non-integer W; C6 overcharge draws that relax through |s| = 1; C1 root bracket and reservoirs; G2c control threshold; G2d control class; G2e per-gem bound; G2g kinetic differences (now L1 form).",
]


def code_size(path):
    n, in_doc = 0, False
    for line in open(path):
        st = line.strip()
        odd = st.count('"""') % 2 == 1
        if in_doc or odd:
            if odd:
                in_doc = not in_doc
            continue
        if st and not st.startswith('#'):
            n += 1
    return n


def fmt(x):
    return f'{x:.3g}' if isinstance(x, float) else str(x)


def main(out_dir=None):
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = out_dir or os.path.join(here, '..', 'results', 'magicL', 'M2')
    os.makedirs(out_dir, exist_ok=True)
    results, t0 = [], time.time()
    for fn in CHECKS:
        t1 = time.time()
        r = fn()
        r['secs'] = time.time() - t1
        results.append(r)
        print(r['id'], 'PASS' if r['passed'] else 'FAIL', f"{r['resid']:.2e}", f"{r['secs']:.1f}s", flush=True)
    nc, nk = code_size(os.path.join(here, 'l1_toy.py')), code_size(os.path.join(here, 'l1_toy_checks.py'))
    fails = [r for r in results if not r['passed']]
    lines = ['# M-Lab 2 report: the Level 1 GENERIC toy (sheet v1.5.3), fix round 1, the v1.5.1 round, the v1.5.2 round and the v1.5.3 round', '',
             f'Run {time.strftime("%Y-%m-%d %H:%M")}, {time.time() - t0:.0f} s, numpy {np.__version__}.  Core `lab/magicL/l1_toy.py`, drivers `lab/magicL/l1_toy_checks.py`, tests `lab/magicL/test_l1_toy.py`, pass rule `lab/magicL/PASS_RULE_M2.txt` (not edited), `PASS_RULE_M2_addendum_2026-12-02.txt` and `PASS_RULE_M2_addendum2_2026-12-02.txt` (C9, written before C9 was coded) and `PASS_RULE_M2_addendum3_2026-12-05.txt` (C10 and the C7 hand close, written before both were coded) and `PASS_RULE_M2_addendum4_2026-12-06.txt` (the Lorentzian denominator omega_store and the line-to-resonance conversion, written before the change was coded).', '']
    if fails:
        verdict = ('REFUTES-a-law (the sheet text, not the physics) for: ' + ', '.join(r['id'] + ' ' + ', '.join(k for k, v in r['parts'].items() if not v) for r in fails)
                   + '.  Every other check passes under its stated reading.  UNCLEAR: C2 at finite mass (the sheet does not fix the face frame, finding B), G2c/C5 credit size (W_max, finding E), R1 and R2 are 1D/closure checks only.')
    else:
        verdict = 'SUPPORTS the closures that were built (see "What a pass can and cannot show"); UNCLEAR for the items listed there'
    lines += [f'**Verdict: {verdict}**', '', 'SUPPORTS here means only that the listed closures, signs and refusals hold; it does not mean the sheet is complete (see Level 1 findings).', '',
              '## Summary', '', '| Check | Result | Max residual | Tolerance | Draws | Refused | Paid | Control |', '|---|---|---|---|---|---|---|---|']
    for r in results:
        c = r['control']
        cs = '-' if not c else '; '.join(f'{k} {fmt(v)}' for k, v in c.items() if k != 'needed')
        lines.append(f"| {r['id']} {r['title']} | {'PASS' if r['passed'] else 'FAIL'} | {r['resid']:.2e} | {fmt(r['tol'])} | {r['draws']} | {r['refused']} | {r['paid']} | {cs} |")
    lines += ['', f'Size: l1_toy.py (core laws) {nc} code lines, l1_toy_checks.py (drivers, report) {nk} code lines; comments, blanks and docstrings excluded, one statement per line.  The rule aimed at 150-300 for the whole simulator and said to split above 300: the core laws are within it, the drivers hold the draws, ledgers, controls and scope checks.', '']
    for r in results:
        lines += [f"## {r['id']}  {r['title']}  -  {'PASS' if r['passed'] else 'FAIL'}", '',
                  f"- max residual {r['resid']:.3e} against tolerance {fmt(r['tol'])}; draws {r['draws']}; refused {r['refused']}; paid {r['paid']}; {r['secs']:.1f} s",
                  f"- worst draw: {r['worst']}"]
        if r['parts']:
            lines.append('- sub-results: ' + ', '.join(f'{k} {"PASS" if v else "FAIL"}' for k, v in r['parts'].items()))
        if r['control']:
            lines.append(f"- control (breaks the law on purpose): {r['control']}")
        lines += [f'- {n}' for n in r['notes']]
        lines += [f"- term or law implicated if this fails: {r['implicates']}", '']
    c9r = next(r for r in results if r['id'] == 'C9')
    c5r, c7r = next(r for r in results if r['id'] == 'C5'), next(r for r in results if r['id'] == 'C7')
    lines += ['## v1.5.1 (errata 2026-12-02: reply 13 Q1-Q3, Q5)', '',
              f"- **C9 paid charging (W_d, errata 1): {'PASS' if c9r['passed'] else 'FAIL'}.**  One-tick closure of the fuel (body heat + dE_r + dE_S + write heat + crack heat + loss heat + pulses) {c9r['resid']:.2e} of S (event tolerance 1e-12) on {c9r['draws']} draws; sub-checks {c9r['parts']}.  The control that builds the loaded Q from the undetuned omega_r/Q_ch fails closure (> 1e-9 of S) in {c9r['control']['draws_failing_closure_with_undetuned_Q_ch']} of {c9r['draws']} draws; two mutation tests (undetuned rate law, no write heat) fail C9 in test_l1_toy.py.",
              f"- **E_pair, whole-energy form (errata 3): C5 {'PASS' if c5r['passed'] else 'FAIL'} ({c5r['resid']:.2e}), C7 {'PASS' if c7r['passed'] else 'FAIL'} ({c7r['resid']:.2e}).**  C7 quench heat = E_pair(W) + E_surg = the cost of opening, no mask, W_max = floor(L j_c A/Phi_0M) (illustration 1.87e12); C5 reads the drawable energy E_pair(W) - E_pair(W_th).  Mutation: the old form k (W^2 - W_th^2) fails C7.",
              "- **Frame (errata 2):** C2's docstring states v_e = v + p/(2M); the C2 closure and the R_F = 1 reflection limit are that statement (no new check).",
              "- **Open from this round:** the cut tick of C9 leaves the undrawn remainder in E_r (ASSUMED here, the sheet does not say); C6 now compares against the v1.5.1 printed digits (1.354e-8, 7.29e-5) at the literal 1e-3 and passes (finding A resolved)'s literal 1e-3, so its printed-digits part still FAILs; the sheet now prints 1.35e-8 and 7.29e-5 (errata 5), 3-digit roundings of 1.354e-8 and 7.2917e-5, which are 3.0e-3 and 2.3e-4 off (the first would still miss the rule's 1e-3): unchanged here because no threshold of the rule may move.", '']
    c10r = next(r for r in results if r['id'] == 'C10')
    hcn = next((n for n in c7r['notes'] if n.startswith('hand close')), '')
    lines += ['## v1.5.2 (errata 2026-12-05: reply 14 section 3, answers 1-4)', '',
              f"- **C10 two-leg reversal (errata item 2): {'PASS' if c10r['passed'] else 'FAIL'}.**  Closure per reversal (-W_d + returned + dE_S + Q_1 + Q_2 + crack heat, E_S from the check's own closed form) **{c10r['resid']:.2e}** of S (event tolerance 1e-12) on {c10r['draws']} draws; sub-results {c10r['parts']}.  Controls: leg 1 returning its energy fails in {c10r['control']['draws_failing_when_leg1_returns_its_energy']} draws, returning it and also booking it as heat in {c10r['control']['draws_failing_when_leg1_returns_and_books_heat']} of {c10r['draws']}.  Three mutations (skip leg 1, an efficiency on the erasure, leg 1 returns its energy) fail C10 in test_l1_toy.py.",
              f"- **C7 drain then break (errata item 3): {'PASS' if c7r['passed'] else 'FAIL'}** ({c7r['parts']}).  " + hcn,
              "- Item 1 (the store's resonance in `magic_lines`) and item 4 (the e_cap cut leaves the remainder in E_r, already in C9) are sheet and column changes; the toy keeps omega_store and Q_ch as arguments of store_tick, so no new check.", '']
    lines += ['## v1.5.3 (errata 2026-12-06: reply 15 catch 4 and answer 7)', '',
              f"- **gamma_ch, the Lorentzian's denominator (addendum 4): C9 {'PASS' if c9r['passed'] else 'FAIL'}, closure {c9r['resid']:.2e} of S (event tolerance 1e-12), sub-checks {c9r['parts']}.**  The detuning is now read against omega_store, so f_lo and f_hi stay the half-maximum edges when an external cavity has omega_r != omega_store; strength is a dimensionless multiplier on the peak rate, 1.0 for every M1 line.  C9's draws are self-resonant, so its numbers are those of the v1.5.2 round; the new test class LineConversion (test_l1_toy.py) checks omega_store = pi (f_lo + f_hi), Q_ch = (f_lo + f_hi)/(2 (f_hi - f_lo)), the two edge rates at half of the peak (self-resonant and omega_r/omega_store from 0.05 to 20), the strength scaling, the ledger with omega_r != omega_store, a control (the old form fails only off resonance) and three mutations.",
              '']
    lines += ['## Level 1 findings (problems in the sheet, not patched in the toy)', ''] + [f'- {x}' for x in FINDINGS]
    lines += ['', '## Failures traced to the sheet', '']
    lines += ([f"- {r['id']}: {r['implicates']}; failing parts: " + ', '.join(k for k, v in r['parts'].items() if not v) for r in fails] if fails else ['None.'])
    lines += ['', '## Sheet questions (readings the toy had to choose)', ''] + [f'- **{k}** {v}' for k, v in SHEET_QUESTIONS]
    lines += ['', '## What a pass can and cannot show', ''] + [f'- {x}' for x in LIMITS]
    lines += ['', '## Development log', ''] + [f'- {x}' for x in DEV_LOG]
    lines += ['', '## Left out (as the rule states) and what that means', '',
              '3D grid, quasi-static near-field solve, TDGL beyond the 1D wire, Q_ij and knots, P4 chemistry, spin sector T6, planet angular momentum (OQ36), diffraction spread (O6), hiss, pockets.  The toy does not test any law that lives in those.', '']
    text = '\n'.join(lines)
    for name in ('report.md', 'report.txt'):                     # the rule names report.txt; report.md is the one the reviewers read
        open(os.path.join(out_dir, name), 'w').write(text)
    print('wrote', os.path.join(out_dir, 'report.md'))
    return results


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None)
