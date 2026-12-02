# M-Lab 1 report: Bucket A windows (Level 1 target sheet v1.4, run 2)

Produced by `lab/magicL/l1_windows.py` (tests: `test_l1_windows.py`).  Every window below is arithmetic on the inputs listed at the end; nothing is fitted and no window is opened by choosing a number.  Method: reply 11 section 2 and sheet section 7.  Sheet v1.4 is marked 'verification pending'; this run is part of that verification.

**How to read it.**  A bound is a lower or an upper edge on the dial, an inequality in physical units.  Its status is the weakest status of the inputs it reads (an edge it reads from another dial counts): SRC (every input cited), ASM (the sheet declared an input ASSUMED, or an owner option supplied it), U (an input marked unverified), or OPEN (the bound needs a decision or a lab number; it carries a question and never enters a window).  The window is [largest lower edge, smallest upper edge].  The pick is the geometric middle.  G6 verdict: OK is a factor of 10 or more, NARROW 2 to 10, KNIFE under 2, EMPTY means the edges cross, ONE-SIDED means an edge is OPEN so no pick exists.  The sheet's edge kinds are shown as [use], [A2], [G4].

**Defaults.**  The default run uses the sheet's own ASSUMED defaults: O1(a) sizes, O6(a) band.  O3 and O5 have no default (OPEN); their windows appear only under an option.  Section 3 shows every owner item under every option (* marks the sheet's recommendation).

## 0. Headline

- **A2 joint window is non-empty and wide.**  Edges e_1 >= 1e+04 J/kg, r >= 2, e_1 r <= 1e+06 J/kg.  Slack S = 50; equal margin m = 3.684 on all three edges.  Pick e_1 = 3.684e+04, r = 7.368, e_cap = 2.71e+05 J/kg.  The sheet's pick (3.7e4, 7.4, e_cap 2.7e5) is inside, with margins 3.70 (e_1 floor), 3.70 (r floor), 3.65 (product).  Run 1's EMPTY A2 windows were caused by the old IR5; the new law removes them.
- **Store law (IR5 v1.4) holds:** |s_*| <= 1 over a sweep of fields and temperatures, odd in B (residual 0.0e+00), zero at T_c.  Lava stays safe.
- **Windows by dial (default):** A1 [none, 6.304] ONE-SIDED; A2e [1e+04, 5e+05] OK; A2r [2, 100] OK; A2p [2e+04, 1e+06] OK; A3 [none, 0.9987] ONE-SIDED; A4 [1e-06, 0.1411] OK; A4p [5.56e-16, 5.45e-14] OK; A5 [2e+09, 5.73e+12] OK; A6 [none, 1.34e+13] ONE-SIDED; A7 [1.13e-06, 0.3974] OK; A8 [none, none] UNBOUNDED; A9 [none, none] UNBOUNDED; A10T [none, 275] ONE-SIDED; A10L [none, 0.05] ONE-SIDED; A11 [1, none] ONE-SIDED; A12 [none, 1] ONE-SIDED.

## 0.1 Run 1 to run 2

Run 1 solved sheet v1.1.  What changed in the solver and why:

1. **IR5 store law.**  v1.1: s_* = B_par / B_c(T), unbounded near T_c, so three bounds (A2e.U2, A2r.U2, A2r.L2) emptied both A2 windows.  v1.4: signed, saturating, amplitude (1 - T/T_c)^(1/2), |s_*| <= 1.  Those three bounds are deleted (their cause is gone), and run 1's scenario 'IR5 clamped' is now the only reading.  Section 6.1 checks the law.
2. **A2a and A2b are one joint window** under e_1 r M_ore <= E_bolt: the three edges, the region, the equal-margin pick and the margins are in section 2 (a new dial A2p carries the product).
3. **Doorway gate is an organisation test** (T_ring < T_pair, n_s >= n_s0/2, W >= W_th, E_surg paid).  Deleted: A6.L2 (thermal energy n_kT k_B T, weaker than every other edge), A6.L3 (the missing organisation test, now in the gate).  A6.L1 is now W_nat (CR12) and OPEN; the bolt flux of run 1 is a reference row only.  New OPEN upper edges A6.U2 (E_surg, CR8) and A6.U3 (W_max, j_c) follow from T7.  A6 is ONE-SIDED, not the [9.1e9, 1.3e13] window of run 1.
4. **A1 is g_M, not alpha_M** (alpha_M = alpha_EM g_M^2).  The leak edge is g_M <= 6.3 at the sheet's quoted k_x = 1e-2 (run 1: alpha_M <= 0.29, the same number); the granite bound is gone from the sheet (run 1 F3 found it did not bound alpha_M).
5. **A7 upper edge moved:** run 1 used k_x <= 1e-2 from R6.1; the sheet now assumes neutral carriers, so the upper edge is the pump (O5, OPEN until an option is chosen) and the leak edge 0.40.  The pick is the middle of the window under each O5 option.
6. **Casting band, hum, light-like speed (O6) are ASSUMED defaults**, so A4 and A5 have windows: A4 [1e-6, 0.14], A5 [2e9, 5.7e12] (run 1: UNBOUNDED and a one-edge window).  A5's lower edge includes the G6 factor 2 as the sheet writes it.
7. **Status changes:** the leak threshold, the 40-tick cadence, lambda_L <= one cell and the hum and band are ASM now (run 1: SRC), so the strict SRC-only table is thinner.
8. **New dial A12 (f_k)**; new owner windows for O1, O3, O5, O6; the chiral and doorway bounds are otherwise unchanged.  F5 (direction of the sheet's columns) is closed: the sheet follows the inequality now.

## 1. Windows

| Dial | min | max | max/min | pick (middle; A2: joint pick) | G6 verdict | binding lower | binding upper | sheet pick | sheet pick margins (low / high) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 g_M = q_M/e (alpha_M = alpha_EM g_M^2) | none | 6.304 | none | none | ONE-SIDED | - | A1.U1 | none | - |
| A2e e_1 (J/kg), store energy per kg at s = 1 | 1e+04 | 5e+05 | 50 | 3.684e+04 | OK | A2e.L1 | A2e.U1 | 3.7e+04 | 3.7 / 13.5 |
| A2r r = e_cap / e_1 (cracking ratio) | 2 | 100 | 50 | 7.368 | OK | A2r.L1 | A2r.U1 | 7.4 | 3.7 / 13.5 |
| A2p e_cap = e_1 r (J/kg), the product | 2e+04 | 1e+06 | 50 | 2.71e+05 | OK | A2p.L1 | A2p.U1 | 2.7e+05 | 13.5 / 3.7 |
| A3 eta_b (field watts per fuel watt at sigma = 1) | none | 0.9987 | none | none | ONE-SIDED | - | A3.U1 | none | - |
| A4 x = omega_0,air / omega_cast (default air) | 1e-06 | 0.1411 | 1.41e+05 | 0.000376 | OK | A4.L1 | A4.U1 | 0.00037 | 370 / 381 |
| A4p delta = 1 - omega_0/omega of a slow-air pack pulse (O2 knife check, not a sheet dial) | 5.56e-16 | 5.45e-14 | 98.01 | 5.51e-15 | OK | A4p.L1 | A4p.U1 | none | - |
| A5 f_max (Hz), bandwidth of the low-pass on sources | 2e+09 | 5.73e+12 | 2865 | 1.07e+11 | OK | A5.L3 | A5.U1 | 1e+11 | 50 / 57.3 |
| A6 W_th (flux quanta of a doorway ring) | none | 1.34e+13 | none | none | ONE-SIDED | - | A6.U1 | none | - |
| A7 k_x (eps_x = k_x g_M) | 1.13e-06 | 0.3974 | 3.51e+05 | 0.000671 | OK | A7.L1 | A7.U2 | 0.0001 | 88.4 / 3.97e+03 |
| A8 g_chi (J s), g_Q (J/m^3) | none | none | none | none | UNBOUNDED | - | - | none | - |
| A9 K p (J), chiral stiffness times pitch | none | none | none | none | UNBOUNDED | - | - | none | - |
| A10T T_pair (K), condensate pairing temperature | none | 275 | none | none | ONE-SIDED | - | A10T.U1 | none | - |
| A10L lambda_L (m), London screening length | none | 0.05 | none | none | ONE-SIDED | - | A10L.U1 | none | - |
| A11 tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n | 1 | none | none | none | ONE-SIDED | A11.L1 | - | none | - |
| A12 f_k (fraction of a crack's energy that moves fragments) | none | 1 | none | none | ONE-SIDED | - | A12.U1 | none | - |

Units: A1: 1; A2e: J/kg; A2r: 1; A2p: J/kg; A3: 1; A4: 1; A4p: 1; A5: Hz; A6: 1; A7: 1; A8: J s; A9: J; A10T: K; A10L: m; A11: s; A12: 1.  A7's sheet pick 1e-4 is the O5(b) pick, so under the default (E_allow OPEN) its margin is read against the leak edge.

### 1.1 Strict windows (only fully sourced bounds, status SRC)

| Dial | min | max | max/min | verdict | lower from | upper from |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | none | none | none | UNBOUNDED | - | - |
| A2e | none | none | none | UNBOUNDED | - | - |
| A2r | 2 | none | none | ONE-SIDED | A2r.L1 | - |
| A2p | none | none | none | UNBOUNDED | - | - |
| A3 | none | none | none | UNBOUNDED | - | - |
| A4 | none | none | none | UNBOUNDED | - | - |
| A4p | none | none | none | UNBOUNDED | - | - |
| A5 | 30 | none | none | ONE-SIDED | A5.L1 | - |
| A6 | none | none | none | UNBOUNDED | - | - |
| A7 | none | none | none | UNBOUNDED | - | - |
| A8 | none | none | none | UNBOUNDED | - | - |
| A9 | none | none | none | UNBOUNDED | - | - |
| A10T | none | none | none | UNBOUNDED | - | - |
| A10L | none | none | none | UNBOUNDED | - | - |
| A11 | 0.025 | none | none | ONE-SIDED | A11.L0 | - |
| A12 | none | 1 | none | ONE-SIDED | - | A12.U1 |

Only A2r (r >= 2, G6), A5 (brain 30 Hz, Q2.4) and A12 (f_k <= 1) have a fully sourced edge.  Everything else reads a sheet-ASSUMED or unverified number.

### 1.2 Sheet picks against the solved windows (default and every option the sheet gives a pick for)

| Option | Dial | sheet pick | solver pick | min | max | inside? |
| --- | --- | --- | --- | --- | --- | --- |
| O1(a) | A2e | 3.7e+04 | 3.684e+04 | 1e+04 | 5e+05 | yes; solver pick differs by 0.4 % |
| O1(a) | A2r | 7.4 | 7.368 | 2 | 100 | yes; solver pick differs by 0.4 % |
| O1(a) | A2p | 2.7e+05 | 2.71e+05 | 2e+04 | 1e+06 | yes; solver pick differs by 0.5 % |
| O1(b) | A2e | 7900 | 7937 | 1000 | 5e+05 | yes; solver pick differs by 0.5 % |
| O1(b) | A2r | 16 | 15.87 | 2 | 1000 | yes; solver pick differs by 0.8 % |
| O1(b) | A2p | 1.3e+05 | 1.26e+05 | 2000 | 1e+06 | yes; solver pick differs by 3.2 % |
| O1(c) | A2e | 1e+06 | 1e+06 | 1e+06 | 1e+06 | yes; solver pick differs by 0.0 % |
| O1(c) | A2r | 4 | 4 | 2 | 8 | yes; solver pick differs by 0.0 % |
| O5(a) | A7 | 3e-05 | 3.36e-05 | 1.13e-06 | 0.001 | yes; solver pick differs by 10.8 % |
| O5(b) | A7 | 0.0001 | 0.000106 | 1.13e-06 | 0.01 | yes; solver pick differs by 6.0 % |
| O5(c) | A7 | 0.0003 | 0.000336 | 1.13e-06 | 0.1 | yes; solver pick differs by 10.8 % |
| O6(a) | A4 | 0.00037 | 0.000376 | 1e-06 | 0.1411 | yes; solver pick differs by 1.5 % |
| O6(a) | A5 | 1e+11 | 1.07e+11 | 2e+09 | 5.73e+12 | yes; solver pick differs by 6.6 % |
| O6(b) | A4 | 0.021 | 0.02088 | 0.001 | 0.4359 | yes; solver pick differs by 0.6 % |
| O6(b) | A5 | 3.4e+09 | 3.39e+09 | 2e+06 | 5.73e+12 | yes; solver pick differs by 0.4 % |
| O6(c) | A4 | 2.1e-05 | 2.11e-05 | 1e-08 | 0.04471 | yes; solver pick differs by 0.7 % |
| O6(c) | A5 | 1.1e+12 | 1.07e+12 | 2e+11 | 5.73e+12 | yes; solver pick differs by 2.8 % |

## 2. The joint A2 window (e_1, r, e_1 r M_ore <= E_bolt)

The three edges (all read from the bounds in section 5; margin 1):

| Edge | Inequality | Value | Status |
| --- | --- | --- | --- |
| e_1 floor [use] | e_1 >= E_spark / m_gem | 1e+04 J/kg | ASM |
| r floor [use, G6] | r >= G6 factor | 2 | SRC |
| product ceiling [G4] | e_1 r <= E_bolt / M_ore | 1e+06 J/kg | ASM |

**Region.**  In log coordinates (ln e_1, ln r) it is a right triangle with corners (e_lo, r_lo) = (1e+04, 2), (e_lo, P/e_lo) = (1e+04, 100) and (P/r_lo, r_lo) = (5e+05, 2).  Projections: e_1 in [1e+04, 5e+05] J/kg, r in [2, 100], e_cap in [2e+04, 1e+06] J/kg.  Slack S = P/(e_lo r_lo) = 50 (non-empty iff S >= 1); log-area (ln S)^2/2 = 7.652.  The one-dial projections are the corner windows of the table in section 1 (A2e, A2r, A2p).

**Equal-margin pick.**  Margin m on every edge: m^3 = S, so m = 3.684 (the centroid of the triangle).  e_1 = m e_lo = 3.684e+04 J/kg, r = m r_lo = 7.368, e_cap = 2.71e+05 J/kg.  Margins at this pick: e_1 floor 3.684, r floor 3.684, product 3.684.

**The sheet's joint pick** e_1 = 3.7e4 J/kg, r = 7.4, e_cap = 2.7e5 J/kg (rounded): inside = True.  Margins 3.700 on the e_1 floor, 3.700 on the r floor, 3.652 on the product (the rounding lowers the product margin from 3.684).  The gem holds e_1 m_gem = 3700 J at s = 1; it cracks at 2.738e+04 J.  Against the sheet's margin-2 edges (e_1 >= 2e+04, r >= 4, e_1 r <= 5e+05) the sheet pick has 1.85, 1.85 and 1.83.  The margin-2 region is non-empty: True.

**G6 slices through the pick.**  With r at its pick, e_1 may range over [1e+04, 1.36e+05] (factor 13.57); with e_1 at its pick, r may range over [2, 27.14] (factor 13.57).  Both pass G6 (10 or more).

**Owner item O1 (gem class and sizes).**  The window under each option:

| Option | e_1 floor | r floor | e_1 r ceiling | S | non-empty | pick (e_1, r) | margin m | sheet pick margins (e_1, r, product) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O1(a) * | 1e+04 | 2 | 1e+06 | 50 | yes | 3.684e+04, 7.368 | 3.684 | 3.70 / 3.70 / 3.65 |
| O1(b) | 1000 | 2 | 1e+06 | 500 | yes | 7937, 15.87 | 7.937 | 7.90 / 8.00 / 7.91 |
| O1(c) | 1e+06 | 2 | 8e+06 | 4 | yes | 1e+06, 4 | 2 | 1.00 / 2.00 / 2.00 |

Option (c) pins e_1 = 1e6 J/kg.  At the sheet's default 1e3 kg of ore the window is EMPTY (r would have to stay under 1, below the floor 2).  It is non-empty only for ore of at most E_bolt/(e_1 r_lo) = 500 kg, and the sheet's 125 kg keeps margin 2 on both r and the product.  In the table the (c) row uses 125 kg.  In (c) the r window is [2, 8], factor 4: NARROW (G6 margin 2 on each side, no more).  The e_1 row of (c) is KNIFE because the option pins e_1 on purpose; it is a choice, not a failure.  In the O1 rows of section 3 the pick column is the joint equal-margin pick, not the middle of the one-dial projection.

**Owner sizes: equal-margin factor m = (E_bolt m_gem / (M_ore E_spark r_lo))^(1/3)** for the 1 kJ spark (m < 1 means EMPTY; G6 margin 2 on every edge needs m >= 2, i.e. m^3 >= 8):

| gem mass | ore 1e2 kg | ore 1e3 kg | ore 1e4 kg |
| --- | --- | --- | --- |
| 0.01 kg | 3.68 | 1.71 | 0.79 |
| 0.1 kg | 7.94 | 3.68 | 1.71 |
| 1 kg | 17.10 | 7.94 | 3.68 |

Heavier gems and smaller ore bodies help; the window is non-empty iff m_gem >= M_ore E_spark r_lo / E_bolt (0.002 kg at the defaults).  The spark itself is the other owner number: the sheet uses the 1 kJ end of 'a kJ to 100 kJ'.  Smallest gem for a spark of E_s at 1e3 kg of ore:

| spark | gem, raw edges (m = 1) | gem, G6 margin 2 on every edge (m = 2) |
| --- | --- | --- |
| 1000 J | 0.002 kg | 0.008 kg |
| 10000 J | 0.02 kg | 0.08 kg |
| 100000 J | 0.2 kg | 0.8 kg |

## 3. Owner items: windows under each option

Columns: option (* = sheet recommendation), dial, min, max, max/min, verdict, geometric middle, the sheet's own pick for that option (none when the sheet gives none), whether the sheet's pick is inside, and the margins of the sheet's pick (or, with none, of the middle) from the lower and the upper edge.

**O1: gem class and sizes (A2)**

| Option | Dial | min | max | max/min | G6 verdict | pick | sheet pick | inside? | margins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O1(a) * | A2e | 1e+04 | 5e+05 | 50 | OK | 3.684e+04 | 3.7e+04 | yes | 3.7 / 13.5 |
| O1(a) * | A2r | 2 | 100 | 50 | OK | 7.368 | 7.4 | yes | 3.7 / 13.5 |
| O1(a) * | A2p | 2e+04 | 1e+06 | 50 | OK | 2.71e+05 | 2.7e+05 | yes | 13.5 / 3.7 |
| O1(b) | A2e | 1000 | 5e+05 | 500 | OK | 7937 | 7900 | yes | 7.9 / 63.3 |
| O1(b) | A2r | 2 | 1000 | 500 | OK | 15.87 | 16 | yes | 8 / 62.5 |
| O1(b) | A2p | 2000 | 1e+06 | 500 | OK | 1.26e+05 | 1.3e+05 | yes | 65 / 7.69 |
| O1(c) | A2e | 1e+06 | 1e+06 | 1 | KNIFE | 1e+06 | 1e+06 | yes | 1 / 1 |
| O1(c) | A2r | 2 | 8 | 4 | NARROW | 4 | 4 | yes | 2 / 2 |
| O1(c) | A2p | 2e+06 | 8e+06 | 4 | NARROW | 4e+06 | none | - | 2 / 2 |

**O3: burst time (A3)**

| Option | Dial | min | max | max/min | G6 verdict | pick | sheet pick | inside? | margins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O3(a) | A3 | 1.2 | 0.9987 | 0.8322 | EMPTY | none | none | - | - |
| O3(b) * | A3 | 0.4 | 0.9987 | 2.497 | NARROW | 0.632 | none | - | 1.58 / 1.58 |
| O3(c) | A3 | 0.2 | 0.9987 | 4.993 | NARROW | 0.4469 | none | - | 2.23 / 2.23 |

**O5: lightning pump (A7, A1)**

| Option | Dial | min | max | max/min | G6 verdict | pick | sheet pick | inside? | margins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O5(a) | A7 | 1.13e-06 | 0.001 | 883.8 | OK | 3.36e-05 | 3e-05 | yes | 26.5 / 33.3 |
| O5(b) * | A7 | 1.13e-06 | 0.01 | 8838 | OK | 0.000106 | 0.0001 | yes | 88.4 / 100 |
| O5(c) | A7 | 1.13e-06 | 0.1 | 8.838e+04 | OK | 0.000336 | 0.0003 | yes | 265 / 333 |

**O6: casting band, hum, light-like speed (A4, A5)**

| Option | Dial | min | max | max/min | G6 verdict | pick | sheet pick | inside? | margins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| O6(a) * | A4 | 1e-06 | 0.1411 | 1.41e+05 | OK | 0.000376 | 0.00037 | yes | 370 / 381 |
| O6(a) * | A5 | 2e+09 | 5.73e+12 | 2865 | OK | 1.07e+11 | 1e+11 | yes | 50 / 57.3 |
| O6(b) | A4 | 0.001 | 0.4359 | 435.9 | OK | 0.02088 | 0.021 | yes | 21 / 20.8 |
| O6(b) | A5 | 2e+06 | 5.73e+12 | 2.87e+06 | OK | 3.39e+09 | 3.4e+09 | yes | 1.7e+03 / 1.69e+03 |
| O6(c) | A4 | 1e-08 | 0.04471 | 4.47e+06 | OK | 2.11e-05 | 2.1e-05 | yes | 2.1e+03 / 2.13e+03 |
| O6(c) | A5 | 2e+11 | 5.73e+12 | 28.65 | OK | 1.07e+12 | 1.1e+12 | yes | 5.5 / 5.21 |

O3 reading: at the 2.5 kW peak, 10 s needs eta_b >= 1.2, above the 0.9987 no-fireball ceiling: EMPTY, as the sheet says ('impossible without a store').  30 s gives [0.4, 0.9987], factor 2.5 (NARROW, passes G6 by a little); 60 s gives [0.2, 0.9987], factor 5.  P_peak is (u) (B2), so these are U windows.

O5 reading: the picks 3.3e-5, 1.1e-4 and 3.3e-4 the solver finds match the sheet's 3e-5, 1e-4, 3e-4.  The pump bounds k_x g_M, not g_M: for A1 it matters only through the k_x pick (table under A1.U2 in section 5).  If carriers carried ordinary charge (R6.1) k_x would be pinned to 1e-2 to 1e-1 x g_M, which needs (c); the sheet assumes they do not.

O6 reading: the solver's middles for A4 and A5 match the sheet's hand picks under all three options (section 1.2).  The band edge reading in section 4 (F3) is stricter.

## 4. Findings for the owner (each is arithmetic on the inputs, not a choice)

**F1. The A2 joint window is the strongest result of the run, and it rests on two assumed sizes.**  m = 3.684 on three edges at 0.1 kg and 1e3 kg.  A 100 kJ spark from the same pair is EMPTY (smallest gem 0.2 kg at 1e3 kg of ore, raw edges; 0.8 kg with margin 2).  The window depends on gem and ore size only through m_gem / M_ore; the sheet's O1 picks one point on that line.

**F2. Option O1(c) (chemical-like e_1) cannot coexist with a tonne of ore.**  At 1e3 kg the joint window is EMPTY; the ore cap of 125 kg in the sheet is the consequence of margin 2, and the raw ceiling is 500 kg.  The sheet states the cap; the solver confirms it.

**F3. A4's light-like edge reads the reference frequency, not the band bottom.**  Light-like at 0.99 c must hold at the lowest casting frequency, where omega_0/omega is larger.  In absolute omega_0 the window is [f_hum, f_band_bot sqrt(1 - beta^2)]:

| Option | window (Hz) | factor | G6 verdict | middle (Hz) | sheet's A4 factor |
| --- | --- | --- | --- | --- | --- |
| O6(a) | [100, 1.41e+05] | 1411 | OK | 3756 | 1.41e+05 |
| O6(b) | [100, 435.9] | 4.359 | NARROW | 208.8 | 435.9 |
| O6(c) | [100, 4.47e+07] | 4.47e+05 | OK | 6.687e+04 | 4.47e+06 |

O6(b) (kilometre wavelengths) is NARROW on the band-bottom reading, a factor 4.4, where the sheet's own arithmetic says 440.  O6(a) and O6(c) stay wide.  The sheet's window is correct if 'omega_cast' means the frequency of the cast in question; it fails for a cast at the low end of the band unless omega_0 is chosen per frequency.  Decision for the sheet: state which.

**F4. The old A6 window [9.1e9, 1.3e13] is gone, honestly.**  Its lower edge was the raw flux of a bolt, which the organisation gate (i) makes irrelevant: every G4 environment fails gate (i) at T_pair < 275 K (section 6.2).  The true lower edge W_nat (CR12) is OPEN until M-Lab 3b.  Two upper edges the sheet's A6 row does not list follow from T7: surgery (A6.U2, CR8) and the wire's critical current (A6.U3, B9).  The human-ring edge 1.34e+13 is an upper bound that the surgery cost only lowers.

**F5. A1's quoted 6.3 is the leak at k_x = 1e-2, which is not a pick under any O5 option.**  At the picks 3e-5, 1e-4, 3e-4 the leak edge is 115, 63, 36.4; the pump edge under the matching option is 33.3, 100, 333 (g_M <= sqrt(E_allow/E_bolt)/k_x).  At k_x = 1e-2 the pump would allow only g_M <= 0.1 under (a) and 1 under (b): the quote is consistent only with (c).  A1 stays ONE-SIDED either way (its lower edge needs p_ref, OQ15).

**F6. Quoted ambient-charge numbers are T near 0 values.**  The sheet's s = 1.5e-7 (65 microtesla) and 8e-4 (0.35 T) for a gem class are the target at T = 0.  Over temperature the unlimited target peaks near T_c at 0.00029 and 0.021; the passive limiter (independent of T) holds s to 2.9e-07 and 0.0016.  Still harmless: at most 92.28 J in 1e3 kg of gem-class ore.  The sheet should say 'at T well below T_c' or quote the limiter value.

**F7. Lava is safe with margin even without the limiter.**  Magnetite at s = 1 over a 5e7 kg flow holds 1.3e+08 J, 7.7 times under one bolt; with the saturating law and the limiter in the planetary field (65 microtesla) it holds 33.16 J.  (Flow mass is (u); in a 0.35 T region magnetite saturates, s = 1, and the first number applies.)

**F8. Windows that stay OPEN after the sheet's updates:** A1 lower (OQ15), A3 lower and A7 upper until O3 and O5 are chosen, A6 lower (CR12) and both new upper edges, A8 (W8), A9 (W9, OQ34), A10 T_pair lower (W10) and lambda_L lower (W10b), A11 upper (W11), A12 lower and the cap (O4).  None is tuned; each names its question.

**F9. O2 knife confirmed.**  The slow-air cutoff pack needs omega_0/omega held to a width of 5.4e-14 (486 double-precision units); a spectrum that narrow is a pulse of 2.95e+09 s at 1000 Hz; 2.95e+06 s at 1e+06 Hz; 2.95e+03 s at 1e+09 Hz (49 minutes at 1 GHz).  G6 rules it out, as the sheet says.

**Automatic flags from the default windows:** none (no EMPTY, KNIFE or NARROW window).

## 5. Every bound, with its source

### A1  g_M = q_M/e (alpha_M = alpha_EM g_M^2)

Sheet row: A1: ring-up 0.2-1 s [use]; leak [A2]; pump [G4]; pick none.  Window (default): [none, 6.304] 1; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1.L1 | lower | [use] | ring-up time = stored energy / source power in [0.2, 1] s; R_rad(g_M) needs p_ref and the casting band | OPEN | OPEN | C183, C169 (ring-up 0.2-1 s) | sheet A1, P2, IR7 | - |
| A1.U1 | upper | [A2] | k_x^2 g_M^4 / (16 pi^2) <= leak_max at the sheet's quoted k_x: g_M <= sqrt(4 pi sqrt(leak_max) / k_x) | 6.304 | ASM | C189 scale, D6 (the light leak) | sheet A1 (6.3), T3; leak threshold ASSUMED (C189 scale) | leak_max, k_x_quote |
| A1.U2 | upper | [G4] | the pump k_x^2 g_M^2 E_bolt <= E_allow bounds the product eps_x = k_x g_M, so it reaches g_M only through the k_x pick: g_M <= sqrt(E_allow/E_bolt) / k_x (table) | OPEN | OPEN | C146, G4: no runaway in a lightning bolt (owner item O5) | sheet A1, A7; O5 | - |

Open question for A1.L1: OQ15: the brain's source normalisation p_ref (Q2.1 gives the order only); the casting band is now the ASSUMED default of O6 but p_ref is still open.

Open question for A1.U2: O5: what energy may a 1 GJ bolt pump into the magic field?  The bound is on k_x g_M; on g_M alone it depends on the k_x pick (sensitivity table).

Sensitivity for A1.U1 (a table, not a bound):

| k_x | value | g_M <= leak edge | g_M <= pump edge, O5(a) | O5(b) | O5(c) |
| --- | --- | --- | --- | --- | --- |
| sheet quote | 0.01 | 6.3 | 0.1 | 1 | 10 |
| O5(a) pick | 3e-05 | 115 | 33.3 | 333 | 3.33e+03 |
| O5(b) pick | 0.0001 | 63 | 10 | 100 | 1e+03 |
| O5(c) pick | 0.0003 | 36.4 | 3.33 | 33.3 | 333 |
| compass floor | 1.13e-06 | 593 | 885 | 8.85e+03 | 8.85e+04 |

### A2e  e_1 (J/kg), store energy per kg at s = 1

Sheet row: A2 joint: e_1 >= E_spark/m_gem [use]; e_1 r M_ore <= E_bolt [G4].  Window (default): [1e+04, 5e+05] J/kg; verdict OK.

| Bound | Side | Kind | Inequality | Value (J/kg) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A2e.L1 | lower | [use] | a held gem of at most m_gem holds a 1 kJ spark at s = 1: e_1 >= E_spark_min / m_gem | 1e+04 | ASM | reply 11 section 2 (a spark costs kJ to 100 kJ) | sheet A2 (e_1 >= 1e4 J/kg) | E_spark_min, m_gem |
| A2e.L2 | lower | [use] | heat delivered by contact in t_ignite at the ignition flux q = dT sqrt(pi k rho c / (4 t)): e_1 m_gem f_transfer >= q A t  (weaker than A2e.L1, shown so the case is not lost) | 640.7 | U | reply 11 section 2 (a contact gem lights wood within seconds) | thermal-slab ignition time (Carslaw and Jaeger; Babrauskas, Ignition Handbook), wood properties (u) | t_ignite, k_rho_c_wood, dT_ignite, A_contact, f_transfer, m_gem |
| A2e.P1 | lower | [option] | e_1 >= e1_pin (only when an option pins e_1) | OPEN | OPEN | owner item O1(c): e_1 pinned to a chemical-like value | O1(c), Q14 option 1 | - |
| A2e.P2 | upper | [option] | e_1 <= e1_pin (only when an option pins e_1) | OPEN | OPEN | owner item O1(c): e_1 pinned to a chemical-like value | O1(c), Q14 option 1 | - |
| A2e.U1 | upper | [G4] | the joint product e_1 r M_ore <= E_bolt at the lowest r: e_1 <= E_bolt / (M_ore r_lo) | 5e+05 | ASM | C146, G4: no planet-scale bomb from an ore body | sheet A2 (e_1 r <= 1e6 J/kg at 1 GJ, 1e3 kg ore); IR6 | G6_factor, E_G4_bolt, M_ore |

### A2r  r = e_cap / e_1 (cracking ratio)

Sheet row: A2 joint: r >= 2 [use, G6]; e_1 r M_ore <= E_bolt [G4].  Window (default): [2, 100] 1; verdict OK.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A2r.L1 | lower | [use, G6] | cracking is not a knife edge at full alignment: s_crack^2 = r >= G6 factor (2) | 2 | SRC | G6, sheet T5 (e_cap >= e_1), IR6 | G6; sheet T5 | G6_factor |
| A2r.U1 | upper | [G4] | the joint product at the lowest e_1: r <= E_bolt / (M_ore e_1_lo) | 100 | ASM | C146, G4: no planet-scale bomb from an ore body | sheet A2; IR6 | E_spark_min, m_gem, E_G4_bolt, M_ore |

### A2p  e_cap = e_1 r (J/kg), the product

Sheet row: A2 joint: the product e_1 r (derived coordinate).  Window (default): [2e+04, 1e+06] J/kg; verdict OK.

| Bound | Side | Kind | Inequality | Value (J/kg) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A2p.L1 | lower | derived | e_1 r >= e_1_lo r_lo | 2e+04 | ASM | derived: the corner of the two floors | A2e.L1, A2r.L1 | E_spark_min, m_gem, G6_factor |
| A2p.U1 | upper | [G4] | e_1 r M_ore <= E_bolt: e_cap <= E_bolt / M_ore | 1e+06 | ASM | C146, G4: the whole store e_cap M_ore stays under one bolt | sheet A2; C146 | E_G4_bolt, M_ore |

### A3  eta_b (field watts per fuel watt at sigma = 1)

Sheet row: A3: 30 kJ burst [use] (O3) / no fireball from a body [A2]; pick none.  Window (default): [none, 0.9987] 1; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A3.L1 | lower | [use] | eta_b P_peak t_burst >= E_burst (30 kJ of field energy within the burst), P_peak 2.5 kW: eta_b >= E_burst / (P_peak t_burst) | OPEN | OPEN | Q12, C26: the body alone delivers a thrown-rock burst | docs/magic-design.md Q12 and 2.5; sheet B2 | - |
| A3.U1 | upper | [A2] | field energy a body delivers before its waste reaches the heat cap, eta/(1-eta) Q_body_max, stays below a fireball: eta <= E_fireball / (E_fireball + Q_body_max) | 0.9987 | U | C26, Q6: a body alone is not a fireball | case C26; docs/magic-design.md 2.5 (waste (1-eta) E/eta goes to the body); Q6 | E_fireball, Q_body_max |

Open question for A3.L1: O3: how long may a 30 kJ burst take?  Even eta = 1 at 2.5 kW needs 12 s.

Sensitivity for A3.L1 (a table, not a bound):

| burst length | eta_min at 1 kW peak | eta_min at 2.5 kW peak |
| --- | --- | --- |
| 10 s | 3.00 (impossible, > 1) | 1.20 (impossible, > 1) |
| 20 s | 1.50 (impossible, > 1) | 0.60 |
| 30 s | 1.00 | 0.40 |
| 60 s | 0.50 | 0.20 |

### A4  x = omega_0,air / omega_cast (default air)

Sheet row: A4: hum stays near field [use] / casting is light-like [use] (O6).  Window (default): [1e-06, 0.1411] 1; verdict OK.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A4.L1 | lower | [use] | omega_hum <= omega_0: x >= f_hum / f_cast_ref | 1e-06 | ASM | C188: a very low-frequency ward hum stays near field in default air | sheet A4 (1e-6); packets with omega <= omega_0 are evanescent | f_hum, f_cast_ref |
| A4.U1 | upper | [use] | v_g = c sqrt(1 - x^2) >= beta_ll c: x <= sqrt(1 - beta_ll^2) | 0.1411 | ASM | C185, Q4.2: typical casting is light-like in air | sheet A4 (0.14 at 0.99 c); sheet section 2 dispersion | beta_ll |

Sensitivity for A4.U1 (a table, not a bound):

| lowest group speed called 'light-like' | x_max = omega_0 / omega_cast |
| --- | --- |
| 0.5 c | 0.866 |
| 0.9 c | 0.4359 |
| 0.99 c | 0.1411 |
| 0.999 c | 0.04471 |

### A4p  delta = 1 - omega_0/omega of a slow-air pack pulse (O2 knife check, not a sheet dial)

Sheet row: O2: the cutoff route to crawling bolts; the sheet calls it a G6 knife.  Window (default): [5.56e-16, 5.45e-14] 1; verdict OK.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A4p.L1 | lower | [use] | v_g >= v_pack_lo: delta >= delta(v_pack_lo) | 5.56e-16 | U | C187 (visible, dodgeable but not frozen) | sheet section 2 pulse kinematics | v_pack_lo |
| A4p.U1 | upper | [use] | v_g = c sqrt(delta (2 - delta)) <= v_pack_hi: delta <= delta(v_pack_hi) (a larger delta is faster) | 5.45e-14 | U | C187 (tens of m/s), N27 | sheet section 2 pulse kinematics (n = 1 in air) | v_pack_hi |

### A5  f_max (Hz), bandwidth of the low-pass on sources

Sheet row: A5: brain and casting band pass [use] (O6) / thermal band filtered [A2].  Window (default): [2e+09, 5.73e+12] Hz; verdict OK.

| Bound | Side | Kind | Inequality | Value (Hz) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A5.L1 | lower | [use] | f_max >= 30 Hz | 30 | SRC | Q2.4, B3: the brain's 1 and 30 Hz patterns couple | sheet A5, Q2.4 | f_brain_30 |
| A5.L2 | lower | [use] | f_max >= 100 Hz (u) | 100 | U | Nunez: the brain's 100 Hz band couples | sheet A5 (100 Hz (u, Nunez)) | f_brain_100 |
| A5.L3 | lower | [use] | f_max >= G6 factor x casting band top (the margin 2 is inside the edge, as the sheet writes it) | 2e+09 | ASM | MS4: engraved-coil and gem-cavity bands pass | sheet A5 (2e9 Hz); O6 | G6_factor, f_band_top |
| A5.U1 | upper | [A2] | f_max <= k_B T_cold / h | 5.73e+12 | U | C166, N20, A2: the coldest ordinary environment's thermal band is filtered | Planck relation (CODATA); sheet A5 (5.7e12 Hz); T_cold (u) | T_cold_env |

### A6  W_th (flux quanta of a doorway ring)

Sheet row: A6: gate (ii) W >= W_th; lower [A2, G4] above W_nat, upper [use] a human ring.  Window (default): [none, 1.34e+13] 1; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A6.L1 | lower | [A2, G4] | W_th > W_nat, the natural winding of an unorganised condensate ring (CR12) | OPEN | OPEN | G4, C177: a bolt, lava or crust opens nothing (organisation gate) | sheet A6, T7, notes 4 (doorway gate); OQ33 | - |
| A6.U1 | upper | [use] | W_th <= W_human = sqrt(2 L_ring E_src) / Phi_0M with E_src = 1 kJ (the smallest usable store, all of it in ring flux) | 1.34e+13 | U | C175, C176, C177: a human-built ring opens a pair | sheet A6 (1.3e13); ring energy Phi^2/(2 L); inductance (Landau and Lifshitz) | g_M_ref, R_ring, a_wire, E_spark_min |
| A6.U2 | upper | [use] | the builder's budget covers the ring at threshold plus the surgery: (W_th Phi_0M)^2/(2 L_ring) + K_rim L_rim <= E_src, K_rim = W_th x tube tension (CR8) | OPEN | OPEN | sheet T7 gate (iii): E_surg paid (not listed in the sheet's A6 row) | sheet T7, CR8 | - |
| A6.U3 | upper | [use] | a drawable E_pair above the threshold needs W_max = I_c L_ring / Phi_0M > W_th | OPEN | OPEN | sheet T7: charging past I_c = j_c A_wire is heat (not listed in the A6 row) | sheet T7, B9 (j_c (u), no value) | - |

Open question for A6.L1: OQ33 / CR12: W_nat, the natural winding of an unorganised ring, is a Bucket C ratio of M-Lab 3b and is not exported yet.  The flux a bolt gives a ring (table) is a reference, not an edge: a bolt cannot make the condensate (gate (i)).

Open question for A6.U2: CR8: the tube tension per quantum is a Bucket C ratio of M-Lab 3b.  Gate (iii) makes this a second upper edge on W_th, tighter than A6.U1 by the surgery cost; the sheet's A6 row lists only A6.U1.

Open question for A6.U3: B9: j_c and the wire section are not given numbers; W_max is unknown, so this upper edge cannot be written.

Sensitivity for A6.L1 (a table, not a bound):

| k_x | value | flux count of a 30 kA bolt through a 10 cm ring (reference only, not an edge) |
| --- | --- | --- |
| O5(a) pick | 3e-05 | 2.73e+07 |
| O5(b) pick | 0.0001 | 9.12e+07 |
| O5(c) pick | 0.0003 | 2.73e+08 |

A6 reference: flux count of a 30 kA bolt and of a 1 kJ human ring against g_M, at the k_x pick 1e-4 (W_bolt is a reference, not an edge):

| g_M | W_bolt | W_human (upper edge) | ratio |
| --- | --- | --- | --- |
| 0.1 | 9.12e+05 | 1.34e+12 | 1.47e+06 |
| 1.0 | 9.12e+07 | 1.34e+13 | 1.47e+05 |
| 10.0 | 9.12e+09 | 1.34e+14 | 1.475e+04 |

### A7  k_x (eps_x = k_x g_M)

Sheet row: A7: compass twitches [use] / pump [G4] (O5) / leak [A2].  Window (default): [1.13e-06, 0.3974] 1; verdict OK.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A7.L1 | lower | [use] | eps_x B_M >= B_ext_max tan(theta): k_x >= B_ext_max tan(theta) / (g_M B_M), B_M = sqrt(2 mu0 E_cast / V), E_cast = 100 kJ (the top of the spark range) | 1.13e-06 | U | C110, C183: a compass twitches near strong casting | sheet A7 (1.1e-6), T3, B7; reply 11 spark range; field energy density B^2/(2 mu0) | B_ext_max, theta_compass, E_spark_max, V_cast, g_M_ref |
| A7.U1 | upper | [G4] | the pump k_x^2 g_M^2 E_bolt <= E_allow: k_x <= sqrt(E_allow / E_bolt) / g_M | OPEN | OPEN | C146, G4: no runaway in a lightning bolt (owner item O5) | sheet A7, O5 | - |
| A7.U2 | upper | [A2] | k_x^2 g_M^4 / (16 pi^2) <= leak_max: k_x <= 4 pi sqrt(leak_max) / g_M^2 | 0.3974 | ASM | C189 scale: the light leak stays below 1e-3 | sheet A7 (0.40), A1; leak threshold ASSUMED | leak_max, g_M_ref |

Open question for A7.U1: O5: what energy may a 1 GJ bolt pump into the magic field?  No decision gives E_allow.

Sensitivity for A7.U1 (a table, not a bound):

| option | k_x g_M <= sqrt(E_allow / 1 GJ) |
| --- | --- |
| O5(a) 1 kJ | 0.001 |
| O5(b) 100 kJ | 0.01 |
| O5(c) 10 MJ | 0.1 |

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

Sheet row: A10: borders sharp within a cell [A2, ASM]; lower OPEN (W10b).  Window (default): [none, 0.05] m; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (m) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A10L.L1 | lower | [use] | lambda_L >= a resolved fraction of dx | OPEN | OPEN | R0 T10: the quasi-static solve resolves the screening | sheet A10 | - |
| A10L.U1 | upper | [A2] | lambda_L <= dx (the border sits within one cell) | 0.05 | ASM | R0 T10: borders sharp at 5 cm | sheet A10, Grid | lambda_cells_max, dx |

Open question for A10L.L1: W10b: no decision says how many cells per screening length the solve needs.

### A11  tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n

Sheet row: A11: tau >= 1 s (the ASSUMED 40-tick cadence); upper OPEN (W11).  Window (default): [1, none] s; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (s) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A11.L0 | lower | derived | tau_relax >= dt (weaker than A11.L1; kept from run 1) | 0.025 | SRC | a relaxation faster than one tick is not resolved | run 1 / grid | dt |
| A11.L1 | lower | [use] | tau_relax >= 40 dt = 1 s | 1 | ASM | sheet section 8: the slow sector steps once per 40 ticks | sheet A11 (ASM: the ASSUMED cadence) | m5_ticks, dt |
| A11.U1 | upper | [use] | tau_relax <= the settling time a case demands | OPEN | OPEN | any case that needs a fast border to settle | sheet A11 | - |

Open question for A11.U1: W11: no case gives a settling time for borders, tangles or conduction.

### A12  f_k (fraction of a crack's energy that moves fragments)

Sheet row: A12: a cracked gem is felt [use] (O4) / f_k <= 1, violence cap OPEN [G4].  Window (default): [none, 1] 1; verdict ONE-SIDED.

| Bound | Side | Kind | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A12.L1 | lower | [use] | fragment speed sqrt(2 f_k e_cap) above a felt threshold | OPEN | OPEN | C150, Q14: a cracked gem is felt | sheet A12; owner item O4 | - |
| A12.U1 | upper | [G4] | f_k <= 1 | 1 | SRC | f_k is a fraction | sheet A12, IR6 (L1: the rest is heat >= 0) | - |
| A12.U2 | upper | [G4] | fragment energy below a violence cap | OPEN | OPEN | C150, Q14 'cracks': a violence cap | sheet A12 | - |

Open question for A12.L1: O4: how violent is a crack?  'Felt' has no number (options 0.1, 0.3, 0.5 to 1).

Open question for A12.U2: O4: no violence cap is decided.

Sensitivity for A12.L1 (a table, not a bound):

| f_k | fragment energy per kg at the A2(a) pick e_cap = 2.71e+05 J/kg | speed if all the mass moves, sqrt(2 f_k e_cap) m/s (u) |
| --- | --- | --- |
| 0.1 | 2.71e+04 | 233 |
| 0.3 | 8.14e+04 | 404 |
| 0.5 | 1.36e+05 | 521 |
| 1 | 2.71e+05 | 737 |

## 6. Checks on the sheet's own laws and arithmetic

### 6.1 Store law IR5 v1.4 (signed, saturating, amplitude near T_c)

s_* = (1 - T/T_c)^(1/2) tanh(B/B_c(T)), B_c(T) = B_c0 (1 - T/T_c).  Magnetite uses sheet B8 (all (u)); the gem class uses the A2 pick (e_1 = 3.684e+04 J/kg) with rho = 3e3, M_s = 5e5 (u), B_c0 = 2 e_1 rho / M_s = 442.1 T.  e_dm: magnetite 9.28 J/kg, gem 17.45 J/kg.

| Material | Field | B_c0 (T) | s at T = 0 | max over T of s_* | at 1 - T/T_c | passive limiter | effective s | energy (J/kg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| magnetite | 65 microtesla | 0.056 | 0.001161 | 0.026 | 0.001068 | 0.000505 | 0.000505 | 6.63e-07 |
| magnetite | 0.35 T regional | 0.056 | 1 | 1 | 1 | 2.72 | 1 | 2.6 |
| gem class (A2 pick) | 65 microtesla | 442.1 | 1.47e-07 | 0.000293 | 1.35e-07 | 2.94e-07 | 2.94e-07 | 3.18e-09 |
| gem class (A2 pick) | 0.35 T regional | 442.1 | 0.000792 | 0.02148 | 0.000725 | 0.001583 | 0.001583 | 0.09228 |

Oddness residual 0.0e+00; largest |s_*| over the sweep 1 (<= 1).  Lava, s = 1 on 5e7 kg: 1.3e+08 J; at 65 microtesla with law and limiter 33.16 J.  Gem-class ore, 1e3 kg: 92.28 J.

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
| 1 MJ warms a 70 kg body | 4.08 K (sheet says about 4 K) | Q6; c = 3.5 kJ/kg/K (u) |
| field delivered before the 1.2 MJ heat cap at eta = 0.6 | 1.80 MJ (design note says 1.8 MJ) | docs/magic-design.md 2.5 |
| eta ceiling so a body alone is not a 0.9 GJ fireball | 0.99867 | C26; A3.U1 |
| slow cadence | 1.000 s | sheet section 8 |
| explicit wave limit on the grid | 1.155 m/s (sheet: 1.155) | N6 |
| flux quantum h/2e | 2.0678e-15 Wb | CODATA |

Not solved here: the column-consistency check e_1 rho <= B_c0 m_1 n_c / 2 (it holds with equality for the default B_c0, notes 5) and Bucket C ratios, which need the labs.

## 7. Open questions (bounds that cannot be written without a decision or a lab number)

- O5: what energy may a 1 GJ bolt pump into the magic field?  The bound is on k_x g_M; on g_M alone it depends on the k_x pick (sensitivity table).  (bounds: A1.U2)
- OQ15: the brain's source normalisation p_ref (Q2.1 gives the order only); the casting band is now the ASSUMED default of O6 but p_ref is still open.  (bounds: A1.L1)
- O3: how long may a 30 kJ burst take?  Even eta = 1 at 2.5 kW needs 12 s.  (bounds: A3.L1)
- OQ33 / CR12: W_nat, the natural winding of an unorganised ring, is a Bucket C ratio of M-Lab 3b and is not exported yet.  The flux a bolt gives a ring (table) is a reference, not an edge: a bolt cannot make the condensate (gate (i)).  (bounds: A6.L1)
- CR8: the tube tension per quantum is a Bucket C ratio of M-Lab 3b.  Gate (iii) makes this a second upper edge on W_th, tighter than A6.U1 by the surgery cost; the sheet's A6 row lists only A6.U1.  (bounds: A6.U2)
- B9: j_c and the wire section are not given numbers; W_max is unknown, so this upper edge cannot be written.  (bounds: A6.U3)
- O5: what energy may a 1 GJ bolt pump into the magic field?  No decision gives E_allow.  (bounds: A7.U1)
- W8: tau_w (the chiral twist of the ambient order), the normalisation of S_ij and the source normalisation p_ref are not decided (OQ9, OQ15).  The lodestone case enters through T3 as bound currents (OQ8), not through g_chi.  (bounds: A8.L1)
- W8: same missing inputs as A8.L1.  (bounds: A8.U1)
- W9: c_ret is a Bucket C ratio that M-Lab 3a has not exported.  The formula is written; the number waits for the lab.  (bounds: A9.L1)
- W9: waits for CR4 from M-Lab 3a, and for the lamp's pulse energy and volume.  (bounds: A9.L2)
- OQ34: which case says K p is too stiff?  None is carded.  (bounds: A9.U1)
- W10: the means of forming a dead zone is not decided, so the lower edge of T_pair cannot be written.  (bounds: A10T.L1)
- W10b: no decision says how many cells per screening length the solve needs.  (bounds: A10L.L1)
- W11: no case gives a settling time for borders, tangles or conduction.  (bounds: A11.U1)
- O4: how violent is a crack?  'Felt' has no number (options 0.1, 0.3, 0.5 to 1).  (bounds: A12.L1)
- O4: no violence cap is decided.  (bounds: A12.U2)
- O1, O3, O5, O6, O4: owner choices.  Under each option the windows are in section 3; no option is adopted here.

## 8. Inputs and their sources

| Input | Value | Unit | Status | Source |
| --- | --- | --- | --- | --- |
| dx | 0.05 | m | SRC | level1 sheet, Grid |
| dt | 0.025 | s | SRC | level1 sheet, Grid |
| m5_ticks | 40 | ticks | ASM | level1 sheet section 8: slow cadence 40 ticks, ASSUMED (notes 8) |
| E_spark_min | 1000 | J | SRC | reply 11 section 2 ('spark costs kJ-100 kJ'); sheet A2 |
| E_spark_max | 1e+05 | J | SRC | reply 11 section 2; sheet A2 |
| m_gem | 0.1 | kg | ASM | sheet A2: 1 kJ spark, 0.1 kg gem, ASM (owner item O1) |
| M_ore | 1000 | kg | ASM | sheet A2: 1e3 kg ore, ASM (owner item O1) |
| E_G4_bolt | 1e+09 | J | SRC | reply 11 section 2 ('1 GJ lightning bolt'); sheet A2 and G4 |
| G6_factor | 2 | 1 | SRC | G6: a phenomenon must hold over a factor of 2-10 in its parameters (docs/magic-science.md G6) |
| t_ignite | 10 | s | U | 'within seconds' read as at most 10 s |
| k_rho_c_wood | 1.2e+05 | W2 s/(m4 K2) | U | wood k 0.14 W/m/K x rho 500 kg/m3 x c 1.7 kJ/kg/K (u), thermally thick slab |
| dT_ignite | 330 | K | U | piloted ignition about 350 C from 20 C (u) |
| A_contact | 0.0001 | m2 | U | 1 cm2 contact patch (u) |
| f_transfer | 0.5 | 1 | U | share of the gem's heat that enters the wood face (u) |
| B_ext_min | 2.5e-05 | T | SRC | sheet B7 (Q1.2): 25-65 microtesla analogue |
| B_ext_max | 6.5e-05 | T | SRC | sheet B7 (Q1.2) |
| B_regional | 0.35 | T | ASM | notes 3: regional energy density 0.05 MJ/m3 (Q13 'moderate', a recommendation) gives sqrt(2 mu0 u) = 0.35 T |
| Bc0_magnetite | 0.056 | T | U | sheet B8: B_c0 = 0.056 T (u) |
| e1_magnetite | 2.6 | J/kg | U | sheet B8 / notes 6: K1 = 1.35e4 J/m3 over rho = 5.2e3 (u) |
| Ms_magnetite | 4.8e+05 | A/m | U | sheet B8: m_1 n_c = 4.8e5 A/m (u) |
| rho_magnetite | 5200 | kg/m3 | U | notes 6 (u) |
| Tc_magnetite | 858 | K | SRC | sheet B5: Curie 858 K magnetite |
| rho_gem | 3000 | kg/m3 | U | notes 3: gem-class density (u) |
| Ms_gem | 5e+05 | A/m | U | notes 3: M_s like magnetite (u) |
| N_demag | 0.3333 | 1 | ASM | sheet T5: N_d = 1/3 (ASSUMED) |
| M_lava_mag | 5e+07 | kg | U | one small flow: 1e6 m3 x 2.7e3 kg/m3 x 2% magnetite (u); order of magnitude only |
| E_burst | 3e+04 | J | SRC | Q12 in docs/magic-design.md: thrown-rock scale, about 30 kJ burst |
| P_peak_max | 2500 | W | U | sheet B2: 1-2.5 kW peak for seconds (u) |
| P_peak_min | 1000 | W | U | sheet B2 |
| Q_body_max | 1.2e+06 | J | U | docs/magic-design.md 2.5: about 1.2 MJ of waste before organ damage (5 K x 245 kJ/K, c 3.5 kJ/kg/K (u)); Q6: 1 MJ warms 70 kg about 4 K |
| E_fireball | 9e+08 | J | SRC | case C26: 0.9 GJ effect; docs/magic-design.md Q14 |
| m_body | 70 | kg | SRC | Q6 (70 kg body) |
| c_body | 3500 | J/(kg K) | U | docs/magic-design.md 2.5, (u) |
| leak_max | 0.001 | 1 | ASM | sheet A1: leak <= 1e-3, ASSUMED at the C189 scale |
| k_x_quote | 0.01 | 1 | ASM | sheet A1 quotes g_M <= 6.3 at k_x = 1e-2 (the R6.1 value; not a pick) |
| g_M_ref | 1 | 1 | ASM | reference point g_M = 1 (alpha_M = alpha_EM) for the k_x and ring edges; the sheet picks A7 at g_M = 1 |
| theta_compass | 0.008727 | rad | U | a visible compass twitch of 0.5 degree (u) |
| V_cast | 1 | m3 | U | volume over which a strong casting's field energy sits (u) |
| f_hum | 100 | Hz | ASM | sheet A4: hum 100 Hz, ASSUMED (O6) |
| f_cast_ref | 1e+08 | Hz | ASM | sheet A4: reference casting frequency 100 MHz, ASSUMED (O6, band centre) |
| f_band_top | 1e+09 | Hz | ASM | sheet A5: casting band top 1 GHz, ASSUMED (O6) |
| f_band_bot | 1e+06 | Hz | ASM | sheet O6(a): band 1 MHz to 1 GHz, ASSUMED |
| beta_ll | 0.99 | 1 | ASM | sheet A4: light-like means v_g >= 0.99 c, ASSUMED (O6) |
| f_brain_30 | 30 | Hz | SRC | sheet A5, Q2.4: brain 1 and 30 Hz |
| f_brain_100 | 100 | Hz | U | sheet A5: 100 Hz (u, Nunez) |
| T_cold_env | 275 | K | U | sheet A5, A10: coldest ordinary environment 275 K (u) |
| v_pack_lo | 10 | m/s | U | case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only) |
| v_pack_hi | 99 | m/s | U | case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only) |
| R_ring | 0.1 | m | U | a hand-built ring of 10 cm radius (u) |
| a_wire | 0.005 | m | U | wire radius 5 mm (u) |
| I_bolt | 3e+04 | A | U | sheet notes 6: lightning tens of kA (u) |
| k_x_pick | 0.0001 | 1 | ASM | sheet A7 pick (owner option O5(b)); used only for the W_bolt reference row |
| ns_gate_frac | 0.5 | 1 | ASM | sheet T7 gate (i): n_s >= n_s0/2 all round; the half is ASSUMED |
| T_lightning | 3e+04 | K | U | notes 6: lightning channel 3e4 K (u) |
| T_magma | 1400 | K | U | notes 6: magma 1,400 K (u) |
| T_crust | 275 | K | U | notes 6: deep crust 275 K (u) |
| T_sun_core | 1.5e+07 | K | U | notes 6: sun's core 1.5e7 K (u) |
| T_room | 300 | K | SRC | B6 uses 300 K |
| n_ret_lo | 40 | kT | SRC | case C151, sheet A9: retention over 40-43 kT |
| n_ret_hi | 43 | kT | SRC | case C151, sheet A9 |
| lambda_cells_max | 1 | cells | ASM | sheet A10: lambda_L <= dx, ASM (R0 T10 asks only for sharp borders) |

Owner-option inputs (all ASM): O1(a): m_gem = 0.1, M_ore = 1000; O1(b): m_gem = 1, M_ore = 1000; O1(c): m_gem = 0.1, M_ore = 125, e1_pin = 1e+06; O3(a): t_burst = 10; O3(b): t_burst = 30; O3(c): t_burst = 60; O5(a): E_allow = 1000; O5(b): E_allow = 1e+05; O5(c): E_allow = 1e+07; O6(a): f_hum = 100, f_cast_ref = 1e+08, f_band_top = 1e+09, f_band_bot = 1e+06, beta_ll = 0.99; O6(b): f_hum = 100, f_cast_ref = 1e+05, f_band_top = 1e+06, f_band_bot = 1000, beta_ll = 0.9; O6(c): f_hum = 100, f_cast_ref = 1e+10, f_band_top = 1e+11, f_band_bot = 1e+09, beta_ll = 0.999.

Constants: h, k_B, e, c exact (SI 2019); mu0 and alpha_EM CODATA 2018.  The geometry and material numbers marked U are the list a library card should replace first.

## 9. Run

`python lab/magicL/l1_windows.py` under the lab lock and the memory cap; pure Python, no random numbers, so the report is the same on every run.
