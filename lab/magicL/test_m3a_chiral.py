"""Unit tests for the M-Lab 3a core (small cells, seconds). Run: lab/.venv/bin/python -m unittest lab.magicL.test_m3a_chiral"""
import os, sys, unittest
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m3a_chiral import *


class T(unittest.TestCase):
    def fd(self, b, c, rng, n=4):
        E, F = b.EF(c)
        for _ in range(n):
            v = rng.standard_normal(c.shape); d = 2e-3 / np.abs(v).max()
            f_ = lambda m: b.EF(c + m * d * v)[0]
            fd = (8 * (f_(1) - f_(-1)) - (f_(2) - f_(-2))) / (12 * d)
            an = (F * v).sum() * b.h ** 3
            self.assertLess(abs(fd - an) / abs(an), 1e-7)

    def test_gradient_dirichlet_and_periodic(self):
        rng = np.random.default_rng(0)
        for zper, sg, Cf in [(False, 1, 0), (False, -1, 0.7), (True, 1, 0.4), (True, -1, 0)]:
            b = Box((6, 7, 5), 0.3, 0.8, 0.6, zper=zper, sgn=sg, Cf=Cf, afield=(1, .2, .3))
            self.assertLess(0, 1)
            self.fd(b, 0.5 * rng.standard_normal((5, 6, 7, 5)), rng)

    def test_landau_minimum_at_S0(self):
        for th in (0.5, 0.8, 0.95):
            S0, A, Bc = landau_params(th)
            self.assertAlmostEqual(2 * A - 3 * Bc + 4, 0, 12)

    def test_terms_sum(self):
        b = Box((6, 6, 5), 0.3, 0.8, 0.8, Cf=0.5)
        c = 0.4 * np.random.default_rng(1).standard_normal((5, 6, 6, 5))
        T_, dec = b.decomposition(c)
        self.assertLess(dec, 1e-12)

    def test_helix_density_exact_uniaxial(self):
        # uniform helix n=(cos qz, sin qz,0), q=q0: chiral+frank = -s^2 per unit E_u (K q0^2/2 convention: -L S^2 q0^2)
        N = 256; q = 1.0; h = 2 * np.pi / N
        b = Box((1, 1, N), h, 0.5, 0.8, zper=True)
        z = (np.arange(N) + 0.5) * h
        n = np.stack([np.cos(q * z), np.sin(q * z), 0 * z])[:, None, None, :]
        T_ = b.terms(uniaxial_c(n))
        self.assertAlmostEqual(T_['frank'] / b.vol + T_['chiral'] / b.vol, -1.0, delta=2e-4)

    def test_flow_energy_never_rises(self):
        b = Box((12, 12, 9), 0.4, 0.8, 0.8)
        rng = np.random.default_rng(2)
        c = np.broadcast_to(uniaxial_c([0, 0, 1.0])[:, None, None, None], (5, 12, 12, 9)).copy() + 0.2 * rng.standard_normal((5, 12, 12, 9))
        c2, info = b.flow(c, dt=0.05, nsteps=60)
        self.assertEqual(info['rises'], 0)
        self.assertLess(info['E'], b.EF(c)[0])

    def test_hopf_index_tool(self):
        N = 48; x = (np.arange(N) - (N - 1) / 2)
        X = np.stack(np.meshgrid(x, x, x, indexing='ij'))
        n = hopf_texture(X, 8.0)
        self.assertEqual(hopf_index(n, 1.0, periodic=(False,) * 3)[0], 1)
        self.assertEqual(hopf_index(hopf_texture(X * np.array([-1, 1, 1])[:, None, None, None], 8.0), 1.0, periodic=(False,) * 3)[0], -1)

    def test_rotation_invariance_of_energy(self):
        # rigid rotation of the whole texture by 90 degrees about z in a fully periodic cube (lattice symmetry)
        b = Box((8, 8, 8), 0.4, 0.8, 0.8, zper=True)
        c = 0.5 * np.random.default_rng(3).standard_normal((5, 8, 8, 8))
        Q = Q_from_c(c)
        R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]])
        Qr = np.einsum('ia,jb,ab...->ij...', R, R, Q)
        Qr = np.rot90(Qr, 1, axes=(2, 3))
        cr = np.einsum('aij,ij...->a...', BAS, Qr)
        self.assertAlmostEqual(b.EF(c)[0], b.EF(np.ascontiguousarray(cr))[0], places=9)


if __name__ == '__main__':
    unittest.main()
