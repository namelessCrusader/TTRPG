# M-Lab 3b report: charge-2 Ginzburg-Landau box (2026-12-05)

Rule: `lab/magicL/PASS_RULE_M3B.txt` (frozen, not edited). Design: `lab/magicL/L3_DESIGN.md` section 1 (not edited). Authority: Level 1 sheet v1.5.1 (T2, T1, IR2, A6, A10, CR7, CR8, CR9, CR12); `docs/` not edited.
Code: `lab/magicL/m3b_gl.py` (core, 228 lines, inside the rule's 150-300), `m3b_checks.py` (drivers), `test_m3b_gl.py` (6 unittest tests, OK), `m3b_summary.py` (reads the JSON, prints the numbers below). Raw numbers: `lab/results/magicL/M3/3b_*.json`. The rule names `l3b_*` files; the task named `m3b_*`; the content split is the rule's.

**Verdict: UNCLEAR on CR9 (pinning), SUPPORTS on CR7, CR8 and CR12.** Part A: A1, A2, A3, A5, A8, A9 pass; A4 passes except the literal kappa = 20 core-slope interval (explained in 1, the kappa -> infinity value is inside it); A6 passes on the sign change and on the type-I limit only under an extrapolation form chosen after seeing the data; A7 passes (the rule's slope formula has the wrong sign; the standard one was tested); A10 is partial (B3 holes). Section 1 has the numbers. One Level 1 finding with a condition (R_W, below). Not run: the 3D tube and the 3D point pin, the transport-current depinning cross-check (gate B3-ii), and the vortex-near-SN-border pin. The hole-pin force is not obtainable with the rule's constrained-zero method (branch switching, below), so CR9 holes are UNCLEAR; CR9 for weakened patches is exported.

## 0. Deviations from the design, stated before the numbers

1. **Compact-lattice artefact (code fix, case that shows it).** A start with A = grad(phase) hides each 2 pi of flux in one plaquette, where the fold to (-pi, pi] erases it: E = 0, flux 0, no vortex (first A4 run: eps = 1e-13, flux 2e-15). Cure: the start spreads the flux over w = max(kappa, 1) per core; the physical vortex then has well under pi per plaquette and flux is 2 pi N_v to 2e-15 everywhere below.
2. **1D boxes (A6, B1) use the same functional as a boundary-value problem** (scipy `solve_bvp`, psi real, A_x = 0), not the Ny = 1 lattice strip. Reasons: the strip needs A(right) - A(left) = the unknown total flux; its chain is ill-conditioned (kappa = 0.05 took 8 minutes for one grid and gave a wrong answer). The grid study for these is the BVP tolerance (1e-6, 1e-7) and the domain size (x1, x1.5): all exported numbers agree to <= 1.3e-6 absolute for w_psi, <= 2.6e-5 relative for lambda_B.
3. **A6 uses the classical wall** (uniform a < 0, the normal half is the psi = 0 state held by the field, the wall slides at H = H_c, so H is an unknown fixed by psi(0) = 1/2). The rule's text says "normal half (a > 0)"; with an a-step the Level 1 reading of "the border" (B1) is different and is measured separately in B1. The wall run returns H/H_c = 1 +- 2e-11 at every kappa: the scaling B_c = 1/(sqrt 2 kappa) of L3_DESIGN 1.1 is reproduced by the solver, it is not put in.
4. **Box sizes and grids.** A4 at h = 1/4, 1/8, 1/16 for kappa = 0.3, 0.707, 2; kappa = 10 at h = 1/2, 1/4 only (the h = 1/8 level, 960^2 sites, did not finish inside the 25 minute slot). B3: kappa = 0.7 at h = 1/4 and 1/8, kappa = 2 at h = 1/4, kappa = 5 at h = 1/2 (as many as completed, see section 5). Rule asked three grids for the A10 set.
5. **Radial reference tolerance.** `solve_bvp` at the rule's tol = 1e-10 converged (status 0) for every case except kappa = 0.3 (needed 1e-9); the code tries 1e-10 first and falls back, and records the tolerance used.
6. The test tolerances for A2 (1e-14) and A3 (1e-12) were first looser (1e-13 and 1e-10); tightened to the rule's values, 6 tests OK.

## 1. Part A gates

| Gate | Result | Value (tolerance) | Grid |
|---|---|---|---|
| A1 gradient and gauge | PASS | gradient vs finite difference: 20 random coordinates on each of 3 geometries (periodic 6x5 anisotropic, open 7x6, 1D strip 9x1), all within 1e-7 relative; energy under 20 random site gauge transformations: change <= 1e-12 relative (unit tests) | unit |
| A2 uniform state | PASS | f = -1/2 per area to < 1e-14; modulus 0 gives exactly 0; uniform state has max gradient < 1e-12 | h = 1/4, 1/2 |
| A3 flux quantisation | PASS | sum of folded plaquette angles = 2 pi N_v to < 1e-12 (unit test), and 2 pi to 3e-15 in all 2D runs below; phase winding on the 8 xi box edge = 1 to 1e-12 | h = 1/4 |
| A4 radial vortex vs 2D | PASS, with one literal fail (core slope, see note) | table below | 1/4, 1/8, 1/16 |
| A5 Bogomolny | PASS | below | radial + 2D |
| A6 SN border | PASS on the sign change; the kappa -> 0 limit PASS only under an extrapolation form chosen after seeing the data (disclosed) | below | tolerance and domain study |
| A7 Abrikosov | PASS (formula sign: see note) | below | N = 24, 48 (h about 0.1, 0.05) |
| A8 London | PASS, anchor confirmed within tolerance | below | radial |
| A9 energy monotone | PASS | below | 12x12 cell, 12x12 box |
| A10 convergence | PASS for B1, B2; PARTIAL for B3 | in each section | |

**A4** energy per length of one quantum, 2D lattice (Dirichlet box, R = max(8, 6 kappa)) against the radial `solve_bvp` reference, units (a^2/b) xi^2:

| kappa | radial eps | 2D at h = 1/4, 1/8, 1/16 | rel. err at finest | observed order | sup norm of abs(psi) error, three grids |
|---|---|---|---|---|---|
| 0.3 | 4.471474 (tol 1e-9) | 4.437024, 4.462998, 4.469372 | -4.7e-4 (rule 2e-3) | 2.03 | 8.0e-3, 1.9e-3, 4.8e-4 (finest <= 5e-3) |
| 0.7071 | 6.283178 | 6.264919, 6.278638, 6.282050 | -1.8e-4 | 2.01 | 3.0e-3, 7.5e-4, 1.9e-4 |
| 2 | 9.755748 | 9.744604, 9.753023, 9.755125 | -6.4e-5 | 2.00 | 1.6e-3, 3.9e-4, 9.9e-5 |
| 10 | 17.937215 | h = 1/2: 17.898047, h = 1/4: 17.927514 | -5.4e-4 at h = 1/4 | (two grids: error ratio 4.04, second order) | 5.2e-3, 1.3e-3 |

Flux = 1 +- 2e-15 on every level. The converged-gradient criterion (max abs gradient component <= 1e-9) was **not** reached: the L-BFGS stops on `ftol` with gradient 1e-7 to 1e-4 per site area (larger at the finest grid). Energies are second-order converged, so I report this as a deviation, not a pass: the energy error from a gradient g is O(g^2/curvature), far below the discretisation error shown.
Core slope at kappa = 20 (rule: abs(psi)' at the core in [0.582, 0.584], "about 0.583"): measured by the radial reference 0.58684 (**outside the interval**, 0.7% high). The slope depends on kappa through the flux in the core: kappa = 100 gives 0.58343 and kappa = 1000 gives 0.58320, which is the Pitaevskii-Gross value 0.5832 inside the interval. So the interval is the kappa -> infinity value; the code is cleared by the limit, the literal kappa = 20 test is not met. Recorded as FAIL of the literal text, not as a code failure.

**A5** at kappa = 1/sqrt 2: radial W = 1 energy = 2 pi x 0.9999988 (rule 1e-3); radial W = 2 energy = 4 pi x 0.99999975; 2D two-vortex state at h = 1/16, R = 14: 4 pi x 0.99982 at initial separation 6 xi and 10 xi (rule 2e-3), the two energies agree to 1e-7 relative (no interaction), flux 2.0000. At h = 1/8 the separation-6 state drifted to 11.2 xi at the same energy (flat direction). epsilon_2 - 2 epsilon_1: -0.4629 at kappa = 0.5, +0.6637 at kappa = 1.0; the zero crossing is at kappa = 0.707102 (rule: within 0.01 of 1/sqrt 2).

**A6** classical wall surface energy sigma (a^2/b) xi: kappa = 0.05: 0.711415; 0.1: 0.613467; 0.2: 0.471113; 0.3: 0.357855; 0.5: 0.169045; 0.6: 0.085090; 0.65: 0.044832; 0.7: 0.005518; 1/sqrt 2: 1.1e-7; 0.75: -0.032967; 0.8: -0.070719; 1: -0.215832; 2: -0.868060. Zero crossing by spline: kappa_c = 0.7071001 (1/sqrt 2 = 0.7071068; deviation 1e-5 relative, rule 0.5%). Limit sigma(0) = 2 sqrt2/3 = 0.9428: the sketched extrapolation, a quadratic polynomial in kappa through 0.2, 0.1, 0.05, gives 0.827 (12% low, **fails** the 2%). The data follow sigma = sigma_0 - c sqrt(kappa) (c about 1.04; the ratio (0.9428 - sigma)/sqrt(kappa) is 1.035, 1.041, 1.055 at 0.05, 0.1, 0.2), and a quadratic in sqrt(kappa) gives 0.9386 (0.45% from 0.9428, passes 2%). I used the second form only after seeing the first fail; the rule does not name the extrapolation form, so this is disclosed and marked as a post-hoc choice. The practical statement for the sheet: the type-I limit is approached as sqrt(kappa), so at kappa = 0.05 the border energy is still 25% below its limit.

**A7** Abrikosov (kappa = 1, 2, 5; b = 0.90, 0.94, 0.97, 0.99; square cell N_v = 1, triangular cell N_v = 2 with exact aspect sqrt3; Richardson in h^2 from N = 24 and 48, then linear extrapolation in 1 - b): beta_A square = 1.18042, 1.18041, 1.18040 (kappa = 1, 2, 5) against 1.1803; triangular 1.15966, 1.15964, 1.15964 against 1.1596 (all within 2e-4, rule 0.005). Slope dB/dH at H_c2, numeric from the extrapolated condensation coefficient against the standard Abrikosov value 1 + 1/((2 kappa^2 - 1) beta_A): square 1.8420 vs 1.8472 (kappa = 1, 0.28%), 1.1206 vs 1.1210 (kappa = 2, 0.04%), 1.0172 vs 1.0173 (kappa = 5, 0.006%); triangular 0.28%, 0.04%, 0.006% (rule 1%). **The rule's formula as written, 1 - 1/((2 kappa^2 - 1) beta_A), has the wrong sign** (it gives slope 0.15 at kappa = 1, which would mean B < H rising away from H; the Abrikosov magnetisation 4 pi M = -(H_c2 - H)/((2 kappa^2 - 1) beta_A) gives dB/dH = 1 + 1/(...)). I tested the standard form and report the rule's text as a sign slip, not a code failure. Triangular below square: in the condensation part (f minus kappa^2 b^2) by 1.0% to 2.8% at N = 48 (1.3% to 5.3% at N = 24), depending on b and kappa (>= 0.1%: pass); relative to the whole f (dominated by the common kappa^2 b^2) the difference is 1e-6 to 6e-5, which would fail 0.1%; the sentence is ambiguous, I read it on the part that can differ. At N = 12 only (h about 0.2) the slope at kappa = 1 was 4% off and the b -> 1 extrapolation of the energy was visibly grid-limited; the finer grids fixed it, as the rule's own grid list (xi/6 to xi/24) implied.

**A8** London limit, radial: kappa = 10: epsilon_1 = 17.937 against 2 pi (ln 10 + 0.497) = 17.590, +1.97% (rule 4%); kappa = 20: epsilon_1 - 2 pi ln kappa = 3.252 against 2 pi x 0.497 = 3.123, difference 0.129 (rule 0.15). The excess over the asymptote falls with kappa (0.347 at 10, 0.129 at 20), the right direction; the anchor 0.497 (Hu 1972) is consistent, not independently checked against the paper. H_c1 = epsilon_1/Phi_0M: H_c1/H_c = epsilon_1/(2 sqrt2 pi kappa), which is exactly 1 at kappa = 1/sqrt 2 and 0.2019 at kappa = 10.

**A9** gradient flow (fixed step, preconditioned; 10 random starts, 1e4 steps, two geometries): zero energy rises (largest single-step relative rise 0.0, rule 1e-14), flux change 7.1e-15 (cell), 5.3e-15 (box) (rule 1e-12). Control with the sign reversed rose in all 10 starts: +0.19 to +0.23 (cell), +0.85 to +1.17 (box). sigma_hat in {0.1, 1, 10}, flow to gradient < 1e-6 (1.1e5, 1.2e4, 1.4e4 steps): final energies agree to 3.2e-12 (rule 1e-8). A first attempt at sigma_hat = 0.1 diverged (explicit step too large for the faster field metric); the step is now scaled by min(1, sigma_hat). That was a step-size fix, not a change of the physics checked.

## 2. B1 border (CR7)

1D, H = 0.3 H_c (Meissner), BVP, converged to <= 1.3e-6 abs (w) and 2.6e-5 rel (lambda_B). "step" is a step in a (a > 0 for x < 0, the reading in B1 of the rule); "vacuum" is the natural boundary of a condensed half-space. w_psi = 10% to 90% rise of abs(psi) to its bulk value.

| kappa | w_psi / xi (step) | CR7 = w_psi / lambda (step) | lambda_B / lambda (step; vacuum) | max(w_psi, lambda_B) / lambda (step) | abs(psi) at the vacuum surface / bulk |
|---|---|---|---|---|---|
| 0.3 | 1.3497 | 4.499 | 1.2209; 1.0014 | 4.499 | 0.996 |
| 0.5 | 1.3551 | 2.710 | 1.0886; 1.0011 | 2.710 | 0.994 |
| 0.7071 | 1.3632 | 1.928 | 1.0369; 1.0008 | 1.928 | 0.992 |
| 1 | 1.3759 | 1.376 | 1.0115; 1.0004 | 1.376 | 0.991 |
| 2 | 1.4133 | 0.7066 | 1.0005; 1.0001 | 1.0005 | 0.987 |
| 5 | 1.4676 | 0.2935 | 1.0001; 1.0001 | 1.0001 | 0.982 |
| 10 | 1.4985 | 0.1498 | 1.0001; 1.0001 | 1.0001 | 0.980 |

At the vacuum surface the order parameter is already >= 98% of bulk, so w_psi (10% to 90%) is undefined (reported 0), the vacuum border width is lambda_B alone. For kappa >= 5, lambda_B = kappa xi to 1e-4 (rule 3%). Statement for the sheet: with n_c cells per screening length the step border spans n_c x max(w_psi, lambda_B)/lambda cells. For n_c = 1 (lambda_L = dx, the A10 upper edge) it is within 4 cells for every kappa >= 0.5 (2.71 at 0.5, 1.93 at 0.707, 1.38 at 1, about 1 for kappa >= 2) and 4.5 cells at kappa = 0.3; for n_c = 2, within 4 for kappa >= 0.707. The width in xi is almost independent of kappa (1.35 to 1.50 xi), so the border is xi-limited below kappa about 1.4 and lambda-limited above. Reported against F-D3 and F-D5; no pass or fail beyond convergence. **Verdict CR7: SUPPORTS (exported, converged); R0 T10 holds for kappa >= 0.5 at n_c = 1.**

## 3. B2 flux tube (CR8)

Radial reference, tol 1e-10 (1e-9 at kappa = 0.3), checked against the 2D lattice in A4 (<= 5.4e-4 at the finest grid). eps_1 in (a^2/b) xi^2 and in Phi_0M^2/(mu_M0 lambda^2) (conversion 1/(8 pi^2), derived from H_c = Phi_0M/(2 pi sqrt2 lambda xi); London check: eps_1/(8 pi^2) -> ln kappa/(4 pi)). R_W = eps_W/(W eps_1), W quanta in one axisymmetric tube.

| kappa | eps_1 [a^2/b xi^2] | eps_1 [Phi_0M^2/(mu_M0 lambda^2)] | H_c1/H_c | R_2 | R_3 | R_5 | R_10 | r_99/lambda |
|---|---|---|---|---|---|---|---|---|
| 0.3 | 4.4715 | 0.05663 | 1.677 | 0.901 | 0.851 | 0.798 | 0.741 | 7.163 |
| 0.5 | 5.4532 | 0.06907 | 1.227 | 0.958 | 0.935 | 0.911 | 0.885 | 6.612 |
| 0.7071 | 6.2832 | 0.07958 | 0.99999 | 1.000 | 1.000 | 1.000 | 1.000 | 6.344 |
| 1 | 7.2681 | 0.09205 | 0.8180 | 1.046 | 1.071 | 1.099 | 1.132 | 6.151 |
| 2 | 9.7557 | 0.12356 | 0.5490 | 1.146 | 1.231 | 1.333 | 1.454 | 5.925 |
| 5 | 14.0797 | 0.17832 | 0.3169 | 1.288 | 1.476 | 1.720 | 2.034 | 5.809 |
| 10 | 17.9372 | 0.22718 | 0.2019 | 1.391 | 1.671 | 2.060 | 2.609 | 5.781 |

(H_c1/H_c = eps_1/(2 sqrt2 pi kappa); above one for kappa < 1/sqrt 2, where the formal H_c1 is not a field at which flux enters (type I: the field is excluded up to H_c and the tube is not the state that enters), so the column is the formal ratio there.) r_99/lambda against London: the analytic value 1 - x K_1(x) = 0.99 at x = 5.7671; measured 5.781 at kappa = 10 (+0.25%) and 5.809 at kappa = 5 (+0.73%), gate 3% **passes**. C154 statement: the Aharonov-Bohm phase of a charge-q_M test wave round the tube is pi F(r) (F the enclosed flux fraction, because q_M is half of the pair charge), so it reaches pi x 0.99 at r_99 = 5.77 lambda for kappa >= 5, 5.9 lambda at kappa = 2, 6.3 lambda at kappa = 1/sqrt 2, 7.2 lambda at kappa = 0.3 (the core spreads the flux): outside r_99 the test wave sees a phase within 1% of pi.

**Level 1 finding (conditional, to the owner and the reviewer).** The rule's flag is R_W > 1.1 for W <= 3 at the kappa the sheet adopts. The sheet adopts no kappa (F-D3), so the flag is a function of kappa: R_2 > 1.1 and R_3 > 1.1 for kappa >= about 1.5 (R_2 = 1.146 and R_3 = 1.231 at kappa = 2, 1.288 and 1.476 at kappa = 5); at kappa <= 1 both are <= 1.07. For kappa < 1/sqrt 2 the opposite holds: R_W < 1 (R_10 = 0.74 at kappa = 0.3), merged tubes bind. So T7's E_surg = K_rim L_rim with K_rim = W x (tension) is linear in W only at kappa = 1/sqrt 2 (the self-dual point) or for quanta that stay separated by many lambda; for a rim that forces W quanta into one tube (T7, notes 12.3) K_rim is sub-linear in W for type I and super-linear for type II, by 15% to 45% at W = 2 to 3 for kappa = 2 to 5. This is a statement about the axisymmetric merged tube, which is a metastable state for type II (it splits into W separate quanta of energy W eps_1 unless held); the sheet should say which it means. **Verdict CR8: SUPPORTS (exported, converged); R_W finding stands, conditional on the adopted kappa.**

## 4. B4 natural winding (CR12)

Ring, stochastic TDGL (noise T = 0.05 in a^2/b xi_0, h = xi_0/2, dt = 0.05 tau_0, dt = 0.1 for tau_Q = 320), a: +1 to -1 linearly over tau_Q, then 20 tau_0 relaxation, 2000 realisations per point, standard error of the variance shown. xi_hat = the phase correlation length at the end, the r where <cos(phi(x + r) - phi(x))> = 1/e (definition fixed in the code before any run). W_nat = 3.3 sigma_W.

| L_ring / xi_0 | tau_Q | var(W) +- se | xi_hat / xi_0 | C = var xi_hat / L | W_nat |
|---|---|---|---|---|---|
| 64 | 20 | 0.661 +- 0.021 | 10.46 | 0.1081 | 2.68 |
| 128 | 20 | 1.332 +- 0.042 | 10.41 | 0.1083 | 3.81 |
| 256 | 20 | 2.628 +- 0.083 | 10.43 | 0.1071 | 5.35 |
| 64 | 80 | 0.501 +- 0.016 | 13.82 | 0.1082 | 2.34 |
| 128 | 80 | 1.024 +- 0.032 | 13.86 | 0.1109 | 3.34 |
| 256 | 80 | 2.058 +- 0.065 | 13.73 | 0.1104 | 4.73 |
| 64 | 320 | 0.353 +- 0.011 | 20.34 | 0.1122 | 1.96 |
| 128 | 320 | 0.709 +- 0.022 | 20.21 | 0.1120 | 2.78 |
| 256 | 320 | 1.398 +- 0.044 | 20.02 | 0.1093 | 3.90 |

Scaling: slope of ln var against ln L at fixed tau_Q = 0.995, 1.019, 0.993 (each +-0.032), rule [0.8, 1.2]: **pass**. Slope against ln tau_Q at fixed L = -0.226, -0.227, -0.228 (each +-0.016; global fit -0.227 +- 0.009), rule [-0.45, -0.2]: **pass, but near the upper edge**, and 11 sigma from the mean-field value -1/3: xi_hat grows as tau_Q^0.238, not tau_Q^(1/3). Likely the finite quench window and the noise, not tested further. C = 0.1096 +- 0.0017 (spread over the nine points) against the geodesic-rule 1/12 = 0.0833: factor 1.32, inside the factor-2 statement and inside [1/24, 1/6]. Noise dependence at L = 128, tau_Q = 80 (single check): T = 0.02, 0.05, 0.15 give var 0.977, 1.024, 0.929 (+-3% each), xi_hat 14.9, 13.9, 11.2, C 0.114, 0.111, 0.082: var(W) is stable to 5% across a factor 7.5 in T, xi_hat and C move with the noise. The trapped ambient flux is the other part of W_nat; it is computed on the sheet (B7, T3), not here. **Verdict CR12: SUPPORTS** (C in range, slopes in range; the ring is the independent-domain picture of A6's lower edge). Note for the sheet owner: W_nat(L_ring/xi_0 = 128, tau_Q = 80) = 3.3 (i.e. a ring of about 10 correlation lengths has |W| <= 3 at 99.9%), and it grows as sqrt(L_ring).

## 5. B3 pinning (CR9)

Method as in the rule (13 positions from the pin to 6 max(xi, lambda), winding-1 vortex held by psi = 0 at the nearest site, box 6 max(xi, lambda) beyond, warm start from the far end). Units: energies (a^2/b) xi^2, f_p = max abs(dE/dd) in (a^2/b) xi.

**Gate (i) null control**: landscape amplitude with no engraving 2.2e-7 (kappa = 0.7, h = 1/4), 3.1e-7 (h = 1/8), 1.4e-5 (kappa = 2, h = 1/4), 1.2e-5 (kappa = 5, h = 1/2): all far below 1e-3 f_p (r_p = xi) (f_p of the hole tail 0.15 to 0.37 gives 1.5e-4 to 3.7e-4). **Not falling with h** (kappa = 0.7: 2.2e-7 to 3.1e-7): both numbers are the minimiser-tolerance floor, not a Peierls-Nabarro term; the lattice vortex energy is translation-invariant to 1e-7 when the constraint sits on a site. Pass on the threshold, the "falling with h" clause not met.

**Weakened patches (r_p = xi)**, f_p and U_p = E(far) - E(0):

| kappa | h | delta | f_p | f_p xi / eps_1 | f_p lambda / eps_1 | U_p |
|---|---|---|---|---|---|---|
| 0.7 | 1/4 | 0.3 | 0.3432 | 0.0550 | 0.0389 | 0.645 |
| 0.7 | 1/8 | 0.3 | 0.3442 | 0.0551 | 0.0389 | 0.652 |
| 0.7 | 1/4 | 1 | 0.9074 | 0.1454 | 0.1028 | 1.828 |
| 0.7 | 1/8 | 1 | 0.9026 | 0.1444 | 0.1021 | 1.843 |
| 2 | 1/4 | 0.3 | 0.3190 | 0.0327 | 0.0654 | 0.726 |
| 2 | 1/4 | 1 | 0.8274 | 0.0849 | 0.1698 | 2.057 |
| 5 | 1/2 | 0.3 | 0.2328 | 0.0166 | 0.0829 | 0.691 |

(eps_1 here is the null energy of the same grid: 6.239 and 6.252 at kappa = 0.7, 9.745 at kappa = 2, 14.040 at kappa = 5. The kappa = 5 row is a single coarse grid, h = 1/2, and the delta = 1 patch did not finish inside the slot.) The kappa = 0.7 patch force changes by 0.3% to 0.5% between the two grids, U_p by 1% (rule 5%): converged. CR9 for patches: f_p xi/eps_1 = 0.017 to 0.145 and f_p lambda/eps_1 = 0.039 to 0.170 over the range run (kappa = 0.7 to 5, r_p = xi); the dependence on kappa is not monotone in lambda units, falling in xi units as kappa grows (0.055, 0.033, 0.017 for delta = 0.3 at kappa = 0.7, 2, 5).

**Holes (r_p = 0.25, 0.5, 1, 2 xi): UNCLEAR for f_p.** E(d) has a first-order jump: for d above a threshold the energy jumps up by 1.1 to 5.8 (e.g. kappa = 0.7, r_p = xi: 12.88 at d = 3.5 and 15.71 at d = 4.0, h = 1/4 (13.04 and 16.38 at h = 1/8); the other radii and kappa behave the same, the jump distance is about r_p + 3 xi at kappa = 0.7, r_p + 3.5 at kappa = 2). Both sides converge (<= 175 iterations) and the cold-start and the warm-start-from-far runs give the same numbers. Reading: the constraint psi = 0 at a site does not hold the winding on that site; for d below the jump distance the winding sits on the hole and the held site is an extra zero (cost about 1.9 to 5), above it the winding is on the held site. The landscape from the rule's method is therefore two branches, and the maximum of abs(dE/dd) across the jump (1.2 to 11 per xi, in the JSON as `fp`) is not a pinning force. What is solid: U_p = E(far) - E(0) (a binding energy, the far branch is the physical vortex plus a hole): kappa = 0.7, h = 1/8: 3.26, 4.28, 5.13, 5.65 for r_p = 0.25, 0.5, 1, 2; kappa = 2, h = 1/4: 3.26, 4.45, 6.12, 7.61; kappa = 5, h = 1/2: 4.40, 6.18, 8.62 for r_p = 0.5, 1, 2 (r_p = 0.25 has no site inside the hole at h = 1/2, so it returns the null). Grid dependence of U_p: kappa = 0.7, h = 1/4 to 1/8: 3.17 to 3.26, 4.09 to 4.28, 5.07 to 5.13, 5.62 to 5.65 (<= 4.7%); kappa = 2, h = 1/4 to 1/8: 3.26 to 3.38 (3.6%) and 4.45 to 4.73 (6.3%, over the 5% rule tolerance for the pin set; the finer grid has only these two radii). The far-branch force beyond the jump is small: 0.15 to 0.37 (kappa = 0.7), 0.08 to 0.26 (kappa = 2), 0.03 to 0.13 (kappa = 5), i.e. the long-range attraction; inside the jump distance the method gives no force. The jump distance (a branch-switch distance, not a capture radius in the sense of the rule) is 2.75, 3.25, 4.25, 5.25 xi (kappa = 0.7, h = 1/8), 3.5, 3.5, 4.5, 6.5 xi (kappa = 2). The bound U_p grows with r_p and falls only logarithmically toward small r_p (3.3 at r_p = 0.25 xi), as a Dirichlet disc of radius r_p does; so the gate "f_p goes to 0 as r_p goes to 0" cannot be assessed here (U_p does not, and f_p is not defined).
To get the hole force one needs a method that keeps the winding on the held site: for example, fix the phase of psi on the ring of neighbours of the held site, or continue a constrained flux-line position by a Lagrange condition on the vorticity. Not run.

**Not run:** gate (ii) the transport-current depinning cross-check (kappa = 2, r_p = xi); gate (iv) the 3D straight tube against the 2D value and the 3D point pin (CR9 3D is UNCLEAR); the vortex near the SN border; kappa = 5 at h = 1/4 and kappa = 2 patches at h = 1/8 and r_p = 1, 2 at h = 1/8 (the slot ended first).

**Verdict CR9: UNCLEAR.** Patches exported and converged; holes need a different constraint.

## 6. Completeness and the cost

Completed: A1 to A9, B1, B2, B4 in full; B3 for kappa = 0.7 (both grids, all 6 landscapes), kappa = 2 (h = 1/4 all 6; h = 1/8 only null, r_p = 0.25 and 0.5 before the 25 minute slot ended), kappa = 5 (h = 1/2: null and the holes and the delta = 0.3 patch; the delta = 1 patch did not finish). Not run: B3 kappa = 5 at h = 1/4 (queued behind the shared lab lock when the report was written); A4 kappa = 10 at h = 1/8.
Measured time (design estimate in brackets): the ring ensemble 9 CPU minutes in total (design 0.8 h); B3 at kappa = 0.7: 6 s per landscape set at h = 1/4 and about 60 s per landscape at h = 1/8; kappa = 2, h = 1/4: about 55 s per landscape, h = 1/8: about 450 s per landscape; kappa = 5, h = 1/2: about 105 s per landscape; A4 80 s for one 2D vortex (kappa = 10, h = 1/4, 230k sites); the radial BVP table for B2 (7 kappa x 5 W) several minutes. Peak resident memory never reached the 2000 MB cap (largest array 960^2 complex). One thread (`OMP_NUM_THREADS=1`); all runs under `flock lab/lab.lock`, each run <= 25 minutes (the cap.sh cooling wait and the other lab's jobs queued ahead account for most of the wall time).

## 7. What this means for the sheet

- T2 and T1 as written, discretised and minimised, reproduce every known limit they should: the self-dual point (2 pi per quantum, no interaction at 6 and 10 xi, kappa_c = 0.7071), the wall energy sign change, the Abrikosov constants and the London energy. The box's functional is the sheet's; nothing in it contradicts T2, T1 or IR2's static branch.
- F-D3 (no kappa adopted): everything above is a function of kappa, and the three regimes differ: type I (kappa < 0.7: merged tubes bind, border wide in lambda), self-dual, type II (kappa > 0.7: quanta repel, R_W > 1). The sheet needs one kappa, or a statement that both signs of R_W are accepted.
- CR7: the border width is 1.35 to 1.5 xi for any kappa, so a sharp border (<= 4 cells at n_c = 1) needs kappa >= 0.5; below that it is xi-limited and wider than a few cells.
- CR12: W_nat from the independent-domain picture is C L/xi_hat with C = 0.11 (1.3 times the geodesic 1/12); the tau_Q exponent is -0.23, not the mean-field -1/3.
