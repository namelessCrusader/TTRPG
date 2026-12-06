# M-Lab 2 report: the Level 1 GENERIC toy (sheet v1.5.3), fix round 1, the v1.5.1 round, the v1.5.2 round and the v1.5.3 round

Run 2026-12-06 08:35, 24 s, numpy 2.5.3.  Core `lab/magicL/l1_toy.py`, drivers `lab/magicL/l1_toy_checks.py`, tests `lab/magicL/test_l1_toy.py`, pass rule `lab/magicL/PASS_RULE_M2.txt` (not edited), `PASS_RULE_M2_addendum_2026-12-02.txt` and `PASS_RULE_M2_addendum2_2026-12-02.txt` (C9, written before C9 was coded) and `PASS_RULE_M2_addendum3_2026-12-05.txt` (C10 and the C7 hand close, written before both were coded) and `PASS_RULE_M2_addendum4_2026-12-06.txt` (the Lorentzian denominator omega_store and the line-to-resonance conversion, written before the change was coded).

**Verdict: SUPPORTS the closures that were built (see "What a pass can and cannot show"); UNCLEAR for the items listed there**

SUPPORTS here means only that the listed closures, signs and refusals hold; it does not mean the sheet is complete (see Level 1 findings).

## Summary

| Check | Result | Max residual | Tolerance | Draws | Refused | Paid | Control |
|---|---|---|---|---|---|---|---|
| C1 M-1 pulse in a wire with an N gradient | PASS | 1.04e-14 | 1e-12 | 4 | 0 | 3176 | max_event_rel 1; pulse_energy_after_relax_rel_change 0.174 |
| C2 Fresnel split at a face with v != 0 | PASS | 2.14e-16 | 1e-12 | 20000 | 1209 | 18791 | - |
| C3 Doppler loop at v != 0 | PASS | 8.07e-16 | 1e-12 | 20000 | 2076 | 17924 | - |
| C4 Freeze-melt loop (L3 affinity, I1b gate) | PASS | 5.16e-17 | 1e-12 | 20000 | 14282 | 5718 | - |
| C5 Doorway crossings with finite anchors (D13b, E_pair) | PASS | 5.37e-14 | 1e-12 | 20000 | 12727 | 27273 | - |
| C6 Store write, erase, overcharge cycles (T5, IR5, IR6) | PASS | 7.69e-17 | 1e-12 | 20000 | 825730 | 374270 | - |
| C7 Ring quench (T7) | PASS | 2.46e-16 | 1e-12 | 20000 | 3760 | 16240 | - |
| C8 The cart (M-2 + L1) and the T8 fuel chain | PASS | 2.70e-16 | 1e-12 | 20000 | 20000 | 20000 | - |
| G2a Waterfall (height toll) | PASS | 9.43e-14 | 1e-09 | 20000 | 14031 | 5969 | min_gain_over_S 1; max_resid 500 |
| G2b Heat pump / engine on the throat (Carnot) | PASS | 1.64e-16 | 1e-12 | 20000 | 4594 | 15406 | min_gain_over_S 0.00638 |
| G2c Granite loop (A2 quietness) | PASS | 0.00e+00 | 1e-09 | 20000 | 20000 | 0 | max_s_ctrl 0.00062 |
| G2d Write-discharge through a coil | PASS | 1.04e-16 | 1e-12 | 40000 | 0 | 40000 | draws_with_gain 9391; draws_total 20000; gem_class_draws_with_gain 0 |
| G2e Crack release and chain of gems | PASS | 2.73e-16 | 1e-12 | 20000 | 0 | 20000 | min_heat_over_pumped 29.9 |
| G2f Cooling lava through T_c in 65 uT | PASS | 5.05e-04 | 0.00051 | 20000 | 0 | 20000 | draws_with_stored_energy_over_1J 20000; max_s_ctrl 0.0259 |
| G2g Gem through a coil (C30) | PASS | 5.48e-15 | 1e-12 | 20000 | 0 | 20000 | draws_with_energy_gain 18991; momentum_resid_max 2 |
| R1 Ray-marched dispersive pulse on a body (lens force, L1) | PASS | 2.30e-12 | 1e-09 | 2000 | 713 | 1287 | draws_failing_closure_with_a_2x_lens_force 710 |
| R2 Resonator ring-up and jerk dump (T9, IR11) | PASS | 1.41e-15 | 1e-09 | 20000 | 13225 | 6775 | draws_failing_closure_with_no_loss_row 20000 |
| C9 Paid charging of a store (W_d, errata 1) | PASS | 2.74e-16 | 1e-12 | 20000 | 301 | 19699 | draws_failing_closure_with_undetuned_Q_ch 17978 |
| C10 Two-leg reversal of a store (errata v1.5.2 item 2) | PASS | 2.16e-16 | 1e-12 | 20000 | 904 | 19096 | draws_failing_when_leg1_returns_its_energy 20000; draws_failing_when_leg1_returns_and_books_heat 20000 |

Size: l1_toy.py (core laws) 227 code lines, l1_toy_checks.py (drivers, report) 1334 code lines; comments, blanks and docstrings excluded, one statement per line.  The rule aimed at 150-300 for the whole simulator and said to split above 300: the core laws are within it, the drivers hold the draws, ledgers, controls and scope checks.

## C1  M-1 pulse in a wire with an N gradient  -  PASS

- max residual 1.043e-14 against tolerance 1e-12; draws 4; refused 0; paid 3176; 0.3 s
- worst draw: cfg 3: w0=2.384, max event rel 1.04e-14
- control (breaks the law on purpose): {'max_event_rel': 0.9999999821431726, 'pulse_energy_after_relax_rel_change': np.float64(0.1741509636641024), 'needed': 'event residual > 1e-6 of S'}
- face events 3176, min Joule heat 0, pulse energy change during the drive -7.71e+03 to -3.92e+03 J (non-zero: the test is live)
- pulse energy after the carriers relax vs before: max rel change 1.70e-10 (tol 1e-9; the reservoirs hold a fixed density); whole-run ledger 1.09e-16 of S_max (tol 1e-9)
- wire = 6 cells + 2 reservoirs, 4 seeded configs (a deterministic PDE check, not a 20,000-draw check); Joule heat per face is d^2/kappa, the exact discrete form of sigma|E - grad(mu+pi)/q|^2
- term or law implicated if this fails: IR2 / L3 (pi_p in j_n, Q, the pair force, reservoir)

## C2  Fresnel split at a face with v != 0  -  PASS

- max residual 2.143e-16 against tolerance 1e-12; draws 20000; refused 1209; paid 18791; 0.1 s
- worst draw: draw 10944: J=2.46, v=-23.6, n1=5.57, n2=6.17, 1/M=0
- sub-results: energy PASS, fermi PASS
- energy row J - J_R - J_T - A - kin1(p) worst 2.14e-16 of S (tol 1e-12).  The face solve uses the midpoint velocity ve = v + p/(2M) and never calls kin1, so this is a closure result, not a definition (a kin1 without p^2/2M fails it: test_mutation)
- momentum row 3.45e-15 (tol 1e-9): the face impulse p is DEFINED by momentum (structural, as in the sheet)
- J_R, J_T, absorbed >= 0 on all paid draws: True; v = 0, M = inf vs R_F J, T_F J: 0.00e+00; mirror limit (R_F = 1) of face() vs the closed-form reflect_s: 8.04e-15 (tol 1e-9)
- Fermi chain, 4000 chains of 600 bounces between two approaching/receding finite-mass mirrors: per bounce 4.07e-16 of S (tol 1e-12), whole chain 2.61e-14 (1e-9), momentum 2.61e-14 (1e-9), pulse energy ratio J_end/J_0 from 0.928 to 1.04, negative pulses 0
- refused = face outruns the incident or transmitted pulse (u >= 1, probes) or nothing positive: the 5% probes
- term or law implicated if this fails: Section 2 Fresnel rule / L1 face term (SQ1: the finite-M reading)

## C3  Doppler loop at v != 0  -  PASS

- max residual 8.065e-16 against tolerance 1e-12; draws 20000; refused 2076; paid 17924; 0.0 s
- worst draw: draw 15360: J=7.22e+05, M=407, vph=2.19e+06, u=1.4e-05, |H-R|/J=8.07e-16
- net impulse max 2.85e-16 (tol 1e-9), v return max 2.21e-16 (tol 1e-9); |H-R|/J max 8.07e-16 (sheet quotes 8e-16)
- R > 0 on all paid nominal draws and H >= 0: True; Cherenkov probes (u > 1) refused exactly: True
- SQ2: the sheet says a launch is NOT refusable and asserts R > 0; the rule says R < 0 is REFUSED.  The toy refuses (the source cannot emit). One text should change (Level 1 finding)
- SQ8: the rule text "abs(H-R) <= 1e-12 J" is read as 1e-12 times J (the pulse energy J); the literal absolute reading would need 1e-12 J absolute, the worst draw has 5.82e-10 J absolute (J up to 1e6 J: float64 roundoff alone is 1e-10 J there)
- term or law implicated if this fails: L1 launch / absorb / reflect

## C4  Freeze-melt loop (L3 affinity, I1b gate)  -  PASS

- max residual 5.160e-17 against tolerance 1e-12; draws 20000; refused 14282; paid 5718; 0.0 s
- worst draw: draw 0: L=1.08e+05, T=409, dJ=0.000654, Tm'=273.1
- ledger rows (cell, pulse, pool heat, payer) come from L.transition; the independent tests are the entropy sum (pool heat/T + cell entropy, payer and pulse carry none) and the shifted melting point T_m' = T_m (1 - dJ/L): entropy >= 0 True; net work out into the pulse <= 0 True (max -1.66e-02 of S)
- two reservoirs: work <= Carnot x heat from the hot pool True; total entropy >= 0 True
- freeze refused exactly when T > T_m' True; melt under the pulse refused exactly when T < T_m' True
- a transition without the pulse term in the affinity must fail the entropy row (test_mutation)
- term or law implicated if this fails: L3 affinity form / I1b gate

## C5  Doorway crossings with finite anchors (D13b, E_pair)  -  PASS

- max residual 5.371e-14 against tolerance 1e-12; draws 20000; refused 12727; paid 27273; 0.1 s
- worst draw: single draw 6347: m=4.54, 1/MA=0.000972, 1/MB=0
- single crossings: dKE_traveller + J_A.v_A + J_B.v_B = 0 to 2.10e-13; energy (traveller, PE, X_A, X_B, E_pair, heat) 7.14e-15; X_A, X_B (L.kin1) vs the written-out sheet formula 3.74e-15; momentum 7.88e-16; refused iff C > E_pair(W) - E_pair(W_th) (whole-energy form): True; heat clamped 0
- cycles (1-6 pairs, random W_max headroom 0-5%, creep c 1e-6..1e-3 between crossings): per-event 5.37e-14, whole-cycle 1.58e-14 of S_max (tol 1e-9), E_pair rises over a closed cycle: 0, W rises or non-integer under creep: 0, closed 14494, aborted (refused mid-loop) 5506; mean W fall by creep 5.09e-02
- v_A = v_B loop (5 pairs, infinite masses): net reservoir 1.42e-15 of S, E_pair change 0.0e+00, traveller returns exactly: True
- round trip (infinite masses): traveller velocity returns to 2.02e-15 relative, net reservoir 2.00e-14 of S
- SQ6: W_max has no value in the sheet; the cycle test draws it as 0-5% above the start, so credit headroom is arbitrary (Level 1 gap)
- term or law implicated if this fails: T7 / P3 crossing books (G2)

## C6  Store write, erase, overcharge cycles (T5, IR5, IR6)  -  PASS

- max residual 7.694e-17 against tolerance 1e-12; draws 20000; refused 825730; paid 374270; 0.6 s
- worst draw: passive limiter engaged 825730 times of 1200000; printed T5 digits off by 1.2e-04 and 2.3e-04
- sub-results: passive PASS, write_erase PASS, reversal PASS, overcharge PASS, t5_law PASS, t5_printed_digits PASS
- passive: max |s| 0.999991237256781 (<= 1), min Q/S -9.65e-16 (>= -1e-12), limiter active 825730 times, sign reversals 9611
- write-erase: sum W_d = sum Q to 7.69e-17 of S; every driven Q = W_d - dF >= 0: True
- reversal past B_c: flipped sign in 20000 of 20000 sub-T_c draws, Q >= 0 on all: True
- overcharge s in (1.05, 1.9): Zeeman work exactly 0 on the 19264 draws that stay above 1: True; relaxation vs exp(-Gamma t): 3.42e-16; Q = e_1(s^2 - s'^2); leak time at E_b0/kT = 40: 2.35e+08 s
- T5 numbers against the rule's literal 1e-3 relative: s*(65 uT, T->0) = 1.354e-08 vs sheet 1.354e-8, relative gap 1.23e-04; s*(0.35 T) = 7.2917e-05 vs sheet 7.29e-5, gap 2.29e-04 (FAIL).  Both equal B/B_c0 (B_c0 = 4800 T) to 1e-3, so the IR5 law is internally consistent: the printed digits of T5 are the discrepancy, a Level 1 finding (SQ3).  At 300 K the same law gives 1.679e-08
- term or law implicated if this fails: T5 printed numbers (sheet digits); IR5 target and barrier / clipped-moment split are consistent

## C7  Ring quench (T7)  -  PASS

- max residual 2.459e-16 against tolerance 1e-12; draws 20000; refused 3760; paid 16240; 0.0 s
- worst draw: draw 811: W=2.349e+05, E_pair=4.44e+04, E_surg=26.1
- sub-results: quench PASS, hand_close PASS
- ledger: E_pair + E_surg (pre-state, L.epair, L.e_surg) = heat deposited in the 6 ring cells (L.quench) + masked terms left (L.ring_energy on the post-state): 2.46e-16; W after = 0 on every quench and unchanged on every pass; gate restated independently in the check
- quench by T only 9562, by n_s only 1915, both 4763, gate passes (nothing happens) 3760; refused column = gate passes
- errata 3 (closes SQ10, finding C): E_pair = k W^2 owns the whole ring energy; quench heat = E_pair(W) + E_surg = the cost of opening, written out in the check as k W^2 + tension W L_rim: 4.92e-16 relative; no mask, no joule left at W = 0
- W_max = floor(L j_c A/Phi_0M): E_pair(W_max) <= L (j_c A)^2/2 < E_pair(W_max + 1) on 4000 draws: True; the sheet illustration (3.86e-7 H, 1e10 A/m^2, 1 mm^2) gives 1.867e+12 (sheet 1.87e12)
- hand close (errata v1.5.2 item 3): drain W_0 to W_m (work D = k (W_0^2 - W_m^2) to a load) then break (E_pair(W_m) + E_surg to heat): k W_0^2 + E_surg = D + heat to 2.68e-16 of S; heat >= k W_th^2 + E_surg on every draw, equal on the 6555 full-drain draws; a drain below W_th or above W_0 refused on 40000 of 40000 extra targets; control (the break returns E_pair(W_m) as work) fails closure in 20000 of 20000 draws
- one law: the quench heat equals L.break_ring on the same W on every failing draw: True
- term or law implicated if this fails: T7 gate / quench booking (L2); hand-close booking (errata v1.5.2 item 3)

## C8  The cart (M-2 + L1) and the T8 fuel chain  -  PASS

- max residual 2.699e-16 against tolerance 1e-12; draws 20000; refused 20000; paid 20000; 0.2 s
- worst draw: draw 9627: M=7.99, J=3.32e+04, v0=-48.8, n1=5.35, n2=5.55
- sub-results: single PASS, chain PASS
- energy R - dK_1 - dK_2 - dK_3 - J_T - A - H_3 (launch kin1, face kin1, reabsorb kin1 + the face closure): 2.70e-16 of S (tol 1e-12)
- cart net impulse vs -J_T/v2: max rel 5.84e-14; cart + escaping pulse momentum 5.84e-14 of the face impulse (structural); J_T = 0 (opaque plate) draws 9985: net 2.60e-16
- fuel stopped: launch refused on all 20000 draws, cart velocity unchanged: True
- fuel chain (T8), 4000 carts x 60 cycles on a finite fuel store (J 1e3-1e6 J: the explicit 1/2 M v^2 difference is ill-conditioned for a tiny J on a heavy fast cart, roundoff 1e-9 J on 1.2e7 J): fuel drop = body heat + escaped J_T + A + H_3 + cart kinetic change 3.56e-13 of S (tol 1e-9; cart dK from 1/2 M v^2, independent of kin1), fuel never negative True, carts that launched at least once 1.00; empty store: launches 0, velocity unchanged True
- term or law implicated if this fails: M-2 face impulse / L1 launch recoil / T8 fuel draw

## G2a  Waterfall (height toll)  -  PASS

- max residual 9.430e-14 against tolerance 1e-09; draws 20000; refused 14031; paid 5969; 1.5 s
- worst draw: draw 16338: m=44.8, h=2200, eta=1, gain/S -1.11e-04
- control (breaks the law on purpose): {'min_gain_over_S': 1.0, 'needed': '> 1e-9', 'max_resid': 500.00000000001387}
- 1000 cycles per draw, whole-run closure 9.43e-14 of S_max; net gain (turbine out - E_pair spent) max/S -1.11e-04 (<= 1e-9); per-cycle turbine out <= E_pair drop: True
- refused column = draws whose ring ran down to W_th inside the 1000 cycles; control = height toll set to 0 (it gains m g h per cycle)
- term or law implicated if this fails: T7 height toll m g (z_B - z_A) in C

## G2b  Heat pump / engine on the throat (Carnot)  -  PASS

- max residual 1.642e-16 against tolerance 1e-12; draws 20000; refused 4594; paid 15406; 0.0 s
- worst draw: draw 1721: Tc=250.9, Th=259.4, m=26.1, eps=0.424
- control (breaks the law on purpose): {'min_gain_over_S': 0.006382325213429672, 'needed': '> 1e-9'}
- work <= Carnot x heat from the room: True (margin min 1.04e-02 of Q_h); entropy of both reservoirs + ring non-decreasing: True
- cycle: parcel crosses to the room (height credit), is heated there (Q_h from the room), a reversible engine runs it down to T_c (work <= exergy), it crosses back (height debit); ring surplus heat to the cold side
- refused column = ring could not pay the return crossing; control = parcel booked at room temperature with no heat drawn (free enthalpy)
- term or law implicated if this fails: T7 / P3 crossing booking of the packet enthalpy

## G2c  Granite loop (A2 quietness)  -  PASS

- max residual 0.000e+00 against tolerance 1e-09; draws 20000; refused 20000; paid 0; 3.9 s
- worst draw: max |s| 1.721e-08 (T->0 slope 65 uT: 1.354e-08)
- control (breaks the law on purpose): {'max_s_ctrl': 0.0006203177156476928, 'needed': '> 1e3 x the ambient maximum (a loose e_1 = 1e-2 J/kg)'}
- 200 relaxation steps at ambient 25-65 uT, 200-330 K: max |s| 1.721e-08 <= ambient target s*(T) on every draw: True; energy books close to 0.00e+00 of S_max
- ring at W = 0: every crossing refused (gate ii); no fuel is drawn because nothing launches.  Left out: k_x leak and g_M (no pick, OQ15).  SQ3: at 290 K the same law gives up to 1.7e-8, so the pass is "never above s*(T)", not "below 1.4e-8"
- refused column = ring crossings refused; control = a gem class with a loose dial: ambient charges it
- term or law implicated if this fails: A2 window dials (feeds l1_windows.py)

## G2d  Write-discharge through a coil  -  PASS

- max residual 1.036e-16 against tolerance 1e-12; draws 40000; refused 0; paid 40000; 0.0 s
- worst draw: gem draw 2520: s1=0.000245, B=-23.5, T=336.1
- control (breaks the law on purpose): {'draws_with_gain': 9391, 'draws_total': 20000, 'gem_class_draws_with_gain': 0, 'needed': '>= 1% of draws (magnetite class)'}
- closed cycle, coil out - W_d max/S: gem -1.52e-03, magnetite -1.22e-04 (<= 1e-9); coil out <= W_d - leak heat - Q: True; whole-cycle ledger 1.04e-16 of S
- coil takes the field terms (e_dm clip^2 - Zeeman) of the store; the e_1 s^2 part is heat.  The write loss eta = 1 - (1e-9..1e-2) is a driver property of the toy (SQ5: the sheet gives Q = W_d - dF but no W_d law)
- control = write paid on a free energy without e_dm while the coil still harvests the self-field.  It gains on magnetite (e_dm 9.3 > e_1 2.6 J/kg) and cannot on the gem class (e_dm 17 << e_1 4e5): gem-class control gains 0 draws
- term or law implicated if this fails: T5 e_dm clipped term / IR5 booking

## G2e  Crack release and chain of gems  -  PASS

- max residual 2.730e-16 against tolerance 1e-12; draws 20000; refused 0; paid 20000; 1.4 s
- worst draw: chain heat/pumped max 0.2206
- control (breaks the law on purpose): {'min_heat_over_pumped': 29.862709481572075, 'needed': '> 1'}
- single crack: stored energy = sum of 8 paid write steps (L.drive); heat = L.crack deposit in 4 store cells; heat = stored to 1e-12, heat <= energy pumped in W_d, store gone: True; no crack just below the cap: True
- chain of 100: total heat <= total pumped on every draw: True; each gem heat <= m (F(s) - F_min(B)): True; a neighbour store raised above its own value: 0 draws
- neighbour model: crack heat warms the next gem (fraction f, c_p 800 J/kg/K); above T_c the store relaxes passively (IR5, Q >= 0).  SQ7.  Control = neighbours pumped to the cap for free
- term or law implicated if this fails: IR6 crack booking (O4: a crack is a heat dump)

## G2f  Cooling lava through T_c in 65 uT  -  PASS

- max residual 5.050e-04 against tolerance 0.00051; draws 20000; refused 0; paid 20000; 7.4 s
- worst draw: max |s| 0.000505 (limiter 2u = 0.000505); max stored energy 0.7574 J of 1e6 kg
- control (breaks the law on purpose): {'draws_with_stored_energy_over_1J': 20000, 'max_s_ctrl': 0.02585558779210474, 'needed': '>= 1% of draws'}
- cooling 1000 K to 290 K in 1 K steps, step time 1 s to 1e12 s; magnetite e_1 2.6 J/kg, B_c0 0.056 T; |s| <= B m_1 n_c/(e_s rho) at every T; doorways: ring at W = 0 opens nothing
- control = the IR5 target with no Q >= 0 limiter (the v1.1 store): s follows tanh near T_c
- term or law implicated if this fails: IR5 limiter (theta) / T5 e_dm

## G2g  Gem through a coil (C30)  -  PASS

- max residual 5.478e-15 against tolerance 1e-12; draws 20000; refused 0; paid 20000; 6.4 s
- worst draw: draw 15480: mu B0=-5.2 J, M_c=343, v=5.84
- control (breaks the law on purpose): {'draws_with_energy_gain': 18991, 'needed': '>= 1% of draws (residual > 1e-6 of S)', 'momentum_resid_max': 2.0000000000000036}
- free gem and coil, 400 steps: per-step energy (K_gem + K_coil + E_X, kinetic terms from L.kin1) 5.48e-15 (tol 1e-12 S), whole run 1.68e-15 (1e-9); total momentum drift max 4.96e-15 (tol 1e-9)
- closed lap, gem dragged out and back by an agent: ledger (agent work = K_coil + dE_X) 1.53e-14; coil held fixed: net agent work 3.30e-16 of S (conservative field: 0); coil kinetic energy >= 0
- integrator = discrete gradient (Gonzalez) for the pair force: exact energy and momentum at any dt.  Control = coil pushed the same way as the gem
- term or law implicated if this fails: L3 force from E_X = -m B (reaction on the coil)

## R1  Ray-marched dispersive pulse on a body (lens force, L1)  -  PASS

- max residual 2.297e-12 against tolerance 1e-09; draws 2000; refused 713; paid 1287; 1.3 s
- worst draw: draw 1348: omega/omega_0 1.07, g 1.95, V -4.89, J 1.5e+05
- control (breaks the law on purpose): {'draws_failing_closure_with_a_2x_lens_force': 710, 'needed': '>= 1% of draws (residual > 1e-9 of S)'}
- 3000 RK4 steps per draw; J + K_body closes to 2.30e-12 of S = J0 + K0 + J1 + K1 (run tolerance 1e-9); sum of L.kin1 steps vs the explicit change of P^2/2M: 2.40e-16
- momentum a k + P: 5.47e-15 (structural: the two slopes are the same number with opposite signs)
- reflected 713, transmitted 1287, unresolved 0; pulse energy changes by more than 1e-9 J in 1.00 of the reflected draws (the exchange is live); v_ph v_g = c^2 on the dispersion to 4.4e-16
- a 2x-wrong lens force on the body fails the closure in the control column.  Left out: diffraction, 3D, pulses in cells (the closure is the point).  J scaled to 1e4-1e6 J and M to 1-10 kg so the J V/c exchange sits above roundoff
- term or law implicated if this fails: L3 lens force F = (J/omega) grad(omega)|_k / L1 on a moving medium / dispersion

## R2  Resonator ring-up and jerk dump (T9, IR11)  -  PASS

- max residual 1.406e-15 against tolerance 1e-09; draws 20000; refused 13225; paid 6775; 0.0 s
- worst draw: draw 9969: omega_r 1.54e+11, Q_L 48.6, T/tau 0.051
- control (breaks the law on purpose): {'draws_failing_closure_with_no_loss_row': 20000, 'needed': '>= 1% of draws (residual > 1e-9 of S)'}
- drive energy + E_0 = E_r(T) + heat + pulses, losses by 64-point Gauss-Legendre quadrature of E(t) omega_r/Q: 1.41e-15 of S (tol 1e-9)
- ring-up tell: E(tau) = (1 - 1/e) E* for tau = Q_L/omega_r to 1.1e-16; steady state P_loss + P_rad = P_in to 4.9e-16; P_in <= P_drive; fuel P_in/eta_b >= P_in
- jerk dump: heat (Q_L/Q_loss) + pulses (Q_L/Q_rad) = E_r to 4.4e-16, both >= 0.  The split of the dump by the loss ratio is the toy's reading (SQ11: the sheet says "dumps as heat and pulses" and gives no split)
- refused column = draws detuned to P_in < P_drive/2
- term or law implicated if this fails: IR11 loss rows / P2 draw P_in/eta_b / T9 masked E_r

## C9  Paid charging of a store (W_d, errata 1)  -  PASS

- max residual 2.740e-16 against tolerance 1e-12; draws 20000; refused 301; paid 19699; 0.8 s
- worst draw: draw 9856: omega_r 2.02e+10, Q_ch 95.3, delta_s/halfwidth -8.74, eta_w 0.497, s0 -2
- sub-results: C9a PASS, C9b PASS, C9c PASS
- control (breaks the law on purpose): {'draws_failing_closure_with_undetuned_Q_ch': 17978, 'needed': '>= 1% of draws (residual > 1e-9 of S)'}
- [C9a] PASS resid 2.74e-16 (tol 1e-12): closure: P_in T/eta_b = body heat + dE_r + dE_S + Q_write + crack heat + loss heat + pulses, S = sum of |every term| incl. E_r and E_S before and after: 2.74e-16 of S (event tol 1e-12)
- [C9b] PASS resid 5.09e-15 (tol 1e-09): 400 ticks of Gamma_leak dt = 0.05 each, drive then L.store_step leak: energy written eta_w dW_d = energy booked by the leak in the converged tick: 5.09e-15 relative (tol 1e-9); s unchanged over the last tick: 0.0e+00
- [C9c] PASS resid 1.17e-15 (tol 1e-09): 2000 gems driven from s = 0 to the crack in 9-62 ticks (mean 35.3); every run ends in exactly one crack: True; runs that pass |s| = 1 into overcharge before the crack: 2000 of 2000 (need >= 99%)
- [C9a] independent: store share, loss heat and pulses by 64-point quadrature of rate x E_r(t), Lorentzian written out in the check: 2.42e-15 of the fuel (tol 1e-9)
- [C9a] Q_write >= 0 on all; P_in <= P_drive; remainder left in E_r >= 0; e_1 s^2 = e_cap exactly on the 301 cut ticks and IR6 empties the store (heat in 4 cells, L.crack); s' vs the sheet's closed form s^2 + eta dW_d/(m e_1) (the e_dm term is the only difference): worst relative 4.4e-05 on 15536 draws
- [C9a] branches: detuned (Gamma_ch < half resonant) 17047, overcharge |s'| > 1 without crack 4167, cut at e_cap 301; refused column = cut ticks
- [C9a] addendum 4: gamma_ch reads the detuning against omega_store (ws, default omega_r) and takes a peak multiplier strength (default 1.0); every draw here is self-resonant, so the numbers are the same as before the change, and the omega_r != omega_store case is the LineConversion test (test_l1_toy.py), not a C9 draw
- [C9a] CONTROL: the loaded Q built from the undetuned omega_r/Q_ch (reply 13 as written) while the store receives Gamma_ch(delta_s): E_r drains faster than the exits receive, the difference has no owner
- [C9b] continuous prediction eta_w P_to_store = P_leak(s) (target charge s*) vs the converged charge: 2.51e-02 relative; it differs only by the step size (tolerance 3 Gamma dt = 0.15; the exact discrete fixed point has the factor 1 - exp(-2 Gamma dt) in place of 2 Gamma dt)
- [C9b] leak time at E_b0/kT = 40 and 300 K is 2.35e+08 s: only a leak-active store saturates below the crack; refused column = overcharge targets (|s| > 1, 509 draws)
- [C9c] whole-run fuel closure (fuel = body heat + E_r + write heat + crack heat + loss heat + pulses; the store ends empty): 1.17e-15 of S (tol 1e-9)
- [C9c] crack heat (L.crack, summed over the gem cells) = sum of the written energies eta_w dW_d over the ramp: 3.42e-15 relative (tol 1e-9): the crack dumps exactly what was written, the loss rows own the rest; the cut tick leaves its undrawn remainder in E_r (>= 0 on all); no draw after the crack (store gone, s = 0)
- [C9c] refused and paid columns = runs
- term or law implicated if this fails: IR11 loaded Q and P_to_store (one detuned rate), IR5 driven row, IR6, P2 draw

## C10  Two-leg reversal of a store (errata v1.5.2 item 2)  -  PASS

- max residual 2.158e-16 against tolerance 1e-12; draws 20000; refused 904; paid 19096; 0.0 s
- worst draw: draw 11412: s0=-0.8563, eta=0.363, m=0.137, Q1=4.01e+04, W_d=65.14
- sub-results: closure PASS, values PASS, signs PASS, cycle PASS, controls PASS
- control (breaks the law on purpose): {'needed': '>= 1% of draws each', 'draws_failing_when_leg1_returns_its_energy': 20000, 'draws_failing_when_leg1_returns_and_books_heat': 20000}
- ledger -W_d + returned + E_S' - E_S + Q_1 + Q_2 + crack heat = 0 (E_S from the check's own closed form): 2.16e-16 of S on 20000 reversals; Q_1 = m F(s_0) (independent) to 1e-9; energy returned to the resonator is exactly 0 on every draw
- branches: overcharged s_0 (|s_0| > 1) 9538, leg 2 cut at e_cap with IR6 904 (refused column = cut), eta_w < 0.2 3156, |s_0| < 0.05 450
- closed hysteresis cycle s_0 -> -s_1 -> s_0: fuel = heat to 2.53e-16 of S, fuel >= 0 (the loop loss is the two erasures plus the write heat); store returns to s_0 to 1e-9
- independent values: new-sign root, cut branch at e_cap with crack heat m F(s_cap) = eta_w W_d: True; signs, zero return, remainder >= 0: True
- term or law implicated if this fails: the reversal law (errata v1.5.2 item 2) / T5 and IR5 booking; the IR5 barrier is not read here (passive relaxation only)

## v1.5.1 (errata 2026-12-02: reply 13 Q1-Q3, Q5)

- **C9 paid charging (W_d, errata 1): PASS.**  One-tick closure of the fuel (body heat + dE_r + dE_S + write heat + crack heat + loss heat + pulses) 2.74e-16 of S (event tolerance 1e-12) on 20000 draws; sub-checks {'C9a': True, 'C9b': True, 'C9c': True}.  The control that builds the loaded Q from the undetuned omega_r/Q_ch fails closure (> 1e-9 of S) in 17978 of 20000 draws; two mutation tests (undetuned rate law, no write heat) fail C9 in test_l1_toy.py.
- **E_pair, whole-energy form (errata 3): C5 PASS (5.37e-14), C7 PASS (2.46e-16).**  C7 quench heat = E_pair(W) + E_surg = the cost of opening, no mask, W_max = floor(L j_c A/Phi_0M) (illustration 1.87e12); C5 reads the drawable energy E_pair(W) - E_pair(W_th).  Mutation: the old form k (W^2 - W_th^2) fails C7.
- **Frame (errata 2):** C2's docstring states v_e = v + p/(2M); the C2 closure and the R_F = 1 reflection limit are that statement (no new check).
- **Open from this round:** the cut tick of C9 leaves the undrawn remainder in E_r (ASSUMED here, the sheet does not say); C6 now compares against the v1.5.1 printed digits (1.354e-8, 7.29e-5) at the literal 1e-3 and passes (finding A resolved)'s literal 1e-3, so its printed-digits part still FAILs; the sheet now prints 1.35e-8 and 7.29e-5 (errata 5), 3-digit roundings of 1.354e-8 and 7.2917e-5, which are 3.0e-3 and 2.3e-4 off (the first would still miss the rule's 1e-3): unchanged here because no threshold of the rule may move.

## v1.5.2 (errata 2026-12-05: reply 14 section 3, answers 1-4)

- **C10 two-leg reversal (errata item 2): PASS.**  Closure per reversal (-W_d + returned + dE_S + Q_1 + Q_2 + crack heat, E_S from the check's own closed form) **2.16e-16** of S (event tolerance 1e-12) on 20000 draws; sub-results {'closure': True, 'values': True, 'signs': True, 'cycle': True, 'controls': True}.  Controls: leg 1 returning its energy fails in 20000 draws, returning it and also booking it as heat in 20000 of 20000.  Three mutations (skip leg 1, an efficiency on the erasure, leg 1 returns its energy) fail C10 in test_l1_toy.py.
- **C7 drain then break (errata item 3): PASS** ({'quench': True, 'hand_close': True}).  hand close (errata v1.5.2 item 3): drain W_0 to W_m (work D = k (W_0^2 - W_m^2) to a load) then break (E_pair(W_m) + E_surg to heat): k W_0^2 + E_surg = D + heat to 2.68e-16 of S; heat >= k W_th^2 + E_surg on every draw, equal on the 6555 full-drain draws; a drain below W_th or above W_0 refused on 40000 of 40000 extra targets; control (the break returns E_pair(W_m) as work) fails closure in 20000 of 20000 draws
- Item 1 (the store's resonance in `magic_lines`) and item 4 (the e_cap cut leaves the remainder in E_r, already in C9) are sheet and column changes; the toy keeps omega_store and Q_ch as arguments of store_tick, so no new check.

## v1.5.3 (errata 2026-12-06: reply 15 catch 4 and answer 7)

- **gamma_ch, the Lorentzian's denominator (addendum 4): C9 PASS, closure 2.74e-16 of S (event tolerance 1e-12), sub-checks {'C9a': True, 'C9b': True, 'C9c': True}.**  The detuning is now read against omega_store, so f_lo and f_hi stay the half-maximum edges when an external cavity has omega_r != omega_store; strength is a dimensionless multiplier on the peak rate, 1.0 for every M1 line.  C9's draws are self-resonant, so its numbers are those of the v1.5.2 round; the new test class LineConversion (test_l1_toy.py) checks omega_store = pi (f_lo + f_hi), Q_ch = (f_lo + f_hi)/(2 (f_hi - f_lo)), the two edge rates at half of the peak (self-resonant and omega_r/omega_store from 0.05 to 20), the strength scaling, the ledger with omega_r != omega_store, a control (the old form fails only off resonance) and three mutations.

## Level 1 findings (problems in the sheet, not patched in the toy)

- LEVEL 1 FINDING A (T5 printed numbers; RESOLVED by the v1.5.1 errata, which print 1.354e-8 and 7.29e-5): the sheet prints s = 1.4e-8 (65 uT) and 7.3e-5 (0.35 T); the IR5 law with the gem constants gives 1.354e-8 and 7.2917e-5 (3.3e-2 and 1.1e-3 relative).  The rule's 1e-3 is not met; the toy was NOT adjusted (the first pass had substituted half a unit of the last digit, which was a loosened threshold).  Fix at the sheet: print 1.35e-8 and 7.29e-5, or correct the constant.
- LEVEL 1 FINDING B (M-2 finite mass): section 2 does not define the face frame for a recoiling face.  At M = infinity the sheet's split closes exactly (verified with no free parameter).  At finite M closure needs the mean velocity ve = v + p/(2M); this is a reading, and it matches the closed-form reflection rule to 1e-9 (R_F = 1 limit).  C2 therefore passes under a stated reading, not under the sheet's words (SQ1).
- LEVEL 1 FINDING C (T7 quench offset): E_pair is relative to W_th; the quench booking is ambiguous by kp W_th^2 (SQ10).
- LEVEL 1 FINDING D (launch refusal): sheet and rule disagree on whether R < 0 refuses (SQ2).
- LEVEL 1 FINDING F (v1.5.2, ring state): T7 fixes K_rim at opening, so E_surg is state of the ring; after a drain (or a creep step) it is not tension x W of the current W.  The toy passes E_surg to L.break_ring as the number paid at opening; the quench path still uses tension x W of the ring's W because C7's draws never drain first.  The ring record needs E_surg (or K_rim) as its own number (notes 12.9).  Not a new dial.
- LEVEL 1 FINDING G (v1.5.2, erasure rate): leg 1 of a reversal (and so a discharge) has no coercive field or rate in the sheet: an opposite-sign drive of any size erases a stored gem in one step.  The release is bounded by the stored energy (never above what was pumped in), so C146 (i) holds, but it is a bomb on command at tick resolution.  Reading the IR5 barrier for the opposite direction would be a sheet change (notes 12.8).
- LEVEL 1 FINDING E (W_max has no value): the T7 credit rule needs W_max from B9; closed-cycle no-gain holds for every W_max tried, but G2a-style credit headroom is unanchored (SQ6).

## Failures traced to the sheet

None.

## Sheet questions (readings the toy had to choose)

- **SQ1** [CLOSED by errata 2, v1.5.1: v_e = v + p/(2M)] M-2 / section 2: 'solved in the face's rest frame and transformed back' does not say how a pulse's energy and momentum transform, nor which velocity is the face's when the face recoils.  Toy reading: the face frame is the MEAN velocity v + p/(2M) during the impulse; there the Doppler-shifted pulse J(1-u1) splits by energy into R_F, T_F, A_F; lab energies E'/(1+u1), E'/(1-u2); pulse momentum E/v_ph.  With that reading the split closes energy EXACTLY with no free parameter (C2).  The first pass of the toy used a free scale to force closure, which was circular and is gone.  The sheet needs this one line (mean velocity; momentum E/v_ph in every frame; R_F a fraction of energy).
- **SQ2** L1 launch: the sheet says a launch is NOT refusable and asserts R > 0; PASS_RULE_M2 C3 says R < 0 is REFUSED.  The toy refuses (the source cannot emit).  One of the two texts should change.
- **SQ3** T5 / G2c: the printed 's = 1.4e-8 at 65 microtesla' and '7.3e-5 at 0.35 T' are 1.354e-8 and 7.2917e-5 from the sheet's own IR5 law (B_c0 = 4800 T): 3.3e-2 and 1.1e-3 relative.  Literal pass rule 1e-3: FAIL.  Either the digits or a constant of the gem class is off; the law is internally consistent.  Also G2c's 'stays at 1.4e-8' can only mean 'never above s*(T)' (at 300 K the target is 1.68e-8).
- **SQ4** IR5 'theta, the largest fraction in (0,1] with Q >= 0' is exact only while F is one parabola; across the |s| = 1 clip kink F is piecewise and not convex when 2 e_dm exceeds the Zeeman slope, so 'largest' is not unique.  The toy takes the closed form from the local parabola and halves until Q >= 0 on the true F.
- **SQ5** [CLOSED by errata 1, v1.5.1: W_d through the resonant load channel; C9] IR5 driven writing: the sheet gives Q = W_d - dF but no law for W_d.  The toy uses a driver of efficiency eta <= 1.  Which loss law is meant is open; it enters no pass condition except Q >= 0.
- **SQ6** T7 draw rule: 'a credit takes the largest W' <= W_max' (current at j_c A_wire, B9) has no value in the sheet.  The toy draws a headroom of 0-5% above the start (C5) and 5% (G2b).  Credit headroom is arbitrary until B9 gives a number; the no-gain results hold for any W_max but the size of the credits does not.
- **SQ7** IR6 / G2e: 'pumps no neighbour store beyond that neighbour's own input' needs a rule for where crack heat goes.  Toy: a fraction warms the next gem (c_p 800 J/kg/K); a gem pushed past T_c relaxes passively (Q >= 0).  The sheet should say crack heat reaches neighbours only as heat (P1 cell pool), never as a field.
- **SQ8** C3 rule text 'abs(H - R) <= 1e-12 J': read as 1e-12 times the pulse energy J.  The literal absolute reading cannot hold for J = 1e6 J in float64 (roundoff 1e-10 J).  The report prints both.
- **SQ9** G2g / L3: the 'closed lap' is read as: gem dragged out and back by an agent with the coil held fixed (net work 0); for a free coil the agent work equals the coil's kinetic gain plus the change in E_X.  The sheet does not say whether the coil must also return.
- **SQ10** [CLOSED by errata 3, v1.5.1: E_pair = k W^2, quench heat E_pair + E_surg; C7] T7 quench: E_pair = kp (W^2 - W_th^2) is relative to W_th.  'W goes to 0 and E_pair, E_surg go to heat' closes if the masked term is simply absent below W_th; if E_pair(0) is read off the formula, the heat must be E_pair + kp W_th^2 (the offset is real energy kp W_th^2 in the ring's field).  The sheet should say which.
- **SQ11** IR11: 'an aim jerk detunes it: E_r dumps as heat and pulses' gives no split.  The toy splits by the loss ratio Q_L/Q_loss : Q_L/Q_rad (the two exits of the same ring-down).

## What a pass can and cannot show

- C2: the energy row is a result (the face solve never calls kin1) under the SQ1 midpoint reading; the momentum row is structural (p is defined by momentum).  What C2 cannot show is that the sheet's WORDS fix the finite-M rule: it does not (finding B).
- C4: the energy rows (cell, pulse, pool heat, payer) come from L.transition and sum to zero by its construction; the independent tests are the entropy sum, the shifted melting point and Carnot.  A transition without the pulse term fails the entropy row (test_mutation).
- C6: Q = F(s) - F(s') is the heat by definition, so the passive energy rows are exact; the substance is the limiter theta (Q >= 0), |s| <= 1, the leak rate and the T5 numbers (which failed before the v1.5.1 errata, finding A).
- C7 and G2e: heat is deposited by L.quench / L.crack into cells and compared with the pre-state terms and the post-state terms (C7) or with the stepwise paid write-ramp (G2e); a quench that leaves E_surg or a crack that leaves 10% of the store fails (test_mutation).  They cannot detect a wrong value of E_pair or e_cap, only wrong booking.
- G2b: W <= Carnot follows from W = eps x exergy with eps <= 1; the substance is that the doorway books the packet's own enthalpy and the ring only the height toll, which the control breaks.
- C1: the 'implicit Ohm' form makes Joule heat d^2/kappa exact per face; the test is that the drive and the heat include pi_p (the control omits it and double counts).
- R1: the momentum row is structural; the energy row tests the lens force and RK4 only to 1e-9 of S, so the p^2/2M term of kin1 (5e-12 of J at these scales) is not seen there (C2, C3, C5, C8, G2g see it).  Pulses are rays in 1D: no cells, no diffraction.
- C10: Q_1 = m F(s_0) is the definition of the erasure heat, so the ledger rows close by construction; the independent parts are the E_S terms written out in the check, the new-sign root, the exact zero return and the closed-cycle identity fuel = heat = m (F(s_0) + F(s_1))/eta_w.  The two controls (and three mutations in the tests) are what show it can see a returned or mis-booked erasure.  It cannot show that the erasure should be free of a coercive threshold (finding G).
- C7 hand close: drain work and break heat are books of one E_pair; the check cannot tell whether a real hand drain is slow enough to be work (the sheet says the mage pays the pace) and has no loss law for the load.
- R2: the exact ring-up solution is checked against an independent loss quadrature; it tests the booking of IR11, not whether the Q values are right.
- Anchor flux creep (IR9) is modelled as W falling in whole quanta by Anderson-Kim; U_0 has no sheet value (c is drawn).  The result is only that creep cannot raise E_pair.
- Not tested anywhere: planet and near-field momentum (OQ36), Q_ij and knots, P4 chemistry, spin sector T6, hiss, diffraction, 3D.  No pulse-in-cells ray march.

## Development log

- FIX ROUND 1 (after a sceptic's review of the first pass).  What changed and why:
- C2: the first pass chose one scale on both outgoing pulses so that energy closed (tautological).  face() now uses the midpoint velocity and never sees kin1; closure is checked against kin1.  Added a Fermi chain of bounces and the reflection-limit cross-check.
- One impulse law: kin1 (core) is used by face checks, door anchors, the cart, the coil, the Fermi chain and the ray; the first pass hand-coded p.v + p^2/2M in several places.
- C7 / G2e / C4: the first pass set heat equal to the terms it then 'checked'.  Heat now comes from L.quench / L.crack / L.transition and is compared with independent evaluations (post-state terms, stepwise write ramp, entropy).
- C6: the T5 numbers are compared at the rule's literal 1e-3 (the first pass had loosened to half a unit of the last digit).  The failure was reported as a Level 1 finding and is resolved by the v1.5.1 errata.
- Scope added (addendum): R1 ray-marched dispersive pulse, R2 resonator ring-up and jerk dump, T8 fuel chain (C8), IR9 creep and random W_max (C5).
- Size: split into l1_toy.py (core laws) and l1_toy_checks.py (drivers) as the rule requires; one statement per line.
- v1.5.2 ROUND (2026-12-05): addendum 3 written first, then core laws L.reverse_store, L.drain_ring, L.break_ring (L.quench now = gate + break_ring, one booking), checks C10 and the C7 hand-close block, tests incl. 5 mutations.  One toy bug found by running: RCAP not imported into the drivers (NameError), fixed before any result was read.  Nothing tuned.
- Earlier toy bugs fixed in the first pass, each on evidence: C5 loop tests started at a non-integer W; C6 overcharge draws that relax through |s| = 1; C1 root bracket and reservoirs; G2c control threshold; G2d control class; G2e per-gem bound; G2g kinetic differences (now L1 form).

## Left out (as the rule states) and what that means

3D grid, quasi-static near-field solve, TDGL beyond the 1D wire, Q_ij and knots, P4 chemistry, spin sector T6, planet angular momentum (OQ36), diffraction spread (O6), hiss, pockets.  The toy does not test any law that lives in those.
