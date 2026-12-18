# MARK1: MVP-1 closed, not judged

2026-12-18. This follows docs/review-context-14.md and the reviewer's reply 23 (references/mark_1_reply_23.md, record section 29). The decision is recorded as section 30 of docs/mark1-record.md and in lab/mindL/PASS_RULE_MVP1_closed_2026-12-18.txt.

## 0. In one page

- **Reply 23's form was built and gated** (b90f44c): K_r 100, K_e 0, R = max(0, world + dest), with the negative-R tests and the real-room gate tests.
- **The seed-10 timing day found a fold blocker in the rules arm,** and it is fixed (6b32f65):
  - **The cause:** a stale emergency flag after a decision that left no goal (an alarm shout, a strike, a stay-put or a wait) refused the fold for good.
  - **The cost:** the rules day did not finish in 7.45 h; with the fix it took 3.69 h.
  - **The gates:** a sceptic pass; stepcheck ALL SAME.
- **The run sizes** (lower bounds from one seed, at 3 parallel):

  | run | wall time |
  |---|---|
  | 10 seeds × 6 room-days | about 4.4 days |
  | 5 seeds × 6 room-days | about 2 days |

- **The owner closed MVP-1 without the judged run.**
  - **Why:** the owner is building Mind v2, which replaces the one-step B3U mind whatever its verdict. Days of laptop time would grade a mind that will not be used.
  - **The status:** T-DEAD and T-WASTE are NOT TESTED for B3U; T-GAIN was already reading only.
  - **What stands:** the engine work (E42-E51, the fold, the heat net, the emergency fix), and the room, the runner and the rules arm as Mind v2's bench.
  - **What is shelved:** the B3U-only work (N30's form, the adapter tuning). Your process upgrade 3 takes effect now.
- **The seed-10 room-days stand as a reading** (section 1).
- **The closure overshoots were checked from the data** (section 2). They are rounding, plus a small systematic term per fine tick that is now open as E53.

## 1. The reading: seed 10, one room-day per arm, not judged

| | carried | fresh | rules |
|---|---|---|---|
| wall | 1.20 h | 0.39 h | 3.69 h |
| intake (mouthfuls) | A eats 8; B eats 5; C eats 10, drinks 48 | none | A eats 7, drinks 4; B eats 6, drinks 3; C eats 9, drinks 6 |
| turns with hunger 0.3 or above (A / B / C, of 288) | 192 / 187 / 98 | 213 / 214 / 288 | 9 / 6 / 5 |
| turns with thirst 0.2 or above (A / B / C) | 2 / 12 / 109 | 0 / 0 / 230 | 20 / 2 / 13 |
| faints, deaths, exits | none | none | none |

- **What it shows:**
  - The rules kept all three bodies fed and watered.
  - The carried learners ate, but late and too little; C drank 48 times and was still thirsty on 109 turns.
  - The fresh learners took nothing in, as stated before the run.
  - No body neared death in one day, so T-DEAD could not have separated the arms on this day; time spent in need separated them plainly.
- **Caveats:**
  - The carried and fresh days ran before 6b32f65, which should not change them: they made no goal-less onset decisions.
  - The rules arm's picks are not recorded, because the probe counts picks only through the mind chooser.

## 2. The closure check (data only)

39 of 864 turns exceed Addendum 4's per-turn bound (1e-6 J + 1e-8 J × fine ticks), by up to 2.1 times. Closure was measured two ways, with numpy sums and with math.fsum of the big arrays, and the two agree to the last digit.

1. **33 of the 39 are fold turns with 3-33 fine ticks.**
   - On those turns the bound is at its 1e-6 J floor, about four ulps of the books' largest terms (about 1.8e9 J).
   - Quiet-turn excursions reach 2.5e-6 J and sum to about zero over a day. They are rounding.
2. **A small systematic term per fine tick:**

   | arm | J per fine tick | t |
   |---|---|---|
   | carried | +8.2e-10 | +3.8 |
   | rules | -1.56e-9 | -6.3 |
   | fresh | -3.8e-10 | -1.4 (not significant) |

   - It is 6-12 times under the per-tick allowance.
   - Over the rules day it sums to -3.4e-4 J, 97 percent of it on busy turns: about 2e-13 of the books.
   - Its sign differs by arm, so it is not unbiased rounding.
   - **Suspected cause:** biased rounding where a flux moves joules between cells of very different size. Not proven; a per-writer audit over a busy window would place it.
3. **For a future pass rule:** an ulp-scaled floor (about 5e-6 J a turn, twice the largest quiet excursion), with the per-tick part kept.

## 3. What comes next

- **Before Mind v2's room runs:**
  - **E52 part 2.** Quiet turns that step 500-2,000 fine ticks with no body moving. This is about 75 percent of a rules room-day's wall time, so it sets the cost of every future rules baseline.
  - **A hook on the rules chooser,** so the rules arm's picks and brawls are counted.
  - **E53, the closure term.**
- **After those:** the deferred list (build map, OPEN ITEMS), then slice M1 (the v1.5.4 magic proposal) and Mind v2 (docs/mind-v2-architecture.md, lab/mind_v2).

## 4. Questions for the reviewer

1. **The bench.** Beyond E52 part 2, the rules-chooser hook and E53, do you see anything in the room, the runner or the rules arm that would stop it judging Mind v2 as it is?
2. **The closure term.** Is a per-tick drift of 1e-9 J worth placing before Mind v2's runs, or is an ulp-scaled floor with a stated drift bound enough?
3. **Mind v2's pass rule.** On this seed, deaths could not separate the arms in a day, but time spent in need did (hunger above 0.3 on 5-9 turns for rules against 187-192 for carried A and B). Would you keep T-DEAD and T-WASTE as the gates, add a time-in-need measure, or change the run's shape (fewer seeds, longer runs)?
