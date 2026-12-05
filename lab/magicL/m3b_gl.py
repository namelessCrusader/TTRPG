"""M-Lab 3b core: charge-2 Ginzburg-Landau functional (T2 + T1 magnetic), nondimensional (L3_DESIGN 1.1).
f = -a_s|psi|^2 + |psi|^4/2 + |(grad - iA)psi|^2 + kappa^2 B^2 (- 2 kappa^2 H B for the Gibbs form).
Lengths in xi, psi in psi_0, A in Phi_0M/(2 pi xi), energy density in a^2/b. Compact lattice (links theta=h*A),
exact discrete energy, exact gradient. 1D = one-site-wide strip (Ny=1, periodic, theta_x fixed 0); energy per
unit area = E/hy.  Also: radial reference (solve_bvp), gradient flow, stochastic ring (CR12).
Written to PASS_RULE_M3B.txt (frozen). Deviation from the rule's file names: m3b_* instead of l3b_*."""
import numpy as np
from scipy.optimize import minimize
from scipy.integrate import solve_bvp

TWO_PI = 2 * np.pi


def fold(t):
    return (t + np.pi) % TWO_PI - np.pi


class GL:
    def __init__(s, shape, hx, hy, kappa, a_s=None, periodic=(True, True), H=0.0,
                 psi_fix=None, psi_val=None, tx_fix=None, ty_fix=None, tx_val=None, ty_val=None):
        s.N = shape; s.hx = hx; s.hy = hy; s.k = kappa; s.H = H; s.per = periodic
        s.a_s = np.ones(shape) if a_s is None else a_s
        Nx, Ny = shape
        mx = np.ones(shape); my = np.ones(shape)
        if not periodic[0]: mx[-1, :] = 0
        if not periodic[1]: my[:, -1] = 0
        s.mx, s.my = mx, my
        s.pm = mx * np.roll(my, -1, 0) * np.roll(mx, -1, 1) * my
        w = np.ones(shape)
        if not periodic[0]: w[0, :] *= .5; w[-1, :] *= .5
        if not periodic[1]: w[:, 0] *= .5; w[:, -1] *= .5
        s.ws = w * hx * hy
        s.area = s.ws.sum()
        z = np.zeros(shape, bool)
        s.fp = ~(z if psi_fix is None else psi_fix)
        s.ftx = ~(z if tx_fix is None else tx_fix) & (mx > 0)
        s.fty = ~(z if ty_fix is None else ty_fix) & (my > 0)
        s.psi0 = np.zeros(shape, complex) if psi_val is None else psi_val.astype(complex)
        s.tx0 = np.zeros(shape) if tx_val is None else tx_val.astype(float)
        s.ty0 = np.zeros(shape) if ty_val is None else ty_val.astype(float)
        s.sc = np.sqrt(0.5 + kappa ** 2 / (hx * hy))

    # ---- energy and exact gradient -------------------------------------------------
    def terms(s, psi, tx, ty):
        k2 = s.k ** 2; cx = s.hy / s.hx; cy = s.hx / s.hy
        dx = np.exp(-1j * tx) * np.roll(psi, -1, 0) - psi
        dy = np.exp(-1j * ty) * np.roll(psi, -1, 1) - psi
        n2 = np.abs(psi) ** 2
        thp = fold(tx + np.roll(ty, -1, 0) - np.roll(tx, -1, 1) - ty) * s.pm
        return dict(cond=-(s.ws * s.a_s * n2).sum(), quart=(s.ws * n2 ** 2).sum() / 2,
                    grad=(cx * s.mx * np.abs(dx) ** 2 + cy * s.my * np.abs(dy) ** 2).sum(),
                    mag=k2 / (s.hx * s.hy) * (thp ** 2).sum(), gibbs=-2 * k2 * s.H * thp.sum())

    def eg(s, psi, tx, ty):
        k2 = s.k ** 2; cx = s.hy / s.hx; cy = s.hx / s.hy
        ex = np.exp(-1j * tx); ey = np.exp(-1j * ty)
        ux = ex * np.roll(psi, -1, 0); uy = ey * np.roll(psi, -1, 1)
        dx = ux - psi; dy = uy - psi
        n2 = np.abs(psi) ** 2
        thp = fold(tx + np.roll(ty, -1, 0) - np.roll(tx, -1, 1) - ty) * s.pm
        E = (-(s.ws * s.a_s * n2).sum() + (s.ws * n2 ** 2).sum() / 2
             + (cx * s.mx * np.abs(dx) ** 2 + cy * s.my * np.abs(dy) ** 2).sum()
             + k2 / (s.hx * s.hy) * (thp ** 2).sum() - 2 * k2 * s.H * thp.sum())
        gx = 2 * cx * s.mx * dx; gy = 2 * cy * s.my * dy
        Gpsi = s.ws * (-2 * s.a_s * psi + 2 * n2 * psi) - gx - gy \
            + np.roll(gx * np.exp(1j * tx), 1, 0) \
            + np.roll(gy * np.exp(1j * ty), 1, 1)
        gp = s.pm * (2 * k2 / (s.hx * s.hy) * thp - 2 * k2 * s.H)
        Gtx = 2 * cx * s.mx * np.imag(np.conj(dx) * ux) + gp - np.roll(gp, 1, 1)
        Gty = 2 * cy * s.my * np.imag(np.conj(dy) * uy) + np.roll(gp, 1, 0) - gp
        return E, Gpsi, Gtx, Gty

    # ---- packing and minimiser -----------------------------------------------------
    def pack(s, psi, tx, ty):
        return np.concatenate([psi.real[s.fp], psi.imag[s.fp], s.sc * tx[s.ftx], s.sc * ty[s.fty]])

    def unpack(s, x):
        n = s.fp.sum(); m = s.ftx.sum()
        psi = s.psi0.copy(); psi[s.fp] = x[:n] + 1j * x[n:2 * n]
        tx = s.tx0.copy(); tx[s.ftx] = x[2 * n:2 * n + m] / s.sc
        ty = s.ty0.copy(); ty[s.fty] = x[2 * n + m:] / s.sc
        return psi, tx, ty

    def fun(s, x):
        E, Gp, Gx, Gy = s.eg(*s.unpack(x))
        return E, np.concatenate([Gp.real[s.fp], Gp.imag[s.fp], Gx[s.ftx] / s.sc, Gy[s.fty] / s.sc])

    def maxgrad(s, psi, tx, ty):
        """max abs gradient component, in a^2/b per xi^2 per site area (rule units)."""
        _, Gp, Gx, Gy = s.eg(psi, tx, ty); A = s.hx * s.hy
        v = [np.abs(Gp.real[s.fp]), np.abs(Gp.imag[s.fp]), np.abs(Gx[s.ftx]), np.abs(Gy[s.fty])]
        return max(a.max() for a in v if a.size) / A

    def minimize(s, psi, tx, ty, maxiter=20000, gtol=1e-11):
        r = minimize(s.fun, s.pack(psi, tx, ty), jac=True, method='L-BFGS-B',
                     options=dict(maxcor=20, maxiter=maxiter, maxfun=2 * maxiter, ftol=1e-16, gtol=gtol, maxls=40))
        out = s.unpack(r.x); return out, r.fun, r.nit

    def flux(s, tx, ty):
        return (fold(tx + np.roll(ty, -1, 0) - np.roll(tx, -1, 1) - ty) * s.pm).sum()

    # ---- gradient flow (A9): fixed-step preconditioned descent -----------------------
    def flow_step(s, psi, tx, ty, dt, sigma=1.0, sign=1.0):
        E, Gp, Gx, Gy = s.eg(psi, tx, ty); A = s.hx * s.hy
        Pp = 1.0 / (2 * A * (8 + 2 * np.abs(s.a_s).max()))      # psi metric
        Pa = 1.0 / (sigma * (8 * s.k ** 2 / A + 8))             # A metric (sigma = ratio of relaxation times)
        psi = psi - sign * dt * Pp * Gp * s.fp * A
        tx = tx - sign * dt * Pa * Gx * s.ftx
        ty = ty - sign * dt * Pa * Gy * s.fty
        return psi, tx, ty, E


# ---- constructors -----------------------------------------------------------------
def _gauge_links(ph):
    z = np.exp(1j * ph)
    return fold(np.angle(np.roll(z, -1, 0) * np.conj(z))), fold(np.angle(np.roll(z, -1, 1) * np.conj(z)))


def vortex_box(kappa, R, h, W=1, centres=((0., 0.),), a_s=None, zero_sites=()):
    """Dirichlet square [-R,R]^2: psi = exp(i W phi) on the edge, B = 0 outside (edge links fixed so that
    D psi = 0 there). Start: tanh cores at `centres`, A = grad(phase). N even: (0,0) is a plaquette centre."""
    N = int(round(2 * R / h)) + 1
    if N % 2 == 1: N += 1
    x = (np.arange(N) - (N - 1) / 2) * h
    X, Y = np.meshgrid(x, x, indexing='ij')
    ed = np.zeros((N, N), bool); ed[0, :] = ed[-1, :] = ed[:, 0] = ed[:, -1] = True
    psi_b = np.exp(1j * W * np.arctan2(Y, X))
    tx_fix = np.zeros((N, N), bool); ty_fix = np.zeros((N, N), bool)
    tx_fix[:, 0] = tx_fix[:, -1] = True; ty_fix[0, :] = ty_fix[-1, :] = True
    tx_v, ty_v = _gauge_links(np.angle(psi_b))
    pf = ed.copy(); pv = np.where(ed, psi_b, 0)
    for (i, j) in zero_sites: pf[i, j] = True; pv[i, j] = 0
    g = GL((N, N), h, h, kappa, a_s=a_s, periodic=(False, False), psi_fix=pf, psi_val=pv,
           tx_fix=tx_fix, ty_fix=ty_fix, tx_val=tx_v, ty_val=ty_v)
    amp = np.ones((N, N)); ph = np.zeros((N, N)); tx = np.zeros((N, N)); ty = np.zeros((N, N))
    # smooth the flux: a pure-gauge start hides each 2 pi in one plaquette, where the compact fold erases it
    # (a lattice artefact with E = 0); the physical vortex has at most pi per plaquette. Start with the enclosed
    # flux of each core spreading over w = max(kappa, 1): theta = s(r_mid) * dphase_c, per centre.
    w2 = 2 * max(kappa, 1.0) ** 2
    for (cx, cy) in centres:
        amp = amp * np.tanh(np.hypot(X - cx, Y - cy) / np.sqrt(2)); phc = np.arctan2(Y - cy, X - cx); ph = ph + phc
        gx, gy = _gauge_links(phc)
        tx += gx * (1 - np.exp(-((X + h / 2 - cx) ** 2 + (Y - cy) ** 2) / w2))
        ty += gy * (1 - np.exp(-((X - cx) ** 2 + (Y + h / 2 - cy) ** 2) / w2))
    psi = np.where(pf, pv, amp * np.exp(1j * ph))
    tx = np.where(tx_fix, tx_v, tx * g.mx); ty = np.where(ty_fix, ty_v, ty * g.my)
    return g, (psi, tx, ty), (X, Y)


def abrikosov_cell(kappa, b, Nv, Nx, Ny, Lx, Ly, c=None, amp2=None):
    """Periodic cell, uniform B = 2 pi Nv/(Lx Ly) (b = B/B_c2, B_c2 = 1). Landau gauge A=(0,Bx): theta_y = B x hy,
    twist theta_x(wrap) = -B Lx y_j; psi(x+Lx) = exp(i B Lx y) psi, periodic in y. The links are the state, so
    their uniform parts are the two holonomies. Start: lowest-Landau-level sum with coefficients c_n (period Nv)."""
    hx, hy = Lx / Nx, Ly / Ny
    B = TWO_PI * Nv / (Lx * Ly)
    xs = np.arange(Nx) * hx; ys = np.arange(Ny) * hy
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    ty = B * X * hy; tx = np.zeros((Nx, Ny)); tx[-1, :] = -B * Lx * ys
    dk = TWO_PI / Ly
    c = np.ones(Nv, complex) if c is None else np.asarray(c, complex)
    # direct sum over Gaussian centres k/B, all n (infinite, truncated) is already periodic up to the twist
    psi = np.zeros((Nx, Ny), complex)
    for n in range(-8 * Nv, 8 * Nv + 1):
        k = n * dk
        psi += c[n % Nv] * np.exp(1j * k * Y) * np.exp(-B * (X - k / B) ** 2 / 2)
    m2 = (1 - b) * 0.5 if amp2 is None else amp2
    psi *= np.sqrt(max(m2, 0.01) / (np.abs(psi) ** 2).mean())
    g = GL((Nx, Ny), hx, hy, kappa, periodic=(True, True))
    return g, (psi, tx, ty)


# ---- independent radial reference (A4, A5, B2) ---------------------------------------
def radial(kappa, W=1, R=None, tol=1e-10, r0=1e-3):
    """Axisymmetric winding-W tube, psi = f(r) e^{iW phi}, A_phi = g(r)/r (g = enclosed flux / 2 pi).
    f'' + f'/r - (W-g)^2 f/r^2 + f - f^3 = 0 ;  g'' = g'/r - (W-g) f^2/kappa^2.
    Returns dict(eps, terms, r, f, g, fp, B) ; eps = energy per length in (a^2/b) xi^2 over the vacuum."""
    R = R or 12 * max(1.0, kappa)
    def rhs(r, y):
        f, fp, g, gp = y
        return np.vstack([fp, -fp / r + (W - g) ** 2 * f / r ** 2 - f + f ** 3, gp, gp / r - (W - g) * f ** 2 / kappa ** 2])
    def bc(ya, yb):
        return np.array([r0 * ya[1] - W * ya[0], r0 * ya[3] - 2 * ya[2], yb[1], yb[2] - W])
    r = np.concatenate([[r0], np.linspace(0.02, R, 400)])
    f0 = np.tanh(r / np.sqrt(2)) ** W
    g0 = W * (1 - np.exp(-r ** 2 / (2 * (1 + kappa ** 2))))
    y0 = np.vstack([f0, np.gradient(f0, r), g0, np.gradient(g0, r)])
    y0[0, 0] = r0 ** W * 0.5
    for tl in [tol] + [t for t in (1e-9, 1e-8, 1e-7, 1e-6) if t > tol]:   # the rule's 1e-10 is tried first
        s = solve_bvp(rhs, bc, r, y0, tol=tl, max_nodes=200000)
        if s.status == 0: break
    rr = np.unique(np.concatenate([s.x, np.linspace(r0, R, 200001)]))
    f, fp, g, gp = s.sol(rr)
    dens = dict(cond=-f ** 2, quart=f ** 4 / 2, grad=fp ** 2 + (W - g) ** 2 * f ** 2 / rr ** 2, mag=kappa ** 2 * (gp / rr) ** 2)
    # energy over the vacuum: vacuum = psi=1 (density -1/2), so add 1/2; r<r0 contributes O(r0^2)
    terms = {k: TWO_PI * np.trapezoid(v * rr, rr) for k, v in dens.items()}
    terms['cond'] += TWO_PI * np.trapezoid(0.5 * rr, rr) - 0.0
    eps = sum(terms.values())
    return dict(eps=eps, terms=terms, r=rr, f=f, g=g, fp=fp, B=gp / rr, status=s.status, tol=tl, W=W, kappa=kappa)


# ---- natural winding on a ring (CR12) -----------------------------------------------
def ring_ensemble(L, tauQ, nreal=2000, T=0.05, h=0.5, dt=0.05, relax=20.0, seed=0):
    """Stochastic TDGL d_t psi = psi'' - a(t) psi - |psi|^2 psi + zeta on a ring of circumference L (xi_0),
    a: +1 -> -1 linearly over tauQ (tau_0 = 1), then `relax` more. <zeta zeta*> = 2 T delta delta.
    Semi-implicit Euler-Maruyama (Laplacian in Fourier space). Returns W (nreal,), xi_hat, t_sat,
    xi_hat = first r with <cos(phi(x+r)-phi(x))> = 1/e at the end of the run (definition fixed before any run)."""
    from scipy.fft import fft, ifft
    rng = np.random.default_rng(seed)
    N = int(round(L / h)); k = TWO_PI * np.fft.fftfreq(N, d=h)
    lap = (2 - 2 * np.cos(k * h)) / h ** 2
    nst = int(round((tauQ + relax) / dt))
    # thermal start in the normal phase a=+1: variance per mode T/(1+lap)
    z = (rng.standard_normal((nreal, N)) + 1j * rng.standard_normal((nreal, N))) / np.sqrt(2)
    psi = ifft(fft(z, axis=1) * np.sqrt(T / h / (1 + lap)) , axis=1)
    amp = np.sqrt(2 * T * dt / h)
    for n in range(nst):
        t = n * dt; a = max(1 - 2 * t / tauQ, -1.0)
        z = (rng.standard_normal((nreal, N)) + 1j * rng.standard_normal((nreal, N))) / np.sqrt(2)
        rhs = psi + dt * (-a * psi - np.abs(psi) ** 2 * psi) + amp * z
        psi = ifft(fft(rhs, axis=1) / (1 + dt * lap), axis=1)
    ph = np.angle(psi)
    W = np.round(fold(np.roll(ph, -1, 1) - ph).sum(1) / TWO_PI).astype(int)
    # correlation of the phase at the end
    u = np.exp(1j * ph); c = np.real(ifft(np.abs(fft(u, axis=1)) ** 2, axis=1)).mean(0) / N
    r = np.arange(N) * h; half = N // 2
    below = np.where(c[:half] < np.exp(-1))[0]
    xi_hat = np.interp(np.exp(-1), c[:below[0] + 1][::-1], r[:below[0] + 1][::-1]) if below.size else np.nan
    return dict(W=W, xi_hat=xi_hat, amp2=float((np.abs(psi) ** 2).mean()), N=N)
