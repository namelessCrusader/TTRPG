> **DRAFT v1.1. Failed its sceptic check on 2026-12-02.** It has three high problems: the doorway anchors' kinetic energy |J|^2/2M is unbooked; charge is not conserved between the condensate and the carriers; and the store law IR5 uses |B_par| with an unbounded target, which empties the e_1 window (lab/results/magicL/M1/report.md, F1). Do not build from this version. Fix round 2 replaces it.

# Magic Level 1 target sheet, v1.1 (2026-12-02, fix round 1)

**Status.** Under CONST2 (the constitution change in `docs/magic-science.md`, `references/mark_1_reply_11.md`) Level 1 is the constitution. This sheet is the one authority for what `src/voxel` must step. An engine failure is fixed here (in E, in M, or in a coupling), never by an act or trope patch in `src/voxel`. Reply 11 asked for 2-4 pages; this sheet is longer because it carries the tables. It is the list the engine is built from, not prose to read through.

**Marks.** (u) = unverified, needs a source. ASSUMED = I filled a gap no decision covers; every ASSUMED item is repeated in section 6 for the owner. Cites: D = engine/magic decisions, Q = question answers, C = case bank, G = guardrails, T = R0 targets. N1-N35 = the 35 nogoods of `docs/magic-records.yaml` in file order (N1 scalar field, N2 classical E medium, N3 charge-1 condensate, N4 chameleon screening, N5 radiated push, N6 explicit field update, N7 returned catalyst, N8 raw synchrony, N9 emergent light, N10 vortex-charge duality, N11 V2, N12 belief, N13 creation of mass, N14 exact copy, N15 planted beliefs, N16 forecasts, N17 bits as energy, N18 Alice threads, N19 constant-coefficient affinity coupling, N20 raw entropy, N21 exact C_M with the weak link, N22 enzyme field at range, N23 full graphity, N24 ring lowering link cost, N25 stretched-link pocket, N26 energy-density surgery gate, N27 flat huge index, N28 vacuum speed below fast electrons, N29 independent wave speeds, N30 climate preset, N31 sign-free Monte Carlo, N32 forces from the old field, N33 hiss in every voxel, N34 and N35 the two doorway velocity maps). Identifiers: dissipation rows are IR1-IR10, slices are M1-M7, open questions are OQ1-OQ21 (section 6), energy terms are T1-T8 (section 1.3; not the R0 targets, which are written "R0 T10" etc.).

**Grid.** dx = 0.05 m, dt = 0.025 s, dx/dt = 2 m/s. An explicit wave update is stable only below dx/(sqrt(3) dt) = 1.155 m/s (N6). This number drives the classification in 1.2 (G7).

**Units of the magic field (ASSUMED, OQ1).** The sheet is written in SI-analogue units: potentials in V_M and V_M s/m, E_M in V_M/m, B_M in T_M, with eps_M0 = eps0 and mu_M0 = 1/(eps_M0 c^2) numerically. Magic charge q_M = sqrt(alpha_M/alpha_EM) e, where alpha_M is dial A1. So alpha_M enters every coupling through q_M (T1 sources, T4 covariant derivative, T2 through omega_0) and appears nowhere else. The hiss damping is written Gamma_M (not alpha_M).

---

## 1. The fields, their equations and the energy

### 1.1 State variables, by sector (GENERIC form; D1, D2, D4, D6, D12)

Every variable evolves as dx/dt = L dE/dx + M dS/dx, with L antisymmetric (waves, phase, advection, glide), M symmetric positive semidefinite (every irreversible term, 1.4), and the degeneracy conditions L dS/dx = 0 and M dE/dx = 0, so dE/dt = 0 and dS/dt >= 0 per tick (A3, T12, G1). The cell heat pool (`w.E`) is a state variable of the same system; magic adds fields and ledger lines, never a second heat store.

| Sector | State variables | Lives as |
|---|---|---|
| Gauge near field (D1a, D6) | potentials phi_M, A_M, solved each tick from sources: net carrier charge rho_M, bound polarisation, aligned moment m_M, conduction and supercurrent j_M, prescribed regional field B_ext; media columns n(x), omega_0(x) | quasi-static solve on active bricks; only the last potentials are kept (PCG start) |
| Gauge pulses (D6, Q4.2) | ray packets: x, k_hat, omega, handedness h, energy J, width, phase, owner | rays (G7) |
| Weak link (Q5.1, D4.1) | no new field: ordinary currents enter as j_M = eps_x j_EM, with the reverse force on those currents | source and force terms (OQ3) |
| Condensate (D2, T10) | psi(x) complex, charge 2 (amplitude per cell; phase through the gauge potential); flux tubes as sub-grid filaments with integer winding | slow sparse grid field, implicit TDGL |
| Chiral order (D1b, D12) | traceless nematic tensor Q_ij(x) (5 floats; director n and twist tau_w = n.curl n derived where the order S > 0; ASSUMED, OQ9), knot objects (position, size, Hopf index H, hand), arrested-tangle density rho_t, scar energy density s_def (J/m^3) | slow sparse fields plus an object list, M5 cadence |
| Carriers and stores (Q1.1, Q2.2, Q4.1) | alignment s(x) >= 0 along the material axis, in units where s = 1 is full alignment (saturated moment); s > 1 is overcharge (strained store); sign of s = orientation | float32 sparse, zero default |
| Bodies (Q2.1, Q2.5, D4.7) | per person: carrier fraction c_b, neural-geometry alignment g_b, structured coherence sigma in [0,1] (trainable); existing `stores_J` | person record plus three floats |
| Doorways (D5, D13, D13b) | per pair: cells, faces, z, v, R, anchors, fixed throat length, ring winding W, trapped flux Phi_t(t), account E_pair (J), pocket volume if any | adjacency map, section 2 |

**Zero-magic reduction (A8, R0 T11, gate 1).** With every coupling, s, psi, Q_ij, rho_t, s_def, c_b g_b sigma, rho_M and every pulse equal to zero, no magic term is evaluated and the goldens are bit for bit unchanged.

### 1.2 Slow field, solve or ray (G7, N6)

| Term | Class | Why |
|---|---|---|
| Potentials of rho_M, m_M, j_M with the media terms | Q: quasi-static elliptic solve once per magic substep, only on source bricks: -div(eps_r grad phi) + (omega_0^2/c^2) phi = rho_M/eps_M0, and the vector analogue for A_M | c is 2.6e8 times the explicit grid limit (N6); below the cutoff the field cannot propagate (range c/omega_0; D6 note 2, C188) |
| Pulses above cutoff | R: ray-marched; one tick covers the whole path if v_g dt exceeds it | N6, D6, C183, C185 |
| psi, tube filaments | S: backward-Euler TDGL (relaxation, not a wave; explicit stiffness limit at dx = 0.05 m is far below 1 m/s) | reply 10 (Fick lesson) |
| Q_ij, tau_w, tangles, scars, knots | S, O | slow, sparse; thermally activated events |
| Alignment s: writing, leak, erasure | S: exact exponential per tick | Arrhenius, 1.4 IR5 |
| Body source, fuel draw | per tick | Q2.1, D4.7 |
| Hiss and grain noise | lazy: sampled only where a sensor or mind reads, or along a pulse | N33; exact in distribution because noise and damping are paired where the field is active |
| Doorway crossing | event in the substep | D5, D13b |

**Pulse kinematics (D6, Q4.2).** Dispersion n^2 omega^2 = omega_0^2 + c^2 k^2, n = magic_n, omega_0^2 = omega_c^2 (free carriers, column `magic_w0`) + omega_s^2 (condensate, 4 q_M^2 |psi|^2/(eps_M0 m*)). In air n = 1, giving D6's omega^2 = omega_0^2 + c^2 k^2 exactly. Group speed v_g = c sqrt(1 - omega_0^2/(n^2 omega^2))/n; phase speed v_ph = c/sqrt(n^2 - omega_0^2/omega^2) >= c/n. Slow pulses come from the cutoff, never from a flat huge index (N27). Cherenkov: matter must never outrun c/n, so magic_n is bounded above by c/n > v_max of any body or ejecta (N27, N28; the window solver takes v_max = 1e4 m/s (u), n < 3e4). Momentum per energy p/J = k/omega = 1/v_ph. A push held at 50 kg needs 490 N, and radiated at light speed that is 147 GW; Q5.5 and N5 say "about 5 GW" (OQ16). Packets with omega <= omega_0 are evanescent and handed to the near-field solve. Reflection and transmission follow Fresnel with complex index n + i kappa, kappa = alpha c/(2 omega_ref); handedness rotates by `magic_rot` (C162, C163).

**ASSUMED (OQ4).** D6 says only that there is "a cutoff". The omega_c^2 |A|^2 mass term is written as the London term of the free-carrier fluid (it is tied to the carrier medium's rest frame, so it fixes the gauge there, as a superconductor does); it is not claimed to be a gauge-invariant Proca field in vacuum. Air's omega_0 is dial A4.

**Pulse launch (ASSUMED, OQ5).** An emitter (engraved coil, gem cavity, MS4) with oscillating moment p at omega_e radiates only if omega_e > omega_0: P_rad = k omega_e^3 |p|^2/(12 pi eps_M0 c^2), k = sqrt(n^2 omega_e^2 - omega_0^2)/c (the vacuum dipole formula with the in-medium k; zero below cutoff, all near field). The radiated joules are the back-reaction IR7 on the emitter's source (fuel, store, or body), launched as a packet of J = P_rad dt with the dipole pattern. The band of pulses is not fixed by any decision (OQ5).

### 1.3 The energy functional E (G1; every term)

E is added to the engine's total as one ledger line `magic_E`. Eight stored-energy terms; the lens, the bandwidth and the hiss are not terms.

**T1. Gauge field (D1a, D6).** E_G = integral of [ (1/2) eps_M0 eps_r |E_M|^2 + |B_M|^2/(2 mu_M0) + (1/2) eps_M0 omega_c^2 (|A_M|^2 + phi_M^2/c^2) ] dV + sum over pulses of J_p, with eps_r = magic_n^2. Units check: eps_M0 E^2 is J/m^3, and omega_c A is a field (V_M/m), so the mass term is J/m^3. Pulses and near field never double count: a packet that falls below the cutoff hands its J_p to the near-field solve and leaves the sum.

**Second-order lens (D4, C167), not a term.** It is the dependence of eps_r on matter in T1: force on matter -(1/2) eps_M0 |E_M|^2 grad eps_r.

**T2. Condensate (D2, T10).** E_C = integral of [ a(T, rho, tau_w) |psi|^2 + (b/2)|psi|^4 + (hbar^2/2m*) |(grad - i 2 q_M A_M/hbar) psi|^2 ] dV. The gauge-covariant term contains the Meissner mass term (so the supercurrent j_s = -dE_C/dA_M and the screening length lambda_L, omega_s above, are in the near-field solve as sources and mass; this is what makes dead-zone borders sharp, R0 T10). a(T, rho, tau_w) is a table (REVIEW 1 Q7); its density dependence is the field-wall case N4 allows. Charge 2, so Alice threads are excluded (N18); flux quantum Phi_0 = h/(2 q_M). Not the superfluid-duality picture of N10: psi is the carriers' pair field. rho_M is the conserved carrier charge: d rho_M/dt + div(rho_M v_matter + j_n + j_s) = 0 (R0 T1; carriers move with their material and are never created, N13, N14; IR2 gives the conduction j_n).

**T3. Weak link (Q5.1, D4.1, N21).** E_mix = eps_x eps_M0 integral of (E_EM . E_M + c^2 B_EM . B_M) dV. Allowed because exact C_M would forbid it (N21). Dial A7: eps_x = k_x g_M, k_x between 0 (forbidden when no particle carries both charges) and about 1e-2 (compulsory when the carriers are electrically charged; library note R6, 2026-11-27); the speed leak eps_x^2 g_M^2/(16 pi^2) near 1e-7 (D6 CORRECTION) is a consequence, bounded by C189 (the solver takes k_x, not a second free dial). Magnets enter here at first order as bound currents of their magnetisation (D4 note 5, C161; OQ8).

**T4. Chiral sector (D1b, D12).** E_K = integral of (K/2)[ (div n)^2 + (n.curl n + q0)^2 + (n x curl n)^2 ] dV + integral of s_def dV + sum over knots of E_knot(H, size, hand). q0 = 2 pi/p; the chiral term defeats Derrick's theorem (D1). The crystal sector is deferred (D12).

**T5. Stores (Q1.1, Q2.2, Q4.1; the library refinement of 2026-11-24).** E_S = integral of e_1 rho s^2 dV (J/m^3), with e_1 the energy per kg at s = 1 (column `magic_e1_Jkg`). The moment that sources the field saturates, m_M = n_c m_1 min(s, 1) (ASSUMED, OQ6); above s = 1 the store is strain energy of the overdriven lattice. The cracking cap e_cap (column `magic_cap_Jkg`) is a second number with e_cap >= e_1: cracking is reached at s_crack = sqrt(e_cap/e_1) > 1 (IR6). Writing, leak and the three erasure routes are one law (IR5).

**T6. Spin-and-shape (D4.2, D4 notes 1-6).** E_ss = - integral of [ g_chi tau_w h_s + g_Q Q_ij S_ij ] dV. h_s = P_s . Gamma_e is the spin helicity (pseudoscalar): P_s = `magic_ciss` (dimensionless polarisation) along the electron number flux Gamma_e (1/(m^2 s)), so h_s has units 1/(m^2 s) and g_chi has units J s; Barnett polarisation of rotation enters through T3 with magnets (OQ8). Living tissue's Gamma_e is its metabolic electron flux, which falls with the body's metabolic power (zero at death, C164, C172, C173); there is no living flag. S_ij = A_ij + k_sigma sigma^dev_ij is the dimensionless traceless matter tensor, A_ij = f(a_i a_j - delta_ij/3) (f = `magic_fabric` once, not twice), sigma^dev in Pa, k_sigma in 1/Pa, g_Q in J/m^3. Never uniform pressure or density (D4.2, A2).

**Bandwidth (D4), not a term.** A low-pass of width f_max on the sources of T1 and T6: incoherent sub-nanometre jiggling (about 1e13 Hz) averages out, slow centimetre-to-metre patterns couple fully (C166). Dial A5.

**Hiss and grain leftover (D4, C46, C168), not a term.** Grain leftover is explicit: a voxel of N = (dx/d_g)^3 grains has net fabric f/sqrt(N). Hiss is Langevin noise of spectral density 4 k_B T Gamma_M, Gamma_M the dissipative conductance of IR1 and IR2, sampled lazily (N33).

**T7. Doorways (D5, D13, D13b, C143-C144, C175-C182, C197).** E_D = E_surg (booked at opening) + K_rim L_rim + Peierls potential of the mouths + (1/2) m v^2 of the mouths + ring trapped-flux energy + pocket strain energy + the pair account E_pair. E_pair is the energy the crossings pay: a traveller going from A to B changes its height energy by m g (z_B - z_A) (and a fluid parcel's by the ghost-cell head in section 2); that amount is debited from E_pair, and credited when negative. A round trip A -> B -> A returns E_pair exactly (gate 3, N34). E_pair above the ring's capacity E_max (B9, u) is lost as heat at the mouth (IR9) so a waterfall through a doorway yields no free power (C143, C180); a debit that would take E_pair below zero is refused (the crossing does not happen). ASSUMED (OQ10): D5 and D13b give no payer for the height toll; this is the smallest closed rule.

**T8. Fuel store (D4.7, Q2.1).** The existing bodyheat books (`E_sum + shed + pool_J + stores_J + work_out = const`) join `magic_E` unchanged; magic only draws power from them (P2).

**Ledger lines added:** `magic_E` (all terms above), `magic_split_residual` (Verlet, N32), `magic_ext_in` (work taken from the prescribed regional field; below), `anchor_work` (section 2, P3). Nothing else.

**Regional field B_ext (Q1.2, B7, ASSUMED, OQ7).** The planetary field is prescribed, not stepped: B_ext(x) of 25-65 microtesla analogue (units OQ1), added to B_M in the near-field solve. Work it does on stores (writing, IR5) is booked to `magic_ext_in` (the planet's dynamo is the reservoir, 0.1-5 TW, Q1.2). Regional depletion (C11, C28) belongs to the later regional layer and is not in v1.

### 1.4 The dissipation operator M

Every irreversible term is a positive coefficient times the square of a force; the joules lost by the field-side variable go into the cell heat pool in the same transaction through P1. That is M dE/dx = 0: total E untouched, dS = Q/T_cell >= 0, Q >= 0 for every row. A row whose Q can be negative is a bug in this sheet. A cross-block between two rows (IR7 field and body) must keep its 2x2 coefficient matrix positive semidefinite: L_fb^2 <= L_ff L_bb.

| Id | Term | Rate | Heat to | Cases |
|---|---|---|---|---|
| IR1 | Pulse absorption | dJ = J (1 - exp(-alpha ds)), alpha = `magic_abs` | path cells | C101, C153 |
| IR2 | Condensate relaxation; normal conduction | d psi/dt = -Gamma_psi dE/d psi*; j_n = sigma_n E_M | cell | D2, R0 T10 |
| IR3 | Director relaxation, tangle annihilation, knot unwinding | dQ/dt = -(1/gamma_1) dE/dQ | cell | D12, C151, C152 |
| IR4 | Tangle annealing, avalanche | rate exp(-E_a/kT); burst f_burst of s_def when rho_t passes its cap | cell + impulse (P3, zero net momentum) | C150, C151, C192 |
| IR5 | Store: write, leak, erasure (one law) | below | cell, hysteresis loss | Q1.1, Q2.2, library 2026-11-24 |
| IR6 | Cracking | when u_s/rho > e_cap the cell's whole store E_rel is released: fraction f_k as radial kinetic energy of fragments (zero net momentum, P3), the rest as heat; f_k ASSUMED, ratio C | cell + impulse | Q4.1 (cracking), D4 column list, slice M1 |
| IR7 | Back-reaction of driven structures | P_back = R_rad |I|^2 (radiation resistance, section 1.2) and Lenz | body pool and field | C169, D4.7, N19 |
| IR8 | Catalyst wear | each turnover xi of a driven row costs the pattern epsilon_w per mole, epsilon_w >= N_A k_B T ln 2 per bit of pattern correlation spent (B6, (u) bits per turnover); taken from the driving store or engraving (T5) and booked as heat | cell | A6, N7 |
| IR9 | Mouth glide drag; flux creep; E_pair overflow | drag only when a wide rim starts, stops or turns; Phi_t(t) = Phi_t0 [1 - (k_B T/U_0) ln(1 + t/t_0)], so d Phi_t/dt = -(k_B T/U_0) Phi_t/(t + t_0) (Anderson-Kim, U_0 and t_0 (u)) | cell at mouth | D5.2, D13, C197 |
| IR10 | Hiss, paired with IR1 and IR2 | fluctuation-dissipation | cell | R0 T8, N33 |

Removed from the first draft: pair creation and recombination (the energy-exchange portal of R0 T6 has no rate form in any decision, OQ11; v1 conserves rho_M exactly) and magic-driven reaction heat (not magic's: it is the existing reaction heat path, P4).

**IR5, the store law (one law, three erasure routes; library refinement 2026-11-24, Q1.1, Q4.3).** B_par is the component of the local near-field plus B_ext along the material axis. Coercivity B_c(T) = B_c0 (1 - T/T_c) for T < T_c, 0 above (the form is (u)). Barrier E_b(B_par, T) = E_b0 (1 - |B_par|/B_c(T))^2 for |B_par| < B_c, else 0 (Stoner-Wohlfarth type, exponent (u)). Rate Gamma = exp(-E_b/kT)/tau_0. Target s_* = B_par/B_c(T) when |B_par| >= B_c(T) (writing, or reversal if antiparallel; s_* may exceed 1), else 0. Update per tick (exact): s <- s_* + (s - s_*) exp(-Gamma dt). The three erasure routes are then: Curie (T >= T_c: B_c = 0, E_b = 0, immediate), slow thermal decay (B_par = 0: leak with tau = tau_0 exp(E_b0/kT), E_b0/kT = 40 for ten years, B5), strong field (|B_par| >= B_c antiparallel). Alternating-field erasure needs the cycle-resolved field: v1 applies the per-tick field only (OQ12). Books: writing work taken from the field's source is W = B_par m_1 n_c |ds| per volume, debited from the source (P1/P3 debit tags: store, actor, or `magic_ext_in`); stored energy changes by e_1 rho (s'^2 - s^2); heat Q = W - dU_s for a rise (Q >= 0 needs e_1 rho (s' + s) <= B_c m_1 n_c, a consistency condition on the columns the window solver checks for every material), and Q = -dU_s for a fall.

Degeneracy checks as tests: (a) with field-side states frozen M leaves E unchanged; (b) every row's Q >= 0 every tick (entropy gate); (c) a closed loop on resting granite extracts nothing (N19, N20, C170).

---

## 2. The four engine ports and the doorway adjacency

Magic reads and writes ordinary physics only through these. SI units; cells are flat int64 indices into (nx, ny, nz), z up.

**P1. Thermal deposit (R0 T6 channel HEAT; one-flow rule).** Today: `mechanisms.deposit(w, cells, joules, actor=None, heat=None, debit=None, work_out=None) -> "work_out" | "mech_in"` and `World.deposit(cells, J, actor=None)` (NaN raises there; negative joules count as none). Extension (OQ13): one keyword `store`, an id or callable that debits `magic_E`:
`deposit(w, cells, joules, actor=None, heat=None, debit=None, work_out=None, *, store=None) -> "work_out" | "mech_in" | "store"`.
With `store` set, joules debit `magic_E` and credit neither `work_out` nor `mech_in` (they come from inside total_energy, so booking `mech_in` would count them twice); `mechanisms.deposit` stays the only writer of all three books. Weights over cells stay the existing `heat` routine's. For contact ignition: `deposit_face(w, cell, face, q_Wm2, area_m2, dt, *, store) -> str` (joules = q area dt, into the per-face skin node of D8, `docs/build-map.md` E20; not yet wired, so ignition would depend on dx and slice M1 is not accepted until it lands).

**P2. Metabolic fuel draw (D4.7, Q2.1, Q6, C169, C26).** `draw_fuel(person, J_chem, dt) -> float`: returns the joules actually taken, never more than the stores hold and never more than the body's own existing physiology allows (B2); magic adds no cap of its own (Q6a, Q12). It takes grams from glycogen, glucose, fat, lean and gut at the `GE_KJ` densities; `stores_J` falls by the return value; joules not handed to the field leave as body heat in the same call (Q_body = J_chem - J_field). IR7 sets J_chem for a given field power, so heavier working draws more fuel with no rule (C169). `couple(person) -> (m_vec [J/T_M, 3], P_drive [W])` with source strength c_b g_b sigma, sigma the band-limited structured coherence (not raw amplitude, N8). Dial A3 is the efficiency eta_b (field watts per fuel watt at sigma = 1). Reply 11 lists a "body/brain power cap" dial; Q6 and Q12 say no explicit limit; I realise reply 11's dial as eta_b, so a cap is a consequence, not a rule (OQ14). The mapping m = g_M p_ref c_b g_b sigma from the cortical dipole density 0.2-1 nA m per mm^2 (Nunez; library 2026-11-23) is ASSUMED (OQ15). 1 MJ warms 70 kg about 4 K (Q6) is the body ledger's, not magic's.

**P3. Force and impulse into lattice, MPM and bonds (REVIEW 2, N32, D5, D13b).**
`push(target: "lattice" | "mpm" | "bond", ids: int64[n], F: float64[n,3] | None = None, J: float64[n,3] | None = None, *, kick: bool, debit: ("store", id) | ("actor", dict) | ("anchor", None) | ("ext", None)) -> None`.
F in N (a body force on particles or a bond end; the seam has no such port today, `collide` raises), J in N s. Every impulse into a target has an equal and opposite one into its source (ground, caster, anchor).
- *Quasi-static conservative forces* (F = -dE/dx from T1, T2, T6; for the lens): velocity Verlet. First half-kick from F_n of the last substep at the start of the tick; mechanics; field re-solved in the magic substep; second half-kick with F_(n+1). Work (F_n + F_(n+1))/2 . dx debits E inside the same substep; the O(dt^2) residual goes to `magic_split_residual`, never rescaled (N32).
- *Active pushes and blasts*: computed and applied inside the substep so debit, impulse and waste heat (P1) are one transaction.
- *Doorway crossing (D13b, frame-matched).* Traveller mass m, velocity v_in, mouth velocities v_A, v_B, relative orientation R: w = v_in - v_A, v_out = v_B + R w. The traveller gains dp = m (v_B - v_A) + m (R - I) w. Impulses delivered to the anchors: J_A = m w - (1/2) m (v_B - v_A), J_B = -m R w - (1/2) m (v_B - v_A). Momentum closes for any v and R. Energy: the traveller's kinetic change is exactly -(J_A.v_A + J_B.v_B) (checked numerically); the anchors gain J_A.v_A + J_B.v_B + |J|^2/(2M) as real bodies. When an anchor is a driven or held mouth carrier (a cart, the ground), the term J.v is the work its mover does and is booked on the new line `anchor_work`, to that mover's own books (planetary rotation as mover: OQ17). The height toll is T7's E_pair. `anchor_shear(m, w, v_A, v_B, R) -> (J_A, J_B)` then feeds `push(..., debit=("anchor", None))`. For a flow m_dot the shear per mouth is (1/2) m_dot |v_B - v_A| (36.5 kN for a tonne a second over 1,000 km east-west, D13). Other splits add X to A and -X to B, X perpendicular to (v_B - v_A); X = 0 is the default until L5 (D13b note). N34 and N35 forbid the other two maps.
- Closing a doorway across an object (D5 note 4, C178) needs no rule: the bond solver's rupture test gives the force.

**P4. Reaction rate-multiplier port (D3, REVIEW 2 M6, A6, N7, N19).**
`rate_multiplier(row_id: str, cells: int64[n]) -> float64[n]` and `bias_work(row_id: str, cells: int64[n], W_molar: float64[n]) -> None`.
f_M >= 0, dimensionless, neutral 1.0, joined to `rate x drivers x gates`. It is a function of the local resonant field amplitude E_M at the row's line (`magic_lines` of the reactants), T, and the row's transition-dipole column `magic_dip` (J per V_M/m, a reaction-row column, (u)): the field lowers the forward and the reverse barrier equally, f_M = exp(mu_t E_res/(k_B T)) applied to both directions, so dH and K are untouched (one-way-rule check, G1: with f_M arbitrary and no bias the final composition of a closed batch is unchanged; that is the A6 test). The wear of the driving pattern is IR8 per extent driven. Paid driving (D3 mechanisms 2, 3: redox bias, spin or resonant pumping) may shift the effective equilibrium only by the work supplied: ln K_eff = ln K + W_molar/(R T), with W_molar xi booked through P1 or P2 and costing what the Nernst shift of an applied voltage costs. Heat stays on the existing reaction path (kind OWN), through the matter-change gate, with one coupled local solve of field, extent and heat pool as Strang halves (chemistry/2, field and heat, chemistry/2) in the same substep. Strong fields at range ionise air before they catalyse (N22): the solver caps |E_M| at the breakdown value of the local gas (B4).

**Doorways as an adjacency (ghost-cell) map (D5, D13, REVIEW 2).** One table `door[pair]`: cells_A, cells_B, faces, z_A, z_B, v_A, v_B, R, anchors, throat_len (a few cm, fixed), pocket volume. Every transport law (gas, fluid, heat, light, magic, bodies) reads neighbours through `nbr(axis, dir, cell)`; for a rim face it returns the cell across the seam, so one port moves every conserved flux and decides nothing (T12). The height jump dz = z_B - z_A enters through the hydrostatic head and gas buoyancy of the ghost cell (fluids pay their height there), and for solid bodies and MPM through E_pair (T7). Dirty-flag propagation: a dirty box touching one mouth wakes the other mouth's box; axis-aligned windows, sleep regions and the quiet probe propagate across doorway edges. Any open doorway between rooms not in mutual equilibrium answers NOT QUIET. Wind is driven only by pressure and temperature (C190, C195); still air arrives still.

---

## 3. The MatRec magic columns

M3 puts `magic_n`, `magic_abs` on the record; M4 adds the rest and never rewrites M3's lookup. `matrec.py` rules: SI, `None` = the quantity does not exist, 0.0 = exists and is nothing, derived numbers are methods. The neutral value reproduces today's engine (A8).

| Column | Unit | Neutral | Meaning | Trace |
|---|---|---|---|---|
| `magic_n` | 1 | 1.0 | bound-response index at the reference band, eps_r = n^2; also the lens | MS2, D4 |
| `magic_abs` | 1/m | 0.0 | power attenuation at the reference band | Q2.2, IR1 |
| `magic_w0` | rad/s | 0.0 | free-carrier cutoff omega_c (a plasma frequency). Independent of `magic_n` (bound versus free response). ASSUMED column; air's value is dial A4 | D6, C187, C188 |
| `magic_lines` | tuple (f_Hz, width_Hz, strength) | () | resonant absorption lines: how a substance is selected | Q3.1, MS5 |
| `magic_fabric` | 1 | 0.0 | fabric amplitude f in [0,1]; axis from a per-voxel axis array (wood has `wood_grain`; others ASSUMED, OQ18) | D4.2 note 6, C46, C163 |
| `magic_grain_m` | m | 0.0 | grain size d_g; the leftover f/sqrt(N) is a method | D4, R0 T4, C46 |
| `magic_stress_k` | 1/Pa | 0.0 | k_sigma | D4, C165 |
| `magic_ciss` | 1 | 0.0 | spin polarisation per unit electron current (CISS), measured sizes | D4 note 4, C162, C164 |
| `magic_rot` | rad/m, signed | 0.0 | chiral rotatory power on pulse polarisation; sign = enantiomer | D4 note 1, C162, C163 |
| `magic_spin` | 1/m^3 | 0.0 | net electron spin density (hbar/2 units) | D4 note 5, C161 |
| `magic_carr` | 1/m^3 | None | aligned-carrier site density n_c; None = cannot be charged | Q1.1, Q2.2 |
| `magic_moment` | J/T_M | None | moment m_1 per carrier site | T5 |
| `magic_e1_Jkg` | J/kg | None | store energy per kg at s = 1 | T5 |
| `magic_cap_Jkg` | J/kg | 0.0 | cracking energy-density cap e_cap >= e_1 (D4 column list "cracking energy-density cap"); 0.0 = a material that never holds a store above its own break (no store, cannot crack) | D4, IR6 |
| `magic_Bc0_T` | T_M | None | coercivity at 0 K (the writing threshold) | IR5 |
| `magic_Tc_K` | K | None | Curie / erasure temperature | Q1.1, B5 |
| `magic_leak_Eb` | J | None | leak barrier E_b0 | Q1.1, B5 |
| `magic_leak_tau0` | s | None | attempt time tau_0 | same |

Reaction rows carry `magic_dip` (J per V_M/m, None default) in the chemistry table, not in MatRec. Living tissue is not a flag; its helicity source is the body's metabolic electron flux times the tissue's `magic_ciss` (D4 note 3; reply 11's "living-tissue flag" is replaced by this, OQ14b). Cured and ancient bone differ by `magic_fabric` and `magic_rot` (C164). The old draft's single "one cap" column merged two numbers; they are now `magic_e1_Jkg` and `magic_cap_Jkg`.

---

## 4. The constant table (CONST2: three buckets)

The window solver `lab/magicL/l1_windows.py` takes each Bucket A dial, applies its lower bound (human-scale cases) and upper bound (A2 quietness, G4 environments), reports [min, max] and the G6 margin, takes the geometric middle for dials spanning orders of magnitude, and reports an empty window as a structural conflict in this sheet. It also checks the column consistency e_1 rho (s'+s) <= B_c m_1 n_c for every material. G4 environments: lightning about 1 GJ, tens of kA, channel about 3e4 K (u); magma about 1,400 K (u); deep ocean crust (u); sun's core about 1.5e7 K, 150 g/cm^3 (u); planet's core (u). Upper bounds written qualitatively are tests the solver turns into numbers once the cases are carded; I give the case, not a number, where no source has one.

### Bucket A, world-scale dials (every provisional value is (u))

| Dial | Lower bound (cases) | Upper bound (A2, G4) | Provisional |
|---|---|---|---|
| A1 alpha_M (q_M = sqrt(alpha_M/alpha_EM) e) | brain ring-up 0.2-1 s (C183, D6); C169 draw measurable | granite leftover 1% per voxel below hiss (A2, C46, C166); no runaway in lightning (C146) | (u), solver |
| A2 e_1 (J/kg) and ratio e_cap/e_1 > 1 | a held gem of at most 0.1 kg (ASSUMED size) lights wood by contact in seconds and a spark of a kJ to 100 kJ exists: e_1 >= 1e4 J/kg | no planet-scale bomb from an ore body charged by B_ext (G4, C146); ASSUMED 1e3 kg of ore: e_1 <= 1e6 J/kg | e_1 1e5 J/kg, ratio 2 (u). The first draft's "1e4 MJ/kg of Q14" has no source in the repo and is dropped |
| A3 eta_b body efficiency | thrown-rock burst about 30 kJ (Q12), C26 | sustained 300 W chemical, peak 1-2.5 kW (B2); 1 MJ waste warms 70 kg 4 K (Q6) | (u) |
| A4 omega_0,air (rad/s) | casting bands pass in default air (C185) | slow-air pack lets pulses crawl at tens of m/s (C187) without Cherenkov (N27) | (u) |
| A5 f_max (Hz) | engraved-coil and gem-cavity bands pass (MS4); brain 0.5-100 Hz (Q2.4) | sunlit rock's fast incoherent heat filtered (C166, N20) | (u), near 1e13 Hz is D4's thermal ceiling |
| A6 surgery gate: threshold ring winding W_th (integer multiples of Phi_0 = h/(2 q_M)) with E_ring >= n_kT k_B T; E_surg, K_rim | a human-built flux-threaded ring opens a pair (C175, C176) | lightning, magma, crust, sun's core open nothing (C177, G4, N26) | (u). The definition W over thermal is ASSUMED: D5 gives only "a specific magic flux winding" (OQ19) |
| A7 k_x (eps_x = k_x g_M) | lightning raises local field (C29); compass twitches near strong casting (C30) | ordinary wiring does not cast (A2); speed leak eps_x^2 g_M^2/(16 pi^2) below C189's 1e-3 | k_x in [0, 1e-2] (R6) |
| A8 g_chi (J s), g_Q (J/m^3) | a lodestone couples, a plain bar does not (C161) | sleeping bear a faint background (C174, D4 note 3) | (u) |
| A9 K (J/m) and pitch p (m) (ratios C1-C6 are measured in units of K p, so K p is a dial: CONST2's "pitch energy" is the denominator of a Bucket C ratio, not itself in C; OQ20) | retention over 40-43 kT for decades (C151); knots cm to m | a lamp or small craft leaves no scar (C152) | (u) |
| A10 T_pair, lambda_L | dead zones form where wanted, borders sharp at 5 cm (R0 T10) | ordinary rooms and ocean inert (A2, C46) | (u) |
| A11 slow rates Gamma_psi, gamma_1, sigma_n (ASSUMED as dials, OQ21) | slower than dt per implicit step is allowed; relaxation not faster than the grid resolves | not faster than the M5 cadence needs (1 s) unless a case demands it | (u) |

Removed from the first draft: a synchrony ceiling and a noise-set threshold sigma_th. Q3.3 says the line comes from thermal noise with no hand-set threshold: the floor is the hiss of IR10 against the signal, derived, not a dial. The ceiling of sigma is physiological (B3), not a magic dial.

### Bucket B, real-world inputs

| Input | Value | Source |
|---|---|---|
| B1 CISS polarisation | measured sizes only, order 0.2-0.6 (u) | Ray 1999; Goehler 2011; Naaman and Waldeck (D4 note 4) |
| B2 body limits | 300 W chemical sustained (200-400 (u)); 1-2.5 kW peak seconds (u); fat 0.5 g/min (u); brain 15-20 W; 1 MJ warms 70 kg 4 K | Q12 section 3.3; Q6; Raichle and Gusnard 2002 (u) |
| B3 brain source | 0.2-1 nA m per mm^2; 6-20 cm^2 visible; coherent adds as N, random as sqrt(N); a group wins above about 0.3% | Nunez; library 2026-11-23 |
| B4 breakdown, enzyme | air 0.03 MV/cm; water, glass 0.6-10; enzyme 144 MV/cm at 2-3 angstrom; bias 1-3 V; singlet-oxygen step about 1 eV | D3 |
| B5 stores | E_b0/kT about 40 for ten years; Curie 1,043 K Fe, 858 K magnetite, 627 K Ni; tau_0 (u, typical 1e-9 to 1e-12 s) | library 2026-11-23 |
| B6 information | k_B T ln 2 = 2.87 zJ/bit at 300 K | Q0 (CODATA) |
| B7 planet | field 25-65 microtesla analogue; drift about 0.2 deg/yr; about 2.2 reversals per Myr; spin 73 m/s per 1,000 km across the axis, 930 m/s at equatorial antipodes | Q1.2; D13 |
| B8 materials | bulk rows of `src/voxel/matrec.py`; lodestone remanence and rock grain size (u) | matrec; library |
| B9 doorway ring | Anderson-Kim U_0, t_0, j_c; capacity E_max (u); Peierls barrier falls exponentially with rim width | D13, D5.2; Frank 1949, Eshelby 1949 |
| B10 ephaptic, stun | 0.74 mV/mm at 1 Hz, 5.58 mV/mm at 30 Hz; firing 25-50 times more; stun V/m | Q2.4 |

### Bucket C, emergent dimensionless ratios

The condensate constants a0, b and m* are not free: they reduce to xi, lambda_L and the thermodynamic field, which are C7, C8 and A10. E_knot is C1 and C3 in units of K p.

| Ratio | Measured by | Decides |
|---|---|---|
| C1 unknotting barrier of a hopfion over K p; knot energy E_knot over K p | M-Lab 3a | C147, C151, C152, D12 |
| C2 retention barrier in kT at the working K p (target 40-43) | 3a | C151 |
| C3 pulse energy for fusion, splitting, relinking over knot energy | 3a | C147, C153, C155 |
| C4 nucleation (yield) threshold of tangles over K q0^2 | 3a | C152, C147 |
| C5 avalanche fraction f_burst and tangle cap | 3a | C150, C192 |
| C6 annealing barrier E_a/kT | 3a | C148, C151, C192 |
| C7 border width xi/lambda (kappa = lambda/xi) | 3b | R0 T10 (case bank has no case for tube tension; OQ2) |
| C8 tube tension per quantum over condensation energy times xi^2 | 3b | R0 T10, ley lines |
| C9 engraving pinning force per length over tube tension | 3b | C147 (anchored wards), D2 pinning |
| C10 loop speed split (c_M - c)/c | M-Lab 4 | C189 (target below 1e-3; D6's about 1e-7 is another quantity), N29 |
| C11 branch coexistence: critical cross-branch plaquette coupling | 4 | R0 T2, R0 T6, D6 |
| C12 cracking release fraction f_k to fragment kinetic energy | none yet (ASSUMED a dial, OQ6b) | slice M1 cracking |

**Lab steps.** M-Lab 1 exports the Bucket A windows. 3a exports C1-C6 and decides D12; 3b exports C7-C9; 4 exports C10 and C11, last. **M-Lab 2 (the GENERIC toy box) exports no constant.** CONST2 and reply 11 keep it before M1-M3 and M7; the rule "a step that exports no constant is cut" is from reply 10 (the list in `docs/mark1-record.md` section 11), not CONST2's text. So M-Lab 2 is KEPT here, pending the owner's answer (OQ2b); the sheet notes it is the candidate to cut and that its only products are the port-closure and exploit gates of 5.2. L1 Part B and L6 are parked by CONST2; L4 returns only if D12 fails. A6 and B9 constants have no lab step: analytic (REVIEW 1 Q10, L5).

---

## 5. Tick placement and gates

### 5.1 Where magic sits (review-context-1 section C, REVIEW 2, D8, D13b)

| Slot | What runs | Trace |
|---|---|---|
| Topology, before every law | adjacency `nbr()` and dz | D5, REVIEW 2 |
| Start of tick, after the slow-time hook | first Verlet half-kick from the last field | N32 |
| Mechanics, steps 2-6 | unchanged | |
| **Magic substep, between mechanics (6) and ignition (7)** | near-field solve (with B_ext); pulses; second half-kick; active pushes and blasts; deposit through P1; fuel draw P2; rate multipliers P4 with Strang halves; doorway crossings with anchor shear and E_pair; store write, leak, cracking; one ledger transaction per push | REVIEW 1 Q9 |
| Perception and will, step 16 | sensing reads the field; ring-up and aim-lock integrate in the next substep | D6, C183, C184 |
| Slow cadence (like the 40-tick chemistry clock) | M5: condensate relaxation, knots, tangle and scar hardening and annealing | G7, D12 |

**Wake on hit.** The cadence is 40 ticks (1 s). A pulse or push whose local energy exceeds f_wake of the relevant threshold (condensate barrier at a border, C4 or C2 at a knot) wakes that brick's M5 at once. f_wake = 0.1 and the 40-tick cadence are ASSUMED (G6 tests them; OQ21b). Dirty boxes are re-flagged by each writer for its own box; magic bricks are sparse, so an idle world pays almost nothing (N33). Strongly coupled actors stay in one local solve (REVIEW 1 Q9).

### 5.2 Gates every slice passes

1. All couplings zero: goldens bit for bit (A8, R0 T11).
2. One energy functional; `magic_E` closes the ledger each tick with `magic_split_residual` booked.
3. Exploit tests (G2): waterfall (C143, C180), heat pump (C144, C190), A -> B -> A round trip (N34; E_pair returns), resting-granite loop (C170, N19), gem write-and-discharge loop (energy out never exceeds work in), a cracking test (write past s_crack, the release equals the store).
4. No ghosts, nothing fast on the explicit grid (G3, G7, N6).
5. 3D check (G5): each effect is run in a 3D case, not only a line or plane.
6. Each threshold holds in lightning, magma, deep crust and the sun's core (G4, C146, C177).
7. Each effect holds over a factor of 2-10 in its parameters (G6).
8. Case-bank and mutation tests; no case answer is coded (A7).
9. An idle world pays almost nothing (N33).
10. Early warnings (REVIEW 1 Q11): entropy monotone in isolated runs; null-flux test (uniform matter, a doorway between identical rooms at equal T, zero drift forever); closed-cycle work test; half-timestep seam audit at 25 ms against 5 ms; port closure of the M-Lab 2 items.

**Slice map (D9, D11).** M1 contact-only gem: T5, IR5, IR6, P1 with `deposit_face`, store columns, ring-up. M3: near field and pulses, P3 Verlet, `magic_n`, `magic_abs`, `magic_w0`. M2: P2, `couple()`. M4: T6 and its columns. M5: condensate and chiral sectors, C1-C9. M6: P4. M7: doorways, anchor shear, adjacency, E_pair.

### 5.3 The 35 nogoods against this sheet

Used directly: N1 (A_M is a vector potential, spin 1), N2, N9, N31 (classical media are slow fields or lab boxes; they never give c or chiral Monte Carlo), N3 and N18 (charge-2 psi, Meissner borders), N4 (density enters only the condensate wall term a and the index/omega_0, the cases N4 allows), N5, N6, N27, N28, N29 (1.2, dispersion, one speed c), N7, N19, N22 (P4, IR8), N8, N11, N12, N15 (body source is structured coherence through the mind's ports), N13, N14 (no creation or copying in any port; rho_M conserved), N20 (bandwidth, not entropy production), N21 (mixing allowed), N23-N26, N34, N35 (doorways), N30 (no climate port), N32 (Verlet), N33 (lazy hiss). Not relied on: N10, N16, N17.

---

## 6. Open questions for the owner (every gap I filled; ASSUMED marks what I assumed)

- **OQ1. Units of magic (was Q-A2).** ASSUMED SI-analogue units with eps_M0 = eps0, q_M = sqrt(alpha_M/alpha_EM) e. Want in-world units?
- **OQ2. Case numbers for Bucket C.** Reply 11 ties border width, tube tension and pinning to "C154-C155"; C154 is sensing a thread by interference and C155 a handedness-inverting loop. Add a case for tension and pinning, or accept R0 T10 and C147 as deciders (ASSUMED). **OQ2b. M-Lab 2** is kept here; reply 10's rule would cut it (it exports no constant) and CONST2 and reply 11 keep it. Which governs?
- **OQ3. Ordinary electromagnetism has no state in the engine.** The weak link needs j_EM. ASSUMED: the engine supplies a typed current record per event; the force goes through P3, Joule heat through P1.
- **OQ4. The mass term.** D6 says only "a cutoff". ASSUMED the London term of the free-carrier fluid, in the carrier medium's frame.
- **OQ5. Casting frequency and launch.** No decision fixes the pulse band. ASSUMED resonant emitters at their own frequency, dipole radiation resistance with the in-medium k (1.2), brain couples to the emitter in the near field.
- **OQ6. Stores.** ASSUMED: s may exceed 1; the field source saturates at s = 1; e_1 and e_cap are two numbers (the first draft merged them against D4's cap and the cracking rule). **OQ6b.** The fraction f_k of a cracked store that becomes fragment motion is ASSUMED (Bucket C12, no lab step).
- **OQ7. Planetary field.** ASSUMED a prescribed B_ext with work booked to `magic_ext_in`; Q1.2's depletion (C11, C28) is left to a regional layer.
- **OQ8. Magnets and Barnett spin.** D4 note 5 names first-order sources but no coupling form that respects time reversal (twist is time-even, magnetisation is odd). ASSUMED: they enter through the weak link T3 as bound currents.
- **OQ9. Chiral grid variable.** ASSUMED Q_ij (5 floats) with tau_w derived; tables for a(T, rho, tau_w) and E_knot(H, size) from the lab boxes (REVIEW 1 Q7).
- **OQ10. Who pays the doorway height toll.** D5 and D13b leave it open. ASSUMED the pair account E_pair, bounded below by zero and above by E_max, overflow as heat. The alternative (the traveller's own kinetic energy) conflicts with D13b's frame matching.
- **OQ11. The exchange portal (R0 T6).** No decision gives a rate form, so pair creation is out of v1 (rho_M conserved).
- **OQ12. Alternating-field erasure** needs the cycle-resolved field; v1 uses the per-tick field. The forms of B_c(T) (linear) and the barrier exponent 2 are (u).
- **OQ13. P1 extension.** The `store` route in `mechanisms.deposit` and `deposit_face` touch the one-flow rule; `deposit_face` waits for D8's face node. Needs your approval.
- **OQ14. Body power.** Reply 11 lists a power-cap dial; Q6a and Q12 say no explicit limit. ASSUMED realised as the efficiency eta_b. **OQ14b.** Reply 11's living-tissue flag is replaced by metabolic electron flux times `magic_ciss` (no flags).
- **OQ15. Brain source normalisation** p_ref and the definition of sigma are ASSUMED (Q2.1 gives the order, not the formula).
- **OQ16. The 5 GW figure** (Q5.5, N5) for a 50 kg push at light speed: 490 N x c is 147 GW. Correct the record, or tell me the speed it assumes (5 GW is 490 N at about 1e7 m/s).
- **OQ17. Planetary rotation** (C181, C194, D13): ASSUMED v_A, v_B are anchor velocities in the engine frame, the planetary part from the future regional layer; the mover for a ground anchor books `anchor_work` to a planetary reservoir whose form is not decided.
- **OQ18. Fabric axes** other than wood's `wood_grain` need a lazy axis array (ASSUMED). C172 and C173 (living forests) need a tree's metabolic rate the voxel engine does not simulate; forests are silent without it. Pocket volume (D5 note 5, C179) has no engine form; v1 omits it.
- **OQ19. Lambda_surg.** D5 gives only a flux winding. ASSUMED: integer winding W >= W_th and ring energy >= n_kT kT.
- **OQ20. K and p** are Bucket A here (the denominator of the C ratios), while CONST2 lists "pitch energy" under C.
- **OQ21. Extra columns and dials** beyond reply 11's list (`magic_w0`, `magic_lines`, `magic_rot`, `magic_grain_m`, `magic_stress_k`, `magic_moment`, `magic_e1_Jkg`, `magic_Bc0_T`, `magic_leak_*`, A11 kinetic rates) are each required by a cited decision. **OQ21b.** f_wake = 0.1 and the 40-tick cadence are ASSUMED. Several G4 values and B1, B8, B9 sizes are (u) until the library cards them.
