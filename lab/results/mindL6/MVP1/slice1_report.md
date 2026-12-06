# MVP-1 slice 1 report: the room as data, the adapter, throughput

Date 2026-12-06. Engine commit read from .git/HEAD and its ref: **ff4d60a23b5a6c8bd4ed24b4486efe779efa6c05** (sim-waves-9-13). Rule: PASS_RULE_MVP1 plus addendum 1 (2026-12-06). Git was not run, so "src/voxel has no uncommitted changes" was NOT checked here (the runner must check it).
Files written: lab/mindL/mvp1_room.py, lab/mindL/test_mvp1_slice1.py, lab/mindL/seam_adapter.py (edited), lab/results/mindL6/MVP1/throughput.json, this report. Nothing under src/ or tests/ was touched.

## First lines (what the reviewer must read)
1. **Throughput: the plan as written is NOT feasible.** One room-day of three awake bodies costs 7.9 h (body heat off) to 27 h (body heat on) of wall time, tick by tick. The plan is 1,080 to 1,530 room-days: 356 to 1,725 wall days. E12 is necessary but not sufficient.
2. **R1 is only PARTLY met: no body can walk to a store.** `drink` and `eat` rows exist and are named right, but they are offered only within arm's reach of a store, and the link has no row that walks to a store. Bodies placed 2-3 m away (as the spec places them) have the menu {shout a warning, wait}. This blocks the learner's first drink, so it blocks slice 2.
3. **Adapter misalignment found and fixed.** B3U's childhood blobs were made under the family cast (10 target columns); the adapter's reader starts on the default cast (8). They did not load. Mind.load also asserts the person's name, which fails for bodies named A, B, C. Both fixed, with tests.
4. Power smoke check (task 4): **skipped**, throughput does not allow it (6 room-days, about 109 h with body heat on).
5. Care of the laid up: NOT TESTED (E39 open), as addendum section 5.

## 1. The room (lab/mindL/mvp1_room.py) and R1-R7

Built only from BodyWorld, World.fill, World.add_door, scenes._person with a bodysheet sheet, the stores mixin (`add_store`), `vessel`, and the digestion stores. Lattice 86 x 98 x 54 cells at 5 cm: interior 4.0 x 4.0 x 2.5 m, stone floor, 3-cell (15 cm) stone walls and roof, one wood door (mechanism record, 0.9 x 2.0 m) in the south wall with 0.6 m of lattice air outside it, `w.exits` set to the door, air 20 C, no climate, no light, no fire. Water: one vessel of 12 L (u, spec) against the north wall. Food: one stock of 8 loaves x 500 g = 4,000 g of bread (u, spec) on the east side. Bodies: A adult male (73 kg), B adult female (64 kg override), C male 50 kg, fat 0.10, glycogen x0.4, water deficit 1 percent of body mass (u, spec numbers; a start STATE and dials, no flag; sex of C is my pick, the spec does not say). The tbw_death_pct dial is the default 25 for all three. Start state of C is set after the heat record exists, with the books closed (the glycogen change goes through the named injection `stores_init`).
Measured: build 0.13 s, settle 1.3 s, peak RSS 284 MB for one room (561 MB in the checking process that built four), under the 1,200 MB cap.

| R | Result | Evidence (all on ff4d60a) |
|---|---|---|
| R1 mouth/hand rows | **PARTIAL** | catalog runnable on voxel: `drink`, `eat`; `drink_from` is not (catch 2 fixed on the engine side). With a store in reach `bind` offers "drink the water jug" and "eat the bread"; the lab mapping gives drink -> "drink", eat -> "eat" (unmapped: none of the two; `shout_fire` maps to None and scores 0, counted). **But** `_store_options` calls `store_rows`, which tests arm's reach; `bind` has walk rows only to seen doors and persons. In the room as specified the menus of A, B, C at ticks 0, 400 and 1200 are only {shout_fire, wait}. A body cannot go to the jug. Needs a `walk_to` row for a store (engine lane). I did not move the stores to the bodies to hide it. |
| R2 drives and felt numbers | **YES** | verbs.yaml: drives thirst and hunger have voxel tests (`body: thirst/hunger, above 0.6`). `body(who)` gives (hunger, thirst) as floats in 0..1 (C at start: hunger 0.3144, thirst 0.2500, while `feels` is empty: the words would read 0). |
| R3 conserved pair act | **YES** | one drink (250 g) and one helping (50 g) by A in the room: `total_energy` change 0.0 J; jug+stock lost 300.0 g = gut gained 300.0 g; body+jug water changed by 18.0 ml = 36 percent of the 50 g bread (the stock's water is in its grams); injection `food` 611,387 J booked. The engine's per-writer audit (tests/) was not run by me. |
| R4 what thirst does | **A LAW EXISTS (E38)** | on a built room body, forced loss of total body water: 12 percent: no event (fit 0.73); 17.5 percent: `faints` why "thirst", alive, awake False (fit 0.52); 26 percent: faints then `dies`. Matches addendum 1 (faint line 17.0, death 25.0). Hunger death not exercised. |
| R5 illness | **NOT TESTED** | no law connecting a laid-up body to a need (E39 open, E22 after E21). T-CARE NOT TESTED. |
| R6 fits, door, golden | **PARTLY** | memory yes (284 MB). Door: mechanism and exit built; a body standing at it is offered "open the door to the south" and "kick the door to the south". The three bodies are offered no door row in 1,200 ticks (the exit is not in their `known` map), so walk_to/flee_to through the door, and LEFT, were **not exercised**. Determinism: two runs of 400 ticks with the Rules chooser give the identical hash of E, mat and stores (same, 3aa9d013c1cfc885). The zero-change golden before/after the seam is a slice-2 item, not done. |
| R7 commit | **YES** | `mvp1_room.engine_commit()` reads HEAD and the ref; every result file must carry it (throughput.json does). |

Extra readings from the room (not R items): the hunger signal of a fed body rises about 0.24 per hour (A: 0.0199 at 300 s by ticks, 0.270 at 3600 s asleep, folded) so it crosses T1's 0.3 line in about 1.2 body-hours even asleep, and body C starts above it. T1's hunger half therefore has little room before the first meal; this is a reading for the reviewer's power criterion, not a change.

## 2. The adapter and B3U's blobs

Checked with 42 real B3U childhood blobs (full part-by-part comparison on 3 of them, wm and ac on all 42) (/home/nisargparikh/.cache/mark1-build/mindL6/B3U/childhoods, concerns="cn2", 30 nights) and one synthetic blob with every weight array filled; test file lab/mindL/test_mvp1_slice1.py (5 tests pure lab, 7 with `voxel`; existing test_seam_adapter.py 7 of 7 still pass).
Found, not fine as it was:
- **Name/kind assert**: `Mind.load` asserts the blob's person and kind equal the learner's, true in the inn, false for room bodies A, B, C. The adapter now loads the blob as the carried mind of the household (`Learner.load_blob`): the body keeps its name, the kind is the blob's unless the caller names one (`kinds`), every one of Mind.PARTS is set.
- **Cast misalignment**: blobs are made under `FAMILY_CAST` (ac.U has 10 target columns); the reader starts on the default cast (8). Fixed by `seam_adapter.use_family_cast()`, to be called once per process before any learner, for ALL arms (fresh and rules too). `load_blob` now refuses on any shape mismatch of wm/ac arrays rather than loading misaligned columns; a test shows a family-cast blob is refused under the default cast and loads after `use_family_cast()`.
Result after the fix: every part (actor, habit, valence, world model with priors and counts, effects, concerns, partner models, episodic memory of options and places, curiosity, generator state) round-trips bit for bit through a room body (deep comparison, 3 real blobs part by part, all 42 for wm and ac, and the synthetic one). The concerns object is carried but unused (adapter keeps concerns off, learner reads actor and world model only). Actor scores of body A equal those of Jon exactly; the world term differs by design because the drive dial D is drawn from the body's own name and is not in the blob (same for the carried and the fresh learner of one body).
Continuous needs: in a real room run (200 ticks, mind link, `Seam(Household)`), every `Seen.body` the learner got equals `backend.body(who)` exactly, as floats named hunger and thirst; no body fell back to the coarse words (`coarse` = 0); C's thirst 0.25 / hunger 0.31 reach `needs()` as 0.25 and 0.31, not 0.0 and 0.6. Test: `test_seen_body_gets_the_engines_floats_not_words`. Menu check (addendum 6 (5)): rows {drink -> drink, eat -> eat, shout_fire -> None, wait -> wait}; no `drink_from`.

## 3. Throughput (details in throughput.json)

Unprofiled, 600 ticks after warm-up, CPU shared (load about 3.4, 86-88 C), tick = 25 ms of world time, so a room-day = 3,456,000 ticks.

| case | ms/tick | wall per room-day |
|---|---|---|
| body heat on, idle | 31.3 | 30 h |
| body heat on, Rules mind linked | 28.2 | 27.1 h |
| body heat off, idle | 11.2 | 10.7 h |
| body heat off, Rules mind linked | 8.2 | 7.9 h |

What dominates the tick (profile, ms per tick, tottime): body heat on: lattice heat conduction 7.0 (the warm bodies keep the lattice conducting), numpy reductions 2.4, lazy hot-region build 1.9, hands reach 1.7, senses look-around 1.5, radiation 1.1. Body heat off: hands reach 1.6, reductions 1.6, look-around 1.4, walkable 0.7. Body heat costs about 20 ms of the 28 (on minus off, linked), the same as the build map's E12 row (+20.5 ms for four people). `_law_life` itself is small (1.5 s of 26 s profiled).
Slow-time path (slowtime.advance, approx=True, BodyHeatTwin, airsink): folds **sleeping** bodies only. 3 bodies asleep, 3600 s: 82.5 s wall (603 ticks stepped, 143,397 jumped, tier "reduced"). 300 s: fold 65 s against 1,341 s ticked (with the scheduler attached the tick was 112 ms, under load); the folded stores agree with the ticked ones: hunger 0.0202 vs 0.0199, A water 43794.9 vs 43795.1 ml, core 36.40 vs 36.39 C, glycogen and fat within 0.01 g. **Awake bodies do not fold**: blocker "awake person" (an awake run: 4000 fine ticks, 0 jumped, 463 s). So one room-day = 16 h awake ticked + 8 h asleep folded = **18.2 h** (body heat on). Fold needs body heat on.
Projection, plan = 34 room-days x 15 seeds x 3 arms = 1,530 room-days (1,080 if the rules arm runs only the 4 test days):

| engine state | wall days, 1,080 to 1,530 room-days |
|---|---|
| now, body heat on, night folded | 820 to 1,160 |
| now, body heat on, all ticked | 1,220 to 1,730 |
| E12 lands and costs nothing, all ticked (body heat off figure) | 356 to 504 |

**Verdict.** Not feasible as written, by a factor of about 30 to 100 even in the best case. E12 must land before MVP-1 runs (it removes 20 ms of 28), but it is not enough: with it, a room-day is still 7.9 h. A 14-day run of 1,530 room-days needs about 13 minutes per room-day, 0.23 ms per tick, 36 times below the body-heat-off figure. What would do it, for the reviewer and engine lane to decide: fold awake bodies while they wait or walk a known route (the T5 scheduler already folds at 82 s per sleeping hour, 33 min per fully folded day, about 35 wall days for 1,530), or a coarser decision grain, or fewer room-days or seeds (the rule forbids lowering after the fact, so this goes back to the reviewer before any arm runs). Nothing was lowered or dropped here.

## 4. Power smoke check (seed 10)
Not run. It needs 3 room-days x 2 arms (6 body-windows from 6 room-days), about 109 h with body heat on, and the bodies cannot yet walk to a store (R1), so the carried and fresh arms could not drink at all. Nothing is written to power_check.json and no switch of T1 is made or implied.

## Open for the engine lane (in order)
1. A walk row to a store (R1) and to the door the bodies have not seen yet; without it MVP-1's learner has no first drink.
2. Throughput: awake fold or equivalent, plus E12.
3. The hunger signal's rate against T1's 0.3 line (reading above).
