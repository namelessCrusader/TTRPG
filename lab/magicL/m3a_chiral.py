"""M-Lab 3a core: chiral phase-field box (T4 E_K with the invariant Landau-de Gennes terms, T6 E_ss), PASS_RULE_M3A.txt.
Nondimensional units (L3_DESIGN 2.1): lengths 1/q0 (pitch 2 pi), Q in S_0, energy density in E_u = L S_0^2 q0^2 = K q0^2/2,
time in gamma_1/(L q0^2).  E/(K p) = E_nd/(4 pi) (E_nd = sum of density * h^3 in these units).
Q = sum_a c_a T_a with T_a an orthonormal (Frobenius) basis of symmetric traceless 3x3: five fields; the gradient w.r.t. c
is the exact derivative of the exact discrete energy (checked against finite differences in test_m3a_chiral.py).
Density = lam_L [A s2 - Bc s3 + s4] + (1/2)|grad Q|^2 + 2 sgn eps_ikl Q_ij d_k Q_lj - Cf Q_ij (a_i a_j - delta_ij/3)
 s2 = 3/2 trQ^2, s3 = 9/2 trQ^3, s4 = 9/4 (trQ^2)^2 (F-D1, full-Q invariant form).
Frank: nearest-neighbour bonds. Chiral: central differences. z: Dirichlet (fixed planes Qb0, Qb1) or periodic.
Deviation from the rule's file list: this one module holds core, topology and defect tools (rule: l3a_q.py, l3a_topo.py); drivers m3a_drive.py."""
import numpy as np
import scipy.fft as sfft
from scipy.optimize import minimize
from scipy import ndimage

_s2, _s6 = 1 / np.sqrt(2), 1 / np.sqrt(6)
BAS = np.zeros((5, 3, 3))
BAS[0] = np.diag([1, -1, 0]) * _s2
BAS[1] = np.diag([-1, -1, 2]) * _s6
for _a, (_i, _j) in enumerate([(0, 1), (0, 2), (1, 2)]):
    BAS[2 + _a, _i, _j] = BAS[2 + _a, _j, _i] = _s2
BMAT = BAS.reshape(5, 9).T.copy()  # (9,5)
EPS3 = np.zeros((3, 3, 3))
EPS3[0, 1, 2] = EPS3[1, 2, 0] = EPS3[2, 0, 1] = 1
EPS3[0, 2, 1] = EPS3[2, 1, 0] = EPS3[1, 0, 2] = -1


def c_from_Q(Q):  # Q (...,3,3) -> (5,...)
    return np.einsum('aij,...ij->a...', BAS, Q)


def Q_from_c(c):  # (5,...) -> (3,3,...)
    sh = c.shape[1:]
    return (BMAT @ c.reshape(5, -1)).reshape((3, 3) + sh)


def uniaxial_c(n, S=1.0):
    n = np.asarray(n, float)
    n = n / np.linalg.norm(n, axis=0)
    Q = S * (np.einsum('i...,j...->ij...', n, n) - np.eye(3).reshape(3, 3, *([1] * (n.ndim - 1))) / 3)
    return np.einsum('aij,ij...->a...', BAS, Q)


def landau_params(theta, S_NI=0.40):
    """S_0 (physical), A, Bc, in units where Q~ = Q/S_0; check: 2A - 3Bc + 4 = 0 at s=1."""
    S0 = S_NI / 2 * (3 + np.sqrt(9 - 8 * theta)) / 2  # b/(8c) = S_NI/4
    A = theta * S_NI ** 2 / S0 ** 2
    Bc = 2 * S_NI / S0
    assert abs(2 * A - 3 * Bc + 4) < 1e-12
    return S0, A, Bc


class Box:
    def __init__(s, shape, h, eps, theta=0.8, S_NI=0.40, zper=False, Qb0=None, Qb1=None, sgn=1.0,
                 Cf=0.0, afield=(0, 0, 1.0), landau_scale=None):
        s.N = tuple(shape); s.h = float(h); s.eps = eps; s.theta = theta; s.sgn = sgn; s.zper = zper
        s.S0, s.A, s.Bc = landau_params(theta, S_NI)
        s.lamL = (s.S0 / S_NI) ** 2 / eps ** 2 if landau_scale is None else landau_scale
        s.Cf = Cf
        a = np.asarray(afield, float); a = a / np.linalg.norm(a)
        s.Sa = np.outer(a, a) - np.eye(3) / 3
        s.cSa = np.einsum('aij,ij->a', BAS, s.Sa)
        Nx, Ny, Nz = s.N
        s.size = 5 * Nx * Ny * Nz
        s.vol = Nx * Ny * Nz * s.h ** 3
        def _bp(q):
            q = uniaxial_c(np.array([0, 0, 1.0])) if q is None else np.asarray(q, float)
            if q.ndim == 1: q = q[:, None, None]
            return np.broadcast_to(q, (5, Nx, Ny)).copy()
        if not zper:
            s.Qb0 = _bp(Qb0); s.Qb1 = _bp(Qb1)
        s.Qb0F = Q_from_c(s.Qb0) if not zper else None
        s.Qb1F = Q_from_c(s.Qb1) if not zper else None

    def set_planes(s, Qb0=None, Qb1=None):
        Nx, Ny, _ = s.N
        if Qb0 is not None:
            q = np.asarray(Qb0, float); q = q[:, None, None] if q.ndim == 1 else q
            s.Qb0 = np.broadcast_to(q, (5, Nx, Ny)).copy(); s.Qb0F = Q_from_c(s.Qb0)
        if Qb1 is not None:
            q = np.asarray(Qb1, float); q = q[:, None, None] if q.ndim == 1 else q
            s.Qb1 = np.broadcast_to(q, (5, Nx, Ny)).copy(); s.Qb1F = Q_from_c(s.Qb1)

    # ---- padded full tensor field (3,3,Nx,Ny,Nz+2) -------------------------------------------------
    def pad(s, c, masked=False):
        Q = Q_from_c(c)
        Nx, Ny, Nz = s.N
        P = np.empty((3, 3, Nx, Ny, Nz + 2))
        P[..., 1:-1] = Q
        if s.zper:
            P[..., 0] = Q[..., -1]; P[..., -1] = Q[..., 0]
        elif masked:
            P[..., 0] = 0; P[..., -1] = 0
        else:
            P[..., 0] = s.Qb0F; P[..., -1] = s.Qb1F
        return P

    def curl_cols(s, P):
        """(3,3,Nx,Ny,Nz): [i,j] = eps_ikl d_k Q_lj at interior cells, central differences."""
        h2 = 2 * s.h
        dx = (np.roll(P[..., 1:-1], -1, 2) - np.roll(P[..., 1:-1], 1, 2)) / h2  # (3,3,..) d_x Q_lj
        dy = (np.roll(P[..., 1:-1], -1, 3) - np.roll(P[..., 1:-1], 1, 3)) / h2
        dz = (P[..., 2:] - P[..., :-2]) / h2
        D = (dx, dy, dz)  # D[k][l,j]
        out = np.empty_like(dx)
        for i in range(3):
            k1, l1 = (i + 1) % 3, (i + 2) % 3
            out[i] = D[k1][l1] - D[l1][k1]
        return out

    # ---- energy terms and gradient ---------------------------------------------------------------
    def terms(s, c, grad=False):
        h = s.h; h3 = h ** 3
        P = s.pad(c)
        Q = P[..., 1:-1]
        Q2 = np.einsum('ij...,jk...->ik...', Q, Q)
        t2 = np.einsum('ii...->...', Q2)
        t3 = np.einsum('ij...,ji...->...', Q2, Q)
        s2, s3, s4 = 1.5 * t2, 4.5 * t3, 2.25 * t2 ** 2
        lan = s.lamL * (s.A * s2 - s.Bc * s3 + s4)
        # Frank bonds
        fr = 0.0
        for ax in (2, 3):
            d = np.roll(Q, -1, ax) - Q
            fr += 0.5 * (d * d).sum()
        dz = P[..., 1:] - P[..., :-1]
        if s.zper: dz = dz[..., 1:]
        fr += 0.5 * (dz * dz).sum()
        fr /= h * h
        curl = s.curl_cols(P)
        ch = 2 * s.sgn * (Q * curl).sum()
        al = -s.Cf * np.einsum('ij,ij...->...', s.Sa, Q)
        T = dict(landau=h3 * lan.sum(), frank=h3 * fr, chiral=h3 * ch, align=h3 * al.sum())
        T['total'] = T['landau'] + T['frank'] + T['chiral'] + T['align']
        if not grad:
            return T
        # gradient wrt full tensor (independent 9 entries), per unit volume
        G = s.lamL * (s.A * 3 * Q - s.Bc * 13.5 * Q2 + 9 * t2 * Q)
        lap = -6 * Q
        for ax in (2, 3):
            lap = lap + np.roll(Q, -1, ax) + np.roll(Q, 1, ax)
        lap = lap + P[..., 2:] + P[..., :-2]
        G = G - lap / (h * h)
        if s.zper:
            G = G + 2 * s.sgn * 2 * curl
        else:
            Pm = s.pad(c, masked=True)
            G = G + 2 * s.sgn * (curl + s.curl_cols(Pm))
        G = G - s.Cf * s.Sa.reshape(3, 3, 1, 1, 1)
        F = np.einsum('aij,ij...->a...', BAS, G)  # force density (5,Nx,Ny,Nz) = dE/dc / h^3
        return T, F

    def EF(s, c):
        T, F = s.terms(c, True)
        return T['total'], F

    # ---- minimiser --------------------------------------------------------------------------------
    def relax(s, c0, gtol=1e-6, maxiter=20000, maxcor=40, verbose=False):
        N = s.size; sh = c0.shape
        sc = 1.0 / (s.vol)  # objective per unit volume; gradient F/(N cells)
        nc = N / 5

        def fg(x):
            E, F = s.EF(x.reshape(sh))
            return E * sc, (F * s.h ** 3 * sc).ravel()
        r = minimize(fg, c0.ravel(), jac=True, method='L-BFGS-B',
                     options=dict(maxiter=maxiter, maxcor=maxcor, ftol=1e-18, gtol=gtol * s.h ** 3 * sc * 0.5, maxfun=maxiter * 2))
        c = r.x.reshape(sh)
        E, F = s.EF(c)
        return c, E, float(np.abs(F).max()), r.nit

    # ---- gradient flow ------------------------------------------------------------------------------
    def _spec(s):
        if hasattr(s, '_ev'): return
        Nx, Ny, Nz = s.N
        kx = 2 * np.pi * np.fft.fftfreq(Nx, d=s.h); ky = 2 * np.pi * np.fft.fftfreq(Ny, d=s.h)
        ex = 4 / s.h ** 2 * np.sin(kx * s.h / 2) ** 2; ey = 4 / s.h ** 2 * np.sin(ky * s.h / 2) ** 2
        if s.zper:
            kz = 2 * np.pi * np.fft.fftfreq(Nz, d=s.h); ez = 4 / s.h ** 2 * np.sin(kz * s.h / 2) ** 2
        else:
            m = np.arange(1, Nz + 1); ez = 4 / s.h ** 2 * np.sin(np.pi * m / (2 * (Nz + 1))) ** 2
        s._ev = ex[:, None, None] + ey[None, :, None] + ez[None, None, :]

    def _solve(s, rhs, dt):  # (I - dt lap) u = rhs, u has zero Dirichlet in z (or periodic)
        s._spec()
        f = sfft.fft2(rhs, axes=(1, 2))
        if s.zper:
            f = sfft.fft(f, axis=3); f = f / (1 + dt * s._ev)
            f = sfft.ifft(f, axis=3)
        else:
            f = sfft.dst(f, type=1, axis=3); f = f / (1 + dt * s._ev); f = sfft.dst(f, type=1, axis=3) / (2 * (s.N[2] + 1))
        return np.real(sfft.ifft2(f, axes=(1, 2)))

    def lin(s, c):
        """linear z interpolation of the boundary planes (Dirichlet) as a (5,Nx,Ny,Nz) field (zero if periodic)."""
        if s.zper: return np.zeros_like(c)
        Nz = s.N[2]
        w = (np.arange(1, Nz + 1) / (Nz + 1))[None, None, None, :]
        return s.Qb0[..., None] * (1 - w) + s.Qb1[..., None] * w

    def step(s, c, dt, F=None):
        if F is None: _, F = s.EF(c)
        P = s.pad(c)
        Q = P[..., 1:-1]
        lap = -6 * Q
        for ax in (2, 3): lap = lap + np.roll(Q, -1, ax) + np.roll(Q, 1, ax)
        lap = (lap + P[..., 2:] + P[..., :-2]) / s.h ** 2
        lapc = np.einsum('aij,ij...->a...', BAS, lap)
        R = F + lapc  # F = -lap + rest
        L = s.lin(c)
        u = s._solve(c - dt * R - L, dt)
        return u + L

    def flow(s, c, dt=0.05, nsteps=1000, adapt=True, dtmax=1.0, tol_rise=1e-14, stop=None, every=0, cb=None, gstop=0.0):
        """Overdamped gradient flow (IR3). Returns c, info(dict). adapt: halve dt until E does not rise.
        stop(c,E,F,t,n)->bool optional. Dissipation integral accumulated as sum |F|^2 h^3 dt (trapezoid)."""
        E, F = s.EF(c); t = 0.0; diss = 0.0; rises = 0; hist = []
        P0 = (F * F).sum() * s.h ** 3
        for n in range(nsteps):
            while True:
                cn = s.step(c, dt, F)
                En, Fn = s.EF(cn)
                if En <= E + tol_rise * max(1.0, abs(E)) or not adapt:
                    if En > E + tol_rise * max(1.0, abs(E)): rises += 1
                    break
                dt *= 0.5
                if dt < 1e-10: raise RuntimeError('flow step collapsed')
            P1 = (Fn * Fn).sum() * s.h ** 3
            diss += 0.5 * (P0 + P1) * dt; P0 = P1
            c, E, F = cn, En, Fn; t += dt
            if adapt: dt = min(dt * 1.1, dtmax)
            fm = float(np.abs(F).max())
            if every and n % every == 0: hist.append((t, E, fm, P1))
            if cb is not None: cb(n, t, c, E, F)
            if fm < gstop or (stop is not None and stop(c, E, F, t, n)): break
        return c, dict(t=t, E=E, fmax=float(np.abs(F).max()), diss=diss, rises=rises, dt=dt, hist=hist, nsteps=n + 1)

    # ---- Hessian-vector products, Lanczos --------------------------------------------------------
    def hvp(s, c, v, d=1e-6):
        sh = c.shape
        _, Fp = s.EF(c + d * v.reshape(sh)); _, Fm = s.EF(c - d * v.reshape(sh))
        return ((Fp - Fm) / (2 * d)).ravel()

    def hess_low(s, c, k=6, which='SA', maxit=1000, tol=1e-6, v0=None):
        from scipy.sparse.linalg import LinearOperator, eigsh
        op = LinearOperator((c.size, c.size), matvec=lambda v: s.hvp(c, v), dtype=float)
        w, V = eigsh(op, k=k, which=which, tol=tol, maxiter=maxit, v0=v0, ncv=max(2 * k + 1, 20))
        o = np.argsort(w)
        return w[o], V[:, o]

    # ---- fields -----------------------------------------------------------------------------------
    def Sfield(s, c):
        Q = Q_from_c(c)
        t2 = np.einsum('ij...,ij...->...', Q, Q)
        return np.sqrt(1.5 * t2)

    def decomposition(s, c):
        T = s.terms(c)
        parts = T['landau'] + T['frank'] + T['chiral'] + T['align']
        return T, abs(parts - T['total']) / max(1e-300, abs(T['total']))


def Ek_over_Kp(E):  # nondimensional energy -> E/(K p)
    return E / (4 * np.pi)


# =====================================================================================================
# topology
# =====================================================================================================
def director(c, ref=None):
    """leading eigenvector of Q per cell, (3,...) ; sign fixed to ref (dot>0) or to n_z>=0."""
    Q = Q_from_c(c)
    sh = Q.shape[2:]
    M = np.moveaxis(Q.reshape(3, 3, -1), -1, 0)
    w, V = np.linalg.eigh(M)
    n = V[:, :, 2].T.reshape((3,) + sh)
    r = np.zeros_like(n); r[2] = 1
    if ref is not None: r = ref
    sg = np.sign(np.einsum('i...,i...->...', n, r)); sg[sg == 0] = 1
    return n * sg


def biax_S(c):
    Q = Q_from_c(c)
    t2 = np.einsum('ij...,ij...->...', Q, Q)
    t3 = np.einsum('ij...,jk...,ki...->...', Q, Q, Q)
    S = np.sqrt(1.5 * t2)
    b2 = 1 - 6 * t3 ** 2 / np.maximum(t2 ** 3, 1e-300)
    return S, np.clip(b2, 0, 1)


def hopf_texture(X, rho, p=1, q=1, sign=+1):
    """Hopf-map texture n at positions X (3,...) with scale rho (rule V4). (z1^p, z2^q) for index p*q."""
    r2 = (X ** 2).sum(0) / rho ** 2
    u = np.stack([2 * X[0] / rho, 2 * X[1] / rho, 2 * X[2] / rho, r2 - 1]) / (r2 + 1)
    z1 = u[0] + 1j * u[1]; z2 = u[2] + 1j * u[3]
    Z1, Z2 = z1 ** p, z2 ** q
    nn = np.sqrt(abs(Z1) ** 2 + abs(Z2) ** 2)
    Z1, Z2 = Z1 / nn, Z2 / nn
    w = 2 * Z1 * np.conj(Z2)
    n = np.stack([w.real, w.imag, abs(Z1) ** 2 - abs(Z2) ** 2])
    return sign * n


def _windings(f):
    """oriented winding of arg f round each plaquette; returns the 3 arrays W[mu] shape of f (corner index)."""
    ph = np.angle(f)
    fold = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
    out = []
    for mu in range(3):
        nu, la = (mu + 1) % 3, (mu + 2) % 3
        a = ph; b = np.roll(ph, -1, nu); cc = np.roll(np.roll(ph, -1, nu), -1, la); d = np.roll(ph, -1, la)
        w = (fold(b - a) + fold(cc - b) + fold(d - cc) + fold(a - d)) / (2 * np.pi)
        out.append(np.rint(w).astype(int))
    return out


def preimage_curve(n, w0, h=1.0):
    """directed dual-lattice segments (midpoint (M,3), vector (M,3)) of the preimage of the sphere point w0 (stereographic)."""
    w = (n[0] + 1j * n[1]) / np.maximum(1 + n[2], 1e-12)
    f = w - w0
    W = _windings(f)
    mids = []; vecs = []
    e = np.eye(3)
    for mu in range(3):
        nu, la = (mu + 1) % 3, (mu + 2) % 3
        idx = np.argwhere(W[mu] != 0)
        for ix in idx:
            sgn = W[mu][tuple(ix)]
            m = ix.astype(float) + 0.5 * e[nu] + 0.5 * e[la]
            mids.append(m); vecs.append(sgn * e[mu])
    if not mids: return np.zeros((0, 3)), np.zeros((0, 3))
    return np.array(mids) * h, np.array(vecs) * h


def _subdiv(m, v, k=3):
    off = (np.arange(k) + 0.5) / k - 0.5
    M = (m[:, None, :] + v[:, None, :] * off[None, :, None]).reshape(-1, 3)
    V = np.repeat(v / k, k, axis=0)
    return M, V


def gauss_link(c1, c2, box=None, k=3):
    m1, v1 = _subdiv(*c1, k); m2, v2 = _subdiv(*c2, k)
    if len(m1) == 0 or len(m2) == 0: return 0.0
    tot = 0.0
    for a in range(0, len(m1), 400):
        r = m1[a:a + 400, None, :] - m2[None, :, :]
        if box is not None: r = r - box * np.rint(r / box)
        d3 = (r ** 2).sum(-1) ** 1.5 + 1e-12
        cr = np.cross(v1[a:a + 400, None, :], v2[None, :, :])
        tot += ((cr * r).sum(-1) / d3).sum()
    return tot / (4 * np.pi)


def hopf_index(n, h=1.0, periodic=(True, True, False), pts=(1.0, 1j)):
    """Hopf index by preimage linking (primary method). Returns (index_int, raw_float, nseg)."""
    c1 = preimage_curve(n, pts[0], h); c2 = preimage_curve(n, pts[1], h)
    box = np.array([n.shape[1 + i] * h if periodic[i] else 0 for i in range(3)], float)
    box = np.where(box > 0, box, 1e30)
    L = -gauss_link(c1, c2, box)  # sign convention: Hopf map of rule V4 has index +1
    return int(np.rint(L)), L, (len(c1[0]), len(c2[0]))


def hopf_AB(n, h):
    """Whitehead integral (1/16 pi^2) int A.B with F_ij = n.(d_i n x d_j n), periodic FFT Poisson (rule V4)."""
    g = [np.gradient(n, h, axis=i + 1) for i in range(3)]
    Bv = np.empty((3,) + n.shape[1:])
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        Bv[i] = (n * np.cross(g[j], g[k], axis=0)).sum(0) * 1.0  # (1/2) eps_ijk F_jk = F_jk for cyclic
    Nx, Ny, Nz = n.shape[1:]
    kk = [2 * np.pi * np.fft.fftfreq(m, d=h) for m in (Nx, Ny, Nz)]
    KX, KY, KZ = np.meshgrid(*kk, indexing='ij'); K2 = KX ** 2 + KY ** 2 + KZ ** 2; K2[0, 0, 0] = 1
    Bf = np.fft.fftn(Bv, axes=(1, 2, 3))
    kv = np.stack([KX, KY, KZ])
    Af = 1j * np.cross(kv, Bf, axis=0) / K2  # curl A = B with div A = 0: A = i k x B / k^2
    A = np.real(np.fft.ifftn(Af, axes=(1, 2, 3)))
    return float((A * Bv).sum() * h ** 3 / (16 * np.pi ** 2))


# =====================================================================================================
# defects
# =====================================================================================================
def defect_mask(c, S0frac=0.5, bax=0.5):
    S, b2 = biax_S(c)
    return (S < S0frac) | (b2 > bax)


def defect_summary(c, h, periodic=(True, True, False)):
    """cells with S < 0.5 S_0 (S in units of S_0 = 1 since Q~ = Q/S_0; S here is Q~ based) or biaxiality > 0.5.
    skeleton length approximated by the medial voxels (local maxima of the distance transform) times h; loops by the
    number of independent cycles of the 26-connected medial graph."""
    m = defect_mask(c)
    out = dict(cells=int(m.sum()), frac=float(m.mean()))
    if m.sum() == 0:
        out.update(length=0.0, ncomp=0, loops=0); return out
    lab, nc = ndimage.label(m, structure=np.ones((3, 3, 3)))
    dt = ndimage.distance_transform_edt(m)
    med = m & (dt >= ndimage.maximum_filter(dt, size=3) - 1e-9) & (dt > 0)
    # thin the medial set by keeping voxels that are strict local maxima within the 3x3x3 (ties kept) : approximate
    L = med.sum() * h
    # cycles: graph of 26-connected medial voxels (approximate)
    pts = np.argwhere(med)
    nv = len(pts); ne = 0
    if nv:
        idx = {tuple(p): i for i, p in enumerate(pts)}
        for p in pts:
            for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                if tuple(p + d) in idx: ne += 1
        lab2, nc2 = ndimage.label(med, structure=np.ones((3, 3, 3)))
    else:
        nc2 = 0
    out.update(length=float(L), ncomp=int(nc), medial=int(nv), loops=int(max(0, ne - nv + nc2)))
    return out


def unwrap_center(c, shift_axes=(0, 1)):
    """roll lateral axes so that the weight (1 - n_z) is centred (for the periodic linking integral)."""
    n = director(c)
    w = 1 - n[2]
    out = c
    for ax in shift_axes:
        a = np.arange(c.shape[1 + ax]); th = 2 * np.pi * a / len(a)
        ww = w.sum(axis=tuple(i for i in (0, 1, 2) if i != ax))
        ph = np.angle((ww * np.exp(1j * th)).sum())
        cen = (ph % (2 * np.pi)) / (2 * np.pi) * len(a)
        out = np.roll(out, int(round(len(a) / 2 - cen)), axis=1 + ax)
    return out
