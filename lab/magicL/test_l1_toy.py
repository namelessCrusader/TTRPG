"""Tests for the M-Lab 2 toy: hand cases for the core laws, one test per check of lab/magicL/PASS_RULE_M2.txt (and the addendum) asserting
the rule's thresholds, and MUTATION tests: a broken law must make its checks FAIL, otherwise the check is vacuous.
Run from the repo root:  python -m unittest discover -s lab/magicL -p test_l1_toy.py -v
A failing check test is a finding against a Level 1 law (see the report), not a reason to loosen a number here."""
import os
import sys
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l1_toy as L
import l1_toy_checks as C

_CACHE = {}


def run(name):
    if name not in _CACHE:
        _CACHE[name] = getattr(C, name)()
    return _CACHE[name]


class Base(unittest.TestCase):
    def verdict(self, r):
        self.assertTrue(r['passed'], msg='\n'.join([r['id'] + ' ' + r['title'], f"worst: {r['worst']}"] + r['notes']))

    def branches(self, r):                       # a sign or branch must appear in at least 1% of draws or the test is vacuous
        self.assertGreaterEqual(r['refused'], 0.01 * r['draws'], 'refused branch untested')
        self.assertGreaterEqual(r['paid'], 0.01 * r['draws'], 'paid branch untested')


class HandCases(unittest.TestCase):
    """Hand-computed one-line cases for the core laws (a toy bug is fixed only if shown by one of these)."""
    def test_kin1(self):                         # p = 1, v = 2, M = 1: 1*2 + 1/2 = 2.5
        self.assertEqual(float(L.kin1(1.0, 2.0, 1.0)), 2.5)

    def test_kin_vector(self):                   # same numbers in 3D, plus an orthogonal component: p = (1, 2, 0), v = (2, 0, 5), M = 2: 2 + 5/4
        self.assertEqual(float(L.kin(np.array([1.0, 2, 0]), np.array([2.0, 0, 5]), 0.5)), 3.25)

    def test_reflect_rest_infinite_mass(self):   # u = 0, M = inf: J' = J
        self.assertAlmostEqual(float(L.reflect_s(10.0, 0.0, 0.0)) - 10.0, 10.0, places=12)

    def test_reflect_first_order(self):          # J'/J = (1 - u)/(1 + u) at M = inf (notes 1b)
        s = float(L.reflect_s(1.0, 1e-4, 0.0))
        self.assertAlmostEqual(s - 1.0, (1 - 1e-4) / (1 + 1e-4), places=12)

    def test_launch_cherenkov(self):             # u = 2: R = J(1 - 2) + 0 = -J < 0
        p, R = L.launch(np.array([1.0]), np.array([[1.0, 0, 0]]), np.array([1.0]), np.array([[2.0, 0, 0]]), np.array([0.0]))
        self.assertAlmostEqual(float(R[0]), -1.0, places=12)

    def test_face_rest_infinite_mass(self):      # RF = .25, aF = .2, v = 0, M = inf, v1 = v2 = 3: J_R = 2.5, J_T = 6, A = 1.5 for J = 10
        f = L.face(np.array([10.0]), np.array([0.0]), np.array([3.0]), np.array([3.0]), np.array([0.25]), np.array([0.2]), np.array([0.0]))
        self.assertAlmostEqual(float(f['JR'][0]), 2.5, places=12)
        self.assertAlmostEqual(float(f['JT'][0]), 6.0, places=12)
        self.assertAlmostEqual(float(f['A'][0]), 1.5, places=12)
        self.assertAlmostEqual(float(f['p'][0]), 12.5 / 3 - 6.0 / 3, places=12)

    def test_face_mirror_moving_infinite_mass(self):   # RF = 1, v = 0.1 v1, M = inf: J_R = J 0.9/1.1
        f = L.face(np.array([1.0]), np.array([0.1]), np.array([1.0]), np.array([1.0]), np.array([1.0]), np.array([0.0]), np.array([0.0]))
        self.assertAlmostEqual(float(f['JR'][0]), 0.9 / 1.1, places=12)

    def test_pair_step_debit(self):              # kp = 1e-6, W = 2000: E = 1e-6 (4e6 - 1e6) = 3 J; C = 1 J -> W' with drop >= 1
        W2, drop, heat, ok = L.pair_step(np.array([2000.0]), np.array([1.0]))
        self.assertTrue(bool(ok[0]))
        self.assertGreaterEqual(float(drop[0]), 1.0)
        self.assertLess(float(drop[0]) - 1.0, 2 * L.KPAIR * 2000)       # surplus is under one quantum

    def test_pair_step_refused(self):            # C = 4 J > 3 J available
        self.assertFalse(bool(L.pair_step(np.array([2000.0]), np.array([4.0]))[3][0]))

    def test_toll_and_pe(self):                  # 2 kg up 3 m: 2 * 9.81 * 3
        self.assertAlmostEqual(float(L.toll(2.0, 0.0, 3.0)), 58.86, places=12)
        self.assertAlmostEqual(float(L.grav_pe(2.0, 3.0)), 58.86, places=12)

    def test_store_numbers(self):                # B_c0 = 2 e_1 rho / M_s = 4800 T for the gem class
        self.assertAlmostEqual(L.GEM['Bc0'], 4800.0, places=9)
        self.assertAlmostEqual(L.GEM['edm'], 17.45, delta=0.05)

    def test_transition_gate(self):              # freeze at T = 0.9 Tm, L = 100, pulse gain 5: A = 100 * 0.1 - 5 = 5 >= 0 allowed; gain 15: refused
        ok = L.transition(+1, np.array([100.0]), np.array([0.9 * 273.15]), 273.15, np.array([5.0]), False)
        no = L.transition(+1, np.array([100.0]), np.array([0.9 * 273.15]), 273.15, np.array([15.0]), False)
        self.assertFalse(bool(ok['refused'][0]))
        self.assertTrue(bool(no['refused'][0]))

    def test_epair_whole_energy(self):           # errata 3: kp = 1e-6, W = 2000: E_pair = 4 J (the whole ring energy), 0 at W = 0; drawable = 3 J above W_th
        self.assertAlmostEqual(float(L.epair(2000.0)), 4.0, places=12)
        self.assertEqual(float(L.epair(0.0)), 0.0)
        self.assertAlmostEqual(float(L.epair(2000.0) - L.epair(L.WTH)), 3.0, places=12)

    def test_w_max_sheet_illustration(self):     # 3.86e-7 H, 1e10 A/m^2, 1 mm^2: 1.87e12 (3 digits)
        self.assertAlmostEqual(float(L.w_max(3.86e-7, 1e10, 1e-6)) / 1.87e12, 1.0, delta=0.005)

    def test_gamma_ch_lorentzian(self):          # half width: omega_r/(2 Q_ch) detuning gives half the resonant rate; resonant rate omega_r/Q_ch
        self.assertAlmostEqual(float(L.gamma_ch(100.0, 10.0, 0.0)), 10.0, places=12)
        self.assertAlmostEqual(float(L.gamma_ch(100.0, 10.0, 5.0)), 5.0, places=12)

    def test_store_tick_hand(self):              # no drive, no loss/rad, resonant store: all of E_0 leaves by the store when T >> tau; eta = 0.5: half is write heat
        d = L.store_tick(np.array([1.0]), np.array([0.0]), 1.0, np.array([1e30]), np.array([1e30]), np.array([1.0]), np.array([0.0]), np.array([50.0]), np.array([0.0]), np.array([1.0]), np.array([0.5]))
        self.assertAlmostEqual(float(d['dWw'][0]), 1.0, places=9)
        self.assertAlmostEqual(float(d['Qw'][0]), 0.5, places=9)
        self.assertAlmostEqual(float(L.F(d['s2'], 0.0, L.GEM)[0]), 0.5, places=9)

    def test_ring_E_steady_state(self):          # dE/dt = Pin - E wr/Ql: E* = Pin Ql/wr
        self.assertAlmostEqual(float(L.ring_E(0.0, 2.0, 4.0, 8.0, 1e9)), 4.0, places=9)


class TestM2(Base):
    def test_c1_m1_wire(self):
        r = run('c1')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.assertGreater(r['control']['max_event_rel'], 1e-6)

    def test_c2_fresnel_moving_face(self):
        r = run('c2')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.branches(r)

    def test_c3_doppler_loop(self):
        r = run('c3')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.branches(r)

    def test_c4_freeze_melt(self):
        r = run('c4')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.branches(r)

    def test_c5_doorway_finite_anchors(self):
        r = run('c5')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.branches(r)

    def test_c6_store_cycles(self):
        # Finding A (the sheet's printed T5 digits) was fixed by the v1.5.1 errata (1.354e-8, 7.29e-5); the test is flipped to a plain verdict,
        # at the rule's literal 1e-3 (not loosened).
        r = run('c6')
        self.assertLessEqual(r['resid'], 1e-12)
        for part in ('passive', 'write_erase', 'reversal', 'overcharge', 't5_law', 't5_printed_digits'):
            self.assertTrue(r['parts'][part], part)
        self.assertTrue(r['passed'])

    def test_c7_ring_quench(self):
        r = run('c7')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.branches(r)

    def test_c7_hand_close_drain_then_break(self):             # addendum 3, errata v1.5.2 item 3
        r = run('c7')
        self.assertTrue(r['parts']['quench'] and r['parts']['hand_close'], r['parts'])
        d = C._hand_close(C.rng(107), 20000)
        self.assertTrue(d['ok'], d['note'])
        self.assertLessEqual(d['resid'], 1e-12)
        self.assertGreaterEqual(d['ctrl'], 0.01 * 20000)
        self.assertGreaterEqual(d['nref'], 0.01 * 2 * 20000)

    def test_c10_two_leg_reversal(self):
        r = run('c10')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.assertTrue(all(r['parts'].values()), r['parts'])
        self.assertGreaterEqual(r['refused'], 0.01 * r['draws'], 'crack-cut branch untested')
        self.assertGreaterEqual(r['control']['draws_failing_when_leg1_returns_its_energy'], 0.01 * r['draws'])
        self.assertGreaterEqual(r['control']['draws_failing_when_leg1_returns_and_books_heat'], 0.01 * r['draws'])

    def test_reverse_store_hand_case(self):                   # gem 0.1 kg at s = 1, eta 0.5, offered W_d = 1e4 J.  F(1) = 4e5 + e_dm per kg
        d = L.reverse_store(np.array([1.0]), np.array([1e4]), np.array([0.1]), np.array([0.5]))
        self.assertAlmostEqual(float(d['Q1'][0]) / (0.1 * (L.GEM['e1'] + L.GEM['edm'])), 1.0, places=14)
        self.assertEqual(float(d['Q2'][0]), 5e3)                # (1 - 0.5) 1e4
        self.assertLess(float(d['s2'][0]), 0)                   # new sign
        self.assertAlmostEqual(0.1 * float(L.F(d['s2'][0], 0.0, L.GEM)) / 5e3, 1.0, places=12)    # m F(s') = eta W_d
        self.assertEqual(float(d['returned'][0]), 0.0)

    def test_c8_cart(self):
        r = run('c8')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)

    def test_g2a_waterfall(self):
        r = run('g2a')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-9)
        self.assertGreater(r['control']['min_gain_over_S'], 1e-9)

    def test_g2b_heat_pump(self):
        r = run('g2b')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.assertGreater(r['control']['min_gain_over_S'], 1e-9)

    def test_g2c_granite(self):
        r = run('g2c')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-9)
        self.assertGreater(r['control']['max_s_ctrl'], 1e3 * 2e-8)

    def test_g2d_write_discharge(self):
        r = run('g2d')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.assertGreaterEqual(r['control']['draws_with_gain'], 0.01 * r['draws'])

    def test_g2e_crack_release(self):
        r = run('g2e')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.assertGreater(r['control']['min_heat_over_pumped'], 1.0)

    def test_g2f_cooling_lava(self):
        r = run('g2f')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 5.1e-4)
        self.assertGreaterEqual(r['control']['draws_with_stored_energy_over_1J'], 0.01 * r['draws'])

    def test_g2g_gem_coil(self):
        r = run('g2g')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.assertGreaterEqual(r['control']['draws_with_energy_gain'], 0.01 * r['draws'])

    def test_r1_ray_marched_pulse(self):
        r = run('r1_ray')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-9)
        self.branches(r)
        self.assertGreaterEqual(r['control']['draws_failing_closure_with_a_2x_lens_force'], 0.01 * r['draws'])

    def test_r2_ringup(self):
        r = run('r2_ringup')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-9)
        self.branches(r)
        self.assertGreaterEqual(r['control']['draws_failing_closure_with_no_loss_row'], 0.01 * r['draws'])

    def test_c9_paid_charging(self):
        r = run('c9')
        self.verdict(r)
        self.assertLessEqual(r['resid'], 1e-12)
        self.assertTrue(all(r['parts'].values()), r['parts'])
        self.assertGreaterEqual(r['control']['draws_failing_closure_with_undetuned_Q_ch'], 0.01 * r['draws'])
        self.assertGreaterEqual(r['refused'], 0.01 * r['draws'], 'crack-cut branch untested')


def _kin1_no_quadratic(p, v, iM):
    return p * v


def _bad_quench_no_surge(W, kp, tension, Lrim, Tr, Tp, ns, ns0, share):
    fail = ~L.gate_i(Tr, Tp, ns, ns0)
    return np.where(fail, 0.0, W), np.where(fail, L.epair(W, kp), 0.0)[:, None] * share


def _bad_quench_temperature_only(W, kp, tension, Lrim, Tr, Tp, ns, ns0, share):
    return _ORIG['quench'](W, kp, tension, Lrim, Tr, Tp, np.full_like(ns, 10.0), ns0, share)


def _bad_crack_keeps_ten_percent(s, B, p, m, share):
    go = p['e1'] * s * s >= L.ECAP * (1 - 1e-12)
    s2 = np.where(go, 0.0, s)
    return s2, np.where(go, 0.9 * m * (L.F(s, B, p) - L.F(s2, B, p)), 0.0)[:, None] * share


def _bad_transition_gate_ignores_pulse(d, Lat, T, Tm, pg, pay):
    pay = np.asarray(pay, bool)
    t = _ORIG['transition'](d, Lat, T, Tm, pg, pay)
    A0 = d * Lat * (Tm - T) / Tm
    W = np.where(pay, np.maximum(0.0, -A0), 0.0)
    t.update(refused=(A0 < 0) & ~pay, W=W, heat=d * Lat - pg + W)
    return t


def _rev_skip_leg1(s, Wd_offer, m, eta, p=L.GEM):          # the same-sign closed form with the sign flipped: the old stored energy vanishes
    d = _ORIG['reverse_store'](s, Wd_offer, m, eta, p)
    d['Q1'] = 0.0 * d['Q1']
    return d


def _rev_leg1_efficiency(s, Wd_offer, m, eta, p=L.GEM):    # an efficiency on the erasure
    d = _ORIG['reverse_store'](s, Wd_offer, m, eta, p)
    d['Q1'] = eta * d['Q1']
    return d


def _rev_leg1_returns(s, Wd_offer, m, eta, p=L.GEM):       # leg 1's energy goes back to the resonator
    d = _ORIG['reverse_store'](s, Wd_offer, m, eta, p)
    d['returned'], d['Q1'] = d['Q1'], 0.0 * d['Q1']
    return d


def _break_leaves_floor(W, kp, Esurg):
    return _ORIG['break_ring'](W, kp, Esurg) - L.epair(L.WTH, kp)


def _drain_below_floor(W, Wm, kp):
    ok = Wm <= W
    return np.where(ok, Wm, W), np.where(ok, L.epair(W, kp) - L.epair(Wm, kp), 0.0), ok


def _undetuned_rates(wr, Qloss, Qrad, Qch, dels):       # reply 13 as written: the loaded Q uses omega_r/Q_ch while the store receives the detuned rate
    kl, kr, G = wr / Qloss, wr / Qrad, L.gamma_ch(wr, Qch, dels)
    return kl, kr, G, kl + kr + wr / Qch


def _store_tick_no_write_heat(*a, **k):
    d = _ORIG['store_tick'](*a, **k)
    d['Qw'] = 0.0 * d['Qw']
    return d


def _bad_lens(x, k, X, med):
    w, dw = _ORIG['omega_ray'](x, k, X, med)
    return w, 2 * dw


_ORIG = dict(store_tick=L.store_tick, quench=L.quench, transition=L.transition, omega_ray=L.omega_ray, reverse_store=L.reverse_store, break_ring=L.break_ring)


class Mutations(Base):
    """A broken law must fail its checks (nominal passes at the same size); a check that passes its mutant is vacuous."""
    def fails_under(self, name, patches, **kw):
        nominal = getattr(C, name)(**kw)
        self.assertTrue(nominal['passed'], f'{name} nominal at the small size must pass: ' + '; '.join(nominal['notes']))
        with mock.patch.multiple(L, **patches):
            mutant = getattr(C, name)(**kw)
        self.assertFalse(mutant['passed'], f'{name} still passes with {sorted(patches)} broken: the check is vacuous')

    def test_kin1_without_quadratic_fails_c2(self):
        self.fails_under('c2', dict(kin1=_kin1_no_quadratic), N=3000)

    def test_kin1_without_quadratic_fails_c3(self):
        self.fails_under('c3', dict(kin1=_kin1_no_quadratic), N=3000)

    def test_kin1_without_quadratic_fails_c5(self):
        self.fails_under('c5', dict(kin1=_kin1_no_quadratic), N=2000)

    def test_kin1_without_quadratic_fails_c8(self):
        self.fails_under('c8', dict(kin1=_kin1_no_quadratic), N=2000)

    def test_kin1_without_quadratic_fails_g2g(self):
        self.fails_under('g2g', dict(kin1=_kin1_no_quadratic), N=300)

    def test_zero_toll_fails_c5_and_g2a(self):
        self.fails_under('c5', dict(toll=lambda m, zA, zB: 0.0 * m), N=2000)
        self.fails_under('g2a', dict(toll=lambda m, zA, zB: 0.0 * m), N=2000)

    def test_zero_grav_pe_fails_c5(self):
        self.fails_under('c5', dict(grav_pe=lambda m, dz: 0.0 * m), N=2000)

    def test_quench_leaving_surge_fails_c7(self):
        self.fails_under('c7', dict(quench=_bad_quench_no_surge), N=3000)

    def test_quench_gate_ignoring_n_s_fails_c7(self):
        self.fails_under('c7', dict(quench=_bad_quench_temperature_only), N=3000)

    def test_crack_leaving_store_fails_g2e(self):
        self.fails_under('g2e', dict(crack=_bad_crack_keeps_ten_percent), N=500)

    def test_gate_without_pulse_term_fails_c4(self):
        self.fails_under('c4', dict(transition=_bad_transition_gate_ignores_pulse), N=3000)

    def test_undetuned_loaded_Q_fails_c9(self):           # the one detuned rate must be in both places (errata 1)
        self.fails_under('c9_tick', dict(ring_rates=_undetuned_rates), N=3000)

    def test_store_without_write_heat_fails_c9(self):
        self.fails_under('c9_tick', dict(store_tick=_store_tick_no_write_heat), N=3000)

    def test_epair_with_floor_offset_fails_c7(self):      # the pre-errata form k (W - W_th)(W + W_th) leaves a joule at W = 0
        self.fails_under('c7', dict(epair=lambda W, kp=L.KPAIR: kp * (W - L.WTH) * (W + L.WTH)), N=3000)

    def test_reversal_skipping_leg1_fails_c10(self):
        self.fails_under('c10', dict(reverse_store=_rev_skip_leg1), N=3000)

    def test_reversal_with_erasure_efficiency_fails_c10(self):
        self.fails_under('c10', dict(reverse_store=_rev_leg1_efficiency), N=3000)

    def test_reversal_returning_leg1_energy_fails_c10(self):
        self.fails_under('c10', dict(reverse_store=_rev_leg1_returns), N=3000)

    def test_break_leaving_floor_fails_c7(self):
        self.fails_under('c7', dict(break_ring=_break_leaves_floor), N=3000)

    def test_drain_below_floor_fails_c7(self):
        self.fails_under('c7', dict(drain_ring=_drain_below_floor), N=3000)

    def test_wrong_lens_force_fails_r1(self):
        self.fails_under('r1_ray', dict(omega_ray=_bad_lens), N=300, nsteps=1500)


if __name__ == '__main__':
    unittest.main()
