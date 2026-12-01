# L1 design: emergent photon from a U(1) quantum link / quantum spin ice model (2026-12-01)

lgt.py is classical with continuous E, so it cannot confine or quantise flux (R2.1). L1 is a NEW model with discrete flux. lgt.py's diagnostics are carried over; its leapfrog is not. Pass rule: PASS_RULE_L1.txt (fixed before any computation).

## Model
- Spin-1/2 on the bonds of the diamond lattice (the sites of the pyrochlore lattice). E_b = S^z_b = +-1/2, flux along A -> B.
- Ice (Gauss) rule at every vertex: sum of E over the 4 bonds = 0 (2-in 2-out). A vertex with sum +-1 is a monopole of unit charge (charge Q = sum E, in units of 1/2 flux per spin).
- Hamiltonian in the ice sector, on the hexagons h (6-rings): H = -g sum_h (U_h + U_h^dagger) + V sum_h (P_h^R + P_h^L), where U_h flips a circulating hexagon, and P projects on the two circulation states. g = 1 sets the unit. Cubic quantum link alternative (square plaquettes, E = +-1/2 on cubic links): same structure, kept as a cross-check, not the first target.
- Exact points: V = g is the Rokhsar-Kivelson point, H = g sum_h (|R>-|L>)(<R|-<L|) >= 0, with an equal-weight zero-energy ground state in every sector (verified in ED). The Coulomb (U(1) spin-liquid) phase is expected on the V < g side (Hermele, Fisher, Balents 2004; Shannon et al. 2012); the lower edge of the window is measured, not assumed.
- Mapping to Level 0: E is the rotor angular momentum, U_h the plaquette rotor term; the exchange partner (magic branch) is a second copy plus a cross-plaquette term (L2).

## Sign-free condition
All off-diagonal elements are -g <= 0 in the S^z basis, so the ground state is positive and QMC has no sign problem for g > 0 and any V. Verified: the ED spectrum is invariant under g -> -g for the 16 and 32 site clusters (bipartite flip graph), so g < 0 is equivalent there. Static test charges (a changed Gauss rule at chosen vertices) keep the structure. NOT sign-free (not assumed): dynamical monopole hopping with frustrated sign, chiral or Berry terms (L3 goes classical, as the reviewer advised).

## Algorithm (planned)
1. Baseline: exact diagonalisation (qsi_ed.py), 16, 32 sites, and 64 sites in the zero-winding sector. Certifies the Hamiltonian, the sectors and the sign-free structure. No photon can be resolved at these sizes.
2. Main: stochastic series expansion in the ice sector (one process): operator string of diagonal projectors (V) and hexagon flips (-g); diagonal updates plus a worm/loop update that flips along closed flux loops (needed because plaquette-only updates freeze in winding sectors; ED shows many winding sectors and, on small tori, frozen states). Measurement in imaginary time: the transverse E correlator C(k, tau) for omega(k); equal-time S_E(k), S_B(k) (B is the hexagon flux); plaquette structure factor (order check); winding fluctuations.
3. Cross-check at T = 0: Green's function / projector Monte Carlo (sign-free, positive walkers) for E0 per plaquette against ED at the sizes ED reaches. Excited states are not available from it, so it only validates energies.
4. Fallback if SSE autocorrelation is bad near RK: worldline loop update with larger beta steps; or reduce to V/g <= 0.5.

## Sizes the laptop can reach
- ED: 64 sites winding-0 sector, 221,424 states in the giant sector, about 1 minute per V point at one process. 128 sites (2^128 (3/8)^64 is about 1.8e11 ice states) is out of reach.
- SSE: L x L x L cubic cells (16 L^3 sites): L = 3..6 is 864 to 3456 sites; operator strings of a few 1e4; memory well under 800 MB; planned cost of the order of an hour per (L, V, seed). k = 2 pi n / L with n = 1, 2 gives k of 1.05 and 2.1 at L = 6 (in units of the inverse cubic cell): two usable small-k points, so the dispersion test is a slope test, not a high-resolution curve.

## Diagnostics carried over from lgt.py
| lgt.py | L1 |
|---|---|
| Gauss residual G = div E + pi | integer divergence of every sampled configuration; must be exactly 0 (a bug detector for the updates) |
| dispersion fit c^2 = K<cos theta_p> | omega(k) from imaginary-time decay at k = 2 pi n / L; fit omega^2 = D^2 + c^2 k^2; c against g and V |
| Coulomb/Yukawa fit | field of two static charges, E(r) r^2, and -dU/dr, for the 1% Coulomb target |
| monopole count | 3-in 1-out vertex density in a charge-extended side run |
| Wilson loops | flux-language area/perimeter law between static charges (confinement test) |
| equal-time S(k) | S_E S_B proportional to k^2 independent of c |

## What can go wrong
- Hexagon-only dynamics have extra conserved quantities on small tori (many sectors found in ED); SSE needs winding-changing loop moves or must be run per winding sector.
- Near V = g the photon softens (the speed goes to 0); beta must grow like 1/c.
- Boundary: finite L gives a Coulomb fit that may miss 1% at L <= 6; the pass rule marks that UNCLEAR, not REFUTED.
