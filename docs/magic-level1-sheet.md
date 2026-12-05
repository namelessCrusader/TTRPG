> v1.5.2 FROZEN (laws), errata 2026-12-02 and 2026-12-05 (from M-Lab 2, reviewer reply 13 and reviewer reply 14; see the Errata sections before section 9). The laws are frozen except where an erratum says otherwise; further checks are executable, in M-Lab 2 (lab/magicL/l1_toy.py). Owner decisions O1-O7 all settled (O3 re-settled, reply 13).

# Magic Level 1 target sheet v1.5.2 (2026-12-05)

Under CONST2 this sheet is the one authority for what `src/voxel` must step; an engine failure is fixed here, never by a trope patch. Derivations, closure table, traces, nogoods, questions, owner items, log: `docs/magic-level1-notes.md` ("notes").

**Marks.** (u) unverified. ASSUMED = a gap I filled (notes 8). N nogood, OQ open question, CR computed ratio, ASM sheet-assumed.

**Grid.** dx = 0.05 m, dt = 0.025 s; an explicit wave update is stable only below 1.155 m/s (N6, G7).

**Units (ASSUMED, OQ1).** SI analogue: eps_M0 = eps0, mu_M0 = 1/(eps_M0 c^2); g_M = q_M/e (A1); eps_x = k_x g_M. Magic carriers carry no ordinary charge (owner, O5).

## 1. State by sector

- **Near field (D1a, D6):** phi_M, A_M from sources each tick (quasi-static; E_M = -grad phi_M - d_t A_M); prescribed B_ext (ASSUMED); media n(x), omega_0(x).
- **Pulses (D6):** rays x, k_hat, omega, handedness h = +-1, J, width, phase, owner; h flips at each odd crossing of a half-integer disclination surface (ASSUMED).
- **Carriers and condensate (D2):** n_n >= 0 carriers; psi complex, n_s = abs(psi)^2 pairs of charge 2 q_M; rho_n = q_M n_n, rho_s = 2 q_M n_s; N = n_n + 2 n_s is the local count, used only in omega_0; n_c = `magic_carr` is the fixed reference of the material.
- **Chiral order (D1b, D12):** Q_ij (5 floats) carried with matter (L3, ASSUMED), unresolved knots (H, size, hand), tangle density rho_t, scar density s_def.
- **Stores:** s(x) signed on the material axis; abs(s) <= 1 under passive writing.
- **Resonators:** per coil, brain, cavity, gem: E_r >= 0, omega_r, detuning. **Bodies:** c_b, g_b, sigma in [0,1]; `stores_J`.
- **Doorways (D5, D13b):** per pair cells, faces, z, v, R, finite anchor masses M_A, M_B, rim length L_rim; ring T, integer W, L_ring. Pockets not in v1 (OQ18).

GENERIC: dx/dt = L dE/dx + M dS/dx, L dS/dx = 0, M dE/dx = 0. **E is internal energy**; `w.E` is the heat store; free-energy terms enter as u = F - T dF/dT (notes 2).

## 2. Three laws, solve classes, pulses (G7)

**L1 Impulse energy (port P3).** An impulse p to a body of mass M and velocity v changes its kinetic energy by exactly p.v + abs(p)^2/(2M). The giver pays that; the rest is heat >= 0 (P1); a negative rest refuses the event (doorway, push) or caps it (absorption: largest dJ with heat 0).
- *Launch* of J along k_hat: p = -(J/v_ph) k_hat on the source. J is already out of the source, so the source's own account pays R = J + p.v + abs(p)^2/(2M), signed. R < 0 is Cherenkov, excluded by n <= c/v_e (N28): under N28 a launch never has R < 0, and a refusal for R < 0 is a guard only (never reached; errata 4).
- *Absorption* dJ: kick +(dJ/v_ph) k_hat; heat = dJ - (p.v + abs(p)^2/(2M)).
- *Reflection:* p = (J + J')/v_ph, J' = J - (p.v + abs(p)^2/(2M)), heat 0.
- *Lens force* F dt on matter: the pulse pays F.v dt + abs(F)^2 dt^2/(2M). Doorway crossing (P3) and every magic force (L3): the same law.

*Doppler loop* (launch, reflect off the source's own mirror, reabsorb): net impulse zero, v returns, heat delivered = R paid (notes 1).

**L2 One owner per joule.** Every energy belongs to one term of E. A coarse summary is a readout of resolved terms, or a masked store whose cells the resolved terms skip. Here all are masked. **E_pair** (a function of integer W): T1 and T2 skip its self-field and flow energy (mutual terms stay); a slip changes E_pair only. **E_r**: T1 holds the slow field on a resonator's cells, the mode at omega_r is in E_r, radiation moves it to pulses J_p. **E_knot**: masked (T4). A store's moment and field cross term are T5's.

**L3 Forces and affinities from E.** Every term of E that depends on where matter is gives F = -dE/dx on that matter, at fixed entropy and fixed advected quantities (s, Q_ij, W, n_n), through P3 under L1; the body whose position enters takes the reaction (prescribed B_ext: `magic_ext_in`). A term that depends on what state matter is in (phase, composition, carrier number, density) gives the affinity -dE/dY, added to the affinity of any change of Y at the port that books it: P4 rate and bias, the I1b gate, P3 Pi for compression. **A pulse is such a term.** Its action a = J/omega is an adiabatic invariant (ASSUMED: slow against 1/omega), so it adds a omega(n, omega_0) to the energy of the matter it sits in. A change dY moves J by dJ = a (d omega/dY) dY, work done by or on that change, never heat from the pool. A cell's overlap weight with the pulse is one number: the weight for dJ is the weight for the omega shift. Per carrier the pulse adds pi_p = a d omega/dN (a pair: 2 pi_p). A transition under a pulse sees a shifted equilibrium, like a field-shifted melting point: T_m' = T_m (1 - dJ/L). Freeze then melt at one T nets zero (notes 1b). Forms: notes 4.

**Solve classes.** Potentials quasi-static, carriers in the same implicit step; pulses ray-marched; psi, n_n, Q_ij, knots backward Euler at 40 ticks; s exact; hiss lazy (N33).

**Dispersion**. n^2 omega^2 = omega_0^2 + c^2 k^2, omega_0^2 = q_M^2 N/(eps_M0 m_c) (pairing leaves it unchanged). v_ph = c/sqrt(n^2 - omega_0^2/omega^2); v_g = c sqrt(n^2 omega^2 - omega_0^2)/(n^2 omega). omega <= omega_0 stays near field (C188). Air n = 1 (N27); n <= c/v_e (N28): metals 200, bound electrons 137 (ASSUMED). **Fresnel split** at a sharp face of finite mass M: solved in the frame of v_e = v + p/(2M), where the face's kinetic energy is unchanged, and transformed back (J_R and J_T by energy and momentum, like the reflection rule; the face gains p.v_e = p.v + abs(p)^2/(2M) in the lab, errata 2), so the face gets exactly the L1 term and J = J_R + J_T + that + absorbed (M-2); p_in - p_R - p_T goes to the face cells through P3, tangential k kept. The cart with source and plate gets -J_T/v_ph (notes 4).

**Launch (ASSUMED, OQ5).** P_rad = k omega^3 abs(d)^2/(12 pi eps_M0 c^2), k = sqrt(n^2 omega^2 - omega_0^2)/c; d = Q_M/omega (brain) or m/c (coil). 490 N at c is 147 GW.

**Lens split.** Force on the medium F = (J/omega) grad(omega)|_k (notes 4). Matter (carriers too) moving at v makes d_t omega|_x contain -v.grad(omega): that part is exactly -F.v dt, paid by the pulse through the push (L1). What follows the matter is a change of its state, booked by L3 at that change's port: phase (`magic_n` follows `mat`), compression (N, Pi). No other time change of n or omega_0 exists in v1; one that is added must name the source of its work (a typed record or `magic_ext_in`).

**Open, untracked (OQ36).** The near field's momentum (integral eps_M0 E_M x B_M) and the planet's have no books. No closed gain loop follows: every kick's energy is booked by L1, the ground is an open reservoir (`magic_ext_in`), and a cycle returns the field to its start.

## 3. Energy E (every term; ledger line `magic_E`)

**T1 gauge.** E_G = integral [ eps_M0 eps_r abs(E_M)^2/2 + abs(B_M)^2/(2 mu_M0) ] dV + sum J_p, eps_r = n^2, over the sources' own fields and pulses. No A_M^2 term (London energy is in T2; normal carriers are Drude). phi_M is Debye screened (classical, ASSUMED). Its affinity under a material change is taken at fixed free charge D: -eps_M0 abs(E_M)^2/2 per unit eps_r.

**T2 condensate and carriers.** E_C = integral [ u_C n_s + b n_s^2/2 + (hbar^2/2m*) abs(D psi)^2 ] dV, D = grad - i 2 q_M A_M/hbar, b > 0. Dynamics use F_C, a = alpha(rho, tau_w)(T - T_pair(rho, tau_w)), linear in T (ASSUMED); u_C = a - T da/dT = -alpha T_pair, no explicit T. Classical carriers: E_n = 0; f_n = k_B T n_n (ln(n_n/n_c) - 1) and mu_n = k_B T ln(n_n/n_c) depend on n_n alone (n_c fixed) and are entropy. Phi_0M = h/(2 q_M).

**T3 weak link.** E_mix = eps_x eps_M0 integral (E_EM.E_M + c^2 B_EM.B_M) dV (N21); magnets are bound currents (OQ8). E_EM is not engine state: a change of E_mix from changing E_EM is work booked by the typed EM current record's source (OQ3; `magic_ext_in` if none). Motion is L3.

**T4 chiral.** E_K = integral [ a_Q S^2 - b_Q S^3 + c_Q S^4 + (L/2) abs(grad Q)^2 + 2 (q0 L) eps_ikl Q_ij d_k Q_lj ] dV + integral s_def dV + sum E_knot, c_Q > 0, q0 = 2 pi/p; chiral sign and factor ASSUMED (OQ30). Uniaxial: eps_ikl Q_ij d_k Q_lj = S^2 tau_w, K = 2 L S^2. E_knot (a knot below 2 dx) masks its cells.

**T5 stores.** m(s) = m_1 n_c clip(s, -1, 1). E_S = integral [ e_1 rho s^2 + e_dm rho clip(s)^2 - m(s) B ] dV, B the signed field of other sources plus B_ext on the material axis (store pairs count once, OQ40); e_dm = N_d mu_M0 (m_1 n_c)^2/(2 rho), N_d = 1/3 (ASSUMED). Zeeman and e_dm use the clipped moment, so overcharge abs(s) > 1 lives only in e_1 rho s^2. Cracking at e_1 s^2 = e_cap (IR6). **Consequence:** ambient fields cannot charge a gem class (s = 1.354e-8 at 65 microtesla, 7.29e-5 at 0.35 T, both as T goes to 0; at 300 K 1.68e-8 and 9.04e-5; notes 3, errata 5); stores charge only by paid driving.

**T6 spin and shape.** E_ss = - integral [ g_chi h_s eps_ikl Q_ij d_k Q_lj + g_Q Q_ij S_ij ] dV, g_chi in J s, g_Q in J/m^3. The coupling scales as S^2, so E is bounded below (notes 4, G3). h_s = P_s . Gamma_e (1/(m^2 s)); S_ij = f (a_i a_j - delta_ij/3) + k_sigma sigma^dev_ij (ASSUMED).

**T7 doorways.** E_D = E_surg + E_pair. E_surg = K_rim L_rim, K_rim = tube tension x W (CR8), **fixed at opening**: paid once, returned as heat on closing (ASSUMED). E_pair(W) = (Phi_0M^2/(2 L_ring)) W^2 owns the whole flux energy of the ring, masked (L2); W_th is only the floor on drawable winding (errata 3); charging past I = j_c A_wire (B9), W_max = floor(L_ring j_c A_wire/Phi_0M), is heat. **Quench:** if T_ring rises above T_pair, gate (i) fails, W goes to 0 and E_pair(W) + E_surg go to heat in the ring cells through P1. **Closing by hand (errata v1.5.2):** a mage may first drain W down to W_th into a store or load, which is paid work E_pair(W) - E_pair(W_th) booked as W_d or a load; breaking the ring itself (W_th to 0, with E_surg) always releases E_pair(W_th) + E_surg as heat in the ring cells through P1, the same booking as a quench. **Gate (D5, N26), all three:** (i) T_ring < T_pair and n_s >= n_s0/2 all round (n_s0 = -a/b; the half ASSUMED); (ii) W >= W_th (A6); (iii) E_surg paid.

**T8 fuel.** Existing bodyheat books. **T9 resonators.** E_R = sum E_r, masked (L2). **Ledger lines added:** `magic_E`, `magic_split_residual`, `magic_ext_in`, `anchor_work`. Bandwidth (A5) is a source low-pass, not a term.

## 4. Dissipation M (Q >= 0 every row; joules go to the cell pool through P1)

| Id | Row | Law |
|---|---|---|
| IR1 | Pulse absorption | dJ = J (1 - exp(-alpha ds)), alpha = `magic_abs`, capped by L1; kick to the target |
| IR2 | Condensate and carriers | **Electrochemical TDGL** (Schmid; Tinkham ch. 11). eta_n = q_M phi_M + mu_n + pi_p, eta_p = 2 q_M phi_M + mu_p + 2 pi_p, n_s mu_p = Re(psi* dF_C/dpsi*) (undivided: mu_p alone is 0/0 at psi = 0 above T_pair; S_n and Q vanish smoothly as psi goes to 0), D' = 2 mu_n - mu_p = 2 eta_n - eta_p (gauge invariant). i hbar d_t psi = dF_C/dpsi* + (2 q_M phi_M + 2 pi_p) psi + i hbar Gamma_psi D' psi (M-1: the pair force is -2 n_s grad(pi_p); a boundary reservoir pays eta_n with pi_p). Pairs: d_t n_s + div(j_s)/(2 q_M) = S_n = 2 Gamma_psi n_s D'; carriers: d_t n_n + div(j_n/q_M) = -2 S_n; j_n = sigma_n (E_M - grad(mu_n + pi_p)/q_M), j_s = (2 q_M hbar/m*) Im(psi* D psi). So d_t(rho_n + rho_s) + div(j_n + j_s) = 0 exactly. **Q = 2 Gamma_psi n_s D'^2 + sigma_n abs(E_M - grad(mu_n + pi_p)/q_M)^2 >= 0** (proof: notes 2). n_n to 0: mu_n to minus infinity, pairs break |
| IR3 | Director, knots | dQ/dt = -(1/gamma_1) dE/dQ |
| IR4 | Annealing, avalanche | rate exp(-E_a/kT); burst f_burst of s_def past the cap |
| IR5 | Store write, leak, erasure | below |
| IR6 | Cracking | at e_1 s^2 > e_cap: the whole store energy to heat through P1 in the cracking store's own cells, over the crack time (O4; shards only through the ordinary fracture law; neighbours warm only by the ordinary heat laws, never as a field, errata 7) |
| IR7 | Back-reaction | P_back = R_rad abs(I)^2 (Lenz) to body pool |
| IR8 | Catalyst wear | epsilon_w >= N_A k_B T ln 2 per bit spent per mole driven |
| IR9 | Doorway drag, creep | Peierls drag b_P v per rim length (u). Creep: dPhi_t/dt = -Phi_t0 (k_B T/U_0)/(t + t_0) (Anderson-Kim, (u)); W falls in whole quanta |
| IR10 | Hiss | fluctuation-dissipation, paired with IR1, IR2 |
| IR11 | Resonator | dE_r/dt = P_in - P_rad - E_r omega_r/Q_loss - P_to_store; Q_loss = omega_r/(alpha v_g), v_g as above; P_in = P_drive/(1 + (2 Q_L delta/omega_r)^2), Q_L the loaded Q, 1/Q_L = 1/Q_loss + 1/Q_rad + Gamma_ch(delta_s)/omega_r (the store channel at its detuned rate, errata 1; Gamma_ch = 0 with no store; Q_ch and omega_store are read from the store-coupled `magic_lines` entry, errata v1.5.2), delta = detuning (reactive load, ASSUMED); P2 draws P_in/eta_b; an aim jerk detunes it: E_r dumps as heat, pulses and (if a store is coupled) the store, split by the ratio of the exits' rates (ASSUMED, OQ32, this line; errata 7) |

**IR5 store law.** B as in T5; h = B/B_c(T), B_c(T) = B_c0 (1 - T/T_c)+ (u). Target s_* = (1 - T/T_c)+^(1/2) tanh(h): odd, abs(s_*) <= 1, linear in weak fields (Dunlop and Ozdemir 1997), zero at T_c; (u). d = sign(s_* - s). Barrier E_b = E_b0 (1 - d h)^2 (exponent ASSUMED), 0 once d h >= 1; Gamma = exp(-E_b/kT)/tau_0. s' = s + theta (s_* - s)(1 - exp(-Gamma dt)), theta the largest fraction in (0,1] with Q >= 0. F is the T5 integrand; passive Q = F(s) - F(s'); with drive Q = W_d - dF. Above abs(s) = 1 the Zeeman part of dF is zero, so relaxing an overcharged cell books no field work. Overcharge comes only from W_d >= 0 and relaxes at the leak rate (ASSUMED, OQ29). W_d is given by errata 1 (SQ5 closed). Against its own sign a store is driven in two legs through s = 0 (errata v1.5.2): leg 1 erases (m F(s) to heat, nothing returned), leg 2 is ordinary W_d charging.

## 5. Ports (SI; cells are flat int64 indices; z up)

**P1 deposit.** `deposit(w, cells: int64[n], joules: float, actor=None, heat=None, debit=None, work_out=None, *, store=None) -> "work_out" | "mech_in" | "store"` (`store` approved, O7: exactly one of work_out, mech_in, store per act): joules move between the payer and `magic_E`, crediting neither book. 

**P2 fuel draw.** `draw_fuel(person, J_chem, dt) -> float` joules taken, no magic cap (Q6, Q12). `couple(person) -> (Q_M [A m, 3], P_drive [W])`, Q_M = g_M p_ref c_b g_b sigma (OQ15).

**P3 force and impulse.** `push(target: "lattice"|"mpm"|"bond", ids: int64[n], F: float64[n,3] [N] = None, J: float64[n,3] [N s] = None, *, kick: bool, debit: ("store", id)|("actor", dict)|("anchor", None)|("ext", None)) -> None`. Every push is booked by L1. Density terms: w(rho, ...) per volume gives force density -grad(Pi), Pi = rho dw/drho - w (E_C, E_S, pulse term; fixed T; the pulse's w = a_V omega with a_V proportional to rho, the packet comoving, L-1); other terms by L3. Velocity Verlet, residual to `magic_split_residual` (N32). Active pushes: one transaction, debit and waste heat.

*Doorway crossing (D13b map unchanged; N34, N35).* Traveller m, w = v_in - v_A, dv = v_B - v_A, v_out = v_B + R w; anchors J_A = m w - m dv/2, J_B = -m R w - m dv/2 (momentum closes). L1 on all three: the p.v terms cancel, leaving kinetic gain **abs(J_A)^2/(2 M_A) + abs(J_B)^2/(2 M_B)** (notes 1). The giver E_pair pays C = m g (z_B - z_A) + that. Debit C > 0: the largest integer W' <= W with E_pair(W) - E_pair(W') >= C; credit C < 0: the largest W' <= W_max with a rise <= abs(C). Refused (throttled, ASSUMED) if W' < W_th (the floor; the differences E_pair(W) - E_pair(W') are the same as before). **Held anchor:** a mover (cart, boat, ground, planet) that holds velocity by drive: the kinetic energy X = J.v + abs(J)^2/(2M) its drive removes goes to its reservoir (ground and planet: `magic_ext_in`; ASSUMED, OQ17); a negative X is paid by the reservoir. `anchor_shear(m, w, v_A, v_B, R, M_A, M_B) -> (J_A, J_B, dE_res)`.

**P4 rate multiplier.** `rate_multiplier(row_id, cells) -> float64[n]` (1.0 neutral); `bias_work(row_id, cells, W_molar [J/mol]) -> None`. f_M = exp(mu_t E_res/(k_B T)), forward and reverse alike (ASSUMED). dH, K untouched; paid bias shifts ln K_eff by W_molar/(RT); so does a pulse, by -dJ per mole/(RT). E_M capped at breakdown (B4, N22).

**I1b matter-change gate.** `matter_change(w, mask, *, mat, smass [g], fl, fvol [ml], t_in [C], extra_J [J/cell], cause, book_mass, to, replace) -> Receipt` (`src/voxel/matterchange.py`). Magic never writes `mat`, `smass`, `fl`, `fvol` directly (lint before M1). A cell holding a pulse books dJ = a d omega from the released energy: pool heat = released - dJ, and the change is refused when its affinity is below zero: an ordinary melt or freeze under a pulse, below the shifted T_m', is refused, as intended (L-2). **Adjacency:** laws read neighbours through `nbr(axis, dir, cell)`, which crosses rim faces.

## 6. MatRec magic columns (SI; `None` = does not exist, 0.0 = exists, is nothing)

Neutral = today's engine. Bucket **B** where a real material number exists (notes 6, all (u)); **A with an OPEN edge** otherwise (`magic_n`: upper edge c/v_e).

`magic_n` (1; 1.0): 1 <= n <= c/v_e. `magic_abs` (1/m; 0.0). `magic_w0` (rad/s; 0.0): air is A4. `magic_lines` ((Hz, Hz, 1, eta_w); (); the fourth entry is None unless the line is store-coupled). `magic_fabric`, `magic_grain_m` (m), `magic_stress_k` (1/Pa), `magic_ciss`, `magic_rot` (rad/m), `magic_spin` (1/m^3): all 0.0. `magic_carr` (1/m^3; None): n_c, the fixed reference (not the local N); None = no store, no condensate. With it set: `magic_moment` (J/T_M; None) m_1; `magic_e1_Jkg` (None) e_1; `magic_Tc_K` (None); `magic_leak_Eb` (J; None) E_b0; `magic_leak_tau0` (s; None); `magic_Bc0_T` (None) B_c0, default 2 e_1 rho/(m_1 n_c). `magic_cap_Jkg` (None): e_cap > e_1, read only where `magic_e1_Jkg` is set. The store's resonance lives in `magic_lines` (errata v1.5.2): a line is (f_lo, f_hi, strength, eta_w), eta_w = None for an ordinary absorbing line and eta_w in (0, 1] (u) for a **store-coupled line**, whose absorbed power is the channel's P_to_store: the fraction eta_w of it writes the store and the rest is write heat (errata 1). f_lo and f_hi are the half-maximum edges of the line: omega_store = pi (f_lo + f_hi), Q_ch = (f_lo + f_hi)/(2 (f_hi - f_lo)) (the Lorentzian of errata 1, notes 12.8). A store-coupled line is read only where `magic_e1_Jkg` is set. The v1.5.1 columns `magic_eta_w`, `magic_Q_ch` and `magic_w_store` are removed (the first folds into the line tag as well: one home for each number).

Reaction rows carry `magic_dip` (J per V_M/m, None). No living flag: helicity = electron flux x `magic_ciss`.

## 7. Constants

Lower edge = dial at least, upper = dial at most. Kind: [use] a case needs it, [A2] quietness, [G4] extreme environment. OPEN = no edge yet (notes 5). Picks are hand computed; solver run 4 (M-Lab 1) puts each inside its window. "Pending owner" = moves with an owner choice. Settled: O1-O6. ADD = beyond reply 11's list.

### Bucket A (every number (u))

**A1 g_M.** Lower [use]: ring-up 0.2-1 s (ASSUMED; C183, C169), OPEN (OQ15). Upper [A2]: leak k_x^2 g_M^4/16 pi^2 <= 1e-3 (ASSUMED, C189 scale), i.e. g_M <= 0.63/sqrt(k_x) = 63 at the k_x pick 1e-4; [G4] pump g_M <= sqrt(E_allow/E_bolt)/k_x = 100 (C146, O5: E_allow = 100 kJ). ONE-SIDED: upper 63; pick none until OQ15.
**A2 e_1 and r = e_cap/e_1, ONE-SIDED (owner O1, settled).** Lower edges only: e_1 >= 1e4 J/kg [use] (1 kJ spark, 0.1 kg gem, ASM); r >= 2 [use, G6]. **Pick e_1 = 4e5 J/kg, r = 4, e_cap = 1.6e6 J/kg** (margins 40 and 2; assumes O5(b)). No product edge, no cap on ore deposits. C146 is met by (i) no runaway: a crack releases at most the energy pumped in, as heat (P1) and fragment motion (P3), and pumps no neighbour store beyond that neighbour's own input; (ii) natural accumulation: bolt pump 100 kJ (O5(b)) x about 5 strikes a year on a peak (u) x retention 7-150 years (Neel-Arrhenius, 40-43 kT, tau_0 about 1e-9 s (u)) is at most 4-75 MJ, against e_cap M of a deposit (notes 5). Anchor: lodestones are lightning-magnetised magnetite (Wasilewski and Kletetschka 1999); random grains keep half their remanence (Stoner and Wohlfarth 1948). Information, not an edge: a 0.1 kg gem holds 40 kJ, 1.3 Q12 bursts.
**A3 eta_b.** Lower [use]: a 30 kJ burst (Q12) from a fit adult at 1.5 kW sustained within 120 s (O3 re-settled): 250 W/1.5 kW = 0.17. Upper [A2]: no fireball from a body (C26): 0.9992. Pick 0.41 (owner with reviewer, O3; margin 2.4 each side; the old pick 0.45 and edges 0.2, 0.9987 are superseded, errata 6).
**A4 omega_0,air/omega_bot = x**, omega_bot the lowest casting frequency (1 GHz, owner O6: band 1-100 GHz). Lower [use]: hum stays near field, x >= f_hum/f_bot = 1e-7 (100 Hz, O6; C188). Upper [use]: light-like, x <= 0.045 (v_g >= 0.999 c, O6; C185). In Hz: [100, 4.47e7]. Log-middle pick 67 kHz, x = 6.7e-5 (owner, O6).
**A5 f_max.** Lower [use]: casting band top 100 GHz (owner, O6) with the G6 factor 2, counted once here: 2e11 Hz; brain 30 Hz (Q2.4). Upper [A2]: k_B T_cold/h = 5.7e12 Hz (C166, N20; 275 K (u)). Log-middle pick 1.1e12 Hz (owner, O6; a factor of 28.6). Rays: the band bottom (1-6 GHz) needs a diffraction spread on M3 ray packets (O6).
**A6 W_th.** Lower [A2, G4]: above W_nat (CR12), OPEN (OQ33). Upper [use]: sqrt(2 L E_src)/Phi_0M = 1.34e13 (g_M = 1, 10 cm ring, 1 kJ; C177, C175); two more upper edges: surgery energy E_surg (CR8), OPEN, and the wire's critical current W_th <= W_max = floor(L_ring j_c A_wire/Phi_0M) (B9; errata 3, 7; illustration with (u) inputs 1e10 A/m^2, 1 mm^2, 10 cm ring, g_M = 1: 1.87e12). Pick none.
**A7 k_x** (ADD: Q5.1). Lower [use]: compass twitches (C110, C183): 1.13e-6 (u). Upper [G4]: k_x g_M <= sqrt(E_allow/1 GJ), 1e-2 at 100 kJ (owner, O5); [A2] leak 0.40. Pick 1e-4 (owner, O5; margin about 90 each side).
**A8 g_chi, g_Q** (ADD: D4.2). Lower [use]: lodestone, meditator above hiss (C161, C166); upper [A2]: sleeping bear faint (C174); both OPEN (W8). Pick none.
**A9 K p** (ADD: D1b, D12). Lower [use]: 40 k_B T/c_ret (C151; CR1, CR2), OPEN (W9). Upper [A2]: OPEN (OQ34). Pick none.
**A10 T_pair, lambda_L** (ADD: D2). Lower [use]: dead zones form where wanted (R0 T10), OPEN (W10, W10b). Upper [A2]: T_pair < 275 K (u); lambda_L <= dx. Pick none.
**A11 1/Gamma_psi, 1/gamma_1, 1/sigma_n** (ADD: D2, D12). Lower: tau >= 1 s (ASM: the ASSUMED 40-tick cadence). Upper [use]: settling-time case, OPEN (W11). Pick none.
**A12** deleted (O4): a crack is a heat dump, with no dial.

Slow bolts (C187): the cutoff route is a KNIFE; G6 rules it out. Settled (O2): the ring-up tell, slow ordinary payloads, and in M5 knots carried by matter.

### Bucket B (real inputs; values and sources in notes 6)

B1 CISS 0.2-0.6 (u). B2 body power. B3 brain current. B4 air breakdown 0.03 MV/cm. B5 retention E_b0/kT = 40; Curie 858 K. B6 k_B T ln 2. B7 planet 25-65 microtesla. B8 magnetite (u). B9 ring U_0, t_0, j_c, L_ring, b_P (u). B10 ephaptic. B11 nematic ratios (u).

### Bucket C (computed ratios, with lab step)

M-Lab 3a: CR1-CR6. M-Lab 3b: CR7-CR9, CR12 (ADD: A6, OQ33). M-Lab 4: CR10 (target below 1e-3), CR11 (ADD: Q6). Definitions: notes 5.

## 8. Tick placement and gates

`nbr()` first; Verlet half-kick; mechanics 2-6; **magic substep between 6 and ignition (7):** near field, IR11, pulses, second half-kick, pushes, P1, P2, P4, doorway crossings, store write, leak, cracking. Slow cadence 40 ticks; a hit above 0.1 of a barrier (ASSUMED) wakes its brick. **Slices (D11):** M1 contact gem; M3 near field, pulses; M2 body; M4 T6; M5 condensate, chiral; M6 P4; M7 doorways.

**Gates every slice passes:** (1) zero coupling, goldens exact. (2) `magic_E` closes each tick; every event closes by L1, heat >= 0 (notes 10). (3) G2 exploits (section 9; a closed loop means every state variable returns, coil included, errata 7). (4) Charge moves by boundary flux only; every IR row Q >= 0. (5) Passive abs(s) <= 1, through T_c too. (6) No ghosts, 3D (G3, G5, G7). (7) Lightning, magma, crust, core open nothing (G4). (8) Factor 2-10 (G6). (9) Case and mutation tests; idle world free. (10) Entropy monotone; 25 ms against 5 ms.

## Errata v1.5.1 (2026-12-02): from M-Lab 2 and reviewer reply 13

The laws above are frozen except where an item here says otherwise; every item is also edited in place where a line was wrong. Derivations: notes 12. Marks as above.

1. **W_d, paid charging of a store (reply 13 Q1; closes M-Lab 2 SQ5).** A coupled store is a resonant load channel on the resonator (IR11). With delta_s = omega_drive - omega_store and Q_ch the channel's coupled Q on resonance: **Gamma_ch(delta_s) = (omega_r/Q_ch)/(1 + (2 Q_ch delta_s/omega_r)^2)** (1/s; zero with no store). **P_to_store = Gamma_ch(delta_s) E_r.** The SAME detuned rate enters the loaded Q: **1/Q_L = 1/Q_loss + 1/Q_rad + Gamma_ch(delta_s)/omega_r**, so every joule leaving E_r by loss, radiation or the store is counted once, in one rate (the undetuned 1/Q_ch would drain E_r faster than the store receives, leaving unowned joules). Over a tick the energy leaving E_r is split in the ratio of the exit rates. Inside the store: dW_d = P_to_store dt; **dF = eta_w dW_d; Q_write = (1 - eta_w) dW_d >= 0**, deposited in the store's own cells through P1 (debit tag the store, `magic_E` reduced). The store state solves m [F(s') - F(s)] = eta_w dW_d in the driven sign direction; for a contact gem (F = e_1 s^2): **s'^2 = s^2 + eta_w dW_d/(m e_1)**, climbing past abs(s) = 1 into overcharge until IR6. A step that would pass e_cap is cut at e_cap, IR6 fires, and the undrawn remainder stays in E_r (agreed, errata v1.5.2 item 4). The IR5 leak runs alongside: saturation where **eta_w P_to_store = P_leak(s)**. Where the numbers live: the store-coupled `magic_lines` entry (eta_w tag, omega_store and Q_ch from its edges; errata v1.5.2 replaces the v1.5.1 columns `magic_eta_w`, `magic_Q_ch`, `magic_w_store`). Books: P2 draws P_in/eta_b from `stores_J`; P_in enters E_r; (1/eta_b - 1) P_in is body heat; dW_d moves inside `magic_E` (E_r to E_S eta_w dW_d, the rest to the cell pool). Closure row C37 (notes 10).
2. **Recoiling face frame (reply 13 Q2; closes SQ1).** The Fresnel split at a face of finite mass M is taken in the frame of **v_e = v + p/(2M)**, the mean of the face's velocity before and after; there its kinetic energy is unchanged, so the lossless Fresnel ratios hold exactly in that frame. Back in the lab the face gains **p.v_e = p.v + abs(p)^2/(2M)** (exact L1). p is fixed by momentum and v_e depends on p (a fixed point; the p/(2M) term is small, so it converges in a few passes). The pulse's momentum is E/v_ph in every frame. Replaces the first-order iteration in notes 4.
3. **Ring energy (reply 13 Q3; closes SQ10).** **E_pair(W) = (Phi_0M^2/(2 L_ring)) W^2** owns the whole flux energy (it replaces W^2 - W_th^2). W_th is only the floor on drawable winding. Opening pays E_pair(W_0) + E_surg. A crossing debits E_pair(W) - E_pair(W') = (Phi_0M^2/(2 L_ring))(W^2 - W'^2), unchanged, and is refused if W' < W_th. A quench (W to 0) releases E_pair(W) + E_surg as heat into the ring cells through P1: no joule is left unowned. **W_max = floor(L_ring j_c A_wire/Phi_0M)** (B9). Closing a pair by hand releases the same heat as a quench (settled, errata v1.5.2 item 3: drain to W_th first as paid work, then the break is a quench).
4. **Launch (finding D, SQ2).** Under N28 a launch never has R < 0 (u < 1, kappa >= 0 gives R = J (1 - u) + kappa J^2 > 0). A refusal for R < 0 stays in the code as a guard only; it is not a physics rule, and a test asserts it is never reached.
5. **T5 printed digits (finding A, SQ3).** The IR5 law with the gem constants (B_c0 = 4,800 T) gives, to 3 significant figures: **1.354e-8 at 65 microtesla and 7.29e-5 at 0.35 T as T goes to 0**; at 300 K 1.68e-8 and 9.04e-5 (290 K: 1.66e-8 and 8.96e-5). The old 1.4e-8 and 7.3e-5 were rounded 3.3e-2 and 1.1e-3 off. G2c reads "never above s_*(T)".
6. **O3 re-settled (reply 13 Q5).** A3: a fit adult makes a 30 kJ burst from the body alone within about 120 s at 1.5 kW sustained. **Lower 0.17** (250 W of field per 1.5 kW of fuel), **upper 0.9992**, **pick 0.41**, margin 2.4 each side (G6). A burst takes about 49 s for a fit adult (37 s trained, 2.0 kW); a palm gem still gives a 40 kJ burst at once.
7. **Smaller readings (M-Lab 2).** (a) Crack heat goes to the cracking store's own cells through P1 (O4), and reaches a neighbour only by the ordinary heat laws, never as a field (SQ7). (b) A closed loop in G2 means every state variable returns, the coil included (SQ9); with a free coil the agent's work is the coil's kinetic gain plus the change in E_X. (c) The split of E_r on an aim jerk stays ASSUMED, at the IR11 line: by the ratio of the exits' rates (loss : radiation : store), the reading M-Lab 2 used (SQ11). (d) W_max has a value (finding E, SQ6), item 3; credit headroom in G2 draws now follows from it.

**For M-Lab 2, next round.** Check W_d: closure of the three exits for any detuning; Q_write >= 0; saturation at eta_w P_to_store = P_leak; overcharge to the crack; a mutation that uses the undetuned 1/Q_ch must fail closure. Check E_pair: quench heat equals E_pair(W) + E_surg exactly, W_max from B9 inputs.

## Errata v1.5.2 (2026-12-05): from reviewer reply 14 (section 3, answers 1-4)

Each item is also edited in place where a line was wrong (T7, IR5, IR11, section 6, errata 1 and 3 above). Derivations: notes 12.8 and 12.9. No new dial in any item. The executable checks are lab/magicL/l1_toy_checks.py C10 (item 2) and the hand-close part of C7 (item 3), under `PASS_RULE_M2_addendum3_2026-12-05.txt`.

1. **The store's resonance lives in `magic_lines`.** A store-coupled line is tagged with eta_w (the fraction of absorbed power that writes the store; the rest is write heat). The columns `magic_w_store` and `magic_Q_ch` added in v1.5.1 are removed; omega_store and Q_ch are read from the line's edges (section 6). `magic_eta_w` folds into the same tag, because the tag is where eta_w lives now.
2. **Driving a store against its own sign: a two-leg reversal through s = 0.** Leg 1 (s to 0): coercive erasure dumps the old stored energy m F(s) as heat through P1 in the store's cells (Q_1 = m F(s) >= 0); nothing is returned to the resonator. Leg 2 (0 to s' in the new sign): ordinary W_d charging, m F(s') = eta_w dW_d, Q_2 = (1 - eta_w) dW_d. Closure is exact (W_d = dE_S + Q_1 + Q_2) and Q >= 0 by construction. A closed hysteresis cycle s_0, -s_1, s_0 costs fuel = heat (the loop loss is real; no gain). The IR5 barrier is a passive-relaxation law and is not read in either leg. Row C39 (notes 10).
3. **Closing a doorway ring by hand.** A mage may first drain W down to W_th into a store or load: paid work E_pair(W) - E_pair(W_m) for a target W_m >= W_th, booked as W_d or a load (a target below W_th is refused, as for a crossing). Breaking the ring itself (W_m to 0, plus E_surg) always releases the remaining floor and rim energy, E_pair(W_m) + E_surg >= E_pair(W_th) + E_surg, as heat in the ring cells through P1: the quench booking, no second mechanism. E_surg is the rim energy paid at opening and stays fixed through a drain (T7). Opening cost = drain work + break heat. Row C38 extended.
4. **A charging step that would pass e_cap** is cut at e_cap, IR6 fires, and the undrawn remainder stays in E_r (agreed, reply 14 answer 4; the ASSUMED mark of errata 1 is lifted).

## 9. Handed to M-Lab 2 (`lab/magicL/l1_toy.py`, executable)

M-1 (pi_p in j_n, Q, the pair force, reservoir). M-2 (Fresnel split at a face with v != 0). Doppler loop at v != 0. Freeze-melt loop. Doorway crossings with finite anchors (sum constant; E_pair does not rise over a closed cycle). Store write, erase and overcharge cycles. Ring quench. The cart. Reply 11's G2 exploits: waterfall, heat pump, granite loop, write-discharge, crack release, cooling lava, gem through a coil.
