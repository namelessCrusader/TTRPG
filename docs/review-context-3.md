# MARK1: what we did after reply 9

2026-12-02. This follows docs/mark1-record.md, docs/review-context-1.md and docs/review-context-2.md, and the reviewer's replies in references/ (mark_1_reply_1 to _9 and _9-com).

It covers:
- the decisions settled with the reviewer;
- the three tracks built since the owner's go on 2026-12-01: the engine follow-up, the mind lab's stage B3, and the start of the magic lab;
- what they found;
- a proposal to reconcile before building further;
- questions for the reviewer.

## 0. In one page

**Decisions.**
- **D9:** the build order (performance → gas flow → MVP-1 → contact-only M1).
- **D10:** diagnose the loosened limits.
- **D11:** the magic slice order M1 → M3 → M2 → M4-M7, sliced by mechanism.
- **D12:** the crystal sector deferred; cases C147-C153 decide.
- **D13 and D13b:** doorways from physics only; a frame-matched crossing, with the recoil on the anchors.

All recorded with the reviewer's replies.

**The engine follow-up: four lanes, all verified.**
- The fire test now checks the source's range.
- Lifting and climbing are billed to the body.
- All four loosened limits have named causes; none was a bug.
- Mass and fluid are now float64.

The end checks found 16 failing tests, the same in the snapshot taken before these lanes. They came in with wave 15 batch 3, whose merged tree never had a full-suite run. The tree is uncommitted until they are fixed.

**The mind lab, stage B3.**
- The full learned mind's dead share fell from 0.267 to 0.019, equal to the hand-written rules, and kin care emerged.
- The owner's bar still fails on depletion: the learned minds burn about twice the rules' food.

**The magic lab start.**
- The L0 target page, the L1 design, and the L1 pass rule.
- An exact-diagonalisation baseline of quantum spin ice on 16, 32 and 64 sites; all its exact checks hold.
- The photon test (Part B) waits for the owner's sign-off.

**The finding that matters most:** we have been building three tracks without one map of how they connect. Section 5 proposes a reconciliation before any new building.

## 1. Decisions settled with the reviewer (2026-11-29)

| Decision | Settled | Reply |
|---|---|---|
| D9 the build order | (c): the batch 3 follow-up → the performance and seams lane → the gas-flow lane → the default climate → MVP-1 → contact-only M1 → healing → 15c (split) → 15d → 15e → 16a → 16b → the rest of magic. Two sequencing rules: the lazy path learns the outdoor gates before D7; M1 stays off body heat until M2. | mark_1_reply_3 |
| D10 the loosened limits | (a): diagnose all four before base27. A bug is restored at once; a cause due for replacement gets a ledger row naming its lane. | mark_1_reply_4 |
| D11 the magic slice order | (a): M1 (contact) → M3 → M2 → M4 → M5 → M6 → M7. The owner's rule: slice by one mechanism, not by trope. The magic index and absorption go on the existing material record with neutral defaults. | mark_1_reply_5 |
| D12 the crystal sector | (a): deferred. M5 uses the gauge and chiral sectors. The pass rule: arrested chiral tangles, a nucleation yield threshold and avalanche reconnection bursts must meet C147-C153, else L4 returns. | mark_1_reply_6 |
| D13 doorway upkeep | (a): physics only. Doorways are costly to build, cheap to keep, and bounded per crossing. Flux creep is the natural upkeep (a lab check). | mark_1_reply_7 |
| D13b the crossing | Frame-matched: v_out - v_B = R(v_in - v_A), the gluing of moving mouths. The recoil goes to the anchors. The symmetric split J_A = m w - m dv/2, J_B = -m R w - m dv/2 closes momentum and kinetic energy; the main session notes the split is unique only up to an impulse perpendicular to dv, fixed at L5. | mark_1_reply_9 |

**Corrections on record.**
- The main session first claimed that frame-matching needed a body force forbidden by A2. That was wrong: frame-matching comes from the geometry of the moving mouths, not a force. Reply 8 was answered on that error and is marked superseded.
- The reviewer's interim transform v_out = v_A + R(v_in - v_A) fails a round trip A → B → A, by (I - R⁻¹)(v_B - v_A). That is a G2 exploit.
- Both are now in the list of impossible combinations, which has 35 entries. The magic record has 79 records and its case bank runs to C197.

## 2. The engine: the wave 15 batch 3 follow-up

**The base.** A fresh snapshot of the live tree (base26b: base26 plus the uncommitted batch 3), with its own golden record, so each lane declared only its own changes.

**The process.** Every lane was built by one agent and checked by a sceptical verifier:
- its own step check;
- that no test was weakened;
- that the books close;
- one deliberate mutation that a test must catch;
- the arithmetic of one before-and-after number.

### 2.1 F1: the water-on-burning-wood test (Decision 10 context; the owner's call of 2026-11-24)

**The source.** A bucket on a burning crib halves its heat release within about 10 s. The model halves it at 32-33 s, just outside the ×3 time band of 30 s.

**The cause, named in the test.** Water runs through the crib's gaps and puts out only the bottom layer. It does not cling to the sticks or soak into them; that is the fluid law's business, and it was not changed.

**The new test** runs 3 times, varying the burn time before the bucket (4, 5 and 7 s) and the fuel fraction (0.45-0.55). It asserts:
- a cut of at least 17% at 10 s (the source's half, divided by 3);
- the fire never back above 83% of its pre-bucket level from 10 s to 40 s.

Measured: a 33% cut at 10 s and a maximum of 0.67 afterwards, so about twice the margin. A mutation that shrinks the bucket from 13 to 3 ml per cell fails all three runs.

**The oil half** stays a strict expected failure: there is no steam species.

**An owner call is open.** The lane moved the band from time ("halves within 30 s") to magnitude ("a 17% cut at 10 s"), which no longer checks halving. The main session recommends keeping both: the magnitude check as the passing test, and "halves within 30 s" as a strict expected failure naming its cause (the fluid law's missing film and soak).

### 2.2 F2: lifting and climbing billed to the body

**What it does.** A body with a heat record that steps up pays m g Δz / 0.22 from its stores:
- the m g Δz goes into the actor-work term `work_out`, as stored potential;
- the rest becomes muscle heat;
- a descent releases up to what that body stored, as heat in the feet and floor.

Lifting a held thing is billed the same way, and lowering it releases the stored potential as muscle heat.

**The check.** A 70 kg body climbing 3 m stores 2,059 J and pays 9,361 J; the books close to within 1 J. Every golden case is unchanged.

**Still open, disclosed:**
- a held thing that is dropped or falls free keeps its stored potential in `work_out` until the impact law releases it;
- the descent's eccentric muscle cost is not billed;
- swing and throw are not billed.

The switch-ledger row `body.work_billing` was narrowed to say exactly this.

### 2.3 F3: the four loosened limits (Decision 10); none was a bug

1. **The room twin's air rise (5% → 12%) and plume layers (8% → 20%).**
   - The film (natural convection) had already been added to the twin, and float64 and thin plates do not enter this scene.
   - **Measured** (22 × 22 × 18 cells, 300 W, 300 s): the lattice's air rises 0.1925 K and the twin's 0.1738 K (-9.7%). The heater's rise agrees to 0.007%. The air holds 184 J of the 90 kJ, so the error sits in 0.2% of the books, and energy is exact.
   - **Excluded by experiment:** the skin, the film's ΔT floor, the twin's film constant, and `RISE_MAX`.
   - **What moves it:** the twin's eddy-conductivity stand-in. No single value fits both node sizes, and the plume layers stay 13% or more off for any value.
   - **The cause:** the gas stand-ins as the twin carries them.
   - **Action:** the bounds stay, with a ledger row (deleted when gas flow is on and the twin is refitted). The exact term behind the plume-layer error is still open.
2. **The thin blade (0.6 → 0.75).**
   - The loosened limit was in tests/test_records_world.py, not the thin-plate test, where a free-hanging blade reads lattice/lumped = 0.998.
   - The blade lies on stone. The host loses 48-64% of its heat into the slab, a route the record has no port for, so the reconciliation moves exactly that share.
   - **Action:** the 0.75 is removed and replaced by a stricter derived check: |absorbed - stone gain| < 0.12 × host loss in air (measured 3-9%).
   - **A real lattice imperfection was noted:** a partial cell conducts through the full cell face, so a 4 cm blade in a 5 cm cell is about 25% over into the stone. It is tied to the per-face-node lane.
3. **The tree crown's leaf loss (10% → 20%).**
   - Measured 12.6% (30 of 238), identical on base26b.
   - It moves only with the bond softening budget: 12.6% at the current budget, 48% with no softening.
   - **The cause:** the softening, not the write-back seam.
   - **Action:** the bound stays with a ledger row (deleted when 15c's rods and bond solver remove the softening). The 48% at real stiffness is the model's number in a crude fall, not a measurement.

### 2.4 F4: mass and fluid in float64

**What changed.** `w.smass` and `w.fvol` are now float64 across the lattice, the MPM and bond seams, and flying bodies. This touched 15 source files. There is no float32 option for mass and fluid, because the fluid kernels take the dtype as a module constant.

**The checks:**
- **Goldens:** all 48 golden cases differ (dtype), all declared.
- **Facts:** 47 of 48 fact goldens hold. The 48th, the brine pot's `energy_drift_rel`, moved from 1.006 to 1.146. No joule moved (the energy books close identically in both trees, about 4e-4 J of 36 kJ injected); the fact divides by the final sum of |E|, a denominator that changed meaning.
  - **An owner call is open.** The main session recommends redefining that fact as drift relative to the energy injected, then re-recording it.
- **The fuzzer:** 150 worlds, no crashes. The worst mass drift fell from 0.002 g to 0.000 g.
- **One assertion reshaped** (test_mpm_seam's exact ledger). float32 had been swallowing the wet law's exchange with the vapour store (4.6e-5 ml of 800). It now checks liquid within 1e-6 relative, and liquid plus the wet store to 1e-9 ml. The verifier accepted it, since the cause is named.
- **New ledger rows:** float32 leftovers (a reaction commit floor, and cached material columns).

**The cost against base26b** (median of 3):

| Scene | base26b | float64 | Change |
|---|---|---|---|
| Open idle 1.6M room | 22.35 ms | 26.01 ms | +16% |
| Crowd | 52.5 ms | 55.4 ms | +5.6% |
| Tree fell | 61.5 ms | 66.1 ms | +7.5% |

This is memory traffic in the whole-lattice change scans, which the performance lane (the brick bitmap and version counters) is meant to remove.

### 2.5 The end checks, and the 16 failures nobody had seen

**The checks:**
- the ledger rows applied;
- the whole-tree step check passed (48 cases differ, all declared F4 dtype; nothing undeclared);
- the fuzzer is clean.

**The full suite:** 16 failed, 5,332 passed, 20 skipped, 34 xfailed and 3 xpassed, in 1 h 12 min, serially under the lock.

**The 16 failures are identical on base26b,** so no lane caused them. They are:
- test_mpm_seam MELTING (2);
- test_w13_cross: a ledger term declared once;
- test_w13_face_env (10);
- test_w13_mixins: the cold draft;
- test_w13_probes_smoke;
- test_w13_snapshot.

They came in with wave 15 batch 3. Its lanes each passed their own checks and its repair round passed 873 tests, but the merged tree never had a full-suite run before the owner's pause. **So the tree has been red without anyone knowing.** Nothing is committed and base27 is not taken. A repair lane is the next engine step.

## 3. The mind lab, stage B3 (lab/results/mindL6/B3/report.md)

**The fixes,** each a mind option, off by default; a test shows the B2 run is bit for bit unchanged with them off:

| Fix | What it does |
|---|---|
| F1 | Destination credit = max(0, γ^dur × relief there - relief here) |
| F2 | Remembered relief is not inflated (rescale clipped to at most 1, not 4) |
| F3 | Each remembered option carries a confidence, set to 0 by negative evidence and decaying to a small prior |
| F4 | τ is a per-person dial on [0.08, 0.12], not 0.01 |
| F5 | Habituation: repeated identical acts lose their hedonic and social payoff, recovering over a night (Thompson and Spencer 1966; Rankin et al. 2009) |

**Care.** Care is the acquired-concerns module (`cn2`). It already pays a carer immediately when a relative's perceived need drops, and with drives2 the visible signs carry thirst, so no empathic-coupling option was added.

**The run.** The lethal family inn: 90 nights, seeds 11-25, 105 lives an arm, with new childhoods. The pass rule was written before any judged run and never edited.

| Arm | Dead share | Depletion | Burn per living night | Turns at the hunger cap per night | Drinks per living night |
|---|---|---|---|---|---|
| rules | 0.019 | 0.026 | 0.16 | 47 | 4.8 |
| full (B2, no fixes, no care) | 0.267 | 0.170 | 0.33 | 58 | 8.3 |
| fixed (F1-F5 and care) | 0.019 [0.000, 0.048] | 0.051 | 0.31 | 79 | 8.1 |
| fixed without care | 0.000 | 0.057 | 0.35 | 89 | 6.2 |

**The owner's bar** (the learned mind must beat the rules on all three):
- **Deaths: met.** Fixed minus rules is 0.000 [-0.038, +0.038].
- **Kin care: met.** Family actors give 0.566 [0.548, 0.583] of their care to family, a ratio of 1.33 [1.24, 1.42].
- **Depletion: failed.** Fixed minus rules is +0.026 [-0.002, +0.049].

**Verdict: no.**

**What the numbers say:**
- The fixes account for the survival: the arm without care had no deaths.
- Care adds kin preference (0.566 against 0.535) and less walking (6.9 against 10.8 a person-night), but saved no extra lives here.
- **The remaining gap is the economy, and it is hunger, not thirst.** The fixed minds drink plenty, but let hunger sit at its cap far longer than the rules (79 against 47 turns a night), so they burn the reserve about twice as fast.

**Two checks were not decided:**
- **(L) Whether the two-room loops are gone.** This needs the B2 arm re-run with a recorder (67 min, waiting for the owner). Reversals past offered relief are still about 0.4 per living person-night.
- **(C) Whether carers bring water to the laid up.** The fixed minds were almost never laid up (5.1 laid-up person-nights, against dozens in B2), and no one was served in either arm, so it is untested.

**What this does not show.** All of this runs in the toy inn (lab/world2). Nothing yet connects this learner to the voxel world (src/mind and mindlink are separate code), and nothing tests whether it survives the voxel world's physical friction. Section 5 lists this as a gap.

## 4. The magic lab start (L0 and L1 Part A)

**L0** (docs/magic-L0-target.md). One page: the nine ingredients Level 0 must produce.
- the ordinary photon;
- the magic photon, under the exchange symmetry;
- exact charges, with heavy monopoles;
- the charge-2 condensate with sharp borders;
- the chiral order with knots;
- one light fermion;
- one heavy core;
- linearised gravity;
- the surgery move.

For each it gives how to measure it in a small box and its target relation, and marks it numerical (bosonic: items 1-5) or analytic (fermions, gravity, surgery). The order is L1 (items 1 and 3), L2 (items 2 and 4), L3 (item 5), L5-L6 last. It was checked against the 35 impossible combinations with no conflict.

**L1 design** (lab/magicL/L1_DESIGN.md).
- **The model:** spin-1/2 link variables on the diamond lattice (the pyrochlore sites).
- **Gauss's law** is the ice rule: two in, two out at every vertex.
- **The Hamiltonian** is ring exchange on hexagons, -g Σ(U + h.c.), plus a Rokhsar-Kivelson term V.
- **It is sign-free:** every off-diagonal element is -g ≤ 0, so quantum Monte Carlo has no sign problem.
- **The planned algorithm:** stochastic series expansion on 3 to 6 cubic cells (864 to 3,456 sites, about an hour per point), cross-checked at T = 0 against Green's-function Monte Carlo.
- **The diagnostics carry over from the classical code** (lgt.py): Gauss residual, dispersion fit, Coulomb fit, monopole count, Wilson loops.

**The pass rule** (lab/magicL/PASS_RULE_L1.txt). Part A checks the baseline. Part B, fixed in advance, decides the photon:
- a linear dispersion ω ∝ k at small k with no gap;
- the photon speed's dependence on g and V as in the literature;
- an exact Gauss law;
- a static charge's field following 1/r².

**One honest caveat.** A clause of Part A was corrected after the first run: sectors with no flippable plaquette sit at E = 0 for V > g. The correction is marked, but "written before the run" is claimed, not provable from file times.

**The exact-diagonalisation baseline** (lab/magicL/qsi_ed.py; lab/results/magicL/L1/report.md):

| Sites | Ice states | Sectors under hexagon flips | Ground energy per hexagon (V = 0) |
|---|---|---|---|
| 16 | 90 | 48 | -0.250 |
| 32 | 3,618 | 362 | -0.2165 |
| 64 | 2,891,562 (221,628 run: the zero-winding sector) | 205 (in that set) | -0.1903 |

The checks:
- **At the RK point V = g,** the ground energy is 0 to within 7e-15 in every sector, with a unique zero mode and an exactly uniform eigenvector.
- **The rest:** no translation defects; closed forms reproduced (E₀ = -4g(1 - V/g) on 16 sites; E₀ = -4√3 g on 32 sites at V = 0); the spectrum symmetric under g → -g on 16 and 32 sites.
- **Independent check:** the verifier rebuilt the lattice from scratch and counted 90 ice states on 16 sites.
- **The 64-site gap** shrinks toward the RK point (0.574 at V = 0, 0.400 at 0.9g, 0.328 at g). That fits a softening photon, but from one size and with no resolved k it is not evidence of one.

**Limits:**
- the 64-site run covered only the zero-winding sector (the full sector was killed by the 800 MB cap);
- the 16- and 32-site ground states sit in nonzero-winding sectors, likely an artefact of a tiny torus;
- hexagon flips leave many disconnected sectors, so Part B needs winding-changing loop moves or a sector-by-sector run;
- no published small-cluster numbers were checked offline, so the exact checks stand in for them.

**What is missing for the bridge to magic.** Nothing yet says which Level 1 quantity this photon serves, or which engine constant it will feed (section 5).

## 5. Building blind: the proposed reconciliation

The engine is the best-reconciled track: declared goldens, fact goldens, the switch ledger, and a record. Even there, the 16 failures show a wave can end without the whole chain checked. The other two tracks are worse.

1. **Magic has decisions and a lab, but no single effective theory joining them.**
   - D1-D13 are spread across dozens of entries, the superseded H3 and H4 specs, and the replies.
   - There is no Level 1 target sheet: one consistent set of fields, terms and couplings, each traced to its decision, and each constant tagged with its provisional engine value, the lab step that will measure it, and the cases it decides.
   - Without it, the lab (L1, L2) and the engine slices (M1-M7) would each interpret the decisions on their own.
2. **The learned mind lives in a toy world.** The lab learner and src/mind are different code, and there is no plan or test for moving a mind that passes B3 into the voxel world.
3. **Nothing tracks the links between tracks.** For example:
   - what M1 needs from the engine (the ledger, `deposit`, the matter-change gate, a force port);
   - what M2 needs from body heat;
   - what magic acts need from the menus;
   - which lab result feeds which engine constant.

   These have surfaced only when a context packet happened to expose them: the lazy-path conflict with the climate, the missing force port, the concerns-off arm, and now the red tree.

**The proposal, documents only, before any new building.** The engine repair lane goes first, so the tree is green and base27 is taken.
1. **A Level 1 target sheet, version 1, for magic:** the effective theory as equations, every term traced to its decision, every constant tagged (provisional value, lab step, cases), checked against the 35 impossible combinations. L0, L1-L2 and M1-M7 are then re-pointed at it.
2. **A build map across the three tracks:** for each decision or target, spec → code → test or case → measured result, each link marked decided, specified, built, verified or measured, with the gaps listed.
3. **The interfaces between tracks** (magic ↔ engine, mind ↔ engine, magic ↔ mind), each with an owner and a status.
4. **A standing rule:**
   - every wave ends with a full-suite run on the merged tree and an update of the map;
   - no new lab part or slice starts until it names the link it fills.

## 6. Questions for the reviewer

1. **The reconciliation.** Is a Level 1 target sheet plus a build map the right instrument? What would you put on the Level 1 sheet first, and what is the minimum it must say before L1 Part B or M1 starts?
2. **The minds' economy gap.** The fixed minds solve thirst but let hunger sit at its cap about 70% longer than the rules (79 against 47 turns a night), burning the reserve twice as fast. Which general mechanism would you test first, without an act-level rule?
   - k-step world-model rollouts (anticipating the cap);
   - the convex drive's exponent dials;
   - alliesthesia;
   - something about how food must be fetched or bought in this world.
3. **The next mind step.** With deaths and kin care met, should the next stage be the general upgrades (k-step rollouts, surprise-scaled traces, loss asymmetry, the psychology acceptance tests), or should B-DEP be closed first? Is the 67-minute loop check (L) worth running now?
4. **The mind's road to the voxel world.** What is the smallest transfer test worth building with MVP-1? For example, one household in one voxel room with water, food and an illness, against the same rules baseline.
5. **L1 Part B.**
   - Is stochastic series expansion with winding-changing loop moves on 3-6 cubic cells the right first design, or should it start sector by sector?
   - Which V/g range and k points give the cleanest photon fit at these sizes?
   - Does anything about nonzero-winding ground states on the 16- and 32-site clusters worry you?
6. **The engine's two small calls.**
   - The fire test: keep a 17% cut at 10 s as the passing check, with "halves within 30 s" as a strict expected failure naming the fluid law?
   - The brine fact: redefine it as drift relative to the energy injected?
7. **float64's cost.** +16% on the idle room. Accept it, on the expectation that the brick bitmap and version counters win it back, or keep a float32 path until then?
