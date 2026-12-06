"""M-Lab 1 window solver for the Bucket A dials of the Level 1 target sheet v1.5.3 (run 11; laws frozen, errata 2026-12-02, 2026-12-05, 2026-12-06).

Source of the method: references/mark_1_reply_11.md section 2 and docs/magic-level1-sheet.md
section 7.  Each Bucket A dial is bounded from one side by human-scale usability (the cases
that must work) and from the other side by A2 (warm granite, water and air stay inert) and
G4 (a 1 GJ bolt, lava, deep crust and a star's core open no doorway and start no runaway).
The surviving [min, max] is the window; the geometric middle is the pick; G6 asks that the
window span a factor of 2 to 10.

Rules kept here (owner rules, 2026-12-02):
  * A bound is an explicit inequality in physical units.  The inputs it uses are read through
    Ctx.v(name), so the list of inputs and the weakest provenance of each bound are recorded by
    the code, not typed by hand.  A bound that reads another dial's edge takes the status of the
    edge it reads.
  * Every input has a source or is marked U (unverified).  ASM marks a value the sheet itself
    declared ASSUMED (and every value an owner option supplies).  A bound that needs a decision
    nobody has made is OPEN: it carries the question, may carry a sensitivity table, and never
    enters the window.
  * Directions follow the inequality.  The sheet's table now does too (finding F5 of run 1 is closed).
  * No special case or trope rule: every bound is arithmetic on stated quantities.
  * Nothing is tuned to open a window.  Where an owner item changes a window, the window is shown
    under each option (OPTIONS below).  Since run 7 every owner item is settled and OPTIONS is empty.

History: the report keeps "Run 1 to run 2", "Run 2 to run 3", "Run 3 to run 4", "Run 4 to run 5", "Run 5 to run 6", "Run 6 to run 7", "Run 7 to run 8", "Run 8 to run 9", "Run 9 to run 10" and "Run 10 to run 11" (sections 0.1 to 0.10).
Run 4 (owner decision O1, 2026-12-02): A2 is ONE-SIDED.  The tonne-ore product edge (e_1 r M_ore <= E_bolt)
is gone as a window edge; C146 is met by "no runaway" and by an informational natural-accumulation check
(bolt pump x strike rate x retention against e_cap x M).  The owner picks e_1 = 4e5 J/kg, r = 4.
Run 5 (owner decisions O2, O3, O4, 2026-12-02): O3 settled (c), so t_burst = 60 s is an input and A3 has the window
[0.2, 0.9987] with the owner pick 0.45; O4 settled (d), so the dial A12 (f_k) is deleted; O2 settled (a), no dial change
(A4p stays as a recorded G6-knife reference, retired by O2).  Nothing is tuned.
Run 6 (owner decision O5, 2026-12-02): O5 settled (b) with neutral carriers, so E_allow = 100 kJ is an input, the pump edge
is k_x g_M <= 1e-2 and the R6.1 charged-carrier pin does not apply; A7 has the window [1.13e-6, 1e-2] with the sheet pick 1e-4,
and A1's upper edges are read at that k_x pick.  Nothing is tuned.
Run 7 (owner decision O6, 2026-12-02): O6 settled (c): casting band 1 to 100 GHz, hum 100 Hz, light-like 0.999 c.  A4 is
[1e-7, 0.0447] with the pick 6.7e-5 (67 kHz); A5 is [2e11, 5.73e12] with the pick 1.1e12 Hz.  No owner item keeps options.
Nothing is tuned.
Run 8 (Library 2026-12-02 (window inputs), no owner decision): measured inputs.  P_peak_max 2.5 -> 2.0 kW (trained; P_peak_fit 1.5 kW), c_body 3.5 -> 3.0,
Q_body_max 1.2 -> 0.7 MJ (1.0 MJ hard ceiling), A2e.L2 gains the critical flux q_cr, A7.L1 reads the horizontal field and 1 degree, the strike rate is
qualified (5 a year only for a prominent summit; 0.1 to 1 for a deposit), remanence is 0.5 only as the ideal ceiling, F7 now rests on the store law.
O3 is REOPENED by the new P_peak (the settled t_burst = 60 s and the pick 0.45 are not changed).  Nothing is tuned.
Run 9 (owner and reviewer, reply 13 Q1, sheet errata v1.5.1, 2026-12-03): O3 RE-SETTLED.  t_burst = 120 s (the fit person's 1.5 kW sustained is
the reference; the trained 2.0 kW row stays as information), A3 is [0.1667, 0.9992] with the pick 0.41 (margins 2.46 and 2.44).  The doorway
ring energy is the whole-energy form E_pair = Phi_0M^2 W^2/(2 L_ring) (errata 3); A6.U1 and A6.U2 already read it that way.  Nothing is tuned.
Run 10 (reviewer reply 14 section 4 priority 3, M-Lab 3b report of 2026-12-05): a new input status LAB (measured by a lab box, the report
named as the source; weaker than SRC, stronger than ASM).  CR12 (natural winding, with its constant C), CR8 (tube tension per quantum) and CR7 (border
width) enter as LAB inputs.  They give A6.L1, A6.U2 and a new A10L.U2 a formula; each still needs the decision kappa = lambda_L/xi (F-D3) and
lambda_L, so no default window moves (the bounds stay OPEN until those are adopted; section 10 of the report gives the windows under each scanned
kappa).  CR9 has no dial to read it.  Nothing is tuned.
Run 11 (owner with reviewer reply 15, answer 1, sheet errata v1.5.3, 2026-12-06): kappa = lambda_L/xi is a Bucket A dial of the sheet (type II,
window [1/sqrt 2, 5.0], pick 2.0) and is a settled owner input here (kappa_adopt, status ASM).  The run 10 scenario at kappa = 2 and lambda_L = dx
is now the default: A6.L1, A6.U2 and A10L.U2 are written with the LAB inputs exactly as run 10's scenarios computed them (no interpolation, no
new number).  lambda_L itself stays a dial with its lower edge OPEN (W10b); the default evaluates the three edges at lambda_L = dx, the sheet's upper
edge, as run 10 did.  Nothing is tuned.

Run:  python l1_windows.py [--out PATH]   (writes the report; default lab/results/magicL/M1/report.md)
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

# --------------------------------------------------------------------------------------------
# Constants (CODATA 2018 exact or recommended values)
# --------------------------------------------------------------------------------------------
H_PLANCK = 6.62607015e-34      # J s, exact
K_B = 1.380649e-23             # J/K, exact
E_CHARGE = 1.602176634e-19     # C, exact
C_LIGHT = 299792458.0          # m/s, exact
MU0 = 1.25663706212e-6         # H/m, CODATA 2018
ALPHA_EM = 1.0 / 137.035999084  # CODATA 2018
PHI0 = H_PLANCK / (2.0 * E_CHARGE)  # Wb, flux quantum h/2e, 2.0678e-15

# --------------------------------------------------------------------------------------------
# Inputs.  status: SRC = cited to a repo document or a standard value, LAB = measured by a lab box (run 10), ASM = the sheet's own
# ASSUMED (or an owner option), U = unverified (needs a source).  Rank gives the weakest status.
# --------------------------------------------------------------------------------------------
SRC, LAB, ASM, U = "SRC", "LAB", "ASM", "U"
# LAB (run 10): measured by a lab box of this repo, the box report is the source; weaker than SRC (a cited record), stronger than ASM (a declared assumption)
_RANK = {SRC: 0, LAB: 1, ASM: 2, U: 3}


@dataclass(frozen=True)
class Inp:
    name: str
    value: float
    unit: str
    status: str
    source: str


INPUTS: Dict[str, Inp] = {}


def _inp(name, value, unit, status, source):
    assert name not in INPUTS, name
    INPUTS[name] = Inp(name, value, unit, status, source)


# grid and cadence (sheet, Grid and section 8)
_inp("dx", 0.05, "m", SRC, "level1 sheet, Grid")
_inp("dt", 0.025, "s", SRC, "level1 sheet, Grid")
_inp("m5_ticks", 40, "ticks", ASM, "level1 sheet section 8: slow cadence 40 ticks, ASSUMED (notes 8)")
# A2: stores (gem class; owner item O1 is settled)
_inp("E_spark_min", 1.0e3, "J", SRC, "reply 11 section 2 ('spark costs kJ-100 kJ'); sheet A2")
_inp("E_spark_max", 1.0e5, "J", SRC, "reply 11 section 2; sheet A2")
_inp("m_gem", 0.1, "kg", ASM, "sheet A2: 1 kJ spark, 0.1 kg gem, ASM")
_inp("E_G4_bolt", 1.0e9, "J", SRC, "reply 11 section 2 ('1 GJ lightning bolt'); sheet A1 pump edge and G4; Library 2026-12-02 (window inputs), Cooray 1997: 0.95 GJ for a four-stroke flash; Maggio et al. 2009 (via Salinas et al. 2021): 0.2-7 GJ from charge x potential; survey range 1e7-1e10 J")
# owner decision O1 (settled 2026-12-02, docs/magic-science.md): the pick, and the natural-accumulation inputs
_inp("e1_pick", 4.0e5, "J/kg", ASM, "owner O1 (settled 2026-12-02): e_1 = 4e5 J/kg")
_inp("r_pick", 4.0, "1", ASM, "owner O1: r = e_cap/e_1 = 4 (a store cracks at s = 2)")
_inp("E_pump_O5b", 1.0e5, "J", ASM, "O5(b): a 1 GJ bolt pumps at most 100 kJ into the magic field; O1 assumes it")
_inp("E_allow", 1.0e5, "J", ASM, "owner O5 (settled 2026-12-02): a 1 GJ bolt may pump at most 100 kJ into the magic field, "
     "k_x g_M <= 1e-2; carriers are neutral, so the R6.1 pin does not apply")
_inp("strike_rate_yr", 5.0, "1/yr", SRC, "Library 2026-12-02 (window inputs), Eriksson's law (Diendorfer 2010): 5 a year only for a PROMINENT SUMMIT (effective height 200-300 m at ground flash density 2-5 per km2 a year); Hodanish et al. 2019 for the flash density")
_inp("strike_rate_deposit_lo", 0.1, "1/yr", U, "Library 2026-12-02 (window inputs) (library inference, not measured): one deposit tens of metres across catches 0.1 to 1 strike a year")
_inp("strike_rate_deposit_hi", 1.0, "1/yr", U, "Library 2026-12-02 (window inputs) (library inference, not measured): one deposit tens of metres across catches 0.1 to 1 strike a year")
_inp("tau0_s", 1.0e-9, "s", SRC, "Library 2026-12-02 (window inputs), Moreno et al. 2024 (arxiv:2401.12080): computed 1.8 ns for magnetite; published estimates span 1e-13 to 1e-7 s, which moves n by +-7 at a fixed retention, so a store is better specified by its retention time than by tau_0")
_inp("G6_factor", 2.0, "1", SRC, "G6: a phenomenon must hold over a factor of 2-10 in its parameters (docs/magic-science.md G6)")
# wood ignition by contact (A2 lower, case 'a contact gem lights wood within seconds')
_inp("t_ignite", 10.0, "s", U, "'within seconds' read as at most 10 s")
_inp("k_rho_c_wood", 1.2e5, "W2 s/(m4 K2)", U, "wood k 0.14 W/m/K x rho 500 kg/m3 x c 1.7 kJ/kg/K (u), thermally thick slab")
_inp("dT_ignite", 330.0, "K", SRC, "Library 2026-12-02 (window inputs), Babrauskas (Ignition Handbook): piloted flaming ignition at a surface temperature of 300-365 C, from 20 C")
_inp("q_cr_wood", 1.4e4, "W/m2", SRC, "Library 2026-12-02 (window inputs), Buschman 1961 (NBS Report 7306, Table 1): critical flux for piloted ignition of wood 11.1-17.4 kW/m2 (poplar 16.1); McAllister, Finney & Cohen 2010: dry poplar ignites in 9.7 s at 50 kW/m2; the library takes about 14 kW/m2 (critical flux 11-17)")
_inp("A_contact", 1.0e-4, "m2", U, "1 cm2 contact patch (u)")
_inp("f_transfer", 0.5, "1", U, "share of the gem's heat that enters the wood face (u)")
# store law (IR5 v1.4) and lava: magnetite is Bucket B (sheet B8, all (u)); gem class is the A2 pick
_inp("B_ext_min", 25e-6, "T", SRC, "sheet B7 (Q1.2): 25-65 microtesla analogue")
_inp("B_ext_max", 65e-6, "T", SRC, "sheet B7 (Q1.2)")
_inp("B_regional", 0.35, "T", ASM, "notes 3: regional energy density 0.05 MJ/m3 (Q13 'moderate', a recommendation) gives sqrt(2 mu0 u) = 0.35 T")
_inp("Bc0_magnetite", 0.056, "T", U, "sheet B8: B_c0 = 0.056 T (u)")
_inp("e1_magnetite", 2.6, "J/kg", U, "sheet B8 / notes 6: K1 = 1.35e4 J/m3 over rho = 5.2e3 (u)")
_inp("Ms_magnetite", 4.8e5, "A/m", U, "sheet B8: m_1 n_c = 4.8e5 A/m (u)")
_inp("rho_magnetite", 5.2e3, "kg/m3", U, "notes 6 (u)")
_inp("Tc_magnetite", 858.0, "K", SRC, "sheet B5: Curie 858 K magnetite; Library 2026-12-02 (window inputs): kept for magnetite, but the real basalt carrier is titanomagnetite (Tc_titanomagnetite_lo, _hi)")
_inp("rho_gem", 3.0e3, "kg/m3", U, "notes 3: gem-class density (u)")
_inp("Ms_gem", 5.0e5, "A/m", U, "notes 3: M_s like magnetite (u)")
_inp("N_demag", 1.0 / 3.0, "1", ASM, "sheet T5: N_d = 1/3 (ASSUMED)")
_inp("M_lava_mag", 5.0e7, "kg", SRC, "Library 2026-12-02 (window inputs), State of Hawaii Data Book Table 5.19: a SMALL flow of 1e6 m3 (Kilauea 1973) x 2.7e3 kg/m3 x 1-3 wt% magnetite-equivalent; typical eruptions are bigger, see M_lava_typ_lo and M_lava_typ_hi")
_inp("M_lava_typ_lo", 3.0e8, "kg", SRC, "Library 2026-12-02 (window inputs): typical eruptions hold 3e8 to 8e10 kg of magnetite (Hawaii Data Book Table 5.19 volumes 2e5 to 4.4e9 m3; Yang et al. 2024 magnetite content)")
_inp("M_lava_typ_hi", 8.0e10, "kg", SRC, "Library 2026-12-02 (window inputs): typical eruptions hold 3e8 to 8e10 kg of magnetite (Hawaii Data Book Table 5.19; Yang et al. 2024)")
_inp("Tc_titanomagnetite_lo", 473.0, "K", SRC, "Library 2026-12-02 (window inputs), Kent et al. 1978: the real basalt carrier is titanomagnetite, Curie often 200-400 C in oceanic basalt")
_inp("Tc_titanomagnetite_hi", 673.0, "K", SRC, "Library 2026-12-02 (window inputs): titanomagnetite Curie 200-400 C (473-673 K); 500-580 C in oxidised subaerial flows")
_inp("Mrs_Ms_ideal", 0.5, "1", SRC, "Library 2026-12-02 (window inputs), Stoner and Wohlfarth 1948: 0.5 is the IDEAL ceiling for non-interacting uniaxial single-domain grains with random axes")
_inp("Mrs_Ms_basalt_median", 0.24, "1", SRC, "Library 2026-12-02 (window inputs), Yang et al. 2024 (doi:10.1029/2023gc011222) Table 2: submarine basalts 0.12-0.78, median 0.24 (n 17)")
_inp("Mrs_Ms_lodestone_lo", 0.10, "1", SRC, "Library 2026-12-02 (window inputs), Wasilewski and Kletetschka 1999 (abstract): lodestones Mrs/Ms 0.10-0.26")
_inp("Mrs_Ms_lodestone_hi", 0.26, "1", SRC, "Library 2026-12-02 (window inputs), Wasilewski and Kletetschka 1999 (abstract): lodestones Mrs/Ms 0.10-0.26")
# A3: body (burst time: owner item O3 is settled)
_inp("t_burst", 120.0, "s", ASM, "owner O3 (re-settled, reply 13 Q1, sheet errata v1.5.1): a 30 kJ burst from the body alone may take up to about 120 s, at the fit person's sustained 1.5 kW")
_inp("E_burst", 3.0e4, "J", SRC, "Q12 in docs/magic-design.md: thrown-rock scale, about 30 kJ burst")
_inp("P_peak_max", 2.0e3, "W", SRC, "Library 2026-12-02 (window inputs), Spencer and Gastin 2001 (doi:10.1097/00005768-200101000-00024) Table 2: highly trained runners burn 31 W/kg over 49 s (2.15 kW at 70 kg) and 27 W/kg over 113 s; the old 2.5 kW (sheet B2) is a peak of a few seconds, not a 60 s figure; library pick about 2.0 kW (trained)")
_inp("P_peak_fit", 1.5e3, "W", SRC, "Library 2026-12-02 (window inputs), Spencer and Gastin 2001 Table 2 and the VO2max reading: library fit-adult pick 1.5 kW (aerobic ceiling alone 1.1-1.35 kW at 70 kg)")
_inp("P_peak_min", 1.0e3, "W", SRC, "sheet B2; Library 2026-12-02 (window inputs): a fit adult's aerobic ceiling is 1.1-1.35 kW at 70 kg (VO2max 45-55 mL/(kg min))")
_inp("Q_body_max", 0.7e6, "J", SRC, "Library 2026-12-02 (window inputs), ACSM 2023 heat-illness consensus (doi:10.1249/jsr.0000000000001058): core to 40 C is the heat-stroke line, 70 kg x 3.0 kJ/(kg K) x 3 K = 0.63-0.73 MJ; the old 1.2 MJ (+5 K, 42 C) is inside heat stroke")
_inp("Q_body_hard", 1.0e6, "J", SRC, "Library 2026-12-02 (window inputs), ACSM 2023 and the cyclists racing at 41.5 C (doi:10.1136/bjsports-2018-099881): 0.94-1.09 MJ to 41.5 C is the most seen without harm, a HARD CEILING")
_inp("E_fireball", 9.0e8, "J", SRC, "case C26: 0.9 GJ effect; docs/magic-design.md Q14")
_inp("m_body", 70.0, "kg", SRC, "Q6 (70 kg body)")
_inp("c_body", 3.0e3, "J/(kg K)", SRC, "Library 2026-12-02 (window inputs), Xu et al. 2022 (doi:10.1080/23328940.2022.2088034): tissue-weighted 2.98 (2.95-3.03); the old 3.5 traces to Burton 1935 and was assumed, never measured")
# A1 / A7: weak link (lightning pump: owner item O5)
_inp("leak_max", 1.0e-3, "1", ASM, "sheet A1: leak <= 1e-3, ASSUMED at the C189 scale")
_inp("g_M_ref", 1.0, "1", ASM, "reference point g_M = 1 (alpha_M = alpha_EM) for the k_x and ring edges; the sheet picks A7 at g_M = 1")
_inp("theta_compass", math.radians(1.0), "rad", SRC, "Library 2026-12-02 (window inputs), ISO 25862:2009 and TC 3-25.26 (library inference): a visible twitch of a hand compass is about 1 degree (0.5 degree for a large damped card); the old 0.5 degree was assumed")
_inp("H_horiz_max", 40e-6, "T", SRC, "Library 2026-12-02 (window inputs), ISO 25862:2009: a compass responds to the HORIZONTAL field H, 15-40 microtesla, not the 65 microtesla total; the edge uses the worst case 40")
_inp("H_horiz_min", 15e-6, "T", SRC, "Library 2026-12-02 (window inputs), ISO 25862:2009: horizontal field 15-40 microtesla (the other end of the 0.26-0.70 microtesla range at 1 degree)")
_inp("V_cast", 1.0, "m3", U, "volume over which a strong casting's field energy sits (u)")
# A4, A5 (casting band, hum, light-like: owner item O6 is settled)
_inp("f_hum", 100.0, "Hz", ASM, "owner O6 (settled 2026-12-02): ward hum 100 Hz")
_inp("f_band_top", 1.0e11, "Hz", ASM, "owner O6 (settled 2026-12-02): casting band top 100 GHz")
_inp("f_band_bot", 1.0e9, "Hz", ASM, "owner O6 (settled 2026-12-02): casting band bottom 1 GHz (1 to 6 GHz is a mixed regime: M3 ray "
     "packets need a diffraction spread, sheet A5 line)")
_inp("beta_ll", 0.999, "1", ASM, "owner O6 (settled 2026-12-02): light-like means v_g >= 0.999 c")
_inp("f_brain_30", 30.0, "Hz", SRC, "sheet A5, Q2.4: brain 1 and 30 Hz")
_inp("f_brain_100", 100.0, "Hz", U, "sheet A5: 100 Hz (u, Nunez)")
_inp("T_cold_env", 275.0, "K", U, "sheet A5, A10: coldest ordinary environment 275 K (u)")
_inp("v_pack_lo", 10.0, "m/s", U, "case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only)")
_inp("v_pack_hi", 99.0, "m/s", U, "case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only)")
# A6: doorway ring and gate
_inp("R_ring", 0.1, "m", U, "a hand-built ring of 10 cm radius (u)")
_inp("a_wire", 5.0e-3, "m", U, "wire radius 5 mm (u)")
_inp("I_bolt", 3.0e4, "A", SRC, "sheet notes 6; Library 2026-12-02 (window inputs), Berger, Anderson and Kroninger 1975 (as in Diendorfer 2010): median negative first-stroke peak 30 kA (n 101), 14-80 kA from the 95% to the 5% point")
_inp("k_x_pick", 1.0e-4, "1", ASM, "sheet A7 pick (owner O5 settled); the A1 upper edges and the W_bolt reference row read it")
_inp("ns_gate_frac", 0.5, "1", ASM, "sheet T7 gate (i): n_s >= n_s0/2 all round; the half is ASSUMED")
_inp("T_lightning", 3.0e4, "K", SRC, "notes 6; Library 2026-12-02 (window inputs): spectroscopic peak temperature about 28,000-31,000 K [background]")
_inp("T_magma", 1.4e3, "K", U, "notes 6: magma 1,400 K (u)")
_inp("T_crust", 275.0, "K", U, "notes 6: deep crust 275 K (u)")
_inp("T_sun_core", 1.5e7, "K", U, "notes 6: sun's core 1.5e7 K (u)")
_inp("T_room", 300.0, "K", SRC, "B6 uses 300 K")
# A9 retention
_inp("n_ret_lo", 40.0, "kT", SRC, "case C151, sheet A9: retention over 40-43 kT (also the retention barrier of the O1 check)")
_inp("n_ret_hi", 43.0, "kT", SRC, "case C151, sheet A9")
# A10
_inp("lambda_cells_max", 1.0, "cells", ASM, "sheet A10: lambda_L <= dx, ASM (R0 T10 asks only for sharp borders)")

# M-Lab 3b (run 10): measured by a lab box.  Source for every row: lab/results/magicL/M3/3b_report.md (2026-12-05), section named in the row.
# The "sceptic" of that report named in reply 14 is not in the repo; the numbers are the report's own, with the uncertainties it states (LAB_UNC).
_LAB3B = "lab/results/magicL/M3/3b_report.md"
KAPPAS = (0.3, 0.5, 0.7071, 1.0, 2.0, 5.0, 10.0)      # the kappa the box scanned (F-D3: the sheet adopts none); no value is interpolated
# CR7: max(w_psi, lambda_B)/lambda for a step border at H = 0.3 H_c (3b report section 2)
CR7_BORDER = {0.3: 4.499, 0.5: 2.710, 0.7071: 1.928, 1.0: 1.376, 2.0: 1.0005, 5.0: 1.0001, 10.0: 1.0001}
# CR7: w_psi/xi, the 10% to 90% rise of |psi| (section 2)
CR7_WPSI_XI = {0.3: 1.3497, 0.5: 1.3551, 0.7071: 1.3632, 1.0: 1.3759, 2.0: 1.4133, 5.0: 1.4676, 10.0: 1.4985}
# CR8: one-quantum tube energy per length, in Phi_0M^2/(mu_M0 lambda^2) (section 3)
CR8_EPS1 = {0.3: 0.05663, 0.5: 0.06907, 0.7071: 0.07958, 1.0: 0.09205, 2.0: 0.12356, 5.0: 0.17832, 10.0: 0.22718}
# CR8: R_W = eps_W/(W eps_1) for W = 2 and 3 quanta merged in one axisymmetric tube (section 3; the sheet's K_rim is linear in W, R_W = 1)
CR8_R2 = {0.3: 0.901, 0.5: 0.958, 0.7071: 1.000, 1.0: 1.046, 2.0: 1.146, 5.0: 1.288, 10.0: 1.391}
CR8_R3 = {0.3: 0.851, 0.5: 0.935, 0.7071: 1.000, 1.0: 1.071, 2.0: 1.231, 5.0: 1.476, 10.0: 1.671}
# CR9: patch pinning, f_p xi/eps_1 at r_p = xi (section 5): (kappa, delta) -> value; holes are UNCLEAR (no force from the constrained-zero method)
CR9_PATCH = {(0.7, 0.3): 0.0550, (0.7, 1.0): 0.1454, (2.0, 0.3): 0.0327, (2.0, 1.0): 0.0849, (5.0, 0.3): 0.0166}
LAB_UNC = {
    "cr12_C": "+-0.0017 (spread of the nine ring points, 0.1071 to 0.1122; each point's own variance has a 3% standard error)",
    "cr12_g_min": "10.41 to 10.46 over L = 64 to 256 at tau_Q = 20 (xi_hat grows as tau_Q^0.238, 13.8 at 80, 20.3 at 320)",
    "CR7": "converged: w_psi to 1.3e-6 absolute, lambda_B to 2.6e-5 relative (BVP tolerance and domain study)",
    "CR8": "converged: 2D lattice against the radial reference to 5.4e-4 at the finest grid (second order)",
    "CR9": "patches: force changes 0.3% to 0.5%, U_p 1% between h = 1/4 and 1/8; holes UNCLEAR",
}
_inp("cr12_C", 0.1096, "1", LAB, _LAB3B + " section 4 (CR12): sigma_W^2 = C L_ring/xi_hat, C = 0.1096 +- 0.0017 over nine points; geodesic estimate 1/12, a factor 1.32 lower")
_inp("cr12_z", 3.3, "1", SRC, "99.9% point of |W| for a normal winding, 3.3 sigma (rule PASS_RULE_M3B B4; the standard two-sided 99.9% value is 3.29)")
_inp("cr12_g_min", 10.4, "1", LAB, _LAB3B + " section 4 (CR12): xi_hat/xi_0 = 10.4 at the fastest quench the box ran (tau_Q = 20 tau_0), the smallest freeze-out length measured, so the most windings; a quench faster than 20 tau_0 was not run")
_inp("cr12_L_lo", 64.0, "1", LAB, _LAB3B + " section 4: the box's range of L_ring/xi_0 is 64 to 256; a W_nat outside it is an extrapolation of the independent-domain scaling (slope of ln var on ln L 0.99 to 1.02)")
_inp("cr12_L_hi", 256.0, "1", LAB, _LAB3B + " section 4: upper end of the box's range of L_ring/xi_0")
# Run 11 (owner with reviewer reply 15, answer 1): kappa = lambda_L/xi adopted.  The scenario of run 10 at kappa 2, lambda_L = dx is the default.
_inp("kappa_adopt", 2.0, "1", ASM, "owner with reviewer reply 15 (answer 1): kappa = lambda_L/xi = 2.0, type II; the owner's pick, a settled input (sheet errata v1.5.3, A13)")
_inp("lambda_L_cells_adopt", 1.0, "cells", ASM, "run 10's scenario value, kept: A6.L1, A6.U2 and A10L.U2 are evaluated at lambda_L = dx, the sheet's A10 upper edge; the lower edge of lambda_L (W10b) is still OPEN")
_inp("kappa_II_lo", 1.0 / math.sqrt(2.0), "1", LAB, _LAB3B + " section 1 (A5: the radial W = 1 and W = 2 energies are equal at kappa_c = 0.707102; A6: the wall energy is zero at 0.7071001): the type I / type II boundary 1/sqrt 2, GL theory")
_inp("kappa_hi", 5.0, "1", ASM, "owner with reviewer reply 15 (answer 1): the upper edge of the kappa window, given by the reply without a derivation; the reply's own margin 2.5 below it")
for _k in KAPPAS:
    _inp(f"cr7_border_k{_k:g}", CR7_BORDER[_k], "1", LAB, _LAB3B + f" section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = {_k:g} (w_psi/xi = {CR7_WPSI_XI[_k]:g})")
for _k in KAPPAS:
    _inp(f"cr8_eps1_k{_k:g}", CR8_EPS1[_k], "1", LAB, _LAB3B + f" section 3 (CR8): tube energy per length of one quantum at kappa = {_k:g}, in Phi_0M^2/(mu_M0 lambda^2)")


# --------------------------------------------------------------------------------------------
# Owner options.  An option supplies input values (status ASM: a world choice) and the sheet's own
# pick for that option, so the solver can check the sheet's hand arithmetic.
# --------------------------------------------------------------------------------------------
def _o(name, value, unit, source):
    return Inp(name, value, unit, ASM, source)


@dataclass(frozen=True)
class Option:
    item: str
    key: str
    label: str
    overrides: Tuple[Inp, ...]
    sheet_picks: Tuple[Tuple[str, float], ...] = ()
    recommended: bool = False


OPTIONS: List[Option] = []          # every owner item is settled (O6 in run 7): no item keeps options
# dials each owner item changes (items with options only)
ITEM_DIALS: Dict[str, List[str]] = {}
ITEM_TITLE: Dict[str, str] = {}
# settled owner items: no options any more, the pick is an input
SETTLED = {"O1": "gem energy class: e_1 = 4e5 J/kg, r = 4, no cap on ore deposits (2026-12-02)",
           "O2": "slow bolts: option (a), no solver dial changes; A4p stays a recorded G6-knife reference (2026-12-02)",
           "O3": "body burst time: re-settled (reply 13 Q1, errata 6): a 30 kJ burst may take about 120 s at the fit person's 1.5 kW, so A3 [0.1667, 0.9992], pick 0.41 (2026-12-03; was 60 s and 0.45 on 2026-12-02)",
           "O4": "cracked store: option (d), no dial; a crack dumps the whole store energy as heat, A12 is deleted (2026-12-02)",
           "O5": "lightning pump: option (b) with neutral carriers, E_allow = 100 kJ, k_x g_M <= 1e-2, k_x free in its window, pick 1e-4 (2026-12-02)",
           "O6": "casting band 1 to 100 GHz, hum 100 Hz, light-like 0.999 c, so A4 [1e-7, 0.0447] pick 6.7e-5 (67 kHz), "
                 "A5 [2e11, 5.73e12] pick 1.1e12 Hz (2026-12-02)"}
# dials that are one-sided by decision, not by a missing number (A2: lower edges only, O1)
ONE_SIDED_BY_DECISION = {"A2e": "O1", "A2r": "O1"}
# the sheet's picks at its defaults (O1 to O6 settled); values as written in the sheet
SHEET_DEFAULT_PICKS = {"A2e": 4.0e5, "A2r": 4.0, "A3": 0.41, "A4": 6.7e-5, "A5": 1.1e12, "A7": 1.0e-4}


def option_overrides(item: str, key: str) -> Dict[str, Inp]:
    for o in OPTIONS:
        if o.item == item and o.key == key:
            return {i.name: i for i in o.overrides}
    raise KeyError((item, key))


def _merge(*items) -> Dict[str, Inp]:
    out: Dict[str, Inp] = {}
    for it in items:
        out.update(it)
    return out


@dataclass
class Dial:
    id: str
    symbol: str
    unit: str
    sheet_row: str
    log: bool = True


@dataclass
class Bound:
    id: str
    dial: str
    side: str                     # "lower" or "upper" (direction of the inequality on the dial)
    case: str                     # the cases and rules that force it
    kind: str                     # [use], [A2], [G4] as in the sheet, or "derived"
    ineq: str                     # the inequality in words and symbols
    source: str
    fn: Callable[["Ctx"], Optional[float]]
    open_q: Optional[str] = None  # the question that makes the bound OPEN while its inputs are missing
    sens: Optional[Callable[["Ctx"], Tuple[Tuple[str, ...], List[Tuple]]]] = None


DIALS: Dict[str, Dial] = {}
BOUNDS: List[Bound] = []


def _dial(*a, **k):
    d = Dial(*a, **k)
    DIALS[d.id] = d
    return d


def _bound(*a, **k):
    b = Bound(*a, **k)
    BOUNDS.append(b)
    return b


@dataclass
class Evaluated:
    bound: Bound
    value: Optional[float]
    inputs: Tuple[str, ...]
    status: str                   # SRC, LAB, ASM, U, or OPEN


class Ctx:
    """Evaluation context.  `overrides` replaces inputs (an owner option) or adds optional ones."""

    def __init__(self, overrides: Optional[Dict[str, Inp]] = None):
        self.ov: Dict[str, Inp] = dict(overrides or {})
        self._used: List[str] = []
        self._cache: Dict[Tuple[str, str], Tuple[Optional[float], Tuple[str, ...]]] = {}

    def inp(self, name: str) -> Inp:
        return self.ov[name] if name in self.ov else INPUTS[name]

    def v(self, name: str) -> float:
        self._used.append(name)
        return self.inp(name).value

    def opt(self, name: str) -> Optional[float]:
        """An input an owner option may supply; None when no option set it (the bound is then OPEN)."""
        if name in self.ov or name in INPUTS:
            return self.v(name)
        return None

    def lo(self, dial: str) -> Optional[float]:
        return self._side(dial, "lower")

    def hi(self, dial: str) -> Optional[float]:
        return self._side(dial, "upper")

    def _side(self, dial, side):
        key = (dial, side)
        if key not in self._cache:
            saved = self._used
            self._used = []
            evs = [e for e in self.evaluate_side(dial, side) if e.value is not None]
            self._used = saved
            if not evs:
                self._cache[key] = (None, ())
            else:
                best = (max if side == "lower" else min)(evs, key=lambda e: e.value)
                self._cache[key] = (best.value, best.inputs)
        val, inputs = self._cache[key]
        self._used.extend(inputs)             # the status of an edge travels with it
        return val

    def evaluate(self, b: Bound) -> Evaluated:
        saved = self._used
        self._used = []
        val = b.fn(self)
        used = tuple(dict.fromkeys(self._used))
        self._used = saved
        if val is None:
            return Evaluated(b, None, used, "OPEN")
        status = max((self.inp(n).status for n in used), key=lambda s: _RANK[s], default=SRC)
        return Evaluated(b, val, used, status)

    def evaluate_side(self, dial: str, side: str) -> List[Evaluated]:
        return [self.evaluate(b) for b in BOUNDS if b.dial == dial and b.side == side]


# --------------------------------------------------------------------------------------------
# Window
# --------------------------------------------------------------------------------------------
@dataclass
class Window:
    dial: str
    lo: Optional[float]
    hi: Optional[float]
    lo_id: Optional[str]
    hi_id: Optional[str]
    ratio: Optional[float]
    geomid: Optional[float]
    verdict: str
    evaluated: List[Evaluated] = field(default_factory=list)


def classify(lo, hi):
    """Verdict on a window.  EMPTY: hi < lo.  KNIFE: ratio below 2 (G6 fails).  NARROW: 2 to 10.
    OK: 10 or more.  ONE-SIDED: one bound missing.  UNBOUNDED: both missing."""
    if lo is None and hi is None:
        return "UNBOUNDED", None, None
    if lo is None or hi is None:
        return "ONE-SIDED", None, None
    if hi < lo:
        return "EMPTY", (hi / lo if lo > 0 else None), None
    ratio = hi / lo if lo > 0 else math.inf
    mid = math.sqrt(lo * hi) if lo > 0 and hi > 0 else None
    g6 = INPUTS["G6_factor"].value
    if ratio < g6:
        return "KNIFE", ratio, mid
    if ratio < 10.0:
        return "NARROW", ratio, mid
    return "OK", ratio, mid


def solve(dial: str, overrides: Optional[Dict[str, Inp]] = None, only_status: Optional[str] = None) -> Window:
    """Solve one dial.  only_status='SRC' keeps only fully sourced bounds (the strict window)."""
    ctx = Ctx(overrides)
    evs = ctx.evaluate_side(dial, "lower") + ctx.evaluate_side(dial, "upper")
    use = [e for e in evs if e.value is not None and (only_status is None or e.status == only_status)]
    lows = [e for e in use if e.bound.side == "lower"]
    highs = [e for e in use if e.bound.side == "upper"]
    lo_e = max(lows, key=lambda e: e.value) if lows else None
    hi_e = min(highs, key=lambda e: e.value) if highs else None
    lo = lo_e.value if lo_e else None
    hi = hi_e.value if hi_e else None
    verdict, ratio, mid = classify(lo, hi)
    return Window(dial, lo, hi, lo_e.bound.id if lo_e else None, hi_e.bound.id if hi_e else None,
                  ratio, mid, verdict, evs)


# --------------------------------------------------------------------------------------------
# Physics helpers (each is arithmetic on stated quantities)
# --------------------------------------------------------------------------------------------
def ring_inductance(R, a):
    """Self-inductance of a thin circular ring, L = mu0 R (ln(8R/a) - 2) (Landau and Lifshitz,
    Electrodynamics of Continuous Media, section 33)."""
    return MU0 * R * (math.log(8.0 * R / a) - 2.0)


def phi0_magic(g_M):
    """Magic flux quantum h/(2 q_M), q_M = g_M e: the SI-analogue unit of the sheet (OQ1)."""
    return PHI0 / g_M


def _kappa_key(kappa):
    """kappa must be one the box scanned: nothing is interpolated between the lab's points."""
    for k in KAPPAS:
        if abs(k - kappa) < 1e-9:
            return f"{k:g}"
    raise ValueError(f"kappa = {kappa} was not scanned by M-Lab 3b; scanned: {KAPPAS}")


def scenario(kappa, lambda_cells):
    """Overrides that set a kappa = lambda_L/xi and a screening length lambda_L = lambda_cells x dx.  Since run 11 the default adopts
    kappa = 2.0 and lambda_L = dx (inputs kappa_adopt, lambda_L_cells_adopt); a scenario is a what-if (status ASM), and the report
    shows the windows under each scanned kappa."""
    _kappa_key(kappa)
    return {"kappa_adopt": Inp("kappa_adopt", float(kappa), "1", ASM, f"scenario (what-if; run 11 adopts kappa = 2 by default): kappa = {kappa:g}"),
            "lambda_L_cells_adopt": Inp("lambda_L_cells_adopt", float(lambda_cells), "cells", ASM,
                                        f"scenario (what-if; lambda_L lower edge W10b OPEN): lambda_L = {lambda_cells:g} dx")}


def w_nat_kz(L_over_xi0, C, z, g):
    """CR12 (M-Lab 3b): sigma_W^2 = C L_ring/xi_hat, xi_hat = g xi_0; W_nat = z sigma_W, the 99.9% point of |W|."""
    return z * math.sqrt(C * L_over_xi0 / g)


def w_surgery_upper(E_src, Phi0M, L_ring, tension, L_rim):
    """Largest W with (W Phi_0M)^2/(2 L_ring) + W tension L_rim <= E_src (gate (iii) with K_rim = W tension, errata 3)."""
    qa = Phi0M ** 2 / (2.0 * L_ring)
    qb = tension * L_rim
    return (-qb + math.sqrt(qb * qb + 4.0 * qa * E_src)) / (2.0 * qa)


def store_target(B, T, Bc0, Tc):
    """IR5 target s_* = (1 - T/T_c)+^(1/2) tanh(B/B_c(T)), B_c(T) = B_c0 (1 - T/T_c)+ (sheet IR5).
    Signed in B (odd), |s_*| <= 1, linear in weak fields, zero at and above T_c."""
    u = 1.0 - T / Tc
    if u <= 0.0:
        return 0.0
    return math.sqrt(u) * math.tanh(B / (Bc0 * u))


def e_dm_per_kg(Ms, rho, Nd):
    """Local demagnetising energy per kg at s = 1: N_d mu0 M_s^2 / (2 rho) (sheet T5)."""
    return Nd * MU0 * Ms * Ms / (2.0 * rho)


def passive_cap(B, Ms, e1, rho, Nd):
    """Passive-write limit 2u = B m_1 n_c / (e_s rho), e_s = e_1 + e_dm: independent of T (notes 3)."""
    e_s = e1 + e_dm_per_kg(Ms, rho, Nd)
    return B * Ms / (e_s * rho)


def store_scan_max(B, Bc0, Tc, n=4000):
    """Largest |s_*| over temperature at field B (log grid in u = 1 - T/T_c from 1e-14 to 1)."""
    best, at = 0.0, 0.0
    for i in range(n + 1):
        u = 10.0 ** (-14.0 + 14.0 * i / n)
        s = store_target(B, Tc * (1.0 - u), Bc0, Tc)
        if s > best:
            best, at = s, u
    return best, at


def gate_open(T_ring, T_pair, ns_over_ns0, W, W_th, e_surg_paid, frac=0.5):
    """Doorway gate (sheet T7, D5, N26): all three, and no energy-density test.
    (i) T_ring < T_pair and n_s >= frac n_s0 all round; (ii) W >= W_th; (iii) E_surg paid."""
    return bool(T_ring < T_pair and ns_over_ns0 >= frac and W >= W_th and e_surg_paid)


def e_pair(W, L_ring, g_M=1.0):
    """E_pair = Phi_0M^2 W^2 / (2 L_ring): the WHOLE flux energy of the ring (sheet T7, errata 3); zero at W = 0, no mask."""
    return phi0_magic(g_M) ** 2 * W * W / (2.0 * L_ring)


def e_pair_drawable(W, W_th, L_ring, g_M=1.0):
    """What a debit can draw: E_pair(W) - E_pair(W_th); W_th is only the floor on drawable winding (errata 3)."""
    return e_pair(W, L_ring, g_M) - e_pair(W_th, L_ring, g_M)


def w_max(L_ring, j_c, A_wire, g_M=1.0):
    """B9: the wire stops carrying the flux at I = j_c A_wire, I = W Phi_0M/L_ring: W_max = floor(L_ring j_c A_wire / Phi_0M)."""
    return math.floor(L_ring * j_c * A_wire / phi0_magic(g_M))


def _delta_of_v(v):
    # delta = 1 - sqrt(1 - beta^2) = beta^2 / (1 + sqrt(1 - beta^2)), stable for beta ~ 1e-7.
    b2 = (v / C_LIGHT) ** 2
    return b2 / (1.0 + math.sqrt(1.0 - b2))


# --------------------------------------------------------------------------------------------
# Dials and bounds
# --------------------------------------------------------------------------------------------
# ---- A1 g_M ---------------------------------------------------------------------------------
_dial("A1", "g_M = q_M/e (alpha_M = alpha_EM g_M^2)", "1",
      "A1: ring-up 0.2-1 s [use]; leak [A2]; pump [G4]; pick none")


def _a1_leak_coeff(c):
    # speed leak k_x^2 g_M^4 / (16 pi^2) <= leak_max  =>  g_M <= K / sqrt(k_x), K = sqrt(4 pi sqrt(leak_max)) = 0.63
    return math.sqrt(4.0 * math.pi * math.sqrt(c.v("leak_max")))


def _a1_sens(c):
    K = _a1_leak_coeff(c)
    rows = []
    for label, k in (("k_x 3e-5", 3.0e-5), ("k_x pick (A7)", 1.0e-4),
                     ("k_x 3e-4", 3.0e-4), ("compass floor", 1.13e-6)):
        g_leak = K / math.sqrt(k)
        row = [label, f"{k:.3g}", f"{g_leak:.3g}"]
        for E in (1.0e3, 1.0e5, 1.0e7):
            row.append(f"{math.sqrt(E / INPUTS['E_G4_bolt'].value) / k:.3g}")
        rows.append(tuple(row))
    return ("k_x", "value", "g_M <= leak edge", "g_M <= pump edge, E_allow 1 kJ", "100 kJ (settled O5)", "10 MJ"), rows


_bound("A1.U1", "A1", "upper", "C189 scale, D6 (the light leak)", "[A2]",
       "k_x^2 g_M^4 / (16 pi^2) <= leak_max: g_M <= 0.63 / sqrt(k_x); read at the k_x pick (sheet A7 pick 1e-4: 63)",
       "sheet A1 (v1.5: 0.63/sqrt(k_x) at the k_x pick), T3; leak threshold ASSUMED (C189 scale)",
       lambda c: _a1_leak_coeff(c) / math.sqrt(c.v("k_x_pick")), sens=_a1_sens)
_bound("A1.U2", "A1", "upper", "C146, G4: no runaway in a lightning bolt (owner O5 settled)", "[G4]",
       "the pump k_x^2 g_M^2 E_bolt <= E_allow bounds the product eps_x = k_x g_M, so it reaches g_M only through "
       "the k_x pick: g_M <= sqrt(E_allow/E_bolt) / k_x, read at the k_x pick (table)",
       "sheet A1, A7; O5 settled",
       lambda c: math.sqrt(c.v("E_allow") / c.v("E_G4_bolt")) / c.v("k_x_pick"), sens=_a1_sens)
_bound("A1.L1", "A1", "lower", "C183, C169 (ring-up 0.2-1 s)", "[use]",
       "ring-up time = stored energy / source power in [0.2, 1] s; R_rad(g_M) needs p_ref and the casting band",
       "sheet A1, P2, IR7", lambda c: None,
       open_q="OQ15: the brain's source normalisation p_ref (Q2.1 gives the order only); the casting band is now "
              "the ASSUMED default of O6 but p_ref is still open.")

# ---- A2 e_1, r = e_cap/e_1: ONE-SIDED by owner decision O1 (run 4) ----------------------------
# Lower edges only.  The tonne-ore product edge e_1 r M_ore <= E_bolt is gone (O1): a crack releases at most
# the energy pumped in, and one bolt pumps at most 100 kJ (O5(b)).  C146 is met by "no runaway" and by the
# informational natural-accumulation check (natural_accumulation below), not by a window edge.
_dial("A2e", "e_1 (J/kg), store energy per kg at s = 1", "J/kg",
      "A2 one-sided: e_1 >= E_spark/m_gem [use]; no upper edge (O1); pick 4e5")
_dial("A2r", "r = e_cap / e_1 (cracking ratio)", "1", "A2 one-sided: r >= 2 [use, G6]; no upper edge (O1); pick 4")

_bound("A2e.L1", "A2e", "lower", "reply 11 section 2 (a spark costs kJ to 100 kJ)", "[use]",
       "a held gem of at most m_gem holds a 1 kJ spark at s = 1: e_1 >= E_spark_min / m_gem",
       "sheet A2 (e_1 >= 1e4 J/kg)", lambda c: c.v("E_spark_min") / c.v("m_gem"))


def _wood(c):
    # Thermally thick slab: t_ig = (pi/4) k rho c dT^2 / q^2  ->  q = dT sqrt(pi k rho c / (4 t)).
    t, krc, dT, A, f = (c.v("t_ignite"), c.v("k_rho_c_wood"), c.v("dT_ignite"),
                        c.v("A_contact"), c.v("f_transfer"))
    # run 8: q = q_cr + dT sqrt(pi k rho c / (4 t)); the surface-loss term q_cr is the critical flux below which no ignition occurs
    q = c.v("q_cr_wood") + dT * math.sqrt(math.pi * krc / (4.0 * t))
    E = q * A * t / f
    return E / c.v("m_gem")


_bound("A2e.L2", "A2e", "lower", "reply 11 section 2 (a contact gem lights wood within seconds)", "[use]",
       "heat delivered by contact in t_ignite at the ignition flux q = q_cr + dT sqrt(pi k rho c / (4 t)) (q_cr about 14 kW/m2, run 8): "
       "e_1 m_gem f_transfer >= q A t  (weaker than A2e.L1, shown so the case is not lost)",
       "thermal-slab ignition time (Carslaw and Jaeger; Babrauskas, Ignition Handbook), critical flux q_cr (Library 2026-12-02 (window inputs), "
       "Buschman 1961 and McAllister et al. 2010), wood properties k rho c and t_ignite (u)", _wood)
_bound("A2r.L1", "A2r", "lower", "G6, sheet T5 (e_cap >= e_1), IR6", "[use, G6]",
       "cracking is not a knife edge at full alignment: s_crack^2 = r >= G6 factor (2)",
       "G6; sheet T5", lambda c: c.v("G6_factor"))
# no IR5 bounds: IR5 v1.4 is signed and saturating, |s_*| <= 1 at every T (check_store_law), so the three
# bounds of run 1 that existed only because s_* was unbounded (A2e.U2, A2r.U2, A2r.L2) have no counterpart.

def a2_owner(overrides: Optional[Dict[str, Inp]] = None) -> dict:
    """The owner's O1 pick against the two lower edges (A2 has no upper edge).  Information about
    the gem at the pick: Q12 bursts held (E_burst = 30 kJ), energy at s = 1 and at the crack."""
    ctx = Ctx(overrides)
    e_lo, r_lo = ctx.lo("A2e"), ctx.lo("A2r")
    e1, r = ctx.v("e1_pick"), ctx.v("r_pick")
    mg, Eb = ctx.v("m_gem"), ctx.v("E_burst")
    e_cap = e1 * r
    return {"e_lo": e_lo, "r_lo": r_lo, "e1": e1, "r": r, "e_cap": e_cap,
            "margin_e": e1 / e_lo, "margin_r": r / r_lo,
            "inside": bool(e1 >= e_lo and r >= r_lo),
            "gem_full_J": e1 * mg, "gem_crack_J": e_cap * mg,
            "bursts_full": e1 * mg / Eb, "bursts_crack": e_cap * mg / Eb,
            "tnt_ratio": 4.6e6 / e1, "wood_ratio": 1.6e7 / e1}


YEAR_S = 365.25 * 86400.0
ORE_SIZES_KG = (1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1.0e3, 3.0e3, 1.0e4)


def retention_times_s() -> Tuple[float, float]:
    """Neel-Arrhenius retention tau = tau_0 exp(E_b/kT) at the 40 and 43 kT ends of C151 (sheet A9)."""
    t0 = INPUTS["tau0_s"].value
    return (t0 * math.exp(INPUTS["n_ret_lo"].value), t0 * math.exp(INPUTS["n_ret_hi"].value))


def natural_accumulation(sizes=ORE_SIZES_KG, rate_yr: Optional[float] = None) -> dict:
    """INFORMATION, not an edge (owner O1, reply 12).  A peak struck `strike_rate_yr` times a year, each strike
    pumping E_pump_O5b (O5(b), 100 kJ) into the struck deposit, with retention tau: the stored energy that can
    build up is at most E rate tau (a steady state of pump against leak; no decay would give more).  Against the
    crack energy e_cap M of a deposit of mass M.  `rate_yr` overrides the strike rate (run 8: 0.1, 1 and 5 a year; the
    result is an UPPER BOUND, see natural_gem_write_check).  A deposit can crack naturally only if e_cap M < E rate tau.
    The crossover mass M* = E rate tau / e_cap is the LARGEST deposit that can ever crack; smaller deposits crack
    sooner (time to crack t = -tau ln(1 - e_cap M / (E rate tau)), None if never)."""
    I = INPUTS
    E = I["E_pump_O5b"].value
    rate = (I["strike_rate_yr"].value if rate_yr is None else rate_yr) / YEAR_S
    e1, e_cap = I["e1_pick"].value, I["e1_pick"].value * I["r_pick"].value
    taus = retention_times_s()
    acc = tuple(E * rate * t for t in taus)
    rows = []
    for M in sizes:
        crack = e_cap * M
        tc = tuple((-t * math.log(1.0 - crack / a) / YEAR_S) if crack < a else None for t, a in zip(taus, acc))
        rows.append({"M": M, "crack_J": crack, "acc_lo": acc[0], "acc_hi": acc[1],
                     "ratio_lo": crack / acc[0], "ratio_hi": crack / acc[1],
                     "t_crack_yr": tc, "s_one_strike": math.sqrt(E / (M * e1))})
    return {"rate_yr": rate * YEAR_S, "rows": rows, "tau_yr": tuple(t / YEAR_S for t in taus), "acc_J": acc,
            "M_cross": tuple(a / e_cap for a in acc), "M_one_strike": E / e_cap, "e_cap": e_cap}


# ---- A3 eta_b -----------------------------------------------------------------------------
_dial("A3", "eta_b (field watts per fuel watt at sigma = 1)", "1",
      "A3: 30 kJ burst [use] (O3 re-settled) / no fireball from a body [A2]; owner pick 0.41", log=False)


def _burst_sens(c):
    rows = []
    for t in (10.0, 20.0, 30.0, 60.0, 120.0):
        row = [f"{t:g} s"]
        for P in (INPUTS["P_peak_min"].value, INPUTS["P_peak_fit"].value, INPUTS["P_peak_max"].value):
            eta = INPUTS["E_burst"].value / (P * t)
            row.append(f"{eta:.2f}" if eta <= 1 else f"{eta:.2f} (impossible, > 1)")
        rows.append(tuple(row))
    return ("burst length", "eta_min at 1 kW peak", "eta_min at 1.5 kW peak (fit)", "eta_min at 2.0 kW peak (trained)"), rows


_bound("A3.L1", "A3", "lower", "Q12, C26: the body alone delivers a thrown-rock burst", "[use]",
       "eta_b P_peak t_burst >= E_burst (30 kJ of field energy within the burst, t_burst = 120 s by O3 re-settled), P_peak the fit person's sustained 1.5 kW (the trained 2.0 kW is information, section 3): "
       "eta_b >= E_burst / (P_peak t_burst)",
       "docs/magic-design.md Q12 and 2.5; Library 2026-12-02 (window inputs), Spencer and Gastin 2001 Table 2 (31 W/kg over 49 s)",
       lambda c: c.v("E_burst") / (c.v("P_peak_fit") * c.v("t_burst")), sens=_burst_sens)
_bound("A3.U1", "A3", "upper", "C26, Q6: a body alone is not a fireball", "[A2]",
       "field energy a body delivers before its waste reaches the heat cap, eta/(1-eta) Q_body_max, stays below "
       "a fireball: eta <= E_fireball / (E_fireball + Q_body_max)",
       "case C26; docs/magic-design.md 2.5 (waste (1-eta) E/eta goes to the body); Q6; Library 2026-12-02 (window inputs), ACSM 2023 (core to 40 C, 0.7 MJ)",
       lambda c: c.v("E_fireball") / (c.v("E_fireball") + c.v("Q_body_max")))

# ---- A4 air cutoff -------------------------------------------------------------------------
_dial("A4", "x = omega_0,air / omega_bot (default air; omega_bot = band bottom)", "1",
      "A4: hum stays near field [use] / casting is light-like [use] (O6)")


def _llike_sens(c):
    rows = []
    for f in (0.5, 0.9, 0.99, 0.999):
        rows.append((f"{f:g} c", f"{math.sqrt(1 - f * f):.4g}"))
    return ("lowest group speed called 'light-like'", "x_max = omega_0 / omega_bot"), rows


_bound("A4.L1", "A4", "lower", "C188: a very low-frequency ward hum stays near field in default air", "[use]",
       "omega_hum <= omega_0: x >= f_hum / f_bot", "sheet A4 v1.5 (1e-7 at the settled O6); packets with omega <= omega_0 are evanescent",
       lambda c: c.v("f_hum") / c.v("f_band_bot"))
_bound("A4.U1", "A4", "upper", "C185, Q4.2: typical casting is light-like in air", "[use]",
       "v_g = c sqrt(1 - x^2) >= beta_ll c at the band bottom: x <= sqrt(1 - beta_ll^2)",
       "sheet A4 v1.5 (0.14 at 0.99 c); sheet section 2 dispersion", lambda c: math.sqrt(1.0 - c.v("beta_ll") ** 2),
       sens=_llike_sens)

_dial("A4p", "delta = 1 - omega_0/omega of a slow-air pack pulse (O2 knife check, not a sheet dial)", "1",
      "O2 (settled (a), retired): the cutoff route to crawling bolts; the sheet calls it a G6 knife; kept as a reference")
_bound("A4p.U1", "A4p", "upper", "C187 (tens of m/s), N27", "[use]",
       "v_g = c sqrt(delta (2 - delta)) <= v_pack_hi: delta <= delta(v_pack_hi) (a larger delta is faster)",
       "sheet section 2 pulse kinematics (n = 1 in air)", lambda c: _delta_of_v(c.v("v_pack_hi")))
_bound("A4p.L1", "A4p", "lower", "C187 (visible, dodgeable but not frozen)", "[use]",
       "v_g >= v_pack_lo: delta >= delta(v_pack_lo)",
       "sheet section 2 pulse kinematics", lambda c: _delta_of_v(c.v("v_pack_lo")))

# ---- A5 f_max -----------------------------------------------------------------------------
_dial("A5", "f_max (Hz), bandwidth of the low-pass on sources", "Hz",
      "A5: brain and casting band pass [use] (O6) / thermal band filtered [A2]")
_bound("A5.L1", "A5", "lower", "Q2.4, B3: the brain's 1 and 30 Hz patterns couple", "[use]",
       "f_max >= 30 Hz", "sheet A5, Q2.4", lambda c: c.v("f_brain_30"))
_bound("A5.L2", "A5", "lower", "Nunez: the brain's 100 Hz band couples", "[use]",
       "f_max >= 100 Hz (u)", "sheet A5 (100 Hz (u, Nunez))", lambda c: c.v("f_brain_100"))
_bound("A5.L3", "A5", "lower", "MS4: engraved-coil and gem-cavity bands pass", "[use]",
       "f_max >= G6 factor x casting band top (the margin 2 is inside the edge, as the sheet writes it)",
       "sheet A5 (2e9 Hz); O6", lambda c: c.v("G6_factor") * c.v("f_band_top"))
_bound("A5.U1", "A5", "upper", "C166, N20, A2: the coldest ordinary environment's thermal band is filtered", "[A2]",
       "f_max <= k_B T_cold / h", "Planck relation (CODATA); sheet A5 (5.7e12 Hz); T_cold (u)",
       lambda c: K_B * c.v("T_cold_env") / H_PLANCK)

# ---- A6 doorway threshold --------------------------------------------------------------------
_dial("A6", "W_th (flux quanta of a doorway ring)", "1",
      "A6: gate (ii) W >= W_th; lower [A2, G4] above W_nat, upper [use] a human ring")


def _w_bolt_ref(c):
    """Run 1's W_bolt, now a reference row only: the flux count a bolt's field gives a 10 cm ring."""
    g, k = c.v("g_M_ref"), c.v("k_x_pick")
    R, I = c.v("R_ring"), c.v("I_bolt")
    B = MU0 * I / (2.0 * math.pi * R)
    return k * g * B * math.pi * R * R / phi0_magic(g)


def _w_nat_sens(c):
    rows = []
    g = c.v("g_M_ref")
    R, I = c.v("R_ring"), c.v("I_bolt")
    B = MU0 * I / (2.0 * math.pi * R)
    for label, k in (("k_x 3e-5", 3.0e-5), ("k_x pick (A7)", 1.0e-4), ("k_x 3e-4", 3.0e-4)):
        rows.append((label, f"{k:.3g}", f"{k * g * B * math.pi * R * R / phi0_magic(g):.3g}"))
    return ("k_x", "value", "flux count of a 30 kA bolt through a 10 cm ring (reference only, not an edge)"), rows


def _w_nat(c):
    """CR12 (LAB): W_th > W_nat = z sqrt(C (L_ring/xi_0)/g), xi_0 = lambda_L/kappa.  OPEN until kappa and lambda_L are adopted."""
    kappa, lam = c.opt("kappa_adopt"), c.opt("lambda_L_cells_adopt")
    if kappa is None or lam is None:
        return None
    _kappa_key(kappa)
    xi0 = lam * c.v("dx") / kappa
    return w_nat_kz(2.0 * math.pi * c.v("R_ring") / xi0, c.v("cr12_C"), c.v("cr12_z"), c.v("cr12_g_min"))


_bound("A6.L1", "A6", "lower", "G4, C177: a bolt, lava or crust opens nothing (organisation gate)", "[A2, G4]",
       "W_th > W_nat, the natural winding of an unorganised condensate ring (CR12): W_nat = 3.3 sqrt(C (L_ring/xi_0)/g), "
       "C = 0.1096 and g = xi_hat/xi_0 = 10.4 (LAB, M-Lab 3b), L_ring = 2 pi R_ring, xi_0 = lambda_L/kappa; the trapped ambient flux is not in it",
       "sheet A6, T7, notes 4 (doorway gate); OQ33; 3b_report.md section 4", _w_nat,
       open_q="OQ33 / CR12 (run 11): kappa = 2.0 is adopted (reply 15) and the edge is written at lambda_L = dx, the sheet's upper edge: W_nat = 3.3 sqrt(C (L_ring/xi_0)/g), xi_0 = lambda_L/kappa.  "
              "What is still open: the lower edge of lambda_L (W10b), so W_nat at a finer lambda_L is a what-if (it grows as sqrt(kappa/lambda_L), section 10.2); R_ring is U.  "
              "The trapped ambient flux (the other part of W_nat, B7 and T3) is not computed by the box and not here (finding F11).  "
              "The flux a bolt gives a ring (table) is a reference, not an edge: a bolt cannot make the condensate, gate (i).", sens=_w_nat_sens)


def _w_human(c):
    g, R, a = c.v("g_M_ref"), c.v("R_ring"), c.v("a_wire")
    L = ring_inductance(R, a)
    return math.sqrt(2.0 * L * c.v("E_spark_min")) / phi0_magic(g)


_bound("A6.U1", "A6", "upper", "C175, C176, C177: a human-built ring opens a pair", "[use]",
       "W_th <= W_human = sqrt(2 L_ring E_src) / Phi_0M with E_src = 1 kJ (the smallest usable store, all of it "
       "in ring flux)", "sheet A6 (1.3e13); ring energy Phi^2/(2 L); inductance (Landau and Lifshitz)", _w_human)
def _w_surg(c):
    """CR8 (LAB): (W Phi_0M)^2/(2 L_ring) + W t L_rim <= E_src, t = eps_1(kappa) Phi_0M^2/(mu_M0 lambda_L^2), L_rim = 2 pi R_ring."""
    kappa, lam = c.opt("kappa_adopt"), c.opt("lambda_L_cells_adopt")
    if kappa is None or lam is None:
        return None
    eps1 = c.v(f"cr8_eps1_k{_kappa_key(kappa)}")
    R, a = c.v("R_ring"), c.v("a_wire")
    Phi = phi0_magic(c.v("g_M_ref"))
    lam_m = lam * c.v("dx")
    return w_surgery_upper(c.v("E_spark_min"), Phi, ring_inductance(R, a), eps1 * Phi ** 2 / (MU0 * lam_m ** 2), 2.0 * math.pi * R)


_bound("A6.U2", "A6", "upper", "sheet T7 gate (iii): E_surg paid (not listed in the sheet's A6 row)", "[use]",
       "the builder's budget covers the ring at threshold plus the surgery: (W_th Phi_0M)^2/(2 L_ring) + "
       "K_rim L_rim <= E_src, K_rim = W_th x tube tension (CR8), tension = eps_1(kappa) Phi_0M^2/(mu_M0 lambda_L^2) (LAB, M-Lab 3b), L_rim = 2 pi R_ring",
       "sheet T7, CR8; 3b_report.md section 3", _w_surg,
       open_q="CR8 (run 11): written at kappa = 2.0 and lambda_L = dx (the tube tension per quantum is a function of both).  Gate (iii) makes this a second upper edge on W_th, below A6.U1 by the surgery cost; "
              "the sheet's A6 row lists only A6.U1.  Section 10 gives it under each scanned kappa: it does not bind unless lambda_L is far below dx.")
_bound("A6.U3", "A6", "upper", "sheet T7: charging past I_c = j_c A_wire is heat (not listed in the A6 row)", "[use]",
       "a drawable E_pair above the threshold needs W_max = floor(L_ring j_c A_wire / Phi_0M) > W_th (errata 3)",
       "sheet T7, B9 (j_c (u), no value)", lambda c: None,
       open_q="B9: j_c and the wire section are not given numbers; W_max is unknown, so this upper edge cannot be "
              "written.")

# ---- A7 k_x -------------------------------------------------------------------------------
_dial("A7", "k_x (eps_x = k_x g_M)", "1",
      "A7: compass twitches [use] / pump [G4] (O5) / leak [A2]")


def _a7_l1(c):
    dB = c.v("H_horiz_max") * math.tan(c.v("theta_compass"))      # run 8: horizontal field, not the 65 microtesla total
    B_M = math.sqrt(2.0 * MU0 * c.v("E_spark_max") / c.v("V_cast"))
    return dB / (c.v("g_M_ref") * B_M)


def _a7_u1(c):
    return math.sqrt(c.v("E_allow") / c.v("E_G4_bolt")) / c.v("g_M_ref")


def _a7_sens(c):
    rows = []
    for E, lab in ((1.0e3, "1 kJ (not chosen)"), (1.0e5, "100 kJ (settled O5)"), (1.0e7, "10 MJ (not chosen)")):
        eps = math.sqrt(E / INPUTS["E_G4_bolt"].value)
        rows.append((lab, f"{eps:.3g}"))
    return ("E_allow", "k_x g_M <= sqrt(E_allow / 1 GJ)"), rows


_bound("A7.L1", "A7", "lower", "C110, C183: a compass twitches near strong casting", "[use]",
       "eps_x B_M >= B_ext_max tan(theta): k_x >= B_ext_max tan(theta) / (g_M B_M), "
       "B_M = sqrt(2 mu0 E_cast / V), E_cast = 100 kJ (the top of the spark range)",
       "sheet A7 (1.1e-6), T3, B7; reply 11 spark range; field energy density B^2/(2 mu0)", _a7_l1)
_bound("A7.U1", "A7", "upper", "C146, G4: no runaway in a lightning bolt (owner O5 settled)", "[G4]",
       "the pump k_x^2 g_M^2 E_bolt <= E_allow: k_x <= sqrt(E_allow / E_bolt) / g_M",
       "sheet A7, O5 settled (neutral carriers: the R6.1 pin does not apply)", _a7_u1,
       sens=_a7_sens)
_bound("A7.U2", "A7", "upper", "C189 scale: the light leak stays below 1e-3", "[A2]",
       "k_x^2 g_M^4 / (16 pi^2) <= leak_max: k_x <= 4 pi sqrt(leak_max) / g_M^2",
       "sheet A7 (0.40), A1; leak threshold ASSUMED",
       lambda c: 4.0 * math.pi * math.sqrt(c.v("leak_max")) / c.v("g_M_ref") ** 2)

# ---- A8 g_chi, g_Q -------------------------------------------------------------------------
_dial("A8", "g_chi (J s), g_Q (J/m^3)", "J s",
      "A8: lodestone and meditator above hiss [use] / sleeping bear faint [A2]; pick none")
_bound("A8.L1", "A8", "lower", "C161, C166 (a meditating person couples)", "[use]",
       "g_chi tau_w h_s of a living body >= the hiss floor, h_s = P_s Gamma_e", "sheet T6, A8", lambda c: None,
       open_q="W8: tau_w (the chiral twist of the ambient order), the normalisation of S_ij and the source "
              "normalisation p_ref are not decided (OQ9, OQ15).  The lodestone case enters through T3 as bound "
              "currents (OQ8), not through g_chi.")
_bound("A8.U1", "A8", "upper", "C174, D4 note 3 (sleeping bear a faint background)", "[A2]",
       "g_chi tau_w h_s of a sleeping animal << a working one", "sheet T6, A8", lambda c: None,
       open_q="W8: same missing inputs as A8.L1.")

# ---- A9 K p -------------------------------------------------------------------------------
_dial("A9", "K p (J), chiral stiffness times pitch", "J",
      "A9: retention over 40-43 kT (C151) [use]; lamp leaves no scar (C152); upper OPEN (OQ34)")


def _kp_sens(c):
    rows = []
    kT = K_B * INPUTS["T_room"].value
    for cr in (0.1, 1.0, 10.0):
        rows.append((f"{cr:g}", f"{INPUTS['n_ret_lo'].value * kT / cr:.3g} J",
                     f"{INPUTS['n_ret_hi'].value * kT / cr:.3g} J"))
    return ("barrier over K p (Bucket C, CR1/CR2)", "K p for 40 kT at 300 K", "K p for 43 kT"), rows


_bound("A9.L1", "A9", "lower", "C151 (retention), CR1, CR2", "[use]",
       "retention barrier = c_ret K p >= 40-43 k_B T: K p >= 40 k_B T / c_ret, c_ret from M-Lab 3a",
       "sheet A9", lambda c: None,
       open_q="W9: c_ret is a Bucket C ratio that M-Lab 3a has not exported.  The formula is written; the number "
              "waits for the lab.", sens=_kp_sens)
_bound("A9.L2", "A9", "lower", "C152 (a lamp leaves no scar), CR4", "[use]",
       "the lamp's pulse energy stays below the nucleation threshold C4 K q0^2 times the pulse volume",
       "sheet A9, CR4", lambda c: None,
       open_q="W9: waits for CR4 from M-Lab 3a, and for the lamp's pulse energy and volume.")
_bound("A9.U1", "A9", "upper", "no case bounds K p from above", "[A2]",
       "no inequality: 'knots cm to m' bounds the pitch p, not K p", "sheet A9 (OQ34)", lambda c: None,
       open_q="OQ34: which case says K p is too stiff?  None is carded.")

# ---- A10 T_pair, lambda_L -----------------------------------------------------------------
_dial("A10T", "T_pair (K), condensate pairing temperature", "K",
      "A10: ordinary rooms, ocean and crust inert [A2] / dead zones form where wanted [use]", log=False)
_bound("A10T.U1", "A10T", "upper", "A2, C46, C177: ordinary environments hold no condensate; gate (i) closed", "[A2]",
       "T_pair < T_cold_env (no condensate in the coldest ordinary environment)",
       "sheet A10 (T_cold (u)); sheet T7 gate (i)", lambda c: c.v("T_cold_env"))
_bound("A10T.L1", "A10T", "lower", "R0 T10: dead zones form where wanted", "[use]",
       "T_pair at least the temperature a builder can hold a region at, or the condensate forms by density and "
       "twist (a(T, rho, tau_w)) and not by cold", "sheet T2, A10", lambda c: None,
       open_q="W10: the means of forming a dead zone is not decided, so the lower edge of T_pair cannot be written.")

_dial("A10L", "lambda_L (m), London screening length", "m",
      "A10: borders sharp within a cell [A2, ASM]; lower OPEN (W10b); the border's measured width needs kappa (CR7, F-D3)")
_bound("A10L.U1", "A10L", "upper", "R0 T10: borders sharp at 5 cm", "[A2]",
       "lambda_L <= dx (the border sits within one cell)", "sheet A10, Grid",
       lambda c: c.v("lambda_cells_max") * c.v("dx"))
def _a10_border(c):
    """CR7 (LAB): the step border is max(w_psi, lambda_B) = f(kappa) lambda_L wide; it sits within lambda_cells_max cells iff lambda_L <= lambda_cells_max dx/f."""
    kappa = c.opt("kappa_adopt")
    if kappa is None:
        return None
    return c.v("lambda_cells_max") * c.v("dx") / c.v(f"cr7_border_k{_kappa_key(kappa)}")


_bound("A10L.U2", "A10L", "upper", "R0 T10: borders sharp at 5 cm, with the border's measured width", "[A2]",
       "f(kappa) lambda_L <= dx, f = max(w_psi, lambda_B)/lambda (CR7, LAB, M-Lab 3b): the border is f lambda_L wide, not lambda_L (A10L.U1 reads f = 1)",
       "sheet A10, Grid; 3b_report.md section 2", _a10_border,
       open_q="CR7 (run 11): f(kappa) = 1.0005 at the adopted kappa = 2.0, so the edge is 0.04998 m, within 0.05% of the sheet's A10L.U1 (the f = 1 reading).  The lower edge W10b stays open.")
_bound("A10L.L1", "A10L", "lower", "R0 T10: the quasi-static solve resolves the screening", "[use]",
       "lambda_L >= a resolved fraction of dx", "sheet A10", lambda c: None,
       open_q="W10b: no decision says how many cells per screening length the solve needs.")

# ---- A11 slow rates -----------------------------------------------------------------------
_dial("A11", "tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n", "s",
      "A11: tau >= 1 s (the ASSUMED 40-tick cadence); upper OPEN (W11)")
_bound("A11.L1", "A11", "lower", "sheet section 8: the slow sector steps once per 40 ticks", "[use]",
       "tau_relax >= 40 dt = 1 s", "sheet A11 (ASM: the ASSUMED cadence)",
       lambda c: c.v("m5_ticks") * c.v("dt"))
_bound("A11.L0", "A11", "lower", "a relaxation faster than one tick is not resolved", "derived",
       "tau_relax >= dt (weaker than A11.L1; kept from run 1)", "run 1 / grid", lambda c: c.v("dt"))
_bound("A11.U1", "A11", "upper", "any case that needs a fast border to settle", "[use]",
       "tau_relax <= the settling time a case demands", "sheet A11", lambda c: None,
       open_q="W11: no case gives a settling time for borders, tangles or conduction.")

# --------------------------------------------------------------------------------------------
# Derived checks and findings (each is arithmetic on the inputs above)
# --------------------------------------------------------------------------------------------
def check_body_numbers():
    """The sheet's own body arithmetic: 1 MJ warms 70 kg about 4 K; eta 0.6 gives 1.8 MJ."""
    dT = 1.0e6 / (INPUTS["m_body"].value * INPUTS["c_body"].value)
    Q = INPUTS["Q_body_max"].value
    return {"dT_1MJ": dT, "field_at_eta_0.6": 0.6 / 0.4 * Q, "field_at_eta_0.45": 0.45 / 0.55 * Q,
            "heat_to_40C": INPUTS["m_body"].value * INPUTS["c_body"].value * 3.0,
            "eta_max": INPUTS["E_fireball"].value / (INPUTS["E_fireball"].value + Q),
            "eta_max_hard": INPUTS["E_fireball"].value / (INPUTS["E_fireball"].value + INPUTS["Q_body_hard"].value)}


def a3_p_peak_table() -> List[dict]:
    """O3 RE-SETTLED (reply 13 Q1).  t_burst = 120 s and the fit person's 1.5 kW is the reference; the trained 2.0 kW row is information.
    The pick is the sheet's 0.41 (margins over both edges)."""
    I = INPUTS
    hi = I["E_fireball"].value / (I["E_fireball"].value + I["Q_body_max"].value)
    hi_hard = I["E_fireball"].value / (I["E_fireball"].value + I["Q_body_hard"].value)
    pick = SHEET_DEFAULT_PICKS["A3"]
    rows = []
    for label, key in (("1.5 kW (fit, reference)", "P_peak_fit"), ("2.0 kW (trained, information)", "P_peak_max")):
        P = I[key].value
        lo = I["E_burst"].value / (P * I["t_burst"].value)
        rows.append({"label": label, "P": P, "lo": lo, "hi": hi, "hi_hard": hi_hard, "ratio": hi / lo, "geomid": math.sqrt(lo * hi),
                     "margin_lo": pick / lo, "margin_hi": hi / pick})
    return rows


STRIKE_RATES_YR = (0.1, 1.0, 5.0)


def natural_gem_write_check() -> dict:
    """Why the natural-accumulation table is an UPPER bound (run 8, Library 2026-12-02 (window inputs)): the table credits each
    strike with the full E_pump_O5b = 100 kJ, but a bolt cannot passively write a gem-class store.  The bolt's magic field is
    about eps_x = k_x g_M times its ordinary field; at 1 cm from a 30 kA channel that is 0.6 T x eps_x, against B_c0 of the
    gem class (2 e_1 rho / M_s = 4,800 T)."""
    I = INPUTS
    B_chan = MU0 * I["I_bolt"].value / (2.0 * math.pi * 0.01)
    eps = I["k_x_pick"].value * I["g_M_ref"].value
    Bc0g = 2.0 * I["e1_pick"].value * I["rho_gem"].value / I["Ms_gem"].value
    return {"B_channel_1cm": B_chan, "eps_x": eps, "B_magic_1cm": eps * B_chan, "Bc0_gem": Bc0g,
            "ratio": Bc0g / (eps * B_chan)}


ORE_REF_KG = 1.0e3     # one tonne of gem-class ore, only the reference row of check_store_law


def check_store_law():
    """Sheet IR5 v1.4 and T5: signed, saturating, amplitude near T_c.  Numbers for magnetite (Bucket B) and
    the gem class at the A2 pick, at the planetary and the regional field.  Replaces run 1's F1."""
    I = INPUTS
    Tc, Bc0m = I["Tc_magnetite"].value, I["Bc0_magnetite"].value
    e1g = I["e1_pick"].value
    Bc0g = 2.0 * e1g * I["rho_gem"].value / I["Ms_gem"].value
    mats = {
        "magnetite": dict(e1=I["e1_magnetite"].value, Ms=I["Ms_magnetite"].value, rho=I["rho_magnetite"].value, Bc0=Bc0m),
        "gem class (A2 pick)": dict(e1=e1g, Ms=I["Ms_gem"].value, rho=I["rho_gem"].value, Bc0=Bc0g),
    }
    Nd = I["N_demag"].value
    rows = []
    for name, m in mats.items():
        for lab, B in (("65 microtesla", I["B_ext_max"].value), ("0.35 T regional", I["B_regional"].value)):
            s0 = store_target(B, 0.0, m["Bc0"], Tc)
            smax, at_u = store_scan_max(B, m["Bc0"], Tc)
            cap = passive_cap(B, m["Ms"], m["e1"], m["rho"], Nd)
            s_eff = min(smax, cap)
            rows.append({"material": name, "field": lab, "B": B, "Bc0": m["Bc0"], "e1": m["e1"], "s_T0": s0,
                         "s_max_T": smax, "u_at_max": at_u, "cap": cap, "s_eff": s_eff,
                         "J_per_kg": m["e1"] * s_eff ** 2})
    odd = store_target(-3e-3, 500.0, Bc0m, Tc) + store_target(3e-3, 500.0, Bc0m, Tc)
    worst = max(abs(store_target(B, Tc * (1 - u), Bc0m, Tc))
                for B in (1e-6, 1e-3, 1e-1, 1.0, 1e3) for u in (1e-9, 1e-6, 1e-3, 0.1, 0.5, 1.0))
    lava_unlimited = I["e1_magnetite"].value * I["M_lava_mag"].value          # s = 1 on the whole flow
    lava_limited = next(r["J_per_kg"] for r in rows if r["material"] == "magnetite"
                        and r["field"].startswith("65")) * I["M_lava_mag"].value
    ore_gem = max(r["J_per_kg"] for r in rows if r["material"].startswith("gem")) * ORE_REF_KG
    return {"rows": rows, "odd_residual": odd, "worst_abs_s": worst, "lava_s1_J": lava_unlimited,
            "lava_limited_J": lava_limited, "ore_gem_J": ore_gem, "Bc0_gem": Bc0g,
            "e_dm_magnetite": e_dm_per_kg(I["Ms_magnetite"].value, I["rho_magnetite"].value, Nd),
            "e_dm_gem": e_dm_per_kg(I["Ms_gem"].value, I["rho_gem"].value, Nd)}


def check_lava() -> dict:
    """F7 (run 8).  Lava safety rests on the STORE LAW, not on flow size.  A passively written store never exceeds |s| = 1,
    below the crack point s = sqrt(r) = 2, and releases only by slow leak (retention 40 to 43 kT), so no flow can crack or run
    away.  But a large flow cooling in the strong regional field (0.35 T) becomes a saturated, low-density natural store: the
    energy at s = 1 is e_1 M, 0.7 to 200 GJ over typical eruptions (up to 200 bolts).  A world feature, not a hazard."""
    I = INPUTS
    e1 = I["e1_magnetite"].value
    Tc_lo, Tc_hi = I["Tc_titanomagnetite_lo"].value, I["Tc_titanomagnetite_hi"].value
    Bc0 = I["Bc0_magnetite"].value
    worst = 0.0
    for Tc in (Tc_lo, Tc_hi, I["Tc_magnetite"].value):
        for B in (I["B_ext_min"].value, I["B_ext_max"].value, I["B_regional"].value, 1.0):
            worst = max(worst, store_scan_max(B, Bc0, Tc, n=800)[0])
    s_reg = store_scan_max(I["B_regional"].value, Bc0, I["Tc_magnetite"].value)[0]
    masses = (I["M_lava_mag"].value, I["M_lava_typ_lo"].value, I["M_lava_typ_hi"].value)
    return {"s_max_any": worst, "s_regional_magnetite": s_reg, "s_crack": math.sqrt(I["r_pick"].value),
            "masses_kg": masses, "E_s1_J": tuple(e1 * m for m in masses),
            "bolts": tuple(e1 * m / I["E_G4_bolt"].value for m in masses),
            "leak_years": tuple(t / YEAR_S for t in retention_times_s())}


G4_ENVIRONMENTS = (("lightning channel", "T_lightning"), ("magma and lava", "T_magma"),
                   ("deep crust and cold ocean", "T_crust"), ("sun's core", "T_sun_core"))


def check_gate():
    """Gate (i) of the doorway across the G4 environments at T_pair at its upper edge (T_pair < T_cold_env).
    The planet's core temperature has no sheet value (u), so it is not tabulated."""
    T_pair = solve("A10T").hi
    rows = []
    for name, key in G4_ENVIRONMENTS:
        T = INPUTS[key].value
        # even a perfectly wound ring (ns at n_s0, W at W_th, surgery paid) fails on gate (i)
        opens = gate_open(T, T_pair, 1.0, 1, 1, True)
        rows.append((name, T, opens))
    return {"T_pair": T_pair, "rows": rows}


def check_a6_numbers():
    """Ring numbers at the reference g_M; the old raw-flux critical field (run 1's F4) as a reference."""
    g = INPUTS["g_M_ref"].value
    R, a = INPUTS["R_ring"].value, INPUTS["a_wire"].value
    L = ring_inductance(R, a)
    Phi_max = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value)
    scan = []
    k = INPUTS["k_x_pick"].value
    for gg in (0.1, 1.0, 10.0):
        wb = k * gg * gg * (MU0 * INPUTS["I_bolt"].value / (2 * math.pi * R)) * math.pi * R * R / PHI0
        wh = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value) * gg / PHI0
        scan.append((gg, wb, wh, wh / wb))
    W_h = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value) / PHI0
    quantum = PHI0 ** 2 * W_h / L
    return {"L": L, "Phi_max": Phi_max, "scan": scan, "W_human": W_h, "quantum_J": quantum,
            "B_flux_gate_only": Phi_max / (k * g * math.pi * R * R)}


def check_a4_tuning():
    """O2 knife check.  The cutoff route to crawling bolts needs delta in [delta(v_lo), delta(v_hi)]."""
    lo = _delta_of_v(INPUTS["v_pack_lo"].value)
    hi = _delta_of_v(INPUTS["v_pack_hi"].value)
    width = hi - lo
    back_lo = C_LIGHT * math.sqrt(lo * (2.0 - lo))
    back_hi = C_LIGHT * math.sqrt(hi * (2.0 - hi))
    ulp = 2.0 ** -53
    rows = []
    for f in (1.0e3, 1.0e6, 1.0e9):
        rows.append((f, 1.0 / (width * 2.0 * math.pi * f)))
    return {"delta_lo": lo, "delta_hi": hi, "width": width, "ulps": width / ulp, "back_hi": back_hi,
            "back_lo": back_lo, "delta_ratio": hi / lo, "pulse_s": rows}


def check_a4_band_edges():
    """Cross-check of the v1.5 A4 dial in absolute omega_0: window [f_hum, f_band_bot sqrt(1 - beta^2)] (Hz).
    The sheet reads the band bottom (run 2 F3), so this is the dial window times f_band_bot.  One row: O6 is settled."""
    c = Ctx()
    lo = c.v("f_hum")
    hi = c.v("f_band_bot") * math.sqrt(1.0 - c.v("beta_ll") ** 2)
    v, r, m = classify(lo, hi)
    w_sheet = solve("A4")
    return [{"key": "settled", "lo_Hz": lo, "hi_Hz": hi, "ratio": r, "verdict": v, "mid_Hz": m,
             "sheet_ratio": w_sheet.ratio, "x_mid": w_sheet.geomid}]


def check_other():
    """Side checks quoted in the report."""
    n_max = C_LIGHT / 1.0e4        # N28 style ceiling n <= c/v_e with v_e = 1e4 m/s (u): dropped by the sheet, shown as a check
    n_ticks = INPUTS["m5_ticks"].value * INPUTS["dt"].value
    return {"n_max": n_max, "cadence_s": n_ticks,
            "explicit_c_limit": INPUTS["dx"].value / (math.sqrt(3.0) * INPUTS["dt"].value)}


# --------------------------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------------------------
def _fmt(x, unit=""):
    if x is None:
        return "none"
    if x == 0:
        return "0"
    if abs(x) >= 1e5 or abs(x) < 1e-3:
        return f"{x:.3g}"
    return f"{x:.4g}"


def _row(cells):
    return "| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |"


def _table(header, rows):
    return "\n".join([_row(header), _row(["---"] * len(header))] + [_row(r) for r in rows])


def _margins(w: Window, pick: Optional[float]):
    if pick is None or w.lo is None:
        return "-"
    if w.hi is None:
        return f"{pick / w.lo:.3g} / no upper edge"
    return f"{pick / w.lo:.3g} / {w.hi / pick:.3g}"


# A4p is not a sheet dial: its "OK" (a factor of 98 in delta) must not be read as a usable window (finding F9).
VERDICT_NOTE = {"A4p": "route is a G6 knife in spectral width (F9); retired by O2"}


def _verdict(d: str, w: Window) -> str:
    return w.verdict + (f" ({VERDICT_NOTE[d]})" if d in VERDICT_NOTE else "")


def solver_pick(d: str, ov: Optional[Dict[str, Inp]], w: Window) -> Optional[float]:
    """The solver's pick: the geometric middle of the window.  A2 is one-sided by owner decision (O1): its
    pick is the owner's, an input, not a middle."""
    if d in ONE_SIDED_BY_DECISION:
        return Ctx(ov).v({"A2e": "e1_pick", "A2r": "r_pick"}[d])
    return w.geomid


def lab_summary() -> dict:
    """Run 10: the range of the scenario windows over the scanned kappa at lambda_L = dx (the A10 upper edge)."""
    wn, pk, a10 = [], [], []
    for k in KAPPAS:
        ov = scenario(k, 1.0)
        w6 = solve("A6", ov)
        wn.append(w6.lo)
        pk.append(solver_pick("A6", ov, w6))
        a10.append(solve("A10L", ov).hi)
    return {"wnat_min": min(wn), "wnat_max": max(wn), "pick_min": min(pk), "pick_max": max(pk), "a10_min": min(a10), "a10_max": max(a10)}


def check_kappa_window() -> dict:
    """Run 11: the owner's kappa (kappa_adopt) against the window [1/sqrt 2, 5.0] of sheet A13: inside, with its margins."""
    k, lo, hi = INPUTS["kappa_adopt"].value, INPUTS["kappa_II_lo"].value, INPUTS["kappa_hi"].value
    return {"kappa": k, "lo": lo, "hi": hi, "inside": lo < k < hi, "margin_lo": k / lo, "margin_hi": hi / k, "geomid": math.sqrt(lo * hi)}


def build_report() -> str:
    default = {d: solve(d) for d in DIALS}
    strict = {d: solve(d, only_status=SRC) for d in DIALS}
    L: List[str] = []
    a = L.append
    j = a2_owner()
    sl = check_store_law()
    gate = check_gate()
    a6 = check_a6_numbers()
    a4t = check_a4_tuning()
    a4b = check_a4_band_edges()
    bn = check_body_numbers()
    oth = check_other()
    nat = natural_accumulation()
    nats = {r: natural_accumulation(rate_yr=r) for r in STRIKE_RATES_YR}
    a3t = a3_p_peak_table()
    gw = natural_gem_write_check()
    lv = check_lava()
    s10 = lab_summary()
    kw = check_kappa_window()

    a("# M-Lab 1 report: Bucket A windows (Level 1 target sheet v1.5.3, run 11)")
    a("")
    a("Produced by `lab/magicL/l1_windows.py` (tests: `test_l1_windows.py`).  Every window below is arithmetic on the "
      "inputs listed at the end; nothing is fitted and no window is opened by choosing a number.  Method: reply 11 "
      "section 2 and sheet section 7.  Run 4 applies owner decision O1: A2 is one-sided (lower edges only) and the tonne-ore edge is replaced by a natural-accumulation table.  Run 5 applies the owner decisions O2, O3, O4: A3 has the settled window [0.2, 0.9987] with the pick 0.45, and the dial A12 is deleted.  Run 6 applies O5: E_allow = 100 kJ is an input, A7 is [1.13e-6, 1e-2] with the pick 1e-4, and A1's upper edge is read at that pick.  Run 7 applies O6: the casting band is 1 to 100 GHz, A4 is [1e-7, 0.0447] with the pick 6.7e-5 and A5 is [2e11, 5.73e12] with the pick 1.1e12 Hz; no owner item keeps options.  Run 8 applies the measured inputs of Library 2026-12-02 (window inputs): P_peak 2.0 kW (trained) or 1.5 kW (fit) reopens O3 for A3, the compass edge reads the horizontal field, lava safety (F7) rests on the store law, and the natural-accumulation table is an upper bound at 0.1, 1 and 5 strikes a year.  Run 9 applies reply 13 and the sheet errata v1.5.1: O3 is re-settled (t_burst 120 s at the fit person's 1.5 kW, A3 [0.1667, 0.9992], pick 0.41) and the doorway ring energy is the whole-energy form.  Run 10 applies reviewer reply 14 (section 4, priority 3): the M-Lab 3b numbers CR7, CR8 and CR12 enter as inputs of the new status LAB, and A6.L1, A6.U2 and the new A10L.U2 gain their formulas; each needs a kappa that no one has adopted, so no default window moves (section 10 gives the windows under each scanned kappa).  Runs 1 to 9 are kept as history in sections 0.1 to 0.9 (section 0.9 is run 9 to run 10).  Run 11 applies reviewer reply 15 (answer 1) and the sheet errata v1.5.3: kappa = lambda_L/xi = 2.0 is adopted (type II, window [1/sqrt 2, 5.0]) as a settled owner input of status ASM, so the three edges of run 10 are written by default and A6 and A10 close (section 0.10; the run 10 scenarios are unchanged).")
    a("")
    a("**How to read it.**  A bound is a lower or an upper edge on the dial, an inequality in physical units.  Its "
      "status is the weakest status of the inputs it reads (an edge it reads from another dial counts): SRC (every "
      "input cited), LAB (run 10: measured by a lab box of this repo, the box report is the source; weaker than SRC, stronger than ASM), "
      "ASM (the sheet declared an input ASSUMED, or an owner option supplied it), U (an input marked "
      "unverified), or OPEN (the bound needs a decision or a lab number; it carries a question and never enters a "
      "window).  The window is [largest lower edge, smallest upper edge].  The pick is the geometric middle.  G6 "
      "verdict: OK is a factor of 10 or more, NARROW 2 to 10, KNIFE under 2, EMPTY means the edges cross, ONE-SIDED "
      "means an edge is OPEN so no pick exists.  The sheet's edge kinds are shown as [use], [A2], [G4].")
    a("")
    a("**Defaults.**  The default run uses the sheet's own ASSUMED defaults: the O1 owner pick (settled, so no options), "
      "O6(c) band (1 to 100 GHz).  O1 to O6 are settled (no options; the picks, E_allow and the band are inputs), so the option table is empty and section 3 only restates the settled items.")
    a("")

    # ---- headline ----
    a("## 0. Headline")
    a("")
    a(f"- **A2 is ONE-SIDED (owner O1).**  Lower edges only: e_1 >= {_fmt(j['e_lo'])} J/kg, r >= {_fmt(j['r_lo'])}.  "
      f"Owner pick e_1 = {_fmt(j['e1'])} J/kg, r = {_fmt(j['r'])}, e_cap = {_fmt(j['e_cap'])} J/kg: margins "
      f"{j['margin_e']:.3g} over the e_1 edge and {j['margin_r']:.3g} over the r edge.  Information, not an edge: a "
      f"{INPUTS['m_gem'].value:g} kg gem holds {_fmt(j['gem_full_J'])} J at s = 1, that is {j['bursts_full']:.2g} Q12 bursts "
      f"(30 kJ), and cracks at {_fmt(j['gem_crack_J'])} J.  Natural accumulation (section 2, an UPPER bound): at most "
      f"{_fmt(nat['acc_J'][0])} to {_fmt(nat['acc_J'][1])} J at 5 strikes a year (a prominent summit), so only a deposit under {nat['M_cross'][0]:.2g} to "
      f"{nat['M_cross'][1]:.2g} kg can ever crack from lightning; a tonne needs {nat['rows'][6]['crack_J'] / nat['acc_J'][1]:.0f} "
      f"times the best case.  A deposit gets 0.1 to 1 a year: at most {_fmt(nats[0.1]['acc_J'][0])} to {_fmt(nats[1.0]['acc_J'][1])} J "
      f"(crossover {nats[0.1]['M_cross'][0]:.2g} to {nats[1.0]['M_cross'][1]:.3g} kg).")
    w3 = default["A3"]
    a(f"- **A3: O3 re-settled (reply 13 Q1).**  The burst time is {_fmt(INPUTS['t_burst'].value)} s, the reference power is the fit person's "
      f"{_fmt(INPUTS['P_peak_fit'].value)} W sustained, and the owner pick is {_fmt(SHEET_DEFAULT_PICKS['A3'])}.  eta_b is in "
      f"[{_fmt(w3.lo)}, {_fmt(w3.hi)}] ({w3.verdict}, factor {_fmt(w3.ratio)}); geometric middle {_fmt(w3.geomid)}; "
      f"pick margins {_margins(w3, SHEET_DEFAULT_PICKS['A3'])} (low / high), both over the G6 factor 2.  "
      f"The trained 2.0 kW row is information: lower edge {_fmt(a3t[1]['lo'])}, low margin {a3t[1]['margin_lo']:.3g} (section 3).  "
      f"A12 is deleted (owner O4): a crack dumps the whole store energy as heat.  O2 is settled (a): no dial changes.")
    a(f"- **Store law (IR5 v1.4) holds:** |s_*| <= {sl['worst_abs_s']:.3g} over a sweep of fields and temperatures, odd in B "
      f"(residual {sl['odd_residual']:.1e}), zero at T_c.  Lava stays safe.")
    a("- **Windows by dial (default):** " + "; ".join(
        f"{d} [{_fmt(default[d].lo)}, {_fmt(default[d].hi)}] {default[d].verdict}" for d in DIALS) + ".")
    a("- **Run 10 (M-Lab 3b, status LAB):** CR12, CR8 and CR7 entered as LAB inputs (kept in run 11).")
    w6d, w10d = default["A6"], default["A10L"]
    a(f"- **Run 11 (reviewer reply 15, kappa adopted):** kappa = lambda_L/xi = {_fmt(kw['kappa'])} (type II, window [{_fmt(kw['lo'])}, {_fmt(kw['hi'])}], margins {_fmt(kw['margin_lo'])} / {_fmt(kw['margin_hi'])}; "
      f"ASM, 'owner with reviewer reply 15') is an input, so A6.L1, A6.U2 and A10L.U2 are written by default at lambda_L = dx, exactly as run 10's scenario at kappa 2 computed them.  "
      f"**A6 closes: [{_fmt(w6d.lo)}, {_fmt(w6d.hi)}], {w6d.verdict}, factor {_fmt(w6d.ratio)}, solver middle {_fmt(w6d.geomid)}, margins {_margins(w6d, w6d.geomid)} (low / high); binding {w6d.lo_id} and {w6d.hi_id}.**  "
      f"**A10 lambda_L: [{_fmt(w10d.lo)}, {_fmt(w10d.hi)}] m, {w10d.verdict}, upper edge {w10d.hi_id} = {_fmt(w10d.hi)} m (the sheet's {_fmt(INPUTS['lambda_cells_max'].value * INPUTS['dx'].value)} m to 0.05%); the lower edge (W10b) stays OPEN, so lambda_L has no pick.**  "
      f"The surgery edge A6.U2 is the numerically smaller upper edge by {_fmt(1 - [e for e in w6d.evaluated if e.bound.id == 'A6.U2'][0].value / [e for e in w6d.evaluated if e.bound.id == 'A6.U1'][0].value)} of A6.U1 (negligible).  **Disclosure:** at the adopted point L_ring/xi_0 = {_fmt(2 * math.pi * INPUTS['R_ring'].value * kw['kappa'] / (INPUTS['lambda_L_cells_adopt'].value * INPUTS['dx'].value))}, below the box's {_fmt(INPUTS['cr12_L_lo'].value)} to {_fmt(INPUTS['cr12_L_hi'].value)}, so W_nat is an extrapolation of the independent-domain scaling (variance proportional to L, measured slope 0.99 to 1.02), and R_ring is U.  Section 0.10 and 10.")
    a("")

    # ---- run 1 to run 2 ----
    a("## 0.1 Run 1 to run 2")
    a("")
    a("Run 1 solved sheet v1.1.  What changed in the solver and why:")
    a("")
    a("1. **IR5 store law.**  v1.1: s_* = B_par / B_c(T), unbounded near T_c, so three bounds (A2e.U2, A2r.U2, A2r.L2) "
      "emptied both A2 windows.  v1.4: signed, saturating, amplitude (1 - T/T_c)^(1/2), |s_*| <= 1.  Those three "
      "bounds are deleted (their cause is gone), and run 1's scenario 'IR5 clamped' is now the only reading.  "
      "Section 6.1 checks the law.")
    a("2. **A2a and A2b are one joint window** under e_1 r M_ore <= E_bolt: the three edges, the region, the equal-margin "
      "pick and the margins were in section 2 (a new dial A2p carried the product).  Run 4 supersedes this: A2 is one-sided (section 0.3).")
    a("3. **Doorway gate is an organisation test** (T_ring < T_pair, n_s >= n_s0/2, W >= W_th, E_surg paid).  "
      "Deleted: A6.L2 (thermal energy n_kT k_B T, weaker than every other edge), A6.L3 (the missing organisation test, "
      "now in the gate).  A6.L1 is now W_nat (CR12) and OPEN; the bolt flux of run 1 is a reference row only.  New OPEN "
      "upper edges A6.U2 (E_surg, CR8) and A6.U3 (W_max, j_c) follow from T7.  A6 is ONE-SIDED, not the "
      "[9.1e9, 1.3e13] window of run 1.")
    a("4. **A1 is g_M, not alpha_M** (alpha_M = alpha_EM g_M^2).  The leak edge is g_M <= 6.3 at the sheet's quoted "
      "k_x = 1e-2 (run 1: alpha_M <= 0.29, the same number); the granite bound is gone from the sheet (run 1 F3 "
      "found it did not bound alpha_M).")
    a("5. **A7 upper edge moved:** run 1 used k_x <= 1e-2 from R6.1; the sheet now assumes neutral carriers, so the "
      "upper edge is the pump (O5, OPEN until an option is chosen) and the leak edge 0.40.  The pick is the middle of "
      "the window under each O5 option.")
    a("6. **Casting band, hum, light-like speed (O6) are ASSUMED defaults**, so A4 and A5 have windows: A4 "
      "[1e-6, 0.14], A5 [2e9, 5.7e12] (run 1: UNBOUNDED and a one-edge window).  A5's lower edge includes the G6 "
      "factor 2 as the sheet writes it.")
    a("7. **Status changes:** the leak threshold, the 40-tick cadence, lambda_L <= one cell and the hum and band are "
      "ASM now (run 1: SRC), so the strict SRC-only table is thinner.")
    a("8. **New dial A12 (f_k)** (deleted in run 5, O4); new owner windows for O1, O3, O5, O6; the chiral and doorway bounds are otherwise "
      "unchanged.  F5 (direction of the sheet's columns) is closed: the sheet follows the inequality now.")
    a("")

    a("## 0.2 Run 2 to run 3")
    a("")
    a("Run 3 syncs the solver to sheet v1.5.  Two changes; nothing else is touched and nothing is tuned.")
    a("")
    a("1. **A4 (run 2 F3) reads the band bottom.**  The dial is x = omega_0/omega_bot.  Lower edge f_hum/f_bot, upper "
      "edge sqrt(1 - beta^2).  Windows: O6(a) [1e-4, 0.1411], middle 3.76e-3 (sheet pick 3.8e-3); O6(b) [0.1, 0.4359], "
      "middle 0.209 NARROW (pick 0.21); O6(c) [1e-7, 0.0447], middle 6.7e-5 (pick 6.7e-5).  Only the lower edge "
      "moved (it was f_hum/f_cast_ref); the upper edge is unchanged.  The old reference-frequency input no longer "
      "enters A4 (run 4 deletes the unused input f_cast_ref).")
    a("2. **A1.U1 (run 2 F5) is g_M <= 0.63/sqrt(k_x) at each O5 pick:** 115, 63, 36 at k_x = 3e-5, 1e-4, 3e-4, not at "
      "k_x = 1e-2.  The default A1 window therefore has no numeric edge (the old 6.304 is "
      "gone).  With the lower edge OPEN (OQ15) the solver verdict is UNBOUNDED (the sheet then said ONE-SIDED; run 4 aligns the sheet to UNBOUNDED).  The pump edge is unchanged (33, 100, 333).  The input k_x_quote is deleted.")
    a("")
    a("A2, A3, A5 (2e9, G6 factor 2 applied once), A6, A7 (1.13e-6 to 0.397) and the IR5 store law agreed with the sheet.  "
      "The IR2 f_n change and the pulse affinity term are not in the window solver.")
    a("")

    a("## 0.3 Run 3 to run 4")
    a("")
    a("Run 4 follows owner decision O1 (2026-12-02, reply 12) and the final edit pass.  Nothing is tuned.")
    a("")
    a("1. **A2 is ONE-SIDED.**  Removed: the tonne-ore product edge as a window edge (bounds A2e.U1, A2r.U1, A2p.L1, A2p.U1, "
      "the dial A2p), the O1 options (a), (b), (c), the inputs M_ore and the pins, the joint-window region, the equal-margin "
      "pick, margin_cube and check_spark_range.  Kept: the lower edges e_1 >= 1e4 J/kg [use] and r >= 2 [use, G6].  The owner "
      "pick e_1 = 4e5 J/kg, r = 4, e_cap = 1.6e6 J/kg has margins 40 and 2 over them.  Why the old edge went: energy is "
      "conserved, a bolt pumps at most 100 kJ (O5(b)), and a crack releases no more than was pumped in, so no strike makes a "
      "deposit a bomb.")
    a("2. **Natural-accumulation table (section 2), information only:** bolt pump (100 kJ) x strike rate (5 a year (u)) x "
      "retention (7 to 150 years, Neel-Arrhenius at 40 to 43 kT, tau_0 1e-9 s (u)) against e_cap x M for deposits of 1 kg to "
      "1e4 kg.  New inputs e1_pick, r_pick, E_pump_O5b, strike_rate_yr, tau0_s.")
    a("3. **Information, not an edge:** a 0.1 kg gem holds 40 kJ, 1.3 Q12 bursts (O1 and O3 agree).")
    a("4. **Housekeeping:** the dead input f_cast_ref is deleted; the check_other comment cites N28 (n <= c/v_e); A1 is "
      "UNBOUNDED in sheet and solver alike (no edge gives one number by default); A4p carries the label 'route is a G6 knife in "
      "spectral width (F9)' wherever its verdict is shown; version labels refreshed; the store-law rows use the owner pick.")
    a("")

    # ---- windows ----
    a("## 0.4 Run 4 to run 5")
    a("")
    a("Run 5 applies three owner decisions of 2026-12-02 (sheet and notes already updated; records O2, O3, O4).  "
      "Nothing is tuned.")
    a("")
    a("1. **O3 settled (c): a 30 kJ burst from the body alone may take about 60 s.**  t_burst = 60 s is now a settled input "
      "(ASM, source 'owner O3'), as e1_pick is for O1.  The O3 options (a), (b), (c) are removed from the option table, "
      "the item list and the item titles.  A3 [0.2, 0.9987] (lower edge E_burst/(P_peak_max x 60 s); upper the "
      "no-fireball ceiling), factor 5, owner pick 0.45 (geometric middle 0.447), margins 2.25 and 2.22.  The A3 window is "
      "no longer ONE-SIDED.  Why: 30 s left a margin of 1.6, below G6's 2.")
    a("2. **O4 settled (d): the f_k dial A12 is deleted.**  A crack dumps the whole store energy as heat through P1.  "
      "Removed: the dial A12, its bounds A12.L1, A12.U1 and A12.U2, and the f_k sensitivity table; every report line that "
      "named A12 as open or sourced.  Why: a snapping crystal moves shards with its elastic strain energy only (about "
      "1e-3 of the store), so no explosive fraction exists to dial.")
    a("3. **O2 settled (a): no solver dial changes.**  Slow bolts come from the ring-up tell, slow ordinary payloads and "
      "carried knots.  A4p (the slow-air pack check) stays as a recorded G6-knife reference and is labelled as "
      "retired by O2.")
    a("4. **Other windows:** none changed (the run 4 windows for every other dial are reproduced).")
    a("")
    a("## 0.5 Run 5 to run 6")
    a("")
    a("Run 6 applies owner decision O5 of 2026-12-02 (option (b) with neutral carriers; sheet and notes already updated).  "
      "Nothing is tuned.")
    a("")
    a("1. **O5 settled (b), neutral carriers.**  A 1 GJ bolt may pump at most 100 kJ into the magic field, so "
      "k_x g_M <= sqrt(1e5/1e9) = 1e-2.  Magic carriers carry no ordinary electric charge, so the R6.1 pin (k_x of 1e-2 to "
      "1e-1 x g_M, charged carriers only) does not apply and k_x is free inside its window.  E_allow = 1e5 J is now a settled "
      "input (ASM, source 'owner O5'), as t_burst is for O3.  The O5 options (a), (b), (c) are removed from the option "
      "table, the item list and the item titles.  Only O6 keeps options.")
    a("2. **A7 [1.13e-6, 0.01]** (as solved in run 6; was [1.13e-6, 0.397] with the pump OPEN; run 8 moves the lower edge, section 0.7): the pump edge at "
      "g_M = 1 binds below the leak edge 0.397.  Sheet pick 1e-4 (k_x at g_M = 1), geometric middle "
      "1.06e-4, margins 88.4 / 100 (low / high).")
    a(f"3. **A1 is ONE-SIDED, upper edge {_fmt(default['A1'].hi)}** (was UNBOUNDED).  Both upper edges are read at the k_x pick "
      f"{_fmt(SHEET_DEFAULT_PICKS['A7'])}: the leak g_M <= 0.63/sqrt(k_x) gives {_fmt(0.6304 / math.sqrt(1e-4))} and the pump "
      f"g_M <= 1e-2/k_x gives 100, so the leak binds.  The lower edge stays OPEN (OQ15).  The edges move with the k_x pick "
      "(sensitivity table under A1.U1).")
    a("4. **Other windows:** none changed (see the solver output; every other dial reproduces run 5).")
    a("")
    a("## 0.6 Run 6 to run 7")
    a("")
    a("Run 7 applies owner decision O6 of 2026-12-02 (option (c); sheet and notes already updated).  Nothing is tuned.")
    a("")
    a("1. **O6 settled (c).**  Casting band 1 to 100 GHz (f_band_bot = 1e9 Hz, f_band_top = 1e11 Hz), hum f_hum = 100 Hz, light-like "
      "beta_ll = 0.999.  The four inputs are settled (ASM, source 'owner O6'), as t_burst is for O3.  The O6 options (a), (b), (c) are "
      "removed from the option table, the item list and the item titles.  The option table is now empty: every owner item "
      "(O1 to O6) is settled and none keeps options.")
    a(f"2. **A4 [{_fmt(default['A4'].lo)}, {_fmt(default['A4'].hi)}]** (was [1e-4, 0.1411]), geometric middle {_fmt(default['A4'].geomid)}, "
      f"factor {_fmt(default['A4'].ratio)}.  Owner pick {_fmt(SHEET_DEFAULT_PICKS['A4'])} (omega_0 = 67 kHz), margins "
      f"{_margins(default['A4'], SHEET_DEFAULT_PICKS['A4'])} (low / high).")
    a(f"3. **A5 [{_fmt(default['A5'].lo)}, {_fmt(default['A5'].hi)}]** (was [2e9, 5.7e12]), geometric middle {_fmt(default['A5'].geomid)}, "
      f"factor {_fmt(default['A5'].ratio)}.  Owner pick {_fmt(SHEET_DEFAULT_PICKS['A5'])} Hz, margins "
      f"{_margins(default['A5'], SHEET_DEFAULT_PICKS['A5'])} (low / high).  The lower edge is the G6 factor 2 x the band top 100 GHz; the upper edge is "
      "the coldest ordinary environment's thermal band, unchanged.")
    a("4. **Note:** the band bottom (1 to 6 GHz) is a mixed regime where M3 ray packets need a diffraction spread (sheet A5 line).")
    a("5. **Other windows:** none changed (see the solver output; every other dial reproduces run 6).")
    a("")
    a("## 0.7 Run 7 to run 8")
    a("")
    a("Run 8 applies the library's measured inputs (Library 2026-12-02 (window inputs), `responses/2026-12-02-mark1-magic-window-inputs.md`; "
      "primary sources named per input in section 8).  No owner decision is involved, the sheet is untouched, and nothing is tuned.  "
      "O3 was REOPENED by the new P_peak in this run (history: re-settled in run 9, section 0.8); its t_burst = 60 s stayed and the pick 0.45 was not changed in run 8.")
    a("")
    a("1. **Inputs kept (status SRC now):** E_bolt 1 GJ, I_bolt 30 kA, T_lightning 3e4 K, tau_0 1 ns.  Magnetite tau_0 values span 1e-13 to "
      "1e-7 s in the literature (computed 1.8 ns, Moreno et al. 2024), which shifts n by +-7 at a fixed retention, so a store is "
      "better specified by its retention time than by tau_0.")
    a("")
    a(_table(("Input", "run 7", "run 8", "status (was)", "primary source (via Library 2026-12-02 (window inputs))"), [
        ("P_peak_max", "2.5 kW", f"{_fmt(INPUTS['P_peak_max'].value)} W (trained); new P_peak_fit {_fmt(INPUTS['P_peak_fit'].value)} W", "SRC (U)",
         "Spencer and Gastin 2001 Table 2: 31 W/kg over 49 s"),
        ("c_body", "3.5 kJ/(kg K)", f"{_fmt(INPUTS['c_body'].value)} J/(kg K)", "SRC (U)", "Xu et al. 2022: 2.98 (2.95-3.03)"),
        ("Q_body_max", "1.2 MJ", f"{_fmt(INPUTS['Q_body_max'].value)} J (core to 40 C); new Q_body_hard {_fmt(INPUTS['Q_body_hard'].value)} J hard ceiling", "SRC (U)",
         "ACSM 2023 heat-illness consensus; 41.5 C cyclists"),
        ("A2e.L2 flux", "dT sqrt(pi k rho c/(4t))", f"q_cr + the same; q_cr = {_fmt(INPUTS['q_cr_wood'].value)} W/m2 (critical flux 11-17 kW/m2)", "new SRC",
         "Buschman 1961 Table 1; McAllister et al. 2010"),
        ("dT_ignite", "330 K", "330 K", "SRC (U)", "Babrauskas: piloted flaming at a surface 300-365 C"),
        ("A7.L1 field and angle", "65 microtesla x tan 0.5 deg = 0.57 microtesla",
         f"H {_fmt(INPUTS['H_horiz_min'].value * 1e6)}-{_fmt(INPUTS['H_horiz_max'].value * 1e6)} microtesla x tan 1 deg = 0.26-0.70 microtesla (edge uses 40)",
         "SRC (U)", "ISO 25862:2009; TC 3-25.26"),
        ("strike_rate_yr", "5 per year (peak)", "5 per year only for a prominent summit; deposit 0.1 to 1 per year", "SRC (U); deposit rates U",
         "Eriksson's law (Diendorfer 2010); Hodanish et al. 2019"),
        ("M_lava_mag", "5e7 kg", f"5e7 kg is a small flow; typical eruptions {_fmt(INPUTS['M_lava_typ_lo'].value)}-{_fmt(INPUTS['M_lava_typ_hi'].value)} kg", "SRC (U)",
         "Hawaii Data Book Table 5.19; Yang et al. 2024"),
        ("remanence anchor", "random grains keep half", "0.5 is the ideal Stoner-Wohlfarth ceiling; measured 0.24 median (basalts), 0.10-0.26 (lodestones)", "new SRC",
         "Stoner and Wohlfarth 1948; Yang et al. 2024 Table 2; Wasilewski and Kletetschka 1999"),
        ("Tc_magnetite", "858 K", "858 K for magnetite; titanomagnetite 473-673 K", "SRC", "Kent et al. 1978"),
    ]))
    a("")
    a("2. **A3: O3 reopened (library P_peak).**  Run 8 history, at t_burst = 60 s (upper edge from Q_body_max = 7e+05 J; with the 1e+06 J hard ceiling it would be 0.99889):")
    a("")
    a("- A3 at P_peak 2.0 kW (trained): eta_b in [0.25, 0.9992], factor 3.997, geometric middle 0.4998; margins of the pick 0.45: 1.8 (low) / 2.22 (high); burst time for a margin of 2 at the geometric middle (window factor 4): 60.05 s.")
    a("- A3 at P_peak 1.5 kW (fit): eta_b in [0.3333, 0.9992], factor 2.998, geometric middle 0.5771; margins of the pick 0.45: 1.35 (low) / 2.22 (high); burst time for a margin of 2 at the geometric middle (window factor 4): 80.06 s.")
    a("")
    a("   The pick did not clear the G6 margin of 2 on the low side under either value (1.8 and 1.35); the decision went back to the owner and is settled in run 9 (section 0.8).  "
      f"Body-only delivery at eta 0.45 before the heat cap is {bn['field_at_eta_0.45'] / 1e6:.2f} MJ (was 0.98 MJ); upper edge {_fmt(bn['eta_max'])} (was 0.9987); 1 MJ now warms 70 kg {bn['dT_1MJ']:.2f} K (was 4.08).")
    old_q = INPUTS['dT_ignite'].value * math.sqrt(math.pi * INPUTS['k_rho_c_wood'].value / (4.0 * INPUTS['t_ignite'].value))
    new_q = INPUTS['q_cr_wood'].value + old_q
    kk = INPUTS['A_contact'].value * INPUTS['t_ignite'].value / INPUTS['f_transfer'].value / INPUTS['m_gem'].value
    a(f"3. **A2e.L2 gains the surface-loss term.**  The ignition flux at {_fmt(INPUTS['t_ignite'].value)} s is {old_q / 1e3:.1f} kW/m2 without q_cr and {new_q / 1e3:.1f} kW/m2 with it "
      f"(measured: 50 kW/m2 at 9.7 s, dry poplar).  The A2e edge L2 moves from {_fmt(old_q * kk)} to {_fmt(new_q * kk)} J/kg; it stays far below A2e.L1, "
      "so the A2 edges and the owner pick are unchanged.")
    a(f"4. **A7 [{_fmt(default['A7'].lo)}, {_fmt(default['A7'].hi)}]** (was [1.13e-6, 0.01]).  A compass responds to the horizontal field H = 15 to 40 microtesla, not the 65 microtesla "
      f"total; at about 1 degree the twitch needs {INPUTS['H_horiz_min'].value * math.tan(INPUTS['theta_compass'].value) * 1e6:.2f} to "
      f"{INPUTS['H_horiz_max'].value * math.tan(INPUTS['theta_compass'].value) * 1e6:.2f} microtesla.  The edge stays an edge of order 1e-6 and uses the worst case H = 40: "
      f"{_fmt(default['A7'].lo)} (at H = 15 it would be {_fmt(INPUTS['H_horiz_min'].value * math.tan(INPUTS['theta_compass'].value) / (INPUTS['g_M_ref'].value * math.sqrt(2.0 * MU0 * INPUTS['E_spark_max'].value / INPUTS['V_cast'].value)))}).  "
      f"Geometric middle {_fmt(default['A7'].geomid)}, margins of the pick 1e-4: {_margins(default['A7'], SHEET_DEFAULT_PICKS['A7'])}; the solver middle now sits "
      f"{default['A7'].geomid / SHEET_DEFAULT_PICKS['A7'] - 1:.0%} above the sheet's hand pick (the pick is still inside the window).")
    a("5. **Natural accumulation (section 2) is recomputed at 0.1, 1 and 5 strikes a year and is an UPPER bound.**  5 a year holds only for a "
      "prominent summit; a deposit gets 0.1 to 1.  Also the bolt's magic field is about eps_x times its ordinary field, far below the gem-class B_c0, "
      f"so a bolt cannot passively write a gem-class store (B_c0 {_fmt(gw['Bc0_gem'])} T against {_fmt(gw['B_magic_1cm'])} T at 1 cm from the channel, {_fmt(gw['ratio'])} times).")
    for r in STRIKE_RATES_YR:
        n_ = nats[r]
        a(f"   - {r:g} a year: accumulation {_fmt(n_['acc_J'][0])} to {_fmt(n_['acc_J'][1])} J; crossover deposit {n_['M_cross'][0]:.3g} to {n_['M_cross'][1]:.3g} kg.")
    a("6. **Remanence anchor.**  0.5 is the ideal Stoner-Wohlfarth ceiling (non-interacting uniaxial single-domain grains); measured Mrs/Ms is "
      f"{INPUTS['Mrs_Ms_basalt_median'].value:g} median in basalts (0.12-0.78, n 17) and {INPUTS['Mrs_Ms_lodestone_lo'].value:g}-{INPUTS['Mrs_Ms_lodestone_hi'].value:g} in lodestones.")
    a("7. **F7 rewritten** (section 4): lava safety rests on the store law, not on flow size.  Typical eruptions hold "
      f"{_fmt(INPUTS['M_lava_typ_lo'].value)} to {_fmt(INPUTS['M_lava_typ_hi'].value)} kg of magnetite, {_fmt(lv['E_s1_J'][1] / 1e9)} to {_fmt(lv['E_s1_J'][2] / 1e9)} GJ at s = 1; "
      "the real carrier is titanomagnetite (Curie often 200-400 C).")
    a("8. **Other windows:** none changed (A1, A2, A4, A5, A6, A8 to A11 reproduce run 7; A2e.L2 moved but is not binding).  Statuses: U became SRC for "
      "P_peak_max, P_peak_min, c_body, Q_body_max, dT_ignite, theta_compass, strike_rate_yr, tau0_s, I_bolt, T_lightning, M_lava_mag; "
      "A3.U1 is now fully SRC.  Still U: t_ignite, k_rho_c_wood, A_contact, f_transfer, V_cast, the deposit strike rates and the rest of Bucket B.")
    a("")
    a("## 0.8 Run 8 to run 9")
    a("")
    a("Run 9 applies the sheet errata v1.5.1 (reply 13 Q1 and Q3, record section 19).  No other input moves and nothing is tuned.")
    a("")
    a(f"1. **O3 re-settled.**  t_burst {_fmt(60.0)} -> {_fmt(INPUTS['t_burst'].value)} s; the reference power is the fit person's {_fmt(INPUTS['P_peak_fit'].value)} W "
      f"(A3.L1 reads P_peak_fit; run 8 read the trained {_fmt(INPUTS['P_peak_max'].value)} W, kept as an information row); the pick {_fmt(0.45)} -> {_fmt(SHEET_DEFAULT_PICKS['A3'])}.  "
      f"A3 was [0.25, 0.9992] (factor 3.997, margins 1.8 / 2.22); it is now [{_fmt(default['A3'].lo)}, {_fmt(default['A3'].hi)}], factor {_fmt(default['A3'].ratio)}, "
      f"geometric middle {_fmt(default['A3'].geomid)}, margins {_margins(default['A3'], SHEET_DEFAULT_PICKS['A3'])} (low / high).  The label 'reopened' is removed: O3 is settled again.")
    a("")
    a(_table(("A3 item", "run 8", "run 9"), [
        ("t_burst", "60 s (ASM, owner O3 (c), 2026-12-02)", f"{_fmt(INPUTS['t_burst'].value)} s (ASM, owner O3 re-settled)"),
        ("reference P_peak", "2.0 kW (trained)", f"{_fmt(INPUTS['P_peak_fit'].value)} W (fit person); the trained 2.0 kW row gives [{_fmt(a3t[1]['lo'])}, {a3t[1]['hi']:.4f}], information"),
        ("lower edge", "0.25", _fmt(default['A3'].lo)),
        ("upper edge", "0.9992", _fmt(default['A3'].hi)),
        ("pick", "0.45", _fmt(SHEET_DEFAULT_PICKS['A3'])),
        ("margins of the pick (low / high)", "1.8 / 2.22 (O3 reopened)", f"{_margins(default['A3'], SHEET_DEFAULT_PICKS['A3'])} (settled)"),
    ]))
    a("")
    a(f"2. **E_pair is the whole-energy form** (errata 3): E_pair(W) = Phi_0M^2 W^2/(2 L_ring), zero at W = 0, no mask; what a debit can draw is E_pair(W) - E_pair(W_th); "
      f"W_max = floor(L_ring j_c A_wire/Phi_0M).  The solver's bounds that read the ring energy, A6.U1 (W_human, all of E_src in ring flux) and A6.U2 "
      f"((W_th Phi_0M)^2/(2 L_ring) + K_rim L_rim <= E_src), were already written in the whole-energy form, so no window moves ({_fmt(default['A6'].lo)} to {_fmt(default['A6'].hi)} reproduces run 8).  "
      "The helper e_pair now returns the whole energy; e_pair_drawable returns the difference; w_max is new.  A6.U3 stays OPEN (j_c and the wire section have no sourced value; "
      f"the sheet's illustration with (u) inputs, 3.86e-7 H, 1e10 A/m2, 1 mm2, gives W_max = {w_max(3.86e-7, 1e10, 1e-6):.3g}).")
    a("")
    a("3. **Other windows:** none changed (A1, A2, A4, A5, A6, A7, A8 to A11 reproduce run 8).")
    a("")
    a("## 0.9 Run 9 to run 10")
    a("")
    a("Run 10 applies reviewer reply 14 section 4, priority 3: feed the M-Lab 3b Bucket C numbers into the window solver.  No owner decision, the sheet is untouched, nothing is tuned.")
    a("")
    a(f"1. **New input status LAB** (measured by a lab box, the report is the source: `{_LAB3B}`; weaker than SRC, stronger than ASM, stronger than U).  "
      "The weakest-status rule ranks SRC, LAB, ASM, U.  The 3b report's sceptic (named in reply 14) is not in the repo; the numbers are the report's own, with the uncertainties it states (section 10.1).")
    a("")
    a(f"2. **New inputs (LAB):** cr12_C = {_fmt(INPUTS['cr12_C'].value)}, cr12_g_min = {_fmt(INPUTS['cr12_g_min'].value)}, the CR7 border factors and the CR8 tube energies at the seven scanned kappa "
      "(section 10.1).  cr12_z = 3.3 is SRC (the 99.9% point of a normal).")
    a("")
    a("3. **A6.L1 (W_nat, CR12)** reads W_nat = 3.3 sqrt(C (L_ring/xi_0)/g) with xi_0 = lambda_L/kappa; **A6.U2 (surgery, CR8)** solves (W Phi_0M)^2/(2 L_ring) + W t L_rim <= E_src with t = eps_1(kappa) Phi_0M^2/(mu_M0 lambda_L^2) and L_rim = 2 pi R_ring; "
      "**A10L.U2 (CR7)** is f(kappa) lambda_L <= dx.  All three need kappa and lambda_L: the sheet adopts neither (F-D3, W10b), so they stay OPEN by default (no window moves) and carry the inputs that are measured.  "
      "A scenario that adopts a scanned kappa and a lambda_L (status ASM, 'not adopted') evaluates them; nothing is interpolated between the scanned kappa.")
    a("")
    a("4. **Other windows:** none changed (every dial reproduces run 9).  CR9 has no dial that reads it (section 10.5).")
    a("")
    a("## 0.10 Run 10 to run 11")
    a("")
    a("Run 11 applies reviewer reply 15 (answer 1) and the sheet errata v1.5.3 (record section 21).  No lab number is new, nothing is interpolated or tuned.")
    a("")
    a(f"1. **kappa is an input.**  `kappa_adopt` = {_fmt(INPUTS['kappa_adopt'].value)}, status ASM, source 'owner with reviewer reply 15'.  The window [{_fmt(kw['lo'])}, {_fmt(kw['hi'])}] is two more inputs (`kappa_II_lo`, LAB: the type I / type II boundary the box measured at 0.707102; `kappa_hi`, ASM: the reply's upper edge, given without a derivation).  "
      f"The pick is inside with margins {_fmt(kw['margin_lo'])} (low) and {_fmt(kw['margin_hi'])} (high), both over the G6 factor 2; the geometric middle of the window is {_fmt(kw['geomid'])}, the owner's pick is {_fmt(kw['kappa'])}.  kappa is a dial of the sheet (A13) and an input here, not a solved window, because both edges are reasons given by theory and the reply, not bounds read from cases.")
    a("")
    a(f"2. **lambda_L = dx is an input of the three edges.**  `lambda_L_cells_adopt` = {_fmt(INPUTS['lambda_L_cells_adopt'].value)} (ASM) repeats run 10's scenario value: the three edges are evaluated at the sheet's upper edge of lambda_L.  lambda_L stays a dial (A10L) with its lower edge OPEN (W10b), so it gets no pick.")
    a("")
    a(f"3. **What moved.**  A6: ONE-SIDED [none, {_fmt(default['A6'].hi)}] in run 10 becomes [{_fmt(default['A6'].lo)}, {_fmt(default['A6'].hi)}] {default['A6'].verdict}: the lower edge A6.L1 (W_nat, CR12, status {[e for e in default['A6'].evaluated if e.bound.id == 'A6.L1'][0].status}) is written, and A6.U2 (surgery, CR8) is written and is negligible (it lowers the upper edge by {_fmt(1 - [e for e in default['A6'].evaluated if e.bound.id == 'A6.U2'][0].value / [e for e in default['A6'].evaluated if e.bound.id == 'A6.U1'][0].value)} of A6.U1, so it is the numerically binding id).  "
      f"A10 lambda_L: the upper edge moves from the sheet's {_fmt(INPUTS['lambda_cells_max'].value * INPUTS['dx'].value)} m (A10L.U1) to {_fmt(default['A10L'].hi)} m (A10L.U2, CR7), 0.05% tighter; the lower edge stays OPEN.  Every other dial reproduces run 10.")
    a("")
    a("4. **The run 10 scenarios are unchanged.**  Section 10's tables are computed by overrides, so their rows (including kappa = 2, lambda_L = dx) are the same numbers as in run 10; the default now equals that row.")
    a("")
    a("## 1. Windows")
    a("")
    hdr = ("Dial", "min", "max", "max/min", "pick (middle; A2: owner pick)", "G6 verdict", "binding lower",
           "binding upper", "sheet pick", "sheet pick margins (low / high)")
    rows = []
    for d, w in default.items():
        sp = SHEET_DEFAULT_PICKS.get(d)
        rows.append((f"{d} {DIALS[d].symbol}", _fmt(w.lo), _fmt(w.hi), _fmt(w.ratio), _fmt(solver_pick(d, None, w)), _verdict(d, w),
                     w.lo_id or "-", w.hi_id or "-", _fmt(sp) if sp is not None else "none",
                     _margins(w, sp) if sp is not None else "-"))
    a(_table(hdr, rows))
    a("")
    a("Units: " + "; ".join(f"{d}: {DIALS[d].unit}" for d in DIALS) + ".  A7's sheet pick 1e-4 is the k_x pick (g_M = 1); "
      "its margins are read against the settled O5 pump edge 1e-2.  A1's upper edges are read at that k_x pick; its lower edge is OPEN.  A2 rows are ONE-SIDED by decision "
      "(O1): the pick is the owner's and its margins are over the lower edges only.  A3's sheet pick 0.41 is the owner pick "
      "of O3 (re-settled, reply 13 Q1); its margins are over 2 on both sides (section 3).  A4p is not a sheet dial: its wide "
      "window is a knife in spectral width (F9), kept as a recorded reference and retired by O2.")
    a("")
    a("### 1.1 Strict windows (only fully sourced bounds, status SRC)")
    a("")
    rows = []
    for d, w in strict.items():
        rows.append((d, _fmt(w.lo), _fmt(w.hi), _fmt(w.ratio), _verdict(d, w), w.lo_id or "-", w.hi_id or "-"))
    a(_table(("Dial", "min", "max", "max/min", "verdict", "lower from", "upper from"), rows))
    a("")
    a("Dials with a fully sourced edge: " + ", ".join(
        f"{d} ({'lower' if w.lo is not None else ''}{' and ' if w.lo is not None and w.hi is not None else ''}{'upper' if w.hi is not None else ''})"
        for d, w in strict.items() if w.lo is not None or w.hi is not None) +
      ".  Every other edge reads a sheet-ASSUMED or unverified number.")
    a("")
    a("### 1.2 Sheet picks against the solved windows (all owner items settled; no options)")
    a("")
    rows = []
    for d, sp in SHEET_DEFAULT_PICKS.items():
        w = default[d]
        if w.lo is None or w.hi is None:
            rows.append(("settled", d, _fmt(sp), "-", _fmt(w.lo), _fmt(w.hi), "one-sided by decision: no upper edge to be inside"))
            continue
        sv = solver_pick(d, None, w)
        rows.append(("settled", d, _fmt(sp), _fmt(sv), _fmt(w.lo), _fmt(w.hi),
                     ("yes" if w.lo <= sp <= w.hi else "NO") + f"; solver pick differs by {abs(sp - sv) / sv * 100:.1f} %"))
    a(_table(("Item", "Dial", "sheet pick", "solver pick", "min", "max", "inside?"), rows))
    a("")

    # ---- A2 one-sided and natural accumulation ----
    a("## 2. A2 one-sided (owner O1) and the natural-accumulation check")
    a("")
    a("A2 has lower edges only (owner decision O1, settled 2026-12-02).  Each edge is read from the bounds in section 5:")
    a("")
    a(_table(("Edge", "Inequality", "Value", "Status", "Owner pick", "Margin"), [
        ("e_1 floor [use]", "e_1 >= E_spark / m_gem", f"{_fmt(j['e_lo'])} J/kg",
         next(e.status for e in default['A2e'].evaluated if e.bound.id == "A2e.L1"), f"{_fmt(j['e1'])} J/kg",
         f"{j['margin_e']:.3g}"),
        ("r floor [use, G6]", "r >= G6 factor", _fmt(j['r_lo']),
         next(e.status for e in default['A2r'].evaluated if e.bound.id == "A2r.L1"), _fmt(j['r']), f"{j['margin_r']:.3g}"),
        ("upper edge", "none (O1)", "-", "-", "-", "-"),
    ]))
    a("")
    a(f"**A2 report line:** A2 ONE-SIDED, lower edges e_1 >= {_fmt(j['e_lo'])} J/kg and r >= {_fmt(j['r_lo'])}; owner pick "
      f"e_1 = {_fmt(j['e1'])}, r = {_fmt(j['r'])}, e_cap = {_fmt(j['e_cap'])} J/kg; margins {j['margin_e']:.3g} and "
      f"{j['margin_r']:.3g}; inside = {j['inside']}.")
    a("")
    a("**Why there is no upper edge.**  The old edge e_1 r M_ore <= E_bolt asked that a fully charged tonne of ore never "
      "exceed a bolt.  C146 forbids runaway.  (i) No runaway: a crack releases at most the energy pumped in, as heat through P1 "
      "and fragment motion through P3, and it pumps no neighbour store beyond that neighbour's own input.  (ii) One bolt pumps "
      "at most 100 kJ (O5(b)), so no strike charges any deposit to a bomb; the table below is the check.  Real anchor: lodestones are "
      "lightning-magnetised magnetite ore (Wasilewski and Kletetschka 1999).  Random-grain remanence: 0.5 is the IDEAL "
      "Stoner-Wohlfarth ceiling (non-interacting uniaxial single-domain grains, Stoner and Wohlfarth 1948); measured Mrs/Ms is 0.24 median in basalts "
      "(0.12-0.78, Yang et al. 2024) and 0.10-0.26 in lodestones (Library 2026-12-02 (window inputs)).")
    a("")
    a("**Information, not an edge: the gem at the pick.**")
    a("")
    a(_table(("Quantity", "Value"), [
        ("energy of a 0.1 kg gem at s = 1", f"{_fmt(j['gem_full_J'])} J"),
        ("Q12 bursts (30 kJ) held at s = 1", f"{j['bursts_full']:.2g}"),
        ("crack energy of the 0.1 kg gem", f"{_fmt(j['gem_crack_J'])} J"),
        ("Q12 bursts at the crack", f"{j['bursts_crack']:.2g}"),
        ("e_1 against TNT (4.6 MJ/kg) and wood (16 MJ/kg)", f"{j['tnt_ratio']:.2g} and {j['wood_ratio']:.2g} times weaker (C10 holds)"),
    ]))
    a("")
    a("**Natural accumulation (information, not an edge; an UPPER bound).**  Stored energy that lightning can build up in one deposit is at "
      f"most E rate tau: E = {_fmt(INPUTS['E_pump_O5b'].value)} J per strike (O5(b)), {_fmt(INPUTS['strike_rate_yr'].value)} "
      f"strikes a year (a prominent summit only; a single deposit gets 0.1 to 1, so the three tables below use 0.1, 1 and 5), retention tau = tau_0 exp(E_b/kT) = {nat['tau_yr'][0]:.3g} to {nat['tau_yr'][1]:.3g} years "
      f"at 40 to 43 kT with tau_0 = {_fmt(INPUTS['tau0_s'].value)} s (SRC, but published values span 1e-13 to 1e-7 s).  At 5 a year that is {_fmt(nat['acc_J'][0])} to "
      f"{_fmt(nat['acc_J'][1])} J whatever the deposit's size, because one bolt strikes one deposit.  A deposit of mass M "
      f"cracks only if e_cap M = {_fmt(nat['e_cap'])} M J is below it.")
    a("")
    hdr = ("Deposit (kg)", "crack energy e_cap M (J)", "crack / accumulation (short tau)", "crack / accumulation (long tau)",
           "years to crack (short tau)", "years to crack (long tau)", "s after one strike")
    for rate in reversed(STRIKE_RATES_YR):
        n_ = nats[rate]
        a(f"At {rate:g} strikes a year ({'a prominent summit' if rate == 5.0 else 'a single deposit' if rate < 5.0 else ''}): accumulation "
          f"{_fmt(n_['acc_J'][0])} to {_fmt(n_['acc_J'][1])} J; crossover deposit {n_['M_cross'][0]:.3g} to {n_['M_cross'][1]:.3g} kg.")
        a("")
        rws = []
        for r in n_["rows"]:
            tc = ["never" if t is None else f"{t:.3g}" for t in r["t_crack_yr"]]
            rws.append((f"{r['M']:g}", _fmt(r["crack_J"]), f"{r['ratio_lo']:.3g}", f"{r['ratio_hi']:.3g}", tc[0], tc[1],
                        f"{r['s_one_strike']:.3g}"))
        a(_table(hdr, rws))
        a("")
    a("These tables are an UPPER bound.  They credit every strike with the full 100 kJ of O5(b), but the bolt's magic field is about "
      f"eps_x = k_x g_M = {_fmt(gw['eps_x'])} times the ordinary field.  At 1 cm from a 30 kA channel the ordinary field is {_fmt(gw['B_channel_1cm'])} T, so the magic field is "
      f"{_fmt(gw['B_magic_1cm'])} T, against the gem-class B_c0 of {_fmt(gw['Bc0_gem'])} T ({_fmt(gw['ratio'])} times more): a bolt cannot passively "
      "write a gem-class store, so real accumulation is far below the table.  (Library 2026-12-02 (window inputs): a deposit tens of metres across "
      "catches 0.1 to 1 strike a year, 5 only a prominent summit.)")
    a("")
    a(f"**Key numbers (5 a year, the highest rate).**  The crossover deposit (the largest that can ever crack naturally) is {nat['M_cross'][0]:.3g} kg at "
      f"the short retention and {nat['M_cross'][1]:.3g} kg at the long one; any deposit under {nat['M_one_strike']:.3g} kg "
      f"cracks in one strike, releasing at most the 100 kJ put in.  Smaller deposits crack sooner: a 1 kg deposit in "
      f"{nat['rows'][0]['t_crack_yr'][0]:.3g} to {nat['rows'][0]['t_crack_yr'][1]:.3g} years.  A tonne of ore holds "
      f"{_fmt(nat['rows'][6]['crack_J'])} J at its crack, {nat['rows'][6]['ratio_hi']:.3g} times the best-case accumulation "
      f"({_fmt(nat['acc_J'][1])} J), so it never cracks naturally.  The smallest-deposit reading of 'smallest deposit that "
      "could crack within the retention time' is the 1 kg row; the crossover mass is the size limit above which none can.")
    a("")
    # ---- owner items ----
    a("## 3. Owner items: all settled (no options)")
    a("")
    a("O1 (section 2), O2, O3, O4, O5 and O6 are settled, so no owner item has options and the option table is empty.  "
      "O3 (re-settled, reply 13 Q1): t_burst = 120 s is an input "
      f"(ASM, owner); A3 is [{_fmt(default['A3'].lo)}, {_fmt(default['A3'].hi)}] at the fit person's 1.5 kW, pick {_fmt(SHEET_DEFAULT_PICKS['A3'])} "
      "(was [0.2, 0.9987] at 2.5 kW and 60 s, then 60 s and 2.0 kW with the label reopened; history in sections 0.4 and 0.7).  "
      "O2 (a) and O4 (d) change no solver dial; A12 is deleted.  O5 (b), neutral carriers: E_allow = 100 kJ is an input, "
      f"A7 is [{_fmt(default['A7'].lo)}, {_fmt(default['A7'].hi)}], pick {_fmt(SHEET_DEFAULT_PICKS['A7'])}; A1 upper edge {_fmt(default['A1'].hi)}.  "
      "O6 (c): band 1 to 100 GHz, hum 100 Hz, light-like 0.999 c are inputs (ASM, owner); "
      f"A4 is [{_fmt(default['A4'].lo)}, {_fmt(default['A4'].hi)}], pick {_fmt(SHEET_DEFAULT_PICKS['A4'])}; "
      f"A5 is [{_fmt(default['A5'].lo)}, {_fmt(default['A5'].hi)}], pick {_fmt(SHEET_DEFAULT_PICKS['A5'])}.")
    a("")
    a("Settled items (the record of each decision):")
    a("")
    for k, v in SETTLED.items():
        a(f"- **{k}**: {v}")
    a("")
    a("A3: O3 re-settled (reply 13 Q1).  The owner and the reviewer took the fit person's sustained power as the reference: a fit adult delivers 1.5 kW "
      "for 120 s (Spencer and Gastin 2001: 31 W/kg over 49 s is a trained runner's figure, 2.0 kW at 70 kg, kept as information).  "
      f"t_burst = {_fmt(INPUTS['t_burst'].value)} s is ASM (an owner input); Q_body_max is {_fmt(INPUTS['Q_body_max'].value)} J (core to 40 C), so the upper edge is {a3t[0]['hi']:.4f} "
      f"(with the {_fmt(INPUTS['Q_body_hard'].value)} J hard ceiling it would be {a3t[0]['hi_hard']:.5f}).  Under both values:")
    a("")
    a(_table(("P_peak", "lower edge", "upper edge", "factor", "geometric middle", "margin of pick 0.41 (low / high)"),
             [(r["label"], _fmt(r["lo"]), f"{r['hi']:.4f}", f"{r['ratio']:.3f}", f"{r['geomid']:.4f}",
               f"{r['margin_lo']:.3g} / {r['margin_hi']:.3g}") for r in a3t]))
    a("")
    for r in a3t:
        a(f"A3 at P_peak {r['label']}: window [{_fmt(r['lo'])}, {r['hi']:.4f}], lower {_fmt(r['lo'])}, margins {r['margin_lo']:.3g} / {r['margin_hi']:.3g}.")
        a("")
    a("The pick 0.41 clears the G6 margin of 2 on both sides at the reference power (2.46 low, 2.44 high; the sheet says 2.4 each side), and the old pick 0.45 "
      "and edges [0.2, 0.9987] are superseded (errata 6).  Earlier readings are history: 10 s needed "
      "eta_b >= 1.2 (EMPTY), 30 s gave [0.4, 0.9987] (factor 2.5), 60 s at 2.0 kW gave [0.25, 0.9992] with the pick 0.45 under margin 2 (run 8).  "
      "The window is ASM (t_burst is an owner input); its upper edge is SRC.")
    a("")
    a("O5 reading (settled (b), neutral carriers): the pump bounds k_x g_M <= 1e-2, not g_M: for A1 it matters only through "
      "the k_x pick (table under A1.U2 in section 5).  Magic carriers are neutral, so the R6.1 pin (k_x of 1e-2 to 1e-1 x "
      "g_M, charged carriers only) does not apply.  The sheet pick 1e-4 is inside A7 with the margins in section 1.")
    a("")
    a("O6 reading (settled (c)): the solver's middles for A4 and A5 match the sheet's hand picks (section 1.2).  The "
      "band-bottom reading (run 2 F3) is the sheet's own.  The band bottom (1 to 6 GHz) is a mixed regime where M3 ray packets "
      "need a diffraction spread (sheet A5 line).")
    a("")

    # ---- findings ----
    a("## 4. Findings for the owner (each is arithmetic on the inputs, not a choice)")
    a("")
    a(f"**F1. A2 is one-sided by decision (O1).**  Only lower edges remain (e_1 >= {_fmt(j['e_lo'])} J/kg, r >= "
      f"{_fmt(j['r_lo'])}); the owner pick has margins {j['margin_e']:.3g} and {j['margin_r']:.3g}.  The old product edge "
      f"depended on an assumed tonne of ore and ignored that a bolt pumps at most 100 kJ.  A 0.1 kg gem holds "
      f"{j['bursts_full']:.2g} Q12 bursts, so O1 and O3 agree (information).")
    a("")
    a(f"**F2. Natural accumulation caps what lightning can charge (an upper bound).**  At most {_fmt(nat['acc_J'][0])} to "
      f"{_fmt(nat['acc_J'][1])} J builds up in one deposit at 5 strikes a year (a prominent summit; a deposit gets 0.1 to 1 a year: "
      f"{_fmt(nats[0.1]['acc_J'][0])} to {_fmt(nats[1.0]['acc_J'][1])} J, section 2); only deposits under {nat['M_cross'][0]:.3g} to "
      f"{nat['M_cross'][1]:.3g} kg can crack naturally, and each releases no more than was pumped in.  The inputs of the "
      f"check are sourced or assumed (strike rate and tau_0 SRC with the caveats in section 2, deposit rates U, O5(b) ASM); a 10-fold rate or a 1e3-fold tau_0 changes the crossover "
      f"mass proportionally and never makes a tonne crack at a tonne's crack energy {_fmt(nat['rows'][6]['crack_J'])} J "
      f"unless the accumulation reaches about {nat['rows'][6]['ratio_hi']:.0f} times the best case.")
    a("")
    a("**F3. A4 now reads the band bottom (sheet v1.5, closes run 2 F3).**  The dial is x = omega_0/omega_bot.  "
      "In absolute omega_0 the same window is [f_hum, f_band_bot sqrt(1 - beta^2)] (Hz):")
    a("")
    a(_table(("Item", "window (Hz)", "factor", "G6 verdict", "middle (Hz)", "dial factor", "dial middle x"),
             [("O6 (settled)", f"[{_fmt(r['lo_Hz'])}, {_fmt(r['hi_Hz'])}]", _fmt(r["ratio"]), r["verdict"],
               _fmt(r["mid_Hz"]), _fmt(r["sheet_ratio"]), _fmt(r["x_mid"])) for r in a4b]))
    a("")
    a(f"The window is wide (factor {_fmt(a4b[0]['ratio'])}).  The two columns agree: the dial and the absolute window are the same window.  "
      "(History: under the old O6(b) band, kilometre wavelengths, the window was NARROW, a factor 4.4.)")
    a("")
    a(f"**F4. The old A6 window [9.1e9, 1.3e13] is gone, honestly.**  Its lower edge was the raw flux of a bolt, which "
      f"the organisation gate (i) makes irrelevant: every G4 environment fails gate (i) at T_pair < "
      f"{_fmt(gate['T_pair'])} K (section 6.2).  The true lower edge W_nat (CR12) is OPEN until M-Lab 3b.  Two upper "
      f"edges the sheet's A6 row does not list follow from T7: surgery (A6.U2, CR8) and the wire's critical current "
      f"(A6.U3, B9).  The human-ring edge {_fmt(a6['W_human'])} is an upper bound that the surgery cost only lowers.")
    a("")
    a(f"**F5. A1's upper edges are read at the k_x pick (sheet v1.5, O5 settled).**  At the pick k_x = 1e-4 the leak edge "
      f"g_M <= 0.63/sqrt(k_x) is {0.6304/math.sqrt(1e-4):.3g} and the pump edge g_M <= sqrt(E_allow/E_bolt)/k_x is "
      f"{1e-2/1e-4:.3g}, so the leak binds and A1 is ONE-SIDED with upper edge {_fmt(default['A1'].hi)}.  At k_x = 3e-5 "
      f"the pair is {0.6304/math.sqrt(3e-5):.3g} and {1e-2/3e-5:.3g}, at 3e-4 it is {0.6304/math.sqrt(3e-4):.3g} and "
      f"{1e-2/3e-4:.3g} (table under A1.U1).  The lower edge needs p_ref (OQ15) and stays OPEN.")
    a("")
    a(f"**F6. Quoted ambient-charge numbers are T near 0 values.**  The sheet's s = 1.5e-7 (65 microtesla) and 8e-4 "
      f"(0.35 T) for a gem class are the target at T = 0.  Over temperature the unlimited target peaks near T_c at "
      f"{sl['rows'][2]['s_max_T']:.2g} and {sl['rows'][3]['s_max_T']:.2g}; the passive limiter (independent of T) holds "
      f"s to {sl['rows'][2]['cap']:.2g} and {sl['rows'][3]['cap']:.2g}.  Still harmless: at most "
      f"{_fmt(sl['ore_gem_J'])} J in 1e3 kg of gem-class ore.  The sheet should say 'at T well below T_c' or quote the "
      f"limiter value.")
    a("")
    a("**F7. Lava safety rests on the store law, not on flow size.**  A passively written store never exceeds |s| = 1 "
      f"(largest |s_*| over the sweep, with titanomagnetite Curie points of {INPUTS['Tc_titanomagnetite_lo'].value:g} to {INPUTS['Tc_titanomagnetite_hi'].value:g} K as well, is {lv['s_max_any']:.4g}), "
      f"below the crack point s = sqrt(r) = {lv['s_crack']:g}, and releases only by slow leak (retention {lv['leak_years'][0]:.3g} to {lv['leak_years'][1]:.3g} years at 40 to 43 kT), "
      "so no flow can crack or run away.  But a large flow cooling in a strong (0.35 T) regional field becomes a saturated, low-density natural store "
      f"holding 0.7-200 GJ in total (typical eruptions of {_fmt(INPUTS['M_lava_typ_lo'].value)} to {_fmt(INPUTS['M_lava_typ_hi'].value)} kg of magnetite at "
      f"e_1 = {_fmt(INPUTS['e1_magnetite'].value)} J/kg and s = 1 give {_fmt(lv['E_s1_J'][1] / 1e9)} to {_fmt(lv['E_s1_J'][2] / 1e9)} GJ, {lv['bolts'][1]:.2g} to {lv['bolts'][2]:.3g} bolts; "
      f"the small flow of {_fmt(INPUTS['M_lava_mag'].value)} kg holds {_fmt(lv['E_s1_J'][0])} J) (a world feature to report to the owner, not a hazard).  "
      "The old text said lava was safe even without the limiter; that holds only for small flows (below about 7e6 m3).  The real carrier is titanomagnetite "
      "(Curie often 200-400 C), not magnetite (585 C); in a planetary field (65 microtesla) with the law and limiter the small flow holds "
      f"{_fmt(sl['lava_limited_J'])} J.")
    a("")
    a("**F8. Windows that stay OPEN after the sheet's updates:** A1 lower (OQ15), A6's lower and surgery edges were OPEN until run 11 and are now written at kappa = 2.0 and lambda_L = dx (section 0.10; the trapped-flux half of W_nat is F11), A8 (W8), A9 (W9, OQ34), A10 T_pair lower (W10) and "
      "lambda_L lower (W10b), A11 upper (W11).  None is tuned; each names its question.")
    a("")
    a("**F9. O2 knife confirmed.**  The slow-air cutoff pack needs omega_0/omega held to a width of "
      f"{_fmt(a4t['width'])} ({a4t['ulps']:.0f} double-precision units); a spectrum that narrow is a pulse of "
      + "; ".join(f"{t:.3g} s at {f:g} Hz" for f, t in a4t["pulse_s"]) +
      " (49 minutes at 1 GHz).  G6 rules it out, as the sheet says; owner O2 (a) retires the route and A4p stays only as a recorded reference.")
    a("")
    fl = [(d, w) for d, w in default.items() if w.verdict in ("EMPTY", "KNIFE", "NARROW")]
    a("**Automatic flags from the default windows:** " +
      ("; ".join(f"{d} {w.verdict} {_fmt(w.ratio)}" for d, w in fl) if fl else "none (no EMPTY, KNIFE or NARROW window)") +
      ".  A4p reads OK only as a width in delta: " + VERDICT_NOTE["A4p"] + ".")
    a("")

    # ---- bounds ----
    a("## 5. Every bound, with its source")
    a("")
    for d, dd in DIALS.items():
        w = default[d]
        a(f"### {d}  {dd.symbol}")
        a("")
        a(f"Sheet row: {dd.sheet_row}.  Window (default): [{_fmt(w.lo)}, {_fmt(w.hi)}] {dd.unit}; verdict {_verdict(d, w)}.")
        a("")
        rows = []
        for e in sorted(w.evaluated, key=lambda e: (e.bound.side, e.bound.id)):
            b = e.bound
            rows.append((b.id, b.side, b.kind, b.ineq, _fmt(e.value) if e.value is not None else "OPEN", e.status, b.case,
                         b.source, ", ".join(e.inputs) if e.inputs else "-"))
        a(_table(("Bound", "Side", "Kind", "Inequality", f"Value ({dd.unit})", "Status", "Case or rule", "Source",
                  "Inputs read"), rows))
        a("")
        for e in w.evaluated:
            if e.bound.open_q and e.status == "OPEN" and not e.bound.open_q.startswith("(inactive"):
                a(f"Open question for {e.bound.id}: {e.bound.open_q}")
                a("")
        done = set()
        for e in w.evaluated:
            if e.bound.sens is not None and id(e.bound.sens) not in done:
                done.add(id(e.bound.sens))
                h, rs = e.bound.sens(Ctx())
                a(f"Sensitivity for {e.bound.id} (a table, not a bound):")
                a("")
                a(_table(h, rs))
                a("")
        if d == "A6":
            a("A6 reference: flux count of a 30 kA bolt and of a 1 kJ human ring against g_M, at the k_x pick 1e-4 "
              "(W_bolt is a reference, not an edge):")
            a("")
            a(_table(("g_M", "W_bolt", "W_human (upper edge)", "ratio"),
                     [(g, _fmt(lo), _fmt(hi), _fmt(r)) for g, lo, hi, r in a6["scan"]]))
            a("")

    # ---- checks ----
    a("## 6. Checks on the sheet's own laws and arithmetic")
    a("")
    a("### 6.1 Store law IR5 v1.4 (signed, saturating, amplitude near T_c)")
    a("")
    a("s_* = (1 - T/T_c)^(1/2) tanh(B/B_c(T)), B_c(T) = B_c0 (1 - T/T_c).  Magnetite uses sheet B8 (all (u)); the gem "
      f"class uses the O1 pick (e_1 = {_fmt(INPUTS['e1_pick'].value)} J/kg) with rho = 3e3, M_s = 5e5 (u), "
      f"B_c0 = 2 e_1 rho / M_s = {_fmt(sl['Bc0_gem'])} T.  e_dm: magnetite {_fmt(sl['e_dm_magnetite'])} J/kg, gem "
      f"{_fmt(sl['e_dm_gem'])} J/kg.")
    a("")
    a(_table(("Material", "Field", "B_c0 (T)", "s at T = 0", "max over T of s_*", "at 1 - T/T_c", "passive limiter",
              "effective s", "energy (J/kg)"),
             [(r["material"], r["field"], _fmt(r["Bc0"]), _fmt(r["s_T0"]), _fmt(r["s_max_T"]), _fmt(r["u_at_max"]),
               _fmt(r["cap"]), _fmt(r["s_eff"]), _fmt(r["J_per_kg"])) for r in sl["rows"]]))
    a("")
    a(f"Oddness residual {sl['odd_residual']:.1e}; largest |s_*| over the sweep {sl['worst_abs_s']:.4g} (<= 1).  "
      f"Small lava flow, s = 1 on 5e7 kg: {_fmt(sl['lava_s1_J'])} J; at 65 microtesla with law and limiter {_fmt(sl['lava_limited_J'])} J (typical eruptions: F7).  Gem-class "
      f"ore, 1e3 kg: {_fmt(sl['ore_gem_J'])} J.")
    a("")
    a("### 6.2 Doorway gate across the G4 environments")
    a("")
    a(_table(("Environment", "T (K)", f"gate opens at T_pair < {_fmt(gate['T_pair'])} K (ring perfect otherwise)"),
             [(n, _fmt(T), "yes" if o else "no (gate (i) fails)") for n, T, o in gate["rows"]]))
    a("")
    a(f"A perfectly wound ring (n_s at n_s0, W at W_th, surgery paid) at 275 K is still shut because T_pair is strictly "
      f"below T_cold.  The planet's core has no sheet temperature (u) and is not tabulated.  Ring numbers: L = "
      f"{_fmt(a6['L'])} H, W_human = {_fmt(a6['W_human'])}, the heat of one rounding quantum at W_human is "
      f"{_fmt(a6['quantum_J'])} J (sheet notes: 1e-10 J).  Raw flux through a 10 cm ring at k_x = 1e-4 matches "
      f"1 kJ at B = {_fmt(a6['B_flux_gate_only'])} T: under a flux-only gate every such environment would open; the "
      f"organisation test is what closes them.")
    a("")
    a("### 6.3 Arithmetic")
    a("")
    a(_table(("Check", "Result", "Source"), [
        ("1 MJ warms a 70 kg body", f"{bn['dT_1MJ']:.2f} K (sheet says about 4 K; run 7 gave 4.08 at c = 3.5)", "Q6; c = 3.0 kJ/kg/K (Xu et al. 2022, Library 2026-12-02 (window inputs))"),
        ("field delivered before the 0.7 MJ heat cap at eta = 0.6", f"{bn['field_at_eta_0.6'] / 1e6:.2f} MJ (design note says 1.8 MJ at 1.2 MJ)",
         "docs/magic-design.md 2.5; ACSM 2023 (core to 40 C)"),
        ("field delivered before the 0.7 MJ heat cap at eta = 0.45", f"{bn['field_at_eta_0.45'] / 1e6:.2f} MJ (was 0.98 MJ)", "Library 2026-12-02 (window inputs)"),
        ("eta ceiling so a body alone is not a 0.9 GJ fireball", f"{bn['eta_max']:.5f}", "C26; A3.U1 (at the 1 MJ hard ceiling: " + f"{bn['eta_max_hard']:.5f})"),
        ("slow cadence", f"{oth['cadence_s']:.3f} s", "sheet section 8"),
        ("explicit wave limit on the grid", f"{oth['explicit_c_limit']:.3f} m/s (sheet: 1.155)", "N6"),
        ("flux quantum h/2e", f"{PHI0:.4e} Wb", "CODATA"),
    ]))
    a("")
    a("Not solved here: the column-consistency check e_1 rho <= B_c0 m_1 n_c / 2 (it holds with equality for the "
      "default B_c0, notes 5) and Bucket C ratios, which need the labs.")
    a("")

    # ---- open questions ----
    a("## 7. Open questions (bounds that cannot be written without a decision or a lab number)")
    a("")
    seen: Dict[str, List[str]] = {}
    for b in BOUNDS:
        if b.open_q and not b.open_q.startswith("(inactive"):
            seen.setdefault(b.open_q, []).append(b.id)
    for q, ids in seen.items():
        a(f"- {q}  (bounds: {', '.join(ids)})")
    a("- O1 to O6 are all settled (O3 re-settled in run 9, section 3).  The deposit strike rates (0.1 to 1 a year) are (u).")
    a("")

    # ---- inputs ----
    a("## 8. Inputs and their sources")
    a("")
    a(_table(("Input", "Value", "Unit", "Status", "Source"),
             [(i.name, _fmt(i.value), i.unit, i.status, i.source) for i in INPUTS.values()]))
    a("")
    a("Owner inputs are all settled (status ASM, source 'owner O_n (settled 2026-12-02)'); there are no option overrides.")
    a("")
    a("Constants: h, k_B, e, c exact (SI 2019); mu0 and alpha_EM CODATA 2018.  The geometry and material numbers marked U "
      "are the list a library card should replace first.")
    a("")
    a("## 9. Run")
    a("")
    a("`python lab/magicL/l1_windows.py` under the lab lock and the memory cap; pure Python, no random numbers, so the "
      "report is the same on every run.")
    a("")
    a("## 10. M-Lab 3b inputs (status LAB): A6 and A10")
    a("")
    a(f"Source: `{_LAB3B}` (2026-12-05).  Verdicts of the box: CR7, CR8 and CR12 SUPPORTS, CR9 UNCLEAR.  What this section does: put the lab's numbers where the window solver can read them, and say which edges close.  "
      "Since run 11 the default adopts kappa = 2.0 (reply 15) and lambda_L = dx, so the kappa = 2, lambda_L / dx = 1 row is the default window; every other row is a what-if, not a decision.  Nothing is interpolated between the scanned kappa.")
    a("")
    a("### 10.1 Inputs and their uncertainties")
    a("")
    a(_table(("Input or group", "Value", "Uncertainty stated by the box"), [
        ("cr12_C (sigma_W^2 = C L_ring/xi_hat)", _fmt(INPUTS["cr12_C"].value), LAB_UNC["cr12_C"]),
        ("cr12_g_min (xi_hat/xi_0 at tau_Q = 20)", _fmt(INPUTS["cr12_g_min"].value), LAB_UNC["cr12_g_min"]),
        ("CR7 border factor f(kappa), seven kappa", ", ".join(f"{k:g}: {_fmt(CR7_BORDER[k])}" for k in KAPPAS), LAB_UNC["CR7"]),
        ("CR8 eps_1(kappa) in Phi_0M^2/(mu_M0 lambda^2)", ", ".join(f"{k:g}: {_fmt(CR8_EPS1[k])}" for k in KAPPAS), LAB_UNC["CR8"]),
        ("CR9 patches f_p xi/eps_1 (r_p = xi)", ", ".join(f"(kappa {k}, delta {d}): {_fmt(v)}" for (k, d), v in CR9_PATCH.items()), LAB_UNC["CR9"]),
    ]))
    a("")
    a("### 10.2 CR12 into A6.L1: W_nat and the A6 window")
    a("")
    a(f"W_nat = z sqrt(C (L_ring/xi_0)/g) with z = {_fmt(INPUTS['cr12_z'].value)}, C = {_fmt(INPUTS['cr12_C'].value)}, g = {_fmt(INPUTS['cr12_g_min'].value)} (the fastest quench the box ran, so the most windings), "
      f"L_ring = 2 pi R_ring = {_fmt(2 * math.pi * INPUTS['R_ring'].value)} m (R_ring is U), xi_0 = lambda_L/kappa.  The band is C at its measured spread, 0.1071 to 0.1122.  "
      f"The box ran L_ring/xi_0 from {_fmt(INPUTS['cr12_L_lo'].value)} to {_fmt(INPUTS['cr12_L_hi'].value)}; a row outside it is an extrapolation of the independent-domain scaling and is marked.  "
      "The edge is the Kibble-Zurek part of W_nat only; the trapped ambient flux is not in it (finding F11).  Upper edge: A6.U1 (A6.U2 does not bind, 10.3).")
    a("")
    rows = []
    for k in KAPPAS:
        for lc in (1.0, 0.5, 0.25):
            ov = scenario(k, lc)
            w6 = solve("A6", ov)
            LX = 2.0 * math.pi * INPUTS["R_ring"].value * k / (lc * INPUTS["dx"].value)
            band = [w_nat_kz(LX, c_, INPUTS["cr12_z"].value, INPUTS["cr12_g_min"].value) for c_ in (0.1071, 0.1122)]
            pk = solver_pick("A6", ov, w6)
            rows.append((f"{k:g}", f"{lc:g}", _fmt(LX), "yes" if INPUTS["cr12_L_lo"].value <= LX <= INPUTS["cr12_L_hi"].value else "no (extrapolated)",
                         _fmt(w6.lo), f"{_fmt(band[0])} to {_fmt(band[1])}", f"[{_fmt(w6.lo)}, {_fmt(w6.hi)}]", w6.verdict, _fmt(pk), _margins(w6, pk)))
    a(_table(("kappa", "lambda_L / dx", "L_ring/xi_0", "in the box's range", "W_nat (A6.L1)", "band (C spread)", "A6 window", "G6", "pick (middle)", "margins (low / high)"), rows))
    a("")
    a(f"Reading: W_nat is a few quanta (1 to {_fmt(s10['wnat_max'] * 2)} over the rows) against an upper edge of {_fmt(default['A6'].hi)}, so the window is G6 OK by a factor of order 1e12 whichever kappa is adopted; the pick is the geometric middle and both margins are about 1e6 or more.  The sheet adopts none of these middles as a pick: W_th is the builder's number (the lower edge only keeps a chance ring out, the upper is a 1 kJ budget), and the middle is a number no case asks for.  "
      "The lower edge matters for the gate (a ring that closes by chance has W up to W_nat) and not for the width of the window.  W_nat grows as sqrt(kappa/lambda_L): a screening length 10 times shorter raises it 3.2 times.")
    a("")
    a("### 10.3 CR8 into A6.U2: the surgery edge")
    a("")
    t_rows = []
    W_h = default["A6"].hi
    for k in KAPPAS:
        cells = []
        for lc in (1.0, 1e-2, 1e-4, 1e-6):
            ov = scenario(k, lc)
            u2 = [e for e in solve("A6", ov).evaluated if e.bound.id == "A6.U2"][0].value
            cells.append(_fmt(u2 / a6["W_human"]))
        eps1 = INPUTS[f"cr8_eps1_k{k:g}"].value
        ten = eps1 * phi0_magic(INPUTS["g_M_ref"].value) ** 2 / (MU0 * INPUTS["dx"].value ** 2)
        t_rows.append((f"{k:g}", _fmt(eps1), _fmt(ten), _fmt(CR8_R2[k]), _fmt(CR8_R3[k])) + tuple(cells))
    a(_table(("kappa", "eps_1 (Phi_0M^2/(mu_M0 lambda^2))", "tension at lambda_L = dx (J/m)", "R_2", "R_3", "A6.U2 / A6.U1 at lambda_L = dx", "at dx/100", "at dx/1e4", "at dx/1e6"), t_rows))
    a("")
    a(f"Reading: the tension of one quantum at lambda_L = dx is about 1e-22 J/m, so the surgery of a ring at W_human costs far under a joule against E_src = {_fmt(INPUTS['E_spark_min'].value)} J and A6.U2 equals A6.U1 to many digits; "
      "it starts to bind only when lambda_L is about 1e-6 dx or finer (the tension goes as 1/lambda_L^2).  The edge is therefore closed in the sense that matters: it is not a second upper edge for any lambda_L the grid could carry.  "
      "R_W (columns R_2, R_3) is the lab's departure from the sheet's linear K_rim = W x tension for W quanta merged in one tube: 0.85 to 1.67 over the scan; it changes no window because the surgery term is negligible (finding F12).")
    a("")
    a("### 10.4 CR7 into A10 lambda_L")
    a("")
    rows = []
    for k in KAPPAS:
        ov = scenario(k, 1.0)
        w10 = solve("A10L", ov)
        f_ = CR7_BORDER[k]
        rows.append((f"{k:g}", _fmt(CR7_WPSI_XI[k]), _fmt(f_), _fmt(f_ * 1.0), _fmt(w10.hi), w10.hi_id, _fmt(w10.hi / (INPUTS["lambda_cells_max"].value * INPUTS["dx"].value)), w10.verdict))
    a(_table(("kappa", "w_psi/xi", "f = max(w_psi, lambda_B)/lambda", "border width in cells at lambda_L = dx", "A10L upper edge (m)", "binding", "against the sheet's dx", "verdict"), rows))
    a("")
    a("Reading: the border is 1.35 to 1.50 xi for any kappa, so it is xi-limited below kappa about 1.4 and lambda-limited above.  For kappa >= 2 the sheet's lambda_L <= dx is right to 0.05% (A10L.U2 gives 0.04998 m, 0.04999 m); "
      "at kappa = 1 it is 27% tighter (0.0363 m), at 0.5 it is 63% tighter (0.0185 m).  If R0 T10's 'a few cells' is read as 4 cells (the box's statement, not an owner choice) the edge is f/4 times looser than the sheet's one cell.  "
      "The lower edge (W10b, cells per screening length for the solve) is not given by any box number and stays OPEN; A10 T_pair (A10T) is not touched by M-Lab 3b (the box held T fixed; xi(T) near T_pair is reported, not scanned, F-D5) and stays as it was.")
    a("")
    a("### 10.5 CR9: no window reads it")
    a("")
    a("The pinning force over the tension is a Bucket C ratio with no Bucket A dial: it bears on the Peierls drag b_P (B9) and on case C155 (engraved geometry), not on A6 or A10.  The box's verdict is UNCLEAR: "
      "patches are exported and converged (f_p xi/eps_1 0.017 to 0.145 at r_p = xi, kappa 0.7 to 5, falling in xi units as kappa grows), and the hole force is not obtainable with the constrained-zero method (the winding jumps branch); the 3D pin and the transport-current check were not run.  Nothing enters the solver.")
    a("")
    a("### 10.6 Findings for the sheet (Level 1)")
    a("")
    a("**F10. Kappa was the missing decision, and is taken (run 11).**  CR7, CR8 and CR12 are all functions of kappa = lambda_L/xi (the box's F-D3).  Reply 15 adopted kappa = 2.0 (type II), so A6 closes by default and the A10 upper edge is written by CR7; what stays open is the lower edge of lambda_L (W10b), which no box number gives.")
    a("")
    a(f"**F11. W_nat is only half computed.**  The box gives the Kibble-Zurek winding.  The other part, flux trapped from the ambient field when the ring condenses, is on the sheet (B7, T3) and not in the solver.  "
      f"With the solver's own flux-count formula (the W_bolt row) at the planet's {_fmt(INPUTS['B_ext_max'].value * 1e6)} microtesla, k_x = {_fmt(INPUTS['k_x_pick'].value)}, g_M = {_fmt(INPUTS['g_M_ref'].value)} and a 10 cm ring that count is about "
      f"{_fmt(INPUTS['k_x_pick'].value * INPUTS['g_M_ref'].value ** 2 * INPUTS['B_ext_max'].value * math.pi * INPUTS['R_ring'].value ** 2 / PHI0)} quanta, four to five orders above the Kibble-Zurek part.  Whether a field-cooled ring traps it in this form depends on how T3 couples the planet's ordinary field to the magic flux; "
      "the sheet should say, because if it does the lower edge of A6 is that number and the pick moves to about 1e9 (the window stays G6 OK).  Not entered as an edge: the formula is a reference, not a sheet law.")
    a("")
    a("**F12. R_W departs from the sheet's linear K_rim** (box finding, conditional on kappa): merged W-quanta tubes cost 15% to 45% more than W separate quanta at kappa = 2 to 5 for W = 2 to 3, and less for kappa below 0.707.  It changes no window here because the surgery energy is negligible at lambda_L near dx.")
    a("")
    a("**F13. The box's literal gates.**  A4's core-slope interval at kappa = 20 fails as written (the interval is the kappa-to-infinity value) and A6's type-I limit passes only under an extrapolation chosen after the data; neither enters a window.  CR12's tau_Q exponent is -0.23, not the mean-field -1/3, so xi_hat at slower quenches is longer than the Kibble-Zurek rule; the solver uses the fastest quench the box ran, the conservative end, and a quench faster than 20 tau_0 was not run.")
    a("")
    a("### 10.7 The kappa dial (sheet A13, run 11)")
    a("")
    a(f"Window [1/sqrt 2, {_fmt(kw['hi'])}] = [{_fmt(kw['lo'])}, {_fmt(kw['hi'])}], pick {_fmt(kw['kappa'])} (inside: {kw['inside']}), margins {_fmt(kw['margin_lo'])} (low) and {_fmt(kw['margin_hi'])} (high).  "
      "Lower edge [use]: type II is needed for stable, quantised, pinnable flux tubes (D2; C154, C155, CR9): below 1/sqrt 2 the tube is thermodynamically unstable, flux enters as normal domains at H_c and merged quanta bind (3b: R_W < 1, wall energy sigma > 0).  "
      "The box measured the boundary at 0.707102 (A5) and 0.7071001 (A6).  Upper edge: reply 15's 5.0, ASM, no derivation given (the box ran kappa = 5 on one coarse grid for B3 only).  "
      f"At kappa = {_fmt(kw['kappa'])} the box gives H_c1/H_c = 0.549, f = max(w_psi, lambda_B)/lambda = {_fmt(CR7_BORDER[kw['kappa']])} (a border of one cell at lambda_L = dx), R_2 = {_fmt(CR8_R2[kw['kappa']])}, R_3 = {_fmt(CR8_R3[kw['kappa']])} (a merged tube costs more than separate quanta, so a rim of W quanta is W separated tubes).")
    a("")
    return "\n".join(L)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.normpath(os.path.join(here, "..", "results", "magicL", "M1", "report.md"))
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    text = build_report()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {out} ({len(text)} bytes)")
    for d in DIALS:
        w = solve(d)
        print(f"{d:5s} [{_fmt(w.lo)}, {_fmt(w.hi)}] ratio={_fmt(w.ratio)} mid={_fmt(w.geomid)} {_verdict(d, w)}")
    j = a2_owner()
    nat = natural_accumulation()
    print(f"A2 ONE-SIDED: lower edges e_1 >= {_fmt(j['e_lo'])}, r >= {_fmt(j['r_lo'])}; owner pick ({_fmt(j['e1'])}, "
          f"{_fmt(j['r'])}), margins {j['margin_e']:.3g} and {j['margin_r']:.3g}")
    print(f"natural accumulation: {_fmt(nat['acc_J'][0])} to {_fmt(nat['acc_J'][1])} J; crossover deposit "
          f"{nat['M_cross'][0]:.3g} to {nat['M_cross'][1]:.3g} kg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
