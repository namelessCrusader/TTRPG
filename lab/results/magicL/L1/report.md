# L1 baseline report: ED of ring-exchange quantum spin ice (2026-12-01)

Pass rule: lab/magicL/PASS_RULE_L1.txt (written before the first run; one wording of A3 corrected after the first run, see the file). Code: qsi_ed.py, tests: test_qsi_ed.py (10 tests, all pass). Units g = 1; H = -g sum_h flip + V sum_h flippable-projector; spins on diamond bonds, ice sector, periodic cubic supercells.

## Verdict (Part A, the ED baseline)

- A1 counting: SUPPORTS. Hexagons = number of sites (16, 32, 64), each bond in 6. Ice states 90 (16 sites; equals the brute-force filter of all 2^16), 3618 (32; two vertex orders agree), 2,891,562 (64, of which the zero-winding part 221,628 was used).
- A2 closure: SUPPORTS. Every flip stays in the ice sector, H symmetric, windings constant on all sectors.
- A3 RK point: SUPPORTS. E0 = 0 within 7e-15 in every sector at V = g; non-degenerate; eigenvector uniform (max/min of |psi| = 1.00000000).
- A4 bounds: SUPPORTS (unit tests: monotone and concave in V, E0 <= V n_min).
- A5 symmetry: SUPPORTS. All translations commute with H (0 defects, 16, 32 and 64 sites).
- Part B (QMC photon test) not started; it needs the sign-off. Nothing here says anything about a photon.

## Raw output

```
== cluster (1, 1, 1): sites 16, hexagons 16, ice states 90, connected sectors 48, flippable per state min 0 max 4
   Pauling estimate 2^N (3/8)^(N/2) = 25.6; windings distinct 25; winding constant on sectors: True
   translation covariance defects (ice set, flip graph, counts, hexagons): 0
   sector sizes: frozen (size 1) 42, largest [np.int64(8), np.int64(8), np.int64(8), np.int64(8)]
   RK point V=g: max |E0| over all sectors = 1.89e-15; sectors with a degenerate zero mode: 0
   RK point, largest sector (8 states): E0 = 1.11e-15, first gap = 4.00000, max|psi|/min|psi| = 1.00000000
   g -> -g spectrum symmetry defect (largest sector, V=0): 2.20e-17
   momentum content of the largest sector at V=0 (characters of the 4 translations: eigenvalues): [((1, -1, -1, 1), [-0.0, 0.0]), ((1, 1, 1, 1), [-4.0, 4.0]), ((1, -1, 1, -1), [-0.0, 0.0]), ((1, 1, -1, -1), [-0.0, 0.0])]
   V/g= -2.00  E0= -12.00000  E0/N_hex=-0.750000  ground sector size 8 winding (2, 0, 0)  gaps in it [4.0, 4.0]
   V/g= -1.00  E0=  -8.00000  E0/N_hex=-0.500000  ground sector size 8 winding (2, 0, 0)  gaps in it [4.0, 4.0]
   V/g= -0.50  E0=  -6.00000  E0/N_hex=-0.375000  ground sector size 8 winding (2, 0, 0)  gaps in it [4.0, 4.0]
   V/g=  0.00  E0=  -4.00000  E0/N_hex=-0.250000  ground sector size 8 winding (2, 0, 0)  gaps in it [4.0, 4.0]
   V/g=  0.50  E0=  -2.00000  E0/N_hex=-0.125000  ground sector size 8 winding (2, 0, 0)  gaps in it [4.0, 4.0]
   V/g=  0.80  E0=  -0.80000  E0/N_hex=-0.050000  ground sector size 8 winding (2, 0, 0)  gaps in it [4.0, 4.0]
   V/g=  0.90  E0=  -0.40000  E0/N_hex=-0.025000  ground sector size 8 winding (2, 0, 0)  gaps in it [4.0, 4.0]
   V/g=  1.00  E0=  +0.00000  E0/N_hex=+0.000000  ground sector size 1 winding (4, 0, 0)  gaps in it []
   V/g=  1.50  E0=  +0.00000  E0/N_hex=+0.000000  ground sector size 1 winding (4, 0, 0)  gaps in it []
== cluster (2, 1, 1): sites 32, hexagons 32, ice states 3618, connected sectors 362, flippable per state min 0 max 8
   Pauling estimate 2^N (3/8)^(N/2) = 656.8; windings distinct 69; winding constant on sectors: True
   translation covariance defects (ice set, flip graph, counts, hexagons): 0
   sector sizes: frozen (size 1) 306, largest [np.int64(160), np.int64(160), np.int64(160), np.int64(160)]
   RK point V=g: max |E0| over all sectors = 4.70e-15; sectors with a degenerate zero mode: 0
   RK point, largest sector (160 states): E0 = -1.50e-15, first gap = 0.48312, max|psi|/min|psi| = 1.00000000
   g -> -g spectrum symmetry defect (largest sector, V=0): 1.42e-14
   V/g= -2.00  E0= -22.24621  E0/N_hex=-0.695194  ground sector size 80 winding (0, 4, 0)  gaps in it [1.90887, 1.90887]
   V/g= -1.00  E0= -14.47214  E0/N_hex=-0.452254  ground sector size 80 winding (0, 4, 0)  gaps in it [1.97385, 1.97385]
   V/g= -0.50  E0= -10.65606  E0/N_hex=-0.333002  ground sector size 80 winding (0, 4, 0)  gaps in it [2.00925, 2.00925]
   V/g=  0.00  E0=  -6.92820  E0/N_hex=-0.216506  ground sector size 80 winding (0, 4, 0)  gaps in it [2.02922, 2.02922]
   V/g=  0.50  E0=  -3.34740  E0/N_hex=-0.104606  ground sector size 80 winding (0, 4, 0)  gaps in it [1.98473, 1.98473]
   V/g=  0.80  E0=  -1.30490  E0/N_hex=-0.040778  ground sector size 80 winding (0, 4, 0)  gaps in it [1.89149, 1.89149]
   V/g=  0.90  E0=  -0.64632  E0/N_hex=-0.020197  ground sector size 80 winding (0, 4, 0)  gaps in it [1.84632, 1.84632]
   V/g=  1.00  E0=  +0.00000  E0/N_hex=+0.000000  ground sector size 1 winding (4, 0, 0)  gaps in it []
   V/g=  1.50  E0=  +0.00000  E0/N_hex=+0.000000  ground sector size 1 winding (4, 0, 0)  gaps in it []
== NOTE cluster (2, 2, 1): restricted to |Wx|+|Wy|+|Wz| <= 0 (221628 of 2891562 ice states) for memory
== cluster (2, 2, 1): sites 64, hexagons 64, ice states 221628, connected sectors 205, flippable per state min 0 max 18
   Pauling estimate 2^N (3/8)^(N/2) = 431439.9; windings distinct 1; winding constant on sectors: True
   translation covariance defects (ice set, flip graph, counts, hexagons): 0
   sector sizes: frozen (size 1) 204, largest [np.int64(221424), np.int64(1), np.int64(1), np.int64(1)]
   RK point V=g: max |E0| over all sectors = 6.30e-15; sectors with a degenerate zero mode: 0
   RK point, largest sector (221424 states): E0 = 5.18e-15, first gap = 0.32825, max|psi|/min|psi| = 1.00000000
   V/g= -2.00  E0= -41.50759  E0/N_hex=-0.648556  ground sector size 221424 winding (0, 0, 0)  gaps in it [0.33606, 0.45746]
   V/g= -1.00  E0= -26.16956  E0/N_hex=-0.408899  ground sector size 221424 winding (0, 0, 0)  gaps in it [0.50571, 0.68513]
   V/g= -0.50  E0= -18.96274  E0/N_hex=-0.296293  ground sector size 221424 winding (0, 0, 0)  gaps in it [0.64554, 0.65052]
   V/g=  0.00  E0= -12.17915  E0/N_hex=-0.190299  ground sector size 221424 winding (0, 0, 0)  gaps in it [0.57419, 0.74573]
   V/g=  0.50  E0=  -5.84582  E0/N_hex=-0.091341  ground sector size 221424 winding (0, 0, 0)  gaps in it [0.52581, 0.69074]
   V/g=  0.80  E0=  -2.26570  E0/N_hex=-0.035402  ground sector size 221424 winding (0, 0, 0)  gaps in it [0.44825, 0.66227]
   V/g=  0.90  E0=  -1.11720  E0/N_hex=-0.017456  ground sector size 221424 winding (0, 0, 0)  gaps in it [0.3998, 0.61354]
   V/g=  1.00  E0=  +0.00000  E0/N_hex=+0.000000  ground sector size 1 winding (0, 0, 0)  gaps in it []
   V/g=  1.50  E0=  +0.00000  E0/N_hex=+0.000000  ground sector size 1 winding (0, 0, 0)  gaps in it []
```

## Observations (A6, not pass/fail)

- Many sectors. Hexagon flips alone leave many more sectors than flux windings: 48 sectors on 16 sites (42 frozen single states), 362 on 32, 205 on the 64-site zero-winding set (one giant sector of 221,424 states plus 204 frozen states). Any QMC with plaquette updates only must add loop moves or run sector by sector.
- Small-cluster ground sector. The lowest state at V < g sits in a nonzero-winding sector on 16 and 32 sites (an artefact of tiny tori), and in the giant zero-winding sector on 64 sites (the only one run there). Winding sectors with |W| above 0 were not run on 64 sites (memory), so a lower sector at 64 sites is not excluded.
- Closed forms: on 16 sites the largest sector is complete bipartite K(4,4) with E0 = -4 g at V = 0; the values -4, -2, -0.8, -0.4, 0 at V = 0, 0.5, 0.8, 0.9, 1.0 fit E0 = -4 g (1 - V/g) exactly. On 32 sites E0(V=0) = -6.92820 = -4 sqrt(3) g to 5 digits.
- E0 per hexagon at V = 0: -0.250 (16), -0.2165 (32), -0.1903 (64). It is still moving with size, so no thermodynamic value is claimed. No published small-cluster numbers are cited: the cluster and sign convention of the sources could not be checked offline, so nothing is compared.
- Lowest gap in the giant 64-site sector: 0.574 (V = 0), 0.526 (0.5), 0.448 (0.8), 0.400 (0.9), 0.328 (V = g, exact RK). On 32 sites the gap is 2.03 at V = 0 and 0.483 at V = g. The 64-site gap softens towards the RK point, which is the direction expected for a photon whose speed goes to 0 there, but with one size and no resolved k it is not evidence for it.
- g -> -g: the spectrum is exactly symmetric on 16 and 32 sites (defect 1e-14), so the flip graph is bipartite there and g < 0 is equivalent. (Observed; assumed in L1_DESIGN only for these sizes.)
- 16-site momentum content (4 translations, real characters): the k = 0 block holds the +-4 levels; the 3 zone-boundary blocks hold only zero modes.
- Finite-size at V > g: E0 = 0 is reached by frozen states (no flippable plaquette), so the "ground sector" column at V >= 1 in the raw output is a tie and means nothing.

## Run notes
ED runs under flock lab.lock, cap.sh, nice 19, MEM_CAP 800M, OMP_NUM_THREADS 2, one process. The 64-site run takes about 1 minute. The first 64-site attempt on all 2.9M states died without output under the 800M cap (not confirmed as the cause; the flip graph was the likely size problem), hence the zero-winding restriction.
