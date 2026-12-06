# MARK1: what we did after reply 14

2026-12-05. This follows docs/review-context-5.md and the reviewer's reply 14 (references/mark_1_reply_14.md). The running record is docs/mark1-record.md (reply 14 is its section 20); the plan of record is docs/build-map.md.

It covers:
- how reply 14 was applied;
- the engine: the per-writer audit, slice 4 with your two cache catches, and slices 5-7;
- the mind: B3T stopped, B3U (your watch fix) and the first MVP-1 slices, with a finding that blocks the voxel transfer;
- magic: M-Lab 3b, the window solver with lab inputs, M-Lab 3a's incomplete state, errata v1.5.2 and the locked M1 spec;
- questions for the reviewer.

Every result here is committed on branch sim-waves-9-13. Commits since packet 5: ce57d42 (reply 14), 544cffd (per-writer audit and slice 4), 43d4523 and 46d926c (B3U), 21d9b1f (MVP-1 slices), d4d99cc (M-Lab 3b), a76079b (errata v1.5.2, M1 spec, windows run 10, 3a labelled), ee05b9a (slices 5-7).

## 0. In one page

- **Engine.** Idle tick 3.8 ms indoors and 3.9 ms with a climate, from about 21 ms when the lane started (base27), every golden bit for bit, full suite and audited fuzzer clean. Your two bricks cache bugs are fixed with tests that fail on the old code. The masked-writer gap is closed for matter. Two guard gaps remain open and recorded (body-version bumps; E and gas writers have only a static check). Slice 7 was done as an exact vectorisation, not the designed per-cluster crops (section 2.3).
- **Mind.** Your diagnosis was right. B3T was stopped; B3U applied your watch fix and the phantom thirst slope collapsed from about -0.16 to under 0.01 at every point (0 deaths of 42). lab/world2 economy tuning is frozen. The first MVP-1 slices (the src/mind seam, the learner adapter, the pass rule, the room spec) are in, and they found that **the voxel world cannot yet host the transfer test**: no drink or eat reaches it, the self-state has no felt thirst or hunger, no law takes water from a vessel to a mouth, and thirst has no consequence (build map E35-E39).
- **Magic.** M-Lab 3b measured border width, tube tension and natural winding (CR7, CR8, CR12); pinning (CR9) is UNCLEAR. A6 and A10 still cannot close, because they need kappa = lambda_L/xi, which the sheet never adopted. M-Lab 3a is incomplete (two gates failed, no D12 verdict). Errata v1.5.2 carries your four answers; the toy proves the two-leg reversal; the M1 contact-gem spec is locked with three open items.

## 1. Reply 14, as applied

- **Engine.** Slice 4 was stopped and resumed with both cache-identity fixes first (section 2.2). The per-writer mutation check runs in 38 s on targeted scenes.
- **Mind.** B3T was stopped at once (lab/results/mindL6/B3T/STATUS.txt records its interim state). B3U implemented your fix (section 3.1). After one clean confirmation, lab/world2 economy tuning is frozen and the port began (section 3.2).
- **Magic.** M-Lab 3b ran to the end. M-Lab 3a was limited to its G1 decisive subset. Errata v1.5.2 applies your answers 1-4.
- **Your answers 1-8 are recorded as decisions** in the record's section 20.

## 2. Engine

### 2.1 The per-writer audit (closes the masked-writer gap)

- **What it is** (tests/writer_audit.py, tests/test_brick_writer_audit.py): each matter writer runs in a scope that keeps a copy of the matter arrays and brick versions. At the end of the scope, every brick holding a cell whose bits changed must have been bumped by that writer itself or a helper it called. A covering touch made by a caller never excuses a writer. Scopes nest.
- **Coverage.** 12 stepcheck cases plus 17 scenes. Four writers that no test exercised before now are (`fluids._deposit_drop`, `heat._law_skin_water`, `reactions._edit_lump`, `woodwater._law_wood_pools`). `bodies._lift` and `_put` write matter by name, which the static lint cannot see; they are scoped too.
- **Mutation run.** For each of 26 writers in turn, its own touches are skipped in the first scene that drives it, and the audit must raise: all 26 caught, including your `fluids._move_fluid` case, in 38 s. Removing one touch of a writer with two or three gave survivors at first; new scenes across brick borders fixed that. Two survivors remain and are equivalent mutants (the cells are reported by a scoped child or by `_lift` in the same call).
- **Audited T1:** 5,299 passed, no audit failure.

### 2.2 Slice 4: the energy, fluid and mixing gates on bricks

- **Your two catches, fixed with tests that fail on the old logic.**
  - `refresh_occ_E` now remembers the `rest` it computed from (a scalar by its bytes, an array by a private copy compared on each call), so a scalar and a climate `rest` array cannot share occupancy, and an array edited in place is caught.
  - The E-occupancy, fvol and oxygen-range caches key on a weakref plus shape and dtype, not the raw `ctypes.data` pointer. The address-reuse test skips if the allocator never repeats an address in 40 tries.
- **Gates moved:** `_unsettled` and the non-zero-E box, `_heat_busy`, a new `_fluid_busy`, `_mixing` (oxygen min and max, NaN handling as numpy has it). Every answer is an any, min, max or box; no summation order changed. Every heat writer now reports E.
- **Kept whole-lattice:** `_pushed`, because its pressure fields belong to no brick family.
- **Result:** idle median 15.5 to 9.2 ms against base29 (the sceptic, on a hotter CPU, reproduced 19.8 to 11.8 ms); stepcheck all SAME; full suite 0 failed; audited fuzzer clean.

### 2.3 Slices 5-7

- **Slice 5, the climate on the lazy path.** A climate no longer turns the lazy exact path off: it stays on while the warmest rest plus 1 K is under the lowest threshold any quiet proof reads (a 44 C climate keeps the full code). A climate twin test runs four worlds (a quiet cold day, a driven day cycle, a body, a fire) for 200 ticks under the audit and compares every array bit for bit. The audit caught one real mistake on the way. The driven day cycle still costs about 400 ms a tick in both trees: that is the outdoor laws over exposed faces, not a gate.
- **Slice 6, the body-claim cache.** The cost was `_claim_bodies` (three whole-lattice passes, about 5 ms a tick), not the footing. The claim is now keyed on the matter epoch, a new body generation counter (`touch_body`, called by the writers of `eid` and `moving`), the array identities, who is in the air, and each person's eid and state. `_law_footing` itself is not cached (about 0.4 ms, with side effects). The key uses the world's matter epoch, so it is sound but not minimal.
- **Slice 7, the structure check, deviated from the design.** Per-cluster crops change the answer, because a crop edge counts as a support and changes the loads; cached columns need a key over temperature, damage and fill, which keep moving while a structure is hot. The design's fallback was taken: an exact vectorisation of the hottest extraction loops (column stacks, a fast run builder). Byte for byte identical on 8 random scenes, and on 6 overloaded-roof and bridge scenes with 510 or more failing rows (the sceptic's own run). A roof structure call is about 37 percent faster.
- **Results at the end of the group:** indoor idle median 8.6 to 3.8 ms against base30 (three interleaved rounds); the climate scene 13.1 to 3.9 ms; peak RSS unchanged indoors (303 MB); stepcheck against base30 all SAME; T1 audited 5,391 passed; T2 92; the audited fuzzer clean over 150 worlds; the full suite 0 failed.

### 2.4 Open engine items

- **Body-version bumps (the sceptic's medium finding).** The footing-cache tests do not catch a single skipped `touch_body` (in `stamp`, `_give` or `fill`), although the claim does go stale when one is skipped (a direct script shows it). The fix is a per-writer check for the body family, as for matter. Committed with the gap recorded, as the owner chose for the masked-writer gap.
- **E and gas writers** have only a static per-writer check (a test that each writer reports at all); a dynamic one like matter's is not built.
- **The incremental structure check proper** (cached extraction) stays open.
- **Process.** base30 was first snapshotted with the MVP-1 lane's uncommitted `src/mind` edits in it; those files were restored to the commit and the golden re-recorded, so base30 equals commit 544cffd exactly.

## 3. Mind

### 3.1 B3T stopped, B3U confirms your fix

- **B3T's interim state** (lab/results/mindL6/B3T/tables.txt): the mechanism check failed in both arms; with the cue competition on, the context cue absorbed a thirst slope of -0.171, and the intake-by-anyone cue gave gossip an intake frequency of 0.396, re-injecting relief, as you found.
- **B3U** (lab/results/mindL6/B3U/report.md; rule written first). The watch fix chosen is intercept-only (`watch_icpt`): a watched step updates only the intercept, so s1 - s0 is never regressed on the same noisy s0. The lagged-regressor form was not chosen because the watch gaps often give no third independent reading. INGEST is not read; f3_keep and f3_neg kept; f4_k = 0. One confirmation: new 30-night childhoods and 90 adult nights, seeds 11-16 (42 lives).

| Verb | end of childhood | adult night 45 | end | before (B3S) |
|---|---|---|---|---|
| wait | +0.0014 [+0.0003, +0.0025] | -0.0002 [-0.0024, +0.0021] | -0.0008 [-0.0018, +0.0003] | -0.159 |
| gossip | -0.0019 [-0.0029, -0.0007] | -0.0053 [-0.0078, -0.0034] | -0.0081 [-0.0108, -0.0056] | -0.147 |

- **Gate:** abs(slope) <= 0.02 with the seed interval inside +-0.04, at all three points: MET for both verbs. Drinking stays learned (its slope comes from own drinks; read-out -0.26 to -0.37).
- **Readings, not gates:** 0 deaths of 42; 16 stillness-lock nights in 3,780 living person-nights; depletion 0.047, burn 0.306, X1 78.7; walks 7.9 a person-night (still high).
- **Disclosed deviation:** the rule's noise control said the old update would learn a slope below -0.2 on pure noise; at the run's watch weight (0.3) it gave -0.18, so the control test uses weight 1.0 (about -0.5) and asserts below -0.1 at 0.3. The setting was chosen after seeing the result.
- **Caveats:** 6 seeds; no old arm re-run in the same harness (the comparison numbers are stored ones).

### 3.2 MVP-1, the first slices, and what they found

Built beside the engine lane, touching only src/mind, lab/mindL and docs:
- **The chooser seam** (src/mind/seam.py): a typed `Seen` (menu, self-state, the body's own numbers) handed to an informed chooser through a separate `see()` call; `DecisionRequest` unchanged and pinned by a test; src/mind imports no lab code.
- **The adapter** (lab/mindL/seam_adapter.py): the B3U learner behind the seam with learning off and zero model calls; options and needs mapped to the learner's inputs; 7 tests (the sceptic caught one wrong test premise and a crash path on a numeric `goal` feature; both fixed).
- **PASS_RULE_MVP1.txt**, written before any run: arms carried, fresh and rules; the B3U mind; 15 seeds; T-DEAD, T-WASTE and T-GAIN as gates, T-CARE a reading. Three choices need your eye: "lost" counts death or a water deficit of 5.0 percent of body mass (u), because no engine law kills from thirst; T-WASTE takes the weaker "not shown worse than rules" form; T-GAIN is measured over the first 3 room-days.
- **The room spec on paper** (docs/mvp1-room-spec.md): 4 by 4 by 2.5 m, stone shell, one door, a 12 L water jug and 8 loaves (stock sizes (u)), three bodies, no climate, no fire.

**The finding (build map E35-E39):** the voxel world cannot yet host the transfer test.
- **E35:** eat, drink and drink_from are `voxel: null` in src/mind/data/verbs.yaml, so no drink or eat act reaches `World.drink` or `World.eat`.
- **E36:** `mindlink.self_state` has no felt thirst or hunger (digestion has the signals).
- **E37:** no law takes water or food from a vessel or a stock to a mouth and closes the books (nothing joins `vessel.take_top` and `World.drink`).
- **E38:** thirst and hunger have no consequence: `physiology._law_life` reads neither, so a body left alone never faints or dies of thirst, and T-DEAD would be met trivially.
- **E39:** no illness lays a body up so that it needs care; the laid-up states that exist (blood loss, cold core, head blow, pain faint, broken leg) connect to no need for a drink. Until one exists, T-CARE is NOT TESTED.

E35-E38 block MVP-1 slices 1-5. The main session recommends putting them in the engine lane right after the body-family per-writer check, ahead of the magic ports and body heat (slices 8-16), because MVP-1 is the next milestone of D9.

## 4. Magic

### 4.1 M-Lab 3b, the charge-2 Ginzburg-Landau box

lab/magicL/m3b_gl.py; rule and design written first; lab/results/magicL/M3/3b_report.md; sceptic pass with two medium notes.
- **Validation:** the isolated vortex against a radial reference (second-order convergence); the self-dual point (vortex energy 2 pi to 1e-6, no interaction between quanta, border energy changing sign at kappa = 0.7071001); the Abrikosov parameters (square 1.18042, triangular 1.15966); the London limit (+2 percent at kappa 10 against 2 pi (ln kappa + 0.497)).
- **Disclosed deviations.** A4: the rule's core-slope interval is the kappa-to-infinity value (0.5868 at kappa 20, 0.5832 at 1000), so the literal test failed, not the code. A6: the type-I limit passed only with a square-root-of-kappa fit chosen after the polynomial form gave 0.827 against 0.9428. A7: the rule's slope formula had the wrong sign (1 - 1/((2 kappa^2 - 1) beta_A)); the standard 1 + 1/(...) was tested. The 0.497 anchor and two other literature numbers were recalled from memory, (u).
- **Bucket C:**
  - **CR7 border width:** w_psi = 1.35 xi (kappa 0.3) to 1.50 xi (kappa 10); in screening lengths 4.50, 1.93 and 0.15 at kappa 0.3, 1/sqrt2 and 10.
  - **CR8 tube tension per quantum** (in a^2/b xi^2): 4.47, 5.45, 6.28, 7.27, 9.76, 14.08, 17.94 for kappa 0.3, 0.5, 1/sqrt2, 1, 2, 5, 10.
  - **CR12 natural winding** of an unorganised ring: C L/xi with C = 0.11 (1.3 times the geodesic 1/12); the quench-time exponent is -0.23, not the mean-field -1/3.
  - **CR9 pinning: UNCLEAR.** A site with psi held at zero does not hold the winding, and the energy against distance has two branches. The transport-current cross-check and the 3D pins were not run.
- **Level 1 findings for the sheet:** F-D1 T4 gives the Landau-de Gennes energy for uniaxial Q only (the box used the general fourth-order invariant form); F-D3 kappa is neither a dial nor a computed ratio, yet CR7-CR9 depend on it; F-D5 a linear in T makes xi diverge near T_pair, so borders and the doorway ring soften there (the gate margin n_s >= n_s0/2 is the only guard); F-D6 "Q carried with matter" has no flow-alignment term (Leslie-Ericksen or Beris-Edwards), so case C149 (ley lines) cannot be decided. A conditional finding on R_W: at kappa above about 1.5 the merged-quanta ratio exceeds the rule's 1.1 flag.

### 4.2 The window solver with lab inputs (run 10)

3b's numbers enter as a new input status, LAB (measured by a lab box, weaker than SRC, stronger than ASM). **A6 and A10 do not close by default**, because every new edge needs kappa. As scenarios at lambda_L = dx: A6 becomes [W_nat, 1.34e13] with W_nat from 0.66 (kappa 0.3) to 3.80 (kappa 10), verdict OK; A10's lambda_L upper edge becomes 0.011 m at kappa 0.3 rising to the sheet's 0.05 m for kappa >= 2. 92 tests.

### 4.3 M-Lab 3a, incomplete

lab/results/magicL/M3/3a_STATUS.md. Built: the Q-tensor box with an exact gradient, minimiser, gradient flow, Lanczos Hessian, Hopf-index and defect tools, and drivers that checkpoint. Gates: V2 (helix) and V5 (unwinding field 2.476 against 2.467) pass; V1 (exact gradient) failed as recorded (5e-7 against 1e-7 on one geometry, likely finite-difference roundoff); V3 (Belavin-Polyakov) failed as recorded (1.95e-3 against 1e-3 at rho0/h = 16, order 2.0), and the sceptic found V3 does not exercise the box's own elastic term at all. V4, V6, V7 and every decisive test did not run (the lab lock was contended). By the rule a Part A failure stops Part B, so **D12 is UNCLEAR.**

### 4.4 Errata v1.5.2 and the M1 contact-gem spec

- **Errata v1.5.2:** the store's resonance lives in `magic_lines` (entries now (f_lo, f_hi, strength, eta_w); omega_store and Q_ch read from the line's half-maximum edges); the two-leg reversal through s = 0; drain the ring to W_th, then break it (the floor and rim energy as heat); the e_cap cut (the ASSUMED mark lifted).
- **Toy:** a new check C10 for the two-leg reversal closes to 2.2e-16 per reversal over 20,000 draws, and the closed cycle s0 to -s1 to s0 gives fuel = heat to 2.5e-16; both controls (leg 1 returning its energy) fail in every draw. C7 now covers the hand close. 58 tests; all 19 checks pass.
- **The M1 spec** (docs/m1-contact-gem-spec.md): scope (ledger, store, trigger, ring-up tell, waste split, hand-off to fire), the ports (P1 with store=, P2 at eta_b, P3 under L1, the matter-change gate), the material columns, the cases it must pass, the toy checks the engine must reproduce, its tests and slices M1.0-M1.x. "Case Cn" and "toy-Cn" are now named apart.

## 5. Questions for the reviewer

1. **kappa = lambda_L/xi.** Adopt a value or a rule (a Bucket A dial with a window, or derived from T_pair, m* and b) so A6 and A10 can close? Type I (kappa < 0.7) and type II (kappa > 0.7) differ in kind: merged quanta bind or repel.
2. **M-Lab 3a.** Finish it now (rebuild V3 on the box's own energy, rerun the gates, then the G1 tests, about 4-6 h), or defer it with slice M5 as your ROI guidance allows? And may V3's resolution be raised (rho0/h = 32) by a new dated rule, given that the failure is the stencil's leading coefficient at order 2.0?
3. **The engine order.** Put MVP-1's blockers E35-E38 right after the body-family per-writer check, ahead of the magic ports and body heat? Or keep the design's order (all 16 slices first)?
4. **E38, thirst and hunger consequences.** What physiological form: water deficit thresholds for impairment, collapse and death (as fractions of body water), and starvation by stores? Sources welcome; the research library can card them.
5. **E39, an illness that needs care.** Which existing mechanism should carry it (an infected wound, a fever from an exposure), or should MVP-1 run with T-CARE NOT TESTED?
6. **PASS_RULE_MVP1's three choices:** "lost" as death or a 5 percent water deficit (u); T-WASTE in the weaker form; T-GAIN over the first 3 room-days. Agree?
7. **The M1 spec's open items:** the role of the "strength" entry of a store-coupled line (Gamma_ch comes from Q_ch alone); what makes leg 2 of a reversal draw nothing (a pure discharge); and the engine test of the line-to-resonance conversion (omega_store = pi (f_lo + f_hi), Q_ch = (f_lo + f_hi)/(2 (f_hi - f_lo))).
8. **Engine guards.** Is a per-writer check for the body family the right fix for the footing-cache gap, and is a dynamic per-writer check for the E and gas families worth building now, or after MVP-1?
9. **Slice 7.** Accept the exact vectorisation in place of per-cluster crops? Is cached extraction worth pursuing, given that the idle tick does not run the structure check?
10. **3b's rule issues.** Accept the disclosed deviations (A4's interval, A6's post-hoc fit form, A7's corrected sign), and F-D1, F-D5 and F-D6 as sheet findings for the next errata?
