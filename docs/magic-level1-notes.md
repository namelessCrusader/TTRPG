# Magic Level 1 notes, v1.5 FROZEN (2026-12-02, reply 12)

Companion to `docs/magic-level1-sheet.md` (the "sheet"). The sheet is the core; this file holds derivations, closure algebra, bound traces, sources, the nogood check, the open questions, the owner decisions and the change log. Marks: (u) unverified, ASSUMED = a gap I filled. Symbols are as in the sheet. The dipole is d, the pitch is p. Core length (wc -w, symbols and bars counted): 3,894 words at the freeze, in the round-6 change log; counting only tokens with a letter or digit it is shorter. Status: the laws are frozen; the remaining checks are executable, in M-Lab 2 (`lab/magicL/l1_toy.py`, core section 9).

Sections: 1 impulse law L1: doorway and pulses. 2 charge, energy and the second law of the condensate. 3 stores. 4 other physics (L2, L3 forms). 5 bound traces for Bucket A. 6 source notes. 7 nogood check. 8 ASSUMED list and open questions. 9 Owner decisions. 10 Closure table. 11 Change logs.

---


## 1. Impulse energy law L1: doorway (H1) and pulses (H1 of round 2)

**L1.** An impulse p to a body of mass M and velocity v changes its kinetic energy by exactly p.v + abs(p)^2/(2M) (KE' - KE = (M/2)(abs(v + p/M)^2 - abs(v)^2)). The giver's account pays it; the rest of the giver's released energy is heat >= 0 through P1; a negative rest refuses or caps the event. The doorway and the pulse events below are both instances.

**Map (D13b, unchanged).** Traveller mass m, velocity v_in. Mouth velocities v_A, v_B, relative orientation R (orthogonal). w = v_in - v_A, dv = v_B - v_A, v_out = v_B + R w. Impulses delivered to the anchors: J_A = m w - m dv/2, J_B = -m R w - m dv/2. Momentum: m (v_out - v_in) + J_A + J_B = m (v_B + R w - v_A - w) + (m w - m dv/2) - (m R w + m dv/2) = m dv - m dv = 0. Closed for any v and R.

**Energy.** Anchors are finite-mass bodies (M_A, M_B) that receive J through P3. Each gains J.v + abs(J)^2/(2M), with v its velocity before the impulse (exact for a kick):

- dKE_body = (m/2)(abs(v_out)^2 - abs(v_in)^2) = (m/2)(v_B^2 - v_A^2) + m v_B.R w - m v_A.w (abs(R w) = abs(w)).
- J_A.v_A + J_B.v_B = m w.v_A - (m/2) dv.v_A - m R w.v_B - (m/2) dv.v_B = m w.v_A - m R w.v_B - (m/2)(v_B^2 - v_A^2).
- Sum: dKE_body + J_A.v_A + J_B.v_B = 0 identically.

So the only energy left over is the quadratic recoil term:

dE_res = -(dKE_body + dKE_A + dKE_B) = **-( abs(J_A)^2/(2 M_A) + abs(J_B)^2/(2 M_B) ) <= 0.**

The total kinetic energy of traveller plus anchors rises by abs(dE_res); the crossing needs that energy. It is booked to the pair account (below). If a later split (L5) ever gave dE_res > 0 the excess goes to heat at the anchors through P1; for D13b it cannot happen, and a test asserts dE_res <= 0.

**Numerical check (run, no git).** 20,000 random draws (m 0.1-100 kg, M 1-1e4 kg, velocities up to 50 m/s, random R): the identity dE_res = -(abs(J_A)^2/2M_A + abs(J_B)^2/2M_B) holds to a relative error of 1.1e-11; momentum closes to 7e-12 N s. Script in the session scratchpad only.

**Bound.** abs(J_A), abs(J_B) <= m (abs(w) + abs(dv)/2). So abs(dE_res) <= (m^2/2)(abs(w) + abs(dv)/2)^2 (1/M_A + 1/M_B) = KE-scale x m/M. As M to infinity dE_res to 0: the old booking (traveller kinetic change = -(J_A.v_A + J_B.v_B), anchors' work in `anchor_work`). Example: m = 70 kg walking at 1.4 m/s through a stationary pair (v_A = v_B = 0, R = I): J = 98 N s per anchor; on a 1,000 kg anchor the cost is 4.8 J each; on a 10 kg cart 480 J each; on the ground it is zero to rounding. A held anchor (a mover keeps its velocity) is the infinite-mass case; the mover's J.v goes to `anchor_work`.

**Why E_pair pays, and who owns the joule (L2).** E_pair = (Phi_0M^2/(2 L_ring))(W^2 - W_th^2) is a function of the integer W: the ring's drawable flux energy above the organisation threshold (ring energy (W Phi_0M)^2/(2 L_ring); gate (ii) needs W >= W_th). It cannot be a readout of T1 and T2. A 10 cm ring is 6 cells round and W is 1e13, a phase step of order 1e13 rad per cell, far above pi, so no resolved phase carries it. It is a masked store: on the ring's cells T1 leaves out the ring's own field energy and T2 leaves out the azimuthal gradient energy (hbar^2/2m*) abs(D psi)^2 of the ring flow; the amplitude terms u_C n_s + b n_s^2/2 stay in T2 and the mutual terms with other sources stay in T1. A quantum slip W to W' then changes E_pair only, and the crossing it pays for is paid once (round-3 M4). The flux W Phi_0M and the current I = W Phi_0M/L_ring are readouts of W, not stores. E_pair is filled when the pair is opened (a debit through P1 or P3) and by descents, up to W_max where I reaches I_c = j_c A_wire (B9); more is heat.

**Draw rule (round-3 L1 fix).** A crossing costs C = m g (z_B - z_A) + abs(J_A)^2/(2 M_A) + abs(J_B)^2/(2 M_B). A debit C > 0 takes the largest integer W' <= W with E_pair(W) - E_pair(W') >= C (the smallest drop that covers C; the v1.3 text said "smallest W'", which every smaller W' satisfies). A credit C < 0 (a descent) takes the largest W' <= W_max with E_pair(W') - E_pair(W) <= abs(C). In both the surplus is heat through P1, at most one quantum, about Phi_0M^2 W/L_ring: 1e-10 J for W = 1e13, g_M = 1, 10 cm ring (u). If W' < W_th the crossing is refused (throttled in a flow to the largest payable mass, ASSUMED; the cost is quadratic in the mass of a packet). Light anchors wear the ring out (flimsy frames, D13); heavy anchors do not. It adds no rule and no dial. OQ25.

**G2 closed loops.** Let the total be 𝔈 = KE_body + KE_A + KE_B + PE_body + E_pair + sum of mover reservoirs + heat. Each crossing conserves 𝔈 exactly by L1. A single descent credits E_pair (the height toll is negative), so E_pair can rise on one crossing; over a cycle that returns the traveller to its start height the height tolls telescope and E_pair changes by the sum of the residuals, each <= 0, so E_pair does not rise over any closed cycle, and the kinetic energy gained by traveller and anchors equals the E_pair spent (gate 3 says exactly this). When E_pair reaches the threshold the next crossing is refused. Neither G2 nor N34 or N35 is broken: D13b's map is kept exactly; only the books changed.

**Held anchors (round-2 medium).** A held anchor is a mover of finite mass M (cart, boat, ground, planet) that keeps its velocity by drive. It receives J and by L1 gains kinetic energy X = J.v_A + abs(J)^2/(2M), paid by E_pair with the rest of the crossing; its drive restores v_A and removes X. Sign (stated explicitly in v1.4; v1.3's wording read the other way): the removed X is credited to the mover's reservoir (its store, its brake heat, or the planet's rotation); a negative X means the drive must add energy, and the reservoir pays it. The reservoir is the mover's own debit tag (store, actor) or, for the ground and the planet, `magic_ext_in` held as a signed, tracked total (ASSUMED, OQ17). The traveller's kinetic energy is set by the map alone, so nothing is created: the gain of a crossing between two ground points moving at different speeds comes from the planet's rotation, as for any gravity assist. Scale: a resting 70 kg traveller between ground speeds 0 and 100 m/s takes (m/2)(v_B^2 - v_A^2) = 3.5e5 J from about 2.6e29 J of rotation (u). The planet's angular momentum needs the same torque bookkeeping; it is deferred (OQ36). G2 can now be tested on any multi-pair loop with held anchors: the sum 𝔈 above, reservoirs included, is constant, and a loop with no mover difference (v_A = v_B everywhere) returns zero. The one-pair round trip is exact in the infinite-mass case.

**The round trip is exact only as M to infinity.** With finite anchors the second crossing sees v_A' = v_A + J_A/M_A and v_B' = v_B + J_B/M_B, so the traveller comes back with v_in + J_A/M_A - R^-1 J_B/M_B. The difference is the anchors' recoil. D13b's exact round trip (reply 9) is the infinite-mass statement. The perpendicular-X freedom (D13b note) leaves dE_res <= 0 and J.v unchanged, because X.dv = 0; it only adds abs(J)^2 terms, so X = 0 minimises the cost.


**1b. Pulses under L1 (round-2 high H1).** A pulse of energy J has momentum J/v_ph along k_hat. Write u = v.k_hat/v_ph for a body of mass M and velocity v, kappa = 1/(2 M v_ph^2).
- Launch. Kick on the source p = -(J/v_ph) k_hat; dKE = p.v + abs(p)^2/(2M) = J (-u + kappa J). The pulse's J is already out of the source (it left E_r or the P2 draw), so the source's own account pays R = J + dKE = J (1 - u) + kappa J^2, signed. This is not refusable: refusing would leave a pulse without its recoil. R < 0 means u > 1, a source outrunning v_ph (Cherenkov); `magic_n` <= c/v_e (N28) keeps v_ph above any body speed, and a test asserts R > 0.
- Absorption of dJ: kick p = +(dJ/v_ph) k_hat, dKE = p.v + abs(p)^2/(2M); heat = dJ - dKE = dJ (1 - u) - kappa dJ^2 >= 0 iff dJ <= 2 M v_ph^2 (1 - u). Above that dJ is capped and the rest continues as pulse. (For a 1 kg target at v_ph = c/200 the cap is 4.5e12 J; it never binds for light bodies below v_ph and is a guard.)
- Reflection (J to J', direction reversed) off a body: p = (J + J')/v_ph k_hat; energy balance J - J' = dKE = (J + J') u + kappa (J + J')^2; heat 0 (an ideal mirror). First order J'(1 + u) = J (1 - u), so J'/J = 1 - 2u.
- Doppler loop (round-2 H1). One rigid body of mass M carries source and mirror. Impulses p1 = -J/v_ph, p2 = +(J + J')/v_ph, p3 = -J'/v_ph (k_hat along the body's axis): sum zero, so the velocity returns and the three kinetic changes sum to zero (kinetic energy is a state function). Ledger: source pays R = J + dKE_1; reflection J' = J - dKE_2; absorption heat H = J' - dKE_3. Then H - R = -(dKE_1 + dKE_2 + dKE_3) = 0: the heat delivered equals the energy paid, gain zero. v1.3 debited J and left the recoil unpaid: gain p.v per cycle (3e-7 J per J at v = 100 m/s, v_ph = c; 5e-5 at n = 137). Numeric check (`m1fix/closure_r3.py`, 20,000 draws, M 1 to 1e4 kg, v_ph in {c, c/137, c/200}, abs(v) <= v_ph/2, J 1 to 1e6 J): max abs(H - R)/J = 8e-16. Real-life check: first order R/J = 1 - u and J'/J = 1 - 2u are the Doppler shift of emission (frame of the source) and of reflection off a receding mirror.
- Lens force on matter: impulse F dt on mass M at velocity v. The pulse pays F.v dt + abs(F)^2 dt^2/(2M). The first term is exactly the advective change of the ray's omega: with matter moving at v, d_t omega|_x = D_t omega - v.grad(omega), and F = (J/omega) grad(omega) gives -F.v dt = (J/omega) d_t omega|_adv dt. The quadratic term is the second-order kick energy (ASSUMED paid by the pulse; it is below the Verlet residual for dt = 25 ms and closes the event exactly). What follows the matter (comoving D_t n, D_t omega_0) is not paid by the pool: it is a term of the matter's free energy, below (round 5). Nothing is booked twice (round-2 M3).

**The pulse is part of the matter's free energy (round-5 high; replaces round 4's "the cell pool pays the comoving change", old row C16).** Round 4 booked dJ_D = J (omega_0 D_t omega_0 - omega^2 n D_t n) dt/(n^2 omega^2) as plain energy from the cell pool. Loop that broke it: an ice and water cell at T_m. Inject a pulse into liquid (source pays J), freeze (n falls from 1.33 to 1.31 (u), so omega at fixed k rises by 1.5 %: the pool gave the pulse 0.015 x J), let the pulse leave to a receiver, melt with no pulse. The receiver got 1.015 J for J paid, the 1.5 % from one reservoir at T_m. The pool's energy carries entropy and the pulse's has none, so that is a Kelvin violation.

Real physics (the ponderomotive term). The action a = J/omega is an adiabatic invariant while the medium changes slowly against 1/omega (ASSUMED). So the pulse adds E_p = a omega(n, omega_0) to the energy of the matter it sits in, and E_p belongs to that matter's free energy. Any change of the matter state Y then has the affinity A = A_0 - dE_p/dY, and the comoving change of J is dJ = a (d omega/dY) dY, the work done by or on that change. L3 states it once (core 2). Where each change is booked:
- *Phase change or reaction* (I1b, P4). The change releases E_rel (latent or reaction heat). The pulse takes dJ, the pool gets E_rel - dJ. P4 shifts ln K_eff by -dJ_mol/(RT). The change runs only if A >= 0, and its Q = A dY >= 0 (a cell holding a pulse is weighted by the pulse's overlap w <= 1 with the cell, ASSUMED). **L-3 (round 6):** the weight for dJ is the weight for the pulse's omega shift: J moves by w a d omega while omega moves by w d omega, so a = J/omega is conserved for w < 1 only if both carry the same w; one number per cell and pulse. **L-2 (round 6):** an ordinary melt or freeze below the shifted T_m' is refused under a pulse. That changes thermal behaviour only in the pulse's cells and is intended: it is the field-shifted equilibrium, not a rule added to the thermal engine.
- *Compression* (P3). Pi_p = rho d(w_p)/d rho - w_p with w_p = a_V omega(n, omega_0) per volume, N following rho (ASSUMED); n is a column and does not depend on density here (if it ever does, this term already covers it). **L-1 (round 6):** a_V is proportional to rho (the packet comoves with its matter, the total action a fixed, V = M/rho). Then Pi_p = rho (a_V/rho) omega + rho a_V omega_rho - a_V omega = rho a_V omega_rho, E_p = integral w_p dV = a omega with a fixed, and no stray w dV term appears per step. With a_V held fixed instead, dJ = a d omega and the derivative of E = wV differ by w dV per step: closed over a cycle, not per tick (gate 2).
- *Carrier and pair flux (M-1, round 6).* Flux moves matter, so it is the advective part (F.v, paid by the push). In the electrochemical potentials the pulse adds pi_p = a d omega/dN per carrier to eta_n and 2 pi_p to eta_p, so D' = 2 eta_n - eta_p is unchanged: a pulse does not drive pair conversion (N is conserved by it). The transport must use the same potential: j_n, Q and the pair force carry mu_n + pi_p, and a boundary reservoir pays eta_n including pi_p. Derivation in section 2 ("M-1").
- *E_G through eps_r = n^2.* A material change at fixed sources shifts the affinity by -dE_G/dY, paid by the change. **I-1 (round 6):** the affinity is taken at fixed free charge D: E_G = integral D^2/(2 eps_M0 eps_r) dV, so dE_G/d(eps_r) = -eps_M0 abs(E_M)^2/2 per unit eps_r. E_G has no T, so u = F and the freeze-melt argument closes it as for the pulse term.
- *Nothing else.* n is a column and N moves only by flux or compression, so no explicit time change remains. A column that adds one (a T-dependent n) must name the source of its work (the typed record or `magic_ext_in`), never the pool.

Freeze and melt at one temperature. Latent heat per cell L, entropy of fusion L/T_m, dJ = a (omega_s - omega_l) per freeze. Freezing under the pulse has A = L (T_m - T)/T_m - dJ, so it runs only below T_m' = T_m (1 - dJ/L). Energy released L: dJ to the pulse, L - dJ to the pool; entropy to the pool (L - dJ)/T minus the cell's L/T_m gives A/T >= 0. Melt with no pulse: A = -L (T_m - T)/T_m <= -dJ at T <= T_m', so it is refused unless a payer supplies at least L (T_m - T)/T_m >= dJ. The loop: source paid J_l, receiver got J_l + dJ, melt payer paid W >= dJ, pool net (L - dJ) - L T/T_m = L (T_m - T)/T_m - dJ = A >= 0, zero at T = T_m' (reversible). The payer paid W = dJ + A, so the net work out of the loop is dJ - W = -A <= 0, and the pool gains A: no heat leaves the reservoir. Numbers: For a 1 GJ pulse dJ = 0.015 x J = 1.5e7 J against L = 3.8e4 J per cell (0.115 kg x 3.34e5 J/kg): such a pulse cannot freeze a cell at all, and a cell of ice under it melts, the pulse paying: pool heat = |dJ| - L >= 0 (an absorption-like loss, Q >= 0). The v1.4 15 MJ per cycle is gone.

---

## 2. Charge, energy and the second law of the condensate (H2, entropy)

**Real-life model.** Gauge-invariant time-dependent Ginzburg-Landau theory with two-fluid charge-imbalance relaxation: Schmid 1966 (Phys. Kondens. Materie 5, 302); Gor'kov and Eliashberg 1968 (JETP 27, 328); Tinkham, *Introduction to Superconductivity*, ch. 11. Cited as the model. In it the conversion between pairs and quasi-particles is driven by the difference between the pair electrochemical potential and twice the quasi-particle one (charge-imbalance relaxation); that is the pair-carrier term used here. Every number is (u): Gamma_psi, sigma_n and the conversion time near equilibrium.

**Variables.** n_n >= 0, n_s = abs(psi)^2 (a pair is two carriers of charge q_M, charge 2 q_M), rho_n = q_M n_n, rho_s = 2 q_M n_s, N = n_n + 2 n_s. A fixed neutralising background makes the material neutral at rest. Carrier free energy (classical, ASSUMED, OQ24): f_n = k_B T n_n (ln(n_n/n_c) - 1), mu_n = k_B T ln(n_n/n_c). n_c = `magic_carr` is a fixed reference of the material (round 5: v1.4 had the local N inside the log). The local N = n_n + 2 n_s is used only in omega_0.

**Equations (round 4; replaces the v1.2 and v1.3 forms).** F_C is the free-energy functional (a = alpha(T - T_pair), b > 0, gauge-covariant gradient term). Chemical potentials: pairs n_s mu_p = Re(psi* dF_C/dpsi*) (it contains the gradient term; **round 6, IR2: it is implemented undivided**, because mu_p = Re(psi* dF_C/dpsi*)/n_s is 0/0 where psi = 0 above T_pair, so S_n = 2 Gamma_psi n_s D' and Q = 2 Gamma_psi n_s D'^2 + ... are built from n_s D' = 2 n_s mu_n - n_s mu_p and n_s D'^2 = 4 n_s mu_n^2 - 4 mu_n (n_s mu_p) + (n_s mu_p)^2/n_s; near psi = 0, dF_C/dpsi* = a psi so n_s mu_p = a n_s and the last term is a^2 n_s: all vanish smoothly with psi), carriers mu_n. Electrochemical (round 6, with the pulse potential pi_p of core L3): eta_p = 2 q_M phi_M + mu_p + 2 pi_p, eta_n = q_M phi_M + mu_n + pi_p. The affinity D' = 2 mu_n - mu_p = 2 eta_n - eta_p; phi_M cancels, so D' is gauge invariant (psi to psi e^(i chi), A_M to A_M + (hbar/2q_M) grad chi, phi_M to phi_M - (hbar/2q_M) d_t chi). The equation is a Gross-Pitaevskii flow with Schmid's relaxation toward electrochemical equilibrium of pairs and carriers:

i hbar d_t psi = dF_C/dpsi* + (2 q_M phi_M + 2 pi_p) psi + i hbar Gamma_psi D' psi, Gamma_psi >= 0 real.

Take psi*(.) and split. The reactive terms give d_t n_s = -div(j_s)/(2 q_M), j_s = (2 q_M hbar/m*) Im(psi* D psi) (since (2/hbar) Im(psi* (-(hbar^2/2m*) D^2 psi)) = -(hbar/m*) div Im(psi* D psi); local real terms drop out), and the phase obeys the Josephson relation hbar d_t theta = -eta_p (the gradient and amplitude terms are inside mu_p). The relaxation term scales psi without turning it: d_t n_s|rel = 2 Gamma_psi n_s D' = S_n, a local conversion rate. S_n > 0 when 2 mu_n > mu_p: pairs form. In equilibrium D' = 0 and psi turns at 2 eta_n/hbar, as in Tinkham ch. 11.

Balances (no remainder term): d_t n_s + div(j_s)/(2 q_M) = S_n; d_t n_n + div(j_n)/q_M = -2 S_n; j_n = sigma_n (E_M - grad(mu_n + pi_p)/q_M) + rho_n v. So d_t(rho_n + rho_s) = q_M d_t n_n + 2 q_M d_t n_s = -div(j_n) - 2 q_M S_n - div(j_s) + 2 q_M S_n = -div(j_n + j_s). Maxwell is sourced by j_n + j_s, so div J + d_t rho = 0 for every state, and N = n_n + 2 n_s changes by boundary flux only (N13, N14). In the code the two balances use the same face fluxes, so the cell sums telescope to rounding. The v1.3 definition of S_n as a continuity remainder with a separate relaxation current j_r is gone: j_r is zero, and the Laplacian part of the old relaxation is now a conversion through D' (pairs formed or broken at the place the amplitude relaxes, taking carriers from the local normal fluid, which then moves by grad(mu_n) in j_n).

**Pairing cannot draw carriers that are not there.** The step solves psi and n_n together (backward Euler, Newton). As n_n goes to 0, mu_n goes to minus infinity, D' = 2 mu_n - mu_p goes to minus infinity, and S_n = 2 Gamma_psi n_s D' goes to minus infinity: pairs break and return carriers. Forming pairs lowers n_n, which raises the affinity against it. If Newton fails the step is halved; floor n_n >= 1e-12 N (u). From n_s = 0 a seed is needed (hiss, IR10).

**Energy: E is internal energy, not free energy (round-2 high).** The v1.2 text put a(T, ...) and k_B T n_n(ln - 1) into E with the explicit cell temperature, while heat went to the pool. Then dE/dt contains (dE_C/dT + df_n/dT) dT/dt and the ledger cannot close (example: a = -a_0 (1 - T/T_pair) gives dE_C/dT = n_s a_0/T_pair, so heating a condensate cell added energy from nowhere). The fix is to split free energy F = u - T s. With a = alpha(rho, tau_w)(T - T_pair(rho, tau_w)) (linear in T, ASSUMED, OQ38):

- Entropy density s_C = -dF_C/dT = -alpha n_s. Internal energy u_C = F_C - T dF_C/dT = (a - T alpha) n_s + b n_s^2/2 + gradient term = -alpha T_pair n_s + ... No explicit T. So E_C has no explicit T and a cycle of heating and cooling at fixed psi gains or loses nothing.
- Ideal classical carriers: u_n = f_n - T df_n/dT = 0 (n_c is fixed and has no T). E_n = 0. The mixing term is pure entropy; it acts only through mu_n in g.
- Pool credit is the exact residual of E: dE_pool = W_source - d(E_C + E_G + E_S + ...).
- **Second law of IR2 (round-4 proof; round-2 M1).** Isothermal. Q is the free energy lost to the pool after the field work j.E_M is taken out: Q = -d(F_C + F_n)/dt + integral (j_s + j_n).E_M dV. Three parts. (i) Reactive flow (it changes n_s and so the local N, but F_n = integral f_n depends on n_n and the fixed n_c only, so it never moves F_n; v1.4 had N in the log, and the reactive flow then moved F_n by -(k_B T/q_M) integral (j_s + j_n).grad(n_n/N), not sign definite: round-5 M-A). Use d_t psi|react = -(i/hbar)(X + 2 q_M phi_M psi), X = dF_C/dpsi*. The X term gives Re[X*(-i X/hbar)] = 0. The phi_M term gives 2 Re[X*(-i 2 q_M phi_M psi/hbar)] = -2 q_M phi_M (2/hbar) Im(psi* X) = phi_M div(j_s), because (2/hbar) Im(psi* X) = -div(j_s)/(2 q_M). With the explicit change of A_M, dF_C/dt = integral [phi_M div(j_s) - j_s.d_t A_M] = integral j_s.E_M: pure field work (a Poynting transfer counted in E_G), no heat. (ii) Conversion at fixed phase: delta psi = Gamma_psi D' psi dt gives dF_C = mu_p S_n dt; the carriers change by -2 S_n dt, dF_n = -2 mu_n S_n dt; together -D' S_n dt = -2 Gamma_psi n_s D'^2 dt <= 0. (iii) Normal transport: dF_n = -integral mu_n div(j_n)/q_M = integral grad(mu_n).j_n/q_M; with the field work j_n.E_M the net is -integral j_n.(E_M - grad(mu_n)/q_M) = -integral sigma_n abs(E_M - grad(mu_n)/q_M)^2 with no pulse. Sum: **Q = integral [2 Gamma_psi n_s D'^2 + sigma_n abs(E_M - grad(mu_n + pi_p)/q_M)^2] dV >= 0** (the pulse part below). No cross term j_s.grad(mu_n) appears: the reactive flow moves pairs and not carriers, so n_n is untouched by it. The v1.3 cross term came from using delta n_n = -2 delta n_s as a field identity, which holds only for the local conversion S_n. Entropy: dS_pool + dS = Q/T plus the reversible latent part.
- **M-1: the pulse force on carriers (round 6).** With a pulse E_p = integral a_V omega(N) dV, so a carrier's potential gains pi_p = delta E_p/delta N = a_V d omega/dN (a pair 2 pi_p; D' = 2 eta_n - eta_p unchanged). Flux changes N, so it changes J. Build that breaks without it (round-4 sceptic): a pulse in a wire where N has a gradient, a current driven against -grad(pi_p). The pulse gains dE_p/dt = integral pi_p d_t N dV = integral grad(pi_p).j/q_M dV (by parts; boundary terms belong to the reservoir), and that is the advective work of the push. The heat is what remains of the field work: j_n.E_M - d(F_n)/dt - dE_p/dt = integral j_n.(E_M - grad(mu_n)/q_M) - grad(pi_p).j_n/q_M = integral j_n.(E_M - grad(mu_n + pi_p)/q_M) = integral sigma_n abs(E_M - grad(mu_n + pi_p)/q_M)^2 >= 0. With mu_n alone (v1.5 text as first written) the joules grad(pi_p).j/q_M are counted twice, as pulse gain and as Joule heat: a gain that repeats when the pulse leaves and the carriers relax. Pairs: the reactive flow j_s moves N too; psi carries +2 pi_p psi (a pair force -2 n_s grad(pi_p)), so F_C's field-work term gains the pulse term and the same cancellation holds. A uniform change of N by boundary flux (no gradient) changes omega_0 and J with no named payer: the reservoir that supplies carriers pays eta_n including pi_p per carrier (signed). M-Lab 2 test: pulse in a wire with an N gradient, current driven uphill; pulse, field, heat and reservoir changes sum to zero to rounding and Q >= 0.
- Latent heat = pool credit - Q_irr = -T d(s_C + s_mix) = T alpha dn_s + ...: a growing condensate gives latent heat to the pool, a melting one takes it. Total entropy: dS_pool + dS_C = -dF/T >= 0.

A nonlinear a(T) would make u_C T-dependent (a condensate heat capacity -T a_TT n_s); v1 does not use it. This replaces OQ22 (latent heat dropped).

**Quick GENERIC checks (round-2 low).** M dE/dx = 0 in every IR row because the pool credit is defined as the exact residual of E (sources and boundary flux included); the substantive check is Q >= 0 and L dS/dx = 0 (entropy unaffected by the reversible terms). IR2: second-law proof above. IR3: dE_K/dt = -(1/gamma_1) integral abs(dE_K/dQ)^2 <= 0 (gradient flow). IR5: Q = -dF >= 0 by the limiter (section 3); the source work and the field energy change are inside F. IR11: dE_r/dt = P_in - P_rad - E_r omega_r/Q_loss; P_in came from the source (fuel/Q_M), P_rad becomes pulses (J_p in E_G), the loss becomes heat: the three sum to zero. P_drive - P_in is not drawn: P2 draws P_in/eta_b (a reflected drive costs nothing; ASSUMED). IR1: the absorbed dJ goes to the pool. IR9 creep: Q = -d(Phi_t^2/(2 L_ring)) >= 0 for dPhi_t <= 0.

**Quasi-static field energy (round-2 low).** The near field is solved quasi-statically, so there is no radiation or Faraday term in the field itself; E_M = -grad phi_M - d_t A_M gets induction from the tick-to-tick change of A_M. The energy the source puts into building E_G is a debit on the source (P2 or the actor's debit tag). A collapsing field of a non-resonant source returns as heat in the source body (IR7, no energy storage in a body, ASSUMED). A resonator (T9) stores it instead.

**Consequences.** (a) omega_0^2 = q_M^2 (n_n + 2 n_s)/(eps_M0 m_c), because omega_s^2 = (2 q_M)^2 n_s/(eps_M0 m*) with m* = 2 m_c equals 2 q_M^2 n_s/(eps_M0 m_c). Pairing leaves the pulse cutoff unchanged. This is a pulse dispersion law: the pulse's own energy J_p carries the carriers' kinetic response, and no A_M^2 term for normal carriers is in E (it was not gauge invariant and doubled the Drude inertia). The condensate's London energy is the |D psi|^2 term. (b) The dielectric relaxation time eps_M0/sigma_n and 1/Gamma_psi are the two stiff rates; both are implicit.

---


## 3. Store law (H3), and what it removes

**State.** s is the signed alignment on the material axis (the axis sign is the material's reference). e_1 is the internal exchange, anisotropy and strain energy at s = 1. The Zeeman interaction -m(s).B is a T5 term (L2: one owner), with m(s) = m_1 n_c clip(s, -1, 1); the cell's own self-field is e_dm in T5 (below); T1 skips cross terms between a store's moment and fields, so nothing is counted twice. A changing prescribed B_ext does work: the explicit time derivative of E_S is booked to `magic_ext_in` (ASSUMED). For two stores the pair interaction -m_A.B_B is counted once (each cell takes half), OQ40.

**Heat sign and the limiter (with the self-field, round-2 medium).** The moment is a bound current, so its self-field and its cross energy change with s. Two parts are separated so that nothing is counted twice. The Zeeman term of T5 owns the cross energy with other sources and B_ext (T1 skips it). A cell's own self-field is the local demagnetising energy e_dm s^2 per kg in T5, e_dm = N_d mu_M0 (m_1 n_c)^2/(2 rho) with N_d = 1/3 (sphere, ASSUMED); T1 leaves out each cell's own moment self-field. For magnetite e_dm = (1/3)(1.2566e-6)(4.8e5)^2/(2 x 5200) = 9.3 J/kg, 3.6 times e_1 = 2.6 J/kg, so the sceptic's 9 J/kg is now inside the limiter and the old e_1-only limiter (which allowed steps with true Q < 0) is replaced.

The free energy of the store in the field is the T5 integrand F(s) = e_1 rho s^2 + e_dm rho clip(s)^2 - B m_1 n_c clip(s) (round-3 M5: Zeeman and e_dm both use the clipped moment; before, the Zeeman term was linear in s above 1). For abs(s) <= 1, with e_s = e_1 + e_dm, F(s) = e_s rho s^2 - B m_1 n_c s. A step s to s' with the Zeeman part of the energy changing by -B m_1 n_c (s' - s) and the rest by e_s rho (s'^2 - s^2) gives Q = F(s) - F(s'). With u = B m_1 n_c/(2 e_s rho), F = e_s rho (s - u)^2 + const, so Q >= 0 iff abs(s' - u) <= abs(s - u). theta is the largest fraction of the step that obeys this: s' is clipped into the interval between s and 2u - s. At T = 0 the weak-field target is B/B_c0 with B_c0 = 2 e_1 rho/(m_1 n_c) (Stoner-Wohlfarth, H_K = 2K/M_s); the limiter caps passive writing at 2u = B m_1 n_c/(e_s rho) = (2 e_1/e_s) B/B_c0. For magnetite 2 e_1/e_s = 0.44: demagnetisation lowers the susceptibility, as in real magnetite (chi_eff = chi/(1 + N_d chi)). For a gem class (e_1 = 4e5 J/kg, e_dm about 17 J/kg (u)) the ratio is about 2 against a target slope of 1, so the limiter is idle. No second law is needed beyond Q >= 0.

**Why tanh, and the Curie point.** Real thermoremanent magnetisation is linear in weak fields and saturates at the saturation moment (Dunlop and Ozdemir 1997). S = tanh has slope 1 at the origin and saturates at +-1; the Langevin function (slope 1/3, same saturation) is the alternative. The form is (u); no source fixes it; B_c(T) absorbs a factor of 3. Round-2 low: with B_c(T) = B_c0 (1 - T/T_c) alone, s_* tends to 1 just below T_c for any B, and 0 above, because the moment m_1 does not fall with T. The fix is the mean-field amplitude (1 - T/T_c)^(1/2) on the target (the spontaneous moment, beta = 1/2, (u); real magnetite is nearer 1/3), so s_* goes to 0 continuously at T_c. The cap abs(s_*) <= 1 holds at every T.

**Direction and barrier.** d = sign(s_* - s). A field along the motion lowers the barrier, against it raises it: E_b = E_b0 (1 - d h)^2 (Stoner-Wohlfarth: a field parallel to the moment raises the switching barrier by (1 + h)^2, an opposing field lowers it by (1 - h)^2). Cases:

- aligned field, aligned store: s_* = tanh(h) > 0. If s > s_*, d = -1 and d h < 0: barrier raised, so the store does not erase faster. It relaxes at most to s_* > 0, never to zero or beyond.
- zero field: s_* = 0, E_b = E_b0, tau = tau_0 exp(E_b0/kT) (40 kT for ten years).
- anti-aligned field above B_c: d h >= 1, E_b = 0, immediate: erases, passes zero, and relaxes to s_* < 0 (reversal).
- T >= T_c: B_c = 0; the material is a paramagnet: s_* = 0, E_b = 0 (ASSUMED, OQ31).

**Overcharge.** abs(s) > 1 needs active drive W_d >= 0 from a debit tag (dU = P_d dt - Q). The sourced moment saturates (clip), so the field does no extra work above 1; the drive pays the strain energy e_1 rho s^2. Overcharge relaxes through the same law (d = -1, aligned field raises the barrier; the rate is the leak rate; ASSUMED OQ29). Above abs(s) = 1, F = e_1 rho s^2 + const, so relaxing has Q = e_1 rho (s^2 - s'^2) >= 0 and the Zeeman part is zero: relaxing an overcharged cell books no field work beyond the real moment change (before, at 0.35 T and 5e5 A/m the unclipped term booked about 1.7e5 J/m^3 per unit of overshoot against 2e8 J/m^3 stored, with no moment change). Crossing abs(s) = 1 books only the part below 1. Cracking at abs(s) = sqrt(e_cap/e_1) > 1 is therefore reachable only by active drive.

**What it removes.** The IR5 and T5 disagreement at s > 1 (writing target now abs(s_*) <= 1; booked work uses the clipped moment). The Curie-point blow-up (F1, W7): cooling lava gets at most a saturated store. Check for lava (U inputs): 1e6 kg of magnetite at e_1 = 2.6 J/kg gives at most 2.6 MJ even at s = 1, against a 1 GJ bolt; with the field at 65 microtesla and B_c0 = 0.056 T the target is 1.2e-3 and the limiter caps it at 0.44 of that, s <= 5.1e-4, so the store is under 1 J. Near the Curie point the target is larger (about 0.03 there), but the limiter 2u = B m_1 n_c/(e_s rho) does not depend on T, so the cap s <= 5.1e-4 and the result (under 1 J) hold at every temperature. The window edges A2e.U2 and A2r.U2 and the lower edge A2r.L2 (the B7 overshoot) vanish. The guard `magic_cap_Jkg` None unless `magic_e1_Jkg` is set removes the cap-0 crack (v1.1 problem 16).

**What gems can and cannot do (a consequence of the records, not an owner choice; this was O5).** For a gem-class store at the owner's pick e_1 = 4e5 J/kg (O1, settled), rho = 3e3 kg/m^3 (u), M_s = 5e5 A/m (u, like magnetite): B_c0 = 2 e_1 rho/M_s = 4,800 T_M. The planetary field (65 microtesla) writes s = 1.4e-8. The regional energy density of Q13 (0.05 MJ/m^3, B = sqrt(2 mu_0 u) = 0.35 T) writes s = 7.3e-5 (the reply's 1e-8 to 1e-4). Passive writing cannot charge a gem class, so ambient fields cannot charge a store; stores charge only by paid driving (a caster, a machine, lightning), the regional field being the source of that driving and not a writer. The options once offered (raise the regional field to hundreds of tesla; lower e_1 until ambient writing works) break A2, G4 and reply 11's spark by their own algebra and are not options. Ordinary magnetite (e_1 = 2.6 J/kg) is four orders under the gem class.

---


## 4. Other physics fixes

**Doorway gate (D5 note 3, N26).** A flux-and-energy gate cannot satisfy G4 for strong fields (window finding F4: 88 T through a 10 cm loop at k_x = 1e-2, g_M = 1). The organisation test is a condensate ring: T_ring < T_pair, n_s >= n_s0/2 all round (n_s0 = -a/b, a < 0; the one half is ASSUMED, a margin against a half-formed ring, no record gives it), and integer winding W = (1/2 pi) closed integral of grad(theta).dl >= W_th. Lava, crust, the core and the sun have T > T_pair (T_pair < 275 K, A10) or no condensate, so no ring. The ring energy test n_kT k_B T is dropped: its bound (W >= 173) was weaker than every other edge, and a persistent condensate ring is already thermally stable (flux creep is IR9). The lower edge on W_th is now W_nat, the winding of an unorganised ring (CR12, M-Lab 3b); a bolt next to a ring that was built does not open a new doorway because it cannot make the condensate.

**T4 and T6 bounded below (G3, round-2 high).** f_LdG = a_Q S^2 - b_Q S^3 + c_Q S^4 with c_Q > 0, real nematic physics (de Gennes and Prost). Uniaxial Q = S(n n - delta/3): tr Q^2 = 2S^2/3, tr Q^3 = 2S^3/9, (d_k Q_ij)^2 = 2 S^2 (grad n)^2 at constant S, so (L/2) abs(grad Q)^2 = L S^2 g^2 (g = abs(grad n)) and K = 2 L S^2. The chiral term eps_ikl Q_ij d_k Q_lj = S^2 tau_w for uniaxial Q (expand d_k(n_l n_j) and use n_j d_k n_j = 0), tau_w = n.curl n, abs(tau_w) <= g. The v1.2 spin coupling -g_chi h_s tau_w was NOT proportional to S^2: with tau_w = g it gives a density a_Q S^2 + c_Q S^4 + L S^2 g^2 - g_chi h_s g, whose minimum over g is -(g_chi h_s)^2/(4 L S^2), unbounded as S goes to 0. The fix writes the coupling in Q, as -g_chi h_s eps_ikl Q_ij d_k Q_lj = -g_chi h_s S^2 tau_w. Total density with the chirality term (q0 L, ASSUMED factor 2 as in T4): L S^2 g^2 - kappa S^2 g, kappa = 2 q0 L + g_chi h_s (taking tau_w = g, the worst sign). Minimum over g: -kappa^2 S^2/(4L). Then density >= (a_Q - kappa^2/(4L)) S^2 - b_Q S^3 + c_Q S^4, which is bounded below by the c_Q S^4 term for any finite S (S^2, S^3 and S^4 all go to 0 as S goes to 0). So E_K + E_ss is bounded below, and no S floor is needed. The linear -g_Q Q_ij S_ij is bounded by abs(Q) <= S and loses to c_Q S^4 at large S, and it vanishes with S. The ratios a_Q : b_Q : c_Q are real nematic values (B11, 5CB, Coles 1978 (u)). The sign and factor of the chiral term stay ASSUMED (OQ30).

**No knot double count.** A knot object stands for a texture smaller than 2 dx that the grid cannot resolve. E_knot is the Frank integral of that texture (a Bucket C ratio times K p). It is never added on top of the resolved Frank energy of the same cells: cells inside the knot are masked from the resolved integral and carry no s_def. A knot that grows above 2 dx is dissolved into resolved Q_ij and E_knot is dropped for it.

**London versus Proca (round-2 medium and round-1 low).** A carrier fluid screens A_M (London) and screens phi_M (Debye-Hueckel for classical carriers, Thomas-Fermi for degenerate ones); it does not give phi_M a Proca mass. The v1.1 term eps_M0 omega_c^2 phi^2/(2 c^2) is dropped. The solve is -div(eps_r grad phi) + kappa_D^2 eps_r phi = rho_ext/eps_M0 with kappa_D^2 = q_M^2 n_n/(eps_M0 k_B T), from the carriers' response through the mixing term and solved implicitly. v1 uses the classical Debye value (Thomas-Fermi is the degenerate alternative) because no Fermi-energy column exists. That is ASSUMED (OQ24): the degenerate value needs E_F. In energy terms the A_M London term is not in T1 any more: the condensate's London energy is |D psi|^2 in T2, normal carriers are Drude (their screening of E is j_n), and the v1.2 term eps_M0 omega_c^2 |A_M|^2/2 for normal carriers was not gauge invariant and doubled the Drude inertia. Transverse pulses still obey n^2 omega^2 = omega_0^2 + c^2 k^2; the longitudinal mode is the plasma oscillation at omega_0, not a packet.

**Pulse momentum and medium work (round-2 medium).** Photon-like packets carry momentum E/v_ph (k/omega = 1/v_ph). Launch of J kicks the source by -J/v_ph through P3 (so the 490 N case is a 147 GW source, N5). Absorption dJ kicks the target by +dJ/v_ph. Energy of every kick is booked by L1 (section 1b). The ray equation with omega(x, k, t) = sqrt(omega_0^2 + c^2 k^2)/n gives, with the action J/omega conserved, force on the medium F = (J/omega) grad(omega)|_k. Differentiate n^2 omega^2 = omega_0^2 + c^2 k^2 at fixed k: omega d_x omega = (omega_0 d_x omega_0 - omega^2 n d_x n)/n^2, hence F = -J (omega^2 n grad n - omega_0 grad omega_0)/(n^2 omega^2). For omega_0 = 0 this is -J grad n/n = -eps_M0 abs(E)^2 grad(eps_r)/2 (J = eps_M0 n^2 abs(E)^2 per volume), the lens force of v1.2. The omega_0 term is the new part. If n or omega_0 changes in time, d omega/dt at fixed k and fixed place gives dJ = J (omega_0 d_t omega_0 - omega^2 n d_t n) dt/(n^2 omega^2). Round 4 split it (section 1b): the advective part from moving matter is the work of the push and is paid by the pulse. Round 5: the comoving part is not paid by the pool either; it is the pulse term of the matter's free energy, booked at the port of the change (section 1b, L3).

**Forces from E (L3; round-2 M2; affinities added in round 5).** L3: every term of E that depends on where matter is gives F = -dE/dx on that matter at fixed entropy and fixed advected quantities, through P3 under L1, and the body whose position enters the term takes the reaction. The same law for what state matter is in: a term depending on Y gives the affinity -dE/dY, added at the port that books the change of Y (pulse term: section 1b). The forms:
- *Density terms* (E_C through a(rho) and T_pair(rho); E_S): for w(rho, ...) per volume, delta E = integral (w - rho w_rho) div(xi) dV, so f = -grad(Pi), Pi = rho w_rho - w, at fixed T (the latent difference goes to the pool).
- *Store moment in a field.* E_X = -integral m(s).B dV at fixed s (fixed m, an advected quantity). Rigid translation: F = integral (m.grad)B dV = grad(m.B) outside sources (curl B = 0). Rotation of the body turns the axis: torque m x B, applied as a force couple on the body's cells (net force zero, torque equal and opposite on the source). Check: gem (0.1 kg) and coil (5 kg) as two bodies with E_X = -mu B0 exp(-r^2), velocity Verlet: energy conserved to 3e-8 relative, momentum to 1e-14 (`m1fix/closure_r3.py`). Moving a gem or magnet through a field therefore costs or gives exactly the change of E_X, and the momentum goes to the coil (or to `magic_ext_in` for a prescribed B_ext).
- *Weak-link mixing with a magnet.* E_mix contains eps_x eps_M0 c^2 B_EM.B_M; for a magnet of moment m this is eps_x m.B_M-like, so F = k_x g_M grad(m.B_M): the compass twitch (C110) is this force at the weak link.
- *Carriers in potentials.* The coupling of carriers to phi_M and A_M (rho phi_M in the electrostatic part, D = grad - i 2 q_M A_M/hbar in T2) gives the Lorentz force density rho_n E_M + j x B_M, with j = j_n + j_s. Carriers pass momentum to the lattice through the Drude drag sigma_n (ASSUMED); the work F.v on the lattice is part of j.E_M, the rest is Joule heat sigma_n abs(E_M - grad(mu_n)/q_M)^2.
- *Chiral order bound to matter.* Q_ij is carried with matter (a material label; ASSUMED, OQ39). Translating matter against its texture changes E_K; the force on matter is the divergence of the Ericksen stress, f_i = d_j sigma_ij, sigma_ij = -(dw/d(d_jQ_kl)) d_iQ_kl (de Gennes and Prost ch. 3; w the integrand of E_K and E_ss), plus Pi for the part of w that scales with rho. This replaces v1.3's "the director exchanges no momentum with matter". Relaxation of Q against matter stays IR3 (heat).
Velocity Verlet carries these; the residual goes to `magic_split_residual` (N32). E closes for moving matter as well as fixed matter.

**Doorway terms (round-2 medium).** v1 keeps E_D = E_surg + E_pair. E_surg = K_rim L_rim: the rim is a ring of W flux quanta, so K_rim = W x (tube tension per quantum, CR8, M-Lab 3b, Frank 1949 and Eshelby 1949 for the defect line tension form); L_rim from the rim cells; paid once from a debit, held as defect energy, returned as heat when the doorway is closed (ASSUMED, so no energy is lost). Round 5: E_surg is fixed at its value at opening, K_rim set by W then. Why: a quantum slip changes the flux of the ring and not the cut that was made, so E_pair alone follows W; one stored number is returned on closing, which books exactly; including a W slope would need a second draw term that E_pair already covers. **Quench.** If T_ring rises above T_pair, gate (i) fails, the condensate ring is gone: W goes to 0, E_pair goes to heat in the ring cells through P1 (Q >= 0), and E_surg returns as heat as on closing. Without this E_pair would vanish with no booking (gate 2). v1.4 covered only creep. The Peierls resistance of a gliding mouth (D5 note 4) is a drag row, not an energy term: F = b_P v per rim length, b_P (u) in B9, and only starting, stopping and turning cost (D5 note 4 point 2); heat to the mouth cells through P1. Mouth kinetic energy is the anchors' (section 1). Pocket strain (D5 note 5, C179) is not in v1: Level 0 borrows volume and the engine has no form for borrowed volume (OQ18); case C179 is deferred and listed so that the case tests skip it. I1b is used for phase or char changes only, not for pocket fills.

**Ring quantisation and creep.** Flux in the ring is W Phi_0M, W integer. Drawing energy lowers W in whole quanta (section 1). Creep (IR9) lowers W the same way: Q = -d(Phi_t^2/(2 L_ring)) = (Phi_t/L_ring) abs(dPhi_t) >= 0, with dPhi_t/dt = -Phi_t0 (k_B T/U_0)/(t + t_0) from Anderson-Kim. The v1.1 form had Phi_t in place of Phi_t0, which gives an exponential, not a logarithm. Valid while the bracket is positive; the ring fails when W falls below W_th.

**Resonators (D6, C183, C184, M1).** State E_r >= 0 per resonator. Its energy is outside T1 (unresolved mode, like pulses) and appears as T9. dE_r/dt = P_in - P_rad - E_r omega_r/Q_loss. P_rad = E_r omega_r/Q_rad is the launch law of the sheet (so Q_rad is derived, not a dial). Q_loss = omega_r/(alpha v_g) from `magic_abs` of the cavity material: the energy decays at alpha v_g with the group speed v_g = c sqrt(n^2 omega^2 - omega_0^2)/(n^2 omega) (v1.3 used c/n, which is wrong near omega_0 where v_g goes to zero and Q_loss grows without bound; for omega_0 = 0, n = 1 it is the same). Ring-up time = target stored energy over P_in (D6 note 1). Aim-lock: P_in = P_drive/(1 + (2 Q_L delta/omega_r)^2), a Lorentzian in detuning delta, with the loaded quality factor 1/Q_L = 1/Q_loss + 1/Q_rad (the width of the resonance seen by a drive; round 5); a late aim jerk shifts omega_r through the reactive load (ASSUMED, OQ32), P_in drops, and the stored E_r leaves as heat in the cavity (IR11) and as a pulse: the backfire. Loss goes to heat through P1, radiation to pulses. The drive power not delivered, P_drive - P_in, is not drawn from the fuel: P2 draws P_in/eta_b (ASSUMED). L2: E_r is a masked store; the quasi-static field of the same brick (T1) holds only the slow part below f_max, and the mode at omega_r lives in E_r alone, so the near field and E_r never both hold the same joule. The resonator needs its own state E_r because ring-up (D6 note 1, C183) and aim-lock (C184, slice M1) are about stored energy that neither the quasi-static field nor a pulse holds; its term in E is T9 and its loss in M is IR11.

**Handedness inversion (D2, C155, C171).** Pulse handedness h = +-1. A ray whose path crosses the spanning surface of a half-integer disclination loop an odd number of times has h flipped. The ray marcher keeps a parity counter against the loop list. ASSUMED (OQ27).

**Pulse launch dipole.** Electric dipole in vacuum: P = omega^4 abs(p_d)^2/(12 pi eps_0 c^3) = k omega^3 abs(p_d)^2/(12 pi eps_0 c^2). Magnetic dipole: P = mu_0 omega^4 abs(m)^2/(12 pi c^3) = k omega^3 abs(m/c)^2/(12 pi eps_0 c^2). So one formula with d = p_d (electric or current dipole, p_d = Q_M/omega for a current dipole Q_M in A m) or d = m/c. The v1.1 text used an electric dipole for a source that is a magnetic moment (coil) or a current dipole (brain). In-medium k is ASSUMED to replace omega/c (OQ5).

**Weak link and the two speeds.** The D6 preferred-frame leak into light, eps_x^2 g_M^2/(16 pi^2) (about 1e-7), is not C189's 1e-3, which is the speed split between the two branches from unequal matter (D6 note 3, REVIEW 1 Q6). The sheet keeps both as separate quantities. The split is Bucket C10 (M-Lab 4). The leak bounds g_M only under an ASSUMED threshold: it must stay below the 1e-3 scale at which C189 is invisible in-world. Nothing in the records states a tighter threshold for the leak.

**Fresnel and index.** Reflection and transmission use the complex effective index N_eff = sqrt(n^2 - omega_0^2/omega^2) + i kappa, kappa = alpha c/(2 omega) (Born and Wolf; mu_r = 1, ASSUMED). The v1.1 use of n alone ignored omega_0. **Impulse at a sharp face (round-5 M).** Every split books its impulse. Incident, reflected and transmitted pulses give p_in = J/v_1, p_R = -J_R/v_1, p_T = J_T/v_2 (k_hat along the normal; tangential k is conserved, so only the normal part moves the face). The face cells take p_face = p_in - p_R - p_T through P3 under L1, with kinetic energy p_face.v + abs(p_face)^2/(2M); energy: J = J_R + J_T + (that) + J_abs (the absorbed part, IR1). Cart check: source and glass plate on one cart of mass M_c, pulse along +x. Launch kicks the cart by -J/v_1. The plate splits it: the face (and so the cart) gets (J + J_R)/v_1 - J_T/v_2. The reflected pulse returns and is reabsorbed by the source: kick -J_R/v_1. Sum: -J/v_1 + (J + J_R)/v_1 - J_T/v_2 - J_R/v_1 = -J_T/v_2, exactly minus the momentum of the pulse that escapes: nothing more than a photon rocket, which is paid by the source's R. If J_T = 0 the net is zero. v1.4 left the face kick out and the same cart got -(J + J_R)/v_1 from fuel, a reactionless drive.

**Fresnel split at a moving face (M-2, round 6).** The split above closes momentum at v = 0 only; with the face moving at v along the normal its kinetic energy p_face.v is nonzero and the rest-frame Fresnel ratios are not the lab ones. Reviewer's case: lossless vacuum-glass n = 1.5, p_face = -0.40 J/c toward the source; a plate moving toward the pulse gets K = +0.40 J abs(v)/c while J_R + J_T = J, so J_abs = -K < 0, free energy that capping the absorption cannot repair. The fix is the same as the reflection rule (p = (J + J')/v_ph, J' = J - dK): solve in the face's rest frame and transform back. With u_1 = v.n/v_1 and u_2 = v.n/v_2 (first order, M large): momentum p_face = (J + J_R)/v_1 - J_T/v_2 and energy J - J_R - J_T = p_face v give J (1 - u_1) = J_R (1 + u_1) + J_T (1 - u_2). The three terms are the incident, reflected and transmitted energies in the face's rest frame (Doppler factors 1 - u_1, 1 + u_1, 1 - u_2), so the rest-frame split is the lossless Fresnel one: J_R (1 + u_1) = R_f J (1 - u_1), J_T (1 - u_2) = T_f J (1 - u_1), R_f + T_f = 1 (absorption, IR1, comes after). For finite M the exact kinetic term p_face.v + abs(p_face)^2/(2M) makes the pair of equations nonlinear; iterate J_R, J_T with the rest-frame ratio and the exact K until K converges (the extra term is second order, so two or three passes). The face then gets exactly the L1 term and J = J_R + J_T + K + J_abs with J_abs >= 0 by construction. The v = 0 test of round 5 (closure_r5.py, 100,000 draws) checked momentum only; the test at v != 0 (energy closes, J_abs >= 0, the reviewer's case gives J_R + J_T = J - K) is an M-Lab 2 target.

**Momentum not tracked (OQ36, round-5 low).** Two momenta have no books. (1) The field momentum integral eps_M0 E_M x B_M of the quasi-static near field: an induced E_M that kicks carriers (L3, Lorentz force) has its reaction on the source only through the L3 reaction rule, not through a field momentum term. (2) The planet's momentum and angular momentum (the ground is `magic_ext_in`). Why no closed gain loop follows: the energy of every kick is booked by L1 (p.v + abs(p)^2/(2M)), so a missing reaction momentum cannot create a joule; the ground and planet are open reservoirs of huge M (kick energy abs(p)^2/(2M) goes to zero, p.v is booked on the held-anchor rule); the quasi-static field returns to its state over any cycle, so its momentum returns to zero and nothing accumulates. What stays open is a momentum, for example the exact recoil split between a coil and the carriers it drives.

**Cherenkov.** A charge moving at v radiates in a medium of index n when v > c/n. Conduction electrons in metals move at the Fermi speed, about 1.5e6 m/s (N28): n_max = 200. Runaway electrons in lightning reach near c: air stays n = 1. For other matter, bound electrons move at alpha c = 2.2e6 m/s (Bohr speed); ASSUMED they radiate like free ones: n_max = 137 (OQ28). The 3e4 limit (bodies and ejecta at 1e4 m/s) is weaker and dropped.

**T3 energy source (round-2 L3).** E_EM is not engine state, so the change of E_mix when E_EM changes needs a payer. OQ3 is kept: ordinary electromagnetism enters as a typed current record per event (j_EM, with its source account); the work of changing E_mix is that record's work, booked by its source, signed; if the event has no record the work is booked to `magic_ext_in` (ASSUMED). E_mix is bounded below (N21). Motion of a magnet is L3.

**Rate multiplier (D3).** f_M = exp(mu_t E_res/(k_B T)) applied to forward and reverse rate alike. D3 and REVIEW 2 give only "rate x drivers". The form is the Eyring barrier shift by a transition dipole mu_t in a field E_res; ASSUMED.

**The 5 GW figure.** 490 N x c = 1.47e11 W = 147 GW. The record (Q5.5, N5) says "about 5 GW"; 5 GW is 490 N at 1.0e7 m/s. The sheet states 147 GW. The record is not edited here (OQ16).

**g_M.** g_M = q_M/e = sqrt(alpha_M/alpha_EM). Sources: Q_M = g_M p_ref c_b g_b sigma (A m); eps_x = k_x g_M; leak uses g_M^2; flux quantum Phi_0M = h/(2 g_M e). alpha_M enters nowhere else. The relation between dial A1 and A3 (W13): g_M is field-side (field per unit source); eta_b is body-side (field watts per fuel watt, fixed by how the body turns fuel into a coherent source). P_field = R_rad(g_M) abs(I)^2 and P_fuel = P_field/eta_b: the two multiply; they are distinct and not alternatives.

---

## 5. Bucket A bound traces

Direction follows the inequality on the dial: a lower edge is a value the dial must reach, an upper edge a value it must not exceed. Each edge has a kind: [use] a case needs it, [A2] quietness, [G4] extreme environment. Status: SRC cited, ASM sheet-assumed, U unverified, OPEN no edge (the question is named). "Solver" = `lab/magicL/l1_windows.py`, run 4 (v1.5 frozen, `lab/results/magicL/M1/report.md`): every pick below is inside its window (A2 has lower edges only), and the hand numbers here are synced to it. The run-1 "IR5 clamped" scenario is gone with its cause (the old IR5).

| Dial | Edge | Inequality and inputs | Value | Status | Case |
|---|---|---|---|---|---|
| A1 g_M | lower [use] | ring-up = stored energy over source power in [0.2, 1] s (ASSUMED); R_rad(g_M) needs p_ref (the casting band is now an ASSUMED default, O6) | OPEN (OQ15) | OPEN | C183, C169 |
| A1 g_M | upper [A2] | k_x^2 g_M^4/(16 pi^2) <= 1e-3, i.e. g_M <= 0.63/sqrt(k_x). Solver F5: 6.3 is this at k_x = 1e-2, which is no pick under any O5 option; at the picks k_x = 3e-5, 1e-4, 3e-4 it is 115, 63, 36. A1 is UNBOUNDED by default in sheet and solver (no edge gives one number: the lower is OPEN, the upper two read the k_x pick) | 115, 63, 36 (O5 a, b, c) | ASM (threshold) | C189 scale, D6 |
| A1 g_M | upper [G4] | pump k_x^2 g_M^2 x 1 GJ <= E_allow, g_M <= sqrt(E_allow/E_bolt)/k_x; at k_x = 1e-4, g_M = 1: 10 J; solver: 33, 100, 333 at the O5 picks (a, b, c) | OPEN (O5) | OPEN | C146 |
| A2 e_1 | lower [use] | e_1 >= E_spark/m_gem = 1 kJ/0.1 kg; with G6 margin 2 | 1e4 (2e4) | ASM (m_gem) | reply 11 spark |
| A2 e_1 | lower [use] | contact ignition: e_1 m_gem f >= q A t (weaker, 640 J/kg) | 6.4e2 | U | reply 11 |
| A2 r = e_cap/e_1 | lower [use, G6] | s_crack^2 = r >= G6 factor 2; with margin 2 | 2 (4) | SRC | G6 |
| A2 upper | none | owner decision O1: the tonne-ore product edge e_1 r M_ore <= E_bolt is gone; C146 is met by "no runaway" and the natural-accumulation check (below), neither an edge | none | settled (O1) | C146 |
| A2 pick | owner | O1: e_1 = 4e5 J/kg, r = 4, e_cap = 1.6e6 J/kg; margins 4e5/1e4 = 40 and 4/2 = 2; assumes O5(b) | 4e5, 4, 1.6e6 | ASM (owner) | |
| A3 eta_b | lower [use] | eta P_peak t_burst >= 30 kJ, P_peak <= 2.5 kW: t_burst >= 12 s even at eta = 1; 30 s needs eta >= 0.4 | OPEN (O3) | OPEN | Q12 |
| A3 eta_b | upper [A2] | field energy before the heat cap eta/(1 - eta) Q_body <= fireball | 0.9987 | U | C26, Q6 |
| A4 x = omega_0/omega_bot | lower [use] | omega_hum <= omega_0: x >= f_hum/f_bot = 100 Hz/1 MHz | 1e-4 | ASM (O6) | C188 |
| A4 x | upper [use] | v_g = c sqrt(1 - x^2) >= v_ll at the band bottom (solver F3: the reference frequency would pass a cast at the low end that crawls, so the sheet reads the band bottom): x <= 0.87 (0.5c), 0.44 (0.9c), 0.14 (0.99c), 0.045 (0.999c) | 0.14 at v_ll = 0.99 c | ASM (O6) | C185 |
| A4 pick | | log middle sqrt(1e-4 x 0.14) = 3.8e-3; omega_0,air = 2 pi x 3.8 kHz = 2.4e4 rad/s. In Hz the window is [100, 1.41e5], the solver's F3 window, middle 3756 Hz | 3.8e-3 (margins 38 and 37) | hand, solver F3 reading, pending owner (O6) | |
| A5 f_max | lower [use] | brain 1 and 30 Hz (Q2.4), 100 Hz (u, Nunez); casting band top 1 GHz with the G6 factor 2, counted once here (the solver edge 2e9 already includes it; the band-top edge is not multiplied again) | 2e9 Hz | ASM (O6); 30 Hz SRC | Q2.4 |
| A5 f_max | upper [A2] | k_B T_cold/h at 275 K | 5.7e12 Hz | U | C166, N20 |
| A5 pick | | log middle sqrt(2e9 x 5.7e12) | 1e11 Hz | hand, pending owner (O6) | |
| A6 W_th | lower [A2, G4] | W_th > W_nat of an unorganised condensate ring | OPEN (CR12, M-Lab 3b; OQ33) | OPEN | C177 |
| A6 W_th | upper [use] | sqrt(2 L E_src)/Phi_0M, L = 3.86e-7 H (10 cm ring), 1 kJ, g_M = 1 (solver 1.34e13) | 1.34e13 | U | C177, C175 |
| A6 W_th | upper [A2, G4] | surgery energy: E_surg = K_rim L_rim with K_rim = W x tube tension (CR8) must be payable (solver A6.U2); a bound only lowers the edge above | OPEN (CR8, M-Lab 3b) | OPEN | C177 |
| A6 W_th | upper [G4] | wire critical current: I = W Phi_0M/L_ring <= j_c A_wire (B9) (solver A6.U3) | OPEN (B9) | OPEN | C177 |
| A7 k_x | lower [use] | k_x >= B_ext tan(theta)/(g_M B_M), 100 kJ in a cast volume | 1.13e-6 | U | C110, C183 |
| A7 k_x | upper [G4] | k_x g_M <= sqrt(E_allow/1 GJ): 1e-2 at 100 kJ | OPEN as O5; 1e-2 if (b) | OPEN | C146 |
| A7 k_x | upper [A2] | k_x <= 4 pi sqrt(1e-3)/g_M^2 | 0.397 | ASM | C189 scale |
| A7 pick | | geometric middle of the O5(b) window [1.13e-6, 1e-2] (factors 88 and 100; solver middle 1.06e-4, the window under O5(b)) | 1e-4 | U | G6 |
| A8 g_chi, g_Q | lower [use] | lodestone and meditator above hiss; needs tau_w, S_ij normalisation | OPEN (W8) | OPEN | C161, C166 |
| A8 g_chi, g_Q | upper [A2] | sleeping bear faint | OPEN (W8) | OPEN | C174 |
| A9 K p | lower [use] | 40 k_B T/c_ret (c_ret from CR1, CR2): 1.7e-18 J at barrier/(K p) = 0.1, 1.7e-20 at 10 | OPEN (W9, 3a) | OPEN | C151 |
| A9 K p | lower [use] | lamp pulse below CR4 K q0^2 times volume | OPEN (3a) | OPEN | C152 |
| A9 K p | upper [A2] | no case bounds K p from above | OPEN (OQ34: which case says too stiff) | OPEN | |
| A10 T_pair | upper [A2] | no condensate in the coldest ordinary room, ocean or crust: T_pair < 275 K | 275 K | U | A2, C46 |
| A10 T_pair | lower [use] | what forms a dead zone where wanted (cold, twist or density) | OPEN (W10) | OPEN | R0 T10 |
| A10 lambda_L | upper [A2] | border within a cell: lambda_L <= dx (R0 T10 asks only for sharp borders; the cell is the sheet's reading) | 0.05 m | ASM | R0 T10 |
| A10 lambda_L | lower [use] | cells per screening length | OPEN (W10b) | OPEN | |
| A11 tau | lower | tau >= 40 dt = 1 s (the ASSUMED slow cadence) | 1 s | ASM | |
| A11 tau | upper [use] | settling time a case demands | OPEN (W11) | OPEN | |
| A12 f_k | deleted (O4, 2026-12-02) | a crack is a heat dump; no dial | - | - | C150, Q14 |

**Windows after the v1.5 freeze (hand computed; solver run 4 agrees).** A2 is ONE-SIDED (owner O1): e_1 >= 1e4 J/kg (spark), r >= 2 (G6); pick e_1 = 4e5, r = 4, e_cap = 1.6e6 J/kg, margins 40 and 2. A4 (band-bottom reading) [1e-4, 0.14], pick 3.8e-3. A5 [2e9, 5.7e12], pick 1e11. A7 [1.13e-6, 1e-2] under O5(b), pick 1e-4 (v1.2 picked 1e-2, the upper edge; R6.1 of the Library response gives 1e-2 to 1e-1 x g_M only if magic carriers carry ordinary charge, which they do not here, ASSUMED, O5). One-sided or open: A1 (UNBOUNDED), A3, A6, A8-A12. The passive-writing clamp (section 3) removes the B7 overshoot and lava is at most a saturated store, under 1 J at 65 microtesla.

**A2 and C146 (round 6, owner O1).** Why the old edge went: a fully charged tonne of ore was held to a bolt (1 GJ). Energy is conserved (A3) and one bolt pumps at most 100 kJ (O5(b)), so no strike charges a deposit to a bomb; C146 forbids runaway, and a release no larger than the energy put in is not runaway. Met by (i) no runaway: a crack releases at most the energy pumped in, as heat through P1 and fragment motion through P3, and pumps no neighbour store beyond that neighbour's own input; (ii) natural accumulation (information, solver section 2): stored energy at most E x rate x tau with E = 100 kJ per strike, rate about 5 a year on a peak (u), tau = tau_0 exp(40 to 43) = 7.5 to 150 years (tau_0 about 1e-9 s (u)): 3.7 to 75 MJ whatever the deposit's size, since one bolt strikes one deposit. The crack energy of a deposit is e_cap M = 1.6e6 M J, so only a deposit under 2.3 to 47 kg can ever crack from lightning (a 1 kg deposit in 3 to 4 years; under 0.06 kg in one strike), each releasing at most the 100 kJ put in; a tonne (1.6 GJ at its crack) is 21 times above the best case. Real anchor: lodestones are lightning-magnetised magnetite ore (Wasilewski and Kletetschka 1999); a random polycrystal keeps about half its saturation remanence (Stoner and Wohlfarth 1948), so the reviewer's near-zero alignment argument is not used. Information, not an edge: a 0.1 kg gem holds 40 kJ at s = 1, 1.3 Q12 bursts (O1 and O3 agree), and cracks at 160 kJ (5.3 bursts); e_1 is about 12 times under TNT (4.6 MJ/kg) and 40 times under wood (16 MJ/kg), so C10 holds.

**Bucket C definitions (moved from the sheet).** M-Lab 3a: CR1 hopfion unknotting barrier and E_knot over K p; CR2 retention barrier in kT; CR3 fusion and splitting energy over E_knot; CR4 nucleation threshold over K q0^2; CR5 f_burst and tangle cap; CR6 annealing barrier E_a/kT. M-Lab 3b: CR7 border width xi/lambda; CR8 tube tension per quantum; CR9 pinning force over tension; CR12 natural winding of an unorganised ring (ADD, from A6 and OQ33). M-Lab 4: CR10 speed split (c_M - c)/c, target below 1e-3; CR11 critical cross-branch coupling (ADD, from Q6 and D6 note 3).

**Column consistency check.** e_1 rho <= B_c0 m_1 n_c/2 holds with equality for the default B_c0 = 2 e_1 rho/(m_1 n_c). e_dm only adds to the limiter coefficient (section 3).

---


## 6. Source notes

- **Gem class versus ore.** Real magnetite: M_s = 4.8e5 A/m, K1 = 1.35e4 J/m^3 at 300 K, rho = 5.2e3 kg/m^3, so e_1 = K/rho = 2.6 J/kg, B_c0 = 2K/M_s = 0.056 T, T_c = 858 K (Dunlop and Ozdemir 1997; recalled, (u)). The gem class e_1 >= 1e4 J/kg is four orders above any real ferrimagnet.
- **Bucket B** as in the sheet. B2: Q12 section 3.3 (300 W sustained (200-400 (u)), 1-2.5 kW peak (u), fat 0.5 g/min (u)); Raichle and Gusnard 2002 (u). B3: Nunez; library 2026-11-23. B4: D3 (air 0.03 MV/cm; water and glass 0.6-10; enzyme 144 MV/cm at 2-3 angstrom). B5: library 2026-11-23 (tau_0 1e-9 to 1e-12 s (u)). B7: Q1.2, D13. B9: Anderson and Kim; Frank 1949; Eshelby 1949; U_0, t_0, j_c, L_ring (u). B10: Q2.4. B11: Coles 1978 (u).
- **G4 environments (u):** lightning 1 GJ, tens of kA, channel 3e4 K; magma 1,400 K; deep crust 275 K (u); sun's core 1.5e7 K; planet core (u).
- **I1b.** `src/voxel/matterchange.py`, signature as read from the source (R1 added `replace`). Units: `smass` grams, `fvol` ml, `t_in` degrees C, `extra_J` joules per cell. `docs/build-map.md` I1b: built; magic writers must be listed in the lint before M1.
- **Q14 and the cap.** Q14 (`docs/magic-design.md`) offered 1 MJ/kg ("chemical-like", a fireball is 900 kg) or 1e5 MJ/kg (a fireball is 9 g) and recommended 1e4-1e5 MJ/kg for the best class. That was a recommendation; no owner decision adopts it. v1.1 wrongly said it had no source. The sheet's e_1 (O1, 4e5 J/kg) is 2.5 times under Q14's chemical-like option and about 5 orders under its best class.
- **C10** says a fireball's energy is chemical and limited by the oxygen there: the cast cost is the trigger, so a gem need not hold a fireball.
- **Per-material columns (buckets, round-2 records 6).** A column is Bucket B where a real material number exists, otherwise Bucket A with an OPEN edge. B: `magic_grain_m` (real grain sizes, magnetite 0.1 to 100 micrometres (u), Dunlop and Ozdemir 1997); `magic_spin` (spin density: magnetite M_s/mu_B = 4.8e5/9.27e-24 = 5.2e28 per m^3 (u)); `magic_ciss` (B1); magnetite's store columns (B8). A with an OPEN edge: `magic_n` (upper edge c/v_e, N28; air n = 1, N27; the value is OPEN), `magic_abs`, `magic_w0`, `magic_lines`, `magic_fabric`, `magic_stress_k`, `magic_rot`, `magic_carr` and every store column of a gem class (no real material fixes them; values come from packs and stay (u) until a case fixes one).
- **B1 (CISS spin polarisation 0.2 to 0.6).** Kept (u). Recalled from reviews of chirality-induced spin selectivity in helical molecules (Naaman and Waldeck; Goehler et al., Science 331, 894, 2011), not read. Library request to file: CISS spin polarisation of helical organic molecules at 300 K by molecule class, with the measurement basis. The same request covers the other (u) inputs the solver-verifier named (library cards are needed for every (u) input in Bucket B).
- **O6 sources (casting band, hum, light-like).** Brain rhythms: Q2.4 gives 1 and 30 Hz; 100 Hz is (u, Nunez). Coil and cavity resonances: f = c/(2 L n) for a resonant length L: L = 0.15 m to 150 m at n = 1 gives 1 GHz to 1 MHz; a bound-electron medium (n = 137) is 137 times lower. Light-like: v_g = c sqrt(1 - x^2) as in A4.
- **Library R6.1.** `~/Desktop/Fun Stuff/Library/responses/2026-11-27-mark1-minimal-extensions.md`, section R6 item 1: kinetic mixing is forbidden when no particle carries both charges, and compulsory at about 1e-2 to 1e-1 x g_M at one loop if magic carriers are electrically charged (arXiv 1909.00696, as the library read it). The sheet assumes they are not (O5). "R6" elsewhere (magic-research files) is a different label.

---

## 7. Nogood check (N1-N35, yaml file order)

N1 scalar field: A_M is a vector potential, spin 1. N2 classical E medium: media are slow fields or lab boxes. N3 charge-1 condensate and N18 Alice threads: psi has charge 2. N4 chameleon: density enters only in a(T, rho, tau_w), T_pair(rho, tau_w), n, omega_0. N5 radiated push: 147 GW is stated; launch recoil is a kick on the source. N6 explicit update: rays and quasi-static solve. N7 returned catalyst: IR8, P4. N8 raw synchrony: sigma is band-limited coherence. N9 emergent light: not used. N10 vortex-charge duality: not relied on. N11, N12, N15: body source goes through the mind's ports. N13 creation of mass and N14 exact copy: N = n_n + 2 n_s changes only by boundary flux (section 2); no port creates or copies carriers. N16, N17: not relied on. N19, N22: P4 caps E_M at breakdown; closed loop on granite extracts nothing. N20 raw entropy: bandwidth, not entropy production. N21: exact C_M is not imposed (T3). N23 unconstrained adjacency, N24 link-cost ring, N25 pocket by stretching links: doorways are surgery on a fixed lattice with mouths born as one bundle; nothing is stretched; pockets and pocket strain are not in v1 (OQ18). N26: the gate is organisation (T7), no energy-density test. N27: slow-air pack by a flat huge index, so air n = 1 and a cutoff, never a huge flat n (O2). N28: top speed below fast electrons, so n <= c/v_e. N29: one speed c. N30: no climate port. N31: no sign-free Monte Carlo. N32: Verlet with a booked residual. N33: lazy hiss. N34, N35: D13b map kept exactly (section 1), finite anchors only change the books. N5: the launch recoil is booked by L1 (section 1b). L1 to L3 add no creation of mass or copy of state (N13, N14). No term violates a nogood.

---

## 8. ASSUMED items and the full open-question list

**ASSUMED (each is a gap no decision covers).** SI-analogue units (OQ1). Magic carriers carry no ordinary charge (OQ35, O5). One carrier population N shared by store and condensate (OQ23). Classical carrier statistics and Debye screening (OQ24). a(T) linear in T so E_C has no explicit T (OQ38). Electrochemical TDGL form with a real relaxation rate on the affinity (section 2). Gate margin n_s >= n_s0/2. E_surg fixed at opening and returned as heat on closing or on quench. Pulse action invariant (adiabatic) and overlap weight of a cell. Loaded Q_L in the resonance. E_pair as a masked store, its funding and the throttle (OQ25, OQ26). E_r masked. Pulse launch paid from the source's own account (OQ41). Zeeman energy owned by T5 and a store pair counted once (OQ40). Quadratic kick term of the lens force paid by the pulse. Casting band 1 MHz to 1 GHz, hum 100 Hz, light-like 0.99 c (O6). Held-anchor reservoir and sign (OQ17). Handedness parity counter (OQ27). Bound-electron Cherenkov limit n <= 137 (OQ28). Barrier exponent 2 and overcharge relaxation at the leak rate (OQ12, OQ29). Chiral sign and factor (OQ30). Amplitude (1 - T/T_c)^(1/2) and s_* = 0 at T_c (OQ31). Demagnetising factor N_d = 1/3 and local self-field (OQ37). Resonator detuning from the load and undrawn drive (OQ32). S_ij form. Director carried with matter and Ericksen force (OQ39). Light-leak threshold 1e-3 (A1). Gem 0.1 kg for the spark edge; strike rate and tau_0 in the natural-accumulation check (O1). Rate-multiplier form. In-medium k in the launch law. Brain source normalisation. B_ext prescribed. mu_r = 1. Field collapse returns as heat in a non-resonant source. Wake threshold 0.1 and the 40-tick cadence.

**Open questions (full list; owner ones are in section 9). Numbers 4, 6, 10 and 19 are unused: no question carries them.**

- OQ1 Units of magic: SI analogue with eps_M0 = eps0 and q_M = g_M e. Want in-world units?
- OQ2 Case numbers: reply 11 ties border width, tube tension and pinning to C154-C155, which are interference sensing and the handedness loop. ASSUMED R0 T10 and C147 are the deciders. Add a case or accept (records fix, not world-feel).
- OQ3 Ordinary electromagnetism has no state in the engine; the weak link needs j_EM. ASSUMED a typed current record per event, force through P3, Joule heat through P1. The record's source account is the payer of the work of a changing E_mix (T3 energy source, section 4); `magic_ext_in` if none.
- OQ5 Casting frequency band and launch. No decision fixes it. Now one owner item with an ASSUMED default and a recommendation (O6); the launch formula still uses an in-medium k (ASSUMED).
- OQ7 Planetary field: prescribed, work to `magic_ext_in`; regional depletion (C11, C28) is a later layer.
- OQ8 Magnets and Barnett spin enter through T3 as bound currents; D4 note 5 gives no time-reversal-respecting form.
- OQ9 Q_ij as the chiral grid variable; tables a(T, rho, tau_w) and E_knot from the lab boxes (REVIEW 1 Q7).
- OQ11 Carrier pair creation from nothing (R0 T6 energy-exchange portal) stays out: N13, N14. Pair-carrier interconversion is in (section 2).
- OQ12 Alternating-field erasure needs the cycle-resolved field; v1 applies the per-tick field. The forms B_c(T) linear, tanh and barrier exponent 2 are (u).
- OQ13 P1 `store` keyword and `deposit_face` touch the one-flow rule; `deposit_face` waits for D8's face node (E20). Owner approval: O7.
- OQ14 Reply 11's body power cap is realised as eta_b (dial A3, now in reply 11's own list); its living-tissue flag is replaced by metabolic electron flux times `magic_ciss` (no flags).
- OQ15 Brain source normalisation p_ref and sigma (Q2.1 gives the order only).
- OQ16 The record's 5 GW (Q5.5, N5) is 147 GW at c. Owner approval to correct the record: O7.
- OQ17 Held anchors and planetary rotation: decided in section 1 (signed reservoir, ASSUMED). Left open: the planet's angular momentum bookkeeping (OQ36).
- OQ18 Fabric axes beyond wood need a lazy axis array. Living forests (C172, C173) need a tree metabolic rate. Pocket volume (D5 note 5, C179) has no engine form; v1 omits it and C179 is deferred.
- OQ20 K and p are Bucket A here (they set the unit of the CR ratios); CONST2 lists pitch energy under C.
- OQ21 Dials and columns beyond reply 11's list, each flagged ADD in the sheet with the decision that needs it: A7 (Q5.1), A8 (D4.2), A9 (D1b, D12), A10 (D2), A11 (D2, D12), A12 (IR6, C150, Q14); columns `magic_w0` (D6), `magic_lines` (Q3.1), `magic_rot` (D4 note 1), `magic_grain_m`, `magic_stress_k` (D4), `magic_moment`, `magic_e1_Jkg`, `magic_Bc0_T`, `magic_leak_*` (Q1.1, B5), `magic_carr`. A12 cites C150 and Q14 (not Q4.1). A3 is not an addition: it is reply 11's body/brain power cap. Bucket C additions beyond reply 11's list, also ADD: CR11 (critical cross-branch coupling, from Q6 and D6 note 3) and CR12 (natural winding of an unorganised ring, from A6 and OQ33).
- OQ22 Resolved in section 2 (E is internal energy; latent heat goes to the pool).
- OQ23 One carrier population for stores and condensate (n_c = `magic_carr`, fixed; N local only in omega_0). If they differ, `magic_carr` splits.
- OQ24 Debye screening assumes classical carriers; degenerate carriers (Thomas-Fermi) need a Fermi energy column.
- OQ25 E_pair is filled by the builder at opening; the endowment for a given traffic and anchor mass is a design number that follows from section 1.
- OQ26 Throttling a refused flow is ASSUMED; the alternative is to refuse whole packets.
- OQ27 Handedness flip by parity of crossings of a disclination loop's spanning surface.
- OQ28 Bound-electron Cherenkov limit n <= 137 assumes they radiate like free electrons.
- OQ29 Overcharge relaxation rate: the leak rate is slow for a strained store. A strain-lowered barrier is the alternative.
- OQ30 Sign and factor of the chiral Q-tensor term.
- OQ31 Store at and above T_c: s_* = 0, amplitude (1 - T/T_c)^(1/2) (u; real magnetite nearer 1/3).
- OQ32 Detuning of a resonator by its load.
- OQ33 W_nat, the natural winding of an unorganised condensate ring: M-Lab 3b (CR12).
- OQ34 Which case bounds K p from above (A9 upper edge)? No record says; ask or leave one-sided.
- OQ35 Do magic carriers carry ordinary charge (R6.1)? ASSUMED no. If yes, k_x is pinned to 1e-2 to 1e-1 x g_M (O5).
- OQ36 Torque and angular momentum bookkeeping for a planet-held anchor, and the field momentum E x B of the near field (round 5: named, no closed gain loop, notes 4).
- OQ37 Self-field as a local e_dm term (N_d = 1/3) instead of a resolved demag solve; shape dependence for non-spherical stores.
- OQ38 a(T) linear in T. A nonlinear form adds a condensate heat capacity to E_C.
- OQ39 Q_ij carried with matter (so the Ericksen stress acts on matter) against a director that is only a field. Needed by L3; the torque of the director on the lattice is IR3 (heat).
- OQ40 Zeeman energy is a T5 term and T1 skips cross terms of a store's moment; a pair of stores counts -m_A.B_B once. The alternative is a resolved demagnetising solve (OQ37).
- OQ41 A pulse launch is paid from the source's own account (R = J + p.v + p^2/2M, signed), never refused; absorption and doorways are refused or capped.
- W2 and the A1 bolt edge: what counts as a runaway (O5).
- W5a light-like speed, W5b casting band, W5c hum frequency: ASSUMED defaults and one owner item (O6). W8 tau_w and S_ij normalisation (A8). W9 c_ret from M-Lab 3a (A9). W10 dead-zone formation, W10b cells per screening length (A10). W11 settling time (A11).

Settled, not asked: M-Lab 2 stays. Reply 11 names it after M-Lab 1, CONST2 keeps it before M1-M3 and M7, and reply 10's "a step that exports no constant is cut" predates reply 11. Its products are the closure and exploit gates of sheet section 8. The slow-air cutoff pack is a G6 knife (window width 5.4e-14 in omega_0/omega, a pulse of at least 49 minutes at 1 GHz) and the records forbid knife edges, so it is not offered as an option (O2).

---

## 9. Owner decisions

Only world-feel dials, conflicts between decisions, and approvals the records ask for; nothing that physics or the records settle. No open items: O1-O7 are settled. **Settled: O2 (slow bolts), O3 (body burst time), O4 (cracked store, no dial), 2026-12-02; see their items below. Settled: O1 (gem energy class), 2026-12-02, owner with reviewer 12:** e_1 = 4e5 J/kg, r = 4, e_cap = 1.6e6 J/kg, no cap on ore deposits, assumes O5(b); record O1 in `docs/magic-records.yaml`, text in `docs/magic-science.md`; see notes 5. Numbers changed in v1.4: old O1 and O4 are now O1; old O6 is O4; old O7 is O5; old O8 is O7; old O5 is removed (a consequence, notes 3); O6 is new.

**O2. Slow bolts (C187).** The cutoff pack in air is a G6 knife, which the records forbid, so only a world choice remains.
- (a) Crawling bolts exist only as self-bound massive packets (C186, D6); air keeps n = 1 and a small omega_0 for hums (C188).
- (b) No crawling bolts; C187 is dropped from the case list.
- **SETTLED 2026-12-02: (a)** (record O2). Slow, dodgeable magic comes from the ring-up tell (IR11, C183), slow ordinary payloads (P3, P1, MPM), and in M5 self-bound packets. Both magic sectors are overdamped here (IR3, IR2), so a thrown knot rides a carrier (Q_ij is carried with matter, L3) and has its carrier's mass and drag; M-Lab 3a checks it stays bound. C187 revised.

**O3. How long a 30 kJ burst may take (Q12).** Even eta_b = 1 at 2.5 kW needs at least 12 s.
- (a) About 10 s: impossible without a store.
- (b) About 30 s: eta_b >= 0.4 at 2.5 kW.
- (c) About 60 s: eta_b >= 0.2.
- **SETTLED 2026-12-02: (c)** (record O3). (b) leaves a margin of 1.6, below G6's 2. eta_b in [0.2, 1.0], pick 0.45 (margin 2.2 each side); a burst in about 27 s at full effort; a palm gem holds a burst (O1).

**O4. Violence of a cracked gem (A12, f_k).** Q14 says only that overdriving "cracks it".
- (a) f_k = 0.1: mostly heat.
- (b) f_k = 0.3: brittle-fracture scale (u).
- (c) f_k = 0.5 to 1: a blast.
- **SETTLED 2026-12-02: (d), no dial** (record O4). A12 is deleted. A crack dumps the whole store energy as heat through P1 into the store's cells over the crack time. A snapping crystal can move shards only with its elastic strain energy at fracture (about 0.03-1.4 kJ/kg, f_k about 1e-3), so (a)-(c) were explosive fractions a crystal cannot have. Shards wait for an ordinary sudden-heating fracture law; the air pop waits for the gas-flow law.

**O5. What a 1 GJ bolt may pump into the magic field, and whether carriers carry ordinary charge (A1, A7, OQ35).** The pump is k_x^2 g_M^2 x 1 GJ. Allowed energy E_allow bounds k_x g_M by sqrt(E_allow/1 GJ); the pick is the geometric middle of [1.1e-6/g_M, that bound] (G6).
- (a) Under 1 kJ: k_x g_M <= 1e-3; at g_M = 1 pick k_x = 3e-5.
- (b) Under 100 kJ (a top spark): k_x g_M <= 1e-2; pick k_x = 1e-4.
- (c) Under 10 MJ: k_x g_M <= 0.1; pick k_x = 3e-4.
- Carriers: neutral (recommended) leaves k_x free. Charged (R6.1) pins k_x to 1e-2 to 1e-1 x g_M, which needs (c); k_x = 3e-2 then sits a factor 3 inside both ends of the pin.
- Recommendation: (b) with neutral carriers. C29 says thunderstorms make casting easier, which asks for a visible but small effect.
- **SETTLED 2026-12-02: (b) with neutral carriers** (record O5). E_allow = 100 kJ; k_x window [1.13e-6, 1e-2], pick 1e-4; A1 upper edge 63 at the pick (leak), pump edge 100.

**O6. Casting band, light-like speed and hum frequency (A1, A4, A5; OQ5, W5a to W5c).** No record fixes these; they are world feel. Sources (notes 6): brain rhythms 1 and 30 Hz (Q2.4), 100 Hz (u); a resonant length 0.15 m to 150 m gives 1 GHz to 1 MHz (c/2L, n = 1). Each option sets A4's window [f_hum/f_bot, sqrt(1 - (v_ll/c)^2)], x read at the band bottom (solver F3) and A5's lower edge (band top x 2). The default is ASSUMED.
- (a) Band 1 MHz to 1 GHz (centre 100 MHz), hum 100 Hz, light-like 0.99 c. A4 window [1e-4, 0.14] (100 Hz to 141 kHz), pick 3.8e-3 (omega_0,air 3.8 kHz); A5 window [2e9, 5.7e12], pick 1e11 Hz. Metre-scale coils and cavities.
- (b) Band 1 kHz to 1 MHz (centre 100 kHz), hum 100 Hz, light-like 0.9 c. A4 [0.1, 0.44] (100 to 436 Hz), pick 0.21 (209 Hz), NARROW: a factor 4.4, margin 2.1 each side; A5 [2e6, 5.7e12], pick 3.4e9 Hz. Kilometre wavelengths, big apparatus.
- (c) Band 1 to 100 GHz (centre 10 GHz), hum 100 Hz, light-like 0.999 c. A4 [1e-7, 0.045] (100 Hz to 44.7 MHz), pick 6.7e-5 (67 kHz); A5 [2e11, 5.7e12], pick 1.1e12 Hz. Centimetre cavities.
- Recommendation: (a). It matches the brain rhythms and metre-scale cavities and keeps bolts light-like without a knife edge.
- **SETTLED 2026-12-02: (c)** (record O6). The recommendation (a) is withdrawn: its brain-rhythm reason does not hold (the brain modulates at 1-30 Hz under every option), and it missed aim (beam spread about 1.22 lambda/D: only (c) lets a hand-sized emitter aim), gems as natural resonators (c/(2 n L) about 2-10 GHz), and ray validity (rays need lambda small against objects; 1-6 GHz is a mixed regime needing a diffraction spread). A4 pick 6.7e-5 (67 kHz), A5 pick 1.1e12 Hz.

**O7. Approvals the records ask for.**
- (a) P1 `store` keyword (OQ13): it touches the one-flow rule. Approve, or route store credit through a debit tag on the existing `deposit`.
- (b) Correct the record's "about 5 GW" (Q5.5, N5) to 147 GW at c, or state a speed (5 GW is 490 N at 1e7 m/s) (OQ16).
- Recommendation: approve (a); correct the record in (b) to 147 GW at c.
- **SETTLED 2026-12-02: both approved** (record O7). The records now say 147 GW at c (74 GW reflected).

---

## 10. Closure table (v1.5, one row per port call and per event)

Notation: K = kinetic energy of a body, dK = p.v + abs(p)^2/(2M) (L1); Pool = cell heat store; PE = m g dz; "payer" = the debit tag (actor, store, anchor, ext). Every row sums to zero by construction of L1 or by "pool credit = exact residual of E"; the substantive check is the last column, the heat sign. Rows C1 to C11 are port calls, C12 to C19 pulses, fields and resonators, C20 to C34 the dissipation rows and forces.

| Id | Event | dE of each party | Sum | Heat |
|---|---|---|---|---|
| C1 | P1 deposit, heat | payer -J; Pool +J | 0 | J >= 0 |
| C2 | P1 deposit, work_out or mech_in | payer -J; mech book (a body's K) +J_w; Pool +(J - J_w) | 0 | J - J_w >= 0 |
| C3 | P1 deposit, `store` | payer -J; `magic_E` +J; heat and mech books 0 | 0 | 0 |
| C4 | P2 draw_fuel | fuel -P_in dt/eta_b; E_r +P_in dt; body Pool +(1/eta_b - 1) P_in dt | 0 | >= 0 (eta_b <= 1) |
| C5 | P3 active push | payer -(dK + H); body +dK; Pool +H | 0 | H >= 0, else the push is capped |
| C6 | P3 conservative force (Pi, L3) | E term -dK; body +dK; Verlet residual to `magic_split_residual` | 0 plus the booked residual | 0 |
| C7 | P3 doorway crossing | E_pair -C' (whole quanta); traveller dK_t; anchors dK_A, dK_B; PE m g dz; Pool +h. Sum dK_t + dK_A + dK_B = abs(J_A)^2/(2M_A) + abs(J_B)^2/(2M_B) (p.v terms cancel), so C = m g dz + that, C' = C + h | 0 | h = rounding surplus >= 0; refused if W' < W_th |
| C8 | P3 held anchor | as C7, anchors kicked by X = J.v + abs(J)^2/(2M); drive removes X: mover K net 0, reservoir +X (signed); infinite M: X = J.v | 0 | h >= 0 |
| C9 | P4 bias_work | payer -W; cells +W through the I1b receipt (dH, K untouched) | 0 | W >= 0 |
| C10 | I1b matter_change | payer -extra_J; cells heat +extra_J; mass book closes | 0 | >= 0 |
| C11 | anchor_shear, flow shear | per unit mass as C7 (m_dot abs(dv)/2 per mouth) | 0 | h >= 0 |
| C12 | Pulse launch | source account -R; pulse (J_p in T1) +J; source K +(R - J) | 0 | 0 (R signed, never refused) |
| C13 | Reflection | pulse -(J - J'); body K +(J - J') | 0 | 0 |
| C14 | Absorption (IR1) | pulse -dJ; target K +dK; Pool +(dJ - dK) | 0 | dJ - dK >= 0, else dJ capped |
| C15 | Lens force on matter | pulse -(F.v dt + abs(F)^2 dt^2/(2M)); matter K + same | 0 | 0 |
| C16 | Matter change under a pulse (I1b, P4, Pi; replaces the pool-paid comoving row) | change releases E_rel; pulse +dJ = a d omega (signed); Pool +(E_rel - dJ); no pool payment | 0 | affinity A = A_0 - dE_p/dY >= 0 or the change is refused; Q = A dY >= 0 |
| C17 | Doppler loop C12 + C13 + C14 | source -R; body K net 0; Pool +H, H = R | 0 | H - R = 0, gain zero |
| C18 | Field build-up, source field | source -dE_G; E_G +dE_G. Collapse of a non-resonant field: E_G -dE_G; source Pool +dE_G | 0 | 0; collapse >= 0 |
| C19 | Resonator IR11 | source -P_in dt (P2); E_r +(P_in - P_rad - E_r omega_r/Q_loss) dt; pulses +P_rad dt; Pool +E_r omega_r dt/Q_loss | 0 | >= 0 |
| C20 | IR2 condensate and carriers | E_C +dE_C; E_G -integral(j_s + j_n).E_M dt (field work); Pool +(Q dt + latent), latent = reversible T dS | 0 | Q = 2 Gamma_psi n_s D'^2 + sigma_n abs(E_M - grad(mu_n)/q_M)^2 >= 0 |
| C21 | IR3 director, knots | E_K -abs(dE_K/dQ)^2 dt/gamma_1; Pool + same | 0 | >= 0 |
| C22 | IR4 annealing, avalanche | s_def or E_K -e; Pool +e | 0 | >= 0 |
| C23 | IR5 passive write or leak | E_S -Q (Zeeman, strain, e_dm parts, all on clip(s)); Pool +Q; no source work at fixed B | 0 | Q = F(s) - F(s') >= 0 by the limiter |
| C24 | IR5 driven write; changing B_ext | payer -W_d; E_S +dF; Pool +(W_d - dF). B_ext(t): `magic_ext_in` -dt d_t E_S; E_S + same | 0 | W_d - dF >= 0 |
| C25 | IR6 cracking (O4) | E_S -e; Pool +e through P1 in the store's cells | 0 | e >= 0 |
| C26 | IR7 back-reaction | source -P_back dt; Pool + same | 0 | >= 0 |
| C27 | IR8 catalyst wear | payer -epsilon_w per bit; Pool + same | 0 | >= 0 |
| C28 | IR9 drag, creep | drag: anchor K -b_P v^2 dt; Pool + same. Creep: E_pair -(Phi_t/L_ring) abs(dPhi_t); Pool + same | 0 | >= 0 |
| C29 | IR10 hiss | Pool and a mode exchange e at detailed balance | 0 | mean zero at equal T |
| C30 | L3 store moment in a field (gem dragged through a coil) | E_X -d(m.B); gem K +F.dx; coil K +reaction | 0 | 0 |
| C31 | L3 Lorentz force with Drude drag | E_G -j.E_M dt; lattice K +F.v dt; Pool +Joule | 0 | sigma_n abs(E_M - grad(mu_n)/q_M)^2 >= 0 |
| C32 | L3 Ericksen force | E_K -dK; matter K +dK | 0 | 0 |
| C33 | T7 E_surg open, close | open: payer -E_surg; E_D +E_surg. Close: E_D -E_surg; Pool +E_surg | 0 | close: >= 0 |
| C35 | Fresnel split at a sharp face, moving face included (M-2) | pulse -J; J_R, J_T pulses + (solved in the face's rest frame, transformed back); face cells K +(p_face.v + abs(p_face)^2/(2M)), p_face = p_in - p_R - p_T; Pool +J_abs | 0 | J_abs >= 0 (IR1) by construction at any v |
| C36 | Carrier and pair flux under a pulse (M-1) | field work j.E_M; pulse +pi_p d_t N (advective push); F_n, F_C change; Pool +Q; a boundary reservoir pays eta_n including pi_p | 0 | sigma_n abs(E_M - grad(mu_n + pi_p)/q_M)^2 + 2 Gamma_psi n_s D'^2 >= 0 |
| C34 | T3 E_mix change | typed EM record's source (or `magic_ext_in`) -dE_mix; E_mix +dE_mix | 0 | 0 |

**Numeric check** (`/home/nisargparikh/.cache/mark1-build/m1fix/closure_r3.py`, run through `cap.sh` and `lab.lock`). Doorway (C7): 20,000 random draws (m 0.1 to 100 kg, M 1 to 1e4 kg, velocities to 50 m/s, random rotation R, dz +-5 m, random quantum size and W): momentum closes to 1e-7, total kinetic gain equals the quadratic term to a relative 2e-11, 19,792 crossings paid (every one closes to 1e-6 with heat >= 0; minimum 0.07 in the test's units) and 208 refused (W' < W_th). Doppler loop (C17): 20,000 draws, max abs(H - R)/J = 8e-16. Reflection at v = 100 m/s, v_ph = c: J'/J = 0.99999933333, first order 1 - 2u = 0.99999933333; R/J = 1 - u. Gem and coil (C30): energy drift 3e-8 relative, momentum 1e-14. Round 5 (`m1fix/closure_r5.py`, via `cap.sh` and `lab.lock`): freeze-melt loop under a pulse (C16), 74,724 accepted draws of T_m, L, J, omega_s/omega_l, T: energy sums to 0, pool entropy change >= 0, net work out <= 0 (maximum -8e-3 J, never positive). Fresnel cart (C35), 100,000 draws of J, R, T, v_2: cart impulse + escaping momentum = 0 to 4e-16 relative.

---

## 11. Change logs

### Round 6 (v1.5 freeze, reply 12), final edit pass

Owner decision O1 (settled 2026-12-02):
O1. e_1 = 4e5 J/kg, r = 4, e_cap = 1.6e6 J/kg, no cap on ore deposits (assumes O5(b)). Core A2: lower edges only (e_1 >= 1e4, r >= 2), ONE-SIDED, margins 40 and 2; C146 met by no runaway and the natural-accumulation check (3.7 to 75 MJ against e_cap M; crossover deposit 2.3 to 47 kg); the 0.1 kg gem holds 40 kJ, 1.3 Q12 bursts. O1 moved from the open owner list (notes 9) to a Settled line; old picks (3.7e4, 7.4, 2.7e5) replaced in core T5 (ambient s = 1.4e-8 and 7.3e-5), notes 3, notes 5, ASSUMED list. Recorded in `docs/magic-records.yaml`. Solver run 4: product edge and O1 options removed, natural-accumulation table added, 69 tests.

Reviewer reply 12:
IR2. n_s mu_p = Re(psi* dF_C/dpsi*) is implemented undivided (mu_p alone is 0/0 at psi = 0 above T_pair); S_n and Q vanish smoothly (core IR2; notes 2).
A4 and f_cast_ref. The solver already read the band bottom (3.8e-3, 0.21, 6.7e-5, run 3); the dead input f_cast_ref is deleted, so sheet and solver agree.

Physics sceptic, round 4:
M-1. [medium] Pulse force on carriers missing from the IR2 transport: mu_n + pi_p in j_n, Q and the pair force (psi carries 2 pi_p); a boundary reservoir pays eta_n including pi_p (core IR2, L3; notes 1b and 2; closure C36). M-Lab 2 test.
M-2. [medium] Fresnel split at a moving face had no energy rule: solved in the face's rest frame and transformed back, J_R and J_T by energy and momentum like the reflection rule; the face gets exactly the L1 term (core 2; notes 4; C35). M-Lab 2 test at v != 0.
L-1. [low] Pi_p for compression: a_V proportional to rho (core P3; notes 1b).
L-2. [low] An ordinary melt or freeze under a pulse below the shifted T_m' is refused, intended (core I1b; notes 1b).
L-3. [low] One overlap weight for dJ and for the omega shift (core L3; notes 1b).
I-1. [info] E_G's affinity at fixed free charge D (core T1; notes 1b).

Solver lows and records:
check_other cites N28 (n <= c/v_e). A1 is UNBOUNDED in sheet and solver (reason in core A1). Stale version labels refreshed (test docstring, notes 5 intro, A7 pick). A4p's verdict is labelled "route is a G6 knife in spectral width (F9)".

Freeze: core status line "v1.5 FROZEN 2026-12-02 (reply 12)"; core section 9 "Handed to M-Lab 2" lists the executable checks (M-1, M-2, Doppler loop at v != 0, freeze-melt loop, doorway crossings with finite anchors, store write, erase and overcharge cycles, ring quench, the cart, the G2 exploits of reply 11). Core length 3,894 words (wc -w).

### Round 5 (v1.4 to v1.5), one line per round-3 problem and solver finding

Class fix: round 4's comoving change paid by the pool was an energy with entropy given to a pulse that has none. Round 5 puts the pulse into the matter's free energy (ponderomotive, action invariant) and books it at the port of the change; L3 now covers affinities as well as forces (core 2; notes 1b).

Physics sceptic, round 3:
H-A. [high] Freeze-melt cycle at T_m turns one reservoir's heat into pulse energy (C16): fixed. The comoving dJ = a d omega is work done by or on the matter change, a term of its affinity (I1b gate, P4 rate and K_eff, P3 Pi); a transition under a pulse sees T_m' = T_m (1 - dJ/L); the loop at one T nets zero (work out -A <= 0, pool +A; 74,724 draws, never positive). "Cell pool pays" wording removed for the comoving part. No explicit time change of the medium remains (n a column; N moves by flux or compression); a future one must name its source. L3 extended (affinity), not a pulse patch (notes 1b, 4, 10 C16).
M-A. [medium] IR2 proof used f_n(n_n, N local): f_n = k_B T n_n (ln(n_n/n_c) - 1) with the fixed reference n_c = `magic_carr`, mu_n = k_B T ln(n_n/n_c); the local N = n_n + 2 n_s is only in omega_0. Sheet 1 and sheet 6 now agree. The reactive flow moves n_s only, so it never moves F_n, and Q >= 0 is proved as written (notes 2). With a pulse the pulse term cancels in D' (a pair holds two carriers).
M-B. [medium] Fresnel split had no stated impulse: every split books p_in - p_R - p_T to the face cells through P3 under L1, tangential k kept; the cart with source and plate gets -J_T/v_2 (the momentum of the escaping pulse), no self-thrust (notes 4, C35; 100,000 draws to 4e-16).
L-A. [low] IR11 Q: the Lorentzian uses the loaded Q_L, 1/Q_L = 1/Q_loss + 1/Q_rad.
L-B. [low] E_surg: fixed at opening (a slip changes the flux, not the cut; one stored number returns exactly); the W slope is not added to the draw.
L-C. [low] Ring quench (T_ring > T_pair): W to 0, E_pair to heat through P1, E_surg to heat as on closing (core T7; notes 4).
L-D. [low] Near-field momentum E x B and planet momentum (OQ36) named as open, with why no closed gain loop follows (core 3 "Open"; notes 4).
I-A. [info] Electrostriction: the Helmholtz lens term only, as before; the pulse term in Pi now covers a density-dependent n or omega_0 if one is added.

Records sceptic, round 3:
R-med. N27 and N28 swapped: air n = 1 is N27 (no flat huge index; use a cutoff), n <= c/v_e is N28. Fixed in core 2 (Launch, Dispersion), notes 1b, 6 and 7.
R-low 1. A1 lower edge (ring-up 0.2-1 s) tagged ASSUMED (the records give energy over power, not the numbers).
R-low 2. Core word count: 3,742 by wc -w (symbols and bars counted); the notes header points here.
R-info. O1(c) ore limit 125 kg rests on M_ore = 1e3 kg ASM: unchanged; it is why (c) is not recommended.

Solver run 2 findings (`lab/results/magicL/M1/report.md`):
F3. A4's light-like edge: the sheet reads the band bottom (the conservative reading: every casting frequency must be light-like, and omega_0/omega is largest at the bottom). A4 is now x = omega_0/omega_bot; window in Hz [100, 1.41e5], pick 3.8 kHz, x = 3.8e-3, margins 38 and 37 under O6(a); (b) is NARROW (factor 4.4); (c) [100 Hz, 44.7 MHz], pick 67 kHz. The solver's A4 edges need the same reading (see the return).
F4. A6's two further upper edges, surgery energy E_surg (CR8) and wire critical current (B9), listed as OPEN in core A6 and notes 5.
F5. g_M <= 6.3 no longer quoted. The leak edge is g_M <= 0.63/sqrt(k_x): 115, 63, 36 at the O5 picks (3e-5, 1e-4, 3e-4).
Sync. Notes 5 hand numbers brought to solver run 2: A1 upper, A4 reading, A6 upper 1.34e13, A7 lower 1.13e-6 and leak 0.397, A7 pick 1e-4 (O5(b)). Header text on the run-1 clamped scenario removed. A5's band-top edge already carries the G6 factor 2 once (2e9 Hz); it is not multiplied again. Core section 7: stale "clamped scenario drops A2r.L2" clause dropped.

### Round 4 (v1.3 to v1.4), one line per round-2 problem

Class fix: round 1 found doorway anchors paying no kick energy; round 2 found pulse kicks paying none. The class is "an impulse whose energy nobody pays", so round 4 adds three general laws to the core (section 2) and derives every event from them: L1 impulse energy, L2 one owner per joule, L3 forces from E. Owner numbers in the older logs below are v1.3's (map in section 9).

Physics sceptic, round 2:
H1. [high] Pulse kick energy unbooked, Doppler loop gains p.v per cycle: fixed by L1. Launch pays R = J + p.v + abs(p)^2/(2M) from the source's own account (signed; a pulse's J is already out of the source, so refusal would break momentum); absorption heat = dJ - (p.v + abs(p)^2/(2M)), capped at heat 0; reflection J' = J - dK; the Doppler loop closes with gain 0 (8e-16 in 20,000 draws); first order is the Doppler shift. The doorway algebra is reproduced as the same law (notes 1, 1b; OQ41).
M1. [medium] IR2 second-law proof inconsistent: the model is now the electrochemical TDGL (Schmid; Tinkham ch. 11) with the relaxation driven by D' = 2 mu_n - mu_p = 2 eta_n - eta_p; S_n is a local rate, j_r is zero, Josephson relation hbar d_t theta = -eta_p; Q = 2 Gamma_psi n_s D'^2 + sigma_n abs(E_M - grad(mu_n)/q_M)^2 >= 0 proved in three parts, with no j_s.grad(mu_n) term (notes 2).
M2. [medium] No force from position-dependent terms: L3 with the real forms (dipole force grad(m.B) and torque m x B, Lorentz force on carriers, Ericksen stress, Pi); reaction on the other body; gem and coil check (notes 4). This reverses v1.3's "director exchanges no momentum with matter": Q_ij is carried with matter (OQ39).
M3. [medium] Lens work booked twice: the advective part (-F.v dt) is paid by the pulse through the push; the cell pool pays only the comoving D_t n, D_t omega_0 (core 2; notes 1b, 4).
M4. [medium] E_pair duplicates T1 and T2: E_pair is a masked store (a 10 cm ring is 6 cells and W = 1e13, so no resolved phase can carry it); T1 skips its self-field, T2 its flow gradient energy; a slip pays once. E_r is masked likewise; E_knot already was (L2; notes 1, 4).
M5. [medium] IR5 above s = 1 used the unclipped moment: Zeeman and e_dm use m(s) = m_1 n_c clip(s, -1, 1); the Zeeman term moved into T5 (one owner); overcharge is stored only in e_1 rho s^2; relaxing an overcharged cell books no field work (notes 3).
L1. [low] Quantum draw text wrong: debit takes the largest W' <= W with a drop >= C; credit takes the largest W' with a rise <= abs(C); gate (3) now says E_pair does not rise over a closed cycle, single descents credit it.
L2. [low] Resonator near field may double count; Q_loss used c/n: E_r is masked from T1 on its cells; Q_loss = omega_r/(alpha v_g) with the group speed.
L3. [low] T3 needs the energy source of E_EM: the work is the typed EM current record's, booked by its source (`magic_ext_in` if none); OQ3 kept.
I1. [info] Header version: v1.4.

Records sceptic, round 2:
1. [medium] A2a and A2b picks on the C146 edge when taken together (e_cap M_ore = 1.0 GJ, margin 1.0): one joint window e_1 r M_ore <= E_bolt with margin 2 on every edge; equal-margin pick e_1 = 3.7e4 J/kg, r = 7.4, margin 3.7 on the e_1 floor, the r floor and the product; marked pending owner (O1).
2. [medium] O5 is not an owner question: moved to the core as a consequence (ambient fields cannot charge a store; stores charge only by paid driving) and notes 3; O1 option (c) (1e10 J/kg) removed since its own G4 algebra kills it; owner list is seven items.
3. [medium] Casting band, light-like speed, hum: one owner item O6 with an ASSUMED default (band 1 MHz to 1 GHz, hum 100 Hz, 0.99 c), sourced from Q2.4 brain rhythms and c/(2L) resonances, a recommendation, and windows for A4 and A5.
4. [low] CR11 and CR12 flagged ADD in the sheet and listed in OQ21.
5. [low] Change-log lines for solver findings: W3 (A1 lower edge): stays OPEN, question OQ15; the band is now O6. W5 (A4, A5): O6. W8 to W11 (A8 to A11): stay OPEN with their named questions (tau_w and S_ij normalisation, c_ret from M-Lab 3a, dead-zone formation and screening cells, settling time). Solver-verifier notes: the clamped scenario drops A2r.L2 (notes 3, 5); library cards are needed for the (u) inputs (request named in notes 6).
6. [low] Per-material columns: Bucket B where a real material number exists, otherwise Bucket A with an OPEN edge; B1 keeps (u) with its library request (notes 6).
7. [low] Source tags: A12 cites C150 and Q14 (not Q4.1); A10 lambda_L <= dx is ASM; A11's lower edge is ASM (the ASSUMED 40-tick cadence).
8. [low] Leaked workflow phrase removed from notes 4; the lava check says the result holds near T_c because the limiter does not depend on T (target there about 0.03).
9. [info] Core length: see the closing word counts in the round return; derivations and Bucket C definitions moved to notes.

Also changed: held-anchor sign stated explicitly (the removed kinetic energy X is credited to the reservoir, v1.3's wording read the other way); closure table (section 10); owner list renumbered (section 9).

### Round 3 (v1.2 to v1.3), one line per sceptic problem

Physics sceptic:
P1. [high] IR2 charge continuity not following from real-Gamma TDGL: fixed. S_n is now defined as the continuity remainder d_t n_s + div(j_p)/(2 q_M), the carrier line takes -2 S_n, and Maxwell is sourced by j_n + j_p, so div J + d_t rho = 0 for every state (section 2). The Laplacian and reactive-current question is answered in section 2.
P2. [high] E with explicit T cannot close: fixed. E is internal energy: u_C = a - T da/dT has no explicit T for a linear in T; E_n = 0 (mixing is entropy); pool credit is the exact residual; Q_irr = -dF|_T >= 0 is the second-law row; latent heat to the pool. OQ22 replaced by OQ38.
P3. [high] T4/T6 unbounded below as S goes to 0: fixed. The spin coupling is written in Q (eps Q d Q = S^2 tau_w), so it scales as S^2; minimum -kappa^2 S^2/(4L) against c_Q S^4; no S floor (section 4).
P4. [medium] T5 heat omitted dE_G: fixed. Local self-field e_dm = N_d mu_M0 (m_1 n_c)^2/(2 rho) in T5, T1 leaves each cell's own self-field out; the limiter uses e_1 + e_dm (section 3). N_d = 1/3 ASSUMED (OQ37).
P5. [medium] Pulse momentum, lens omega_0 term, time-varying medium work: fixed. Launch and absorption kicks through P3; F = (J/omega) grad(omega)|_k with the omega_0 term; dJ for a changing medium paid by the cell pool (section 4 and sheet section 2).
P6. [medium] No conservative force from a(T, rho, tau_w) or E_S: fixed. Pi = rho w_rho - w, force -grad(Pi), P3; director exchanges no momentum (ASSUMED).
P7. [medium] T7 double count, quantised flux, creep row: fixed. E_pair is derived from W: (Phi_0M^2/2 L_ring)(W^2 - W_th^2); draws are whole quanta down to W_th; the surplus is heat; "ring flux energy" and "mouth kinetic energy" removed; creep is an IR9 row with Q >= 0.
P8. [medium] Held anchors open: fixed. A held anchor is a finite-mass mover with a signed reservoir; ground and planet use signed `magic_ext_in`; the G2 sum includes reservoirs (section 1). Planet angular momentum is deferred (OQ36).
P9. [medium] T1 A_M^2 term for normal carriers not gauge invariant and double counted: fixed. Term removed; condensate London energy is in T2; normal carriers are Drude.
P10. [low] IR11 undelivered power: not drawn. IR5 near T_c: mean-field amplitude (1 - T/T_c)^(1/2). GENERIC checks shown for IR2, IR3, IR5, IR11 (section 2). Quasi-static induction and the field build-up debit stated (section 2).
P11. [info] Checked items: no change.

Records sceptic:
R1. [medium] A7 miscite C30: fixed to C110 (and C183).
R2. [medium] Bucket A columns reversed: fixed. Columns are now lower edge and upper edge by the inequality, each edge tagged [use], [A2] or [G4]. A6 lower is [A2, G4]; A6 upper is [use]; A4 has two [use] edges, one each side.
R3. [medium] T7 terms without state, row or source: fixed. v1 keeps E_surg (K_rim L_rim, with CR8 and L_rim) and E_pair; Peierls is a drag row with b_P (u); mouth kinetic energy removed; pocket strain not in v1, and the sheet, I1b and the nogood check now say so (OQ18, C179 deferred).
R4. [medium] A7 pick on the edge of its window: fixed. The window is [1.1e-6, 1e-2] and the pick is the middle, 1e-4. R6.1 is cited with its path and is a pin only if carriers carry ordinary charge (ASSUMED no; O7, OQ35).
R5. [low] Fills unmarked in the sheet: ASSUMED now stated in place for the n_s >= n_s0/2 margin, E_pair funding and throttle, barrier exponent, overcharge rate, chiral term, detuning, mu_r, S_ij, N_d, E_surg return.
R6. [low] Solver report is v1.1: the sheet says so; picks are marked re-run pending.
R7. [low] Core length: 3,252 by wc (symbols and bars counted), about 2,900 by words with a letter or digit; reply 11 asks for 2-4 pages and the core is a dense reference, so the page count is not met by the sheet alone (notes carry the rest).
R8. [low] Per-material columns without sourced values: stated plainly in sheet section 6 and notes 6; the earlier claim that the guards fixed this is withdrawn.
R9. [low] Cite hygiene: A6 upper cites C177 first; Bucket C ratios renamed CR1-CR12 (no clash with cases); A9 upper names OQ34; OQ numbers 4, 6, 10 and 19 are stated as unused.
R10. [low] A3 eta_b ADD flag: removed; it is reply 11's body/brain power cap (OQ14).
R11. [low] Owner list omissions and weak options: OQ13 and OQ16 are now O8; O2 now has only live options.
R12. [info] No change.

### Round 2 (v1.1 to v1.2), kept as history; where round 3 changed the law, round 3 governs

1. [high] Doorway anchors' kinetic energy: dE_res booked to E_pair, refused if it cannot pay; M to infinity gives the old booking (section 1). Round 3 adds quantised draws and held anchors.
2. [high] Charge between condensate and carriers: v1.2 wrote the pair source as a local term; round 3 replaced it (P1 above).
3. [high] Store law |B_par| and unbounded target: signed projection, s_* = tanh(B/B_c(T)) (u), direction-dependent barrier, heat-positivity limiter. Round 3 adds e_dm and the Curie amplitude.
4. [medium] IR5 and T5 disagreement above s = 1: passive s <= 1; work on the clipped moment; e_1 excludes self-field and Zeeman energy (round 3: e_dm kept separate in T5).
5. [medium] g_M undefined: g_M = q_M/e, alpha_M enters only through g_M.
6. [medium] A7 and T3 conflated two speeds: the 1e-7 light leak and C189's branch split are separate; the leak bound uses an ASSUMED threshold; the split is CR10.
7. [medium] A4 bounds in the wrong columns: reworked in round 3 (R2 above).
8. [medium] Missing bounds: A2b upper 100 (C146); A11 edges; A5 cites Q2.4's 1 and 30 Hz and marks 100 Hz (u); n_kT removed from the gate; E_max from B9; per-material column guards (values for real materials do not exist, round 3 R8). A1 lower, A3 lower, A8, A9, A10 lower, A12 stay OPEN with their questions.
9. [medium] Gem cap sourcing: Q14 cited, stated not adopted, conflict raised as O1.
10. [medium] C12 without a lab step: ratio C12 is now CR12 (natural winding, M-Lab 3b). K, p kept as dials with OQ20. A7-A12 flagged ADD.
11. [medium] Cherenkov ignored fast electrons: n <= c/v_e; 200 in metals, 137 for other matter (ASSUMED), 1 in air.
12. [medium] T4/T6 unbounded below, knot double count: Landau-de Gennes terms added; knots masked. Round 3 fixed the S -> 0 case (P3).
13. [low] Ring-up and aim-lock without a state variable, D2 handedness: E_r state, T9, IR11; handedness parity counter.
14. [low] London versus Proca: phi_M mass term dropped; A_M London, phi_M Debye screening. Round 3 also dropped the normal-carrier A_M^2 term (P9).
15. [low] Unmarked additions: rate-multiplier form ASSUMED; s_* form (u); Fresnel marked; creep law differentiated; dipole d, pitch p; one launch formula for electric and magnetic sources.
16. [low] `magic_cap_Jkg` neutral 0.0: neutral None; read only where `magic_e1_Jkg` is set; e_cap > e_1.
17. [info] Sheet length cut from about 7,700 words by moving derivations here; the 5 GW figure is stated as 147 GW in the sheet.

Window-solver findings (v1.1 run): F1 and W7 removed by section 3. F2 and the slow-air question: O2. F3: the granite-below-hiss test is no longer cited for A1. F4 and W6: organisation gate (section 4). F5: columns relabelled (round 3 completed it). F6: the 1e13 Hz provisional is dropped. F7, W12: O4. F8, W13: section 4 (g_M and eta_b). F9: A7 pick moved to the window middle in round 3. W4: O3. W1, W2: O7.

**Round 7 change log (owner picks after the freeze, 2026-12-02).** O2 settled (a): slow bolts from the wind-up, slow payloads and carried knots; C187 revised. O3 settled (c): eta_b in [0.2, 1.0], pick 0.45. O4 settled (d): A12 deleted; IR6 dumps the whole store energy as heat (closure row C25 rewritten). The laws are unchanged except IR6's split, which loses its dial. Solver run 5 removes A12.

**Round 8 change log (2026-12-02).** O5 settled: neutral carriers, pump (b). A7 pick 1e-4 with margins; A1 one-sided, upper 63. Solver run 6 removes the O5 options.

**Round 9 change log (2026-12-02).** O6 settled (c): band 1-100 GHz, hum 100 Hz, light-like 0.999 c; A4 and A5 picks moved; ray packets need a diffraction spread at the band bottom (M3). Solver run 7 settles O6.

**Round 10 change log (2026-12-02).** O7 settled: the `store` route approved, the 5 GW figure corrected to 147 GW in the records. The owner list is closed.
