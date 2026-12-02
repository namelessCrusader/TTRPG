> v1.4, fix round 4, verification pending.

# Magic Level 1 target sheet v1.4 (2026-12-02)

Under CONST2 this sheet is the one authority for what `src/voxel` must step; an engine failure is fixed here (E, M or a coupling), never by a trope patch. Derivations, closure table, traces, nogoods, questions, owner items, change log: `docs/magic-level1-notes.md` ("notes").

**Marks.** (u) unverified. ASSUMED = a gap I filled (notes 8). N nogood, OQ open question, CR computed ratio, ASM sheet-assumed.

**Grid.** dx = 0.05 m, dt = 0.025 s; an explicit wave update is stable only below 1.155 m/s (N6, G7).

**Units (ASSUMED, OQ1).** SI analogue: eps_M0 = eps0, mu_M0 = 1/(eps_M0 c^2); g_M = q_M/e (A1); eps_x = k_x g_M. Magic carriers carry no ordinary charge (ASSUMED, O5).

## 1. State by sector

- **Near field (D1a, D6):** phi_M, A_M from sources each tick (quasi-static; E_M = -grad phi_M - d_t A_M); prescribed B_ext (ASSUMED); media n(x), omega_0(x).
- **Pulses (D6):** rays x, k_hat, omega, handedness h = +-1, J, width, phase, owner; h flips at each odd crossing of a half-integer disclination surface (C155, C171; ASSUMED).
- **Carriers and condensate (D2):** n_n >= 0 carriers; psi complex, n_s = abs(psi)^2 pairs of charge 2 q_M; rho_n = q_M n_n, rho_s = 2 q_M n_s; N = n_n + 2 n_s (`magic_carr`, one population, ASSUMED).
- **Chiral order (D1b, D12):** Q_ij (5 floats) carried with matter (L3, ASSUMED), unresolved knots (H, size, hand), tangle density rho_t, scar density s_def.
- **Stores:** s(x) signed along the material axis; abs(s) <= 1 under passive writing.
- **Resonators:** per coil, brain, cavity, gem: E_r >= 0, omega_r, detuning. **Bodies:** c_b, g_b, sigma in [0,1]; `stores_J`.
- **Doorways (D5, D13b):** per pair cells, faces, z, v, R, finite anchor masses M_A, M_B, rim length L_rim; ring T, integer W, L_ring. Pockets not in v1 (OQ18, C179 deferred).

GENERIC: dx/dt = L dE/dx + M dS/dx, L dS/dx = 0, M dE/dx = 0. **E is internal energy**; `w.E` is the heat store; free-energy terms enter as u = F - T dF/dT (notes 2). At zero coupling nothing is evaluated; goldens are bit for bit unchanged (A8).

## 2. Three laws, solve classes, pulses (G7)

**L1 Impulse energy (port P3).** An impulse p to a body of mass M and velocity v changes its kinetic energy by exactly p.v + abs(p)^2/(2M). The giver's account pays that; the rest of its released energy is heat >= 0 (P1); a negative rest refuses the event (doorway, push) or caps it (absorption: largest dJ with heat 0).
- *Launch* of J along k_hat: p = -(J/v_ph) k_hat on the source. J is already out of the source, so the source's own account pays R = J + p.v + abs(p)^2/(2M), signed (refusal would break momentum). R < 0 is Cherenkov, excluded by n <= c/v_e (N27).
- *Absorption* dJ: kick +(dJ/v_ph) k_hat; heat = dJ - (p.v + abs(p)^2/(2M)).
- *Reflection:* p = (J + J')/v_ph, J' = J - (p.v + abs(p)^2/(2M)), heat 0.
- *Lens force* F dt on matter: the pulse pays F.v dt + abs(F)^2 dt^2/(2M). Doorway crossing (P3) and every magic force (L3): the same law.

*Doppler loop* (launch, reflect off a mirror the source carries, reabsorb): net impulse zero, so v and kinetic energy return; every event closes, so heat delivered = R paid (notes 1). First order: J'/J = 1 - 2v/v_ph, R = J (1 - v/v_ph), the Doppler shift.

**L2 One owner per joule.** Every energy belongs to one term of E. A coarse summary is a readout of resolved terms, or a masked store whose cells the resolved terms skip. None here can be a readout (each is below one cell or above the slow cadence), so all are masked. **E_pair** (a function of integer W): a 10 cm ring is 6 cells and W is 1e13, so T1 and T2 skip the ring's self-field and flow energy (mutual terms stay in T1); a quantum slip changes E_pair only. **E_r**: T1 holds the slow field on a resonator's cells; the mode at omega_r is in E_r; radiation moves it to pulses J_p. **E_knot**: masked (T4). A store's moment and cross term with fields are T5's. Ring flux and current are readouts of W.

**L3 Forces from E.** Every term of E that depends on where matter is gives F = -dE/dx on that matter, at fixed entropy and fixed advected quantities (s, Q_ij, W, n_n), through P3 under L1. The body whose position enters takes the reaction (source, magnet, coil); prescribed B_ext reacts on `magic_ext_in`. Real forms: store moment, E_X = -m(s).B: force grad(m.B), torque m x B (a force couple on the body's cells). T3 mixing with a magnet: k_x g_M grad(m.B_M) (compass, C110). Carriers: rho_n E_M + j x B_M, passed to the lattice by Drude drag (ASSUMED). Director: Q_ij moves with matter, so E_K gives the Ericksen stress sigma_ij = -(dw/d(d_jQ_kl)) d_iQ_kl, force d_j sigma_ij. Densities: Pi (P3). Moving a gem or magnet through a field costs or gives exactly the change of E_X, and momentum goes to the coil.

**Solve classes.** Potentials quasi-static, carriers in the same implicit step; pulses ray-marched; psi, n_n, Q_ij, knots backward Euler at 40 ticks; s exact exponential; hiss lazy (N33).

**Dispersion** (a pulse law, not an energy term). n^2 omega^2 = omega_0^2 + c^2 k^2, omega_0^2 = q_M^2 N/(eps_M0 m_c) (pairing leaves it unchanged). v_ph = c/sqrt(n^2 - omega_0^2/omega^2); v_g = c sqrt(n^2 omega^2 - omega_0^2)/(n^2 omega). omega <= omega_0 stays near field (C188). Air n = 1 (N28); n <= c/v_e (N27): metals 200, bound electrons 137 (ASSUMED). Fresnel: notes 4.

**Launch (ASSUMED, OQ5).** P_rad = k omega^3 abs(d)^2/(12 pi eps_M0 c^2), k = sqrt(n^2 omega^2 - omega_0^2)/c; d = Q_M/omega (brain) or m/c (coil). 490 N at c is 147 GW.

**Lens split.** Force on the medium F = (J/omega) grad(omega)|_k (notes 4). Matter moving at v makes d_t omega|_x contain -v.grad(omega): that advective part is exactly -F.v dt, paid by the pulse through the push (L1). The cell pool pays only the change following the matter, D/Dt of n, omega_0 (from N, T).

## 3. Energy E (every term; ledger line `magic_E`)

**T1 gauge.** E_G = integral [ eps_M0 eps_r abs(E_M)^2/2 + abs(B_M)^2/(2 mu_M0) ] dV + sum J_p, eps_r = n^2, over the sources' own fields and pulses; a store's moment and its cross term with fields are T5's (L2). No A_M^2 term (London energy is in T2; normal carriers are Drude). phi_M is Debye screened (classical, ASSUMED), no mass term. Build-up is debited from the source; a collapsing non-resonant field returns as source heat (ASSUMED).

**T2 condensate and carriers.** E_C = integral [ u_C n_s + b n_s^2/2 + (hbar^2/2m*) abs(D psi)^2 ] dV, D = grad - i 2 q_M A_M/hbar, b > 0. Dynamics use F_C, a = alpha(rho, tau_w)(T - T_pair(rho, tau_w)), linear in T (ASSUMED); u_C = a - T da/dT = -alpha T_pair, no explicit T. Classical carriers: E_n = 0; mu_n = k_B T ln(n_n/N) is entropy. Latent heat goes to the pool. Phi_0M = h/(2 q_M).

**T3 weak link.** E_mix = eps_x eps_M0 integral (E_EM.E_M + c^2 B_EM.B_M) dV (N21); magnets are bound currents (OQ8). E_EM is not engine state: a change of E_mix from changing E_EM is work from the typed EM current record (OQ3), signed, booked by that record's source (`magic_ext_in` if none). Motion is L3.

**T4 chiral.** E_K = integral [ a_Q S^2 - b_Q S^3 + c_Q S^4 + (L/2) abs(grad Q)^2 + 2 (q0 L) eps_ikl Q_ij d_k Q_lj ] dV + integral s_def dV + sum E_knot, c_Q > 0, q0 = 2 pi/p; chiral sign and factor ASSUMED (OQ30). Uniaxial: eps_ikl Q_ij d_k Q_lj = S^2 tau_w, K = 2 L S^2. E_knot (a knot below 2 dx) masks its cells.

**T5 stores.** m(s) = m_1 n_c clip(s, -1, 1). E_S = integral [ e_1 rho s^2 + e_dm rho clip(s)^2 - m(s) B ] dV, B the signed field of other sources plus B_ext on the material axis (a pair of stores counts once, OQ40); e_1: exchange, anisotropy, strain; e_dm = N_d mu_M0 (m_1 n_c)^2/(2 rho), N_d = 1/3 (ASSUMED). Zeeman and e_dm use the clipped moment, so overcharge abs(s) > 1 lives only in e_1 rho s^2. Cracking at e_1 s^2 = e_cap (IR6). **Consequence:** ambient fields cannot charge a gem class (s = 1.5e-7 at 65 microtesla, 8e-4 at 0.35 T; notes 3); stores charge only by paid driving (caster, machine, lightning).

**T6 spin and shape.** E_ss = - integral [ g_chi h_s eps_ikl Q_ij d_k Q_lj + g_Q Q_ij S_ij ] dV, g_chi in J s, g_Q in J/m^3. The chiral coupling scales as S^2, so E is bounded below (min over twist -(coef)^2 S^2/(4L) against c_Q S^4; notes 4, G3). h_s = P_s . Gamma_e (1/(m^2 s)); S_ij = f (a_i a_j - delta_ij/3) + k_sigma sigma^dev_ij (ASSUMED).

**T7 doorways.** E_D = E_surg + E_pair. E_surg = K_rim L_rim, K_rim = tube tension x W (CR8), paid once, returned as heat on closing (ASSUMED). E_pair = (Phi_0M^2/(2 L_ring))(W^2 - W_th^2), drawable above the threshold, masked (L2); charging past I = j_c A_wire (B9) is heat. **Gate (D5, N26), all three:** (i) T_ring < T_pair and n_s >= n_s0/2 all round (n_s0 = -a/b; the half ASSUMED); (ii) W >= W_th (A6); (iii) E_surg paid. No energy-density test. Peierls drag is IR9.

**T8 fuel.** Existing bodyheat books. **T9 resonators.** E_R = sum E_r, masked (L2). **Ledger lines added:** `magic_E`, `magic_split_residual`, `magic_ext_in`, `anchor_work`. Bandwidth (A5) is a source low-pass, not a term.

## 4. Dissipation M (Q >= 0 every row; joules go to the cell pool through P1)

| Id | Row | Law |
|---|---|---|
| IR1 | Pulse absorption | dJ = J (1 - exp(-alpha ds)), alpha = `magic_abs`, capped by L1; kick to the target |
| IR2 | Condensate and carriers | **Electrochemical TDGL** (Schmid; Gor'kov-Eliashberg; Tinkham ch. 11). eta_n = q_M phi_M + mu_n, eta_p = 2 q_M phi_M + mu_p, mu_p = Re(psi* dF_C/dpsi*)/n_s, D' = 2 mu_n - mu_p = 2 eta_n - eta_p (gauge invariant). i hbar d_t psi = dF_C/dpsi* + 2 q_M phi_M psi + i hbar Gamma_psi D' psi. Pairs: d_t n_s + div(j_s)/(2 q_M) = S_n = 2 Gamma_psi n_s D'; carriers: d_t n_n + div(j_n/q_M) = -2 S_n; j_n = sigma_n (E_M - grad(mu_n)/q_M), j_s = (2 q_M hbar/m*) Im(psi* D psi). So d_t(rho_n + rho_s) + div(j_n + j_s) = 0 exactly. **Q = 2 Gamma_psi n_s D'^2 + sigma_n abs(E_M - grad(mu_n)/q_M)^2 >= 0** (proof, notes 2: the reactive flow moves only field work; a pair current moves no carriers). n_n to 0: mu_n to minus infinity, pairs break |
| IR3 | Director, knots | dQ/dt = -(1/gamma_1) dE/dQ |
| IR4 | Annealing, avalanche | rate exp(-E_a/kT); burst f_burst of s_def past the cap |
| IR5 | Store write, leak, erasure | below |
| IR6 | Cracking | at e_1 s^2 > e_cap: f_k to fragment motion (zero net momentum, L1), rest heat |
| IR7 | Back-reaction | P_back = R_rad abs(I)^2 (Lenz) to body pool |
| IR8 | Catalyst wear | epsilon_w >= N_A k_B T ln 2 per bit spent per mole driven |
| IR9 | Doorway drag, creep | Peierls drag b_P v per rim length (u). Creep: dPhi_t/dt = -Phi_t0 (k_B T/U_0)/(t + t_0) (Anderson-Kim, (u)); heat (Phi_t/L_ring) abs(dPhi_t) >= 0; W falls in whole quanta |
| IR10 | Hiss | fluctuation-dissipation, paired with IR1, IR2 |
| IR11 | Resonator | dE_r/dt = P_in - P_rad - E_r omega_r/Q_loss; Q_loss = omega_r/(alpha v_g), v_g from section 2; P_in = P_drive/(1 + (2 Q delta/omega_r)^2), delta = detuning (reactive load, ASSUMED); P2 draws P_in/eta_b; a late aim jerk detunes: E_r dumps as heat and pulses |

**IR5 store law.** B as in T5; h = B/B_c(T), B_c(T) = B_c0 (1 - T/T_c)+ (u). Target s_* = (1 - T/T_c)+^(1/2) tanh(h): odd, abs(s_*) <= 1, linear in weak fields (Dunlop and Ozdemir 1997), zero at T_c; forms (u). d = sign(s_* - s). Barrier E_b = E_b0 (1 - d h)^2 (exponent ASSUMED), 0 once d h >= 1; Gamma = exp(-E_b/kT)/tau_0. s' = s + theta (s_* - s)(1 - exp(-Gamma dt)), theta the largest fraction in (0,1] with Q >= 0. F is the T5 integrand, e_1 rho s^2 + e_dm rho clip(s)^2 - B m_1 n_c clip(s); passive Q = F(s) - F(s'); with drive Q = W_d - dF. The Zeeman part of dF is -B m_1 n_c d clip(s), zero above abs(s) = 1: relaxing an overcharged cell books no field work beyond the real moment change. A changing prescribed B_ext does work through `magic_ext_in`. An aligned field never erases; anti-aligned above B_c erases, then reverses. Overcharge comes only from W_d >= 0 and relaxes at the leak rate (ASSUMED, OQ29).

## 5. Ports (SI; cells are flat int64 indices; z up)

**P1 deposit.** `deposit(w, cells: int64[n], joules: float, actor=None, heat=None, debit=None, work_out=None, *, store=None) -> "work_out" | "mech_in" | "store"` (`store` is new, OQ13, approval O7): joules move between the payer and `magic_E`, crediting neither book. 

**P2 fuel draw.** `draw_fuel(person, J_chem, dt) -> float` joules taken, no magic cap (Q6, Q12). `couple(person) -> (Q_M [A m, 3], P_drive [W])`, Q_M = g_M p_ref c_b g_b sigma (OQ15).

**P3 force and impulse.** `push(target: "lattice"|"mpm"|"bond", ids: int64[n], F: float64[n,3] [N] = None, J: float64[n,3] [N s] = None, *, kick: bool, debit: ("store", id)|("actor", dict)|("anchor", None)|("ext", None)) -> None`. Every push is booked by L1. Density terms: w(rho, ...) per volume gives force density -grad(Pi), Pi = rho dw/drho - w (E_C, E_S; fixed T); other position terms by L3. Velocity Verlet, residual to `magic_split_residual` (N32). Active pushes: one transaction, debit and waste heat.

*Doorway crossing (D13b map unchanged; N34, N35).* Traveller m, w = v_in - v_A, dv = v_B - v_A, v_out = v_B + R w; anchors J_A = m w - m dv/2, J_B = -m R w - m dv/2 (momentum closes). L1 on all three: the p.v terms cancel, leaving total kinetic gain **abs(J_A)^2/(2 M_A) + abs(J_B)^2/(2 M_B)** (notes 1). The giver E_pair pays C = m g (z_B - z_A) + that. Debit C > 0: the largest integer W' <= W with E_pair(W) - E_pair(W') >= C. Credit C < 0 (a descent): the largest W' <= W_max with E_pair(W') - E_pair(W) <= abs(C). The rounding surplus is heat through P1. Refused (throttled to the payable mass, ASSUMED) if W' < W_th. M to infinity gives C = m g dz. **Held anchor:** a mover (cart, boat, ground, planet) that holds velocity by drive: the kinetic energy X = J.v + abs(J)^2/(2M) its drive removes goes to its reservoir (debit tag; ground and planet: `magic_ext_in`; ASSUMED, OQ17); a negative X is paid by the reservoir. `anchor_shear(m, w, v_A, v_B, R, M_A, M_B) -> (J_A, J_B, dE_res)`, dE_res = minus the kinetic gain.

**P4 rate multiplier.** `rate_multiplier(row_id, cells) -> float64[n]` (1.0 neutral); `bias_work(row_id, cells, W_molar [J/mol]) -> None`. f_M = exp(mu_t E_res/(k_B T)), forward and reverse alike (ASSUMED). dH, K untouched; paid bias shifts ln K_eff by W_molar/(RT). E_M capped at breakdown (B4, N22).

**I1b matter-change gate.** `matter_change(w, mask, *, mat, smass [g], fl, fvol [ml], t_in [C], extra_J [J/cell], cause, book_mass, to, replace) -> Receipt` (`src/voxel/matterchange.py`). Magic never writes `mat`, `smass`, `fl`, `fvol` directly (lint before M1). **Adjacency:** laws read neighbours through `nbr(axis, dir, cell)`, which crosses rim faces.

## 6. MatRec magic columns (SI; `None` = does not exist, 0.0 = exists, is nothing)

Neutral reproduces today's engine. Bucket: **B** where a real material number exists (`magic_grain_m`, `magic_spin`, `magic_ciss`, magnetite's store columns, all (u), notes 6); **A with an OPEN edge** otherwise (`magic_n`: upper edge c/v_e, value OPEN).

`magic_n` (1; 1.0): 1 <= n <= c/v_e. `magic_abs` (1/m; 0.0). `magic_w0` (rad/s; 0.0): air is A4. `magic_lines` ((Hz, Hz, 1); ()). `magic_fabric` (1; 0.0). `magic_grain_m` (m; 0.0). `magic_stress_k` (1/Pa; 0.0). `magic_ciss` (1; 0.0). `magic_rot` (rad/m; 0.0). `magic_spin` (1/m^3; 0.0). `magic_carr` (1/m^3; None): N = n_c, None = no store, no condensate. With it set: `magic_moment` (J/T_M; None) m_1; `magic_e1_Jkg` (None) e_1; `magic_Tc_K` (None); `magic_leak_Eb` (J; None) E_b0; `magic_leak_tau0` (s; None); `magic_Bc0_T` (None) B_c0, default 2 e_1 rho/(m_1 n_c). `magic_cap_Jkg` (None): e_cap > e_1, read only where `magic_e1_Jkg` is set.

Reaction rows carry `magic_dip` (J per V_M/m, None). No living flag: helicity = metabolic electron flux x `magic_ciss`.

## 7. Constants

Lower edge = dial at least, upper = dial at most. Kind: [use] a case needs it, [A2] quietness, [G4] extreme environment. OPEN = no edge yet (question in notes 5). Picks are hand computed, unverified until M-Lab 1 re-runs the solver (its clamped scenario drops A2r.L2). "Pending owner" = moves with an owner choice. ADD = beyond reply 11's list.

### Bucket A (every number (u))

**A1 g_M.** Lower [use]: ring-up 0.2-1 s (C183, C169), OPEN (OQ15). Upper [A2]: leak k_x^2 g_M^4/16 pi^2 <= 1e-3 (ASSUMED, C189 scale): 6.3; [G4] pump k_x^2 g_M^2 E_bolt (C146), OPEN (O5). Pick none.
**A2 e_1 and r = e_cap/e_1, one joint window (C146):** e_1 r M_ore <= E_bolt. Edges: e_1 >= 1e4 J/kg [use] (1 kJ spark, 0.1 kg gem, ASM); r >= 2 [use, G6]; e_1 r <= 1e6 J/kg [G4] (1 GJ, 1e3 kg ore, ASM). Margin 2 on each: e_1 >= 2e4, r >= 4, e_1 r <= 5e5. Equal margin m: m^3 = E_bolt/(M_ore e_lo r_lo) = 50, m = 3.7. **Pick e_1 = 3.7e4 J/kg, r = 7.4, e_cap = 2.7e5 J/kg: margin 3.7 on the e_1 floor, 3.7 on the r floor, 3.7 on the product.** Pending owner (O1).
**A3 eta_b** (reply 11 power cap). Lower [use]: 30 kJ burst (Q12), OPEN (O3). Upper [A2]: no fireball from a body (C26): 0.9987. Pick none.
**A4 omega_0,air/omega_cast = x.** Lower [use]: hum stays near field, x >= f_hum/f_cast = 1e-6 (ASSUMED 100 Hz, 100 MHz; C188). Upper [use]: light-like, x <= 0.14 (ASSUMED v_g >= 0.99 c; C185). Log-middle pick x = 3.7e-4 (margins 370 and 380), pending owner (O6).
**A5 f_max.** Lower [use]: casting band top 1 GHz (ASSUMED, O6) with G6 margin 2: 2e9 Hz; brain 30 Hz (Q2.4). Upper [A2]: k_B T_cold/h = 5.7e12 Hz (C166, N20; 275 K (u)). Log-middle pick 1e11 Hz, pending owner (O6).
**A6 W_th.** Lower [A2, G4]: above W_nat (CR12), OPEN (OQ33). Upper [use]: sqrt(2 L E_src)/Phi_0M = 1.3e13 (g_M = 1, 10 cm ring, 1 kJ; C177, C175). Pick none.
**A7 k_x** (ADD: Q5.1). Lower [use]: compass twitches (C110, C183): 1.1e-6 (u). Upper [G4]: k_x g_M <= sqrt(E_allow/1 GJ), 1e-2 at 100 kJ (O5); [A2] leak 0.40. Pick 1e-4 (middle).
**A8 g_chi, g_Q** (ADD: D4.2). Lower [use]: lodestone, meditator above hiss (C161, C166), OPEN (W8). Upper [A2]: sleeping bear faint (C174), OPEN (W8). Pick none.
**A9 K p** (ADD: D1b, D12). Lower [use]: 40 k_B T/c_ret (C151; CR1, CR2), OPEN (W9). Upper [A2]: OPEN (OQ34). Pick none.
**A10 T_pair, lambda_L** (ADD: D2). Lower [use]: dead zones form where wanted (R0 T10), OPEN (W10, W10b). Upper [A2]: T_pair < 275 K (u); lambda_L <= dx (ASM: R0 T10 asks only for sharp borders). Pick none.
**A11 1/Gamma_psi, 1/gamma_1, 1/sigma_n** (ADD: D2, D12). Lower: tau >= 1 s (ASM: the ASSUMED 40-tick cadence). Upper [use]: settling-time case, OPEN (W11). Pick none.
**A12 f_k** (ADD: IR6, C150, Q14). Lower [use]: a cracked gem is felt (C150), OPEN (O4). Upper: 1; [G4] violence cap OPEN (O4). Pick none.

A7: Library R6.1 (notes 6) forces mixing of 1e-2 to 1e-1 x g_M only if carriers carry ordinary charge; here they do not (ASSUMED, O5). Slow bolts (C187): the cutoff route is a KNIFE; G6 rules it out (O2).

### Bucket B (real inputs; values and sources in notes 6)

B1 CISS 0.2-0.6 (u; request in notes 6). B2 body power. B3 brain current. B4 air breakdown 0.03 MV/cm. B5 retention E_b0/kT = 40; Curie 858 K. B6 k_B T ln 2. B7 planet 25-65 microtesla. B8 `matrec.py`; magnetite m_1 n_c = 4.8e5 A/m, e_1 = 2.6 J/kg, B_c0 = 0.056 T (u). B9 ring U_0, t_0, j_c, L_ring, b_P (u). B10 ephaptic (Q2.4). B11 nematic ratios (u).

### Bucket C (computed ratios, with lab step)

M-Lab 3a: CR1-CR6 (knot barriers, retention, fusion, nucleation, f_burst, annealing). M-Lab 3b: CR7 border width, CR8 tube tension per quantum, CR9 pinning, CR12 (ADD: A6, OQ33) natural winding of an unorganised ring. M-Lab 4: CR10 speed split, target below 1e-3; CR11 (ADD: Q6, D6 note 3) critical cross-branch coupling. Definitions: notes 5. M-Lab 2 exports no constant.

## 8. Tick placement and gates

`nbr()` first; Verlet half-kick; mechanics 2-6; **magic substep between 6 and ignition (7):** near field, IR11, pulses, second half-kick, pushes, P1, P2, P4, doorway crossings, store write, leak, cracking. Step 16 reads E_r and the field. Slow cadence 40 ticks; a hit above 0.1 of a barrier (ASSUMED) wakes its brick.

**Slices (D11):** M1 contact gem; M3 near field, pulses; M2 body; M4 T6; M5 condensate, chiral; M6 P4; M7 doorways.

**Gates every slice passes:** (1) zero coupling, goldens exact. (2) `magic_E` closes each tick; every event closes by L1, heat >= 0 (notes 10). (3) G2 exploits: waterfall, heat pump, doorway cycles (traveller, anchors, reservoirs, E_pair and heat: sum constant; E_pair does not rise over a closed cycle, single descents credit it), pulse Doppler loop, granite loop, gem write-discharge, crack release, cooling lava, gem dragged through a coil. (4) Charge moves by boundary flux only; every IR row Q >= 0. (5) Passive abs(s) <= 1, through the Curie point too. (6) No ghosts, 3D (G3, G5, G7). (7) Lightning, magma, crust, core open nothing (G4). (8) Factor 2-10 (G6). (9) Case and mutation tests; idle world free. (10) Entropy monotone; 25 ms against 5 ms.
