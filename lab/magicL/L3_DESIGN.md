# M-Lab 3 design: the chiral phase-field box (3a) and the charge-2 Ginzburg-Landau box (3b) (2026-12-05)

Authority: frozen Level 1 sheet v1.5.1 (docs/magic-level1-sheet.md), reply 11 section 4, D12 and C147-C155 in docs/magic-science.md, docs/magic-L0-target.md item 4 and 5. Pass rules, written before any code and never edited after: `PASS_RULE_M3B.txt` (run first, it is cheaper and its checks are exact) and `PASS_RULE_M3A.txt`. Style follows `PASS_RULE_M2.txt` and `l1_toy.py`: one small core module per box, drivers and report in a second file, tests separate. Planned files (none exist yet): `l3b_gl.py`, `l3b_checks.py`, `test_l3b.py`, `l3a_q.py`, `l3a_topo.py`, `l3a_checks.py`, `test_l3a.py`. Results to `lab/results/magicL/M3/` (`report.md`, per-run JSON, checkpoints).

Every run: one process, `MEM_CAP=2000M flock lab/lab.lock nice -n 19 cap.sh lab/.venv/bin/python ...`, CPU only, numpy and scipy (scipy 1.18.1 is in the lab venv), at most about 20 minutes per lock hold, every run checkpoints (state arrays as .npy plus a JSON cursor) and resumes from the checkpoint.

## 0. What the boxes are, and what they are not

Both boxes are classical continuum field theories on a grid of spacing h, far finer than the engine's 5 cm cell. They do not step `src/voxel`. They measure the dimensionless Bucket C ratios that the sheet's laws predict (CR1-CR9, CR12), so that the sheet's dials can be placed against the cases. Nothing here is tuned to make a case pass: the only free inputs are the sheet's own dials and the real-material ratios of B11 (Coles 1978 (u)), and each scan reports its whole range.

Both boxes work in nondimensional units, so each ratio is a pure number plus its dependence on one or two dimensionless dial groups (3a: the core-to-pitch ratio q0 xi_N and the reduced temperature theta; 3b: kappa = lambda/xi). The sheet's dials K and p enter only by scaling, which is why 3a reports c_ret = barrier/(K p) and lets A9 turn it into kT.

Level 1 is the constitution. A box result that contradicts a sheet law is reported as a Level 1 finding (the sheet is not edited by this lab, and not edited by the box). Seven sheet questions turned up while reading the sheet to write this design, F-D1 to F-D7 in section 6; they are to be put to the sheet owner and the reviewer, and the boxes use the reading stated there.

## 1. Box 3b: charge-2 Ginzburg-Landau (run first)

### 1.1 Equations exactly as the sheet gives them

T2 condensate: E_C = integral [ u_C n_s + b n_s^2/2 + (hbar^2/2m*) abs(D psi)^2 ] dV, D = grad - i 2 q_M A_M/hbar, n_s = abs(psi)^2, b > 0; dynamics use a = alpha (T - T_pair), F_C the same with a in place of u_C. T1 supplies the magnetic term abs(B_M)^2/(2 mu_M0). IR2 is the electrochemical TDGL (Schmid; Tinkham ch. 11).

Statics. At a stationary state d_t = 0, D' = 0 and j_n = 0 (no carrier current at equilibrium), so IR2 reduces to the Ginzburg-Landau equations, the Euler-Lagrange equations of E_C + the magnetic term, with a(x) given. The static quantities CR7-CR9 are therefore properties of that functional and need no carrier dynamics. This is a stated reduction, not a gap: the dynamic carrier part of IR2 is booked in M-Lab 2 (C1, M-1). The box also runs the gauge-covariant gradient flow of that functional (the D' = 0 branch of IR2 with real relaxation rates) to reach the minima, and checks that the energy falls monotonically (IR2's Q >= 0 in the closed, static limit).

Nondimensionalisation (the standard Ginzburg-Landau scaling, derived here so the code and the checks use one convention). With a < 0: psi_0^2 = n_s0 = -a/b, xi^2 = hbar^2/(2 m* abs(a)), lambda^2 = m*/(mu_M0 (2 q_M)^2 n_s0), kappa = lambda/xi, Phi_0M = h/(2 q_M), mu_M0 H_c^2 = a^2/b. Lengths in xi, psi in psi_0, A in Phi_0M/(2 pi xi), energy density in a^2/b. Then

  f = -abs(psi)^2 + abs(psi)^4/2 + abs((grad - i A) psi)^2 + kappa^2 abs(curl A)^2,

lambda becomes kappa, the flux quantum is 2 pi (in these units flux is the integral of curl A), the thermodynamic critical field is B_c = 1/(sqrt(2) kappa) in the unit Phi_0M/(2 pi xi^2), and the energy per unit length of a flux tube is in units of (a^2/b) xi^2. Gradient flow: d_t psi = -D^2 psi... that is, d_t psi = -(delta F/delta psi*), sigma_hat d_t A = -(delta F/delta A), sigma_hat = 1 (the ratio of the two relaxation times is ASSUMED in the sheet's IR2 (a real relaxation rate on the affinity); statics do not depend on it, and one control run varies it by 10 and 0.1).

Where the sheet is silent: kappa. The sheet fixes only lambda_L <= dx (A10 upper edge, assumed) and lists no dial for xi. The boxes therefore scan kappa over {0.05, 0.3, 0.5, 1/sqrt(2), 1, 2, 5, 10} and report each ratio as a function of kappa. This is Level 1 finding F-D3. Near T_pair, xi(T) = xi_0/sqrt(1 - T/T_pair) diverges (a is linear in T, ASSUMED in the sheet), so borders are only sharp away from T_pair; reported, not scanned.

### 1.2 Grids, discretisation, steppers

Gauge-invariant lattice (Kogut-Susskind, compact): psi at sites, U_{x,mu} = exp(-i h A_mu) on links. Gradient term (1/h^2) sum abs(U psi_{x+mu} - psi_x)^2, magnetic term kappa^2 theta_p^2/h^2 per plaquette with theta_p the oriented link-product angle folded into (-pi, pi]. This is exactly gauge invariant, keeps the flux through any closed set of plaquettes equal to 2 pi times an integer for vortex counting, and is second-order accurate. The energy is the exact discrete functional; the gradient is its exact derivative (unit-tested against finite differences).

Geometries, h and boundaries:
- 1D planar (borders, SN wall): x grid, a(x) a step, ends with natural boundary (the border); h in {xi/8, xi/16, xi/32}.
- Radial reference (isolated vortex, axisymmetric): scipy solve_bvp on f(rho), a(rho), tolerance 1e-10, rho_max = 12 lambda or 12 xi, whichever is larger; this is the independent analytic-grade reference for the 2D code.
- 2D disc/square, isolated vortex: square of side 2R, R = 6 max(xi, lambda) (4 for the convergence study), psi fixed to the winding-one London form on the edge and A to the London tail (Dirichlet); h in {xi/4, xi/8, xi/16}; and one check with R doubled.
- 2D periodic cell, Abrikosov lattice: cell area 2 pi N_v/b with N_v = 1 (square and triangular cells), twisted periodic boundary conditions with the two holonomies as state variables; h in {xi/6, xi/12, xi/24}.
- 3D: straight tube against the 2D answer (periodic along the tube, length 12 xi, h = xi/4), and a localised pin with a bent tube, box 40 xi (h = xi/2, then xi/3).

Minimisation: L-BFGS (scipy, m = 20) on the real vector (Re psi, Im psi, link angles), with gradient norm tolerance 1e-9 (statics) and a gauge-fixed start. Gradient flow (for the monotonicity check and the dynamics control): semi-implicit step, Laplacian implicit (FFT/DST), nonlinearity and link torque explicit, step halved until the energy does not rise.

Pinning landscape. Engraved geometry is a region where the condensate is weakened: (i) a cylindrical hole with psi = 0 and radius r_p in {0.5, 1, 2} xi; (ii) a patch with a reduced to (1 - delta) a, delta in {0.3, 1}; (iii) the border of the film (a vortex near an SN wall, image pull). The energy as a function of the vortex position E(x_c) is found by minimising with psi forced to zero at one site x_c, in 13 positions from the pin to 6 max(xi, lambda) away, warm-started; the pinning force per length is f_p = max abs(dE/dx_c), as the maximum of a cubic-spline derivative. The lattice-site constraint has its own Peierls-Nabarro term; the control with no engraving must give a landscape flatter than 1e-3 of the engraved f_p and shrinking with h. An independent cross-check at one case lets the vortex move under a uniform transport-current coupling and finds the depinning current by continuation.

Natural winding (CR12). The ring is a 1D loop of circumference L_ring/xi_0 in {64, 128, 256}, with the stochastic TDGL (Langevin noise by fluctuation-dissipation, IR10) in the semi-implicit Euler-Maruyama step, h = xi_0/2, dt = 0.05 tau_0; a is ramped from +1 to -1 linearly in time over tau_Q in {20, 80, 320} tau_0 (the Zurek 1985 quench; mean-field exponents, so the freeze-out length goes as tau_Q^(1/3)); winding W = (1/2 pi) sum of the folded link phase differences; 2000 realisations per point, vectorised across realisations. Reported: the standard deviation of W against sqrt(L_ring/xi_hat), where xi_hat is the measured freeze-out length (the correlation length of the phase at the moment amplitude saturates).

### 1.3 What each run measures and which ratio it decides

| Run | Measures | Decides |
|---|---|---|
| 3b.V (validation) | uniform condensation energy; gauge invariance; flux quantisation; radial vortex against solve_bvp; kappa = 1/sqrt(2) BPS exactness; SN wall surface energy sign change at kappa = 1/sqrt(2) and the type-I limit; Abrikosov beta_A and slope near H_c2; grid convergence order 2 | nothing, gates 3b.B to 3b.D |
| 3b.B border | width of abs(psi) over the SN border (10% to 90% rise), decay length of B in the superconducting side, against xi and lambda | CR7 (xi/lambda and w/lambda against kappa); R0 T10 sharp borders |
| 3b.C tube | energy per length of one quantum (kappa scan), of two merged quanta (type I against II), enclosed flux fraction against radius | CR8; and C154: radius r_99 enclosing 99% of the flux, hence where the Aharonov-Bohm phase of a charge-q_M test wave around the tube is pi (half of the pair quantum) |
| 3b.D pin | f_p xi/epsilon_1 and f_p lambda/epsilon_1 for the pin shapes, 2D and 3D | CR9; the engraving (D13b anchors, C177 context) |
| 3b.E ring | sigma_W against L_ring/xi_hat and tau_Q | CR12 (OQ33, A6 lower edge) |

C155 (a helical spell round a half-integer disclination loop) is a chiral-sector bookkeeping case and is not decided here; 3a measures only its precondition (a half-integer line with the right winding, T8). Say so in the report.

### 1.4 Compute and memory (estimates, calibrated on a micro-benchmark of the 3D stencil: 0.5 to 0.7 microseconds per cell-evaluation unoptimised under nice 19; 1 to 1.5 microseconds per site is assumed below for the real code, three times margin on the iteration counts)

| Part | Largest array | Cost | Wall |
|---|---|---|---|
| validation (all) | 1D, 2D 256^2 | 3e4 evals | 0.3 h |
| radial reference | 1D | seconds | 0 |
| isolated vortex, 8 kappa x 3 h (kappa = 10 at h = xi/16 is 960^2 sites: 14 MB per field) | 0.9 M sites | 4000 evals x 1.2 us x N | 3 h |
| Abrikosov cells, 8 kappa x 3 h x 5 B | below 150^2 sites | small | 0.3 h |
| border and SN wall (1D) | tiny | seconds | 0.1 h |
| pinning landscapes, 3 kappa x 3 pins x 3 types x 13 positions | 240^2 sites | 300 evals each | 2 h |
| 3D tube check and one 3D pin, 4 cases | 0.5 M sites x 4 fields | 3000 evals x 0.8 s | 2.7 h |
| ring ensemble 3 L x 3 tau_Q x 2000 | 2000 x 256 | 1.3e10 element-steps at the largest | 0.8 h |
| **Total 3b** | peak resident under 600 MB | | **about 9 CPU hours, about 28 lock slots of 20 min** |

## 2. Box 3a: the chiral phase-field box (decides D12)

### 2.1 Equations exactly as the sheet gives them

State: Q_ij, symmetric traceless, five fields. E_K (T4) = integral [ a_Q S^2 - b_Q S^3 + c_Q S^4 + (L/2) abs(grad Q)^2 + 2 (q0 L) eps_ikl Q_ij d_k Q_lj ] dV + integral s_def dV + sum E_knot, c_Q > 0, q0 = 2 pi/p. IR3: d_t Q = -(1/gamma_1) dE/dQ (overdamped gradient flow, projected on the symmetric traceless space), so dE_K/dt = -(1/gamma_1) integral abs(dE/dQ)^2 <= 0. T6 adds E_ss = -integral [ g_chi h_s eps_ikl Q_ij d_k Q_lj + g_Q Q_ij S_ij ] dV with S_ij = f (a_i a_j - delta_ij/3) (the box uses the aligning field a = z). IR4: annealing and avalanche, rate exp(-E_a/kT); burst f_burst of s_def past a cap. The box is the model of s_def and E_knot: in the resolved box neither is a separate term, they are what the resolved Q field produces (defect energy and knot energy are the Frank and Landau energy of the cells; L2, no double count, as the sheet says: a knot resolved above 2 dx is dissolved into Q).

Full-Q form of f_LdG (finding F-D1). The sheet writes f in S, uniaxial only. For a biaxial core one needs the invariants. The box uses the unique extension with the same uniaxial limit: S^2 := (3/2) tr Q^2, S^3 := (9/2) tr Q^3, S^4 := (9/4) (tr Q^2)^2 (for Q = S (n n - delta/3): tr Q^2 = 2 S^2/3, tr Q^3 = 2 S^3/9, as the sheet's own derivation states). A traceless symmetric 3 x 3 tensor has one cubic and one independent quartic invariant (tr Q^3, (tr Q^2)^2), so this is the general fourth-order form, with no further choice.

Uniaxial reductions (sheet derivation, reproduced as checks): K = 2 L S^2; a helix n = (cos qz, sin qz, 0) has eps_ikl Q_ij d_k Q_lj = S^2 tau_w with tau_w = -q, so the density is L S^2 (q^2 - 2 q0 q), minimum at q = q0, pitch p = 2 pi/q0, energy density -L S^2 q0^2 = -K q0^2/2 below the untwisted state. The factor 2 in "2 q0 L" is what makes q0 equal the pitch wavenumber; the sign fixes the handedness only.

Nondimensionalisation. Lengths in 1/q0 (so the pitch is 2 pi), Q in S_0, energy density in L S_0^2 q0^2 = K q0^2/2, time in gamma_1/(L q0^2), with S_0 the equilibrium order parameter of the Landau part. The remaining dimensionless inputs are three: S_NI = b_Q/(2 c_Q) (the nematic-isotropic coexistence value; the box takes 0.40, a 5CB-like value (u), B11), the reduced temperature theta = 4 a_Q c_Q/b_Q^2 (theta = 1 is coexistence; the nematic spinodal is 9/8; S_0 = (b_Q/8c_Q)(3 + sqrt(9 - 8 theta)); theta in {0.5, 0.8, 0.95}), and the core-to-pitch ratio eps = q0 xi_N with xi_N^2 = L/(c_Q S_NI^2) (eps in {0.8, 0.5, 0.3}, the real nematic range is about 0.3 to 0.006 for p/xi from 20 to 1000, so the box extrapolates in eps, see 2.5). The sheet's A9 (K p) and A11 (gamma_1) are the scales these are measured against.

### 2.2 Grids, boundary conditions, discretisation, steppers

Cubic grid, spacing h = 0.4 xi_N (p/h = 2 pi/(0.4 eps): 19.6, 31.4, 52.4 for the three eps). Discrete energy: nearest-neighbour differences for (L/2) abs(grad Q)^2 (exact seven-point Laplacian), central differences for the chiral term (checkerboard modes are penalised by the nearest-neighbour term, q0 h <= 0.4 is the guard), pointwise Landau term. The gradient is the exact derivative of this discrete energy (unit test against finite differences to 1e-7 relative).

Geometries (G1, G2, G3 are eps = 0.8, 0.5, 0.3):
- Confined slab: thickness d = p, lateral 2p x 2p periodic in x, y, strong homeotropic anchoring (Q = S_0 (z z - delta/3) fixed) on both plates. The experimental setting of toron and hopfion in a chiral nematic is d/p about 1 (Smalyukh, Lansac, Abbott, Nature Materials 9, 139 (2010); Ackerman and Smalyukh, Phys. Rev. X 7, 011006 (2017); Chen, Ackerman, Alexander, Smalyukh, Phys. Rev. Lett. 110, 237801 (2013): figures recalled from memory, to be verified against the papers before the checks that use them run, and marked (u) until then). Cells: 20x40x40 = 32 k (G1), 32x63x63 = 127 k (G2), 52x105x105 = 574 k (G3).
- Twisted cell (yield and burst): d = 2p, planar anchoring, lateral 2p periodic, the top plate rotated by Theta about z, the bottom fixed. Cells: 40x40x40 = 64 k (G1), 64x63x63 = 254 k (G2).
- Quench cube: 2p periodic in all three directions, random Q start, 40^3 = 64 k (G1), 63^3 = 250 k (G2).
- Pair box (fusion): 4p x 2p x p slab, 20x80x40 = 64 k at G1.
- Bulk 1D (z only) for the unwinding-field check: 4 pitches, 400 cells, eps = 0.1.

Time stepping: relaxations to minima use L-BFGS on the five-component vector (a Frobenius metric weighted by h^3); real dissipative dynamics (yield, burst, annealing times) use gradient flow with a semi-implicit step (Laplacian implicit with FFT in x, y and DST or DCT in z, everything else explicit), step halved until the discrete energy does not rise; the dissipation Q(t) = (1/gamma_1) integral abs(dE/dQ)^2 is accumulated and compared with -dE/dt as a closure check.

Minimum-energy path (the barrier, CR1, CR2, CR6). A 40 kT barrier cannot be sampled by Langevin dynamics (the escape rate at a barrier of 40 kT is e^-40 = 4e-18 of the attempt rate), so the box finds saddles. (1) Edge tracking: bisect a one-parameter family of initial conditions between a state that relaxes back to the knot and one that collapses, until the flow dwells at the edge state (bisection to 1e-8 in the parameter); the plateau energy is the saddle energy up to the second-order error of the dwell. (2) The string method (E, Ren, Vanden-Eijnden, Phys. Rev. B 66, 052301 (2002)) with 16 images, reparametrisation by equal arc length in the h^3 Frobenius metric every 20 steps, starting from the edge-tracking trajectory, to get the whole path. (3) The climbing-image refinement (Henkelman, Uberuaga, Jonsson, J. Chem. Phys. 113, 9901 (2000)) of the highest image. A saddle is accepted only if a Lanczos spectrum of the Hessian (scipy eigsh on a LinearOperator, Hessian-vector products by central differences of the exact gradient) shows exactly one negative eigenvalue beyond the zero modes. Convergence of the path: maximum component of the force perpendicular to the path below 1e-4 of the force scale, barrier changed less than 2% between 16 and 32 images (G1 only).

Topology. Hopf index of a director field by the preimage-linking number of the preimages of two distinct points of the sphere (Ackerman and Smalyukh 2017) and, as the second method, by (1/16 pi^2) integral A.B with B_i = (1/2) eps_ijk F_jk, F_ij = n.(d_i n x d_j n), curl A = B, A from a periodic Poisson solve (FFT). The preimage method is the primary (integer by construction). Point defects (hedgehogs) in a toron are counted by the degree of n on small spheres around each cell where S falls below 0.3 S_0. Disclination lines (the s_def, the tangle density rho_t): the set where the uniaxial order drops below 0.5 S_0 or the biaxiality exceeds 0.5, thinned to a skeleton, length per volume and number of closed loops and linked pairs (linking by the Gauss integral of the skeleton).

### 2.3 What each run measures and what it decides

| Run | Measures | Decides |
|---|---|---|
| 3a.V validation V1-V7 | exact discrete gradient; helix pitch and energy; Belavin-Polyakov energy convergence; Hopf-map topology tool; unwinding field of the cholesteric; monotone energy and topological conservation under the flow; grid convergence of a barrier | nothing, gates the rest |
| 3a.T1 existence | relax Hopf-map starts of diameter {0.5, 0.75, 1.0, 1.5} p, d/p in {0.8, 1.0, 1.2} (G1), and {0.75, 1.0} p at d/p = 1 (G2, G3); the Hessian spectrum; diameter, Hopf index, hedgehog count, energy E_1 of each minimum | knot stability at the pitch (C187, D1b); gates the barrier |
| 3a.T2 barrier | saddle between the knot and the unknotted state: c_ret = E_saddle/(K p) minus the knot energy over K p (CR1), and E_knot/(K p); kT map by K p (CR2) | CR1, CR2, W9 (A9 lower edge), C151 |
| 3a.T3 fusion | E_2 against 2 E_1 for the relaxed two-knot state, the barrier from the separated pair to the fused state and back (string method), the linking change at the saddle; the pulse is the T6 field -g_Q Q S with the box's S and the effective-chirality shift g_chi h_s | CR3 |
| 3a.T4 yield | quasi-static loading, Theta in 60 steps from 0 to 6 pi, release after each of 10 values; the residual defect set; the spinodal twist; the nucleation barrier by edge tracking at three Theta; the stored energy density at the spinodal | CR4, C152 |
| 3a.T5 arrest and anneal | quench ensemble (12 seeds at G1, 6 at G2), flow to stationarity or 8000 steps; rho_t(t); fraction arrested; annealing barrier of 3 arrested states by edge tracking and the string method at theta = 0.5, 0.8, 0.95 | CR6, C147, C148, C150 (permanence), C151 |
| 3a.T6 burst | over-driven loading at a rate 100 times slower than the relaxation time, dissipation power series, events, f_burst, the defect-set change at the largest event, the residue (pocket) | CR5, C150 |
| 3a.T7 carried knot | the relaxed knot under affine strain (volume preserving, up to 20%) and rigid rotation; knot energy, Hopf index and whether it stays one object | the O2 clause "M-Lab 3a checks it stays bound"; report only |
| 3a.T8 half-integer line | a relaxed half-integer disclination line (winding of the director by pi); its core energy per length | the C155 precondition; report only |

Cases not decided by the box: C149 (grain and ley lines: Leslie-Ericksen flow alignment needs flow, absent from IR3 as written; the sheet's "Q carried with matter" has no strain-induced alignment term, F-D6) and C153 (leaks: the semi-closed loop's mismatch, a Level 1 circuit result). They are D12's "easy wins" and are decided on the sheet and in M-Lab 2.

### 2.4 Compute and memory (estimates)

Cost per energy-and-gradient evaluation is taken as 1.5 microseconds per cell (G1 0.05 s, G2 0.19 s, G3 0.86 s; the twisted cell and cube at G1 0.1 s, at G2 0.38 s). A 16-image string at G3 is 370 MB of states, plus about 150 MB of temporaries.

| Part | Evaluations | Wall (one process) |
|---|---|---|
| 3a.V all | 3e4 | 0.4 h |
| 3a.T1: 12 relaxations at G1 x 4000; 2 at G2; 2 at G3; Hessian spectra (3 at G1, 2 at G2, 1 at G3, 1000 products each) | 4000 per relaxation | 0.6 + 0.4 + 1.9 + 0.5 = 3.4 h |
| 3a.T2: edge tracking (20 bisections x 400 evals) at G1 grid h/xi = 0.4, 0.2, 0.13 (the grid study: 0.1 h, 0.9 h, 2.9 h), at G2, at G3; string methods at G1 and G2; climbing image at G3 | | 4.0 + 1.0 + 4.3 + 0.6 + 2.5 + 2.3 = 14.7 h |
| 3a.T3 fusion: relax pair (7 min); string both ways | | 1.5 h |
| 3a.T4 yield: loading continuation (60 x 400) at G1, G2 (the G2 ramp 2.6 h); 10 releases x 2000; 3 edge-tracking nucleation barriers | | 0.6 + 2.6 + 0.5 + 1.3 = 5.0 h |
| 3a.T5: 12 seeds x 8000 at G1; 6 seeds x 5000 at G2; annealing: 3 states x 3 theta, edge tracking and string | | 2.6 + 3.1 + 3.5 = 9.2 h |
| 3a.T6: 8 over-driven runs x 20000 steps at G1 | | 4.3 h |
| 3a.T7, T8 | | 1.0 h |
| **Total 3a, full plan** | | **about 40 CPU hours (about 120 lock slots)** |
| **Decisive subset** (V, T1 at G1 and G2, T2 at G1 and G2 with the grid study, T4 at G1, T5 at G1, T6 at G1; no G3, no string at G2 beyond the saddle) | | **about 17 CPU hours (about 50 slots)** |

The estimates are good to a factor of about 3. The first checkpointed run of each part times itself, writes its measured cost per evaluation to the report, and the plan is rescaled in the report (the rule does not change; what is dropped under the budget is named, and a part that is dropped makes its verdict UNCLEAR for that test, not a pass). The G3 runs and the string refinements at G2 are the ones to drop first. Memory peak: under 800 MB (G3 string), under 400 MB for everything else.

### 2.5 Extrapolating in the core ratio

The barrier of a point-defect-mediated unwinding scales with the core size, so c_ret goes as eps to the first power at small eps (cost of a defect core K xi_N times a number) plus a term that does not depend on eps from the elastic distortion at the pitch. The box fits c_ret(eps) = c_0 + c_1 eps over the three values of eps (G1, G2, G3), with the grid-converged G1 value as the error scale, and reports c_ret at eps = 0.3 (measured) and at eps = 0.1 (extrapolated, flagged) with a band from fitting c_0 + c_1 eps and c_0 + c_1 eps + c_2 eps^2. The decision rule uses the measured eps = 0.3 value and the extrapolated band together, and a verdict that rests only on the extrapolation is UNCLEAR.

## 3. D12: how it is decided

D12(a) in docs/magic-science.md says: the crystal sector is retired and D1 revised to two sectors if arrested tangles, the nucleation threshold and avalanche bursts meet C147-C153; only if permanent mineral-style cracking or century-long static scars are genuinely missed does lab step L4 return. The pass rule (PASS_RULE_M3A.txt) turns this into a table with three outcomes:
- HOLDS (crystal sector retired): validation passes; knots exist at the pitch; the barrier gives c_ret >= 0.01; a yield threshold exists with CR4 >= 0.1; arrested tangles exist in at least half of the quenches with annealing barrier c_a >= 0.01; the same K p satisfies retention and annealing together (a nonempty K p interval); bursts occur with f_burst >= 0.3 and leave a pocket.
- RETURNS (L4 returns): validation passes and century scars are missing (no arrest, or c_a < 0.001, or an empty K p interval with both sides measured), or permanent cracking is missing (every over-driven run heals completely).
- UNCLEAR: anything else, including a failed validation, an unconverged barrier, a part not run, a result between the HOLDS and RETURNS thresholds, and a result that only the extrapolation in eps supports. A failure of the knot or yield test alone is not a crystal-sector result; it is reported as a Level 1 finding on T4 (D12's text names only scars and cracking as the reasons L4 returns).

## 4. Order of work

1. 3b validation V (exact, cheap), then 3b.B-3b.E. The 3b numbers feed A6 (CR12, CR8) and A10 (CR7), which the window solver is waiting for.
2. 3a validation, 3a.T1 at G1, 3a.T2 grid study at G1, then the rest at G1, then G2, then G3 as the budget allows. The decisive subset is run first and the verdict stated from it only if every part of the table in the pass rule that it needs is present.
3. A report `lab/results/magicL/M3/report.md`: per check PASS or FAIL, the measured value with its error bar, the grid study, the Level 1 findings, a table of exported ratios, and the verdict words of the pass rule. A deviation from the pass rule is never edited in; it is a new dated file.

## 5. Decisions the report returns (summary)

D12 decision criteria: section 3 above and PASS_RULE_M3A.txt part D. Expected compute: 3b about 9 CPU hours (about 28 slots); 3a about 40 CPU hours in full, about 17 for the decisive subset; the two together about 49 hours, or 26 for the decisive subsets, to be stretched over days under the shared lab lock.

## 6. Sheet questions found while designing (to the sheet owner and the reviewer; the sheet is not edited here)

- F-D1. T4 gives f_LdG for uniaxial Q only; the biaxial cores of a knot or a disclination need the invariant form. The box uses the general fourth-order form (tr Q^2, tr Q^3, (tr Q^2)^2). Please state it in T4.
- F-D2. IR3 has no noise and IR4's rate is exp(-E_a/kT): the activation rests on the attempt rate (B5, tau_0 1e-9 to 1e-12 s (u)), which the box does not compute. The box reports barriers and uses tau_0 from B5; the sheet should say the prefactor is a Bucket B number, not a box output.
- F-D3. kappa = lambda/xi is not a dial and not a computed ratio; CR7, CR8, CR9 are functions of it. Either add it to Bucket A with a window or derive it from the sheet's own inputs (T_pair, m*, b).
- F-D4. T2 makes a depend on tau_w (the chiral twist) and on rho; the two sectors are coupled through T_pair(rho, tau_w). 3b holds a fixed and does not test the coupling; a combined box would be needed if D2 and D12 interact (for example a ring in a twisted region).
- F-D5. a(T) linear in T gives xi diverging as T goes to T_pair: borders and hence the doorway ring (gate (i)) soften near T_pair. The sheet's gate margin n_s >= n_s0/2 is the only guard; CR7 is reported at several a to give it a number.
- F-D6. "Q_ij carried with matter" has no strain coupling in IR3; an affine strain of the carrier changes Q only through the advection, with no flow alignment term (Leslie-Ericksen or Beris-Edwards). C149 (ley lines) needs one; say whether it is a sheet addition or a case the sector does not meet.
- F-D7. T6's g_chi term and T4's q0 term have the same form, so a spin field h_s shifts the effective chirality to q0 + g_chi h_s/(2 L) at fixed S. The box uses this as the gauge pulse. If a pulse that changes q_eff is not what "gauge pulses fuse knots" (L0 item 5) means, T3 has to be redone with the intended coupling.
