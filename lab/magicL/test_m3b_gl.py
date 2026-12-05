"""Unit tests for m3b_gl (Part A1, A2, A3, A9 control, radial reference). Small grids; run under the lab lock."""
import unittest, numpy as np
from m3b_gl import GL, vortex_box, abrikosov_cell, radial, fold, TWO_PI


def rand_state(g, rng, scale=0.7):
    N = g.N
    psi = scale * (rng.standard_normal(N) + 1j * rng.standard_normal(N))
    return psi, rng.uniform(-1, 1, N) * g.mx, rng.uniform(-1, 1, N) * g.my


class TestA(unittest.TestCase):
    def test_a1_gradient_against_finite_difference(self):
        rng = np.random.default_rng(1)
        for per, shape, hx, hy in [((True, True), (6, 5), .4, .5), ((False, False), (7, 6), .5, .5), ((True, True), (9, 1), .5, .5)]:
            g = GL(shape, hx, hy, 1.3, periodic=per, H=0.3, a_s=rng.uniform(-1, 1, shape))
            if shape[1] == 1: g.ftx[:] = False
            psi, tx, ty = rand_state(g, rng, 0.5)
            # keep plaquette angles away from the fold discontinuity
            tx *= .05; ty *= .05
            x = g.pack(psi, tx, ty); E0, G0 = g.fun(x)
            for _ in range(20):
                i = rng.integers(len(x)); d = 1e-6; xp = x.copy(); xm = x.copy(); xp[i] += d; xm[i] -= d
                fd = (g.fun(xp)[0] - g.fun(xm)[0]) / (2 * d)
                self.assertLess(abs(fd - G0[i]), 1e-7 * max(1, abs(G0[i]), np.abs(G0).max()))

    def test_a1_gauge_invariance(self):
        rng = np.random.default_rng(2)
        g = GL((8, 6), .5, .5, 1.1, periodic=(True, True))
        psi, tx, ty = rand_state(g, rng, 0.6); tx *= .05; ty *= .05
        E0 = sum(g.terms(psi, tx, ty).values())
        for _ in range(20):
            chi = rng.uniform(-np.pi, np.pi, g.N)
            ps = psi * np.exp(1j * chi)
            # D psi covariant: theta_x -> theta_x + chi(x+1) - chi(x)   (U psi' ~ e^{-i theta} psi')
            tx2 = tx + np.roll(chi, -1, 0) - chi; ty2 = ty + np.roll(chi, -1, 1) - chi
            E1 = sum(g.terms(ps, tx2, ty2).values())
            self.assertLess(abs(E1 - E0), 1e-12 * abs(E0))

    def test_a2_uniform_state(self):
        for hx in (.25, .5):
            g = GL((12, 12), hx, hx, 2.0)
            one = np.ones((12, 12), complex); z = np.zeros((12, 12))
            self.assertLess(abs(sum(g.terms(one, z, z).values()) / g.area + 0.5), 1e-14)
            self.assertEqual(sum(g.terms(0 * one, z, z).values()), 0.0)
            self.assertLess(g.maxgrad(one, z, z), 1e-12)

    def test_a3_flux_quantisation_and_winding(self):
        g, st, _ = vortex_box(1.0, 4, 0.25)
        (psi, tx, ty), E, _ = g.minimize(*st, maxiter=3000)
        self.assertLess(abs(g.flux(tx, ty) - TWO_PI), 1e-12)
        N = g.N[0]; c = N // 2   # loop of 8 xi side: boundary of the square of half-width 4 xi (= the box edge)
        ring = [(i, 0) for i in range(N)] + [(N - 1, j) for j in range(1, N)] + [(i, N - 1) for i in range(N - 2, -1, -1)] + [(0, j) for j in range(N - 2, 0, -1)]
        ph = np.angle([psi[p] for p in ring]); w = fold(np.diff(np.append(ph, ph[0]))).sum() / TWO_PI
        self.assertAlmostEqual(w, 1.0, places=12)

    def test_a9_reversed_flow_rises(self):
        g, st, _ = vortex_box(1.0, 3, 0.5)
        (psi, tx, ty), E, _ = g.minimize(*st, maxiter=200)
        E0 = g.eg(psi, tx, ty)[0]
        p2, x2, y2, _ = g.flow_step(psi, tx, ty, 0.1, sign=-1.0)
        self.assertGreater(g.eg(p2, x2, y2)[0], E0)

    def test_radial_bogomolny(self):
        r = radial(1 / np.sqrt(2), 1)
        self.assertLess(abs(r['eps'] - TWO_PI) / TWO_PI, 1e-3)


if __name__ == '__main__':
    unittest.main()
