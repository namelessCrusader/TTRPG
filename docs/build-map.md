# MARK1 cross-track build map

Written 2026-12-02, after the engine repair (commits 7c8953d, 0ba4b4d, ea352ad, 944ebda) and the constitution change (CONST2). One page for the three tracks (engine, mind, magic): what each row is, where its spec and code are, how it is tested, what was measured, how far it has got, and what is missing.

Sources: docs/mark1-record.md (sections 3-18); the decision log (w14/decisions.md, to 2026-12-02); src/voxel/switches.py (165 rows by a regex count of this tree: 32 gates, 90 crutches, 41 estimates, 2 permanent; the record's 208 is the older count); docs/magic-records.yaml; lab/results/mindL6/B3/report.md; lab/results/magicL/L1/report.md; the end reports of the batch 3 follow-up (w15f) and the repair (w15r); references/mark_1_reply_10.md and _11.md. "(u)" marks a number or claim no source has confirmed. A cell that says "none" means nothing exists yet.

**STATUS words** (each includes the ones before it):
- **decided**: the owner chose it; no spec text beyond the decision.
- **specified**: the spec names the form, the test and the pass rule.
- **built**: code exists and runs.
- **verified**: a test or a sceptical verifier passed it on the merged tree.
- **measured**: the result is a number in a report.

**Owner rules that hold on every row:** no special cases or trope rules in the engine; every joule is booked; every number has a source or is marked (u); plain sentences.

---

## 1. ENGINE table

Order follows decision D9 (2026-11-29). Rows E1-E4 are done; E5 on is the open build order.

| # | Item | Spec (file) | Code (file) | Test or case | Measured result | STATUS | Gap |
|---|---|---|---|---|---|---|---|
| E1 | Batch 3 follow-up F1: wood-quench fire test, band moved from "halves in 30 s" to "cut 17 percent or more in 10 s", halving kept as strict xfail | record 15; decision D9 | tests only (R3) | tests/test_realism_fire.py | halving takes 32-33 s against a 30 s limit; the 3 strict xfails (R3) did not flip | verified | cause is water running through the crib gaps (fluid law, liquids have no momentum); oil half stays a strict xfail (no steam species) |
| E2 | F2: potential energy billed for lift and climb | record 15; ledger row body.work_billing | src/voxel/pathlaw.py, hands.py | tests/test_ledger_books.py | lift and climb billed, no measurable cost | verified | one scalar per person pools body PE and held-thing PE (reviewer); swing and throw wait for C8a and C7; descent eccentric cost not billed |
| E3 | F3: the loosened bounds, diagnosed (decision D10) | decision D10 | switches.py rows slow.twin_gas_residual, crown.bond_softening_loss, thin.partial_cell_conduction | tests with the bounds | bounds stay loose with named causes; blade-in-air 12 percent (u); report text said 64 percent stone share, numbers give 65 | verified | each row is deleted by a named lane (gas flow, 15c rods, per-face node); not fixed |
| E4 | F4: float64 mass and fluid (no float32 path) | record 15; reply 10 | src/voxel/fields.py, mixtable, reactions | stepcheck: 48 golden cases differ for dtype only, all declared; test_mpm_seam ledgers reshaped | idle 1.6M room 22.35 to 26.01 ms (+16 percent); crowd +5.6; tree_fell +7.5; fuzzer 150 worlds clean | verified, measured | cost is the whole-array shadow scan in `_matter_scan` (reply 10); rows mass.pending_floor_f32 and mass.props_f32 stay |
| E5 | Repair R1: char, melt, set no longer book mass as gone; overlay faces keep the convection law; replacement takes the old heat away | record 17 | src/voxel/heat.py, matterchange.py, fields.py (fill) | tests/test_w13_face_env.py and the other red tests | the 16 red tests green; full suite 0 failed | verified | see OPEN ITEMS (face_env bounds loosened to 5e-3) |
| E6 | Repair R2: wiring (gas flow lane in the manifest, mixin test, snapshot, probes) | record 17 | tools/w13_manifest.py, tests | tests/test_w13_mixins.py, test_w13_cross.py, test_w13_snapshot.py, test_w13_probes_smoke.py | green | verified | none |
| E7 | Repair R3: fire test both checks; energy_drift_rel read against the injected energy | record 17 | tools/golden.py, tools/golden_facts.json | tests/test_golden_facts.py | facts 49 of 49 hold; brine fact re-recorded | verified | residuals in OPEN ITEMS |
| E8 | Repair R4: tiered parallel suite | record 17 | tools/suite.sh | T0, T1, T2 | T0 439 passed, 105 s; T1 5263 passed, 707 s; T2 92 passed, 1572 s; about 40 min against 72 | verified, measured | T0 over its 60 s target; the SLOW list will drift |
| E9 | base27 snapshot and golden | decision log 2026-12-02 | tools/golden.py | base27_golden.json exists with 49 cases; the 49 SAME, 0 DIFFER result is the repair END stepcheck against base26c, taken before base27 | made after the repair (decision log; the repair report written before it says "not made") | built | no gap known |
| E10 | Performance and seams lane, slices 1-3: tools/perf_idle.py; src/voxel/bricks.py (16-cell bricks, per-family version counters, occupancy); every matter writer reports its box and `_matter_scan` with its shadow arrays is deleted (`fields._matter_refresh` reads only bricks whose version moved) | decision D9 item 2; reply 2; reply 10; docs/perf-seams-design.md (agreed, reply 13) | src/voxel/bricks.py, fields.py and the matter writers | tests/test_bricks.py (18), test_brick_reports.py (static: every matter writer touches), test_brick_audit_dynamic.py (14: 12 live scenes under the audit, table justification, table mutations); T1 under MARK1_AUDIT_LAZY=1: 5301 passed; fuzzer --strict-fp --lazy-audit 150 worlds: 0 mismatches | idle median 18.0 to 14.4 ms (about 20 percent, back to back, CPU 78-84 C); peak RSS 331 to 303 MB; stepcheck vs base28 ALL SAME; full suite 0 failed | built, measured | CLOSED 2026-12-05: per-writer audit (tests/writer_audit.py, test_brick_writer_audit.py: each matter writer's own changed cells must be reported by that writer; all 26 writers caught when their own touches are skipped, 38 s; the masked _move_fluid case caught). SLICE 4 done: _unsettled, _heat_busy, _fluid_busy (new), _mixing on bricks (any, min, max, box only; no summation order changed); every heat writer reports E; reply 14's two bricks cache bugs fixed with tests (rest in the occupancy identity; weakref plus shape and dtype instead of the raw pointer); _pushed stays whole-lattice (its pressure fields have no brick family). Idle median base29 15.5 to 9.2 ms (sceptic, hotter: 19.8 to 11.8 ms), about 40 percent; RSS unchanged; stepcheck vs base29 ALL SAME; full suite 0 failed; audited fuzzer clean. Open: the E and gas families have only a static per-writer check. Next: slices 5-7 |
| E11 | Version-keyed footing claim for a standing person | decision D9 item 2 | none (today `_law_footing`) | none | idle person footing 4.9 ms now | decided | not started |
| E12 | Body-heat zone masks precomputed; body heat re-measured and turned on for every world if under its ceiling | decision D9 item 2 | src/voxel/bodyheat.py (built, per-world gate) | none new | first person +15.5 ms, four people +20.5 ms, ceiling +10 ms plus 3 each | decided | over the ceiling; M2 waits on this |
| E13 | Incremental structure check | decision D9 item 2 | none | none | rebuilds members and loads over one box every 2 ticks in a collapse | decided | not started |
| E14 | Reaction heat through the matter-change gate; `slow_residual` wired into the books; `super()` hook lint; force and impulse port into MPM and bonds | decision D9 item 2; reply 2 | none (ports to land in src/mpm, src/bonds, rxn.py) | none | none | decided | the force and impulse port is one of the four magic ports (see INTERFACES) |
| E15 | Lazy path taught the outdoor gates (or made obsolete by the bitmap), before D7 | decision D9 (sequencing rule 1) | src/voxel/lazylaws.py | tests/test_lazy_laws.py | lazy_exact is off in any world with a climate, so D7 as built would switch it off | decided | blocks E19 |
| E16 | Fick transport in solids as one backward-Euler sparse solve | reply 10 | src/voxel/fick_solids.py (explicit loop, truncates at 50,000 substeps) | none | none | decided | not scheduled to a lane (u) |
| E17 | Gravitational energy as a state function of matter height; body PE separate from held PE | reply 10 | none (today `p["_pe_J"]`) | none | none | decided | next ledger cleanup; not scheduled to a lane (u) |
| E18 | Gas-flow lane: Smagorinsky eddy viscosity, quadratic wall drag, 20 cm face flux split, kernels compiled, flow on for every world, stand-ins deleted | decision D9 item 3; reply 1 | src/voxel/gasflow.py, gasmom.py (built, gate gas.flow off) | tests/test_gasflow.py, test_gas_momentum.py; four fire calibrations; Alpert ceiling jet | on: forge +6.4 ms (ceiling 2-5), fire scenes +2.8 to +3.7 ms; four calibrations fail; ceiling jet within 12 percent at 1.0 and 1.4 m, 1.44 times too hot at 0.6 m | built, measured (off) | lee-eddy test strict xfail (owner D9 call: keep or write wall friction); plume resolution (D*/dx) not checked |
| E19 | D7: default climate for every world; smithing corrections from the library | decision D7, D9 item 4 | src/voxel/climate.py, outside.py (alias coldworld.ColdWorld kept) | tests/test_climate.py | cold world costs -1.15 ms (quiet climate world) | built (gated) | not default; every fire scene's change must be declared; quench-film constants (u) wait on the smithing lane |
| E20 | D8: one carbonation law (pore diffusion), surface law deleted; per-face front depth x_f on exposed lime faces (library 2026-12-02, replacing the 1-2 mm node); igniters as W/m2 surface flux | record 13, 15; Library responses/2026-11-29-mark1-lime-carbonation.md | src/voxel/layers.py, faceenv.py, rxn.py, fick_solids.py | none for the front | library: plaster 2.35 mm/sqrt(day) recomputed (measured 2.5-3.2); mortar about 1.3 measured; dense-lime skin 3-6 micrometres | decided | x_f per face by the Stefan law; AwWindow(0.5, 0.8) replaced by X_max(aw) plus Millington-Quirk saturation; lime D_eff 1-3e-6 m2/s; face heat coupling not wired; ignition time still depends on cell size |
| E21 | MVP-1: one playable voxel room, two-level scope menus on as the NPC default | decision D9 item 5; reply 10 | src/voxel/mindlink.py, src/mind (built) | tests/test_mindlink.py, test_mind_loop.py | none for the room | decided | not built; the default switch changes behaviour and must be declared |
| E22 | Batch 4, healing: one tissue-repair law, infection as a population, lasting effects, twins | record 9 | none | none | none | decided | after E21 |
| E23 | 15c split: material record and rods first (XPBD or implicit bonds, deletes the 1e-4 MPM softening); skeleton and adult bodies; heart, perfusion and pharmacokinetics last | record 9, 15; reply 1 | src/voxel/matrec.py (today's record) | none | stiff wood cannot run in 5 cm MPM (about 2,700 substeps a tick) | decided | the magic columns of the record are fixed by the Level 1 sheet first |
| E24 | 15d light (patches, true darkness, sun, sight by contrast, touch, pain) | record 9 | none | none | none | decided | no light field; everything is lit |
| E25 | 15e gas-phase fire (fuel vapour, flash point, smouldering, species, room pressure, smell) | record 9 | none | none | none | decided | after E18 |
| E26 | 16a primitive action layer, habits as chunked sequences, body clock | record 9 | none | none | none | decided | 28 verbs to be re-expressed |
| E27 | 16b knowledge layer and plan cache | docs/plan-cache-design.md | none | none | none | decided | plan that cannot be built marks a missing general law |
| E28 | Four invariant tests for every wave: entropy never falls in an isolated run; uniform resting matter has zero net flux; a closed cycle gives no net work; half-timestep audit of the law seams | reply 1 (record 13) | none | none | none | decided | not written; owner has not scheduled them (u) |
| E29 | Open owner rule: no special case in the engine | record 2; switches.py (gates, crutches) | switches.py | tests/test_switch_ledger.py | 165 rows, each with owner, reason, "deleted when" and probe | verified | rule holds by the ledger audit only for what a row names |
| E30 | Open owner rule: every joule booked | record 3; ledgers.py | src/voxel/ledgers.py | tests/test_ledger_books.py; matter-change lint (0 unlisted writers); fuzzer | books close to about 4e-4 J of 36 kJ (brine case); fuzzer worst mass drift 0.000 g | measured | four residuals in OPEN ITEMS (forge, door, duel150, body) |
| E31 | Open owner rule: a source for every number | record 2 tags | docs/constants.md; matrec.py | tools/w13_sourced.py | tags WORLD, MEASURED, DERIVED, DECLARED, GUESS, (v) (k) (u) | built | many (u) remain; no count kept |
| E32 | Gates left off, with their cost | record 9 | bodyheat.py, grip, gasflow.py, stance footprint | probes in the switch ledger | body heat +15.5 ms; grip +0.2 to +0.7 ms per holder (ceiling 0.1); gas flow see E18; stance footprint not measured | measured | each needs its lane (E10-E18) |
| E33 | Stale default: `World.__init__` voxel_cm=10 and sim.py docstring say 10 cm; scenes use 5 | record 1 | src/voxel/sim.py | none | 56 call sites pass 5 | decided | still stale, checked 2026-12-02 (sim.py:196 voxel_cm=10, line 200 says reference 10 cm) |
| E34 | Ordinary physics: sudden heating fractures a brittle solid and launches fragments with its released elastic strain energy (1-2 m/s for glass and quartz, under 1 m/s for rock, library 2026-12-02); 10 m/s or more needs a gas driver (steam from inclusions or pores); a gas pop needs gas flow on | O4 (2026-12-02); lightning on rock; fire-heated stone | src/voxel/support.py `_law_crack` (thermal shock, cracks only, no launch); breaking.py `thermal_stress` | none | none | decided | not started; until it exists a cracked gem (O4) flashes white-hot and cracks in place |
| E35 | Drink and eat reach the voxel world: catalog rows for eat, drink, drink_from (src/mind/data/verbs.yaml has voxel: null) wired through the mind link to World.drink and World.eat (bodyheat.py) | MVP-1 slice 0 (docs/mvp1-room-spec.md R1, R3) | src/mind/data/verbs.yaml, src/voxel/mindlink.py, bodyheat.py, vessel.py | none | none | needed | blocks MVP-1 slices 1-5: without them the learner has nothing to learn thirst relief from |
| E36 | Felt thirst and hunger in the self-state the mind link gives (mindlink.self_state has neither) | MVP-1 slice 0 (R2) | src/voxel/mindlink.py, digestion.py (thirst, hunger signals exist) | none | none | needed | blocks MVP-1 |
| E37 | One law from a store to a mouth: taking water or food from a vessel or a stock and drinking or eating it, closing the matter and energy books (no law joins vessel.take_top and World.drink) | MVP-1 slice 0 (R3) | vessel.py, bodyheat.py, digestion.py | none | none | needed | blocks MVP-1 |
| E38 | Thirst and hunger have consequences: dehydration and starvation reach the body (faint, collapse, death) through physiology (_law_life reads neither today) | MVP-1 slice 0 (R4) | physiology.py, digestion.py | none | none | needed | without it a body left alone never dies of thirst, and T-DEAD is trivially met |
| E39 | An illness that lays a body up and needs care (no infection law; the laid-up states that exist, blood loss, cold core, head blow, pain faint, broken leg, connect to no need for a drink) | MVP-1 slice 0 | physiology.py, injury.py | none | none | open | until it exists, MVP-1's care test (T-CARE) is NOT TESTED; first aid for a wound is the only care the engine supports |

---

## 2. MIND table

Lab: lab/mindL (numpy learners, inn world lab/world2). Interface: src/mind. Link: src/voxel/mindlink.py. No learned chooser is in src yet.

| # | Item | Spec (file) | Code (file) | Test or case | Measured result | STATUS | Gap |
|---|---|---|---|---|---|---|---|
| N1 | Principle: the work is in the world; select for what persists | record 10.1 | lab/world2 | rounds 1-3 | 1 of 5 archetypes pass rules, and that one hollow | decided | the world does not yet pay social skill |
| N2 | Principle: no trait flags; traits are dials, history and state | record 10.1 | lab/mindL/mind.py | none | none | decided | B3 fix F4 is the first dial (per-person tau) |
| N3 | Principle: blind rewards, generic learning, local rules | record 10.1 | lab/mindL/{drives2,actor_critic,habit,episodic}.py | L0-L5 | mindL6 B3: dead share 0.019 | built, measured | one-step TD, linear policy (reviewer: survival odds about 25 percent as it stood) |
| N4 | Principle: senses are dials and can break; no god channel | record 10.1 | src/voxel/senses (perception records) | none for dials | none | decided | applies to magic too (see I9) |
| N5 | Principle: three parts of life experience (primed childhood, evolved drives, cultural priors) | record 10.1 | lab/mindL/{childhood,drives2}.py | mindL6 A, B1, B2 | thirst deaths 89 to 67 percent (A); full arm 0.267 dead against rules 0.019 (B2) | measured | B1: 30 and 90 childhood nights no difference |
| N6 | Principle: possibility, not selection; measured effects become acceptance tests | record 10.1 | none | see N20-N24 | none | decided | tests not written |
| N7 | Principle: zero NPC model calls in reactive play (latency budget) | record intro; memory latency-budget | src/mind/choosers.py | none | none | decided | no learned chooser to measure yet |
| N8 | B3 fix F1: marginal destination credit | lab/mindL/PASS_RULE_B3.txt | lab/mindL/mind.py (option f1) | b3.py run | with F1-F5 and concerns: dead share 0.019 [0.000, 0.048] = rules; full was 0.267 | built, measured | (L) loops NOT DECIDED: reversals with relief offered 0.398 a person-night; full_rec dropped by reply 10 (see N15); loops are judged on the B3 re-run after the three bug fixes |
| N9 | B3 fix F2: no memory inflation (clip at 1) | PASS_RULE_B3.txt | mind.py:371 | b3.py | none alone | built; bug confirmed | clip at 1 undervalues food remembered when slightly hungry; fix: assign the remembered need directly (reply 10) |
| N10 | B3 fix F3: confidence on remembered options | PASS_RULE_B3.txt | mind.py:314 (`_see`) | b3.py | none alone | built; bug confirmed | zeroes an option missing because of satiety or a cook stepping out; fix: negative evidence only from a missing room fixture (reply 10) |
| N11 | B3 fix F4: tau a per-person dial, 0.08-0.12 (u) | PASS_RULE_B3.txt | mind.py (f4) | b3.py | none alone | built; bug confirmed | fixed tau cannot make a moderate hunger drop stand out; fix: tau_eff = tau / (1 + k D) (reply 10) |
| N12 | B3 fix F5: habituation (0.8 per choice (u), recovery over a night (u)) | PASS_RULE_B3.txt | mind.py (f5) | b3.py | none alone | built | Thompson and Spencer 1966; Rankin et al. 2009 |
| N13 | B3 care: concerns on (cn2), immediate carer signal | PASS_RULE_B3.txt | lab/mindL/concerns2.py | b3.py | kin share 0.566, ratio 1.33 [1.24, 1.42]; B-KIN met | measured | (C) care of the laid up untestable: 5.1 laid-up person-nights, 0 serves |
| N14 | B3 owner bar | PASS_RULE_B3.txt | b3.py | B-DEAD, B-KIN, B-DEP | B-DEAD met, B-KIN met, B-DEP FAILS: depletion 0.051 against rules 0.026; burn 0.31 against 0.16; X1 79 against 47 | measured | verdict NO; the economy (food step) is where it loses; Sir Ada is the remaining casualty (both fixed deaths) |
| N15 | B3R: the three named bugs corrected (F2 direct need, F3 negative evidence only from a missing fixture, F4 tau/(1 + 3D)), re-run of 15 seeds | reply 10; record 18; lab/mindL/PASS_RULE_B3R.txt | lab/mindL/mind.py, b3r.py | test_b3.py; b3r analyze | lab/results/mindL6/B3R/report.md: VERDICT NO. fixed2 dead 0.076 (8: 7 thirst) against fixed 0.019; depletion 0.073 against 0.051 (rules 0.026); walks 10.1 against 6.9 a person-night; kin ratio 1.66 | measured | the reviewer's diagnosis is not supported for depletion; deaths are a stillness lock (seed 20 replay: sitting at thirst 1.0, the well a room away; F4 makes a near-tie decisive; fixture memories decay in 2 nights); the new childhood is a confound; ablation proposed (Z_k0, Z_bugs, Z_fixkeep, plus a replicate as noise floor), owner and reviewer to decide |
| N16 | B3S: reply 13's two F3 repairs (f3_keep: an uncontradicted fixture keeps its confidence; f3_neg: negative evidence when the needed fixture, person or loose object is absent, not on own satiety), adult-only from the B3R childhoods; arms Z_fixkeep and Z_fixkeep_k0, a 5-seed replicate as noise floor | reply 13 Q4; lab/mindL/PASS_RULE_B3S.txt | lab/mindL/mind.py, b3s.py | test_b3.py (21 pass, incl. the exact fixed2 replay) | lab/results/mindL6/B3S/report.md: VERDICT NO (B-DEP). Z_fixkeep dead 0.048, depletion 0.060, lock share 0.0052 (fixed2 0.076, 0.073, 0.0109); Z_fixkeep_k0 dead 0.010, lock 0.0038; burn and X1 unchanged (0.32, 78 against rules 0.16, 47); differences mostly within the replicate's noise | measured | next: the world model's phantom thirst relief for wait and gossip (diag: about -0.15 predicted thirst change, already inside the trained range; extrapolation adds about 0.03; cross-need subtraction not a cause); F4 at k = 3 suggestive harm, not established |
| N17 | B3T: Rescorla-Wagner cue competition (context, intake, served) in the world model | lab/mindL/PASS_RULE_B3T.txt | lab/mindL/mind.py, b3t.py | b3t analyze (interim) | lab/results/mindL6/B3T/tables.txt: MECHANISM NOT MET in both arms; Z_rw_adult 0 deaths | STOPPED 2026-12-05 (reply 14) | root cause found: errors-in-variables in the watch update (lab/results/mindL6/B3T/STATUS.txt); the INGEST cue hard-coded verbs |
| N18 | B3U: the watch-update fix (watch_icpt: a watched step updates only the intercept, so s1 - s0 is never regressed on the same noisy s0), INGEST not read, f4_k = 0; one confirmation run (new childhoods, seeds 11-16, 42 lives), gated on the mechanism | reply 14; lab/mindL/PASS_RULE_B3U.txt | lab/mindL/mind.py, b3u.py | test_b3.py (33 pass: the noise control shows the old bias; old arms replay) | lab/results/mindL6/B3U/report.md: MECHANISM MET at child end, adult night 45 and end: wait +0.0014, -0.0002, -0.0008; gossip -0.0019, -0.0053, -0.0081 (were -0.159 and -0.147); readings: 0 deaths of 42, 16 lock nights in 3780, walks 7.9, depletion 0.047 | verified | lab/world2 economy tuning FROZEN; the ported learner is the B3U mind (docs/mvp1-plan.md, revised); caveats: 6 seeds, no same-harness old arm, walks high |
| N16 | Reviewer upgrade: k-step world-model rollouts (k = 2-4), others as moving parts of the world | record 16 | none | none | none | decided (only if depletion still loses, reply 10) | replaces destination credit if built |
| N17 | Reviewer upgrade: surprise-scaled learning, episodic memory with eligibility traces on | record 16 | lab/mindL/episodic.py (exists) | none | none | decided | traces on and surprise scaling not built |
| N18 | Reviewer upgrade: talk as uninterpreted tokens with learned reliability | record 16 | none | none | none | decided | after N19 |
| N19 | Biological biases: convex homeostasis (built), bounded horizon with habit inertia, habituation (N12), losses weighted 1.5-2.5 times gains, copy peers seen succeeding | record 16 | drives2.py (convex); rest none | none | none | decided | horizon, loss weight and copying not built |
| N20 | Hierarchy: scope menus choose what; habits (16a), cultural imitation and plan cache (16b) carry out how; sleep consolidation | record 10.5, 16 | src/mind/scope.py (menus) | tests/test_mind_core.py | none | decided | habits and plan cache are E26, E27 |
| N21 | World complexity: tasks one body cannot do, consequences by who saw, real scarcity | record 16 | lab/world2 | none | none | decided | belongs to the voxel world and MVP-1 |
| N22 | Psych test 1: outcome devaluation and habit lag (Dickinson) | record 16 | none | none | none | decided | not written |
| N23 | Psych test 2: partial-reinforcement extinction effect | record 16 | none | none | none | decided | not written |
| N24 | Psych test 3: one-trial aversion | record 16 | none | none | none | decided | needs N17 |
| N25 | Psych test 4: risk sensitivity under scarcity | record 16 | none | none | none | decided | not written |
| N26 | Psych test 5: social learning and order effects (L1-L5) | record 10.3 | lab/mindL/experiments.py | L1-L5 | fail in round 1; still not met in mindL5 | measured | no pass |
| N27 | Voxel transfer: MVP-1 room, 2-3 bodies, one water, one food, one illness; the lab learner wired through mindlink against the rules | reply 10; record 17 | src/voxel/mindlink.py; lab/mindL | none | none | decided | no learned chooser in src; lab/mindL and src/mind must not keep diverging; light, no GPU |
| N28 | Library check of cited research before any number enters code | record 16 | none | none | none | decided | request not shown as sent (u) |

---

## 3. MAGIC table

Spec of record: docs/magic-records.yaml (settled records), docs/magic-science.md (case bank to C197, impossible combinations). No magic code is in src/voxel. Nothing here has run in the engine.

| # | Item | Spec (file) | Code (file) | Test or case | Measured result | STATUS | Gap |
|---|---|---|---|---|---|---|---|
| G1 | D1 the medium: gauge and chiral sectors (crystal deferred by D12), elastic, plastic and fracture thresholds | magic-records.yaml D1 | none | C147-C153 | none | decided | D12 lab decides whether it is two sectors or three |
| G2 | D2 threads: charge-2 condensate, sharp borders, flux tubes; Alice threads rejected | D2 | none | C154-C155 | none | decided | M-Lab 3b |
| G3 | D3 chemistry: oriented fields, redox shuttling at 1-3 V, spin-state driving | D3 | none | C156-C160 | none | decided | rate-and-barrier port (I4) |
| G4 | D4 arrangement, not bulk: weak electromagnetic link, spin-and-shape coupling, bandwidth filter, fuel draw from back-reaction | D4 | none | C46, C161-C174 | none | decided | per-voxel response tensor in the material record |
| G5 | D5 doorways: local handle surgery, mouths born together, borrowed volume | D5 | none | C24, C143-C144, C175-C182 | none | decided | surgery move unproven (reviewer: a 1-handle attachment) |
| G6 | D6 speed: one top speed, quasi-static near field plus ray-marched pulses | D6 | none | C183-C189 | none | decided | C189 revised |
| G7 | D7 climate: every world takes a climate from its setting, no magic presets | D7 | src/voxel/climate.py (engine side) | C190-C193 | none | decided | is engine row E19 |
| G8 | D11 slice order: M1 contact, M3, M2 (after body heat), M4, M5, M6, M7; slice by mechanism, not trope | decision D11 | none | none | none | decided | M2 waits on E12 |
| G9 | D12 crystal sector deferred; M5 gauge and chiral only; arrested chiral tangles, nucleation yield and avalanche bursts decide C147-C153 | decision D12 | none | C147-C153 | none | decided | pass makes D1 two sectors; fail (C150, C151) returns the crystal sector |
| G10 | D13 doorways: no upkeep rule; costly to build, cheap to keep; flux creep | decision D13 | none | C181 revised, C194-C197 | momentum toll about 73 m/s per 1000 km across the axis (decision log) | decided | a 5 cm ring cannot brake 73 m/s (5,400 g); open long links are wind tunnels; flux creep needs a lab check |
| G11 | D13b frame-matched crossing: v_out - v_B = R (v_in - v_A); recoil split to the anchors | decision D13b | none | C181, C195, C196; G2 round trip | symmetric split closes momentum and kinetic energy (verified by hand); about 36.5 kN per anchor at 1 t/s on a 1000 km link | decided | split not unique, fixed at L5; M-Lab 2 puts it in code |
| G12 | Guardrails G1-G7 (one energy functional, exploit tests, no ghosts, extreme environments, 3D, robust factor 2-10, grid speed limit) | record 11.2 | none | M-Lab 2 G2 tests | none | decided | the same eight gates bind every slice (record 11.5) |
| G13 | CONST2: Level 1 is the constitution; Level 0 is a postulated UV ontology; constants in buckets A, B, C | magic-records.yaml CONST2; reply 11 | none | none | none | decided | L1 Part B and L6 parked |
| G14 | L0 target universe on one page | docs/magic-L0-target.md | none | pass rule: reviewer sign-off | written and verified by the workflow; reviewer sign-off (u) | specified | now a UV note, not a gate |
| G15 | L1 baseline: ED of ring-exchange quantum spin ice (Part A) | lab/magicL/L1_DESIGN.md; PASS_RULE_L1.txt | lab/magicL/qsi_ed.py | lab/magicL/test_qsi_ed.py (10 tests) | A1-A5 support: ice states 90, 3618, 2,891,562; zero modes exact; E0/hexagon -0.250, -0.2165, -0.1903 at V=0; RK point E0 = 0 within 7e-15; 64-site gap 0.574 to 0.328 toward RK (one size, not photon evidence) | measured | 64 sites only the zero-winding sector (the 800M cap killed 2.9M states); PASS_RULE_L1 item (d) fits Coulomb on an L=6 torus, which is wrong (use the lattice Green function); Part B parked (CONST2) |
| G16 | M-Lab 1: Level 1 sheet and window solver | docs/magic-level1-sheet.md and docs/magic-level1-notes.md: v1.5 FROZEN 2026-12-02 (reply 12; laws frozen, further checks executable in M-Lab 2); owner decisions O1-O7 all settled (records O1-O7) | lab/magicL/l1_windows.py (run 7, 74 tests) | windows over C1-C197, A2 quietness, G4 environments | lab/results/magicL/M1/report.md run 7: every owner item settled, no options left; A2 e_1 4e5 J/kg, r 4 (margins 40, 2); A3 eta_b 0.45 (margin 2.2); A4 67 kHz; A5 1.1e12 Hz (factor 28.6); A7 k_x 1e-4 (margin about 90); A1 g_M <= 63; lightning cracks only deposits under about 2-47 kg | verified | done; A1 lower (OQ15), A6, A8-A11 wait on M-Lab 3 and the brain normalisation |
| G17 | M-Lab 2: the Level 1 GENERIC toy (core laws lab/magicL/l1_toy.py, checks l1_toy_checks.py) with closure and G2 exploit tests | reply 11; reply 12; reply 13; PASS_RULE_M2.txt plus two addenda | lab/magicL/l1_toy.py | test_l1_toy.py: 50 tests incl. mutation tests | lab/results/magicL/M2/report.md: all 18 checks PASS (C1-C9, R1, R2, G2a-g); C9 paid charging closes to 2.7e-16 and its undetuned-Q control fails as required | verified | sheet errata v1.5.1 applied (W_d law, recoiling-face frame, E_pair owns the whole ring energy, W_max, launch wording, digits); open for the reviewer: where omega_store lives (two new columns or magic_lines), driven reversal of an opposite-signed store, hand-closing a ring, a write step past e_cap |
| G18 | M-Lab 3: chiral knot box (decides D12) and charge-2 Ginzburg-Landau box | reply 11 | none | knot barrier 40-43 kT; xi over lambda; tube tension; pinning | none | decided | exports the bucket C ratios |
| G19 | M-Lab 4: two-branch quantum check, last | reply 11 | none | speed split (c_M - c)/c below the engine resolution; no joint ordering | none | decided | uses diagonal S_E(k, tau) and a periodic Green function; the 16- and 32-site winding artefact is gone at L of 3 or more |
| G20 | Slice M1: gem fireball, contact-only first (ledger, store, trigger, ring-up tell, waste split, hand-off to fire) | record 11.5; D9 item 6 | none | zero-magic goldens bit for bit; ledger closes; C185 | none | specified | after MVP-1 (E21); inanimate fuel and gem only until M2 |
| G21 | Slice M2: body-only spark (power and heat caps, fuel draw, brain coupling, weak link) | record 11.5 | none | C169; 1 MJ warms 70 kg about 4 C | none | specified | needs body heat on (E12) |
| G22 | Slice M3: waves (near field plus pulses, dispersion, air cutoff, interference, sensing, force port) | record 11.5; D11 | none | C183-C189, C162 | none | specified | magic_n and magic_abs on the material record with neutral defaults |
| G23 | Slice M4: materials and the D4 couplings | record 11.5 | none | C46, C161-C174, C170 | none | specified | needs the 15c material record |
| G24 | Slice M5: border layer, knots as sub-grid objects, sparse scars | record 11.5 | none | C147-C155 | none | specified | gauge and chiral only (D12) |
| G25 | Slice M6: chemistry control | record 11.5 | none | C156-C160, C171 | none | specified | needs the rate and barrier port |
| G26 | Slice M7: doorways and pockets | record 11.5 | none | C24, C143-C144, C175-C182, C190 | none | specified | needs the force port for anchor loads and L5 |
| G27 | Later: spirits, bounded rebuild, planes, regional layer, packs | record 11.5 | none | none | none | decided | not cut into slices; a slice must name a mechanism first |

Tier estimate (physicist): tier 1 passes about 60 percent of the cases, tier 2 about 85, tier 3 about 100. Constants exported to the engine: about ten, bucket by bucket on the Level 1 sheet.

---

## 4. INTERFACES

| # | Interface | Owner | STATUS | Needs next |
|---|---|---|---|---|
| I1 | magic to engine: thermal `deposit` (src/voxel/ledgers.py:288), the one road for a joule from an act into the world | engine | built (deposit exists, one-flow rule) | signature and units written into the Level 1 sheet; a magic ledger term; zero-coupling goldens bit for bit |
| I1b | magic to engine: the matter-change gate (src/voxel/matterchange.py, the `book_mass` flag, the 'no unlisted writer' lint); magic deposits, doorway and fuel conversions change matter only through it | engine | built (R1 added replace mode for fill) | magic writers listed in the lint before M1 |
| I2 | magic to engine: metabolic fuel draw (bodyheat.py `stores_J`) | engine | decided; body heat built but off | body heat on for every world (E12), then the draw is a sheet-fixed signature |
| I3 | magic to engine: force and impulse port into MPM and bonds (includes doorway anchor shear load, D13b) | engine | decided; not built | built in the performance and seams lane (E14); signature locked by M-Lab 1 |
| I4 | magic to engine: reaction barrier and rate multiplier (rxn.py, reactions.py), D3 | engine | decided; reaction rows built | signature locked by M-Lab 1; M6 uses it |
| I5 | magic to engine: per-voxel magic columns on the material record (anisotropy, chirality factor, spin density, magic index, absorption and leak, crack energy cap), all neutral by default | engine (15c) | decided | exact columns from the Level 1 sheet before 15c starts; zero-magic world stays exactly today's engine |
| I6 | magic to engine: tick placement and the quasi-static solve plus ray-marched pulses | magic lab, then engine | decided | the sheet fixes where M1-M7 slot into the tick; "idle world pays almost nothing" measured |
| I7 | mind to engine: the mind link (src/voxel/mindlink.py): the world as a backend; jobs are catalog verbs matched to menu rows by payload; reflex tier with no model calls | engine and mind | verified (tests/test_mindlink.py) | scope menus as NPC default (MVP-1); declared behaviour change |
| I8 | mind to engine: src/mind (percepts, beliefs, self-state, options, two-level and batched menus, choosers) and the lab learners | mind | built; no learned chooser | port the B3 learner behind the chooser interface; stop lab/mindL and src/mind diverging; coarse off-screen twin under the twin protocol |
| I9 | magic to mind: what a mind perceives of magic and how it acts | none named | decided as principle only: no god channel (record 10.1; wave-by-ablation lesson), no direct mind-shapes-field (nogood V2), no planting beliefs in strangers | a mind senses magic only through ordinary perception records and the wave sensing of M3 (C162), and acts only through menu verbs that reach the ports (I1-I4); a spec row once M2 (brain coupling) is cut; owner named after MVP-1 |
| I10 | engine to mind: the world complexity the minds need (tasks one body cannot do, scarcity, who saw) | engine | decided | MVP-1 room carries one water, one food, one illness |

---

## 5. OPEN ITEMS

**From the repair (w15r end report):**
1. Forge `energy_drift_rel` 0.020 (2e5 J of 3e7). The record 2026-12-02 suspects a combustion booking gap (u).
2. Door, duel150 and body residuals, 0.03-0.24 against a 10 kJ floor.
3. Below absolute zero: FIXED 2026-12-02 (w16 skin lane; WORK/w16/skin/report.md): skin added to CARRIED_OPT; fuzzer --strict-fp 150 worlds clean with seed 92 as a named regression; stepcheck vs base27 PASSED with 5 declared DIFFER (drop_test, swing, rescue, flee, ledge: a falling hot cell keeps its skin); full suite 0 failed (60 min, N=2). Left: MPM promotion still drops the skin (as before; no case shows it). History: TRACED 2026-12-02 (WORK/below0K/report.md): fuzz seed 92, tick 4. The per-cell skin store is not carried with falling matter (`skin` is missing from `bodies.CARRIED_OPT`), so `support._settle` moves E, mass and fluid but leaves the skin behind; the surface temperature `AMBIENT + E/C + skin` read by `layers_world._soot_pass` then goes to -315 to -544 C in three WOOD cells. Joules are booked; the skin no longer matches its matter. Not the 3c floor removal: batch 3 lane 3h removed the clip in `temp()` that had masked it. FIX (first item of the engine lane): add ("skin", "skins") to CARRIED_OPT (checked in memory: seed 92 runs 300 ticks clean under np.seterr(invalid="raise")); tests: carried-opt round trip with skin, a falling hot cell keeps its skin, soot and layers tests under invalid="raise", the fuzzer under invalid="raise" with seed 92 kept as a regression case, then all 150 worlds.
4. The face_env readout bounds were loosened from 1e-5 to 5e-3 (2e-2 at 380 K). The cause is skin relaxation; the magnitude is unchecked.
5. T0 smoke runs 105 s against a 60 s target.
6. Three non-strict xpasses (2 in T1, 1 in T2), not named. The strict R3 xfails did not flip. The SLOW list will drift.
7a. base26c_golden.json went stale after the golden.py change and was not rewritten (base27 replaces it as the base).

**From the batch 3 follow-up (w15f end report):**
7. Float64 cost: idle +3.7 ms (+16 percent), crowd +5.6 percent, tree_fell +7.5 percent. Removing `_matter_scan` (E10) is the win.
8. The brine fact: the owner decision was taken (reply 10), done in R3.
9. Water-on-wood: the halving is 32-33 s against 30 s; the oil half is a strict xfail.
10. Loosened bounds with named causes (E3); the 12 percent blade-in-air bound is (u).
11. Strict xfails kept: lee eddy with gas flow on; no faint at 25,000 ft; the fall force ratios of Zhang 2017.
12. Smaller defects: one-tick transient where a body is not one lump (fuzz seed 70); the MPM seam test runs dry; an unreproduced warning in the 48-case run.
13. Quench-film constants are (u), until the smithing lane.

**From the mind lab:** B-DEP fails (N14); loops (L) are judged on the B3 re-run (full_rec dropped, reply 10); care of the laid up untestable; the three bugs (N9-N11) are confirmed and unfixed.

**From the magic lab:** Part B (SSE photon) is parked (CONST2); PASS_RULE_L1 item (d) needs the periodic Green function fit; the ED has two small code nits (dead code; int32 indices would cut peak memory 3-4 times).

**From the w16 engine lane (slices 1-3, 2026-12-04):**
- A latent base28 bug fixed in outside_world._env_refresh: its cache kept only the id() of the heat-capacity array, so a new array at a freed id looked unchanged (test_cold_world W1b); no golden bit moved.
- tools/golden.py SKIP now holds `_cap_key` (cache bookkeeping), so the base28 golden was re-recorded from head; stepcheck found it equivalent.
- Trap: importing tools/golden.py re-execs the process unless PYTHONHASHSEED matches; inside a pytest-xdist worker that kills the worker and hangs the suite near 99 percent. Any test that imports it must set PYTHONHASHSEED first (test_brick_audit_dynamic.py does).
- The per-writer brick check (row E10).

**Not scheduled to a lane (u):** E16 (backward-Euler Fick), E17 (potential energy as a state function), E28 (the four invariant tests), the library request for the cited mind research (N28).

---

## 6. THE STANDING RULE

1. Every wave ends with a full-suite run on the merged tree (`tools/suite.sh all`, under the lock and the cap) and an update of this map: the rows touched change status, their measured cells get the number, and new gaps are written down.
2. No new lab part or slice starts until it names the row of this map that it fills. If no row fits, the row is written first, with its spec, test and gap, and the owner agrees to it.
3. A row moves to "verified" only on the merged tree, and to "measured" only with a number from a report.
4. Open items stay listed until a row or a ledger line closes them. Nothing stays loose without a named cause and a named fix (decision D10).
