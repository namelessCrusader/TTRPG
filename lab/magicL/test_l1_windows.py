"""Unit tests for the M-Lab 1 window solver (l1_windows.py).  Run from lab/magicL:
    python -m unittest test_l1_windows -v
Pure Python, no random numbers."""
import math
import os
import tempfile
import unittest

import l1_windows as w


class Constants(unittest.TestCase):
    def test_flux_quantum(self):
        self.assertAlmostEqual(w.PHI0, 2.0678338e-15, delta=1e-21)

    def test_ring_inductance_textbook(self):
        # 10 cm radius, 5 mm wire: mu0 R (ln(8R/a) - 2) = 3.86e-7 H
        self.assertAlmostEqual(w.ring_inductance(0.1, 5e-3), 3.86e-7, delta=2e-9)

    def test_grid_limit_matches_sheet(self):
        self.assertAlmostEqual(w.check_other()["explicit_c_limit"], 1.155, places=3)
        self.assertAlmostEqual(w.check_other()["cadence_s"], 1.0)


class WindowMath(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(w.classify(1.0, 100.0)[0], "OK")
        self.assertEqual(w.classify(1.0, 5.0)[0], "NARROW")
        self.assertEqual(w.classify(1.0, 1.5)[0], "KNIFE")
        self.assertEqual(w.classify(2.0, 1.0)[0], "EMPTY")
        self.assertEqual(w.classify(None, 1.0)[0], "ONE-SIDED")
        self.assertEqual(w.classify(None, None)[0], "UNBOUNDED")

    def test_geometric_middle(self):
        v, r, mid = w.classify(1.0, 100.0)
        self.assertAlmostEqual(mid, 10.0)
        self.assertAlmostEqual(r, 100.0)

    def test_open_bounds_never_enter_window(self):
        for d in w.DIALS:
            win = w.solve(d)
            for e in win.evaluated:
                if e.status == "OPEN":
                    self.assertIsNone(e.value)
                    self.assertIsNotNone(e.bound.open_q)
            if win.lo is not None:
                self.assertTrue(all(e.value <= win.lo for e in win.evaluated
                                    if e.bound.side == "lower" and e.value is not None))

    def test_tag_switch(self):
        asw = w.solve("A2e")
        clp = w.solve("A2e", w.SCENARIOS["IR5 clamped"])
        self.assertGreater(clp.hi, asw.hi)


class Provenance(unittest.TestCase):
    def test_every_input_has_source(self):
        for i in w.INPUTS.values():
            self.assertTrue(i.source.strip(), i.name)
            self.assertIn(i.status, (w.SRC, w.ASM, w.U))

    def test_every_bound_has_case_source_and_inequality(self):
        ids = set()
        for b in w.BOUNDS:
            self.assertNotIn(b.id, ids)
            ids.add(b.id)
            self.assertTrue(b.case and b.ineq and b.source, b.id)
            self.assertIn(b.side, ("lower", "upper"))
            self.assertIn(b.dial, w.DIALS)

    def test_every_dial_has_both_sides(self):
        for d in w.DIALS:
            sides = {b.side for b in w.BOUNDS if b.dial == d}
            self.assertEqual(sides, {"lower", "upper"}, d)

    def test_status_is_weakest_input(self):
        ctx = w.Ctx()
        e = ctx.evaluate(next(b for b in w.BOUNDS if b.id == "A2e.L1"))
        self.assertEqual(e.status, w.ASM)            # m_gem is ASSUMED by the sheet
        e = ctx.evaluate(next(b for b in w.BOUNDS if b.id == "A2e.L2"))
        self.assertEqual(e.status, w.U)              # wood properties are (u)
        e = ctx.evaluate(next(b for b in w.BOUNDS if b.id == "A1.U1"))
        self.assertEqual(e.status, w.SRC)

    def test_all_bounds_read_only_declared_inputs(self):
        ctx = w.Ctx()
        for b in w.BOUNDS:
            e = ctx.evaluate(b)
            for n in e.inputs:
                self.assertIn(n, w.INPUTS)


class A1(unittest.TestCase):
    def test_speed_leak_edge(self):
        win = w.solve("A1")
        self.assertAlmostEqual(win.hi, 0.2900, delta=2e-4)
        k, g2 = 1e-2, win.hi / w.ALPHA_EM
        self.assertAlmostEqual(k * k * g2 * g2 / (16 * math.pi ** 2), 1e-3, delta=1e-7)
        self.assertEqual(win.verdict, "ONE-SIDED")
        self.assertIsNone(win.lo)

    def test_granite_leftover_matches_c46(self):
        n = (0.05 / 3e-3) ** 3
        self.assertAlmostEqual(1 / math.sqrt(n), 0.0147, delta=5e-4)   # "about 1%" per voxel


class A2(unittest.TestCase):
    def test_spark_edge(self):
        self.assertAlmostEqual(w.solve("A2e").lo, 1e4, delta=1.0)

    def test_wood_edge_is_weaker_than_spark(self):
        e = [x for x in w.solve("A2e").evaluated if x.bound.id == "A2e.L2"][0]
        self.assertLess(e.value, 1e4)
        self.assertGreater(e.value, 100.0)

    def test_as_written_is_empty(self):
        for d in ("A2e", "A2r"):
            self.assertEqual(w.solve(d).verdict, "EMPTY", d)

    def test_clamped_windows(self):
        e = w.solve("A2e", w.SCENARIOS["IR5 clamped"])
        r = w.solve("A2r", w.SCENARIOS["IR5 clamped"])
        self.assertAlmostEqual(e.hi, 5e5, delta=1.0)           # 1 GJ / (1e3 kg x 2)
        self.assertAlmostEqual(r.hi, 100.0, delta=1e-6)        # 1e6 / 1e4
        self.assertEqual(e.verdict, "OK")
        self.assertAlmostEqual(r.lo, 2.0)

    def test_sheet_ratio_two_is_on_the_g6_floor(self):
        r = w.solve("A2r", w.SCENARIOS["IR5 clamped"])
        self.assertAlmostEqual(w.DIALS["A2r"].provisional, r.lo)

    def test_planet_field_ratio(self):
        self.assertAlmostEqual((65 / 25) ** 2, 6.76, places=2)
        r = w.solve("A2r")
        self.assertAlmostEqual(r.lo, 6.76, places=2)

    def test_ir5_unbounded_crossing(self):
        rows = w.check_ir5_unbounded()
        for x in rows:
            self.assertGreater(x["dT_K"], 0.0)
        self.assertAlmostEqual(rows[0]["dT_K"], 65e-6 / (1e-2 * math.sqrt(2)) * 858.0, delta=0.01)
        # a smaller delta means a hotter crossing: all finite, so cracking is reached for any finite ratio
        self.assertTrue(all(math.isfinite(x["dT_K"]) for x in rows))


class A3(unittest.TestCase):
    def test_body_arithmetic_of_the_sheet(self):
        bn = w.check_body_numbers()
        self.assertAlmostEqual(bn["dT_1MJ"], 4.08, delta=0.02)          # "about 4 K"
        self.assertAlmostEqual(bn["field_at_eta_0.6"], 1.8e6, delta=1.0)  # design note: 1.8 MJ

    def test_eta_ceiling(self):
        win = w.solve("A3")
        self.assertAlmostEqual(win.hi, 9e8 / (9e8 + 1.2e6), places=9)
        self.assertEqual(win.verdict, "ONE-SIDED")

    def test_burst_needs_twelve_seconds_even_at_eta_one(self):
        self.assertAlmostEqual(3e4 / 2.5e3, 12.0)


class A4(unittest.TestCase):
    def test_delta_round_trip(self):
        for v in (1.0, 10.0, 99.0, 1e4):
            d = w._delta_of_v(v)
            self.assertAlmostEqual(w.C_LIGHT * math.sqrt(d * (2 - d)) / v, 1.0, places=9)

    def test_pack_window_in_delta_and_in_omega0(self):
        win = w.solve("A4p")
        self.assertEqual(win.lo_id, "A4p.L1")
        self.assertEqual(win.hi_id, "A4p.U1")
        self.assertAlmostEqual(win.ratio, (99 / 10) ** 2, delta=0.01)   # delta scales as v^2
        t = w.check_a4_tuning()
        self.assertLess(t["width"], 1e-12)                               # omega_0 held to 13 digits
        self.assertLess(t["ulps"], 1000)
        self.assertAlmostEqual(t["back_lo"], 10.0, delta=1e-6)
        self.assertAlmostEqual(t["back_hi"], 99.0, delta=1e-5)
        # a 1 MHz packet that narrow lasts longer than a day
        self.assertGreater(dict(t["pulse_s"])[1.0e6], 86400.0)

    def test_default_air_edges_are_open(self):
        win = w.solve("A4")
        self.assertEqual(win.verdict, "UNBOUNDED")


class A5(unittest.TestCase):
    def test_edges(self):
        win = w.solve("A5")
        self.assertAlmostEqual(win.lo, 100.0)
        self.assertAlmostEqual(win.hi, w.K_B * 275.0 / w.H_PLANCK, delta=1e6)
        self.assertEqual(win.verdict, "OK")

    def test_sheet_provisional_is_above_thermal_edge(self):
        self.assertGreater(w.DIALS["A5"].provisional, w.solve("A5").hi)


class A6(unittest.TestCase):
    def test_stability_edge_is_small(self):
        e = [x for x in w.solve("A6").evaluated if x.bound.id == "A6.L2"][0]
        self.assertAlmostEqual(e.value, 173.0, delta=5.0)

    def test_window_scaling_with_g_M(self):
        scan = {g: (lo, hi) for g, lo, hi, _ in w.check_a6_numbers()["scan"]}
        # bolt flux in quanta scales as g^2, human ring as g
        self.assertAlmostEqual(scan[10.0][0] / scan[1.0][0], 100.0, delta=1e-6)
        self.assertAlmostEqual(scan[10.0][1] / scan[1.0][1], 10.0, delta=1e-6)

    def test_window_closes_for_large_gM(self):
        lo = 1e-2 * (w.MU0 * 3e4 / (2 * math.pi * 0.1)) * math.pi * 0.01 / w.PHI0
        hi = math.sqrt(2 * w.ring_inductance(0.1, 5e-3) * 1e3) / w.PHI0
        g_close = hi / lo
        self.assertGreater(g_close, 1.0)
        self.assertLess(g_close, 1e4)

    def test_critical_field(self):
        b = w.check_a6_numbers()["B_crit"]
        self.assertAlmostEqual(b, 88.5, delta=1.0)    # tesla through a 10 cm loop at k_x = 1e-2, g_M = 1

    def test_organisation_edge_is_open(self):
        e = [x for x in w.solve("A6").evaluated if x.bound.id == "A6.L3"][0]
        self.assertEqual(e.status, "OPEN")


class A7(unittest.TestCase):
    def test_compass_edge(self):
        e = w.solve("A7")
        B_M = math.sqrt(2 * w.MU0 * 1e5)
        expect = 65e-6 * math.tan(math.radians(0.5)) / B_M
        self.assertAlmostEqual(e.lo, expect, delta=1e-9)
        self.assertEqual(e.hi, 1e-2)
        self.assertEqual(e.verdict, "OK")


class Others(unittest.TestCase):
    def test_a9_is_pending_the_lab(self):
        self.assertEqual(w.solve("A9").verdict, "UNBOUNDED")

    def test_a10(self):
        self.assertEqual(w.solve("A10L").hi, 0.05)
        self.assertEqual(w.solve("A10T").hi, 275.0)

    def test_a11_lower(self):
        self.assertAlmostEqual(w.solve("A11").lo, 1.0)


class Report(unittest.TestCase):
    def test_report_lists_every_dial_bound_and_flag(self):
        text = w.build_report()
        for d in w.DIALS:
            self.assertIn(f"### {d} ", text)
        for b in w.BOUNDS:
            self.assertIn(b.id, text)
        for f in ("F1.", "F2.", "F3.", "F4.", "F5."):
            self.assertIn(f, text)
        self.assertIn("EMPTY", text)
        self.assertIn("Open questions", text)

    def test_main_writes_file(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "r.md")
            self.assertEqual(w.main(["--out", p]), 0)
            self.assertGreater(os.path.getsize(p), 5000)

    def test_deterministic(self):
        self.assertEqual(w.build_report(), w.build_report())


if __name__ == "__main__":
    unittest.main()
