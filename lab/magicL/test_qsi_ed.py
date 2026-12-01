"""Unit tests for the L1 ED baseline (PASS_RULE_L1.txt part A). 16 and 32 sites only (fast)."""
import numpy as np
import scipy.sparse as sp
import unittest
import qsi_ed as q


_CACHE = {}


def build_sys(L):
    if L not in _CACHE:
        cl = q.Cluster(L)
        st = cl.ice_states()
        rows, cols, nflip = cl.build(st)
        nc, lab = q.sector_labels(len(st), rows, cols)
        blocks = q.component_blocks(lab, nc)
        off = sp.coo_matrix((-np.ones(len(rows)), (rows, cols)), shape=(len(st),) * 2).tocsr()
        _CACHE[L] = (cl, st, rows, cols, nflip, lab, blocks, off)
    return _CACHE[L]


SIZES = [(1, 1, 1), (2, 1, 1)]


class QSI(unittest.TestCase):
    def _impl_test_a1_hexagons_and_bonds(self, sysd):
        cl = sysd[0]
        assert len(cl.hexes) == cl.nb
        cnt = np.zeros(cl.nb, int)
        for bonds, bits in cl.hexes:
            assert len(set(bonds)) == 6
            for b in bonds:
                cnt[b] += 1
        assert (cnt == 6).all()
    def test_a1_hexagons_and_bonds(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_a1_hexagons_and_bonds(build_sys(L))

    def test_a1_ice_count_independent(self):
        cl = q.Cluster((1, 1, 1))
        assert np.array_equal(cl.ice_states(), cl.brute_ice())
        assert len(cl.brute_ice()) == 90

    def test_a1_two_vertex_orders_agree(self):
        cl = q.Cluster((2, 1, 1))
        other = cl.ice_order_default()
        assert np.array_equal(cl.ice_states(), cl.ice_states(order=other))

    def _impl_test_a1_every_state_is_ice(self, sysd):
        cl, st = sysd[0], sysd[1]
        for bl in cl.A_bonds + cl.B_bonds:
            c = sum(((st >> np.uint64(b)) & np.uint64(1)).astype(int) for b in bl)
            assert (c == 2).all()
    def test_a1_every_state_is_ice(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_a1_every_state_is_ice(build_sys(L))

    def _impl_test_a2_closure_and_symmetric(self, sysd):
        cl, st, rows, cols, nflip, lab, blocks, off = sysd
        # build() asserts closure internally; the matrix must be symmetric with unit entries
        assert (off != off.T).nnz == 0
        assert off.data.min() == -1 and off.data.max() == -1
    def test_a2_closure_and_symmetric(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_a2_closure_and_symmetric(build_sys(L))

    def _impl_test_a2_winding_constant_on_sectors(self, sysd):
        cl, st, rows, cols, nflip, lab, blocks, off = sysd
        W = cl.winding(st)
        for b in blocks:
            assert len(np.unique(W[b], axis=0)) == 1
    def test_a2_winding_constant_on_sectors(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_a2_winding_constant_on_sectors(build_sys(L))

    def _impl_test_a3_rk_point(self, sysd):
        cl, st, rows, cols, nflip, lab, blocks, off = sysd
        for b in blocks:
            w = q.block_lowest(off, nflip, b, 1.0, 2)
            assert abs(w[0]) < 1e-9
            if len(w) > 1:
                assert w[1] > 1e-7  # non-degenerate
        big = max(blocks, key=len)
        e0, gap, ratio = q.rk_details(off, nflip, big, 1.0)
        assert abs(e0) < 1e-9 and gap > 0 and abs(ratio - 1) < 1e-6
        for V in (0.9, 0.5):
            assert q.block_lowest(off, nflip, big, V, 1)[0] < -1e-6
        for V in (1.1, 1.5):
            assert q.block_lowest(off, nflip, big, V, 1)[0] > 1e-6
    def test_a3_rk_point(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_a3_rk_point(build_sys(L))

    def _impl_test_a4_bounds_monotone_concave(self, sysd):
        cl, st, rows, cols, nflip, lab, blocks, off = sysd
        big = max(blocks, key=len)
        Vs = np.linspace(-1, 2, 13)
        E = np.array([q.block_lowest(off, nflip, big, V, 1)[0] for V in Vs])
        assert (np.diff(E) >= -1e-9).all()
        assert (np.diff(E, 2) <= 1e-9).all()
        # E0(V) <= V * n_min over the sector's own states
        nmin = nflip[big].min()
        assert (E <= Vs * nmin + 1e-9).all()
        assert (-E <= nflip.max() + 1e-9 + np.maximum(-Vs, 0) * nflip.max()).all()
    def test_a4_bounds_monotone_concave(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_a4_bounds_monotone_concave(build_sys(L))

    def _impl_test_a5_translation_symmetry(self, sysd):
        cl, st, rows, cols, nflip = sysd[:5]
        assert q.translation_check(cl, st, rows, cols, nflip) == 0
    def test_a5_translation_symmetry(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_a5_translation_symmetry(build_sys(L))

    def _impl_test_closed_form_16_site_ground_energy(self, sysd):
        cl = sysd[0]
        if cl.nb != 16:
            return
        cl, st, rows, cols, nflip, lab, blocks, off = sysd
        # the largest 8-state sector is complete bipartite K_{4,4}: E0 = -4 g at V = 0, and the -g/+g spectrum is symmetric
        big = max(blocks, key=len)
        assert len(big) == 8
        assert abs(q.block_lowest(off, nflip, big, 0.0, 1)[0] + 4) < 1e-12
        assert q.g_sign_symmetry(off, nflip, big) < 1e-12
    def test_closed_form_16_site_ground_energy(self):
        for L in SIZES:
            with self.subTest(L=L):
                self._impl_test_closed_form_16_site_ground_energy(build_sys(L))


if __name__ == "__main__":
    unittest.main()
