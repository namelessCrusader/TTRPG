# M-Lab 1 report: Bucket A windows (Level 1 target sheet v1.5.3, run 11)

Produced by `lab/magicL/l1_windows.py` (tests: `test_l1_windows.py`).  Every window below is arithmetic on the inputs listed at the end; nothing is fitted and no window is opened by choosing a number.  Method: reply 11 section 2 and sheet section 7.  Run 4 applies owner decision O1: A2 is one-sided (lower edges only) and the tonne-ore edge is replaced by a natural-accumulation table.  Run 5 applies the owner decisions O2, O3, O4: A3 has the settled window [0.2, 0.9987] with the pick 0.45, and the dial A12 is deleted.  Run 6 applies O5: E_allow = 100 kJ is an input, A7 is [1.13e-6, 1e-2] with the pick 1e-4, and A1's upper edge is read at that pick.  Run 7 applies O6: the casting band is 1 to 100 GHz, A4 is [1e-7, 0.0447] with the pick 6.7e-5 and A5 is [2e11, 5.73e12] with the pick 1.1e12 Hz; no owner item keeps options.  Run 8 applies the measured inputs of Library 2026-12-02 (window inputs): P_peak 2.0 kW (trained) or 1.5 kW (fit) reopens O3 for A3, the compass edge reads the horizontal field, lava safety (F7) rests on the store law, and the natural-accumulation table is an upper bound at 0.1, 1 and 5 strikes a year.  Run 9 applies reply 13 and the sheet errata v1.5.1: O3 is re-settled (t_burst 120 s at the fit person's 1.5 kW, A3 [0.1667, 0.9992], pick 0.41) and the doorway ring energy is the whole-energy form.  Run 10 applies reviewer reply 14 (section 4, priority 3): the M-Lab 3b numbers CR7, CR8 and CR12 enter as inputs of the new status LAB, and A6.L1, A6.U2 and the new A10L.U2 gain their formulas; each needs a kappa that no one has adopted, so no default window moves (section 10 gives the windows under each scanned kappa).  Runs 1 to 9 are kept as history in sections 0.1 to 0.9 (section 0.9 is run 9 to run 10).  Run 11 applies reviewer reply 15 (answer 1) and the sheet errata v1.5.3: kappa = lambda_L/xi = 2.0 is adopted (type II, window [1/sqrt 2, 5.0]) as a settled owner input of status ASM, so the three edges of run 10 are written by default and A6 and A10 close (section 0.10; the run 10 scenarios are unchanged).

**How to read it.**  A bound is a lower or an upper edge on the dial, an inequality in physical units.  Its status is the weakest status of the inputs it reads (an edge it reads from another dial counts): SRC (every input cited), LAB (run 10: measured by a lab box of this repo, the box report is the source; weaker than SRC, stronger than ASM), ASM (the sheet declared an input ASSUMED, or an owner option supplied it), U (an input marked unverified), or OPEN (the bound needs a decision or a lab number; it carries a question and never enters a window).  The window is [largest lower edge, smallest upper edge].  The pick is the geometric middle.  G6 verdict: OK is a factor of 10 or more, NARROW 2 to 10, KNIFE under 2, EMPTY means the edges cross, ONE-SIDED means an edge is OPEN so no pick exists.  The sheet's edge kinds are shown as [use], [A2], [G4].

**Defaults.**  The default run uses the sheet's own ASSUMED defaults: the O1 owner pick (settled, so no options), O6(c) band (1 to 100 GHz).  O1 to O6 are settled (no options; the picks, E_allow and the band are inputs), so the option table is empty and section 3 only restates the settled items.

## 0. Headline

- **A2 is ONE-SIDED (owner O1).**  Lower edges only: e_1 >= 1e+04 J/kg, r >= 2.  Owner pick e_1 = 4e+05 J/kg, r = 4, e_cap = 1.6e+06 J/kg: margins 40 over the e_1 edge and 2 over the r edge.  Information, not an edge: a 0.1 kg gem holds 4e+04 J at s = 1, that is 1.3 Q12 bursts (30 kJ), and cracks at 1.6e+05 J.  Natural accumulation (section 2, an UPPER bound): at most 3.73e+06 to 7.49e+07 J at 5 strikes a year (a prominent summit), so only a deposit under 2.3 to 47 kg can ever crack from lightning; a tonne needs 21 times the best case.  A deposit gets 0.1 to 1 a year: at most 7.459e+04 to 1.5e+07 J (crossover 0.047 to 9.36 kg).
- **A3: O3 re-settled (reply 13 Q1).**  The burst time is 120 s, the reference power is the fit person's 1500 W sustained, and the owner pick is 0.41.  eta_b is in [0.1667, 0.9992] (NARROW, factor 5.995); geometric middle 0.4081; pick margins 2.46 / 2.44 (low / high), both over the G6 factor 2.  The trained 2.0 kW row is information: lower edge 0.125, low margin 3.28 (section 3).  A12 is deleted (owner O4): a crack dumps the whole store energy as heat.  O2 is settled (a): no dial changes.
- **Store law (IR5 v1.4) holds:** |s_*| <= 1 over a sweep of fields and temperatures, odd in B (residual 0.0e+00), zero at T_c.  Lava stays safe.
- **Windows by dial (default):** A1 [none, 63.04] ONE-SIDED; A2e [1e+04, none] ONE-SIDED; A2r [2, none] ONE-SIDED; A3 [0.1667, 0.9992] NARROW; A4 [1e-07, 0.04471] OK; A4p [5.56e-16, 5.45e-14] OK; A5 [2e+11, 5.73e+12] OK; A6 [1.698, 1.34e+13] OK; A7 [1.39e-06, 0.01] OK; A8 [none, none] UNBOUNDED; A9 [none, none] UNBOUNDED; A10T [none, 275] ONE-SIDED; A10L [none, 0.04998] ONE-SIDED; A11 [1, none] ONE-SIDED.
- **Run 10 (M-Lab 3b, status LAB):** CR12, CR8 and CR7 entered as LAB inputs (kept in run 11).
- **Run 11 (reviewer reply 15, kappa adopted):** kappa = lambda_L/xi = 2 (type II, window [0.7071, 5], margins 2.828 / 2.5; ASM, 'owner with reviewer reply 15') is an input, so A6.L1, A6.U2 and A10L.U2 are written by default at lambda_L = dx, exactly as run 10's scenario at kappa 2 computed them.  **A6 closes: [1.698, 1.34e+13], OK, factor 7.92e+12, solver middle 4.78e+06, margins 2.81e+06 / 2.81e+06 (low / high); binding A6.L1 and A6.U2.**  **A10 lambda_L: [none, 0.04998] m, ONE-SIDED, upper edge A10L.U2 = 0.04998 m (the sheet's 0.05 m to 0.05%); the lower edge (W10b) stays OPEN, so lambda_L has no pick.**  The surgery edge A6.U2 is the numerically smaller upper edge by 7.1e-13 of A6.U1 (negligible).  **Disclosure:** at the adopted point L_ring/xi_0 = 25.13, below the box's 64 to 256, so W_nat is an extrapolation of the independent-domain scaling (variance proportional to L, measured slope 0.99 to 1.02), and R_ring is U.  Section 0.10 and 10.

## 0.1 Run 1 to run 2

Run 1 solved sheet v1.1.  What changed in the solver and why:

1. **IR5 store law.**  v1.1: s_* = B_par / B_c(T), unbounded near T_c, so three bounds (A2e.U2, A2r.U2, A2r.L2) emptied both A2 windows.  v1.4: signed, saturating, amplitude (1 - T/T_c)^(1/2), |s_*| <= 1.  Those three bounds are deleted (their cause is gone), and run 1's scenario 'IR5 clamped' is now the only reading.  Section 6.1 checks the law.
2. **A2a and A2b are one joint window** under e_1 r M_ore <= E_bolt: the three edges, the region, the equal-margin pick and the margins were in section 2 (a new dial A2p carried the product).  Run 4 supersedes this: A2 is one-sided (section 0.3).
3. **Doorway gate is an organisation test** (T_ring < T_pair, n_s >= n_s0/2, W >= W_th, E_surg paid).  Deleted: A6.L2 (thermal energy n_kT k_B T, weaker than every other edge), A6.L3 (the missing organisation test, now in the gate).  A6.L1 is now W_nat (CR12) and OPEN; the bolt flux of run 1 is a reference row only.  New OPEN upper edges A6.U2 (E_surg, CR8) and A6.U3 (W_max, j_c) follow from T7.  A6 is ONE-SIDED, not the [9.1e9, 1.3e13] window of run 1.
4. **A1 is g_M, not alpha_M** (alpha_M = alpha_EM g_M^2).  The leak edge is g_M <= 6.3 at the sheet's quoted k_x = 1e-2 (run 1: alpha_M <= 0.29, the same number); the granite bound is gone from the sheet (run 1 F3 found it did not bound alpha_M).
5. **A7 upper edge moved:** run 1 used k_x <= 1e-2 from R6.1; the sheet now assumes neutral carriers, so the upper edge is the pump (O5, OPEN until an option is chosen) and the leak edge 0.40.  The pick is the middle of the window under each O5 option.
6. **Casting band, hum, light-like speed (O6) are ASSUMED defaults**, so A4 and A5 have windows: A4 [1e-6, 0.14], A5 [2e9, 5.7e12] (run 1: UNBOUNDED and a one-edge window).  A5's lower edge includes the G6 factor 2 as the sheet writes it.
7. **Status changes:** the leak threshold, the 40-tick cadence, lambda_L <= one cell and the hum and band are ASM now (run 1: SRC), so the strict SRC-only table is thinner.
8. **New dial A12 (f_k)** (deleted in run 5, O4); new owner windows for O1, O3, O5, O6; the chiral and doorway bounds are otherwise unchanged.  F5 (direction of the sheet's columns) is closed: the sheet follows the inequality now.

## 0.2 Run 2 to run 3

Run 3 syncs the solver to sheet v1.5.  Two changes; nothing else is touched and nothing is tuned.

1. **A4 (run 2 F3) reads the band bottom.**  The dial is x = omega_0/omega_bot.  Lower edge f_hum/f_bot, upper edge sqrt(1 - beta^2).  Windows: O6(a) [1e-4, 0.1411], middle 3.76e-3 (sheet pick 3.8e-3); O6(b) [0.1, 0.4359], middle 0.209 NARROW (pick 0.21); O6(c) [1e-7, 0.0447], middle 6.7e-5 (pick 6.7e-5).  Only the lower edge moved (it was f_hum/f_cast_ref); the upper edge is unchanged.  The old reference-frequency input no longer enters A4 (run 4 deletes the unused input f_cast_ref).
2. **A1.U1 (run 2 F5) is g_M <= 0.63/sqrt(k_x) at each O5 pick:** 115, 63, 36 at k_x = 3e-5, 1e-4, 3e-4, not at k_x = 1e-2.  The default A1 window therefore has no numeric edge (the old 6.304 is gone).  With the lower edge OPEN (OQ15) the solver verdict is UNBOUNDED (the sheet then said ONE-SIDED; run 4 aligns the sheet to UNBOUNDED).  The pump edge is unchanged (33, 100, 333).  The input k_x_quote is deleted.

A2, A3, A5 (2e9, G6 factor 2 applied once), A6, A7 (1.13e-6 to 0.397) and the IR5 store law agreed with the sheet.  The IR2 f_n change and the pulse affinity term are not in the window solver.

## 0.3 Run 3 to run 4

Run 4 follows owner decision O1 (2026-12-02, reply 12) and the final edit pass.  Nothing is tuned.

1. **A2 is ONE-SIDED.**  Removed: the tonne-ore product edge as a window edge (bounds A2e.U1, A2r.U1, A2p.L1, A2p.U1, the dial A2p), the O1 options (a), (b), (c), the inputs M_ore and the pins, the joint-window region, the equal-margin pick, margin_cube and check_spark_range.  Kept: the lower edges e_1 >= 1e4 J/kg [use] and r >= 2 [use, G6].  The owner pick e_1 = 4e5 J/kg, r = 4, e_cap = 1.6e6 J/kg has margins 40 and 2 over them.  Why the old edge went: energy is conserved, a bolt pumps at most 100 kJ (O5(b)), and a crack releases no more than was pumped in, so no strike makes a deposit a bomb.
2. **Natural-accumulation table (section 2), information only:** bolt pump (100 kJ) x strike rate (5 a year (u)) x retention (7 to 150 years, Neel-Arrhenius at 40 to 43 kT, tau_0 1e-9 s (u)) against e_cap x M for deposits of 1 kg to 1e4 kg.  New inputs e1_pick, r_pick, E_pump_O5b, strike_rate_yr, tau0_s.
3. **Information, not an edge:** a 0.1 kg gem holds 40 kJ, 1.3 Q12 bursts (O1 and O3 agree).
4. **Housekeeping:** the dead input f_cast_ref is deleted; the check_other comment cites N28 (n <= c/v_e); A1 is UNBOUNDED in sheet and solver alike (no edge gives one number by default); A4p carries the label 'route is a G6 knife in spectral width (F9)' wherever its verdict is shown; version labels refreshed; the store-law rows use the owner pick.

## 0.4 Run 4 to run 5

Run 5 applies three owner decisions of 2026-12-02 (sheet and notes already updated; records O2, O3, O4).  Nothing is tuned.

1. **O3 settled (c): a 30 kJ burst from the body alone may take about 60 s.**  t_burst = 60 s is now a settled input (ASM, source 'owner O3'), as e1_pick is for O1.  The O3 options (a), (b), (c) are removed from the option table, the item list and the item titles.  A3 [0.2, 0.9987] (lower edge E_burst/(P_peak_max x 60 s); upper the no-fireball ceiling), factor 5, owner pick 0.45 (geometric middle 0.447), margins 2.25 and 2.22.  The A3 window is no longer ONE-SIDED.  Why: 30 s left a margin of 1.6, below G6's 2.
2. **O4 settled (d): the f_k dial A12 is deleted.**  A crack dumps the whole store energy as heat through P1.  Removed: the dial A12, its bounds A12.L1, A12.U1 and A12.U2, and the f_k sensitivity table; every report line that named A12 as open or sourced.  Why: a snapping crystal moves shards with its elastic strain energy only (about 1e-3 of the store), so no explosive fraction exists to dial.
3. **O2 settled (a): no solver dial changes.**  Slow bolts come from the ring-up tell, slow ordinary payloads and carried knots.  A4p (the slow-air pack check) stays as a recorded G6-knife reference and is labelled as retired by O2.
4. **Other windows:** none changed (the run 4 windows for every other dial are reproduced).

## 0.5 Run 5 to run 6

Run 6 applies owner decision O5 of 2026-12-02 (option (b) with neutral carriers; sheet and notes already updated).  Nothing is tuned.

1. **O5 settled (b), neutral carriers.**  A 1 GJ bolt may pump at most 100 kJ into the magic field, so k_x g_M <= sqrt(1e5/1e9) = 1e-2.  Magic carriers carry no ordinary electric charge, so the R6.1 pin (k_x of 1e-2 to 1e-1 x g_M, charged carriers only) does not apply and k_x is free inside its window.  E_allow = 1e5 J is now a settled input (ASM, source 'owner O5'), as t_burst is for O3.  The O5 options (a), (b), (c) are removed from the option table, the item list and the item titles.  Only O6 keeps options.
2. **A7 [1.13e-6, 0.01]** (as solved in run 6; was [1.13e-6, 0.397] with the pump OPEN; run 8 moves the lower edge, section 0.7): the pump edge at g_M = 1 binds below the leak edge 0.397.  Sheet pick 1e-4 (k_x at g_M = 1), geometric middle 1.06e-4, margins 88.4 / 100 (low / high).
3. **A1 is ONE-SIDED, upper edge 63.04** (was UNBOUNDED).  Both upper edges are read at the k_x pick 0.0001: the leak g_M <= 0.63/sqrt(k_x) gives 63.04 and the pump g_M <= 1e-2/k_x gives 100, so the leak binds.  The lower edge stays OPEN (OQ15).  The edges move with the k_x pick (sensitivity table under A1.U1).
4. **Other windows:** none changed (see the solver output; every other dial reproduces run 5).

## 0.6 Run 6 to run 7

Run 7 applies owner decision O6 of 2026-12-02 (option (c); sheet and notes already updated).  Nothing is tuned.

1. **O6 settled (c).**  Casting band 1 to 100 GHz (f_band_bot = 1e9 Hz, f_band_top = 1e11 Hz), hum f_hum = 100 Hz, light-like beta_ll = 0.999.  The four inputs are settled (ASM, source 'owner O6'), as t_burst is for O3.  The O6 options (a), (b), (c) are removed from the option table, the item list and the item titles.  The option table is now empty: every owner item (O1 to O6) is settled and none keeps options.
2. **A4 [1e-07, 0.04471]** (was [1e-4, 0.1411]), geometric middle 6.69e-05, factor 4.47e+05.  Owner pick 6.7e-05 (omega_0 = 67 kHz), margins 670 / 667 (low / high).
3. **A5 [2e+11, 5.73e+12]** (was [2e9, 5.7e12]), geometric middle 1.07e+12, factor 28.65.  Owner pick 1.1e+12 Hz, margins 5.5 / 5.21 (low / high).  The lower edge is the G6 factor 2 x the band top 100 GHz; the upper edge is the coldest ordinary environment's thermal band, unchanged.
4. **Note:** the band bottom (1 to 6 GHz) is a mixed regime where M3 ray packets need a diffraction spread (sheet A5 line).
5. **Other windows:** none changed (see the solver output; every other dial reproduces run 6).

## 0.7 Run 7 to run 8

Run 8 applies the library's measured inputs (Library 2026-12-02 (window inputs), `responses/2026-12-02-mark1-magic-window-inputs.md`; primary sources named per input in section 8).  No owner decision is involved, the sheet is untouched, and nothing is tuned.  O3 was REOPENED by the new P_peak in this run (history: re-settled in run 9, section 0.8); its t_burst = 60 s stayed and the pick 0.45 was not changed in run 8.

1. **Inputs kept (status SRC now):** E_bolt 1 GJ, I_bolt 30 kA, T_lightning 3e4 K, tau_0 1 ns.  Magnetite tau_0 values span 1e-13 to 1e-7 s in the literature (computed 1.8 ns, Moreno et al. 2024), which shifts n by +-7 at a fixed retention, so a store is better specified by its retention time than by tau_0.

| Input | run 7 | run 8 | status (was) | primary source (via Library 2026-12-02 (window inputs)) |
| --- | --- | --- | --- | --- |
| P_peak_max | 2.5 kW | 2000 W (trained); new P_peak_fit 1500 W | SRC (U) | Spencer and Gastin 2001 Table 2: 31 W/kg over 49 s |
| c_body | 3.5 kJ/(kg K) | 3000 J/(kg K) | SRC (U) | Xu et al. 2022: 2.98 (2.95-3.03) |
| Q_body_max | 1.2 MJ | 7e+05 J (core to 40 C); new Q_body_hard 1e+06 J hard ceiling | SRC (U) | ACSM 2023 heat-illness consensus; 41.5 C cyclists |
| A2e.L2 flux | dT sqrt(pi k rho c/(4t)) | q_cr + the same; q_cr = 1.4e+04 W/m2 (critical flux 11-17 kW/m2) | new SRC | Buschman 1961 Table 1; McAllister et al. 2010 |
| dT_ignite | 330 K | 330 K | SRC (U) | Babrauskas: piloted flaming at a surface 300-365 C |
| A7.L1 field and angle | 65 microtesla x tan 0.5 deg = 0.57 microtesla | H 15-40 microtesla x tan 1 deg = 0.26-0.70 microtesla (edge uses 40) | SRC (U) | ISO 25862:2009; TC 3-25.26 |
| strike_rate_yr | 5 per year (peak) | 5 per year only for a prominent summit; deposit 0.1 to 1 per year | SRC (U); deposit rates U | Eriksson's law (Diendorfer 2010); Hodanish et al. 2019 |
| M_lava_mag | 5e7 kg | 5e7 kg is a small flow; typical eruptions 3e+08-8e+10 kg | SRC (U) | Hawaii Data Book Table 5.19; Yang et al. 2024 |
| remanence anchor | random grains keep half | 0.5 is the ideal Stoner-Wohlfarth ceiling; measured 0.24 median (basalts), 0.10-0.26 (lodestones) | new SRC | Stoner and Wohlfarth 1948; Yang et al. 2024 Table 2; Wasilewski and Kletetschka 1999 |
| Tc_magnetite | 858 K | 858 K for magnetite; titanomagnetite 473-673 K | SRC | Kent et al. 1978 |

2. **A3: O3 reopened (library P_peak).**  Run 8 history, at t_burst = 60 s (upper edge from Q_body_max = 7e+05 J; with the 1e+06 J hard ceiling it would be 0.99889):

- A3 at P_peak 2.0 kW (trained): eta_b in [0.25, 0.9992], factor 3.997, geometric middle 0.4998; margins of the pick 0.45: 1.8 (low) / 2.22 (high); burst time for a margin of 2 at the geometric middle (window factor 4): 60.05 s.
- A3 at P_peak 1.5 kW (fit): eta_b in [0.3333, 0.9992], factor 2.998, geometric middle 0.5771; margins of the pick 0.45: 1.35 (low) / 2.22 (high); burst time for a margin of 2 at the geometric middle (window factor 4): 80.06 s.

   The pick did not clear the G6 margin of 2 on the low side under either value (1.8 and 1.35); the decision went back to the owner and is settled in run 9 (section 0.8).  Body-only delivery at eta 0.45 before the heat cap is 0.57 MJ (was 0.98 MJ); upper edge 0.9992 (was 0.9987); 1 MJ now warms 70 kg 4.76 K (was 4.08).
3. **A2e.L2 gains the surface-loss term.**  The ignition flux at 10 s is 32.0 kW/m2 without q_cr and 46.0 kW/m2 with it (measured: 50 kW/m2 at 9.7 s, dry poplar).  The A2e edge L2 moves from 640.7 to 920.7 J/kg; it stays far below A2e.L1, so the A2 edges and the owner pick are unchanged.
4. **A7 [1.39e-06, 0.01]** (was [1.13e-6, 0.01]).  A compass responds to the horizontal field H = 15 to 40 microtesla, not the 65 microtesla total; at about 1 degree the twitch needs 0.26 to 0.70 microtesla.  The edge stays an edge of order 1e-6 and uses the worst case H = 40: 1.39e-06 (at H = 15 it would be 5.22e-07).  Geometric middle 0.000118, margins of the pick 1e-4: 71.8 / 100; the solver middle now sits 18% above the sheet's hand pick (the pick is still inside the window).
5. **Natural accumulation (section 2) is recomputed at 0.1, 1 and 5 strikes a year and is an UPPER bound.**  5 a year holds only for a prominent summit; a deposit gets 0.1 to 1.  Also the bolt's magic field is about eps_x times its ordinary field, far below the gem-class B_c0, so a bolt cannot passively write a gem-class store (B_c0 4800 T against 6e-05 T at 1 cm from the channel, 8e+07 times).
   - 0.1 a year: accumulation 7.459e+04 to 1.5e+06 J; crossover deposit 0.0466 to 0.936 kg.
   - 1 a year: accumulation 7.46e+05 to 1.5e+07 J; crossover deposit 0.466 to 9.36 kg.
   - 5 a year: accumulation 3.73e+06 to 7.49e+07 J; crossover deposit 2.33 to 46.8 kg.
6. **Remanence anchor.**  0.5 is the ideal Stoner-Wohlfarth ceiling (non-interacting uniaxial single-domain grains); measured Mrs/Ms is 0.24 median in basalts (0.12-0.78, n 17) and 0.1-0.26 in lodestones.
7. **F7 rewritten** (section 4): lava safety rests on the store law, not on flow size.  Typical eruptions hold 3e+08 to 8e+10 kg of magnetite, 0.78 to 208 GJ at s = 1; the real carrier is titanomagnetite (Curie often 200-400 C).
8. **Other windows:** none changed (A1, A2, A4, A5, A6, A8 to A11 reproduce run 7; A2e.L2 moved but is not binding).  Statuses: U became SRC for P_peak_max, P_peak_min, c_body, Q_body_max, dT_ignite, theta_compass, strike_rate_yr, tau0_s, I_bolt, T_lightning, M_lava_mag; A3.U1 is now fully SRC.  Still U: t_ignite, k_rho_c_wood, A_contact, f_transfer, V_cast, the deposit strike rates and the rest of Bucket B.

## 0.8 Run 8 to run 9

Run 9 applies the sheet errata v1.5.1 (reply 13 Q1 and Q3, record section 19).  No other input moves and nothing is tuned.

1. **O3 re-settled.**  t_burst 60 -> 120 s; the reference power is the fit person's 1500 W (A3.L1 reads P_peak_fit; run 8 read the trained 2000 W, kept as an information row); the pick 0.45 -> 0.41.  A3 was [0.25, 0.9992] (factor 3.997, margins 1.8 / 2.22); it is now [0.1667, 0.9992], factor 5.995, geometric middle 0.4081, margins 2.46 / 2.44 (low / high).  The label 'reopened' is removed: O3 is settled again.

| A3 item | run 8 | run 9 |
| --- | --- | --- |
| t_burst | 60 s (ASM, owner O3 (c), 2026-12-02) | 120 s (ASM, owner O3 re-settled) |
| reference P_peak | 2.0 kW (trained) | 1500 W (fit person); the trained 2.0 kW row gives [0.125, 0.9992], information |
| lower edge | 0.25 | 0.1667 |
| upper edge | 0.9992 | 0.9992 |
| pick | 0.45 | 0.41 |
| margins of the pick (low / high) | 1.8 / 2.22 (O3 reopened) | 2.46 / 2.44 (settled) |

2. **E_pair is the whole-energy form** (errata 3): E_pair(W) = Phi_0M^2 W^2/(2 L_ring), zero at W = 0, no mask; what a debit can draw is E_pair(W) - E_pair(W_th); W_max = floor(L_ring j_c A_wire/Phi_0M).  The solver's bounds that read the ring energy, A6.U1 (W_human, all of E_src in ring flux) and A6.U2 ((W_th Phi_0M)^2/(2 L_ring) + K_rim L_rim <= E_src), were already written in the whole-energy form, so no window moves (1.698 to 1.34e+13 reproduces run 8).  The helper e_pair now returns the whole energy; e_pair_drawable returns the difference; w_max is new.  A6.U3 stays OPEN (j_c and the wire section have no sourced value; the sheet's illustration with (u) inputs, 3.86e-7 H, 1e10 A/m2, 1 mm2, gives W_max = 1.87e+12).

3. **Other windows:** none changed (A1, A2, A4, A5, A6, A7, A8 to A11 reproduce run 8).

## 0.9 Run 9 to run 10

Run 10 applies reviewer reply 14 section 4, priority 3: feed the M-Lab 3b Bucket C numbers into the window solver.  No owner decision, the sheet is untouched, nothing is tuned.

1. **New input status LAB** (measured by a lab box, the report is the source: `lab/results/magicL/M3/3b_report.md`; weaker than SRC, stronger than ASM, stronger than U).  The weakest-status rule ranks SRC, LAB, ASM, U.  The 3b report's sceptic (named in reply 14) is not in the repo; the numbers are the report's own, with the uncertainties it states (section 10.1).

2. **New inputs (LAB):** cr12_C = 0.1096, cr12_g_min = 10.4, the CR7 border factors and the CR8 tube energies at the seven scanned kappa (section 10.1).  cr12_z = 3.3 is SRC (the 99.9% point of a normal).

3. **A6.L1 (W_nat, CR12)** reads W_nat = 3.3 sqrt(C (L_ring/xi_0)/g) with xi_0 = lambda_L/kappa; **A6.U2 (surgery, CR8)** solves (W Phi_0M)^2/(2 L_ring) + W t L_rim <= E_src with t = eps_1(kappa) Phi_0M^2/(mu_M0 lambda_L^2) and L_rim = 2 pi R_ring; **A10L.U2 (CR7)** is f(kappa) lambda_L <= dx.  All three need kappa and lambda_L: the sheet adopts neither (F-D3, W10b), so they stay OPEN by default (no window moves) and carry the inputs that are measured.  A scenario that adopts a scanned kappa and a lambda_L (status ASM, 'not adopted') evaluates them; nothing is interpolated between the scanned kappa.

4. **Other windows:** none changed (every dial reproduces run 9).  CR9 has no dial that reads it (section 10.5).

## 0.10 Run 10 to run 11

Run 11 applies reviewer reply 15 (answer 1) and the sheet errata v1.5.3 (record section 21).  No lab number is new, nothing is interpolated or tuned.

1. **kappa is an input.**  `kappa_adopt` = 2, status ASM, source 'owner with reviewer reply 15'.  The window [0.7071, 5] is two more inputs (`kappa_II_lo`, LAB: the type I / type II boundary the box measured at 0.707102; `kappa_hi`, ASM: the reply's upper edge, given without a derivation).  The pick is inside with margins 2.828 (low) and 2.5 (high), both over the G6 factor 2; the geometric middle of the window is 1.88, the owner's pick is 2.  kappa is a dial of the sheet (A13) and an input here, not a solved window, because both edges are reasons given by theory and the reply, not bounds read from cases.

2. **lambda_L = dx is an input of the three edges.**  `lambda_L_cells_adopt` = 1 (ASM) repeats run 10's scenario value: the three edges are evaluated at the sheet's upper edge of lambda_L.  lambda_L stays a dial (A10L) with its lower edge OPEN (W10b), so it gets no pick.

3. **What moved.**  A6: ONE-SIDED [none, 1.34e+13] in run 10 becomes [1.698, 1.34e+13] OK: the lower edge A6.L1 (W_nat, CR12, status U) is written, and A6.U2 (surgery, CR8) is written and is negligible (it lowers the upper edge by 7.1e-13 of A6.U1, so it is the numerically binding id).  A10 lambda_L: the upper edge moves from the sheet's 0.05 m (A10L.U1) to 0.04998 m (A10L.U2, CR7), 0.05% tighter; the lower edge stays OPEN.  Every other dial reproduces run 10.

4. **The run 10 scenarios are unchanged.**  Section 10's tables are computed by overrides, so their rows (including kappa = 2, lambda_L = dx) are the same numbers as in run 10; the default now equals that row.

## 1. Windows

| Dial | min | max | max/min | pick (middle; A2: owner pick) | G6 verdict | binding lower | binding upper | sheet pick | sheet pick margins (low / high) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 g_M = q_M/e (alpha_M = alpha_EM g_M^2) | none | 63.04 | none | none | ONE-SIDED | - | A1.U1 | none | - |
| A2e e_1 (J/kg), store energy per kg at s = 1 | 1e+04 | none | none | 4e+05 | ONE-SIDED | A2e.L1 | - | 4e+05 | 40 / no upper edge |
| A2r r = e_cap / e_1 (cracking ratio) | 2 | none | none | 4 | ONE-SIDED | A2r.L1 | - | 4 | 2 / no upper edge |
| A3 eta_b (field watts per fuel watt at sigma = 1) | 0.1667 | 0.9992 | 5.995 | 0.4081 | NARROW | A3.L1 | A3.U1 | 0.41 | 2.46 / 2.44 |
| A4 x = omega_0,air / omega_bot (default air; omega_bot = band bottom) | 1e-07 | 0.04471 | 4.47e+05 | 6.69e-05 | OK | A4.L1 | A4.U1 | 6.7e-05 | 670 / 667 |
| A4p delta = 1 - omega_0/omega of a slow-air pack pulse (O2 knife check, not a sheet dial) | 5.56e-16 | 5.45e-14 | 98.01 | 5.51e-15 | OK (route is a G6 knife in spectral width (F9); retired by O2) | A4p.L1 | A4p.U1 | none | - |
| A5 f_max (Hz), bandwidth of the low-pass on sources | 2e+11 | 5.73e+12 | 28.65 | 1.07e+12 | OK | A5.L3 | A5.U1 | 1.1e+12 | 5.5 / 5.21 |
| A6 W_th (flux quanta of a doorway ring) | 1.698 | 1.34e+13 | 7.92e+12 | 4.78e+06 | OK | A6.L1 | A6.U2 | none | - |
| A7 k_x (eps_x = k_x g_M) | 1.39e-06 | 0.01 | 7180 | 0.000118 | OK | A7.L1 | A7.U1 | 0.0001 | 71.8 / 100 |
| A8 g_chi (J s), g_Q (J/m^3) | none | none | none | none | UNBOUNDED | - | - | none | - |
| A9 K p (J), chiral stiffness times pitch | none | none | none | none | UNBOUNDED | - | - | none | - |
| A10T T_pair (K), condensate pairing temperature | none | 275 | none | none | ONE-SIDED | - | A10T.U1 | none | - |
| A10L lambda_L (m), London screening length | none | 0.04998 | none | none | ONE-SIDED | - | A10L.U2 | none | - |
| A11 tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n | 1 | none | none | none | ONE-SIDED | A11.L1 | - | none | - |

Units: A1: 1; A2e: J/kg; A2r: 1; A3: 1; A4: 1; A4p: 1; A5: Hz; A6: 1; A7: 1; A8: J s; A9: J; A10T: K; A10L: m; A11: s.  A7's sheet pick 1e-4 is the k_x pick (g_M = 1); its margins are read against the settled O5 pump edge 1e-2.  A1's upper edges are read at that k_x pick; its lower edge is OPEN.  A2 rows are ONE-SIDED by decision (O1): the pick is the owner's and its margins are over the lower edges only.  A3's sheet pick 0.41 is the owner pick of O3 (re-settled, reply 13 Q1); its margins are over 2 on both sides (section 3).  A4p is not a sheet dial: its wide window is a knife in spectral width (F9), kept as a recorded reference and retired by O2.

### 1.1 Strict windows (only fully sourced bounds, status SRC)

| Dial | min | max | max/min | verdict | lower from | upper from |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | none | none | none | UNBOUNDED | - | - |
| A2e | none | none | none | UNBOUNDED | - | - |
| A2r | 2 | none | none | ONE-SIDED | A2r.L1 | - |
| A3 | none | 0.9992 | none | ONE-SIDED | - | A3.U1 |
| A4 | none | none | none | UNBOUNDED | - | - |
| A4p | none | none | none | UNBOUNDED (route is a G6 knife in spectral width (F9); retired by O2) | - | - |
| A5 | 30 | none | none | ONE-SIDED | A5.L1 | - |
| A6 | none | none | none | UNBOUNDED | - | - |
| A7 | none | none | none | UNBOUNDED | - | - |
| A8 | none | none | none | UNBOUNDED | - | - |
| A9 | none | none | none | UNBOUNDED | - | - |
| A10T | none | none | none | UNBOUNDED | - | - |
| A10L | none | none | none | UNBOUNDED | - | - |
| A11 | 0.025 | none | none | ONE-SIDED | A11.L0 | - |

Dials with a fully sourced edge: A2r (lower), A3 (upper), A5 (lower), A11 (lower).  Every other edge reads a sheet-ASSUMED or unverified number.

### 1.2 Sheet picks against the solved windows (all owner items settled; no options)

| Item | Dial | sheet pick | solver pick | min | max | inside? |
| --- | --- | --- | --- | --- | --- | --- |
| settled | A2e | 4e+05 | - | 1e+04 | none | one-sided by decision: no upper edge to be inside |
| settled | A2r | 4 | - | 2 | none | one-sided by decision: no upper edge to be inside |
| settled | A3 | 0.41 | 0.4081 | 0.1667 | 0.9992 | yes; solver pick differs by 0.5 % |
| settled | A4 | 6.7e-05 | 6.69e-05 | 1e-07 | 0.04471 | yes; solver pick differs by 0.2 % |
| settled | A5 | 1.1e+12 | 1.07e+12 | 2e+11 | 5.73e+12 | yes; solver pick differs by 2.8 % |
| settled | A7 | 0.0001 | 0.000118 | 1.39e-06 | 0.01 | yes; solver pick differs by 15.3 % |

## 2. A2 one-sided (owner O1) and the natural-accumulation check

A2 has lower edges only (owner decision O1, settled 2026-12-02).  Each edge is read from the bounds in section 5:

| Edge | Inequality | Value | Status | Owner pick | Margin |
| --- | --- | --- | --- | --- | --- |
| e_1 floor [use] | e_1 >= E_spark / m_gem | 1e+04 J/kg | ASM | 4e+05 J/kg | 40 |
| r floor [use, G6] | r >= G6 factor | 2 | SRC | 4 | 2 |
| upper edge | none (O1) | - | - | - | - |

**A2 report line:** A2 ONE-SIDED, lower edges e_1 >= 1e+04 J/kg and r >= 2; owner pick e_1 = 4e+05, r = 4, e_cap = 1.6e+06 J/kg; margins 40 and 2; inside = True.

**Why there is no upper edge.**  The old edge e_1 r M_ore <= E_bolt asked that a fully charged tonne of ore never exceed a bolt.  C146 forbids runaway.  (i) No runaway: a crack releases at most the energy pumped in, as heat through P1 and fragment motion through P3, and it pumps no neighbour store beyond that neighbour's own input.  (ii) One bolt pumps at most 100 kJ (O5(b)), so no strike charges any deposit to a bomb; the table below is the check.  Real anchor: lodestones are lightning-magnetised magnetite ore (Wasilewski and Kletetschka 1999).  Random-grain remanence: 0.5 is the IDEAL Stoner-Wohlfarth ceiling (non-interacting uniaxial single-domain grains, Stoner and Wohlfarth 1948); measured Mrs/Ms is 0.24 median in basalts (0.12-0.78, Yang et al. 2024) and 0.10-0.26 in lodestones (Library 2026-12-02 (window inputs)).

**Information, not an edge: the gem at the pick.**

| Quantity | Value |
| --- | --- |
| energy of a 0.1 kg gem at s = 1 | 4e+04 J |
| Q12 bursts (30 kJ) held at s = 1 | 1.3 |
| crack energy of the 0.1 kg gem | 1.6e+05 J |
| Q12 bursts at the crack | 5.3 |
| e_1 against TNT (4.6 MJ/kg) and wood (16 MJ/kg) | 12 and 40 times weaker (C10 holds) |

**Natural accumulation (information, not an edge; an UPPER bound).**  Stored energy that lightning can build up in one deposit is at most E rate tau: E = 1e+05 J per strike (O5(b)), 5 strikes a year (a prominent summit only; a single deposit gets 0.1 to 1, so the three tables below use 0.1, 1 and 5), retention tau = tau_0 exp(E_b/kT) = 7.46 to 150 years at 40 to 43 kT with tau_0 = 1e-09 s (SRC, but published values span 1e-13 to 1e-7 s).  At 5 a year that is 3.73e+06 to 7.49e+07 J whatever the deposit's size, because one bolt strikes one deposit.  A deposit of mass M cracks only if e_cap M = 1.6e+06 M J is below it.

At 5 strikes a year (a prominent summit): accumulation 3.73e+06 to 7.49e+07 J; crossover deposit 2.33 to 46.8 kg.

| Deposit (kg) | crack energy e_cap M (J) | crack / accumulation (short tau) | crack / accumulation (long tau) | years to crack (short tau) | years to crack (long tau) | s after one strike |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1.6e+06 | 0.429 | 0.0214 | 4.18 | 3.23 | 0.5 |
| 3 | 4.8e+06 | 1.29 | 0.0641 | never | 9.92 | 0.289 |
| 10 | 1.6e+07 | 4.29 | 0.214 | never | 36 | 0.158 |
| 30 | 4.8e+07 | 12.9 | 0.641 | never | 153 | 0.0913 |
| 100 | 1.6e+08 | 42.9 | 2.14 | never | never | 0.05 |
| 300 | 4.8e+08 | 129 | 6.41 | never | never | 0.0289 |
| 1000 | 1.6e+09 | 429 | 21.4 | never | never | 0.0158 |
| 3000 | 4.8e+09 | 1.29e+03 | 64.1 | never | never | 0.00913 |
| 10000 | 1.6e+10 | 4.29e+03 | 214 | never | never | 0.005 |

At 1 strikes a year (a single deposit): accumulation 7.46e+05 to 1.5e+07 J; crossover deposit 0.466 to 9.36 kg.

| Deposit (kg) | crack energy e_cap M (J) | crack / accumulation (short tau) | crack / accumulation (long tau) | years to crack (short tau) | years to crack (long tau) | s after one strike |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1.6e+06 | 2.15 | 0.107 | never | 16.9 | 0.5 |
| 3 | 4.8e+06 | 6.44 | 0.32 | never | 57.9 | 0.289 |
| 10 | 1.6e+07 | 21.5 | 1.07 | never | never | 0.158 |
| 30 | 4.8e+07 | 64.4 | 3.2 | never | never | 0.0913 |
| 100 | 1.6e+08 | 215 | 10.7 | never | never | 0.05 |
| 300 | 4.8e+08 | 644 | 32 | never | never | 0.0289 |
| 1000 | 1.6e+09 | 2.15e+03 | 107 | never | never | 0.0158 |
| 3000 | 4.8e+09 | 6.44e+03 | 320 | never | never | 0.00913 |
| 10000 | 1.6e+10 | 2.15e+04 | 1.07e+03 | never | never | 0.005 |

At 0.1 strikes a year (a single deposit): accumulation 7.459e+04 to 1.5e+06 J; crossover deposit 0.0466 to 0.936 kg.

| Deposit (kg) | crack energy e_cap M (J) | crack / accumulation (short tau) | crack / accumulation (long tau) | years to crack (short tau) | years to crack (long tau) | s after one strike |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1.6e+06 | 21.5 | 1.07 | never | never | 0.5 |
| 3 | 4.8e+06 | 64.4 | 3.2 | never | never | 0.289 |
| 10 | 1.6e+07 | 215 | 10.7 | never | never | 0.158 |
| 30 | 4.8e+07 | 644 | 32 | never | never | 0.0913 |
| 100 | 1.6e+08 | 2.15e+03 | 107 | never | never | 0.05 |
| 300 | 4.8e+08 | 6.44e+03 | 320 | never | never | 0.0289 |
| 1000 | 1.6e+09 | 2.15e+04 | 1.07e+03 | never | never | 0.0158 |
| 3000 | 4.8e+09 | 6.44e+04 | 3.2e+03 | never | never | 0.00913 |
| 10000 | 1.6e+10 | 2.15e+05 | 1.07e+04 | never | never | 0.005 |

These tables are an UPPER bound.  They credit every strike with the full 100 kJ of O5(b), but the bolt's magic field is about eps_x = k_x g_M = 0.0001 times the ordinary field.  At 1 cm from a 30 kA channel the ordinary field is 0.6 T, so the magic field is 6e-05 T, against the gem-class B_c0 of 4800 T (8e+07 times more): a bolt cannot passively write a gem-class store, so real accumulation is far below the table.  (Library 2026-12-02 (window inputs): a deposit tens of metres across catches 0.1 to 1 strike a year, 5 only a prominent summit.)

**Key numbers (5 a year, the highest rate).**  The crossover deposit (the largest that can ever crack naturally) is 2.33 kg at the short retention and 46.8 kg at the long one; any deposit under 0.0625 kg cracks in one strike, releasing at most the 100 kJ put in.  Smaller deposits crack sooner: a 1 kg deposit in 4.18 to 3.23 years.  A tonne of ore holds 1.6e+09 J at its crack, 21.4 times the best-case accumulation (7.49e+07 J), so it never cracks naturally.  The smallest-deposit reading of 'smallest deposit that could crack within the retention time' is the 1 kg row; the crossover mass is the size limit above which none can.

## 3. Owner items: all settled (no options)

O1 (section 2), O2, O3, O4, O5 and O6 are settled, so no owner item has options and the option table is empty.  O3 (re-settled, reply 13 Q1): t_burst = 120 s is an input (ASM, owner); A3 is [0.1667, 0.9992] at the fit person's 1.5 kW, pick 0.41 (was [0.2, 0.9987] at 2.5 kW and 60 s, then 60 s and 2.0 kW with the label reopened; history in sections 0.4 and 0.7).  O2 (a) and O4 (d) change no solver dial; A12 is deleted.  O5 (b), neutral carriers: E_allow = 100 kJ is an input, A7 is [1.39e-06, 0.01], pick 0.0001; A1 upper edge 63.04.  O6 (c): band 1 to 100 GHz, hum 100 Hz, light-like 0.999 c are inputs (ASM, owner); A4 is [1e-07, 0.04471], pick 6.7e-05; A5 is [2e+11, 5.73e+12], pick 1.1e+12.

Settled items (the record of each decision):

- **O1**: gem energy class: e_1 = 4e5 J/kg, r = 4, no cap on ore deposits (2026-12-02)
- **O2**: slow bolts: option (a), no solver dial changes; A4p stays a recorded G6-knife reference (2026-12-02)
- **O3**: body burst time: re-settled (reply 13 Q1, errata 6): a 30 kJ burst may take about 120 s at the fit person's 1.5 kW, so A3 [0.1667, 0.9992], pick 0.41 (2026-12-03; was 60 s and 0.45 on 2026-12-02)
- **O4**: cracked store: option (d), no dial; a crack dumps the whole store energy as heat, A12 is deleted (2026-12-02)
- **O5**: lightning pump: option (b) with neutral carriers, E_allow = 100 kJ, k_x g_M <= 1e-2, k_x free in its window, pick 1e-4 (2026-12-02)
- **O6**: casting band 1 to 100 GHz, hum 100 Hz, light-like 0.999 c, so A4 [1e-7, 0.0447] pick 6.7e-5 (67 kHz), A5 [2e11, 5.73e12] pick 1.1e12 Hz (2026-12-02)

A3: O3 re-settled (reply 13 Q1).  The owner and the reviewer took the fit person's sustained power as the reference: a fit adult delivers 1.5 kW for 120 s (Spencer and Gastin 2001: 31 W/kg over 49 s is a trained runner's figure, 2.0 kW at 70 kg, kept as information).  t_burst = 120 s is ASM (an owner input); Q_body_max is 7e+05 J (core to 40 C), so the upper edge is 0.9992 (with the 1e+06 J hard ceiling it would be 0.99889).  Under both values:

| P_peak | lower edge | upper edge | factor | geometric middle | margin of pick 0.41 (low / high) |
| --- | --- | --- | --- | --- | --- |
| 1.5 kW (fit, reference) | 0.1667 | 0.9992 | 5.995 | 0.4081 | 2.46 / 2.44 |
| 2.0 kW (trained, information) | 0.125 | 0.9992 | 7.994 | 0.3534 | 3.28 / 2.44 |

A3 at P_peak 1.5 kW (fit, reference): window [0.1667, 0.9992], lower 0.1667, margins 2.46 / 2.44.

A3 at P_peak 2.0 kW (trained, information): window [0.125, 0.9992], lower 0.125, margins 3.28 / 2.44.

The pick 0.41 clears the G6 margin of 2 on both sides at the reference power (2.46 low, 2.44 high; the sheet says 2.4 each side), and the old pick 0.45 and edges [0.2, 0.9987] are superseded (errata 6).  Earlier readings are history: 10 s needed eta_b >= 1.2 (EMPTY), 30 s gave [0.4, 0.9987] (factor 2.5), 60 s at 2.0 kW gave [0.25, 0.9992] with the pick 0.45 under margin 2 (run 8).  The window is ASM (t_burst is an owner input); its upper edge is SRC.

O5 reading (settled (b), neutral carriers): the pump bounds k_x g_M <= 1e-2, not g_M: for A1 it matters only through the k_x pick (table under A1.U2 in section 5).  Magic carriers are neutral, so the R6.1 pin (k_x of 1e-2 to 1e-1 x g_M, charged carriers only) does not apply.  The sheet pick 1e-4 is inside A7 with the margins in section 1.

O6 reading (settled (c)): the solver's middles for A4 and A5 match the sheet's hand picks (section 1.2).  The band-bottom reading (run 2 F3) is the sheet's own.  The band bottom (1 to 6 GHz) is a mixed regime where M3 ray packets need a diffraction spread (sheet A5 line).

## 4. Findings for the owner (each is arithmetic on the inputs, not a choice)

**F1. A2 is one-sided by decision (O1).**  Only lower edges remain (e_1 >= 1e+04 J/kg, r >= 2); the owner pick has margins 40 and 2.  The old product edge depended on an assumed tonne of ore and ignored that a bolt pumps at most 100 kJ.  A 0.1 kg gem holds 1.3 Q12 bursts, so O1 and O3 agree (information).

**F2. Natural accumulation caps what lightning can charge (an upper bound).**  At most 3.73e+06 to 7.49e+07 J builds up in one deposit at 5 strikes a year (a prominent summit; a deposit gets 0.1 to 1 a year: 7.459e+04 to 1.5e+07 J, section 2); only deposits under 2.33 to 46.8 kg can crack naturally, and each releases no more than was pumped in.  The inputs of the check are sourced or assumed (strike rate and tau_0 SRC with the caveats in section 2, deposit rates U, O5(b) ASM); a 10-fold rate or a 1e3-fold tau_0 changes the crossover mass proportionally and never makes a tonne crack at a tonne's crack energy 1.6e+09 J unless the accumulation reaches about 21 times the best case.

**F3. A4 now reads the band bottom (sheet v1.5, closes run 2 F3).**  The dial is x = omega_0/omega_bot.  In absolute omega_0 the same window is [f_hum, f_band_bot sqrt(1 - beta^2)] (Hz):

| Item | window (Hz) | factor | G6 verdict | middle (Hz) | dial factor | dial middle x |
| --- | --- | --- | --- | --- | --- | --- |
| O6 (settled) | [100, 4.47e+07] | 4.47e+05 | OK | 6.687e+04 | 4.47e+05 | 6.69e-05 |

The window is wide (factor 4.47e+05).  The two columns agree: the dial and the absolute window are the same window.  (History: under the old O6(b) band, kilometre wavelengths, the window was NARROW, a factor 4.4.)

**F4. The old A6 window [9.1e9, 1.3e13] is gone, honestly.**  Its lower edge was the raw flux of a bolt, which the organisation gate (i) makes irrelevant: every G4 environment fails gate (i) at T_pair < 275 K (section 6.2).  The true lower edge W_nat (CR12) is OPEN until M-Lab 3b.  Two upper edges the sheet's A6 row does not list follow from T7: surgery (A6.U2, CR8) and the wire's critical current (A6.U3, B9).  The human-ring edge 1.34e+13 is an upper bound that the surgery cost only lowers.

**F5. A1's upper edges are read at the k_x pick (sheet v1.5, O5 settled).**  At the pick k_x = 1e-4 the leak edge g_M <= 0.63/sqrt(k_x) is 63 and the pump edge g_M <= sqrt(E_allow/E_bolt)/k_x is 100, so the leak binds and A1 is ONE-SIDED with upper edge 63.04.  At k_x = 3e-5 the pair is 115 and 333, at 3e-4 it is 36.4 and 33.3 (table under A1.U1).  The lower edge needs p_ref (OQ15) and stays OPEN.

**F6. Quoted ambient-charge numbers are T near 0 values.**  The sheet's s = 1.5e-7 (65 microtesla) and 8e-4 (0.35 T) for a gem class are the target at T = 0.  Over temperature the unlimited target peaks near T_c at 8.9e-05 and 0.0065; the passive limiter (independent of T) holds s to 2.7e-08 and 0.00015.  Still harmless: at most 8.506 J in 1e3 kg of gem-class ore.  The sheet should say 'at T well below T_c' or quote the limiter value.

**F7. Lava safety rests on the store law, not on flow size.**  A passively written store never exceeds |s| = 1 (largest |s_*| over the sweep, with titanomagnetite Curie points of 473 to 673 K as well, is 1), below the crack point s = sqrt(r) = 2, and releases only by slow leak (retention 7.46 to 150 years at 40 to 43 kT), so no flow can crack or run away.  But a large flow cooling in a strong (0.35 T) regional field becomes a saturated, low-density natural store holding 0.7-200 GJ in total (typical eruptions of 3e+08 to 8e+10 kg of magnetite at e_1 = 2.6 J/kg and s = 1 give 0.78 to 208 GJ, 0.78 to 208 bolts; the small flow of 5e+07 kg holds 1.3e+08 J) (a world feature to report to the owner, not a hazard).  The old text said lava was safe even without the limiter; that holds only for small flows (below about 7e6 m3).  The real carrier is titanomagnetite (Curie often 200-400 C), not magnetite (585 C); in a planetary field (65 microtesla) with the law and limiter the small flow holds 33.16 J.

**F8. Windows that stay OPEN after the sheet's updates:** A1 lower (OQ15), A6's lower and surgery edges were OPEN until run 11 and are now written at kappa = 2.0 and lambda_L = dx (section 0.10; the trapped-flux half of W_nat is F11), A8 (W8), A9 (W9, OQ34), A10 T_pair lower (W10) and lambda_L lower (W10b), A11 upper (W11).  None is tuned; each names its question.

**F9. O2 knife confirmed.**  The slow-air cutoff pack needs omega_0/omega held to a width of 5.4e-14 (486 double-precision units); a spectrum that narrow is a pulse of 2.95e+09 s at 1000 Hz; 2.95e+06 s at 1e+06 Hz; 2.95e+03 s at 1e+09 Hz (49 minutes at 1 GHz).  G6 rules it out, as the sheet says; owner O2 (a) retires the route and A4p stays only as a recorded reference.

**Automatic flags from the default windows:** A3 NARROW 5.995.  A4p reads OK only as a width in delta: route is a G6 knife in spectral width (F9); retired by O2.

## 5. Every bound, with its source

### A1  g_M = q_M/e (alpha_M = alpha_EM g_M^2)

Sheet row: A1: ring-up 0.2-1 s [use]; leak [A2]; pump [G4]; pick none.  Window (default): [none, 63.04] 1; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1.L1 | lower | [use] | ring-up time = stored energy / source power in [0.2, 1] s; R_rad(g_M) needs p_ref and the casting band | OPEN | OPEN | C183, C169 (ring-up 0.2-1 s) | sheet A1, P2, IR7 | - |
| A1.U1 | upper | [A2] | k_x^2 g_M^4 / (16 pi^2) <= leak_max: g_M <= 0.63 / sqrt(k_x); read at the k_x pick (sheet A7 pick 1e-4: 63) | 63.04 | ASM | C189 scale, D6 (the light leak) | sheet A1 (v1.5: 0.63/sqrt(k_x) at the k_x pick), T3; leak threshold ASSUMED (C189 scale) | leak_max, k_x_pick |
| A1.U2 | upper | [G4] | the pump k_x^2 g_M^2 E_bolt <= E_allow bounds the product eps_x = k_x g_M, so it reaches g_M only through the k_x pick: g_M <= sqrt(E_allow/E_bolt) / k_x, read at the k_x pick (table) | 100 | ASM | C146, G4: no runaway in a lightning bolt (owner O5 settled) | sheet A1, A7; O5 settled | E_allow, E_G4_bolt, k_x_pick |

Open question for A1.L1: OQ15: the brain's source normalisation p_ref (Q2.1 gives the order only); the casting band is now the ASSUMED default of O6 but p_ref is still open.

Sensitivity for A1.U1 (a table, not a bound):

| k_x | value | g_M <= leak edge | g_M <= pump edge, E_allow 1 kJ | 100 kJ (settled O5) | 10 MJ |
| --- | --- | --- | --- | --- | --- |
| k_x 3e-5 | 3e-05 | 115 | 33.3 | 333 | 3.33e+03 |
| k_x pick (A7) | 0.0001 | 63 | 10 | 100 | 1e+03 |
| k_x 3e-4 | 0.0003 | 36.4 | 3.33 | 33.3 | 333 |
| compass floor | 1.13e-06 | 593 | 885 | 8.85e+03 | 8.85e+04 |

### A2e  e_1 (J/kg), store energy per kg at s = 1

Sheet row: A2 one-sided: e_1 >= E_spark/m_gem [use]; no upper edge (O1); pick 4e5.  Window (default): [1e+04, none] J/kg; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (J/kg) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A2e.L1 | lower | [use] | a held gem of at most m_gem holds a 1 kJ spark at s = 1: e_1 >= E_spark_min / m_gem | 1e+04 | ASM | reply 11 section 2 (a spark costs kJ to 100 kJ) | sheet A2 (e_1 >= 1e4 J/kg) | E_spark_min, m_gem |
| A2e.L2 | lower | [use] | heat delivered by contact in t_ignite at the ignition flux q = q_cr + dT sqrt(pi k rho c / (4 t)) (q_cr about 14 kW/m2, run 8): e_1 m_gem f_transfer >= q A t  (weaker than A2e.L1, shown so the case is not lost) | 920.7 | U | reply 11 section 2 (a contact gem lights wood within seconds) | thermal-slab ignition time (Carslaw and Jaeger; Babrauskas, Ignition Handbook), critical flux q_cr (Library 2026-12-02 (window inputs), Buschman 1961 and McAllister et al. 2010), wood properties k rho c and t_ignite (u) | t_ignite, k_rho_c_wood, dT_ignite, A_contact, f_transfer, q_cr_wood, m_gem |

### A2r  r = e_cap / e_1 (cracking ratio)

Sheet row: A2 one-sided: r >= 2 [use, G6]; no upper edge (O1); pick 4.  Window (default): [2, none] 1; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A2r.L1 | lower | [use, G6] | cracking is not a knife edge at full alignment: s_crack^2 = r >= G6 factor (2) | 2 | SRC | G6, sheet T5 (e_cap >= e_1), IR6 | G6; sheet T5 | G6_factor |

### A3  eta_b (field watts per fuel watt at sigma = 1)

Sheet row: A3: 30 kJ burst [use] (O3 re-settled) / no fireball from a body [A2]; owner pick 0.41.  Window (default): [0.1667, 0.9992] 1; verdict NARROW.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A3.L1 | lower | [use] | eta_b P_peak t_burst >= E_burst (30 kJ of field energy within the burst, t_burst = 120 s by O3 re-settled), P_peak the fit person's sustained 1.5 kW (the trained 2.0 kW is information, section 3): eta_b >= E_burst / (P_peak t_burst) | 0.1667 | ASM | Q12, C26: the body alone delivers a thrown-rock burst | docs/magic-design.md Q12 and 2.5; Library 2026-12-02 (window inputs), Spencer and Gastin 2001 Table 2 (31 W/kg over 49 s) | E_burst, P_peak_fit, t_burst |
| A3.U1 | upper | [A2] | field energy a body delivers before its waste reaches the heat cap, eta/(1-eta) Q_body_max, stays below a fireball: eta <= E_fireball / (E_fireball + Q_body_max) | 0.9992 | SRC | C26, Q6: a body alone is not a fireball | case C26; docs/magic-design.md 2.5 (waste (1-eta) E/eta goes to the body); Q6; Library 2026-12-02 (window inputs), ACSM 2023 (core to 40 C, 0.7 MJ) | E_fireball, Q_body_max |

Sensitivity for A3.L1 (a table, not a bound):

| burst length | eta_min at 1 kW peak | eta_min at 1.5 kW peak (fit) | eta_min at 2.0 kW peak (trained) |
| --- | --- | --- | --- |
| 10 s | 3.00 (impossible, > 1) | 2.00 (impossible, > 1) | 1.50 (impossible, > 1) |
| 20 s | 1.50 (impossible, > 1) | 1.00 | 0.75 |
| 30 s | 1.00 | 0.67 | 0.50 |
| 60 s | 0.50 | 0.33 | 0.25 |
| 120 s | 0.25 | 0.17 | 0.12 |

### A4  x = omega_0,air / omega_bot (default air; omega_bot = band bottom)

Sheet row: A4: hum stays near field [use] / casting is light-like [use] (O6).  Window (default): [1e-07, 0.04471] 1; verdict OK.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A4.L1 | lower | [use] | omega_hum <= omega_0: x >= f_hum / f_bot | 1e-07 | ASM | C188: a very low-frequency ward hum stays near field in default air | sheet A4 v1.5 (1e-7 at the settled O6); packets with omega <= omega_0 are evanescent | f_hum, f_band_bot |
| A4.U1 | upper | [use] | v_g = c sqrt(1 - x^2) >= beta_ll c at the band bottom: x <= sqrt(1 - beta_ll^2) | 0.04471 | ASM | C185, Q4.2: typical casting is light-like in air | sheet A4 v1.5 (0.14 at 0.99 c); sheet section 2 dispersion | beta_ll |

Sensitivity for A4.U1 (a table, not a bound):

| lowest group speed called 'light-like' | x_max = omega_0 / omega_bot |
| --- | --- |
| 0.5 c | 0.866 |
| 0.9 c | 0.4359 |
| 0.99 c | 0.1411 |
| 0.999 c | 0.04471 |

### A4p  delta = 1 - omega_0/omega of a slow-air pack pulse (O2 knife check, not a sheet dial)

Sheet row: O2 (settled (a), retired): the cutoff route to crawling bolts; the sheet calls it a G6 knife; kept as a reference.  Window (default): [5.56e-16, 5.45e-14] 1; verdict OK (route is a G6 knife in spectral width (F9); retired by O2).

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A4p.L1 | lower | [use] | v_g >= v_pack_lo: delta >= delta(v_pack_lo) | 5.56e-16 | U | C187 (visible, dodgeable but not frozen) | sheet section 2 pulse kinematics | v_pack_lo |
| A4p.U1 | upper | [use] | v_g = c sqrt(delta (2 - delta)) <= v_pack_hi: delta <= delta(v_pack_hi) (a larger delta is faster) | 5.45e-14 | U | C187 (tens of m/s), N27 | sheet section 2 pulse kinematics (n = 1 in air) | v_pack_hi |

### A5  f_max (Hz), bandwidth of the low-pass on sources

Sheet row: A5: brain and casting band pass [use] (O6) / thermal band filtered [A2].  Window (default): [2e+11, 5.73e+12] Hz; verdict OK.

| Bound | Side | Kind | Inequality | Value (Hz) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A5.L1 | lower | [use] | f_max >= 30 Hz | 30 | SRC | Q2.4, B3: the brain's 1 and 30 Hz patterns couple | sheet A5, Q2.4 | f_brain_30 |
| A5.L2 | lower | [use] | f_max >= 100 Hz (u) | 100 | U | Nunez: the brain's 100 Hz band couples | sheet A5 (100 Hz (u, Nunez)) | f_brain_100 |
| A5.L3 | lower | [use] | f_max >= G6 factor x casting band top (the margin 2 is inside the edge, as the sheet writes it) | 2e+11 | ASM | MS4: engraved-coil and gem-cavity bands pass | sheet A5 (2e9 Hz); O6 | G6_factor, f_band_top |
| A5.U1 | upper | [A2] | f_max <= k_B T_cold / h | 5.73e+12 | U | C166, N20, A2: the coldest ordinary environment's thermal band is filtered | Planck relation (CODATA); sheet A5 (5.7e12 Hz); T_cold (u) | T_cold_env |

### A6  W_th (flux quanta of a doorway ring)

Sheet row: A6: gate (ii) W >= W_th; lower [A2, G4] above W_nat, upper [use] a human ring.  Window (default): [1.698, 1.34e+13] 1; verdict OK.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A6.L1 | lower | [A2, G4] | W_th > W_nat, the natural winding of an unorganised condensate ring (CR12): W_nat = 3.3 sqrt(C (L_ring/xi_0)/g), C = 0.1096 and g = xi_hat/xi_0 = 10.4 (LAB, M-Lab 3b), L_ring = 2 pi R_ring, xi_0 = lambda_L/kappa; the trapped ambient flux is not in it | 1.698 | U | G4, C177: a bolt, lava or crust opens nothing (organisation gate) | sheet A6, T7, notes 4 (doorway gate); OQ33; 3b_report.md section 4 | kappa_adopt, lambda_L_cells_adopt, dx, R_ring, cr12_C, cr12_z, cr12_g_min |
| A6.U1 | upper | [use] | W_th <= W_human = sqrt(2 L_ring E_src) / Phi_0M with E_src = 1 kJ (the smallest usable store, all of it in ring flux) | 1.34e+13 | U | C175, C176, C177: a human-built ring opens a pair | sheet A6 (1.3e13); ring energy Phi^2/(2 L); inductance (Landau and Lifshitz) | g_M_ref, R_ring, a_wire, E_spark_min |
| A6.U2 | upper | [use] | the builder's budget covers the ring at threshold plus the surgery: (W_th Phi_0M)^2/(2 L_ring) + K_rim L_rim <= E_src, K_rim = W_th x tube tension (CR8), tension = eps_1(kappa) Phi_0M^2/(mu_M0 lambda_L^2) (LAB, M-Lab 3b), L_rim = 2 pi R_ring | 1.34e+13 | U | sheet T7 gate (iii): E_surg paid (not listed in the sheet's A6 row) | sheet T7, CR8; 3b_report.md section 3 | kappa_adopt, lambda_L_cells_adopt, cr8_eps1_k2, R_ring, a_wire, g_M_ref, dx, E_spark_min |
| A6.U3 | upper | [use] | a drawable E_pair above the threshold needs W_max = floor(L_ring j_c A_wire / Phi_0M) > W_th (errata 3) | OPEN | OPEN | sheet T7: charging past I_c = j_c A_wire is heat (not listed in the A6 row) | sheet T7, B9 (j_c (u), no value) | - |

Open question for A6.U3: B9: j_c and the wire section are not given numbers; W_max is unknown, so this upper edge cannot be written.

Sensitivity for A6.L1 (a table, not a bound):

| k_x | value | flux count of a 30 kA bolt through a 10 cm ring (reference only, not an edge) |
| --- | --- | --- |
| k_x 3e-5 | 3e-05 | 2.73e+07 |
| k_x pick (A7) | 0.0001 | 9.12e+07 |
| k_x 3e-4 | 0.0003 | 2.73e+08 |

A6 reference: flux count of a 30 kA bolt and of a 1 kJ human ring against g_M, at the k_x pick 1e-4 (W_bolt is a reference, not an edge):

| g_M | W_bolt | W_human (upper edge) | ratio |
| --- | --- | --- | --- |
| 0.1 | 9.12e+05 | 1.34e+12 | 1.47e+06 |
| 1.0 | 9.12e+07 | 1.34e+13 | 1.47e+05 |
| 10.0 | 9.12e+09 | 1.34e+14 | 1.475e+04 |

### A7  k_x (eps_x = k_x g_M)

Sheet row: A7: compass twitches [use] / pump [G4] (O5) / leak [A2].  Window (default): [1.39e-06, 0.01] 1; verdict OK.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A7.L1 | lower | [use] | eps_x B_M >= B_ext_max tan(theta): k_x >= B_ext_max tan(theta) / (g_M B_M), B_M = sqrt(2 mu0 E_cast / V), E_cast = 100 kJ (the top of the spark range) | 1.39e-06 | U | C110, C183: a compass twitches near strong casting | sheet A7 (1.1e-6), T3, B7; reply 11 spark range; field energy density B^2/(2 mu0) | H_horiz_max, theta_compass, E_spark_max, V_cast, g_M_ref |
| A7.U1 | upper | [G4] | the pump k_x^2 g_M^2 E_bolt <= E_allow: k_x <= sqrt(E_allow / E_bolt) / g_M | 0.01 | ASM | C146, G4: no runaway in a lightning bolt (owner O5 settled) | sheet A7, O5 settled (neutral carriers: the R6.1 pin does not apply) | E_allow, E_G4_bolt, g_M_ref |
| A7.U2 | upper | [A2] | k_x^2 g_M^4 / (16 pi^2) <= leak_max: k_x <= 4 pi sqrt(leak_max) / g_M^2 | 0.3974 | ASM | C189 scale: the light leak stays below 1e-3 | sheet A7 (0.40), A1; leak threshold ASSUMED | leak_max, g_M_ref |

Sensitivity for A7.U1 (a table, not a bound):

| E_allow | k_x g_M <= sqrt(E_allow / 1 GJ) |
| --- | --- |
| 1 kJ (not chosen) | 0.001 |
| 100 kJ (settled O5) | 0.01 |
| 10 MJ (not chosen) | 0.1 |

### A8  g_chi (J s), g_Q (J/m^3)

Sheet row: A8: lodestone and meditator above hiss [use] / sleeping bear faint [A2]; pick none.  Window (default): [none, none] J s; verdict UNBOUNDED.

| Bound | Side | Kind | Inequality | Value (J s) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A8.L1 | lower | [use] | g_chi tau_w h_s of a living body >= the hiss floor, h_s = P_s Gamma_e | OPEN | OPEN | C161, C166 (a meditating person couples) | sheet T6, A8 | - |
| A8.U1 | upper | [A2] | g_chi tau_w h_s of a sleeping animal << a working one | OPEN | OPEN | C174, D4 note 3 (sleeping bear a faint background) | sheet T6, A8 | - |

Open question for A8.L1: W8: tau_w (the chiral twist of the ambient order), the normalisation of S_ij and the source normalisation p_ref are not decided (OQ9, OQ15).  The lodestone case enters through T3 as bound currents (OQ8), not through g_chi.

Open question for A8.U1: W8: same missing inputs as A8.L1.

### A9  K p (J), chiral stiffness times pitch

Sheet row: A9: retention over 40-43 kT (C151) [use]; lamp leaves no scar (C152); upper OPEN (OQ34).  Window (default): [none, none] J; verdict UNBOUNDED.

| Bound | Side | Kind | Inequality | Value (J) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A9.L1 | lower | [use] | retention barrier = c_ret K p >= 40-43 k_B T: K p >= 40 k_B T / c_ret, c_ret from M-Lab 3a | OPEN | OPEN | C151 (retention), CR1, CR2 | sheet A9 | - |
| A9.L2 | lower | [use] | the lamp's pulse energy stays below the nucleation threshold C4 K q0^2 times the pulse volume | OPEN | OPEN | C152 (a lamp leaves no scar), CR4 | sheet A9, CR4 | - |
| A9.U1 | upper | [A2] | no inequality: 'knots cm to m' bounds the pitch p, not K p | OPEN | OPEN | no case bounds K p from above | sheet A9 (OQ34) | - |

Open question for A9.L1: W9: c_ret is a Bucket C ratio that M-Lab 3a has not exported.  The formula is written; the number waits for the lab.

Open question for A9.L2: W9: waits for CR4 from M-Lab 3a, and for the lamp's pulse energy and volume.

Open question for A9.U1: OQ34: which case says K p is too stiff?  None is carded.

Sensitivity for A9.L1 (a table, not a bound):

| barrier over K p (Bucket C, CR1/CR2) | K p for 40 kT at 300 K | K p for 43 kT |
| --- | --- | --- |
| 0.1 | 1.66e-18 J | 1.78e-18 J |
| 1 | 1.66e-19 J | 1.78e-19 J |
| 10 | 1.66e-20 J | 1.78e-20 J |

### A10T  T_pair (K), condensate pairing temperature

Sheet row: A10: ordinary rooms, ocean and crust inert [A2] / dead zones form where wanted [use].  Window (default): [none, 275] K; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (K) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A10T.L1 | lower | [use] | T_pair at least the temperature a builder can hold a region at, or the condensate forms by density and twist (a(T, rho, tau_w)) and not by cold | OPEN | OPEN | R0 T10: dead zones form where wanted | sheet T2, A10 | - |
| A10T.U1 | upper | [A2] | T_pair < T_cold_env (no condensate in the coldest ordinary environment) | 275 | U | A2, C46, C177: ordinary environments hold no condensate; gate (i) closed | sheet A10 (T_cold (u)); sheet T7 gate (i) | T_cold_env |

Open question for A10T.L1: W10: the means of forming a dead zone is not decided, so the lower edge of T_pair cannot be written.

### A10L  lambda_L (m), London screening length

Sheet row: A10: borders sharp within a cell [A2, ASM]; lower OPEN (W10b); the border's measured width needs kappa (CR7, F-D3).  Window (default): [none, 0.04998] m; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (m) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A10L.L1 | lower | [use] | lambda_L >= a resolved fraction of dx | OPEN | OPEN | R0 T10: the quasi-static solve resolves the screening | sheet A10 | - |
| A10L.U1 | upper | [A2] | lambda_L <= dx (the border sits within one cell) | 0.05 | ASM | R0 T10: borders sharp at 5 cm | sheet A10, Grid | lambda_cells_max, dx |
| A10L.U2 | upper | [A2] | f(kappa) lambda_L <= dx, f = max(w_psi, lambda_B)/lambda (CR7, LAB, M-Lab 3b): the border is f lambda_L wide, not lambda_L (A10L.U1 reads f = 1) | 0.04998 | ASM | R0 T10: borders sharp at 5 cm, with the border's measured width | sheet A10, Grid; 3b_report.md section 2 | kappa_adopt, lambda_cells_max, dx, cr7_border_k2 |

Open question for A10L.L1: W10b: no decision says how many cells per screening length the solve needs.

### A11  tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n

Sheet row: A11: tau >= 1 s (the ASSUMED 40-tick cadence); upper OPEN (W11).  Window (default): [1, none] s; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (s) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A11.L0 | lower | derived | tau_relax >= dt (weaker than A11.L1; kept from run 1) | 0.025 | SRC | a relaxation faster than one tick is not resolved | run 1 / grid | dt |
| A11.L1 | lower | [use] | tau_relax >= 40 dt = 1 s | 1 | ASM | sheet section 8: the slow sector steps once per 40 ticks | sheet A11 (ASM: the ASSUMED cadence) | m5_ticks, dt |
| A11.U1 | upper | [use] | tau_relax <= the settling time a case demands | OPEN | OPEN | any case that needs a fast border to settle | sheet A11 | - |

Open question for A11.U1: W11: no case gives a settling time for borders, tangles or conduction.

## 6. Checks on the sheet's own laws and arithmetic

### 6.1 Store law IR5 v1.4 (signed, saturating, amplitude near T_c)

s_* = (1 - T/T_c)^(1/2) tanh(B/B_c(T)), B_c(T) = B_c0 (1 - T/T_c).  Magnetite uses sheet B8 (all (u)); the gem class uses the O1 pick (e_1 = 4e+05 J/kg) with rho = 3e3, M_s = 5e5 (u), B_c0 = 2 e_1 rho / M_s = 4800 T.  e_dm: magnetite 9.28 J/kg, gem 17.45 J/kg.

| Material | Field | B_c0 (T) | s at T = 0 | max over T of s_* | at 1 - T/T_c | passive limiter | effective s | energy (J/kg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| magnetite | 65 microtesla | 0.056 | 0.001161 | 0.026 | 0.001068 | 0.000505 | 0.000505 | 6.63e-07 |
| magnetite | 0.35 T regional | 0.056 | 1 | 1 | 1 | 2.72 | 1 | 2.6 |
| gem class (A2 pick) | 65 microtesla | 4800 | 1.35e-08 | 8.88e-05 | 1.24e-08 | 2.71e-08 | 2.71e-08 | 2.93e-10 |
| gem class (A2 pick) | 0.35 T regional | 4800 | 7.29e-05 | 0.006518 | 6.68e-05 | 0.000146 | 0.000146 | 0.008506 |

Oddness residual 0.0e+00; largest |s_*| over the sweep 1 (<= 1).  Small lava flow, s = 1 on 5e7 kg: 1.3e+08 J; at 65 microtesla with law and limiter 33.16 J (typical eruptions: F7).  Gem-class ore, 1e3 kg: 8.506 J.

### 6.2 Doorway gate across the G4 environments

| Environment | T (K) | gate opens at T_pair < 275 K (ring perfect otherwise) |
| --- | --- | --- |
| lightning channel | 3e+04 | no (gate (i) fails) |
| magma and lava | 1400 | no (gate (i) fails) |
| deep crust and cold ocean | 275 | no (gate (i) fails) |
| sun's core | 1.5e+07 | no (gate (i) fails) |

A perfectly wound ring (n_s at n_s0, W at W_th, surgery paid) at 275 K is still shut because T_pair is strictly below T_cold.  The planet's core has no sheet temperature (u) and is not tabulated.  Ring numbers: L = 3.86e-07 H, W_human = 1.34e+13, the heat of one rounding quantum at W_human is 1.49e-10 J (sheet notes: 1e-10 J).  Raw flux through a 10 cm ring at k_x = 1e-4 matches 1 kJ at B = 8849 T: under a flux-only gate every such environment would open; the organisation test is what closes them.

### 6.3 Arithmetic

| Check | Result | Source |
| --- | --- | --- |
| 1 MJ warms a 70 kg body | 4.76 K (sheet says about 4 K; run 7 gave 4.08 at c = 3.5) | Q6; c = 3.0 kJ/kg/K (Xu et al. 2022, Library 2026-12-02 (window inputs)) |
| field delivered before the 0.7 MJ heat cap at eta = 0.6 | 1.05 MJ (design note says 1.8 MJ at 1.2 MJ) | docs/magic-design.md 2.5; ACSM 2023 (core to 40 C) |
| field delivered before the 0.7 MJ heat cap at eta = 0.45 | 0.57 MJ (was 0.98 MJ) | Library 2026-12-02 (window inputs) |
| eta ceiling so a body alone is not a 0.9 GJ fireball | 0.99922 | C26; A3.U1 (at the 1 MJ hard ceiling: 0.99889) |
| slow cadence | 1.000 s | sheet section 8 |
| explicit wave limit on the grid | 1.155 m/s (sheet: 1.155) | N6 |
| flux quantum h/2e | 2.0678e-15 Wb | CODATA |

Not solved here: the column-consistency check e_1 rho <= B_c0 m_1 n_c / 2 (it holds with equality for the default B_c0, notes 5) and Bucket C ratios, which need the labs.

## 7. Open questions (bounds that cannot be written without a decision or a lab number)

- OQ15: the brain's source normalisation p_ref (Q2.1 gives the order only); the casting band is now the ASSUMED default of O6 but p_ref is still open.  (bounds: A1.L1)
- OQ33 / CR12 (run 11): kappa = 2.0 is adopted (reply 15) and the edge is written at lambda_L = dx, the sheet's upper edge: W_nat = 3.3 sqrt(C (L_ring/xi_0)/g), xi_0 = lambda_L/kappa.  What is still open: the lower edge of lambda_L (W10b), so W_nat at a finer lambda_L is a what-if (it grows as sqrt(kappa/lambda_L), section 10.2); R_ring is U.  The trapped ambient flux (the other part of W_nat, B7 and T3) is not computed by the box and not here (finding F11).  The flux a bolt gives a ring (table) is a reference, not an edge: a bolt cannot make the condensate, gate (i).  (bounds: A6.L1)
- CR8 (run 11): written at kappa = 2.0 and lambda_L = dx (the tube tension per quantum is a function of both).  Gate (iii) makes this a second upper edge on W_th, below A6.U1 by the surgery cost; the sheet's A6 row lists only A6.U1.  Section 10 gives it under each scanned kappa: it does not bind unless lambda_L is far below dx.  (bounds: A6.U2)
- B9: j_c and the wire section are not given numbers; W_max is unknown, so this upper edge cannot be written.  (bounds: A6.U3)
- W8: tau_w (the chiral twist of the ambient order), the normalisation of S_ij and the source normalisation p_ref are not decided (OQ9, OQ15).  The lodestone case enters through T3 as bound currents (OQ8), not through g_chi.  (bounds: A8.L1)
- W8: same missing inputs as A8.L1.  (bounds: A8.U1)
- W9: c_ret is a Bucket C ratio that M-Lab 3a has not exported.  The formula is written; the number waits for the lab.  (bounds: A9.L1)
- W9: waits for CR4 from M-Lab 3a, and for the lamp's pulse energy and volume.  (bounds: A9.L2)
- OQ34: which case says K p is too stiff?  None is carded.  (bounds: A9.U1)
- W10: the means of forming a dead zone is not decided, so the lower edge of T_pair cannot be written.  (bounds: A10T.L1)
- CR7 (run 11): f(kappa) = 1.0005 at the adopted kappa = 2.0, so the edge is 0.04998 m, within 0.05% of the sheet's A10L.U1 (the f = 1 reading).  The lower edge W10b stays open.  (bounds: A10L.U2)
- W10b: no decision says how many cells per screening length the solve needs.  (bounds: A10L.L1)
- W11: no case gives a settling time for borders, tangles or conduction.  (bounds: A11.U1)
- O1 to O6 are all settled (O3 re-settled in run 9, section 3).  The deposit strike rates (0.1 to 1 a year) are (u).

## 8. Inputs and their sources

| Input | Value | Unit | Status | Source |
| --- | --- | --- | --- | --- |
| dx | 0.05 | m | SRC | level1 sheet, Grid |
| dt | 0.025 | s | SRC | level1 sheet, Grid |
| m5_ticks | 40 | ticks | ASM | level1 sheet section 8: slow cadence 40 ticks, ASSUMED (notes 8) |
| E_spark_min | 1000 | J | SRC | reply 11 section 2 ('spark costs kJ-100 kJ'); sheet A2 |
| E_spark_max | 1e+05 | J | SRC | reply 11 section 2; sheet A2 |
| m_gem | 0.1 | kg | ASM | sheet A2: 1 kJ spark, 0.1 kg gem, ASM |
| E_G4_bolt | 1e+09 | J | SRC | reply 11 section 2 ('1 GJ lightning bolt'); sheet A1 pump edge and G4; Library 2026-12-02 (window inputs), Cooray 1997: 0.95 GJ for a four-stroke flash; Maggio et al. 2009 (via Salinas et al. 2021): 0.2-7 GJ from charge x potential; survey range 1e7-1e10 J |
| e1_pick | 4e+05 | J/kg | ASM | owner O1 (settled 2026-12-02): e_1 = 4e5 J/kg |
| r_pick | 4 | 1 | ASM | owner O1: r = e_cap/e_1 = 4 (a store cracks at s = 2) |
| E_pump_O5b | 1e+05 | J | ASM | O5(b): a 1 GJ bolt pumps at most 100 kJ into the magic field; O1 assumes it |
| E_allow | 1e+05 | J | ASM | owner O5 (settled 2026-12-02): a 1 GJ bolt may pump at most 100 kJ into the magic field, k_x g_M <= 1e-2; carriers are neutral, so the R6.1 pin does not apply |
| strike_rate_yr | 5 | 1/yr | SRC | Library 2026-12-02 (window inputs), Eriksson's law (Diendorfer 2010): 5 a year only for a PROMINENT SUMMIT (effective height 200-300 m at ground flash density 2-5 per km2 a year); Hodanish et al. 2019 for the flash density |
| strike_rate_deposit_lo | 0.1 | 1/yr | U | Library 2026-12-02 (window inputs) (library inference, not measured): one deposit tens of metres across catches 0.1 to 1 strike a year |
| strike_rate_deposit_hi | 1 | 1/yr | U | Library 2026-12-02 (window inputs) (library inference, not measured): one deposit tens of metres across catches 0.1 to 1 strike a year |
| tau0_s | 1e-09 | s | SRC | Library 2026-12-02 (window inputs), Moreno et al. 2024 (arxiv:2401.12080): computed 1.8 ns for magnetite; published estimates span 1e-13 to 1e-7 s, which moves n by +-7 at a fixed retention, so a store is better specified by its retention time than by tau_0 |
| G6_factor | 2 | 1 | SRC | G6: a phenomenon must hold over a factor of 2-10 in its parameters (docs/magic-science.md G6) |
| t_ignite | 10 | s | U | 'within seconds' read as at most 10 s |
| k_rho_c_wood | 1.2e+05 | W2 s/(m4 K2) | U | wood k 0.14 W/m/K x rho 500 kg/m3 x c 1.7 kJ/kg/K (u), thermally thick slab |
| dT_ignite | 330 | K | SRC | Library 2026-12-02 (window inputs), Babrauskas (Ignition Handbook): piloted flaming ignition at a surface temperature of 300-365 C, from 20 C |
| q_cr_wood | 1.4e+04 | W/m2 | SRC | Library 2026-12-02 (window inputs), Buschman 1961 (NBS Report 7306, Table 1): critical flux for piloted ignition of wood 11.1-17.4 kW/m2 (poplar 16.1); McAllister, Finney & Cohen 2010: dry poplar ignites in 9.7 s at 50 kW/m2; the library takes about 14 kW/m2 (critical flux 11-17) |
| A_contact | 0.0001 | m2 | U | 1 cm2 contact patch (u) |
| f_transfer | 0.5 | 1 | U | share of the gem's heat that enters the wood face (u) |
| B_ext_min | 2.5e-05 | T | SRC | sheet B7 (Q1.2): 25-65 microtesla analogue |
| B_ext_max | 6.5e-05 | T | SRC | sheet B7 (Q1.2) |
| B_regional | 0.35 | T | ASM | notes 3: regional energy density 0.05 MJ/m3 (Q13 'moderate', a recommendation) gives sqrt(2 mu0 u) = 0.35 T |
| Bc0_magnetite | 0.056 | T | U | sheet B8: B_c0 = 0.056 T (u) |
| e1_magnetite | 2.6 | J/kg | U | sheet B8 / notes 6: K1 = 1.35e4 J/m3 over rho = 5.2e3 (u) |
| Ms_magnetite | 4.8e+05 | A/m | U | sheet B8: m_1 n_c = 4.8e5 A/m (u) |
| rho_magnetite | 5200 | kg/m3 | U | notes 6 (u) |
| Tc_magnetite | 858 | K | SRC | sheet B5: Curie 858 K magnetite; Library 2026-12-02 (window inputs): kept for magnetite, but the real basalt carrier is titanomagnetite (Tc_titanomagnetite_lo, _hi) |
| rho_gem | 3000 | kg/m3 | U | notes 3: gem-class density (u) |
| Ms_gem | 5e+05 | A/m | U | notes 3: M_s like magnetite (u) |
| N_demag | 0.3333 | 1 | ASM | sheet T5: N_d = 1/3 (ASSUMED) |
| M_lava_mag | 5e+07 | kg | SRC | Library 2026-12-02 (window inputs), State of Hawaii Data Book Table 5.19: a SMALL flow of 1e6 m3 (Kilauea 1973) x 2.7e3 kg/m3 x 1-3 wt% magnetite-equivalent; typical eruptions are bigger, see M_lava_typ_lo and M_lava_typ_hi |
| M_lava_typ_lo | 3e+08 | kg | SRC | Library 2026-12-02 (window inputs): typical eruptions hold 3e8 to 8e10 kg of magnetite (Hawaii Data Book Table 5.19 volumes 2e5 to 4.4e9 m3; Yang et al. 2024 magnetite content) |
| M_lava_typ_hi | 8e+10 | kg | SRC | Library 2026-12-02 (window inputs): typical eruptions hold 3e8 to 8e10 kg of magnetite (Hawaii Data Book Table 5.19; Yang et al. 2024) |
| Tc_titanomagnetite_lo | 473 | K | SRC | Library 2026-12-02 (window inputs), Kent et al. 1978: the real basalt carrier is titanomagnetite, Curie often 200-400 C in oceanic basalt |
| Tc_titanomagnetite_hi | 673 | K | SRC | Library 2026-12-02 (window inputs): titanomagnetite Curie 200-400 C (473-673 K); 500-580 C in oxidised subaerial flows |
| Mrs_Ms_ideal | 0.5 | 1 | SRC | Library 2026-12-02 (window inputs), Stoner and Wohlfarth 1948: 0.5 is the IDEAL ceiling for non-interacting uniaxial single-domain grains with random axes |
| Mrs_Ms_basalt_median | 0.24 | 1 | SRC | Library 2026-12-02 (window inputs), Yang et al. 2024 (doi:10.1029/2023gc011222) Table 2: submarine basalts 0.12-0.78, median 0.24 (n 17) |
| Mrs_Ms_lodestone_lo | 0.1 | 1 | SRC | Library 2026-12-02 (window inputs), Wasilewski and Kletetschka 1999 (abstract): lodestones Mrs/Ms 0.10-0.26 |
| Mrs_Ms_lodestone_hi | 0.26 | 1 | SRC | Library 2026-12-02 (window inputs), Wasilewski and Kletetschka 1999 (abstract): lodestones Mrs/Ms 0.10-0.26 |
| t_burst | 120 | s | ASM | owner O3 (re-settled, reply 13 Q1, sheet errata v1.5.1): a 30 kJ burst from the body alone may take up to about 120 s, at the fit person's sustained 1.5 kW |
| E_burst | 3e+04 | J | SRC | Q12 in docs/magic-design.md: thrown-rock scale, about 30 kJ burst |
| P_peak_max | 2000 | W | SRC | Library 2026-12-02 (window inputs), Spencer and Gastin 2001 (doi:10.1097/00005768-200101000-00024) Table 2: highly trained runners burn 31 W/kg over 49 s (2.15 kW at 70 kg) and 27 W/kg over 113 s; the old 2.5 kW (sheet B2) is a peak of a few seconds, not a 60 s figure; library pick about 2.0 kW (trained) |
| P_peak_fit | 1500 | W | SRC | Library 2026-12-02 (window inputs), Spencer and Gastin 2001 Table 2 and the VO2max reading: library fit-adult pick 1.5 kW (aerobic ceiling alone 1.1-1.35 kW at 70 kg) |
| P_peak_min | 1000 | W | SRC | sheet B2; Library 2026-12-02 (window inputs): a fit adult's aerobic ceiling is 1.1-1.35 kW at 70 kg (VO2max 45-55 mL/(kg min)) |
| Q_body_max | 7e+05 | J | SRC | Library 2026-12-02 (window inputs), ACSM 2023 heat-illness consensus (doi:10.1249/jsr.0000000000001058): core to 40 C is the heat-stroke line, 70 kg x 3.0 kJ/(kg K) x 3 K = 0.63-0.73 MJ; the old 1.2 MJ (+5 K, 42 C) is inside heat stroke |
| Q_body_hard | 1e+06 | J | SRC | Library 2026-12-02 (window inputs), ACSM 2023 and the cyclists racing at 41.5 C (doi:10.1136/bjsports-2018-099881): 0.94-1.09 MJ to 41.5 C is the most seen without harm, a HARD CEILING |
| E_fireball | 9e+08 | J | SRC | case C26: 0.9 GJ effect; docs/magic-design.md Q14 |
| m_body | 70 | kg | SRC | Q6 (70 kg body) |
| c_body | 3000 | J/(kg K) | SRC | Library 2026-12-02 (window inputs), Xu et al. 2022 (doi:10.1080/23328940.2022.2088034): tissue-weighted 2.98 (2.95-3.03); the old 3.5 traces to Burton 1935 and was assumed, never measured |
| leak_max | 0.001 | 1 | ASM | sheet A1: leak <= 1e-3, ASSUMED at the C189 scale |
| g_M_ref | 1 | 1 | ASM | reference point g_M = 1 (alpha_M = alpha_EM) for the k_x and ring edges; the sheet picks A7 at g_M = 1 |
| theta_compass | 0.01745 | rad | SRC | Library 2026-12-02 (window inputs), ISO 25862:2009 and TC 3-25.26 (library inference): a visible twitch of a hand compass is about 1 degree (0.5 degree for a large damped card); the old 0.5 degree was assumed |
| H_horiz_max | 4e-05 | T | SRC | Library 2026-12-02 (window inputs), ISO 25862:2009: a compass responds to the HORIZONTAL field H, 15-40 microtesla, not the 65 microtesla total; the edge uses the worst case 40 |
| H_horiz_min | 1.5e-05 | T | SRC | Library 2026-12-02 (window inputs), ISO 25862:2009: horizontal field 15-40 microtesla (the other end of the 0.26-0.70 microtesla range at 1 degree) |
| V_cast | 1 | m3 | U | volume over which a strong casting's field energy sits (u) |
| f_hum | 100 | Hz | ASM | owner O6 (settled 2026-12-02): ward hum 100 Hz |
| f_band_top | 1e+11 | Hz | ASM | owner O6 (settled 2026-12-02): casting band top 100 GHz |
| f_band_bot | 1e+09 | Hz | ASM | owner O6 (settled 2026-12-02): casting band bottom 1 GHz (1 to 6 GHz is a mixed regime: M3 ray packets need a diffraction spread, sheet A5 line) |
| beta_ll | 0.999 | 1 | ASM | owner O6 (settled 2026-12-02): light-like means v_g >= 0.999 c |
| f_brain_30 | 30 | Hz | SRC | sheet A5, Q2.4: brain 1 and 30 Hz |
| f_brain_100 | 100 | Hz | U | sheet A5: 100 Hz (u, Nunez) |
| T_cold_env | 275 | K | U | sheet A5, A10: coldest ordinary environment 275 K (u) |
| v_pack_lo | 10 | m/s | U | case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only) |
| v_pack_hi | 99 | m/s | U | case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only) |
| R_ring | 0.1 | m | U | a hand-built ring of 10 cm radius (u) |
| a_wire | 0.005 | m | U | wire radius 5 mm (u) |
| I_bolt | 3e+04 | A | SRC | sheet notes 6; Library 2026-12-02 (window inputs), Berger, Anderson and Kroninger 1975 (as in Diendorfer 2010): median negative first-stroke peak 30 kA (n 101), 14-80 kA from the 95% to the 5% point |
| k_x_pick | 0.0001 | 1 | ASM | sheet A7 pick (owner O5 settled); the A1 upper edges and the W_bolt reference row read it |
| ns_gate_frac | 0.5 | 1 | ASM | sheet T7 gate (i): n_s >= n_s0/2 all round; the half is ASSUMED |
| T_lightning | 3e+04 | K | SRC | notes 6; Library 2026-12-02 (window inputs): spectroscopic peak temperature about 28,000-31,000 K [background] |
| T_magma | 1400 | K | U | notes 6: magma 1,400 K (u) |
| T_crust | 275 | K | U | notes 6: deep crust 275 K (u) |
| T_sun_core | 1.5e+07 | K | U | notes 6: sun's core 1.5e7 K (u) |
| T_room | 300 | K | SRC | B6 uses 300 K |
| n_ret_lo | 40 | kT | SRC | case C151, sheet A9: retention over 40-43 kT (also the retention barrier of the O1 check) |
| n_ret_hi | 43 | kT | SRC | case C151, sheet A9 |
| lambda_cells_max | 1 | cells | ASM | sheet A10: lambda_L <= dx, ASM (R0 T10 asks only for sharp borders) |
| cr12_C | 0.1096 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 4 (CR12): sigma_W^2 = C L_ring/xi_hat, C = 0.1096 +- 0.0017 over nine points; geodesic estimate 1/12, a factor 1.32 lower |
| cr12_z | 3.3 | 1 | SRC | 99.9% point of /W/ for a normal winding, 3.3 sigma (rule PASS_RULE_M3B B4; the standard two-sided 99.9% value is 3.29) |
| cr12_g_min | 10.4 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 4 (CR12): xi_hat/xi_0 = 10.4 at the fastest quench the box ran (tau_Q = 20 tau_0), the smallest freeze-out length measured, so the most windings; a quench faster than 20 tau_0 was not run |
| cr12_L_lo | 64 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 4: the box's range of L_ring/xi_0 is 64 to 256; a W_nat outside it is an extrapolation of the independent-domain scaling (slope of ln var on ln L 0.99 to 1.02) |
| cr12_L_hi | 256 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 4: upper end of the box's range of L_ring/xi_0 |
| kappa_adopt | 2 | 1 | ASM | owner with reviewer reply 15 (answer 1): kappa = lambda_L/xi = 2.0, type II; the owner's pick, a settled input (sheet errata v1.5.3, A13) |
| lambda_L_cells_adopt | 1 | cells | ASM | run 10's scenario value, kept: A6.L1, A6.U2 and A10L.U2 are evaluated at lambda_L = dx, the sheet's A10 upper edge; the lower edge of lambda_L (W10b) is still OPEN |
| kappa_II_lo | 0.7071 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 1 (A5: the radial W = 1 and W = 2 energies are equal at kappa_c = 0.707102; A6: the wall energy is zero at 0.7071001): the type I / type II boundary 1/sqrt 2, GL theory |
| kappa_hi | 5 | 1 | ASM | owner with reviewer reply 15 (answer 1): the upper edge of the kappa window, given by the reply without a derivation; the reply's own margin 2.5 below it |
| cr7_border_k0.3 | 4.499 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = 0.3 (w_psi/xi = 1.3497) |
| cr7_border_k0.5 | 2.71 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = 0.5 (w_psi/xi = 1.3551) |
| cr7_border_k0.7071 | 1.928 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = 0.7071 (w_psi/xi = 1.3632) |
| cr7_border_k1 | 1.376 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = 1 (w_psi/xi = 1.3759) |
| cr7_border_k2 | 1 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = 2 (w_psi/xi = 1.4133) |
| cr7_border_k5 | 1 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = 5 (w_psi/xi = 1.4676) |
| cr7_border_k10 | 1 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 2 (CR7): max(w_psi, lambda_B)/lambda of a step border at kappa = 10 (w_psi/xi = 1.4985) |
| cr8_eps1_k0.3 | 0.05663 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 3 (CR8): tube energy per length of one quantum at kappa = 0.3, in Phi_0M^2/(mu_M0 lambda^2) |
| cr8_eps1_k0.5 | 0.06907 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 3 (CR8): tube energy per length of one quantum at kappa = 0.5, in Phi_0M^2/(mu_M0 lambda^2) |
| cr8_eps1_k0.7071 | 0.07958 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 3 (CR8): tube energy per length of one quantum at kappa = 0.7071, in Phi_0M^2/(mu_M0 lambda^2) |
| cr8_eps1_k1 | 0.09205 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 3 (CR8): tube energy per length of one quantum at kappa = 1, in Phi_0M^2/(mu_M0 lambda^2) |
| cr8_eps1_k2 | 0.1236 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 3 (CR8): tube energy per length of one quantum at kappa = 2, in Phi_0M^2/(mu_M0 lambda^2) |
| cr8_eps1_k5 | 0.1783 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 3 (CR8): tube energy per length of one quantum at kappa = 5, in Phi_0M^2/(mu_M0 lambda^2) |
| cr8_eps1_k10 | 0.2272 | 1 | LAB | lab/results/magicL/M3/3b_report.md section 3 (CR8): tube energy per length of one quantum at kappa = 10, in Phi_0M^2/(mu_M0 lambda^2) |

Owner inputs are all settled (status ASM, source 'owner O_n (settled 2026-12-02)'); there are no option overrides.

Constants: h, k_B, e, c exact (SI 2019); mu0 and alpha_EM CODATA 2018.  The geometry and material numbers marked U are the list a library card should replace first.

## 9. Run

`python lab/magicL/l1_windows.py` under the lab lock and the memory cap; pure Python, no random numbers, so the report is the same on every run.

## 10. M-Lab 3b inputs (status LAB): A6 and A10

Source: `lab/results/magicL/M3/3b_report.md` (2026-12-05).  Verdicts of the box: CR7, CR8 and CR12 SUPPORTS, CR9 UNCLEAR.  What this section does: put the lab's numbers where the window solver can read them, and say which edges close.  Since run 11 the default adopts kappa = 2.0 (reply 15) and lambda_L = dx, so the kappa = 2, lambda_L / dx = 1 row is the default window; every other row is a what-if, not a decision.  Nothing is interpolated between the scanned kappa.

### 10.1 Inputs and their uncertainties

| Input or group | Value | Uncertainty stated by the box |
| --- | --- | --- |
| cr12_C (sigma_W^2 = C L_ring/xi_hat) | 0.1096 | +-0.0017 (spread of the nine ring points, 0.1071 to 0.1122; each point's own variance has a 3% standard error) |
| cr12_g_min (xi_hat/xi_0 at tau_Q = 20) | 10.4 | 10.41 to 10.46 over L = 64 to 256 at tau_Q = 20 (xi_hat grows as tau_Q^0.238, 13.8 at 80, 20.3 at 320) |
| CR7 border factor f(kappa), seven kappa | 0.3: 4.499, 0.5: 2.71, 0.7071: 1.928, 1: 1.376, 2: 1, 5: 1, 10: 1 | converged: w_psi to 1.3e-6 absolute, lambda_B to 2.6e-5 relative (BVP tolerance and domain study) |
| CR8 eps_1(kappa) in Phi_0M^2/(mu_M0 lambda^2) | 0.3: 0.05663, 0.5: 0.06907, 0.7071: 0.07958, 1: 0.09205, 2: 0.1236, 5: 0.1783, 10: 0.2272 | converged: 2D lattice against the radial reference to 5.4e-4 at the finest grid (second order) |
| CR9 patches f_p xi/eps_1 (r_p = xi) | (kappa 0.7, delta 0.3): 0.055, (kappa 0.7, delta 1.0): 0.1454, (kappa 2.0, delta 0.3): 0.0327, (kappa 2.0, delta 1.0): 0.0849, (kappa 5.0, delta 0.3): 0.0166 | patches: force changes 0.3% to 0.5%, U_p 1% between h = 1/4 and 1/8; holes UNCLEAR |

### 10.2 CR12 into A6.L1: W_nat and the A6 window

W_nat = z sqrt(C (L_ring/xi_0)/g) with z = 3.3, C = 0.1096, g = 10.4 (the fastest quench the box ran, so the most windings), L_ring = 2 pi R_ring = 0.6283 m (R_ring is U), xi_0 = lambda_L/kappa.  The band is C at its measured spread, 0.1071 to 0.1122.  The box ran L_ring/xi_0 from 64 to 256; a row outside it is an extrapolation of the independent-domain scaling and is marked.  The edge is the Kibble-Zurek part of W_nat only; the trapped ambient flux is not in it (finding F11).  Upper edge: A6.U1 (A6.U2 does not bind, 10.3).

| kappa | lambda_L / dx | L_ring/xi_0 | in the box's range | W_nat (A6.L1) | band (C spread) | A6 window | G6 | pick (middle) | margins (low / high) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3 | 1 | 3.77 | no (extrapolated) | 0.6578 | 0.6502 to 0.6655 | [0.6578, 1.34e+13] | OK | 2.97e+06 | 4.52e+06 / 4.52e+06 |
| 0.3 | 0.5 | 7.54 | no (extrapolated) | 0.9302 | 0.9195 to 0.9412 | [0.9302, 1.34e+13] | OK | 3.54e+06 | 3.8e+06 / 3.8e+06 |
| 0.3 | 0.25 | 15.08 | no (extrapolated) | 1.316 | 1.3 to 1.331 | [1.316, 1.34e+13] | OK | 4.21e+06 | 3.2e+06 / 3.2e+06 |
| 0.5 | 1 | 6.283 | no (extrapolated) | 0.8492 | 0.8394 to 0.8592 | [0.8492, 1.34e+13] | OK | 3.38e+06 | 3.98e+06 / 3.98e+06 |
| 0.5 | 0.5 | 12.57 | no (extrapolated) | 1.201 | 1.187 to 1.215 | [1.201, 1.34e+13] | OK | 4.02e+06 | 3.35e+06 / 3.35e+06 |
| 0.5 | 0.25 | 25.13 | no (extrapolated) | 1.698 | 1.679 to 1.718 | [1.698, 1.34e+13] | OK | 4.78e+06 | 2.81e+06 / 2.81e+06 |
| 0.7071 | 1 | 8.886 | no (extrapolated) | 1.01 | 0.9982 to 1.022 | [1.01, 1.34e+13] | OK | 3.68e+06 | 3.65e+06 / 3.65e+06 |
| 0.7071 | 0.5 | 17.77 | no (extrapolated) | 1.428 | 1.412 to 1.445 | [1.428, 1.34e+13] | OK | 4.38e+06 | 3.07e+06 / 3.07e+06 |
| 0.7071 | 0.25 | 35.54 | no (extrapolated) | 2.02 | 1.996 to 2.043 | [2.02, 1.34e+13] | OK | 5.21e+06 | 2.58e+06 / 2.58e+06 |
| 1 | 1 | 12.57 | no (extrapolated) | 1.201 | 1.187 to 1.215 | [1.201, 1.34e+13] | OK | 4.02e+06 | 3.35e+06 / 3.35e+06 |
| 1 | 0.5 | 25.13 | no (extrapolated) | 1.698 | 1.679 to 1.718 | [1.698, 1.34e+13] | OK | 4.78e+06 | 2.81e+06 / 2.81e+06 |
| 1 | 0.25 | 50.27 | no (extrapolated) | 2.402 | 2.374 to 2.43 | [2.402, 1.34e+13] | OK | 5.68e+06 | 2.37e+06 / 2.37e+06 |
| 2 | 1 | 25.13 | no (extrapolated) | 1.698 | 1.679 to 1.718 | [1.698, 1.34e+13] | OK | 4.78e+06 | 2.81e+06 / 2.81e+06 |
| 2 | 0.5 | 50.27 | no (extrapolated) | 2.402 | 2.374 to 2.43 | [2.402, 1.34e+13] | OK | 5.68e+06 | 2.37e+06 / 2.37e+06 |
| 2 | 0.25 | 100.5 | yes | 3.397 | 3.358 to 3.437 | [3.397, 1.34e+13] | OK | 6.76e+06 | 1.99e+06 / 1.99e+06 |
| 5 | 1 | 62.83 | no (extrapolated) | 2.685 | 2.654 to 2.717 | [2.685, 1.34e+13] | OK | 6.01e+06 | 2.24e+06 / 2.24e+06 |
| 5 | 0.5 | 125.7 | yes | 3.798 | 3.754 to 3.842 | [3.798, 1.34e+13] | OK | 7.15e+06 | 1.88e+06 / 1.88e+06 |
| 5 | 0.25 | 251.3 | yes | 5.371 | 5.309 to 5.434 | [5.371, 1.34e+13] | OK | 8.5e+06 | 1.58e+06 / 1.58e+06 |
| 10 | 1 | 125.7 | yes | 3.798 | 3.754 to 3.842 | [3.798, 1.34e+13] | OK | 7.15e+06 | 1.88e+06 / 1.88e+06 |
| 10 | 0.5 | 251.3 | yes | 5.371 | 5.309 to 5.434 | [5.371, 1.34e+13] | OK | 8.5e+06 | 1.58e+06 / 1.58e+06 |
| 10 | 0.25 | 502.7 | no (extrapolated) | 7.595 | 7.508 to 7.685 | [7.595, 1.34e+13] | OK | 1.01e+07 | 1.33e+06 / 1.33e+06 |

Reading: W_nat is a few quanta (1 to 7.595 over the rows) against an upper edge of 1.34e+13, so the window is G6 OK by a factor of order 1e12 whichever kappa is adopted; the pick is the geometric middle and both margins are about 1e6 or more.  The sheet adopts none of these middles as a pick: W_th is the builder's number (the lower edge only keeps a chance ring out, the upper is a 1 kJ budget), and the middle is a number no case asks for.  The lower edge matters for the gate (a ring that closes by chance has W up to W_nat) and not for the width of the window.  W_nat grows as sqrt(kappa/lambda_L): a screening length 10 times shorter raises it 3.2 times.

### 10.3 CR8 into A6.U2: the surgery edge

| kappa | eps_1 (Phi_0M^2/(mu_M0 lambda^2)) | tension at lambda_L = dx (J/m) | R_2 | R_3 | A6.U2 / A6.U1 at lambda_L = dx | at dx/100 | at dx/1e4 | at dx/1e6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3 | 0.05663 | 7.71e-23 | 0.901 | 0.851 | 1 | 1 | 1 | 0.7261 |
| 0.5 | 0.06907 | 9.4e-23 | 0.958 | 0.935 | 1 | 1 | 1 | 0.6789 |
| 0.7071 | 0.07958 | 1.08e-22 | 1 | 1 | 1 | 1 | 1 | 0.6422 |
| 1 | 0.09205 | 1.25e-22 | 1.046 | 1.071 | 1 | 1 | 0.9999 | 0.6022 |
| 2 | 0.1236 | 1.68e-22 | 1.146 | 1.231 | 1 | 1 | 0.9999 | 0.5163 |
| 5 | 0.1783 | 2.43e-22 | 1.288 | 1.476 | 1 | 1 | 0.9999 | 0.407 |
| 10 | 0.2272 | 3.09e-22 | 1.391 | 1.671 | 1 | 1 | 0.9999 | 0.3389 |

Reading: the tension of one quantum at lambda_L = dx is about 1e-22 J/m, so the surgery of a ring at W_human costs far under a joule against E_src = 1000 J and A6.U2 equals A6.U1 to many digits; it starts to bind only when lambda_L is about 1e-6 dx or finer (the tension goes as 1/lambda_L^2).  The edge is therefore closed in the sense that matters: it is not a second upper edge for any lambda_L the grid could carry.  R_W (columns R_2, R_3) is the lab's departure from the sheet's linear K_rim = W x tension for W quanta merged in one tube: 0.85 to 1.67 over the scan; it changes no window because the surgery term is negligible (finding F12).

### 10.4 CR7 into A10 lambda_L

| kappa | w_psi/xi | f = max(w_psi, lambda_B)/lambda | border width in cells at lambda_L = dx | A10L upper edge (m) | binding | against the sheet's dx | verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.3 | 1.35 | 4.499 | 4.499 | 0.01111 | A10L.U2 | 0.2223 | ONE-SIDED |
| 0.5 | 1.355 | 2.71 | 2.71 | 0.01845 | A10L.U2 | 0.369 | ONE-SIDED |
| 0.7071 | 1.363 | 1.928 | 1.928 | 0.02593 | A10L.U2 | 0.5187 | ONE-SIDED |
| 1 | 1.376 | 1.376 | 1.376 | 0.03634 | A10L.U2 | 0.7267 | ONE-SIDED |
| 2 | 1.413 | 1 | 1 | 0.04998 | A10L.U2 | 0.9995 | ONE-SIDED |
| 5 | 1.468 | 1 | 1 | 0.05 | A10L.U2 | 0.9999 | ONE-SIDED |
| 10 | 1.498 | 1 | 1 | 0.05 | A10L.U2 | 0.9999 | ONE-SIDED |

Reading: the border is 1.35 to 1.50 xi for any kappa, so it is xi-limited below kappa about 1.4 and lambda-limited above.  For kappa >= 2 the sheet's lambda_L <= dx is right to 0.05% (A10L.U2 gives 0.04998 m, 0.04999 m); at kappa = 1 it is 27% tighter (0.0363 m), at 0.5 it is 63% tighter (0.0185 m).  If R0 T10's 'a few cells' is read as 4 cells (the box's statement, not an owner choice) the edge is f/4 times looser than the sheet's one cell.  The lower edge (W10b, cells per screening length for the solve) is not given by any box number and stays OPEN; A10 T_pair (A10T) is not touched by M-Lab 3b (the box held T fixed; xi(T) near T_pair is reported, not scanned, F-D5) and stays as it was.

### 10.5 CR9: no window reads it

The pinning force over the tension is a Bucket C ratio with no Bucket A dial: it bears on the Peierls drag b_P (B9) and on case C155 (engraved geometry), not on A6 or A10.  The box's verdict is UNCLEAR: patches are exported and converged (f_p xi/eps_1 0.017 to 0.145 at r_p = xi, kappa 0.7 to 5, falling in xi units as kappa grows), and the hole force is not obtainable with the constrained-zero method (the winding jumps branch); the 3D pin and the transport-current check were not run.  Nothing enters the solver.

### 10.6 Findings for the sheet (Level 1)

**F10. Kappa was the missing decision, and is taken (run 11).**  CR7, CR8 and CR12 are all functions of kappa = lambda_L/xi (the box's F-D3).  Reply 15 adopted kappa = 2.0 (type II), so A6 closes by default and the A10 upper edge is written by CR7; what stays open is the lower edge of lambda_L (W10b), which no box number gives.

**F11. W_nat is only half computed.**  The box gives the Kibble-Zurek winding.  The other part, flux trapped from the ambient field when the ring condenses, is on the sheet (B7, T3) and not in the solver.  With the solver's own flux-count formula (the W_bolt row) at the planet's 65 microtesla, k_x = 0.0001, g_M = 1 and a 10 cm ring that count is about 9.875e+04 quanta, four to five orders above the Kibble-Zurek part.  Whether a field-cooled ring traps it in this form depends on how T3 couples the planet's ordinary field to the magic flux; the sheet should say, because if it does the lower edge of A6 is that number and the pick moves to about 1e9 (the window stays G6 OK).  Not entered as an edge: the formula is a reference, not a sheet law.

**F12. R_W departs from the sheet's linear K_rim** (box finding, conditional on kappa): merged W-quanta tubes cost 15% to 45% more than W separate quanta at kappa = 2 to 5 for W = 2 to 3, and less for kappa below 0.707.  It changes no window here because the surgery energy is negligible at lambda_L near dx.

**F13. The box's literal gates.**  A4's core-slope interval at kappa = 20 fails as written (the interval is the kappa-to-infinity value) and A6's type-I limit passes only under an extrapolation chosen after the data; neither enters a window.  CR12's tau_Q exponent is -0.23, not the mean-field -1/3, so xi_hat at slower quenches is longer than the Kibble-Zurek rule; the solver uses the fastest quench the box ran, the conservative end, and a quench faster than 20 tau_0 was not run.

### 10.7 The kappa dial (sheet A13, run 11)

Window [1/sqrt 2, 5] = [0.7071, 5], pick 2 (inside: True), margins 2.828 (low) and 2.5 (high).  Lower edge [use]: type II is needed for stable, quantised, pinnable flux tubes (D2; C154, C155, CR9): below 1/sqrt 2 the tube is thermodynamically unstable, flux enters as normal domains at H_c and merged quanta bind (3b: R_W < 1, wall energy sigma > 0).  The box measured the boundary at 0.707102 (A5) and 0.7071001 (A6).  Upper edge: reply 15's 5.0, ASM, no derivation given (the box ran kappa = 5 on one coarse grid for B3 only).  At kappa = 2 the box gives H_c1/H_c = 0.549, f = max(w_psi, lambda_B)/lambda = 1 (a border of one cell at lambda_L = dx), R_2 = 1.146, R_3 = 1.231 (a merged tube costs more than separate quanta, so a rim of W quanta is W separated tubes).
