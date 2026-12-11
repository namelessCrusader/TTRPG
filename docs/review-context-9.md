# MARK1: what we did after reply 17

2026-12-11. This follows docs/review-context-8.md and the reviewer's reply 17 (references/mark_1_reply_17.md, recorded as section 23 of docs/mark1-record.md). The plan of record is docs/build-map.md (rows E41c, E42, E43, E44, N27).

This packet covers:
- the MVP-1 runner;
- the energy faults its first check found in the engine, and their fixes;
- E42, satiety, from the library's card;
- the other errors and findings;
- the decisions the run now waits on;
- questions for the reviewer.

Round 3 (a88c5a5) is summarised in section 4. The work of sections 1-3 is in the commit that adds this packet.

## 0. In one page

- **The MVP-1 runner is built and its mechanics are checked** (seed 10, one room-hour per arm, committed engine a88c5a5, behaviour not judged):
  - it advances in whole 300 s turns on the shared grid, with 0 off-grid turns in the turns checked;
  - learning moves weights only in the carried and fresh arms;
  - a run killed after one turn and resumed gives bit-identical day digests.
- **The check found energy faults in the engine, now fixed (E43).** In the carried arm, bodies struck each other, kicked the door and fled through it. The body law kept running a body that had left, on the air cells it left behind. One pool reached 55,406 C, an air cell -6,324 C, and the engine stopped. Separately, a pushed door's swing energy was never paid from the pusher's stores. Both are fixed in the law, with a regression test. A third, older fault (a blocked kick books the door's energy twice, +37.5 J) is open as the next small slice (E44). Section 1.
- **E42 (satiety) is built from the library's card and gated.** It also moves the thirst scale, and the rules arm did not drink or eat in 5.2 body-hours. Sections 2 and 3.
- **The learning arms pick room actions the inn never had** (strike, kick_in, shout_fire, flee_to, open) about as often as anything neutral. The reward is only the drop of a drive, so nothing makes them costly. This is for you and the owner to decide (section 3); nothing is changed.
- **Throughput now hangs on how active the bodies are.**
  - A quiet turn takes 5.2 s. An active turn steps all 12,000 ticks and takes about 1,090 s, about 200 times more.
  - 180 room-days on 4 parallel seeds would take about 19 wall-hours if quiet and about 6 days at the rules arm's mix.
  - It would take about 164 days if the carried arm stays as active as it was (it worked the door in every turn checked).
  - So the menu question decides whether the run fits.

## 1. The energy fault: what we know

**Where it showed.**
- **Run:** the MVP-1 runner (lab/mindL/mvp1_run.py) on the committed engine a88c5a5, seed 10, the carried arm (the B3U inn blobs, learning on).
- **Bodies:** after the minds attached, the bodies walked, struck each other, kicked the door and fled. Two ended stuck at the door near cells (43,17) and (47,16).
- **Temperatures:** over the first three 300 s turns, one body's heat pool read 36 C, then 47 C, then 55,406 C.
- **The stop:** the run ended in `bodyair.p_sat`, which refuses a temperature that is not finite or is below -243.12 C (`ValueError: p_sat: T must be finite and above -243.12 C`). The call path was:
  1. `slowtime.advance` (a fine tick, not a fold);
  2. `sim.step`;
  3. `bodyworld._law_life`;
  4. `bodyheat.bh_second`;
  5. `bodynodes.evap_zone`;
  6. `bodyair.evap_max`;
  7. `p_sat(T_sk)`.
- **Guards:** p_sat's guard did its job. Nothing ran on with a non-physical temperature.

**A second sign in the same run.** The run also logged a RuntimeWarning at `src/voxel/heat.py:2227`: an invalid value in `sqrt(GRAVITY * dx * max(dT, 0) / (T_above + 273.15))`. The numerator cannot be negative, so some cell had `T_above` at or below 0 K, or a value that was not finite.
- We cannot tell from the log whether this came before or after the body ran away. The warning goes to stderr unbuffered, while the progress lines are buffered stdout, so their order in the log means nothing.
- Read together, the two signs say energy was created in one place and was very likely destroyed in another (a cell pushed below 0 K). That looks like a writer moving or rewriting energy without the matching entry, rather than a heat law diverging.

**What it was (found with the per-tick energy audit; build map E43).** It was two faults, not one, and neither was a heat law.

1. **A person who had left was still stepped.**
   - The two bodies "stuck at the door" had in fact gone out through it.
   - Reaching an exit takes the person's flesh, and the heat of its voxels, off the lattice into `gone`, and the cells become air (0.15 J/K a voxel).
   - Every law that steps a person skips one that has left (slow body, quiet, physiology, perception), except the body law, `BodyWorld._law_life`. That law kept running B's metabolism on its old cells, writing about +334 J per body second (every 40 ticks) from tick 12,560.
   - The hottest of those air cells read 48 C, then 52 C, then 53 C. The thermoregulation read that as a fever.
   - A body fold later (dt = the whole fold), one pool reached 55,406 C and an air cell reached -6,324 C at tick 59,999. Then the `_rise_share` sqrt warned and `p_sat` refused.
   - So the 47 C reading was already wrong: it was the empty cells, not the body.
2. **A pushed door made energy.**
   - The pusher's swing work (369.8 J at tick 12,375) was deposited as heat when the swing ended, but it was only written on the person (`_work_J`, which nothing reads). The stores were never debited.
   - Kicks were already paid when they were made.

It is not the wave-16 below-0 K mechanism. That one was skin not carried with falling matter; the symptom was the same and the writer different.

**The fixes (general, in the law):**
- **A person who left is not stepped.** `_law_life`, `_law_body_heat` and `_star_bodies` now skip a person who has left. Its pool and stores stay in the books, frozen, and its old cells are plain air in the room pool again. A grep of every other loop over persons found none that writes flesh energy for such a person.
- **A pusher pays for the door.** A pusher with a body record pays the swing's work through `note_work` at the efficiency of muscle. What the stores cannot pay is booked as `mech_in`, never free. A kick is still paid only by `_pay_strike`, so no joule has two payers.
- **Test:** tests/test_w17_door_energy.py has 4 tests. Three fail on a88c5a5; the frozen-books test passes on both by design. 424 neighbour tests pass.
- **Stepcheck:** against base36 (a fresh snapshot of a88c5a5) every case is SAME for these files. No golden case has a person leave or push a door with a body record, which is also why the gates never saw it.

**Why the gates did not catch it.**
- The audits per writer for matter, body and E run on the suite's scenes. None of those scenes has learners striking and kicking at a door with bodies pressed against it.
- The run itself had no audit on. It was a production run.
- The dynamic per-writer check for E and gas would have caught it at the first bad tick. Replies 16 and 17 place that check after MVP-1 (question 1).

**A third fault, older than both, found while closing the room's books (build map E44, open).**
- A kick on a door leaf whose swing is blocked books the leaf's kinetic energy twice. `_start_swing` deposits it on the blockers and returns False, and then `_book_blow` deposits the same joules on the hinge cells.
- At tick 13,135, 191.75 J landed against 154.20 J paid: +37.55 J from nowhere, and not in `mech_in`.
- It is identical in base36. It is the next small slice, with a test that a blocked kick closes to 1e-6 J.

## 2. Other errors and findings from the runner check

1. **The first turn after the minds attach is a burst, and noise acts may cause it.** In the carried arm, turn 1 had:
   - 27 picks and 3 intake acts;
   - every one of 12,000 ticks run one at a time at about 78 ms (958 s, including lock wait).

   Turn 2 had 643 fine ticks (55 s). The fold needs every body asleep or idle on a wait. The strikes, door kicks and flights of section 3 keep bodies active, so part of this burst is very likely the menu question, not the engine. We have not separated the two.
2. **Quiet turns are slower than reply 17's estimate.**
   - Rules arm, 12 turns: about 141 s a room-hour. The typical quiet turn is 5-6 s, but one turn took 81 s, unexplained.
   - Room build plus warm-up takes about 80 s per seed.
   - So a quiet room-day is about 26 minutes (56 if spikes like that one recur), against reply 17's 10-15. This is before E42, which adds intake acts.
   - We did not measure 4 seeds in parallel, so contention is unknown.
3. **The verb catalog cannot be pickled.** The runner checkpoints it by name, and resume is bit-identical.
4. **A dead body's last learning step.** It closes as terminal. If the backend has no `body(who)` reader, it closes with the needs at the pick and reward 0, not the body's last numbers. Addendum 2 allows this ("closes its step as terminal"), but it weakens the death signal, and it is untested in the room.
5. **A wording gap in Addendum 2 on the watch update.** The addendum says the update fires "when exactly one other body drank or ate". The code fires once per other body whose act count between two decisions is exactly 1, so two bodies acting in one interval trigger two updates. This is still to be checked against the lab mind's `_watch`. The addendum is dated and not edited, so a correction would go in an addendum 3.
6. **A process slip.** The sceptic ran a git command that the lane rules forbid. It was refused and no output was used. Cleanliness was re-checked with the runner's own check of the files against the committed tree, which runs no git.
7. **An error of ours in the round.** We told the lanes that the snapshot base35 was the committed tree. It predates round 3, which is probably why the first reproduction did not blow up in turn 3. A fresh snapshot of a88c5a5 (base36) was taken and every gate was re-run against it.
8. **The room checks after E42 and E43 (seed 10, committed engine plus both):**
   - **Carried arm, 5 turns:** no blow-up, no air below 0 K, pools 36.1-36.35 C. The books close except for E44's +36 J. Every turn was active (12,000 fine ticks, 1,060-1,100 s) because the bodies worked the door all five turns: strike, kick_in, shout_fire, open. No body left this time.
   - **Rules arm, 62 turns (5.2 body-hours):** nobody drank or ate. A and B started at deficits of 0.3-1.6 percent and read thirst 0.0 under E42's scale. C reached hunger 0.54 and waited, because the rules chooser acts at the catalog's felt level of 0.6 and put about 0.98 on wait. So the room has not yet shown E42's relief after a drink. That rests on its unit acceptance tests.
   - **Turn costs:**

     | kind | turns | wall per turn | fine ticks |
     |---|---|---|---|
     | quiet | 57 | 5.2 s | 42 |
     | half-active | 2 | 83-87 s | 923 |
     | active | 2 | 1,063-1,079 s | 12,000 |

   - **What that means for 180 room-days at 4 parallel seeds:** about 19 h if all quiet, about 6 days at the rules sample's mix, and about 164 days if the carried arm stays as active as it was. The cost is set by the share of active turns, and the menu question (section 3) sets that share.
9. **E42 (satiety), built from the library's card, briefly.** Details are in build map E42.
   - **Thirst** = S(D - max(O, W)) + 0.3 M. The oral credit and the gut water are the same swallowed water, and a swallow resets the dry mouth.
   - **Hunger** = H_post - 0.8 (0.5 G + 0.3 O_food + 0.2 D), with a calorie-scaled meal clock in place of the idle reset.
   - **The faster constants:** liquid gastric half-time 13 min, water absorption 4.5, carbohydrate 13.5, and the pylorus at 2.75 kcal/min.
   - **Independent checks:**
     - felt thirst 0.389 to 0.056 within 60 s with 782 of 820 mL still in the gut;
     - 542 kcal of bread half-emptied at 124 min (card 132 +- 8).
   - The rest of the acceptance numbers are fitted (u). One miss: satiety at 60 mL/min comes at 870 mL against the card's 450.
   - Stepcheck against base36 moved only w13_body_heat (new state keys). T1 had 5,610 passed and T2 98 passed, with no failures.

## 3. The menu question (for the reviewer and the owner; nothing changed)

**The problem.**
- The room's menu has rows that have no lab verb in the inn: strike, kick_in, shout_fire, flee_to, open.
- The seam adapter scores them 0, so a learner with a small temperature picks them about as often as a neutral option.
- In the first minutes, carried bodies struck each other and kicked the door.
- The reward is only the drop of a drive, so nothing makes these acts costly, and the learner cannot learn they are pointless.
- Fresh learners start from the same zero scores for these rows. In its one checked turn, the fresh arm made 4 picks and had no burst, so we have not seen it there yet.

**The options:**

- **(a) A real felt cost enters the reward.** Pain from being struck, effort or fatigue from exertion: general, never per verb. It keeps "characters may choose anything", and the learner can learn the acts are bad. It changes the reward and probably the mind, so it needs a pre-run addendum 3, and possibly a short re-check of B3U's childhood if the inn has no such cost. This is the main session's lean.
- **(b) Hide unmapped rows from the learning arms.** Simple, but it narrows the menu against the scope principle, and the learning arms then see a different menu from the rules arm.
- **(c) Leave them and report them as a reading.** The transfer test then also measures this noise. T-WASTE is likely unaffected, but T-DEAD may move (strikes hurt). Throughput moves too (section 2, items 1 and 8): at the carried arm's measured activity, the run does not fit at all.

**Two more questions the round raised (owner and reviewer; nothing changed):**
- **A body that leaves the room.** Bodies can walk out through the door; in the door lane's run, B did. After E43 a body that left is off the lattice with its pool and stores frozen. The runner never reads `safe`, so it records constant needs and counts the body alive, never LOST. Should leaving count as LOST, as a third outcome, or void that body's life? Should the door be lockable in MVP-1? A locked door would itself be a choice about the menu.
- **The felt level under E42.** Thirst now saturates near a 4.6 percent deficit, so a body under about 2.5 percent never reads "thirsty" at the catalog's 0.6, and the rules arm did not drink or eat in 5.2 body-hours. The options:
  - lower the catalog's felt level (it is (u));
  - start the MVP-1 bodies at larger deficits;
  - let the rules chooser act on the continuous need, as the learners do.

  The learners read the continuous floats, so this mostly decides how fair the rules baseline is.

## 4. Round 3 (a88c5a5), briefly

Round 3 followed reply 17's answers (recorded with our per-chunk correction in section 23 of the record). It made four changes:
- **Quiet waits:** they end on a shared 300 s grid, so the three bodies wake together.
- **The thermal net:** a per-world record replaces the module-level cache, keyed on the matter epoch, the body generation, the box, the blocking and the skip cells. It fell from 0.161 s to 0.012 s a chunk, bit-identical.
- **The nonlinear hold:** it is carried across chunks. This is twin-verified, not bit-exact.
- **The post-meal probe failure (your Q6):** traced to real perception, the eyes not yet settled after the act. It is now gated by one gaze sweep of 204 ticks.

A room-day fell from 3.31 h to 1.79 h on the old benchmark driver. Most of what was left was that driver's chunk edge sitting off the grid, which the new runner removes by construction.

## 5. Questions for the reviewer

1. **The dynamic per-writer check before MVP-1?** The fault in section 1 is what the dynamic per-writer E and gas check exists to catch, and the MVP-1 room with learners is the first workload that strikes, kicks and crowds a door. Our proposal: run the seed-10 power smoke check with the per-writer E audit on (slower, one seed only), and move the general dynamic check ahead of the MVP-1 run. Do you agree, or should it stay after MVP-1 once this fault is fixed?
2. **The menu question (section 3):** (a), (b) or (c)? If (a), which felt costs: pain from tissue damage and the effort of exertion, both from the body engine?
3. **Throughput:** if quiet room-days stay near 26 minutes after E42, is the optional room trim (3.2 x 3.2 x 2.2 m) now justified? Or should we first take the burst cost out of section 2 item 1 by settling the menu question?
4. **The watch-update wording (section 2, item 5):** per other body that acted exactly once, or only when exactly one body acted in the interval?
5. **A body that leaves (section 3):** LOST, a third outcome, or void? Lock the door for MVP-1?
6. **The felt level under E42 (section 3):** which of the three? Should the rules arm's thresholds come from measured human drinking and meal onsets (we would ask the library), rather than the catalog's 0.6?
7. **E44:** we fix it before MVP-1 as a small slice. Anything to add on how the leaf's energy should split between the blockers and the hinge when a swing cannot start?
