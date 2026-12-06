"""Unit tests for the M-Lab 1 window solver (l1_windows.py), sheet v1.5 frozen (run 8, library inputs).  Run from lab/magicL:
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
        scenarios = [None] + [{i.name: i for i in o.overrides} for o in w.OPTIONS]      # OPTIONS is empty: the default only
        for ov in scenarios:
            for d in w.DIALS:
                win = w.solve(d, ov)
                for e in win.evaluated:
                    if e.status == "OPEN":
                        self.assertIsNone(e.value)
                        self.assertIsNotNone(e.bound.open_q, e.bound.id)
                if win.lo is not None:
                    self.assertTrue(all(e.value <= win.lo for e in win.evaluated
                                        if e.bound.side == "lower" and e.value is not None))
                if win.hi is not None:
                    self.assertTrue(all(e.value >= win.hi for e in win.evaluated
                                        if e.bound.side == "upper" and e.value is not None))


class Provenance(unittest.TestCase):
    def test_every_input_has_source(self):
        for i in w.INPUTS.values():
            self.assertTrue(i.source.strip(), i.name)
            self.assertIn(i.status, (w.SRC, w.LAB, w.ASM, w.U))
        for o in w.OPTIONS:
            for i in o.overrides:
                self.assertEqual(i.status, w.ASM, (o.item, o.key, i.name))
                self.assertTrue(i.source.strip())

    def test_every_bound_has_case_source_and_inequality(self):
        ids = set()
        for b in w.BOUNDS:
            self.assertNotIn(b.id, ids)
            ids.add(b.id)
            self.assertTrue(b.case and b.ineq and b.source and b.kind, b.id)
            self.assertIn(b.side, ("lower", "upper"))
            self.assertIn(b.dial, w.DIALS)

    def test_every_dial_has_both_sides(self):
        for d in w.DIALS:
            sides = {b.side for b in w.BOUNDS if b.dial == d}
            if d in w.ONE_SIDED_BY_DECISION:           # A2: lower edges only, by owner decision O1
                self.assertEqual(sides, {"lower"}, d)
            else:
                self.assertEqual(sides, {"lower", "upper"}, d)

    def test_status_is_weakest_input(self):
        ctx = w.Ctx()
        by = {b.id: b for b in w.BOUNDS}
        self.assertEqual(ctx.evaluate(by["A2e.L1"]).status, w.ASM)      # m_gem is ASSUMED
        self.assertEqual(ctx.evaluate(by["A2e.L2"]).status, w.U)        # wood properties are (u)
        self.assertEqual(ctx.evaluate(by["A1.U1"]).status, w.ASM)       # the edge reads the k_x pick (ASM) and the leak threshold
        self.assertEqual(ctx.evaluate(by["A2r.L1"]).status, w.SRC)      # G6 only
        self.assertEqual(ctx.evaluate(by["A5.L1"]).status, w.SRC)       # brain 30 Hz, Q2.4
        self.assertEqual(ctx.evaluate(by["A7.L1"]).status, w.U)

    def test_status_travels_with_a_read_edge(self):
        # no bound reads another dial's edge now except A7; A2 has no edge that reads another dial.  The rule is kept for A7.
        ctx = w.Ctx()
        by = {b.id: b for b in w.BOUNDS}
        self.assertEqual(ctx.evaluate(by["A2e.L1"]).status, w.ASM)
        self.assertIn("m_gem", ctx.evaluate(by["A2e.L1"]).inputs)

    def test_no_dead_inputs(self):
        # every input is read by some bound, a check, or an option (f_cast_ref was dead and is deleted)
        self.assertNotIn("f_cast_ref", w.INPUTS)
        self.assertNotIn("M_ore", w.INPUTS)
        for o in w.OPTIONS:
            for i in o.overrides:
                self.assertNotEqual(i.name, "f_cast_ref")

    def test_all_bounds_read_only_declared_inputs(self):
        ctx = w.Ctx()
        for b in w.BOUNDS:
            e = ctx.evaluate(b)
            for n in e.inputs:
                self.assertIn(n, w.INPUTS)

    def test_strict_table_only_src(self):
        for d in w.DIALS:
            win = w.solve(d, only_status=w.SRC)
            for bid in (win.lo_id, win.hi_id):
                if bid:
                    e = [x for x in win.evaluated if x.bound.id == bid][0]
                    self.assertEqual(e.status, w.SRC, bid)
        self.assertEqual(w.solve("A2r", only_status=w.SRC).lo, 2.0)
        self.assertEqual(w.solve("A5", only_status=w.SRC).lo, 30.0)
        self.assertIsNone(w.solve("A2e", only_status=w.SRC).lo)


class A1(unittest.TestCase):
    def test_upper_edge_is_read_at_the_kx_pick(self):
        win = w.solve("A1")
        self.assertAlmostEqual(win.hi, 0.6304 / math.sqrt(1e-4), delta=0.05)   # 63: the leak binds
        self.assertEqual(win.hi_id, "A1.U1")
        self.assertIsNone(win.lo)                                   # OQ15: the lower edge stays OPEN
        self.assertEqual(win.verdict, "ONE-SIDED")

    def test_leak_coefficient_and_picks(self):
        K = w._a1_leak_coeff(w.Ctx())
        self.assertAlmostEqual(K, 0.63, delta=1e-3)
        for k, g in ((3e-5, 115), (1e-4, 63), (3e-4, 36)):          # sheet: 115, 63, 36
            self.assertAlmostEqual(K / math.sqrt(k), g, delta=0.6)
            self.assertAlmostEqual(k * k * (K / math.sqrt(k)) ** 4 / (16 * math.pi ** 2), 1e-3, delta=1e-9)

    def test_pump_edge_at_the_pick(self):
        e = [x for x in w.solve("A1").evaluated if x.bound.id == "A1.U2"][0]
        self.assertAlmostEqual(e.value, 100.0, delta=1e-9)          # sqrt(1e5/1e9) / 1e-4
        self.assertEqual(e.status, w.ASM)


class A2OneSided(unittest.TestCase):
    """Owner decision O1 (2026-12-02): e_1 = 4e5 J/kg, r = 4, lower edges only, no cap on ore deposits."""

    def test_edges(self):
        c = w.Ctx()
        self.assertAlmostEqual(c.lo("A2e"), 1e4)
        self.assertAlmostEqual(c.lo("A2r"), 2.0)
        self.assertIsNone(c.hi("A2e"))
        self.assertIsNone(c.hi("A2r"))

    def test_one_sided_verdicts(self):
        for d in ("A2e", "A2r"):
            win = w.solve(d)
            self.assertEqual(win.verdict, "ONE-SIDED", d)
            self.assertIsNone(win.hi)
            self.assertEqual(win.hi_id, None)

    def test_product_edge_is_gone(self):
        ids = {b.id for b in w.BOUNDS}
        for gone in ("A2e.U1", "A2r.U1", "A2p.L1", "A2p.U1", "A2e.P1", "A2e.P2", "A2e.U2", "A2r.U2", "A2r.L2"):
            self.assertNotIn(gone, ids)
        self.assertNotIn("A2p", w.DIALS)
        self.assertFalse(hasattr(w, "joint_a2"))
        for o in w.OPTIONS:
            self.assertNotEqual(o.item, "O1")
        self.assertIn("O1", w.SETTLED)

    def test_owner_pick_and_margins(self):
        a = w.a2_owner()
        self.assertEqual(a["e1"], 4e5)
        self.assertEqual(a["r"], 4.0)
        self.assertAlmostEqual(a["e_cap"], 1.6e6)
        self.assertAlmostEqual(a["margin_e"], 40.0)
        self.assertAlmostEqual(a["margin_r"], 2.0)
        self.assertTrue(a["inside"])
        self.assertEqual(w.solver_pick("A2e", None, w.solve("A2e")), 4e5)
        self.assertEqual(w.solver_pick("A2r", None, w.solve("A2r")), 4.0)
        self.assertEqual(w._margins(w.solve("A2e"), 4e5), "40 / no upper edge")

    def test_spark_edge_and_wood_weaker(self):
        self.assertAlmostEqual(w.solve("A2e").lo, 1e4, delta=1.0)
        e = [x for x in w.solve("A2e").evaluated if x.bound.id == "A2e.L2"][0]
        self.assertLess(e.value, 1e4)
        self.assertGreater(e.value, 100.0)

    def test_q12_bursts_in_a_palm_gem(self):
        a = w.a2_owner()
        self.assertAlmostEqual(a["gem_full_J"], 4e4)
        self.assertAlmostEqual(a["bursts_full"], 4e4 / 3e4)            # about 1.3
        self.assertAlmostEqual(a["gem_crack_J"], 1.6e5)
        self.assertAlmostEqual(a["bursts_crack"], 1.6e5 / 3e4)
        self.assertAlmostEqual(a["tnt_ratio"], 4.6e6 / 4e5)            # about 11 times weaker than TNT
        self.assertAlmostEqual(a["wood_ratio"], 40.0)                  # 30-40 times weaker than wood

    def test_retention_times(self):
        lo, hi = w.retention_times_s()
        self.assertAlmostEqual(lo / w.YEAR_S, 7.46, delta=0.02)          # about 7 years
        self.assertAlmostEqual(hi / w.YEAR_S, 149.8, delta=0.5)         # about 150 years

    def test_natural_accumulation_numbers(self):
        n = w.natural_accumulation()
        self.assertAlmostEqual(n["acc_J"][0], 3.73e6, delta=3e4)        # about 4 MJ
        self.assertAlmostEqual(n["acc_J"][1], 7.49e7, delta=5e5)        # about 75 MJ
        self.assertAlmostEqual(n["M_cross"][0], 2.33, delta=0.03)       # kg
        self.assertAlmostEqual(n["M_cross"][1], 46.8, delta=0.5)
        self.assertAlmostEqual(n["M_one_strike"], 1e5 / 1.6e6)          # 0.0625 kg cracks in one strike
        rows = {r["M"]: r for r in n["rows"]}
        self.assertEqual(sorted(rows), [1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1e3, 3e3, 1e4])
        # a tonne holds 1.6 GJ at its crack: never reached naturally, even at the long retention
        self.assertAlmostEqual(rows[1e3]["crack_J"], 1.6e9)
        self.assertGreater(rows[1e3]["ratio_hi"], 20.0)
        self.assertEqual(rows[1e3]["t_crack_yr"], (None, None))
        self.assertEqual(rows[1e4]["t_crack_yr"], (None, None))
        # a 1 kg deposit cracks within a few years; 3 kg only with the short retention's slack... or never
        self.assertTrue(3.0 < rows[1.0]["t_crack_yr"][0] < 5.0)
        self.assertTrue(3.0 < rows[1.0]["t_crack_yr"][1] < 3.5)
        self.assertIsNone(rows[3.0]["t_crack_yr"][0])                   # 4.8 MJ > 3.73 MJ at the short tau
        self.assertIsNotNone(rows[3.0]["t_crack_yr"][1])
        self.assertIsNotNone(rows[30.0]["t_crack_yr"][1])
        self.assertIsNone(rows[100.0]["t_crack_yr"][1])
        # monotone: bigger deposit, higher crack energy, later crack
        for a, b in zip(n["rows"], n["rows"][1:]):
            self.assertLess(a["crack_J"], b["crack_J"])
        # one strike on a 1 kg deposit: s = sqrt(1e5/4e5)
        self.assertAlmostEqual(rows[1.0]["s_one_strike"], 0.5)

    def test_accumulation_is_independent_of_deposit_size(self):
        n = w.natural_accumulation((1.0, 1e4))
        self.assertEqual(n["rows"][0]["acc_lo"], n["rows"][1]["acc_lo"])
        self.assertEqual(n["rows"][0]["acc_hi"], n["rows"][1]["acc_hi"])

    def test_accumulation_scales_with_strike_rate(self):
        base = w.natural_accumulation()["acc_J"][1]
        saved = w.INPUTS["strike_rate_yr"]
        try:
            w.INPUTS["strike_rate_yr"] = w.Inp("strike_rate_yr", 50.0, "1/yr", w.U, "test")
            self.assertAlmostEqual(w.natural_accumulation()["acc_J"][1] / base, 10.0, places=9)
        finally:
            w.INPUTS["strike_rate_yr"] = saved


class LibraryInputs(unittest.TestCase):
    """Run 8: measured inputs from Library 2026-12-02 (window inputs)."""

    def test_kept_inputs_are_sourced(self):
        for n, v in (("E_G4_bolt", 1e9), ("I_bolt", 3e4), ("T_lightning", 3e4), ("tau0_s", 1e-9)):
            self.assertEqual((w.INPUTS[n].value, w.INPUTS[n].status), (v, w.SRC), n)
        self.assertIn("1e-13 to 1e-7", w.INPUTS["tau0_s"].source)

    def test_wood_ignition_gains_the_loss_term(self):
        by = {b.id: b for b in w.BOUNDS}
        e = w.Ctx().evaluate(by["A2e.L2"])
        self.assertIn("q_cr_wood", e.inputs)
        q_old = 330.0 * math.sqrt(math.pi * 1.2e5 / 40.0)
        self.assertAlmostEqual(q_old, 32.0e3, delta=0.2e3)                    # library: 32 kW/m2 at 10 s
        self.assertAlmostEqual((q_old + 1.4e4) / 1e3, 46.0, delta=0.3)        # library: about 46 kW/m2
        self.assertAlmostEqual(e.value, (q_old + 1.4e4) * 1e-4 * 10.0 / 0.5 / 0.1, delta=1.0)
        self.assertLess(e.value, w.solve("A2e").lo)                            # still weaker than A2e.L1: A2 does not change
        self.assertEqual(w.solve("A2e").lo, 1e4)

    def test_other_windows_unchanged(self):
        self.assertAlmostEqual(w.solve("A4").hi, math.sqrt(1 - 0.999 ** 2), places=9)
        self.assertAlmostEqual(w.solve("A5").lo, 2e11)
        self.assertAlmostEqual(w.solve("A7").hi, 1e-2)

    def test_natural_accumulation_three_strike_rates(self):
        n5 = w.natural_accumulation(rate_yr=5.0)
        n1 = w.natural_accumulation(rate_yr=1.0)
        n01 = w.natural_accumulation(rate_yr=0.1)
        self.assertEqual(n5["acc_J"], w.natural_accumulation()["acc_J"])
        for k in (0, 1):
            self.assertAlmostEqual(n5["acc_J"][k] / n1["acc_J"][k], 5.0, places=9)
            self.assertAlmostEqual(n1["acc_J"][k] / n01["acc_J"][k], 10.0, places=9)
        self.assertAlmostEqual(n1["acc_J"][1], 1.498e7, delta=1e5)
        self.assertAlmostEqual(n01["acc_J"][1], 1.498e6, delta=1e4)
        self.assertEqual(w.STRIKE_RATES_YR, (0.1, 1.0, 5.0))

    def test_bolt_cannot_passively_write_a_gem_class_store(self):
        g = w.natural_gem_write_check()
        self.assertAlmostEqual(g["Bc0_gem"], 4800.0, delta=1.0)
        self.assertAlmostEqual(g["B_channel_1cm"], 0.6, delta=0.01)
        self.assertLess(g["B_magic_1cm"], 1e-4)
        self.assertGreater(g["ratio"], 1e7)

    def test_remanence_anchor(self):
        I = w.INPUTS
        self.assertEqual(I["Mrs_Ms_ideal"].value, 0.5)
        self.assertEqual(I["Mrs_Ms_basalt_median"].value, 0.24)
        self.assertEqual((I["Mrs_Ms_lodestone_lo"].value, I["Mrs_Ms_lodestone_hi"].value), (0.10, 0.26))
        self.assertLess(I["Mrs_Ms_basalt_median"].value, I["Mrs_Ms_ideal"].value)

    def test_lava_safety_rests_on_the_store_law(self):
        lv = w.check_lava()
        self.assertLessEqual(lv["s_max_any"], 1.0)                              # never above |s| = 1 ...
        self.assertLess(lv["s_max_any"], lv["s_crack"])                         # ... below the crack point sqrt(r) = 2
        self.assertAlmostEqual(lv["s_crack"], 2.0)
        self.assertLess(w.INPUTS["Tc_titanomagnetite_hi"].value, w.INPUTS["Tc_magnetite"].value)
        # typical eruptions hold 0.7-200 GJ at s = 1: up to 200 bolts, a world feature, not a hazard
        small, lo, hi = lv["E_s1_J"]
        self.assertAlmostEqual(lo / 1e9, 0.78, delta=0.05)
        self.assertAlmostEqual(hi / 1e9, 208.0, delta=5.0)
        self.assertAlmostEqual(hi / w.INPUTS["E_G4_bolt"].value, 208.0, delta=5.0)
        self.assertLess(small, w.INPUTS["E_G4_bolt"].value)                     # the small flow is still under one bolt
        self.assertGreater(lv["leak_years"][0], 5.0)                             # released only by slow leak


class StoreLaw(unittest.TestCase):
    Bc0, Tc = 0.056, 858.0

    def test_odd_in_field(self):
        for T in (0.0, 300.0, 800.0, 857.0):
            for B in (1e-5, 1e-3, 0.1):
                self.assertAlmostEqual(w.store_target(B, T, self.Bc0, self.Tc),
                                       -w.store_target(-B, T, self.Bc0, self.Tc), places=15)

    def test_bounded_and_saturating(self):
        for B in (1e-6, 1e-3, 1.0, 1e6):
            for u in (1e-12, 1e-6, 1e-3, 0.3, 1.0):
                s = w.store_target(B, self.Tc * (1 - u), self.Bc0, self.Tc)
                self.assertLessEqual(abs(s), 1.0)
        self.assertAlmostEqual(w.store_target(1e9, 0.0, self.Bc0, self.Tc), 1.0)

    def test_zero_at_and_above_curie(self):
        self.assertEqual(w.store_target(1.0, self.Tc, self.Bc0, self.Tc), 0.0)
        self.assertEqual(w.store_target(1.0, self.Tc + 50, self.Bc0, self.Tc), 0.0)
        # continuous: small just below T_c
        self.assertLess(w.store_target(1.0, self.Tc * (1 - 1e-9), self.Bc0, self.Tc), 1e-3)

    def test_linear_in_weak_field(self):
        s1 = w.store_target(1e-7, 0.0, self.Bc0, self.Tc)
        s2 = w.store_target(2e-7, 0.0, self.Bc0, self.Tc)
        self.assertAlmostEqual(s2 / s1, 2.0, places=6)
        self.assertAlmostEqual(s1, 1e-7 / self.Bc0, delta=1e-12)

    def test_no_blow_up_near_curie(self):
        # run 1's law reached s_crack at a finite distance below T_c; the new law peaks and falls
        smax, at = w.store_scan_max(65e-6, self.Bc0, self.Tc)
        self.assertLess(smax, 0.05)
        self.assertGreater(at, 1e-14)
        self.assertLess(at, 1.0)

    def test_numbers_of_the_notes(self):
        sl = w.check_store_law()
        self.assertAlmostEqual(sl["e_dm_magnetite"], 9.28, delta=0.02)
        self.assertAlmostEqual(sl["Bc0_gem"], 4800.0, delta=1.0)             # 2 e_1 rho / M_s at e_1 = 4e5
        mag65 = [r for r in sl["rows"] if r["material"] == "magnetite" and r["field"].startswith("65")][0]
        self.assertAlmostEqual(mag65["cap"], 5.05e-4, delta=1e-5)              # notes: 5.1e-4
        self.assertAlmostEqual(mag65["s_T0"], 1.16e-3, delta=2e-5)             # notes: 1.2e-3
        gem65 = [r for r in sl["rows"] if r["material"].startswith("gem") and r["field"].startswith("65")][0]
        self.assertAlmostEqual(gem65["s_T0"], 1.35e-8, delta=1e-9)             # sheet: 1.4e-8
        gemreg = [r for r in sl["rows"] if r["material"].startswith("gem") and r["field"].startswith("0.35")][0]
        self.assertAlmostEqual(gemreg["s_T0"], 7.3e-5, delta=1e-6)             # sheet: 7.3e-5
        # the limiter holds the gem far under 2e-3 at the regional field, at every temperature
        self.assertLess(gemreg["s_eff"], 2e-3)
        self.assertGreater(gemreg["s_max_T"], gemreg["s_eff"])
        self.assertLessEqual(sl["worst_abs_s"], 1.0)
        self.assertAlmostEqual(sl["odd_residual"], 0.0, places=12)

    def test_lava_is_safe(self):
        sl = w.check_store_law()
        self.assertLess(sl["lava_s1_J"], w.INPUTS["E_G4_bolt"].value)          # even at s = 1
        self.assertLess(sl["lava_limited_J"], 1e3)
        self.assertLess(sl["ore_gem_J"], 1e3)


class A3(unittest.TestCase):
    def test_body_arithmetic_of_the_sheet(self):
        bn = w.check_body_numbers()
        # run 8: c_body 3.0 (Xu et al. 2022; was 3.5 -> 4.08 K) and Q_body_max 0.7 MJ (ACSM 2023; was 1.2 MJ -> 1.8 MJ at eta 0.6)
        self.assertAlmostEqual(bn["dT_1MJ"], 4.762, delta=0.01)
        self.assertAlmostEqual(bn["field_at_eta_0.6"], 1.05e6, delta=1.0)
        self.assertAlmostEqual(bn["field_at_eta_0.45"], 0.573e6, delta=2e3)         # library: 0.98 -> 0.57 MJ at eta 0.45
        self.assertAlmostEqual(bn["heat_to_40C"], 0.63e6, delta=1.0)                # 70 kg x 3.0 x 3 K

    def test_eta_ceiling(self):
        win = w.solve("A3")
        # run 8: Q_body_max 0.7 MJ (was 1.2 MJ: 0.9987)
        self.assertAlmostEqual(win.hi, 9e8 / (9e8 + 0.7e6), places=9)
        self.assertAlmostEqual(win.hi, 0.9992, places=4)
        self.assertAlmostEqual(w.check_body_numbers()["eta_max_hard"], 9e8 / (9e8 + 1.0e6), places=9)

    def test_settled_window(self):
        win = w.solve("A3")
        # run 9: O3 re-settled: t_burst 120 s, the fit person's 1.5 kW is the reference (run 8: 2.0 kW and 60 s gave 0.25)
        self.assertAlmostEqual(win.lo, 3e4 / (1.5e3 * 120.0))        # 0.1667
        self.assertAlmostEqual(win.lo, 1.0 / 6.0, places=12)
        self.assertEqual(win.lo_id, "A3.L1")
        self.assertAlmostEqual(win.hi, 0.9992, places=4)
        self.assertNotEqual(win.verdict, "ONE-SIDED")
        self.assertAlmostEqual(win.ratio, 0.9992 / (1.0 / 6.0), delta=2e-3)
        self.assertAlmostEqual(win.geomid, math.sqrt(0.9992 / 6.0), places=3)

    def test_owner_pick_and_margins(self):
        win = w.solve("A3")
        pick = w.SHEET_DEFAULT_PICKS["A3"]
        self.assertEqual(pick, 0.41)
        # the sheet: margin 2.4 each side, both over the G6 factor 2 (the old pick 0.45 and the reopened label are gone)
        self.assertAlmostEqual(pick / win.lo, 2.46)
        self.assertAlmostEqual(win.hi / pick, 2.437, places=2)
        self.assertGreaterEqual(min(pick / win.lo, win.hi / pick), w.INPUTS["G6_factor"].value)
        self.assertEqual(w._margins(win, pick), "2.46 / 2.44")

    def test_o3_resettled_with_the_trained_row_as_information(self):
        fit, trained = w.a3_p_peak_table()
        self.assertEqual((fit["P"], trained["P"]), (1.5e3, 2.0e3))
        self.assertAlmostEqual(fit["lo"], 1.0 / 6.0, places=12)
        self.assertAlmostEqual(trained["lo"], 0.125, places=12)          # 30 kJ / (2.0 kW x 120 s), information only
        self.assertAlmostEqual(fit["hi"], 0.9992, places=4)
        self.assertAlmostEqual(trained["hi"], 0.9992, places=4)
        self.assertAlmostEqual(fit["margin_lo"], 2.46)
        self.assertAlmostEqual(trained["margin_lo"], 3.28)
        self.assertEqual(w.INPUTS["t_burst"].value, 120.0)
        self.assertEqual(w.SHEET_DEFAULT_PICKS["A3"], 0.41)
        self.assertEqual(w.solve("A3").lo, fit["lo"])                  # the binding lower edge reads the fit row
        self.assertNotIn("reopened", w.SETTLED["O3"].lower())

    def test_p_peak_inputs(self):
        for n, v in (("P_peak_max", 2.0e3), ("P_peak_fit", 1.5e3), ("Q_body_max", 0.7e6), ("Q_body_hard", 1.0e6), ("c_body", 3.0e3)):
            self.assertEqual((w.INPUTS[n].value, w.INPUTS[n].status), (v, w.SRC), n)
            self.assertIn("Library 2026-12-02 (window inputs)", w.INPUTS[n].source)

    def test_t_burst_is_a_settled_input(self):
        i = w.INPUTS["t_burst"]
        self.assertEqual((i.value, i.unit, i.status), (120.0, "s", w.ASM))
        self.assertIn("owner O3 (re-settled", i.source)

    def test_o3_has_no_options(self):
        self.assertEqual([o for o in w.OPTIONS if o.item == "O3"], [])
        self.assertNotIn("O3", w.ITEM_DIALS)
        self.assertNotIn("O3", w.ITEM_TITLE)
        self.assertIn("O3", w.SETTLED)
        with self.assertRaises(KeyError):
            w.option_overrides("O3", "b")

    def test_burst_needs_fifteen_seconds_even_at_eta_one(self):
        # run 8: 2.0 kW (was 2.5 kW, 12 s); at the fit 1.5 kW it is 20 s (run 9: the 120 s burst time is far above both)
        self.assertAlmostEqual(3e4 / w.INPUTS["P_peak_max"].value, 15.0)
        self.assertAlmostEqual(3e4 / w.INPUTS["P_peak_fit"].value, 20.0)


class A4(unittest.TestCase):
    def test_default_window_is_settled_o6c(self):
        win = w.solve("A4")
        self.assertAlmostEqual(win.lo, 1e-7)
        self.assertAlmostEqual(win.hi, math.sqrt(1 - 0.999 ** 2), places=9)     # 0.0447
        self.assertAlmostEqual(win.hi, 0.0447, delta=1e-4)
        self.assertAlmostEqual(win.geomid, 6.7e-5, delta=1e-6)
        self.assertEqual(win.verdict, "OK")
        self.assertEqual((win.lo_id, win.hi_id), ("A4.L1", "A4.U1"))

    def test_pick_and_margins(self):
        win = w.solve("A4")
        pick = w.SHEET_DEFAULT_PICKS["A4"]
        self.assertEqual(pick, 6.7e-5)
        self.assertAlmostEqual(pick * w.INPUTS["f_band_bot"].value, 6.7e4)       # 67 kHz
        self.assertTrue(win.lo <= pick <= win.hi)
        self.assertAlmostEqual(pick / win.lo, 670.0, delta=0.5)
        self.assertAlmostEqual(win.hi / pick, 667.0, delta=2.0)
        self.assertEqual(w._margins(win, pick), "670 / 667")

    def test_o6_inputs_are_settled(self):
        for name, val, unit in (("f_band_bot", 1e9, "Hz"), ("f_band_top", 1e11, "Hz"), ("f_hum", 100.0, "Hz"), ("beta_ll", 0.999, "1")):
            i = w.INPUTS[name]
            self.assertEqual((i.value, i.unit, i.status), (val, unit, w.ASM), name)
            self.assertIn("owner O6 (settled 2026-12-02)", i.source, name)

    def test_absolute_window_matches_the_dial(self):
        rows = w.check_a4_band_edges()
        self.assertEqual(len(rows), 1)
        r = rows[0]
        self.assertAlmostEqual(r["ratio"], r["sheet_ratio"], delta=1e-9 * r["ratio"])
        self.assertEqual(r["verdict"], "OK")
        self.assertAlmostEqual(r["lo_Hz"], 100.0)
        self.assertAlmostEqual(r["hi_Hz"], 4.47e7, delta=1e5)

    def test_delta_round_trip(self):
        for v in (1.0, 10.0, 99.0, 1e4):
            d = w._delta_of_v(v)
            self.assertAlmostEqual(w.C_LIGHT * math.sqrt(d * (2 - d)) / v, 1.0, places=9)

    def test_a4p_ok_label_says_knife_in_spectral_width(self):
        win = w.solve("A4p")
        self.assertEqual(win.verdict, "OK")                          # a factor of 98 in delta ...
        self.assertIn("G6 knife in spectral width (F9); retired by O2", w._verdict("A4p", win))
        self.assertEqual(w._verdict("A4", w.solve("A4")), "OK")      # other dials carry no note
        text = w.build_report()
        self.assertIn("OK (route is a G6 knife in spectral width (F9); retired by O2)", text)

    def test_slow_air_pack_is_a_knife(self):
        win = w.solve("A4p")
        self.assertAlmostEqual(win.ratio, (99 / 10) ** 2, delta=0.01)
        t = w.check_a4_tuning()
        self.assertAlmostEqual(t["width"], 5.4e-14, delta=1e-15)                 # notes: 5.4e-14
        self.assertLess(t["ulps"], 1000)
        self.assertAlmostEqual(dict(t["pulse_s"])[1.0e9] / 60.0, 49.0, delta=1.0)  # notes: 49 minutes at 1 GHz
        self.assertGreater(dict(t["pulse_s"])[1.0e6], 86400.0)


class A5(unittest.TestCase):
    def test_default_window(self):
        win = w.solve("A5")
        self.assertAlmostEqual(win.lo, 2e11)
        self.assertAlmostEqual(win.hi, w.K_B * 275.0 / w.H_PLANCK, delta=1e6)
        self.assertAlmostEqual(win.hi, 5.73e12, delta=1e10)
        self.assertAlmostEqual(win.ratio, 28.6, delta=0.1)
        self.assertAlmostEqual(win.geomid, 1.07e12, delta=1e10)
        self.assertEqual(win.verdict, "OK")
        self.assertEqual(win.lo_id, "A5.L3")

    def test_pick_and_margins(self):
        win = w.solve("A5")
        pick = w.SHEET_DEFAULT_PICKS["A5"]
        self.assertEqual(pick, 1.1e12)
        self.assertTrue(win.lo <= pick <= win.hi)
        self.assertAlmostEqual(pick / win.lo, 5.5, delta=1e-9)
        self.assertAlmostEqual(win.hi / pick, 5.21, delta=0.01)
        self.assertGreaterEqual(min(pick / win.lo, win.hi / pick), w.INPUTS["G6_factor"].value)
        self.assertEqual(w._margins(win, pick), "5.5 / 5.21")

    def test_brain_edges_are_far_below(self):
        ids = {e.bound.id: e.value for e in w.solve("A5").evaluated}
        self.assertEqual(ids["A5.L1"], 30.0)
        self.assertEqual(ids["A5.L2"], 100.0)


class A6(unittest.TestCase):
    def test_window_is_closed_by_the_adopted_kappa_and_old_bounds_are_gone(self):
        win = w.solve("A6")                                                      # run 11: kappa = 2.0 adopted (reply 15), lambda_L = dx
        self.assertEqual(win.verdict, "OK")
        self.assertEqual(win.lo_id, "A6.L1")
        self.assertAlmostEqual(win.lo, 1.698, delta=0.001)                       # W_nat at kappa 2, L_ring/xi_0 = 25.1 (below the box's 64 to 256: extrapolated)
        self.assertAlmostEqual(win.hi, 1.34e13, delta=2e11)                      # sheet: 1.3e13
        ids = {b.id for b in w.BOUNDS}
        self.assertNotIn("A6.L2", ids)      # n_kT k_B T energy test dropped by the sheet
        self.assertNotIn("A6.L3", ids)      # the missing organisation test is now the gate
        by = {e.bound.id: e for e in win.evaluated}
        self.assertEqual(by["A6.L1"].status, w.U)                                # W_nat (CR12): written; R_ring is U, the weakest input
        self.assertEqual(by["A6.U2"].status, w.U)                                # E_surg (CR8): written
        self.assertEqual(by["A6.U3"].status, "OPEN")                             # W_max (B9)

    def test_lab_status_ranks_between_src_and_asm(self):
        self.assertEqual(w._RANK[w.SRC] < w._RANK[w.LAB] < w._RANK[w.ASM] < w._RANK[w.U], True)
        for n, i in w.INPUTS.items():
            if i.status == w.LAB:
                self.assertIn("3b_report.md", i.source, n)

    def test_adopted_kappa_is_an_asm_input_from_reply_15(self):
        k = w.INPUTS["kappa_adopt"]
        self.assertEqual((k.value, k.status), (2.0, w.ASM))
        self.assertIn("owner with reviewer reply 15", k.source)
        self.assertEqual(w.INPUTS["lambda_L_cells_adopt"].value, 1.0)
        self.assertEqual(w.INPUTS["lambda_L_cells_adopt"].status, w.ASM)

    def test_default_equals_the_run_10_scenario_at_kappa_2_exactly(self):
        # run 11 reads the three edges with no new number: the default window is the run 10 scenario row (kappa 2, lambda_L = dx), nothing interpolated
        ov = w.scenario(2.0, 1.0)
        for d in ("A6", "A10L"):
            a, b = w.solve(d), w.solve(d, ov)
            self.assertEqual((a.lo, a.hi, a.lo_id, a.hi_id, a.verdict), (b.lo, b.hi, b.lo_id, b.hi_id, b.verdict))
        by = {e.bound.id: e.value for e in w.solve("A6").evaluated}
        self.assertEqual(by["A6.L1"], w.w_nat_kz(2 * math.pi * 0.1 * 2.0 / 0.05, 0.1096, 3.3, 10.4))

    def test_a6_default_pick_and_margins(self):
        win = w.solve("A6")
        self.assertAlmostEqual(win.geomid, math.sqrt(win.lo * win.hi), delta=1e-6 * win.geomid)
        self.assertGreater(win.geomid / win.lo, 1e6)
        self.assertGreater(win.hi / win.geomid, 1e6)

    def test_surgery_edge_is_written_and_is_negligible_by_default(self):
        by = {e.bound.id: e.value for e in w.solve("A6").evaluated}
        self.assertLess(by["A6.U2"], by["A6.U1"])                                # the surgery only lowers the upper edge ...
        self.assertAlmostEqual(by["A6.U2"] / by["A6.U1"], 1.0, delta=1e-11)       # ... by 7e-13 of it at lambda_L = dx
        self.assertEqual(w.solve("A6").hi_id, "A6.U2")                           # so it is the numerically binding id, to 7e-13

    def test_kappa_window_and_pick_margins(self):
        kw = w.check_kappa_window()
        self.assertTrue(kw["inside"])
        self.assertAlmostEqual(kw["lo"], 1 / math.sqrt(2), places=15)
        self.assertEqual(kw["hi"], 5.0)
        self.assertAlmostEqual(kw["margin_lo"], 2.0 * math.sqrt(2), places=12)       # 2.83
        self.assertAlmostEqual(kw["margin_hi"], 2.5, places=12)
        self.assertIn(w.INPUTS["kappa_adopt"].value, w.KAPPAS)                        # a scanned kappa: nothing is interpolated
        self.assertEqual(w.INPUTS["kappa_II_lo"].status, w.LAB)

    def test_scenario_must_be_a_scanned_kappa(self):
        with self.assertRaises(ValueError):
            w.scenario(1.5, 1.0)

    def test_w_nat_matches_the_box_table(self):
        # 3b report section 4: L = 128 xi_0 at tau_Q = 20 has var(W) 1.332, C = 0.1096 gives 1.349 at g = 10.4 (box: xi_hat 10.41)
        v = w.w_nat_kz(128.0, 0.1096, 1.0, 10.4)
        self.assertAlmostEqual(v ** 2, 1.349, delta=0.005)
        # the solver's bound at kappa = 10, lambda_L = dx: L_ring/xi_0 = 2 pi 0.1 x 10/0.05
        ov = w.scenario(10.0, 1.0)
        e = {x.bound.id: x for x in w.solve("A6", ov).evaluated}["A6.L1"]
        LX = 2 * math.pi * 0.1 * 10.0 / 0.05
        self.assertAlmostEqual(e.value, 3.3 * math.sqrt(0.1096 * LX / 10.4), delta=1e-9)
        self.assertEqual(e.status, w.U)         # R_ring is U, the weakest input
        self.assertAlmostEqual(e.value, 3.80, delta=0.01)

    def test_w_nat_grows_as_lambda_shrinks_and_as_kappa_grows(self):
        def lo(k, c):
            return w.solve("A6", w.scenario(k, c)).lo
        self.assertGreater(lo(2.0, 0.25), lo(2.0, 1.0))
        self.assertGreater(lo(10.0, 1.0), lo(0.3, 1.0))
        self.assertAlmostEqual(lo(2.0, 0.25) / lo(2.0, 1.0), 2.0, places=9)

    def test_surgery_never_binds_near_dx_and_binds_far_below(self):
        W_h = w.check_a6_numbers()["W_human"]
        for k in w.KAPPAS:
            u2 = {e.bound.id: e for e in w.solve("A6", w.scenario(k, 1.0)).evaluated}["A6.U2"].value
            self.assertAlmostEqual(u2 / W_h, 1.0, delta=1e-6)
        u2 = {e.bound.id: e for e in w.solve("A6", w.scenario(10.0, 1e-6)).evaluated}["A6.U2"].value
        self.assertLess(u2 / W_h, 0.5)

    def test_surgery_solution_satisfies_its_inequality_with_equality(self):
        Phi = w.phi0_magic(1.0)
        L = w.ring_inductance(0.1, 5e-3)
        Wm = w.w_surgery_upper(1e3, Phi, L, 3e-10, 0.6)
        self.assertAlmostEqual((Wm * Phi) ** 2 / (2 * L) + Wm * 3e-10 * 0.6, 1e3, delta=1e-6)

    def test_a10_border_edge(self):
        def hi(k):
            win = w.solve("A10L", w.scenario(k, 1.0))
            return win.hi, win.hi_id
        self.assertEqual(hi(2.0)[1], "A10L.U2")
        self.assertAlmostEqual(hi(2.0)[0], 0.05 / 1.0005, places=12)
        self.assertAlmostEqual(hi(1.0)[0], 0.05 / 1.376, places=12)
        self.assertLess(hi(0.3)[0], hi(0.5)[0] )
        self.assertEqual({e.bound.id: e for e in w.solve("A10L", w.scenario(2.0, 1.0)).evaluated}["A10L.U2"].status, w.ASM)   # the scenario inputs are ASM

    def test_gate_truth_table(self):
        g = w.gate_open
        self.assertTrue(g(100.0, 200.0, 1.0, 10, 5, True))
        self.assertFalse(g(300.0, 200.0, 1.0, 10, 5, True))      # (i) fails: too warm
        self.assertFalse(g(200.0, 200.0, 1.0, 10, 5, True))      # strictly below T_pair
        self.assertFalse(g(100.0, 200.0, 0.4, 10, 5, True))      # (i) fails: ring half-formed
        self.assertTrue(g(100.0, 200.0, 0.5, 10, 5, True))       # exactly half is allowed
        self.assertFalse(g(100.0, 200.0, 1.0, 4, 5, True))       # (ii) fails: W < W_th
        self.assertFalse(g(100.0, 200.0, 1.0, 10, 5, False))     # (iii) fails: surgery unpaid

    def test_no_energy_density_test(self):
        # an enormous flux and energy do not open a warm environment
        self.assertFalse(w.gate_open(3e4, 275.0, 1.0, 10 ** 30, 1, True))

    def test_g4_environments_closed_at_the_t_pair_edge(self):
        gate = w.check_gate()
        self.assertEqual(gate["T_pair"], 275.0)
        for name, T, opens in gate["rows"]:
            self.assertFalse(opens, name)

    def test_e_pair_and_quantum(self):
        L = w.ring_inductance(0.1, 5e-3)
        # errata 3: E_pair is the whole flux energy, Phi_0M^2 W^2/(2 L): zero at W = 0, quadratic, no mask
        self.assertEqual(w.e_pair(0, L), 0.0)
        self.assertAlmostEqual(w.e_pair(20, L) / w.e_pair(10, L), 4.0, places=12)
        self.assertAlmostEqual(w.e_pair(7, L) / w.e_pair(1, L), 49.0, places=10)
        # what a debit can draw is the difference above the floor W_th
        self.assertEqual(w.e_pair_drawable(7, 7, L), 0.0)
        self.assertGreater(w.e_pair_drawable(10, 7, L), 0.0)
        self.assertAlmostEqual(w.e_pair_drawable(20, 10, L) / w.e_pair_drawable(14, 10, L), (400 - 100) / (196 - 100))
        # W_max = floor(L j_c A/Phi_0M): the sheet's illustration (3.86e-7 H, 1e10 A/m2, 1 mm2) is 1.87e12
        self.assertAlmostEqual(w.w_max(3.86e-7, 1e10, 1e-6) / 1.87e12, 1.0, delta=0.005)
        self.assertEqual(w.w_max(1.0, 1.0, 0.5 * w.phi0_magic(1.0)), 0)
        q = w.check_a6_numbers()["quantum_J"]
        self.assertTrue(1e-11 < q < 1e-9)                                       # notes: about 1e-10 J

    def test_ring_energy_at_the_upper_edge_is_the_spark(self):
        a6 = w.check_a6_numbers()
        L = a6["L"]
        E = (a6["W_human"] * w.PHI0) ** 2 / (2 * L)
        self.assertAlmostEqual(E / 1e3, 1.0, places=9)

    def test_scaling_with_g_M(self):
        scan = {g: (lo, hi) for g, lo, hi, _ in w.check_a6_numbers()["scan"]}
        self.assertAlmostEqual(scan[10.0][0] / scan[1.0][0], 100.0, delta=1e-6)
        self.assertAlmostEqual(scan[10.0][1] / scan[1.0][1], 10.0, delta=1e-6)


class A7(unittest.TestCase):
    def test_compass_edge(self):
        e = w.solve("A7")
        B_M = math.sqrt(2 * w.MU0 * 1e5)
        # run 8: the compass reads the horizontal field H (15-40 microtesla), not the 65 microtesla total, at about 1 degree
        # (was 65e-6 x tan 0.5 deg = 0.57 microtesla -> 1.13e-6); the edge stays of order 1e-6
        expect = 40e-6 * math.tan(math.radians(1.0)) / B_M
        self.assertAlmostEqual(e.lo, expect, delta=1e-12)
        self.assertAlmostEqual(e.lo, 1.39e-6, delta=2e-8)
        self.assertAlmostEqual(40e-6 * math.tan(math.radians(1.0)), 0.70e-6, delta=0.01e-6)
        self.assertAlmostEqual(15e-6 * math.tan(math.radians(1.0)), 0.26e-6, delta=0.01e-6)
        self.assertEqual(e.lo_id, "A7.L1")

    def test_default_upper_is_the_settled_pump_edge(self):
        e = w.solve("A7")
        self.assertAlmostEqual(e.hi, 1e-2, delta=1e-12)
        self.assertEqual(e.hi_id, "A7.U1")
        leak = [x for x in e.evaluated if x.bound.id == "A7.U2"][0]
        self.assertAlmostEqual(leak.value, 0.397, delta=1e-3)                   # sheet: 0.40, now not binding
        pump = [x for x in e.evaluated if x.bound.id == "A7.U1"][0]
        self.assertEqual(pump.status, w.ASM)

    def test_window_middle_and_pick_margins(self):
        e = w.solve("A7")
        # run 8: lower edge 1.13e-6 -> 1.39e-6 (horizontal field, 1 degree); middle 1.06e-4 -> 1.18e-4; margin 88.4 -> 71.8
        self.assertAlmostEqual(e.lo, 1.39e-6, delta=2e-8)
        self.assertAlmostEqual(e.geomid, 1.18e-4, delta=3e-6)
        pick = w.SHEET_DEFAULT_PICKS["A7"]
        self.assertEqual(pick, 1e-4)
        self.assertAlmostEqual(pick / e.lo, 71.8, delta=0.5)
        self.assertAlmostEqual(e.hi / pick, 100.0, delta=1e-6)
        self.assertEqual(w._margins(e, pick), "71.8 / 100")


class Others(unittest.TestCase):
    def test_a8_a9_are_open(self):
        self.assertEqual(w.solve("A8").verdict, "UNBOUNDED")
        self.assertEqual(w.solve("A9").verdict, "UNBOUNDED")

    def test_a10(self):
        win = w.solve("A10L")
        self.assertAlmostEqual(win.hi, 0.05 / 1.0005, places=12)               # run 11: CR7 at kappa 2 (0.05% tighter than the sheet's dx)
        self.assertEqual(win.hi_id, "A10L.U2")
        self.assertIsNone(win.lo)                                              # W10b: the lower edge stays OPEN, no pick
        self.assertEqual(win.verdict, "ONE-SIDED")
        self.assertEqual(w.solve("A10T").hi, 275.0)
        by = {e.bound.id: e for e in win.evaluated}
        self.assertEqual(by["A10L.U1"].status, w.ASM)
        self.assertEqual(by["A10L.U1"].value, 0.05)
        self.assertEqual(by["A10L.L1"].status, "OPEN")

    def test_a11_lower_is_assumed_cadence(self):
        win = w.solve("A11")
        self.assertAlmostEqual(win.lo, 1.0)
        by = {e.bound.id: e for e in win.evaluated}
        self.assertEqual(by["A11.L1"].status, w.ASM)


class SettledItems(unittest.TestCase):
    def test_o2_o3_o4_settled_and_a12_gone(self):
        for k in ("O1", "O2", "O3", "O4", "O5", "O6"):
            self.assertIn(k, w.SETTLED)
        self.assertNotIn("A12", w.DIALS)
        self.assertEqual([b.id for b in w.BOUNDS if b.dial == "A12" or b.id.startswith("A12")], [])
        self.assertFalse(hasattr(w, "_fk_sens"))
        self.assertEqual(w.OPTIONS, [])

    def test_e_allow_is_a_settled_input_and_o5_has_no_options(self):
        i = w.INPUTS["E_allow"]
        self.assertEqual((i.value, i.unit, i.status), (1e5, "J", w.ASM))
        self.assertIn("owner O5 (settled 2026-12-02)", i.source)
        self.assertEqual([o for o in w.OPTIONS if o.item == "O5"], [])
        self.assertNotIn("O5", w.ITEM_DIALS)
        self.assertNotIn("O5", w.ITEM_TITLE)
        self.assertIn("O5", w.SETTLED)
        with self.assertRaises(KeyError):
            w.option_overrides("O5", "b")

    def test_report_has_no_a12_dial_and_has_run5(self):
        text = w.build_report()
        self.assertNotIn("### A12", text)
        self.assertNotIn("A12.L1 |", text)
        self.assertNotIn("A12 (f_k <= 1)", text)
        self.assertNotIn("A12 lower and the cap", text)
        self.assertIn("Run 4 to run 5", text)
        self.assertIn("retired by O2", text)


class Owner(unittest.TestCase):
    def test_options_is_empty_and_no_item_keeps_options(self):
        self.assertEqual(w.OPTIONS, [])
        self.assertEqual(w.ITEM_DIALS, {})
        self.assertEqual(w.ITEM_TITLE, {})
        self.assertEqual(sorted(w.SETTLED), ["O1", "O2", "O3", "O4", "O5", "O6"])
        with self.assertRaises(KeyError):
            w.option_overrides("O6", "c")

    def test_o6_removed_from_options_and_settled(self):
        self.assertEqual([o for o in w.OPTIONS if o.item == "O6"], [])
        self.assertNotIn("O6", w.ITEM_DIALS)
        self.assertNotIn("O6", w.ITEM_TITLE)
        self.assertIn("O6", w.SETTLED)

    def test_sheet_default_picks_inside_windows_and_match_solver(self):
        for d, sp in w.SHEET_DEFAULT_PICKS.items():
            win = w.solve(d)
            self.assertIsNotNone(win.lo, d)
            if win.hi is None:                                  # A2: one-sided by decision
                self.assertIn(d, w.ONE_SIDED_BY_DECISION)
                continue
            self.assertTrue(win.lo <= sp <= win.hi, d)
            # Every pick here is an owner pick, and G6 asks for a margin of at least 2 on each side.  A3 is
            # O3 is re-settled (run 9): A3's margins 2.46 / 2.44 clear it like the others.
            self.assertGreaterEqual(sp / win.lo, 2.0, d)
            self.assertGreaterEqual(win.hi / sp, 2.0, d)
            # A4 and A5 were picked as the log-middle of their windows, so they must still agree with the solver.
            # A7 (O5) is an owner pick inside a window whose middle moved with the run 8 compass edge (1.18e-4
            # against 1e-4); its margins above are the test, not agreement with the middle.
            if d in ("A4", "A5"):
                self.assertAlmostEqual(w.solver_pick(d, None, win) / sp, 1.0, delta=0.13, msg=d)


class Report(unittest.TestCase):
    def test_report_lists_every_dial_bound_and_section(self):
        text = w.build_report()
        for d in w.DIALS:
            self.assertIn(f"### {d} ", text)
        for b in w.BOUNDS:
            self.assertIn(b.id, text)
        for s in ("Run 1 to run 2", "Run 2 to run 3", "Run 3 to run 4", "Run 4 to run 5", "Run 5 to run 6", "natural-accumulation check", "Owner items",
                  "Strict windows", "Open questions", "v1.4", "A2 ONE-SIDED", "Run 6 to run 7", "Run 7 to run 8",
                  "Run 8 to run 9", "Run 9 to run 10", "Run 10 to run 11", "0.10 Run 10 to run 11", "10.7 The kappa dial", "O3 re-settled (reply 13 Q1)", "Library 2026-12-02 (window inputs)",
                  "M-Lab 3b inputs (status LAB)", "F10.", "F11.", "F12.", "F13."):
            self.assertIn(s, text)
        self.assertNotIn("f_cast_ref |", text)         # the dead input is not listed
        self.assertNotIn("| M_ore |", text)
        for f in ("F1.", "F2.", "F3.", "F4.", "F5.", "F6.", "F7.", "F8.", "F9."):
            self.assertIn(f, text)
        self.assertNotIn("IR5 clamped", text.replace("'IR5 clamped'", ""))

    def test_main_writes_file(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "r.md")
            self.assertEqual(w.main(["--out", p]), 0)
            self.assertGreater(os.path.getsize(p), 5000)

    def test_report_handles_empty_options(self):
        text = w.build_report()
        self.assertIn("Owner items: all settled (no options)", text)
        self.assertIn("O6 (settled)", text)
        self.assertIn("mixed regime where M3 ray packets need a diffraction spread", text)
        self.assertIn("| A4 ", text)
        self.assertNotIn("windows under each option", text)

    def test_report_a3_lines_and_f7(self):
        text = w.build_report()
        self.assertIn("A3 at P_peak 1.5 kW (fit, reference): window [0.1667, 0.9992]", text)
        self.assertIn("A3 at P_peak 2.0 kW (trained, information): window [0.125, 0.9992]", text)
        self.assertNotIn("O3 is REOPENED", text)
        self.assertIn("0.7-200 GJ in total", text)
        self.assertIn("a world feature to report to the owner, not a hazard", text)
        self.assertIn("UPPER bound", text)
        for r in (0.1, 1, 5):
            self.assertIn(f"At {r:g} strikes a year", text)

    def test_deterministic(self):
        self.assertEqual(w.build_report(), w.build_report())


if __name__ == "__main__":
    unittest.main()
