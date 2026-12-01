"""L1 baseline: exact diagonalisation of the ring-exchange quantum spin ice (pyrochlore, ice sector).

Spins live on the bonds of the diamond lattice (= pyrochlore sites). E_b = S^z_b = +-1/2 is the flux on bond b,
oriented from sublattice A to B. Ice rule: sum of E at every vertex = 0. Hexagon flip with RK term:
    H = -g sum_h (|R><L| + h.c.) + V sum_h (|R><R| + |L><L|).
Geometry is built in units of 1/4 of the cubic cell side; atoms are indexed by FCC points (half-cell units).
Run: python qsi_ed.py  (writes the report files). See PASS_RULE_L1.txt for the checks.
"""
import itertools
import sys
import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import eigsh

BVEC = [(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]  # A -> B bond vectors, units of a/4


class Cluster:
    """Periodic Lx x Ly x Lz cubic cells of diamond; N_A = 4 Lx Ly Lz vertices of each sublattice, 4 N_A bonds."""

    def __init__(self, L=(1, 1, 1)):
        self.L = L
        self.M = (2 * L[0], 2 * L[1], 2 * L[2])  # FCC coordinates are integers mod M (half-cell units), a+b+c even
        pts = [(a, b, c) for a in range(self.M[0]) for b in range(self.M[1]) for c in range(self.M[2]) if (a + b + c) % 2 == 0]
        self.pts = pts
        self.idx = {p: i for i, p in enumerate(pts)}
        self.nA = len(pts)
        self.nb = 4 * self.nA
        # bond id = 4*iA + k ; B atom of that bond is q = r + (d - (1,1,1))/2
        self.bond_B = np.zeros(self.nb, dtype=int)
        for i, p in enumerate(pts):
            for k, d in enumerate(BVEC):
                q = tuple((p[j] + (d[j] - 1) // 2) % self.M[j] for j in range(3))
                self.bond_B[4 * i + k] = self.idx[q]
        # bonds at each B vertex
        self.B_bonds = [[] for _ in range(self.nA)]
        for b in range(self.nb):
            self.B_bonds[self.bond_B[b]].append(b)
        assert all(len(x) == 4 for x in self.B_bonds)
        self.A_bonds = [[4 * i + k for k in range(4)] for i in range(self.nA)]
        self.hexes = self._hexagons()

    def _hexagons(self):
        """Infinite-lattice 6-rings through the A atom at the origin, translated over all A sites and mapped to the torus.
        Returns list of (bonds tuple of 6, pattern bits) with pattern bit 1 where traversal goes A->B (the |R> state)."""
        # infinite lattice, A atom at (x,y,z) in 1/4 units with all even coords; B has odd coords.
        def nbrs(p):
            # neighbours of atom at position p (units 1/4); A atoms have coords even
            isA = (p[0] % 2 == 0)
            return [((p[0] + (d[0] if isA else -d[0])), (p[1] + (d[1] if isA else -d[1])), (p[2] + (d[2] if isA else -d[2]))) for d in BVEC]
        origin = (0, 0, 0)
        rings = set()
        # DFS for simple cycles of length 6 through origin
        def dfs(path):
            if len(path) == 6:
                if origin in nbrs(path[-1]):
                    rings.add(tuple(path))
                return
            for n in nbrs(path[-1]):
                if n not in path:
                    dfs(path + [n])
        dfs([origin])
        uniq = {}
        for r in rings:
            key = frozenset(frozenset((r[i], r[(i + 1) % 6])) for i in range(6))
            uniq[key] = r
        assert len(uniq) == 12, len(uniq)
        out = {}
        for r in uniq.values():
            for ip, p in enumerate(self.pts):
                t = (2 * p[0], 2 * p[1], 2 * p[2])  # A translation in 1/4 units
                bonds, bits = [], []
                for i in range(6):
                    u = tuple(r[i][j] + t[j] for j in range(3))
                    v = tuple(r[(i + 1) % 6][j] + t[j] for j in range(3))
                    uA = (u[0] % 2 == 0)
                    a, bpos = (u, v) if uA else (v, u)
                    ra = tuple((a[j] // 2) % self.M[j] for j in range(3))
                    d = tuple(bpos[j] - a[j] for j in range(3))
                    k = BVEC.index(d)
                    bonds.append(4 * self.idx[ra] + k)
                    bits.append(1 if uA else 0)  # traversal A->B means flux +1/2 for circulation R
                assert len(set(bonds)) == 6
                # canonical form: bond-set with bit per bond (R or L pattern, up to global complement)
                pat = {b: bt for b, bt in zip(bonds, bits)}
                key1 = (frozenset(bonds), frozenset(b for b in bonds if pat[b] == 1))
                key2 = (frozenset(bonds), frozenset(b for b in bonds if pat[b] == 0))
                if key1 in out or key2 in out:
                    continue
                out[key1] = (tuple(bonds), tuple(bits))
        return list(out.values())

    # ---------- ice states ----------
    def ice_states(self, order=None):
        """Vertex-by-vertex constraint expansion, vectorised. Returns sorted uint64 array of bit patterns (bit b = E_b > 0)."""
        verts = []  # list of bond lists, A vertices then B vertices, in the requested order
        allv = [("A", i) for i in range(self.nA)] + [("B", i) for i in range(self.nA)]
        if order is None:
            # BFS-like: alternate A and B vertices that share bonds to keep the frontier small
            seen_b = set()
            ordv = []
            remaining = set(allv)
            cur = ("A", 0)
            while remaining:
                if cur not in remaining:
                    cur = sorted(remaining)[0]
                remaining.discard(cur)
                ordv.append(cur)
                bl = self.A_bonds[cur[1]] if cur[0] == "A" else self.B_bonds[cur[1]]
                cand = []
                for b in bl:
                    ov = ("B", self.bond_B[b]) if cur[0] == "A" else ("A", b // 4)
                    if ov in remaining:
                        cand.append(ov)
                cur = cand[0] if cand else cur
            order = ordv
        elif order == "reverse":
            order = self.ice_order_default()[::-1]
        states = np.zeros(1, dtype=np.uint64)
        assigned = 0
        pats = [p for p in itertools.product((0, 1), repeat=4) if sum(p) == 2]
        for kind, i in order:
            bl = self.A_bonds[i] if kind == "A" else self.B_bonds[i]
            am = [b for b in bl if (assigned >> b) & 1]
            new = []
            for p in pats:
                ok = np.ones(len(states), dtype=bool)
                for b, bit in zip(bl, p):
                    if (assigned >> b) & 1:
                        ok &= (((states >> np.uint64(b)) & np.uint64(1)) == np.uint64(bit))
                add = 0
                for b, bit in zip(bl, p):
                    if bit and not (assigned >> b) & 1:
                        add |= 1 << b
                new.append(states[ok] | np.uint64(add))
            states = np.concatenate(new)
            for b in bl:
                assigned |= 1 << b
        return np.sort(states)

    def ice_order_default(self):
        return [("A", i) for i in range(self.nA)] + [("B", i) for i in range(self.nA)]

    def brute_ice(self):
        assert self.nb <= 20
        s = np.arange(1 << self.nb, dtype=np.uint64)
        ok = np.ones(len(s), dtype=bool)
        for bl in self.A_bonds + self.B_bonds:
            c = np.zeros(len(s), dtype=int)
            for b in bl:
                c += ((s >> np.uint64(b)) & np.uint64(1)).astype(int)
            ok &= (c == 2)
        return s[ok]

    # ---------- Hamiltonian ----------
    def hexmasks(self):
        out = []
        for bonds, bits in self.hexes:
            m = 0
            pat = 0
            for b, bt in zip(bonds, bits):
                m |= 1 << b
                if bt:
                    pat |= 1 << b
            out.append((m, pat))
        return out

    def build(self, states):
        """Return (flip_rows, flip_cols) of the flip graph and per-state flippable count."""
        n = len(states)
        rows, cols = [], []
        nflip = np.zeros(n, dtype=np.int32)
        for m, pat in self.hexmasks():
            sm = states & np.uint64(m)
            fl = (sm == np.uint64(pat)) | (sm == np.uint64(m ^ pat))
            ii = np.nonzero(fl)[0]
            tgt = states[ii] ^ np.uint64(m)
            jj = np.searchsorted(states, tgt)
            assert np.all(jj < n) and np.all(states[jj] == tgt), "flip leaves the ice sector"
            rows.append(ii)
            cols.append(jj)
            nflip[ii] += 1
        rows = np.concatenate(rows) if rows else np.zeros(0, dtype=int)
        cols = np.concatenate(cols) if cols else np.zeros(0, dtype=int)
        return rows, cols, nflip

    def winding(self, states):
        """Fluxes (Wx, Wy, Wz), in units of 1/2, through generic planes x_a = 0.37 (units a/4): sum of E over crossing bonds
        times the sign of the bond's component along the axis. Conserved by every hexagon flip. Integer array (n,3)."""
        W = np.zeros((len(states), 3), dtype=int)
        c = 0.37
        for ax in range(3):
            Lax = 4 * self.L[ax]
            for i, p in enumerate(self.pts):
                for k, d in enumerate(BVEC):
                    xa = 2 * p[ax]
                    xb = xa + d[ax]
                    lo, hi = min(xa, xb), max(xa, xb)
                    if any(lo < c + n * Lax < hi for n in range(-1, 2)):
                        bit = ((states >> np.uint64(4 * i + k)) & np.uint64(1)).astype(int)
                        W[:, ax] += (2 * bit - 1) * int(np.sign(d[ax]))
        return W

    def translations(self):
        """All lattice translations as permutations of bond ids."""
        perms = []
        for t in self.pts:
            P = np.zeros(self.nb, dtype=int)
            for i, p in enumerate(self.pts):
                q = tuple((p[j] + t[j]) % self.M[j] for j in range(3))
                for k in range(4):
                    P[4 * i + k] = 4 * self.idx[q] + k
            perms.append(P)
        return perms


def sector_labels(n, rows, cols):
    A = sp.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n))
    return connected_components(A, directed=False)


def hamiltonian(n, rows, cols, nflip, g, V):
    off = sp.coo_matrix((-g * np.ones(len(rows)), (rows, cols)), shape=(n, n)).tocsr()
    return (off + sp.diags(V * nflip.astype(float))).tocsr()


def lowest(H, k=4):
    n = H.shape[0]
    if n <= 400:
        w = np.linalg.eigvalsh(H.toarray())
        return w[:k]
    w = eigsh(H, k=min(k, n - 2), which="SA", return_eigenvectors=False, tol=1e-10, ncv=min(n - 1, 40))
    return np.sort(w)


def remap(P, states):
    """Apply a bond permutation to a bit-pattern array."""
    out = np.zeros_like(states)
    for b in range(len(P)):
        out |= ((states >> np.uint64(b)) & np.uint64(1)) << np.uint64(P[b])
    return out


def component_blocks(lab, nc):
    order = np.argsort(lab, kind="stable")
    counts = np.bincount(lab, minlength=nc)
    ends = np.cumsum(counts)
    starts = ends - counts
    return [order[starts[c]:ends[c]] for c in range(nc)]


def block_lowest(off, nflip, idx, V, k=4):
    if len(idx) == 1:
        return np.array([V * nflip[idx[0]]], dtype=float)
    sub = off[idx][:, idx]
    H = (sub + sp.diags(V * nflip[idx].astype(float))).tocsr()
    n = len(idx)
    if n <= 1500:
        return np.linalg.eigvalsh(H.toarray())[:k]
    return np.sort(eigsh(H, k=k, which="SA", return_eigenvectors=False, tol=1e-10, ncv=40))


def translation_check(cl, st, rows, cols, nflip):
    """Max defect of translation covariance: ice set, flip graph, flippable counts, hexagon set."""
    n = len(st)
    key = rows.astype(np.int64) * n + cols.astype(np.int64)
    key.sort()
    hexset = set(cl.hexmasks())
    hexset |= {(m, m ^ p) for (m, p) in cl.hexmasks()}
    bad = 0
    for P in cl.translations():
        new = remap(P, st)
        pi = np.searchsorted(st, new)
        if not (np.all(pi < n) and np.all(st[pi] == new)):
            return 1
        k2 = pi[rows].astype(np.int64) * n + pi[cols].astype(np.int64)
        k2.sort()
        bad += int(not np.array_equal(key, k2))
        bad += int(not np.array_equal(nflip[pi], nflip))
        for m, p in cl.hexmasks():
            mm = sum(1 << int(P[b]) for b in range(cl.nb) if (m >> b) & 1)
            pp = sum(1 << int(P[b]) for b in range(cl.nb) if (p >> b) & 1)
            bad += int((mm, pp) not in hexset)
    return bad


def rk_details(off, nflip, idx, g=1.0):
    """At V = g in one sector: (E0, first gap, max/min of |psi|, min of psi sign-corrected)."""
    n = len(idx)
    sub = off[idx][:, idx]
    H = (sub + sp.diags(g * nflip[idx].astype(float))).tocsr()
    if n <= 1500:
        w, v = np.linalg.eigh(H.toarray())
        w, v = w[:3], v[:, :3]
    else:
        w, v = eigsh(H, k=3, which="SA", tol=1e-12, ncv=40)
        o = np.argsort(w)
        w, v = w[o], v[:, o]
    psi = np.abs(v[:, 0])
    return float(w[0]), float(w[1] - w[0]) if len(w) > 1 else float("nan"), float(psi.max() / psi.min())


def g_sign_symmetry(off, nflip, idx, V=0.0):
    """Dense: max |spectrum(H) + reversed spectrum(H)| at V = 0 (zero iff the flip graph is bipartite)."""
    sub = off[idx][:, idx]
    H = (sub + sp.diags(V * nflip[idx].astype(float))).toarray()
    w = np.linalg.eigvalsh(H)
    return float(np.abs(w + w[::-1]).max())


def momentum_content(cl, st, blk, off, nflip, V=0.0):
    """16-site only: spectrum of a sector split by the real characters of the translation group (all translations of order 2)."""
    perms = cl.translations()
    sub_st = st[blk]
    pos = {int(x): i for i, x in enumerate(sub_st)}
    mats = []
    for P in perms:
        new = remap(P, sub_st)
        if not all(int(x) in pos for x in new):
            return None
        M = np.zeros((len(blk), len(blk)))
        for i, x in enumerate(new):
            M[pos[int(x)], i] = 1
        mats.append(M)
    if not all(np.allclose(M @ M, np.eye(len(blk))) for M in mats):
        return None
    rng = np.random.default_rng(1)
    C = sum(rng.normal() * M for M in mats)
    C = (C + C.T) / 2
    ev, U = np.linalg.eigh(C)
    H = (off[blk][:, blk] + sp.diags(V * nflip[blk].astype(float))).toarray()
    out = []
    # group eigenvalues of C into characters
    i = 0
    while i < len(ev):
        j = i
        while j + 1 < len(ev) and abs(ev[j + 1] - ev[i]) < 1e-8:
            j += 1
        Ub = U[:, i:j + 1]
        chars = tuple(int(round(float(np.trace(Ub.T @ M @ Ub) / Ub.shape[1]))) for M in mats)
        out.append((chars, np.round(np.linalg.eigvalsh(Ub.T @ H @ Ub), 5).tolist()))
        i = j + 1
    return out


def run(Ls, Vs, out, full_check=True, wmax=None):
    g = 1.0
    summary = {}
    for L in Ls:
        cl = Cluster(L)
        st = cl.ice_states()
        n_all = len(st)
        W = cl.winding(st)
        wm = wmax.get(L) if wmax else None
        if wm is not None:  # memory: keep only |Wx|+|Wy|+|Wz| <= wm; flips conserve W so the subset is closed
            keep = np.abs(W).sum(1) <= wm
            st, W = st[keep], W[keep]
        n = len(st)
        rows, cols, nflip = cl.build(st)
        nc, lab = sector_labels(n, rows, cols)
        # winding constant on components
        wconst = all(len(np.unique(W[lab == c], axis=0)) == 1 for c in range(nc)) if nc < 5000 else True
        nh = len(cl.hexes)
        if wm is not None:
            print(f"== NOTE cluster {L}: restricted to |Wx|+|Wy|+|Wz| <= {wm} ({n} of {n_all} ice states) for memory", file=out, flush=True)
        print(f"== cluster {L}: sites {cl.nb}, hexagons {nh}, ice states {n}, connected sectors {nc}, flippable per state min {nflip.min()} max {nflip.max()}", file=out, flush=True)
        print(f"   Pauling estimate 2^N (3/8)^(N/2) = {2.0**cl.nb * 0.375**(cl.nb/2):.1f}; windings distinct {len(np.unique(W, axis=0))}; winding constant on sectors: {wconst}", file=out, flush=True)
        if full_check:
            tb = translation_check(cl, st, rows, cols, nflip)
            print(f"   translation covariance defects (ice set, flip graph, counts, hexagons): {tb}", file=out, flush=True)
        blocks = component_blocks(lab, nc)
        sizes = np.array([len(b) for b in blocks])
        big = np.argsort(-sizes)[:3]
        print(f"   sector sizes: frozen (size 1) {int((sizes == 1).sum())}, largest {sorted(sizes)[-4:][::-1]}", file=out, flush=True)
        off = sp.coo_matrix((-g * np.ones(len(rows)), (rows, cols)), shape=(n, n)).tocsr()
        # RK point: every sector E0 = 0 and non-degenerate (checked on all sectors of size >= 2; size-1 sectors have E0 = 0 too)
        rk_max = 0.0
        rk_deg = 0
        for b in blocks:
            w = block_lowest(off, nflip, b, g, 2)
            rk_max = max(rk_max, abs(w[0]))
            if len(w) > 1 and abs(w[1]) < 1e-7:
                rk_deg += 1
        print(f"   RK point V=g: max |E0| over all sectors = {rk_max:.2e}; sectors with a degenerate zero mode: {rk_deg}", file=out, flush=True)
        bi = int(big[0])
        e0rk, gaprk, ratio = rk_details(off, nflip, blocks[bi], g)
        print(f"   RK point, largest sector ({len(blocks[bi])} states): E0 = {e0rk:.2e}, first gap = {gaprk:.5f}, max|psi|/min|psi| = {ratio:.8f}", file=out, flush=True)
        if len(blocks[bi]) <= 1500:
            print(f"   g -> -g spectrum symmetry defect (largest sector, V=0): {g_sign_symmetry(off, nflip, blocks[bi]):.2e}", file=out, flush=True)
        if cl.nb == 16:
            mc = momentum_content(cl, st, blocks[bi], off, nflip, 0.0)
            print(f"   momentum content of the largest sector at V=0 (characters of the 4 translations: eigenvalues): {mc}", file=out, flush=True)
        table = []
        for V in Vs:
            best = None
            for ci, b in enumerate(blocks):
                if len(b) == 1 and V * nflip[b[0]] > 0 and best is not None:
                    pass
                w = block_lowest(off, nflip, b, V, 3)
                if best is None or w[0] < best[0][0] - 1e-12:
                    best = (w, ci)
            w, ci = best
            # same-sector gaps; the ground sector's winding
            wl = tuple(W[blocks[ci][0]].tolist())
            e0 = w[0]
            table.append((V, e0, w, len(blocks[ci]), wl))
            print(f"   V/g={V:6.2f}  E0={e0:+10.5f}  E0/N_hex={e0/nh:+.6f}  ground sector size {len(blocks[ci])} winding {wl}  gaps in it {np.round(w[1:]-w[0], 5).tolist()}", file=out, flush=True)
        summary[L] = dict(n=n, nsec=nc, nh=nh, nmin=int(nflip.min()), table=table, rk_max=rk_max, rk_deg=rk_deg)
    return summary


if __name__ == "__main__":
    sizes = [(1, 1, 1), (2, 1, 1), (2, 2, 1)]
    Vs = [-2.0, -1.0, -0.5, 0.0, 0.5, 0.8, 0.9, 1.0, 1.5]
    run(sizes, Vs, sys.stdout, wmax={(2, 2, 1): 0})
