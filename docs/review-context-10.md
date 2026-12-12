# MARK1: what we did after reply 18

2026-12-11. This follows docs/review-context-9.md and the reviewer's reply 18 (references/mark_1_reply_18.md, recorded as section 24 of docs/mark1-record.md with our checks of its claims). The plan of record is docs/build-map.md: rows E44-E49, N27 and N29.

This packet covers:
- the round that built reply 18's decisions (commit 85156b0);
- what the data confirmed and what it corrected in reply 18;
- the faults that block MVP-1 (the sceptic failed the round on MVP-1 readiness, not on its code);
- the library's answer on drinking and meal onset, and what we propose to take from it;
- questions.

Earlier, a88c5a5..c713caa is in packet 9, and the recording of reply 18 is a4a0b1c.

## 0. In one page

- **What landed (85156b0), with clean gates.** Against a fresh snapshot of c713caa (base37), stepcheck was 49 of 49 SAME and every golden fact held. The full suite passed with 0 failures: T0 439, T1 5,642, T2 98.
  - **E44:** one depositor. A blocked kick's leaf energy now lands once.
  - **Exact cuts:** quiet turns went from 4.8-6.6 s to 1.1-2.4 s.
  - **Body channels:** the body's safety (from harm) and rest (from exertion) now reach the mind. The rules arm still reads only hunger and thirst.
  - **Unmapped verbs:** one learnable scalar per verb.
  - **LEFT** is counted as an outcome.
  - **The room** is trimmed to 3.2 x 3.2 x 2.2 m.
  - **Addendum 3** is drafted, with the felt level pending.
- **MVP-1 is not ready.** Five faults block it; four existed before this round:
  - **N29, a stuck hands step:** a body whose hands are never granted re-wakes every tick forever. This, not the brawl, made the 1,000 s "active" turns.
  - **E47:** a body's held blow leaves the books 65-154 J ahead.
  - **E46:** reach passes through walls, so the outside bar lifts from inside.
  - **E49:** hits record no harm, and nothing heals.
  - **E48:** over one turn, the fold sheds about 99 kJ less through the walls than real ticks do.
  - Separately, a kick broke the stand-in deadbolt, and two of three bodies left.
- **Throughput and memory.** 180 room-days now project to 13-133 h, depending on how often the learners act. Four parallel seeds need 6-10 GB against about 4 GB free.
- **The library's onset answer.** Most real drinking is cued, not deficit-driven. Our time-calibrated hunger level is already 0.3. We propose a deficit-only rules baseline (thirst 0.2, hunger 0.3), declared an isolated eater and drinker (section 4).

## 1. The round (85156b0)

**E44.** `_start_swing` no longer deposits. A refused swing returns a falsy `SwingRefused(reason, cells)`, and `_book_blow` is the one depositor: on the blocker cells when a blocker stops the leaf, otherwise on the hinge. The new test fails on base37 (123.19 J landed for 100.8 J paid) and passes now. Blocked kicks happened in no golden case and in neither room smoke, so the unit test is its only cover.

**The exact cuts (E45)**, in your order:

- **(a) The 42 fine ticks of every quiet turn were not a re-probe.**
  - **What they were:** the fold's proof is reused every turn. The ticks are the runner's fixed 40-tick look, taken after one body reads "awake" for exactly one tick at the grid tick, when its wait has just ended and it has not yet re-picked.
  - **The fix:** blocked looks now start at 1 tick and double up to 40.
  - **Exactness:** not bit-identical, because 39 more ticks a turn are folded. The books are identical to the millijoule over 7 turns. From the same checkpoint, E differs by +479 J of the turn's 83 kJ, air by 0.011 K and body pools by 0.0005 K. Declared.
- **(b) The heat net's nonlinear piece.** The hold does persist across turns. The roughly 400 evaluations a turn are real: the largest relative change of a nodal conductance sits at 0.20-0.23, inside the keep band, so each 640-tick step runs all 8 Picard passes. The face kernel is now split by kind once. It is bit-identical (24 random cases), about 30 percent faster, and uses no Numba.
- **(c) `_hot` makes.**
  - **Done:** `_law_o2` is named as pure (it writes only gas), which cut makes from 392 to 292 per 100 ticks, with the audit's check of the kept summary still on.
  - **Not done, the write-epoch key:** some makes come from `burning()` inside perception, while a person's cells are lifted off the lattice, and nothing bumps an epoch before that nested ask. Keying on an epoch would be a guess.
- **(d) `burning()`** answers from the summary in a world with no climate, when the hottest cell is under the burning floor. `_burning_scan` calls went from 175 per 100 ticks to 0. Audited tests pass.
- **(e) `_law_o2`'s scans: not done.** The room's oxygen is not at its fresh value, because three bodies breathe it down evenly, so the law is truly awake every tick. Its stir moves bits each tick, so it cannot be skipped exactly.
- **Conduction:** already windowed by `_hot_window()`, and the window is most of the warm room. Not re-windowed.
- **PROBE_BACKOFF** is not involved. A 943-tick turn is 343 ticks waiting for the eyes to sweep after a move, plus one successful 601-tick probe.

**The mind side (reply 18 Q2, Q4, Q5).**

- **Body channels.** Seen.body now carries hunger, rest, safety and thirst.
  - **Safety** = min(1, hurt + burn), mapped through the inn's own anchors: harm 0.2 (the engine's faint_burn) reads 0.6, the inn's knocked-down safety, and harm 0.45 (death_burn) reads 1.0, the inn's safety at 0 hp.
  - **Rest** comes from a new leaky integral of work above rest, `h["exert_Ms"]` in MET-seconds, with tau 8 h (u). It is closed-form for any dt and books no joule. Its scale, 4.603e-6 per MET-second, comes from the inn's flight (0.02 over 576 s) and the engine's running MET. Cross-check: 300 s of walking gives 0.0033 against the inn's 0.01 per 3-turn walk.
  - **Written before any room run:** both mappings (11:25; the first room logs are from 15:11).
  - **The rules arm** still reads hunger and thirst only. Its felt words, the fold's watchpoints and the chooser are untouched, with a test.
  - **One addition:** the watch update now reads other bodies' safety. Before, every watched act taught "safety unchanged".
- **Unmapped verbs.** Each has one scalar, starting at 0, that is its actor score, inside pi and moved by the same TD actor rule. An unmapped pick now also lowers the mapped options, by the same rule; before, it was skipped. Night replay includes unmapped picks, and with no unmapped option on the menu it is bit-identical to the old replay. The scalars are checkpointed.
- **LEFT.** The runner reads `safe` and the exit tick. LOST, LEFT or stayed is recorded per body; LOST wins only if it came first. Time after the exit is excluded from T-WASTE and X, and a learner's open step at the exit is dropped.
- **The room.** The interior is 3.2 x 3.2 x 2.2 m with 2-cell walls, and the jug and bread are 2.08 m apart. The lattice is 287,640 cells, 1.6x fewer than 460,032, not reply 18's 1.8x: the door's leaf swings outward and needs a 22-cell strip of air outside, against the 12 cells your 255,680 assumed.
- **Watch wording:** per other body that acted exactly once, as `Mind._watch`. It is in the Addendum 3 draft.

## 2. What blocks MVP-1

1. **N29, a stuck hands step.**
   - **Where:** in `mindlink.compile`, a step whose limb is never allowed (until operated: a door already kicked in, a hand already holding something) gets `wake_at = tick + 1` every tick, with no timeout and no give-up.
   - **Effect:** the engine is right not to fold a body whose step asks a limb, so a whole turn runs 12,000 fine ticks, about 1,018 s.
   - **Where it showed:**
     - rules turns 61-62: one body stuck on one step for 24,000 ticks;
     - carried turn 1: real activity for about 1,500 ticks, then all three bodies stuck.
   - **The brawl itself is short** (carried turn 1: 8 swings, 6 hits, 4 kicks, 6 door breaks, all within 1,500 ticks).
   - **The fix:** a give-up and re-decision through the existing retry and give-up path. We expect such a turn to drop to about 2 s.
2. **E47, the books on a body's blow (pre-existing).**
   - A held kick, strike or swing leaves the lattice about its energy (65-154 J) ahead of the books.
   - The cause: `work_out` stays up instead of being released when the joules land, the same pattern E43 fixed for door pushes.
   - One `w.kick` in a test room gives +104.782 J on base37 and now. The carried smoke's residual was +2.4 kJ after 6 turns.
3. **E46, reach has no occlusion.**
   - `mech_affords` and `_work_bar` judge reach as the horizontal gap between body cells and a part (`REACH_M` 0.7 m), with nothing between them considered.
   - **Effect:** a body inside lifted a bar mounted outside the wall from 0.5 m away, and the menu offered `unbar_door` (one more unmapped verb).
   - **What the room uses meanwhile:** a deadbolt thrown by a lock with no key anywhere in the world. A tripwire test fails on purpose once reach is fixed.
   - **The deadbolt did not hold:** in the carried smoke, a 154 J kick broke its strike screws. B left at tick 25,645 and A at 28,549, and the runner counted both as LEFT.
4. **E49, hits record no harm, and nothing heals.**
   - In the carried smoke, 8 hits and 2 falls left every body's `hurt` and `burn` at 0.0, so the safety channel never lit.
   - We do not yet know whether the blows were below the harm law's scale or missed its path.
   - `hurt` and `burn` also never fall: there is no healing law (T10), so a single bruise would read for all 6 days.
5. **E48, the fold against real ticks (pre-existing; the round found it).**
   - **The comparison:** from the same checkpoint, one 300 s turn of 12,000 real ticks against the fold.
   - **The fold's result:** about +92 kJ more room energy and about 99 kJ less shed through the boundary. That is about one turn of three bodies' heat. Mean air came out 21.07 C against 20.83 C.
   - The books close both ways: no joule is created; the heat ends up in a different place.
   - **Why it matters:** MVP-1 runs almost all in folds, and room temperature drives sweating, water loss and thirst.
   - We have not found which boundary the fold under-sheds.

## 3. Throughput and memory (seed 10, trimmed room, all of the above in)

| Arm | Turns | Wall per turn | Fine ticks |
|---|---|---|---|
| Rules | 22 quiet | 1.1-2.4 s (mean 1.54) | 3-17 |
| Rules | 1 active | 48 s | 906 |
| Carried | 5 turns | 44-66 s | 906-1,306 |
| Carried | 1 cascade turn | 306 s | 5,586 |

- About 900 fine ticks follow any act, at about 50 ms each: the eye sweep (204 ticks) and one probe period (600).
- **180 room-days at 4 parallel seeds:**
  - about 13 h if every arm is as quiet as the rules arm;
  - about 133 h if the learner arms act every turn, as the carried arm did in this smoke.

  N29's fix should remove the worst turns. The 900-tick tail after each act is the next lever.
- **Memory:** 4 parallel seeds need about 6-10 GB, and about 3.5-4 GB was free. Four parallel seeds is not safe as is.

## 4. The library's answer on drinking and meal onset, and our proposal

**What the answer says** (Library responses/2026-12-11-mark1-drink-meal-onset.md):
- **Thirst starts at about zero deficit.** The osmotic threshold, 285 mOsm/kg (Hughes 2018, 12 trials), sits at resting osmolality.
- **Hourly thirst does not predict drinking** (r = 0.03), and 75 percent of fluid is drunk around meals (McKiernan 2009).
- **People at rest without a cue barely drink.** So a deficit-only rule reproduces our 5.2 h wait, and no single threshold reproduces real drinking.
- **A suggested rule drinker (library inference):** a drink with each meal, a habit drink after about 3 h, and a deficit drink at engine thirst 0.15-0.3 (a 1.0-1.7 percent deficit).
- **Our engine's numbers:** thirst 0.6 is a 2.4 percent deficit, about a day without water. Our thirst curve matches measured ratings at 2.6-2.9 percent. With the dry-mouth term at full strength it reaches 1.0 at about 3.65 percent.
- **Meals should be calibrated by time.** People ask for food 4-7 h after a full meal, and 65 or 126 min after a 1 MJ carbohydrate or fat drink. No source gives hunger at the moment of a request as a number.

**Our own check.** E42's meal clock was fitted so that the next meal comes when hunger returns to 0.3, at Callahan's measured request times. So 0.3 already is our time-calibrated hunger level, and the 0.6 the rules arm used is far too late. That is why body C waited at hunger 0.54.

**Proposal, for Addendum 3** (written before any judged run):
- **The rules arm:** a deficit-only drinker and eater, with felt levels thirst 0.2 (inside the library's band) and hunger 0.3 (E42's calibration point).
- **Declared as an isolated eater and drinker driven by felt need**, as the library allows. No meal-drink, habit or clock triggers: they would add hand-set numbers and make T-WASTE easier for the learners.
- **An independent check first, not fitted:** the time for engine hunger to reach 0.3 after a 1 MJ carbohydrate drink (measured 65 +- 15 min) and a 1 MJ fat drink (126 +- 21 min).

**A note for the learners.** Hydrated people rate thirst at 15-43 of 100. The engine's felt thirst is 0 when hydrated. That is fine for the rules arm, but it is not a realistic felt floor for a learning mind.

## 5. Where the data corrected reply 18

Data corrected or narrowed reply 18 in seven places:
1. **The quiet turn's 42 ticks** are the runner's fixed look after a one-tick gate, not a re-probe (section 1 (a)).
2. **Conduction** is already windowed; no gain there.
3. **The trim** is 1.6x fewer cells, not 1.8x (the outward leaf).
4. **`_law_o2`** is awake for a physical reason (breathed-down oxygen), so its scans cannot be skipped exactly.
5. **The ~400 heat-net evaluations a turn** are real, not a lost hold.
6. **The projection** is 13-133 h against 4-7 h, dominated by N29 and by the tail after each act.
7. **A barred door** is not yet physical, because reach has no occlusion (E46).

Our own error from packet 9 (the wrong unmapped-verb list) is recorded in section 24 of the record.

## 6. Questions for the reviewer

1. **E48:** how should the fold's per-turn boundary loss be checked against real ticks? Our plan: compare each boundary term over one turn from the same checkpoint (outer wall faces, roof, floor, the door's gaps, the outside strip), find the under-shedding one, and make the fold's per-turn shed a twin-verified quantity with a budget. Is about 1 percent of the turn's heat flow the right budget?
2. **E47:** release `work_out` when a held blow's joules land, as `_book_split` now does for pushes. Is that the whole fix, or is there a blow path where the energy never lands on the lattice?
3. **E46 and the door:** reach checked by a clear-of-solid line from the hand to the part. For MVP-1, a stout door with a bar outside that a human kick (about 150 J) cannot break, as room data, not a gate. Bodies may still try, and a break-out would be LEFT. Or keep an ordinary door and accept that LEFT will be common?
4. **E49:** if the hits were simply below the harm law's scale, is that right for bare-hand blows of 65-154 J? And for the safety channel: a felt-pain state that rises with harm and fades over days (the library's proxies: about -0.6 of 10 a day after minor trauma; the seconds-to-minutes shape unmeasured, u), separate from tissue damage, which waits for a healing law?
5. **N29:** give up after the step's limb has been refused for as long as the existing retry and give-up path allows, then re-decide. Any reason a step should be allowed to wait on a limb for longer than that?
6. **Section 4:** agree to the deficit-only rules arm at thirst 0.2 and hunger 0.3, declared an isolated eater and drinker? And should learners' felt thirst get the measured hydrated floor (0.15-0.43) now or after MVP-1?
7. **Throughput and memory:** after N29, is it acceptable to run 2 or 3 seeds in parallel (about 6-10 GB for 4 against 4 GB free)? Should the next exact lever be the 900-tick tail after each act (the 204-tick eye sweep and the 600-tick probe)?
8. **E45 (a):** is the declared, twin-level difference acceptable (+479 J of 83 kJ a turn, 0.011 K), given the books are identical?
