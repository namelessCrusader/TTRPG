"""M-Lab 2, PART 1: the Level 1 core laws (numpy only, SI, no src/voxel).  Authority: docs/magic-level1-sheet.md v1.5.2 (frozen laws, errata 2026-12-02 and 2026-12-05).
Pass rule: lab/magicL/PASS_RULE_M2.txt (written before the code), PASS_RULE_M2_addendum_2026-12-02.txt (the scope checks added in
the fix round) PASS_RULE_M2_addendum2_2026-12-02.txt (C9 paid charging, whole-energy E_pair; written before C9) and PASS_RULE_M2_addendum3_2026-12-05.txt (C10 two-leg reversal, C7 drain-then-break; written before both).  The check drivers, the draws, the ledgers and the report are in l1_toy_checks.py:  python l1_toy_checks.py [--out DIR].

Every law here is one small function.  There is ONE impulse law, kin1 (and its vector form kin): p.v + |p|^2/(2M).  Every body in
every check (faces, anchors, the cart, the coil, the medium under a pulse) takes its kinetic energy from kin1, so one broken kinetic
term fails many checks.  Readings of an ambiguous sheet are marked  # SQ<n>  and listed in the report."""
from __future__ import annotations
import numpy as np

CL = 299792458.0
GRAV = 9.81
KB = 1.380649e-23
MU0 = 1.25663706212e-6
E1 = 4e5
RCAP = 4.0
ECAP = E1 * RCAP
ETA_B = 0.45
KPAIR = 1e-6                       # k = Phi_0M^2/(2 L_ring): E_pair(W) = k W^2 (errata 3)
PHI0M = 6.62607015e-34 / (2 * 1.602176634e-19)      # h/(2 q_M), g_M = 1
WTH = 1e3


def make_store(rho, Ms, e1, Tc=858.0):
    p = dict(rho=rho, Ms=Ms, e1=e1, Tc=Tc, tau0=1e-9)
    p['edm'] = MU0 * Ms ** 2 / (3 * 2 * rho)
    p['Bc0'] = 2 * e1 * rho / Ms
    p['Eb0'] = 40 * KB * 300.0
    return p


GEM = make_store(3e3, 5e5, E1)
MAG = make_store(5200.0, 4.8e5, 2.6)


def dot(a, b):
    return np.einsum('...i,...i->...', a, b)


def nrm(a):
    return np.sqrt(dot(a, a))


def resid(*terms):
    """Signed terms of one event: (abs of the sum, sum of abs values = the cancellation scale S)."""
    t = np.stack([np.asarray(x, float) for x in np.broadcast_arrays(*terms)])
    return np.abs(t.sum(0)), np.abs(t).sum(0)


def rel(res, S):
    return res / np.where(S > 0, S, 1.0)


# ---- L1: the one impulse law ----------------------------------------------------------------------------------------------
def kin1(p, v, iM):
    """Kinetic energy gained by a body of mass 1/iM and velocity v given an impulse p (one component)."""
    return p * v + p * p * iM / 2


def kin(p, v, iM):
    """Vector form, p.v + |p|^2/(2M); iM = 0 is an infinite mass."""
    return np.sum(kin1(p, v, np.asarray(iM, float)[..., None]), axis=-1)


def launch(J, k, vph, v, iM):
    """Source recoil p = -(J/v_ph) k; R = J + kin, signed (R < 0 is Cherenkov)."""
    p = -(J / vph)[..., None] * k
    return p, J + kin(p, v, iM)


def reflect_s(J, u, kap):
    """Reflection: s = J + J' = p v_ph from kap s^2 + (1 + u) s - 2J = 0 (heat 0); u = v.k/v_ph, kap = 1/(2 M v_ph^2)."""
    return 4 * J / ((1 + u) + np.sqrt((1 + u) ** 2 + 8 * kap * J))


def face(J, v, v1, v2, RF, aF, iM, iters=40):
    """M-2, Fresnel split at a face moving at v (normal incidence, 1D).  Errata 2 (closes SQ1): the face frame is the face's MEAN velocity
    during the impulse, ve = v + p/(2M) (a midpoint rule, no free parameter); in that frame the Doppler-shifted pulse J(1-u1) splits
    by energy into RF, TF, AF; lab pulses are E'/(1 +- u); momentum of a pulse is E/v_ph.  p comes from momentum and is solved by
    fixed-point iteration.  Energy closure is NOT imposed here: it must follow (it is checked against kin1 by the caller)."""
    TF = (1 - RF) * (1 - aF)
    AF = (1 - RF) * aF
    p = np.zeros_like(J)
    with np.errstate(all='ignore'):
        for _ in range(iters):
            ve = v + p * iM / 2
            u1, u2 = ve / v1, ve / v2
            JR = RF * (1 - u1) / (1 + u1) * J
            JT = TF * (1 - u1) / (1 - u2) * J
            p = (J + JR) / v1 - JT / v2
        A = AF * (1 - u1) * J
        ok = (np.abs(u1) < 1) & (u2 < 1) & np.isfinite(p) & (JR >= 0) & (JT >= 0)
    return dict(ok=ok, JR=JR, JT=JT, A=A, p=p)


# ---- T7 / P3: the doorway, E_pair, the D13b crossing -----------------------------------------------------------------------
def epair(W, kp=KPAIR):
    """Errata 3: E_pair owns the WHOLE flux energy of the ring, k W^2 = L_ring I^2/2; W_th is only the floor on drawable winding."""
    return kp * W * W


def w_max(Lring, jc, Awire, phi0=PHI0M):
    """B9: the wire stops carrying the flux at I = j_c A_wire, I = W Phi_0M/L_ring."""
    return np.floor(Lring * jc * Awire / phi0)


def e_surg(W, tension, Lrim):
    return tension * W * Lrim                                 # K_rim = tube tension x W, fixed at opening


def grav_pe(m, dz):
    return m * GRAV * dz


def toll(m, zA, zB):
    return m * GRAV * (zB - zA)                               # the height toll in C (T7)


def pair_step(W, C, kp=KPAIR, Wmax=np.inf):
    """Debit C > 0: largest integer W' <= W with E(W) - E(W') >= C.  Credit C < 0: largest W' <= Wmax with a rise <= |C|.
    Returns W', drop, heat, ok; refused (W' < W_th) leaves W unchanged."""
    C = np.asarray(C, float)
    deb = C > 0
    cap = np.where(deb, W, Wmax)
    W2 = np.minimum(np.floor(np.sqrt(np.maximum(W * W - C / kp, 0))), cap)
    for _ in range(3):                                         # exact integer fix-ups of the sqrt rounding
        W2 = np.where(kp * (W - W2) * (W + W2) < C, W2 - 1, W2)
    for _ in range(3):
        W3 = W2 + 1
        W2 = np.where((kp * (W - W3) * (W + W3) >= C) & (W3 <= cap), W3, W2)
    drop = kp * (W - W2) * (W + W2)
    ok = ~(deb & (W2 < WTH))
    return np.where(ok, W2, W), np.where(ok, drop, 0.0), np.where(ok, drop - C, 0.0), ok


def door(m, vin, vA, vB, R, iMA, iMB, dz, W, kp=KPAIR, Wmax=np.inf):
    """D13b map: v_out = v_B + R w; J_A = m w - m dv/2, J_B = -m R w - m dv/2.  C = m g (z_B - z_A) + the anchors' |J|^2/(2M) terms."""
    w = vin - vA
    dv = vB - vA
    Rw = np.einsum('nij,nj->ni', R, w)
    mm = m[:, None]
    vout = vB + Rw
    JA = mm * w - mm * dv / 2
    JB = -mm * Rw - mm * dv / 2
    XA = kin(JA, vA, iMA)
    XB = kin(JB, vB, iMB)
    quad = dot(JA, JA) * iMA / 2 + dot(JB, JB) * iMB / 2        # the sheet's statement of the anchors' kinetic gain (P3)
    C = toll(m, 0.0, dz) + quad
    W2, drop, heat, ok = pair_step(W, C, kp, Wmax)
    z = np.where(ok, 1.0, 0.0)
    return dict(ok=ok, vout=np.where(ok[:, None], vout, vin), JA=JA * z[:, None], JB=JB * z[:, None], XA=XA * z, XB=XB * z,
                dKt=np.where(ok, 0.5 * m * (dot(vout, vout) - dot(vin, vin)), 0.0), dPE=np.where(ok, grav_pe(m, dz), 0.0),
                dEp=-drop, heat=heat, W2=W2, C=C, quad=quad)


def creep_step(W, c, t, dt, t0=1.0):
    """IR9 Anderson-Kim creep: W falls in whole quanta, dW/W = -c d ln(t + t0)."""
    return np.floor(W * (1 - c * np.log((t + dt + t0) / (t + t0))))


def gate_i(Tring, Tpair, ns, ns0):
    return (Tring < Tpair) & (ns >= ns0 / 2)


def ring_energy(W, kp, tension, Lrim):
    """The masked terms of a ring (E_pair, E_surg): both vanish at W = 0, so no mask is needed (errata 3)."""
    return epair(W, kp) + e_surg(W, tension, Lrim)


def break_ring(W, kp, Esurg):
    """Errata v1.5.2 item 3: breaking a ring (W to 0) always releases E_pair(W) + E_surg as heat in the ring cells (P1), whether by a quench or by hand.
    E_surg is the rim energy PAID AT OPENING (K_rim fixed at opening, T7), so it is passed in, not recomputed from the drained W.  One booking: the heat of a
    hand close is the heat of a quench."""
    return epair(W, kp) + Esurg


def drain_ring(W, Wm, kp):
    """Errata v1.5.2 item 3: a mage may first drain W to Wm (W_th <= Wm <= W) into a store or load: PAID WORK E_pair(W) - E_pair(Wm) (booked as W_d or a load).
    A target below W_th or above W is refused (W unchanged, no work).  Returns W', work, ok."""
    ok = (Wm >= WTH) & (Wm <= W)
    return np.where(ok, Wm, W), np.where(ok, epair(W, kp) - epair(Wm, kp), 0.0), ok


def quench(W, kp, tension, Lrim, Tring, Tpair, ns, ns0, share):
    """T7 quench: gate (i) fails -> the ring is broken (break_ring): W goes to 0 and E_pair(W) + E_surg go to heat in the ring cells (P1).  Returns W', heat per cell."""
    fail = ~gate_i(Tring, Tpair, ns, ns0)
    return np.where(fail, 0.0, W), np.where(fail, break_ring(W, kp, e_surg(W, tension, Lrim)), 0.0)[:, None] * share


# ---- L3 affinity: a transition under a pulse (I1b gate) -----------------------------------------------------------------
def transition(d, Lat, T, Tm, pg, pay):
    """One phase change, d = +1 freeze, -1 melt, at T; pg = energy booked into the pulse (a d omega).  Affinity A = d L (Tm - T)/Tm - pg.
    Unpaid with A < 0: refused.  A payer supplies W = max(0, -A).  Energy rows: cell -d L, pulse pg, pool heat d L - pg + W, payer -W."""
    pay = np.asarray(pay, bool)
    A = d * Lat * (Tm - T) / Tm - pg
    W = np.where(pay, np.maximum(0.0, -A), 0.0)
    refused = (A < 0) & ~pay
    return dict(refused=refused, W=W, e_cell=-d * Lat, pg=pg, heat=d * Lat - pg + W, cell_dS=-d * Lat / Tm)


# ---- T5 / IR5 / IR6 store -----------------------------------------------------------------------------------------------------
def F(s, B, p):
    """T5 integrand per kg: e_1 s^2 + e_dm clip(s)^2 - (M_s/rho) B clip(s)."""
    c = np.clip(s, -1, 1)
    return p['e1'] * s * s + p['edm'] * c * c - p['Ms'] / p['rho'] * B * c


def target(B, T, p):
    B, T = np.broadcast_arrays(np.asarray(B, float), np.asarray(T, float))
    f = np.maximum(1 - T / p['Tc'], 0.0)
    Bc = p['Bc0'] * f
    h = np.where(Bc > 0, B / np.where(Bc > 0, Bc, 1.0), 0.0)
    return np.sqrt(f) * np.tanh(h), h, f


def leak_rate(s, B, T, p):
    st, h, f = target(B, T, p)
    d = np.sign(st - s)
    Eb = np.where(f > 0, np.where(d * h >= 1, 0.0, p['Eb0'] * (1 - d * h) ** 2), 0.0)
    return np.exp(-Eb / (KB * np.maximum(T, 1e-9))) / p['tau0'], st


def store_step(s, B, T, dt, p):
    """IR5: s' = s + theta (s* - s)(1 - exp(-Gamma dt)); theta in (0,1] with Q = F(s) - F(s') >= 0 (SQ4: closed form on the local
    parabola, then halved on the true piecewise F)."""
    Gam, st = leak_rate(s, B, T, p)
    ds = (st - s) * (-np.expm1(-Gam * dt))
    inside = np.abs(s) <= 1
    ee = np.where(inside, p['e1'] + p['edm'], p['e1'])
    zz = np.where(inside, p['Ms'] / p['rho'] * B, 0.0)
    g = ds * (2 * ee * s - zz)
    with np.errstate(all='ignore'):
        th = np.where(ds == 0, 1.0, np.minimum(1.0, np.where(g < 0, -g / (ee * ds * ds), 0.0)))
    for _ in range(64):
        Fs, F2 = F(s, B, p), F(s + th * ds, B, p)
        th = np.where((Fs - F2) < -1e-15 * (abs(Fs) + abs(F2)), th / 2, th)
    s2 = s + th * ds
    return s2, F(s, B, p) - F(s2, B, p), th


def drive(s, s2, B, p, eta):
    """Paid write through a driver of efficiency eta <= 1 (SQ5): returns dF, W_d, Q = W_d - dF."""
    dF = F(s2, B, p) - F(s, B, p)
    Wd = np.where(dF > 0, dF / eta, dF * eta)
    return dF, Wd, Wd - dF


def crack(s, B, p, m, share):
    """IR6: at e_1 s^2 >= e_cap the whole store energy goes to heat in the store's cells and the store is gone."""
    go = p['e1'] * s * s >= ECAP * (1 - 1e-12)
    s2 = np.where(go, 0.0, s)
    heat = np.where(go, m * (F(s, B, p) - F(s2, B, p)), 0.0)
    return s2, heat[:, None] * share


# ---- T8 / T9 / IR11: fuel draw and resonator ring-up -----------------------------------------------------------------------
def draw_fuel(R, left):
    """P2: chemical joules R / eta_b taken from the body if it has them; the rest of the draw is body heat.  Returns chem, heat, ok."""
    chem = R / ETA_B
    ok = (R >= 0) & (chem <= left)
    return np.where(ok, chem, 0.0), np.where(ok, chem - R, 0.0), ok


def ring_E(E0, Pin, wr, Ql, t):
    """dE_r/dt = P_in - E_r omega_r/Q_L (P_loss + P_rad = E_r omega_r/Q_L), exact solution."""
    tau = Ql / wr
    return Pin * tau + (E0 - Pin * tau) * np.exp(-t / tau)


def p_in(Pd, Ql, delta, wr):
    return Pd / (1 + (2 * Ql * delta / wr) ** 2)


# ---- L3 lens force: a ray-marched pulse in a dispersive medium on a body ----------------------------------------------------
def omega_ray(x, k, X, med):
    """omega^2 = omega_0^2(x - X) + c^2 k^2, omega_0^2 a Gaussian bump (omega_a^2 (1 + g exp(-y^2/2 sig^2))) carried by a body at X.
    Returns omega and d omega/dx at fixed k."""
    wa, g, sig = med
    y = x - X
    e = np.exp(-y * y / (2 * sig * sig))
    w = np.sqrt(wa ** 2 * (1 + g * e) + (CL * k) ** 2)
    return w, -wa ** 2 * g * y / (sig * sig) * e / (2 * w)


def ray_step(st, a, iM, dt, med, lens=1.0):
    """RK4 of H = a omega(x - X, k) + P^2/(2M):  dx = c^2 k/omega, d(ak) = -a d omega/dx, dX = P/M, dP = + a d omega/dx.
    lens != 1 is the control (a wrong force on the medium)."""
    def f(s):
        x, k, X, P = s
        w, dw = omega_ray(x, k, X, med)
        return (CL * CL * k / w, -dw, P * iM, lens * a * dw)
    def add(s, d, h):
        return tuple(si + h * di for si, di in zip(s, d))
    k1 = f(st)
    k2 = f(add(st, k1, dt / 2))
    k3 = f(add(st, k2, dt / 2))
    k4 = f(add(st, k3, dt))
    return tuple(si + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4) for si, a1, a2, a3, a4 in zip(st, k1, k2, k3, k4))


def q_loss(wr, alpha, vg):
    """IR11: Q_loss = omega_r/(alpha v_g)."""
    return wr / (alpha * vg)


# ---- W_d: paid charging of a store through a resonant load channel (errata 1, notes 12.1, closure row C37) ------------------------
def gamma_ch(wr, Qch, dels, ws=None, strength=1.0):
    """The store channel's rate (1/s): strength x (omega_r/Q_ch) / (1 + (2 Q_ch dels/omega_store)^2), dels = omega_drive - omega_store.  The detuning is read
    against omega_store (ws; None = a self-resonant store, ws = wr), so f_lo and f_hi stay the half-maximum edges when omega_r != omega_store (addendum 4).
    strength is a dimensionless multiplier on the peak rate, 1.0 for every M1 store line."""
    return strength * (wr / Qch) / (1 + (2 * Qch * dels / (wr if ws is None else ws)) ** 2)


def line_to_resonance(f_lo, f_hi):
    """A store-coupled line (f_lo, f_hi), read at its half-maximum edges (notes 12.8): (omega_store, Q_ch) = (pi (f_lo + f_hi), (f_lo + f_hi)/(2 (f_hi - f_lo)))."""
    return np.pi * (f_lo + f_hi), (f_lo + f_hi) / (2 * (f_hi - f_lo))


def ring_rates(wr, Qloss, Qrad, Qch, dels, ws=None, strength=1.0):
    """Exit rates of E_r (1/s): loss, radiation, store.  kt = their sum = omega_r/Q_L: ONE detuned rate in the loaded Q and in the transfer."""
    kl, kr, G = wr / Qloss, wr / Qrad, gamma_ch(wr, Qch, dels, ws, strength)
    return kl, kr, G, kl + kr + G


def f_inv(Ft, p):
    """|s| with F(s) = Ft per kg at B = 0 (contact gem): F = (e_1 + e_dm) s^2 up to |s| = 1, e_1 s^2 + e_dm above (clipped moment)."""
    return np.where(Ft <= p['e1'] + p['edm'], np.sqrt(Ft / (p['e1'] + p['edm'])), np.sqrt(np.maximum(Ft - p['edm'], 0.0) / p['e1']))


def store_tick(E0, Pin, wr, Qloss, Qrad, Qch, dels, T, s, m, eta, p=GEM, ws=None, strength=1.0):
    """One tick of a driven resonator coupled to a store.  The energy that left E_r, E0 + P_in T - E_r(T), is split by the exit rates loss : radiation :
    store.  dW_d = the store's share; eta dW_d is written (m [F(s') - F(s)] = eta dW_d on the driven side), (1 - eta) dW_d is write heat.  A step that
    would pass e_cap is cut at e_cap (cracked = True) and the undrawn remainder stays in E_r.  Returns a dict; IR6 is applied by the caller (crack)."""
    kl, kr, G, kt = ring_rates(wr, Qloss, Qrad, Qch, dels, ws, strength)
    ET = ring_E(E0, Pin, wr, wr / kt, T)
    out = E0 + Pin * T - ET
    dWw, loss, rad = out * G / kt, out * kl / kt, out * kr / kt
    room = np.maximum(m * (ECAP + p['edm'] - F(s, 0.0, p)), 0.0)
    cracked = eta * dWw >= room
    dWu = np.where(cracked, room / eta, dWw)
    sg = np.where(s < 0, -1.0, 1.0)
    s2 = sg * np.where(cracked, np.sqrt(RCAP), f_inv(F(s, 0.0, p) + eta * dWu / m, p))
    return dict(Er2=ET + (dWw - dWu), loss=loss, rad=rad, dWw=dWw, dWu=dWu, Qw=(1 - eta) * dWu, s2=s2, cracked=cracked, kt=kt)


def reverse_store(s, Wd_offer, m, eta, p=GEM):
    """Errata v1.5.2 item 2: drive a store (B = 0) against its own sign, two legs through s = 0, no new dial.  Leg 1 (s to 0): coercive erasure, the old stored
    energy m F(s) goes to heat (Q1 >= 0, through P1 in the store's cells), nothing is returned to the resonator.  Leg 2 (0 to the opposite sign): ordinary W_d
    charging, m F(s') = eta W_d, Q2 = (1 - eta) W_d.  A leg 2 that would pass e_cap is cut at e_cap (cracked = True, IR6 applied by the caller via crack()), the
    undrawn remainder stays in E_r.  Returns a dict; 'returned' is the energy handed back to the resonator (identically 0)."""
    Q1 = m * F(s, 0.0, p)
    room = m * (ECAP + p['edm'])
    cracked = eta * Wd_offer >= room
    Wd = np.where(cracked, room / eta, Wd_offer)
    sg = np.where(s > 0, -1.0, 1.0)
    s2 = sg * np.where(cracked, np.sqrt(RCAP), f_inv(eta * Wd / m, p))
    return dict(Q1=Q1, Wd=Wd, Q2=(1 - eta) * Wd, s2=s2, cracked=cracked, remainder=Wd_offer - Wd, returned=np.zeros_like(Q1))
