# M-Lab 1 report: Bucket A windows (Level 1 target sheet v1.1)

Produced by `lab/magicL/l1_windows.py` (tests: `test_l1_windows.py`).  Every window below is arithmetic on the inputs listed at the end; nothing is fitted.  Method: reply 11 section 2 and sheet section 4.

**How to read it.**  A bound is a lower or an upper edge on the dial, written as an inequality in physical units.  Its status is the weakest status of the inputs it reads: SRC (every input cited), ASM (an input the sheet itself declared ASSUMED), U (an input marked unverified, needs a source), or OPEN (the bound needs a decision nobody has made; it carries a question and does not enter the window).  The window is [largest lower edge, smallest upper edge].  The pick is the geometric middle.  G6 verdict: OK means the window spans a factor of 10 or more, NARROW 2 to 10, KNIFE under 2, EMPTY means the edges cross (a structural conflict).  ONE-SIDED means one edge is OPEN, so no pick can be made.

**Scenarios.**  'as written' takes the sheet's IR5 exactly as it is.  'IR5 clamped' switches off the bounds that exist only because IR5's writing target is unbounded near the Curie point (finding F1).  The clamp is not adopted here; it is shown so the owner can see what the decision is worth (W7).

## 1. Windows

| Dial | Scenario | min | max | max/min | geometric middle | G6 verdict | binding lower | binding upper | sheet provisional |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A1 alpha_M (q_M = sqrt(alpha_M/alpha_EM) e) | as written | none | 0.29 | none | none | ONE-SIDED | - | A1.U1 | (u), solver |
| A2e e_1 (J/kg), store energy per kg at s = 1 | as written | 1e+04 | 2.959 | 0.000296 | none | EMPTY | A2e.L1 | A2e.U2 | 1e+05 |
| A2e e_1 (J/kg), store energy per kg at s = 1 | IR5 clamped | 1e+04 | 5e+05 | 50 | 7.071e+04 | OK | A2e.L1 | A2e.U1 | 1e+05 |
| A2r e_cap / e_1 (cracking ratio) | as written | 6.76 | 0.002 | 0.000296 | none | EMPTY | A2r.L2 | A2r.U2 | 2 |
| A2r e_cap / e_1 (cracking ratio) | IR5 clamped | 2 | 100 | 50 | 14.14 | OK | A2r.L1 | A2r.U1 | 2 |
| A3 eta_b (field watts per fuel watt at sigma = 1) | as written | none | 0.9987 | none | none | ONE-SIDED | - | A3.U1 | (u); the design note 2.5 uses 0.6 |
| A4 x = omega_0,air / omega_cast (default air) | as written | none | none | none | none | UNBOUNDED | - | - | (u) |
| A4p delta = 1 - omega_0/omega of a slow-air pack pulse | as written | 5.56e-16 | 5.45e-14 | 98.01 | 5.51e-15 | OK | A4p.L1 | A4p.U1 | (u) |
| A5 f_max (Hz), bandwidth of the low-pass on sources | as written | 100 | 5.73e+12 | 5.73e+10 | 2.39e+07 | OK | A5.L1 | A5.U1 | 1e+13 |
| A6 W_th (flux quanta of a doorway ring) | as written | 9.12e+09 | 1.34e+13 | 1475 | 3.5e+11 | OK | A6.L1 | A6.U1 | (u); the definition W over thermal is ASSUMED (OQ19) |
| A7 k_x (eps_x = k_x g_M) | as written | 1.13e-06 | 0.01 | 8838 | 0.000106 | OK | A7.L1 | A7.U1 | k_x in [0, 1e-2] (R6) |
| A8 g_chi (J s), g_Q (J/m^3) | as written | none | none | none | none | UNBOUNDED | - | - | none |
| A9 K p (J), chiral stiffness times pitch | as written | none | none | none | none | UNBOUNDED | - | - | none |
| A10T T_pair (K), condensate pairing temperature | as written | none | 275 | none | none | ONE-SIDED | - | A10T.U1 | none |
| A10L lambda_L (m), London screening length | as written | none | 0.05 | none | none | ONE-SIDED | - | A10L.U1 | none |
| A11 tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n | as written | 1 | none | none | none | ONE-SIDED | A11.L1 | - | none |

Units: A1: 1; A2e: J/kg; A2r: 1; A3: 1; A4: 1; A4p: 1; A5: Hz; A6: 1; A7: 1; A8: J s; A9: J; A10T: K; A10L: m; A11: s.

### 1.1 Strict windows (only fully sourced bounds, status SRC)

| Dial | min | max | max/min | verdict | lower from | upper from |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | none | 0.29 | none | ONE-SIDED | - | A1.U1 |
| A2e | none | none | none | UNBOUNDED | - | - |
| A2r | 2 | none | none | ONE-SIDED | A2r.L1 | - |
| A3 | none | none | none | UNBOUNDED | - | - |
| A4 | none | none | none | UNBOUNDED | - | - |
| A4p | none | none | none | UNBOUNDED | - | - |
| A5 | 100 | none | none | ONE-SIDED | A5.L1 | - |
| A6 | none | none | none | UNBOUNDED | - | - |
| A7 | none | 0.01 | none | ONE-SIDED | - | A7.U1 |
| A8 | none | none | none | UNBOUNDED | - | - |
| A9 | none | none | none | UNBOUNDED | - | - |
| A10T | none | none | none | UNBOUNDED | - | - |
| A10L | none | 0.05 | none | ONE-SIDED | - | A10L.U1 |
| A11 | 1 | none | none | ONE-SIDED | A11.L1 | - |

### 1.2 Does the sheet's provisional value sit inside its window?

| Dial | Scenario | provisional | min | max | inside? |
| --- | --- | --- | --- | --- | --- |
| A2e | as written | 1e+05 | 1e+04 | 2.959 | no window |
| A2e | IR5 clamped | 1e+05 | 1e+04 | 5e+05 | yes |
| A2r | as written | 2 | 6.76 | 0.002 | no window |
| A2r | IR5 clamped | 2 | 2 | 100 | yes |
| A5 | as written | 1e+13 | 100 | 5.73e+12 | NO |
| A5 | IR5 clamped | 1e+13 | 100 | 5.73e+12 | NO |

## 2. Flags: structural conflicts in the Level 1 functional

**From the windows (automatic).**

| Verdict | Dial | Scenario | window | max/min | lower from | upper from |
| --- | --- | --- | --- | --- | --- | --- |
| EMPTY | A2e | as written | [1e+04, 2.959] | 0.000296 | A2e.L1 | A2e.U2 |
| EMPTY | A2r | as written | [6.76, 0.002] | 0.000296 | A2r.L2 | A2r.U2 |
| KNIFE | A4p (in omega_0/omega) | as written | [1 - 5.45e-14, 1 - 5.56e-16] | 1 + 5.4e-14 | A4p.U1 | A4p.L1 |

**Dials with an OPEN edge (no pick possible yet):** A1 (ONE-SIDED), A3 (ONE-SIDED), A4 (UNBOUNDED), A8 (UNBOUNDED), A9 (UNBOUNDED), A10T (ONE-SIDED), A10L (ONE-SIDED), A11 (ONE-SIDED).

**From derived checks.**

**F1. IR5's writing target is unbounded near the Curie point, so no value of e_1 or of the ratio makes lava safe.**  IR5 sets s_* = B_par / B_c(T) with B_c(T) = B_c0 (1 - T/T_c) (sheet 1.4).  As T approaches T_c from below, B_c goes to 0 and s_* goes to infinity, and the exact update reaches it at once (E_b = 0 once |B_par| >= B_c).  Cracking is at s_crack = sqrt(r).  So any rock holding a carrier material that cools through its Curie point in B_ext reaches s_crack at a finite distance below T_c.  With B_ext = 65 microtesla and B_c0 = 10 mT (u) for magnetite (T_c = 858 K): r = 2: s_crack 1.41, crossed 3.9 K below T_c; r = 6.76: s_crack 2.60, crossed 2.1 K below T_c; r = 100: s_crack 10.00, crossed 0.6 K below T_c.  A volcano's cooling flow then releases e_cap per kilogram of its magnetite, which is why A2e.U2 and A2r.U2 empty the A2 windows in the 'as written' scenario (a 5e7 kg flow, a 1 GJ ceiling, e_cap at most 20 J/kg against a spark that needs 1e4 J/kg).  G4 names lava; this is the sheet's own formula, not a dial setting.  The fix is in E, M or a coupling (a bound on s_*, a floor on B_c, or a cap on the field-driven target), not in a dial: owner decision W7.

**F2. The slow-air pack has no G6 window in omega_0.**  With n = 1 in air (sheet 1.2), v_g = c sqrt(1 - (omega_0/omega)^2).  'Tens of m/s' (10-99 m/s, C187) needs delta = 1 - omega_0/omega between 5.56e-16 and 5.45e-14: the window spans a factor of 98 in delta (so it passes G6 in that variable), but omega_0 itself has a relative width of 5.4e-14, which is 486 double-precision units, so the dial must be held to about 13 digits.  A pulse whose spectrum is that narrow is long: tau >= 1/(width omega) is 1000 Hz: 2.95e+09 s; 1e+06 Hz: 2.95e+06 s; 1e+09 Hz: 2.95e+03 s.  Real pulses are far broader, so their parts below omega_0 are evanescent and the rest is fast: a bolt does not crawl as one packet.  Cherenkov is not the constraint (phase speed is at least c for n = 1).  To get a slow, dodgeable bolt the sheet needs a different mechanism, which is a decision (D6 offers massive self-bound packets as the other route; the cutoff route as written is not robust).

**F3. A1's granite-below-hiss bound does not bound alpha_M.**  The sheet pairs the hiss with the dissipative conductance Gamma_M (sheet 1.3, N33), and both leftover signal power and hiss power scale as q_M^2, so their ratio is independent of alpha_M to first order.  What that test bounds is f/sqrt(N), a material number: 1/sqrt((dx/d_g)^3) is 0.28% to 3.2% for d_g = 1-5 mm, which matches C46's 'about 1%'.  The only upper edge on alpha_M left is the C189 speed leak: alpha_M <= 0.29 at k_x = 1e-2.  The lower edge needs the ring-up chain (W3).  Reported as ONE-SIDED, not guessed.

**F4. A6's gate has no organisation test, so a flux-and-energy gate cannot satisfy G4 for strong fields.**  At the reference g_M = 1 and a 10 cm ring (L = 3.86e-07 H), putting 1 kJ into the ring gives at most 0.0278 Wb.  Any environment whose field through a 10 cm loop reaches B = 88.49 T, seen through the weak link at k_x = 1e-2, threads as much flux as that human ring.  Lightning at the ring (30 kA, 10 cm) is far below it, so the lightning bound is satisfiable; a star's core field (estimates reach orders above that (u)) is not.  C177 says 'the gate is organisation, not raw energy', and the sheet's definition has no organisation term (T < T_pair, a condensate ring).  The flux-quantum count scales as g_M^2 for the environment and g_M for the human ring (scan in section 3, A6), so the window also closes for large g_M.  Decision W6.

**F5. The sheet's Lower/Upper columns are by purpose, not by direction.**  For A4 ('casting bands pass' is an upper edge on the cutoff) and A6 ('a human ring opens' is an upper edge on the threshold, 'lightning opens nothing' a lower edge) the columns are reversed relative to the inequality.  For A9 both listed cases are lower edges on K p.  This solver assigns direction by the inequality.  Suggested fix: relabel the table columns 'must allow' and 'must not allow'.

**F6. Two sheet provisionals are outside their windows.**  A5 near 1e13 Hz is above k_B T/h = 5.73e+12 Hz at 275 K (section 1.2).  The ratio 2 sits on the G6 floor (A2r.L1) and below the B7 overshoot edge in the 'as written' scenario (A2r.L2: 6.76).

**F7. A2 bounds depend on two sizes the sheet assumed (and the case does not give).**  If a 100 kJ spark has to come from the same 0.1 kg gem, the gem must hold e_cap = 1e6 J/kg, which is exactly the A2e.U1 ceiling at one ton of ore: zero margin (needed gem mass at the ceiling: 0.1 kg).  The ore mass at which the clamped window closes is E_bolt / (r_min e_1_min) = 5e+04 kg (r_min = 2).  Both sizes are decisions (W12).

**F8. A1 (alpha_M) and A3 (eta_b) overlap.**  Both are described as how strongly a body drives the field (sheet 1.3 and P2: alpha_M enters through q_M and the radiation resistance, eta_b is 'field watts per fuel watt').  The sheet gives no relation, so the two windows cannot be solved independently (W13).

**F9. A7 is partly pinned by a library note.**  R6 says the mixing is absent (0) or compulsory at about 1e-2 x g_M.  A free window on k_x is then an interval between two allowed worlds, not a continuum; the window below is what the cases tolerate, the note says only 0 or about 1e-2 occur.

## 3. Every bound, with its source

### A1  alpha_M (q_M = sqrt(alpha_M/alpha_EM) e)

Sheet row: A1: ring-up 0.2-1 s, C169 draw measurable / granite leftover below hiss, no runaway in lightning.  Window as written: [none, 0.29] 1; verdict ONE-SIDED.

| Bound | Side | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1.L1 | lower | ring-up time = stored energy / source power in [0.2, 1] s, with the source power = eta_b x body power; alpha_M enters through the radiation resistance of IR7 | OPEN | OPEN | C183, D6 (ring-up 0.2-1 s), C169 (draw measurable) | sheet 1.2 (pulse launch), P2, IR7 | - |
| A1.U1 | upper | k_x^2 (alpha_M/alpha_EM)^2 / (16 pi^2) <= leak_max, with k_x at its R6 value: alpha_M <= alpha_EM 4 pi sqrt(leak_max) / k_x_max | 0.29 | SRC | C189 (speed split below 1e-3), D6 correction, A7 | sheet T3 and A7 row; C189; library note R6 | k_x_max, leak_max |
| A1.U2 | upper | leftover signal < hiss.  Under the sheet's own pairing (hiss spectral density 4 k_B T Gamma_M with Gamma_M the dissipative conductance, both scaling as q_M^2) the ratio does not depend on alpha_M | OPEN | OPEN | A2, C46, C166, N33: granite leftover stays below the hiss | sheet 1.3 (hiss, 'not a term'), IR10, N33; C46 says about 1% | - |
| A1.U3 | upper | the energy a 1 GJ bolt pumps into the magic field (eps_x^2 E_bolt, times any loop gain) stays below what counts as a runaway | OPEN | OPEN | C146, G4: no runaway in a lightning bolt | G4; C29; sheet T3 | - |

Sensitivity for A1.U2 (a table, not a bound):

| grain size d_g | grains per voxel N = (dx/d_g)^3 | leftover f/sqrt(N) (f = 1) |
| --- | --- | --- |
| 1 mm | 1.25e+05 | 0.28 % |
| 2 mm | 1.56e+04 | 0.80 % |
| 5 mm | 1e+03 | 3.16 % |

Sensitivity for A1.U3 (a table, not a bound):

| g_M | alpha_M | bolt energy reaching the magic field, eps_x^2 x 1 GJ (one pass, no gain) |
| --- | --- | --- |
| 0.1 | 7.3e-05 | 1e+03 J |
| 1 | 0.0073 | 1e+05 J |
| 3 | 0.0657 | 9e+05 J |
| 10 | 0.73 | 1e+07 J |

### A2e  e_1 (J/kg), store energy per kg at s = 1

Sheet row: A2: gem lights wood, spark of a kJ / no planet-scale bomb from charged ore.  Window as written: [1e+04, 2.959] J/kg; verdict EMPTY.

| Bound | Side | Inequality | Value (J/kg) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A2e.L1 | lower | a held gem of at most m_gem holds a 1 kJ spark at s = 1: e_1 >= E_spark_min / m_gem | 1e+04 | ASM | reply 11 section 2 (a spark costs kJ to 100 kJ); sheet A2 row | sheet A2 row (e_1 >= 1e4 J/kg) | E_spark_min, m_gem |
| A2e.L2 | lower | heat delivered by contact in t_ignite at the ignition flux q = dT sqrt(pi k rho c / (4 t)): e_1 m_gem f_transfer >= q A t  (weaker than A2e.L1, shown so the case is not lost) | 640.7 | U | reply 11 section 2 (a contact gem lights wood within seconds) | thermal-slab ignition time (Carslaw and Jaeger; Babrauskas, Ignition Handbook), wood properties (u) | t_ignite, k_rho_c_wood, dT_ignite, A_contact, f_transfer, m_gem |
| A2e.U1 | upper | the whole store released at cracking, e_cap M_ore = r e_1 M_ore, stays below one bolt's energy: e_1 <= E_G4_bolt / (M_ore r_min), with r_min the lower edge of the ratio window | 1.48e+05 | ASM | G4, C146: no planet-scale bomb from an ore body charged by B_ext | sheet A2 row (e_1 <= 1e6 J/kg at ratio 1); IR6 | E_G4_bolt, M_ore |
| A2e.U2 | upper | IR5's writing target s_* = B_par/B_c(T) is unbounded as T goes to T_c, so every magnetite-bearing rock that cools through its Curie point in B_ext can pass s_crack and crack: e_1 <= E_G4_bolt / (M_lava_mag r_min).  Applies only while s_* is unclamped. | 2.959 | U | G4, C146 (lava), IR5 as written  [tag ir5_unclamped] | sheet 1.4 IR5, IR6, G4 | E_G4_bolt, M_lava_mag |

### A2r  e_cap / e_1 (cracking ratio)

Sheet row: A2: ratio e_cap/e_1 > 1.  Window as written: [6.76, 0.002] 1; verdict EMPTY.

| Bound | Side | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A2r.L1 | lower | cracking is not a knife edge at full alignment: s_crack^2 = r >= G6 factor (2) | 2 | SRC | G6, sheet 1.3 T5 (e_cap >= e_1), IR6 | G6; sheet T5 | G6_factor |
| A2r.L2 | lower | the softest writable ore (B_c = B_ext_min) in the strongest region reaches s = B_ext_max/B_c; its energy is s^2 e_1, so r >= (B_ext_max / (Bc_over_Bext_min B_ext_min))^2 | 6.76 | U | G4, C28, B7: a store charged anywhere in the planetary field must not crack  [tag ir5_unclamped] | sheet B7, IR5 (s_* = B_par/B_c), T5 | B_ext_max, Bc_over_Bext_min, B_ext_min |
| A2r.U1 | upper | e_cap = r e_1 <= E_G4_bolt / M_ore with e_1 at its lower edge: r <= E_G4_bolt / (M_ore e_1_min) | 100 | ASM | G4, C146 (ore), spark case (e_1 at its lower edge) | sheet A2 row; IR6 | E_G4_bolt, M_ore |
| A2r.U2 | upper | r <= E_G4_bolt / (M_lava_mag e_1_min).  Applies only while s_* is unclamped. | 0.002 | U | G4, C146 (lava), IR5 as written  [tag ir5_unclamped] | sheet IR5, IR6, G4 | E_G4_bolt, M_lava_mag |

### A3  eta_b (field watts per fuel watt at sigma = 1)

Sheet row: A3: thrown-rock burst about 30 kJ, C26 / sustained 300 W, peak 1-2.5 kW, 1 MJ warms 70 kg 4 K.  Window as written: [none, 0.9987] 1; verdict ONE-SIDED.

| Bound | Side | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A3.L1 | lower | eta_b P_peak t_burst >= E_burst (30 kJ of field energy within the burst), P_peak 1-2.5 kW | OPEN | OPEN | Q12, C26: the body alone delivers a thrown-rock burst | docs/magic-design.md Q12 and 2.5; sheet B2 | - |
| A3.U1 | upper | field energy a body delivers before its waste reaches the heat cap, eta/(1-eta) Q_body_max, stays below a fireball E_fireball: eta <= E_fireball / (E_fireball + Q_body_max) | 0.9987 | U | C26, Q6: a body alone is not a fireball | case C26; docs/magic-design.md 2.5 (conversion waste (1-eta) E/eta goes to the body); Q6 | E_fireball, Q_body_max |

Sensitivity for A3.L1 (a table, not a bound):

| burst length | eta_min at 1 kW peak | eta_min at 2.5 kW peak |
| --- | --- | --- |
| 10 s | 3.00 (impossible, > 1) | 1.20 (impossible, > 1) |
| 20 s | 1.50 (impossible, > 1) | 0.60 |
| 30 s | 1.00 | 0.40 |
| 60 s | 0.50 | 0.20 |

### A4  x = omega_0,air / omega_cast (default air)

Sheet row: A4: casting bands pass in default air (C185) / slow-air pack crawls at tens of m/s (C187).  Window as written: [none, none] 1; verdict UNBOUNDED.

| Bound | Side | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A4.L1 | lower | omega_hum <= omega_0, i.e. x >= omega_hum / omega_cast | OPEN | OPEN | C188: a very low-frequency ward hum stays near field in default air | sheet 1.2 (packets with omega <= omega_0 are evanescent) | - |
| A4.U1 | upper | group speed v_g = c sqrt(1 - x^2) >= v_light-like: x <= sqrt(1 - (v_light-like/c)^2) | OPEN | OPEN | C185, Q4.2 (typical casting is light-like in air) | sheet 1.2 pulse kinematics | - |

Sensitivity for A4.U1 (a table, not a bound):

| lowest group speed called 'light-like' | x_max = omega_0 / omega_cast |
| --- | --- |
| 0.5 c | 0.8660 |
| 0.9 c | 0.4359 |
| 0.99 c | 0.1411 |
| 0.999 c | 0.0447 |

### A4p  delta = 1 - omega_0/omega of a slow-air pack pulse

Sheet row: A4 slow-air pack: pulses crawl at tens of m/s (C187) without Cherenkov (N27).  Window as written: [5.56e-16, 5.45e-14] 1; verdict OK.

| Bound | Side | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A4p.L1 | lower | v_g >= v_pack_lo: delta >= delta(v_pack_lo) | 5.56e-16 | U | C187 (visible, dodgeable but not frozen) | sheet 1.2 pulse kinematics | v_pack_lo |
| A4p.U1 | upper | v_g = c sqrt(delta (2 - delta)) <= v_pack_hi: delta <= delta(v_pack_hi) (a larger delta is faster) | 5.45e-14 | U | C187 (tens of m/s), N27 | sheet 1.2 pulse kinematics (n = 1 in air) | v_pack_hi |

### A5  f_max (Hz), bandwidth of the low-pass on sources

Sheet row: A5: coil and gem-cavity bands pass, brain 0.5-100 Hz / sunlit rock's fast incoherent heat filtered.  Window as written: [100, 5.73e+12] Hz; verdict OK.

| Bound | Side | Inequality | Value (Hz) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A5.L1 | lower | f_max >= f_brain_max = 100 Hz | 100 | SRC | Q2.4, B3: the brain's 0.5-100 Hz patterns couple | sheet A5 row, B3, Q2.4 | f_brain_max |
| A5.L2 | lower | f_max >= the highest casting band | OPEN | OPEN | MS4: engraved-coil and gem-cavity bands pass | sheet A5 row | - |
| A5.U1 | upper | f_max <= k_B T_cold / h, below the thermal-motion band of the coldest environment that must stay inert | 5.73e+12 | U | C166, N20, A2: sunlit rock's fast incoherent heat is filtered | Planck relation (CODATA); D4's 'about 1e13 Hz'; T_cold (u) | T_cold_env |

### A6  W_th (flux quanta of a doorway ring)

Sheet row: A6: a human-built flux-threaded ring opens a pair (C175, C176) / lightning, magma, crust, sun's core open nothing (C177, G4, N26).  Window as written: [9.12e+09, 1.34e+13] 1; verdict OK.

| Bound | Side | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A6.L1 | lower | W_th > W_bolt = eps_x B_bolt pi R^2 / Phi_0M, B_bolt = mu0 I/(2 pi R), eps_x = k_x g_M, Phi_0M = h/(2 g_M e) | 9.12e+09 | U | G4, C146, C177: a bolt next to a ring must not open it | sheet 1.3 T3/T7, A6; Biot-Savart; flux quantum (CODATA) | g_M_ref, k_x_max, R_ring, I_bolt |
| A6.L2 | lower | (W Phi_0M)^2 / (2 L_ring) >= n_kT k_B T: W_th >= sqrt(2 L n_kT k_B T) / Phi_0M | 173 | U | sheet T7 and OQ19: E_ring >= n_kT k_B T | sheet A6 row (ASSUMED definition, OQ19); ring inductance (Landau and Lifshitz) | g_M_ref, R_ring, a_wire, n_kT, T_room |
| A6.L3 | lower | W_th must exceed the flux count of any ordinary loop in those environments, or a test of organisation (a condensate ring, T < T_pair) must be part of the gate | OPEN | OPEN | C177, G4: lava, deep crust and the sun's core open nothing; 'the gate is organisation, not raw energy' | sheet A6 row and T7; D5 | - |
| A6.U1 | upper | W_th <= W_human = sqrt(2 L_ring E_src) / Phi_0M with E_src = 1 kJ (the smallest usable store, all of it put into ring flux: an upper limit on what a human can do) | 1.34e+13 | U | C175, C176: a human-built ring opens a pair | sheet A6, A2; ring energy Phi^2/(2L) | g_M_ref, R_ring, a_wire, E_spark_min |

A6 window against g_M (reference g_M = 1 above), bolt flux in quanta and human-ring flux in quanta:

| g_M | W_bolt (lower edge) | W_human (upper edge) | ratio |
| --- | --- | --- | --- |
| 0.1 | 9.12e+07 | 1.34e+12 | 1.475e+04 |
| 1.0 | 9.12e+09 | 1.34e+13 | 1475 |
| 10.0 | 9.12e+11 | 1.34e+14 | 147.5 |

### A7  k_x (eps_x = k_x g_M)

Sheet row: A7: lightning raises local field, compass twitches near strong casting / ordinary wiring does not cast, speed leak below 1e-3.  Window as written: [1.13e-06, 0.01] 1; verdict OK.

| Bound | Side | Inequality | Value (1) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A7.L1 | lower | eps_x B_M >= B_ext_max tan(theta): k_x >= B_ext_max tan(theta) / (g_M B_M), B_M = sqrt(2 mu0 E_cast / V), E_cast = 100 kJ (the top of the spark range) | 1.13e-06 | U | C30: a compass twitches near strong casting | sheet T3, B7; reply 11 spark range; field energy density B^2/(2 mu0) | B_ext_max, theta_compass, E_spark_max, V_cast, g_M_ref |
| A7.U1 | upper | k_x <= k_x_max | 0.01 | SRC | R6: kinetic mixing compulsory at about 1e-2 x g_M for charged carriers | library note R6 (docs/magic-science.md 2026-11-27); sheet A7 row | k_x_max |
| A7.U2 | upper | k_x^2 g_M^4 / (16 pi^2) <= leak_max: k_x <= 4 pi sqrt(leak_max) / g_M^2 | 0.3974 | ASM | C189: speed split below 1e-3 | case C189; sheet A7 row | leak_max, g_M_ref |
| A7.U3 | upper | magic field made by a household wire (eps_x B_wire) stays below the hiss floor of a sensor | OPEN | OPEN | A2: ordinary wiring does not cast | A2; C109 | - |

### A8  g_chi (J s), g_Q (J/m^3)

Sheet row: A8: a lodestone couples, a plain bar does not (C161) / a sleeping bear a faint background (C174).  Window as written: [none, none] J s; verdict UNBOUNDED.

| Bound | Side | Inequality | Value (J s) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A8.L1 | lower | g_chi tau_w h_s of a living body >= the hiss floor, h_s = P_s Gamma_e | OPEN | OPEN | C161, C166 (a meditating person couples) | sheet T6 | - |
| A8.U1 | upper | g_chi tau_w h_s of a sleeping animal << a working | OPEN | OPEN | C174, D4 note 3 (sleeping bear a faint background) | sheet T6 | - |

### A9  K p (J), chiral stiffness times pitch

Sheet row: A9: retention over 40-43 kT for decades (C151); knots cm to m / a lamp leaves no scar (C152).  Window as written: [none, none] J; verdict UNBOUNDED.

| Bound | Side | Inequality | Value (J) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A9.L1 | lower | retention barrier = c_ret K p >= 40-43 k_B T: K p >= 40 k_B T / c_ret, with c_ret from M-Lab 3a (C1, C2) | OPEN | OPEN | C151 (retention), C2 | sheet A9 row, section 4 Bucket C | - |
| A9.L2 | lower | the lamp's pulse energy stays below the nucleation threshold C4 K q0^2 times the pulse volume | OPEN | OPEN | C152 (a lamp leaves no scar), C4 | sheet A9 row, Bucket C4 | - |
| A9.U1 | upper | no case in the sheet bounds K p from above; 'knots cm to m' bounds the pitch p, and a scar-free lamp (A9.L2) is also a lower edge | OPEN | OPEN | sheet A9 row (knots cm to m) | sheet A9 row | - |

Sensitivity for A9.L1 (a table, not a bound):

| barrier over K p (Bucket C1/C2) | K p for 40 kT at 300 K | K p for 43 kT |
| --- | --- | --- |
| 0.1 | 1.66e-18 J | 1.78e-18 J |
| 1 | 1.66e-19 J | 1.78e-19 J |
| 10 | 1.66e-20 J | 1.78e-20 J |

### A10T  T_pair (K), condensate pairing temperature

Sheet row: A10: dead zones form where wanted / ordinary rooms and ocean inert (A2, C46).  Window as written: [none, 275] K; verdict ONE-SIDED.

| Bound | Side | Inequality | Value (K) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A10T.L1 | lower | T_pair >= the temperature a builder can hold a region at, or the condensate is formed by density and twist (a(T, rho, tau_w)) and not by cold | OPEN | OPEN | R0 T10: dead zones form where wanted | sheet T2 | - |
| A10T.U1 | upper | T_pair < T_cold_env (no condensate in the coldest ordinary environment) | 275 | U | A2, C46: ordinary rooms and ocean stay inert | sheet A10 row (T_cold_env (u)) | T_cold_env |

### A10L  lambda_L (m), London screening length

Sheet row: A10: borders sharp at 5 cm (R0 T10).  Window as written: [none, 0.05] m; verdict ONE-SIDED.

| Bound | Side | Inequality | Value (m) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A10L.L1 | lower | lambda_L >= a resolved fraction of dx | OPEN | OPEN | R0 T10, sheet 1.2: the quasi-static solve resolves the screening | sheet 1.2 | - |
| A10L.U1 | upper | lambda_L <= dx (the border sits within one cell) | 0.05 | SRC | R0 T10: borders sharp at 5 cm | sheet A10 row, Grid | dx |

### A11  tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n

Sheet row: A11: slower than dt per implicit step allowed / not faster than the M5 cadence needs (1 s).  Window as written: [1, none] s; verdict ONE-SIDED.

| Bound | Side | Inequality | Value (s) | Status | Case or rule | Source | Inputs read |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A11.L0 | lower | tau_relax >= dt | 0.025 | SRC | sheet A11 row ('relaxation not faster than the grid resolves') | sheet A11 row | dt |
| A11.L1 | lower | tau_relax >= 40 dt = 1 s (a faster relaxation is not resolved by the slow sector) | 1 | SRC | sheet 1.2 and 5.1: the slow sector steps once per M5 cadence | sheet A11 row, 5.1 | tau_m5 |
| A11.U1 | upper | tau_relax <= the settling time a case demands | OPEN | OPEN | any case that needs a fast border to settle | sheet A11 row ('unless a case demands it') | - |

## 4. Checks on the sheet's own arithmetic

| Check | Result | Source |
| --- | --- | --- |
| 1 MJ warms a 70 kg body | 4.08 K (sheet says about 4 K) | Q6; c = 3.5 kJ/kg/K (u) |
| field delivered before the 1.2 MJ heat cap at eta = 0.6 | 1.80 MJ (design note says 1.8 MJ) | docs/magic-design.md 2.5 |
| eta ceiling so a body alone is not a 0.9 GJ fireball | 0.99867 | C26; A3.U1 |
| M5 cadence | 1.000 s | sheet 5.1 |
| explicit wave limit on the grid | 1.155 m/s (sheet: 1.155) | N6 |
| index ceiling n < c / v_max (v_max = 1e4 m/s (u)) | 3e+04 (sheet: 3e4) | N27, sheet 1.2 |
| flux quantum h/2e | 2.0678e-15 Wb | CODATA |

Not solved here: the column-consistency check e_1 rho (s' + s) <= B_c m_1 n_c for every material (sheet section 4).  It needs the matrec magic columns, which do not exist yet (slice M4).

## 5. Open questions for the owner (bounds that cannot be written without a decision)

- W1: the granite-below-hiss test does not bound alpha_M (it bounds f/sqrt(N), a material number). What does bound alpha_M from above besides the C189 speed leak?  (bounds: A1.U2)
- W2: what energy (or gain) counts as a runaway for a bolt?  No decision gives the number.  (bounds: A1.U3)
- W3: the brain's field power as a function of alpha_M needs the casting band (OQ5) and the source normalisation p_ref (OQ15).  Neither is decided.  Also W13: alpha_M and eta_b (A3) both claim to set how strongly a body drives the field; the sheet gives no relation between them.  (bounds: A1.L1)
- W4: how long is a burst?  The 30 kJ figure is energy; the peak power only holds 'for seconds'.  Below about 12 s even eta = 1 at 2.5 kW cannot deliver 30 kJ.  (bounds: A3.L1)
- W5a: 'light-like' has no number.  W5b: the casting band is not fixed (OQ5), so x has no absolute scale.  (bounds: A4.U1)
- W5c: the frequency of a 'very low-frequency ward hum' is not given.  (bounds: A4.L1)
- W5b: the casting band is not fixed by any decision (OQ5).  (bounds: A5.L2)
- W6: the sheet's gate (W >= W_th and E_ring >= n_kT k_B T) has no organisation test.  See F4: any environment with B x area beyond a few hundred tesla times 0.03 m^2 passes the flux test.  (bounds: A6.L3)
- W1b: no sensor noise floor or 'casting' threshold is defined, so the bound cannot be written.  (bounds: A7.U3)
- W8: tau_w (the chiral twist of the ambient order), the normalisation of S_ij and the source normalisation p_ref are not decided (OQ9, OQ15).  Note: the lodestone case enters through the weak link T3 as bound currents (OQ8), not through g_chi.  (bounds: A8.L1)
- W8: same missing inputs as A8.L1.  (bounds: A8.U1)
- W9: c_ret (the retention barrier over K p) is a Bucket C ratio that M-Lab 3a has not yet exported.  The formula is written; the number waits for the lab.  (bounds: A9.L1)
- W9: waits for C4 from M-Lab 3a, and for the lamp's pulse energy and volume.  (bounds: A9.L2)
- W9b: a bound from above on K p needs a case (for example a stiffness at which a spell cannot flex space, C152 reversed); none is carded.  (bounds: A9.U1)
- W10: the sheet does not say by what means a dead zone is formed, so the lower edge of T_pair cannot be written.  (bounds: A10T.L1)
- W10b: no decision says how many cells per screening length the solve needs.  (bounds: A10L.L1)
- W11: no case gives a settling time for borders, tangles or conduction.  (bounds: A11.U1)
- W7: should writing from B_ext be allowed to give s_* above 1, and without limit near T_c (F1)?  Options: clamp s_* <= 1 for passive writing (over-charge only by active driving), floor B_c(T), or keep and accept that cooling lava cracks.  (bounds: F1)
- W12: must a 100 kJ spark come from a gem of at most 0.1 kg, and how much ore may one deposit hold?  The gem and ore sizes are the sheet's ASSUMED numbers (F7).  (bounds: A2e, A2r)
- W13: how do alpha_M (A1) and eta_b (A3) divide the job of coupling a body to the field (F8)?  (bounds: A1, A3)
- W5d: A4 default-air x and A5 f_max both wait for the casting band (OQ5).  (bounds: A4, A5)

## 6. Inputs and their sources

| Input | Value | Unit | Status | Source |
| --- | --- | --- | --- | --- |
| dx | 0.05 | m | SRC | level1 sheet, Grid |
| dt | 0.025 | s | SRC | level1 sheet, Grid |
| m5_ticks | 40 | ticks | SRC | level1 sheet 5.1 (slow cadence 40 ticks) |
| E_spark_min | 1000 | J | SRC | reply 11 section 2 ('spark costs kJ-100 kJ'); sheet A2 row |
| E_spark_max | 1e+05 | J | SRC | reply 11 section 2; sheet A2 row |
| m_gem | 0.1 | kg | ASM | sheet A2 row: 'held gem of at most 0.1 kg (ASSUMED size)' |
| M_ore | 1000 | kg | ASM | sheet A2 row: 'ASSUMED 1e3 kg of ore' |
| E_G4_bolt | 1e+09 | J | SRC | reply 11 section 2 ('1 GJ lightning bolt'); sheet 4 G4 list; used as the energy a store may release |
| M_lava_mag | 5e+07 | kg | U | one small flow: 1e6 m3 x 2.7e3 kg/m3 x 2% magnetite (u); order of magnitude only |
| B_ext_min | 2.5e-05 | T | SRC | sheet B7 (Q1.2): 25-65 microtesla analogue |
| B_ext_max | 6.5e-05 | T | SRC | sheet B7 (Q1.2) |
| Bc_over_Bext_min | 1 | 1 | U | assumes the softest writable ore has B_c equal to the weakest planetary field (a lodestone with a larger B_c is not charged there) |
| G6_factor | 2 | 1 | SRC | G6: a phenomenon must hold over a factor of 2-10 in its parameters (docs/magic-science.md G6) |
| Bc0_magnetite | 0.01 | T | U | magnetite coercivity order 10 mT (u) |
| Tc_magnetite | 858 | K | SRC | sheet B5: Curie 858 K magnetite |
| t_ignite | 10 | s | U | 'within seconds' read as at most 10 s |
| k_rho_c_wood | 1.2e+05 | W2 s/(m4 K2) | U | wood k 0.14 W/m/K x rho 500 kg/m3 x c 1.7 kJ/kg/K (u), thermally thick slab |
| dT_ignite | 330 | K | U | piloted ignition about 350 C from 20 C (u) |
| A_contact | 0.0001 | m2 | U | 1 cm2 contact patch (u) |
| f_transfer | 0.5 | 1 | U | share of the gem's heat that enters the wood face (u) |
| E_burst | 3e+04 | J | SRC | Q12 in docs/magic-design.md: thrown-rock scale, about 30 kJ burst |
| P_peak_max | 2500 | W | U | sheet B2: 1-2.5 kW peak for seconds (u) |
| P_peak_min | 1000 | W | U | sheet B2 |
| Q_body_max | 1.2e+06 | J | U | docs/magic-design.md 2.5: about 1.2 MJ of waste before organ damage (5 K x 245 kJ/K, c 3.5 kJ/kg/K (u)); Q6: 1 MJ warms 70 kg about 4 K |
| E_fireball | 9e+08 | J | SRC | case C26: 0.9 GJ effect; docs/magic-design.md Q14 |
| m_body | 70 | kg | SRC | Q6 (70 kg body) |
| c_body | 3500 | J/(kg K) | U | docs/magic-design.md 2.5, (u) |
| k_x_max | 0.01 | 1 | SRC | library note R6 (docs/magic-science.md, 2026-11-27): compulsory about 1e-2 x g_M when carriers are electrically charged |
| leak_max | 0.001 | 1 | SRC | case C189 (speed split below about 1e-3); sheet A7 upper bound |
| g_M_ref | 1 | 1 | ASM | reference point g_M = 1 (alpha_M = alpha_EM); the sheet gives no value for A1, so a scan is reported |
| d_grain_lo | 0.001 | m | U | granite grain 1-5 mm (u) |
| d_grain_hi | 0.005 | m | U | granite grain 1-5 mm (u) |
| theta_compass | 0.008727 | rad | U | a visible compass twitch of 0.5 degree (u) |
| V_cast | 1 | m3 | U | volume over which a strong casting's field energy sits (u) |
| v_pack_lo | 10 | m/s | U | case C187 'tens of m/s' read as 10-99 m/s |
| v_pack_hi | 99 | m/s | U | case C187 'tens of m/s' read as 10-99 m/s |
| f_brain_max | 100 | Hz | SRC | sheet A5 row and Q2.4: brain 0.5-100 Hz |
| T_cold_env | 275 | K | U | deep ocean crust and water about 2 C (u) |
| R_ring | 0.1 | m | U | a hand-built ring of 10 cm radius (u) |
| a_wire | 0.005 | m | U | wire radius 5 mm (u) |
| I_bolt | 3e+04 | A | U | sheet 4: lightning tens of kA (u) |
| n_kT | 40 | 1 | U | by analogy with B5 (E_b0/kT about 40 for ten years); the sheet gives no n_kT (OQ19) |
| T_room | 300 | K | SRC | B6 uses 300 K |
| n_ret_lo | 40 | kT | SRC | case C151, sheet A9 row: retention over 40-43 kT |
| n_ret_hi | 43 | kT | SRC | case C151, sheet A9 row |
| tau_m5 | 1 | s | SRC | sheet 5.1: 40 ticks of 25 ms = 1 s |

Constants: h, k_B, e, c exact (SI 2019); mu0 and alpha_EM CODATA 2018.  The geometry and material numbers marked U are the list a library card should replace first; the bounds that read them are marked U in section 3.

## 7. Run

`python lab/magicL/l1_windows.py` under the lab lock and the memory cap; pure Python, no random numbers, so the report is the same on every run.
