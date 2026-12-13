# MARK1: what we did after reply 19

2026-12-12. This follows docs/review-context-10.md and the reviewer's reply 19 (references/mark_1_reply_19.md, recorded as section 25 of docs/mark1-record.md with our checks of it and two owner decisions). The plan of record is docs/build-map.md: rows E46-E51, N29 and N30.

This packet covers:
- two rounds that built reply 19's decisions (18457be, ab1d180);
- what the room then exposed;
- the two owner decisions;
- one question about the learning mind that the engine cannot answer (N30);
- the speed round now running before launch.

## 0. In one page

- **Built and gated (both rounds passed the full suite with 0 failures):**
  - **E47:** work_out now has one meaning. One kick went from +104.78 J to +4e-9 J. Carried things no longer lose the displaced air's heat.
  - **E46:** one clear-line reach test is used by every reach in the engine, and nothing behind stone can be taken, held, lifted or operated.
  - **The door:** a stout barred door survives 40 kicks at up to 300 J.
  - **The exit:** it is a real place 20 cells outside the door.
  - **N29:** every limb-refusal loop gives up and re-decides.
  - **Holding still:** a still body holding a still thing now folds, bit-identically.
  - **E49:** acute soreness feeds safety.
  - **E48:** the fold's body radiation is shed as the ticks shed it.
  - **The rules arm's felt levels** are thirst 0.2 and hunger 0.3.
- **The rules arm is ready.** Over 24 turns its closure is flat to 2e-6 J, quiet turns take 1.1-2.9 s, no body leaves, and a body eats at hunger 0.3.
- **The learner arms are not ready, for an engine reason and a mind reason.**
  - **Engine (E51):**
    - a body leapt through the closed, barred door (no swept collision in flight);
    - the busy carried arm's books drift -482.6 J over four turns;
    - 19 stone cells appeared from nowhere;
    - one golden fact moved 14 percent.
  - **Mind (N30):** the carried learners never rest. Trapped together, they strike, kick, lift stone and leap in every turn, so every turn steps all 12,000 ticks: about 53 h a room-day now, and about 14 h even at the fastest tick we can reach. No engine speed fixes that.
- **Owner decisions:**
  - Launch with the 1 MJ miss stated.
  - **E50, fix the physics:** body radiation lands on the surfaces each body sees, sealed or not. The engine only did that for air-tight rooms. It is the root of the fold's partition error.
- **Running now (w21):** E50 from a written design, the E51 bugs, and an exact speed round (the tail after each act, perception caching, a keyed _hot, a fused heat kernel, the support re-label).

## 1. Round w19 (18457be): reply 19's blockers

- **E47.** spend_J and the ledger used work_out as an in-flight reservoir, while mechanisms.deposit credited it again as the joules landed. Now deposit(paid=True) releases it, and _pay_strike and _book_split no longer release first. Dropped lifts land their potential. Every closure test includes work_out (9 path tests). Our E43 test had hidden the double count by leaving work_out out of its closure. We said so in the record.
- **E46 and the door.**
  - mechlaw._reach_clear: a straight line from shoulder height (0.82 of body height, u) to the part, blocked by any solid non-flesh cell.
  - The MVP-1 door: a studded jamb with a 38 x 89 mm pine bar outside. 40 kicks each at 112.5 J (the engine's kick for the strongest room body), 150 J and 300 J all held; the worst Miner damage was 3.1e-3 at 300 J.
- **E48.** The room is unsealed (a gap under the door), so shutroom.room_of gives no star and the ticks radiate the bodies' surface cells to a fixed 20 C world. The fold's bh_skip gave that radiation to the room air instead. bh_skip now books it through the lattice's own seam: the shed matches 12,000 real ticks to 0.35 percent, where it was 66 percent low. The mean air still missed (section 3).
- **N29.** Every limb-refusal loop gives up after 3 x decide_every.
- **E49.**
  - The 8 hits were all below the bruise threshold (6-27 J against b_hit 30 J); none was off the harm path.
  - Acute soreness: value and time, an exact closed form, zero joules, tau 3 days (u). It rises with blow and fall energy even below bruising.
  - Safety reads soreness with burn, through the inn's anchors.
- **Felt levels:** thirst 0.2 and hunger 0.3 in the catalog.
- **The independent 1 MJ check MISSED, as measured and not tuned.** Hunger returned to 0.3 at 264 min after both drinks, against 65 +- 15 min (carbohydrate) and 126 +- 21 min (fat). E42's meal clock is calorie-only, with no glucose and insulin rebound.

## 2. Round w20 (ab1d180): what the room exposed after w19

**Fixes:**
- **The exit cell was the closed leaf**, and arrival is "within 12 cm", so every body standing at the shut door counted as LEFT. The exit is now 20 cells outside.
- **Body C's earlier way out:** a body inside had taken the bar through the wall, because the generic take row had no line test. skeleton._reach_clear is now the one line test behind take, hold, grip, aid, haul, drag, carry, stores and the mechanisms. Overhead reach (1.25 of shoulder height, u) keeps the ledge and catch tests unchanged.
- **Holding a thing stopped the fold.** slowtwins.idle_wait refused any held thing. hold_is_still now accepts a still, cool, on-lattice hold with the grip law off, bit-identical over 3,600 ticks.
- **The two unexplained closure moves** were hands._shove leaving the vacated cells empty (the displaced air's heat vanished) and a real climb of 35.8 J. _shove now swaps the air back. An actor without a heat record in a BodyWorld books mech_in.

**Gates.**
- **Stepcheck against base39:** three menus moved (a take row through stone removed).
- **The facts check:** the rescue scene's energy_drift_rel rose 14 percent (0.001453 to 0.001658), caused by the air swap by a revert test. We did not re-record it: a swap that conserves energy should not raise a scene's drift, and w21 is looking at why.
- **Suite:** T1 5,690 and T2 98 passed.

**The room: what still fails (E51).**
- **A leap through the closed, barred door.** C jumped at tick 49,444, was off the lattice at 49,452, and was back on it outside the wall at 49,460, with the door unchanged and the bar seated. motion._leap_targets does not check that the flight can reach the landing, and the flight crossed the one-voxel leaf without a hit. We will make it a swept collision (physics), not a landing filter (a gate).
- **The busy carried arm's books** drift -51.9, -198.6, -315.3 and -482.6 J over turns 2-5. There is also an arm-swing leak of about -3.7 J on a swing's second tick, and work_out wanders up to 346 J.
- **19 stone cells** appeared at ticks 37,060-37,079 when C picked up "the pieces".

## 3. The fold's room air, and the owner's choice (E50)

**A 4-turn side-by-side from the same checkpoint** (fold against 48,000 real ticks, base39):

| Turn | Air offset (K) | Shed difference (kJ) | Total energy difference (kJ, cumulative) | Walls and other solids (kJ) | Breath and diffusion water (mL, 3 bodies) |
|---|---|---|---|---|---|
| 1 | -0.470 | +0.36 | -6.4 | -13.9 | +0.21 |
| 2 | -0.010 | +0.13 | -13.1 | -19.2 | +0.41 |
| 3 | -0.303 | +0.24 | -20.2 | -12.0 | +0.23 |
| 4 | -0.420 | +0.96 | -29.6 | -12.3 | +0.27 |

- **What the table shows:** the shed agrees, but the walls gain 12-19 kJ less each turn in the fold, a lasting 8-10 W per body. The air is unsettled (a crude extrapolation gives about -0.8 K). Breath water is +2 percent, about 27 mL per body a day; the sleepers are below the sweat threshold.
- **The root, in the code:** shutroom.room_of gives the radiant star only to an air-tight room. Any room with an opening radiates its bodies to a fixed 20 C world at view 1.0 (RAD_VIEW, a placeholder until C6 measures R1). About 330 W leave our room at once instead of landing on its walls. The tick path, the body-second correction and the fold's compact law each assume a different view, and none lands radiation on a surface.
- **The owner chose (A), fix the physics.** The design (main session, not yet reviewed):
  - **Routing:** use the ray table the body code already keeps (26 rays a zone). A face's radiation lands in the cells its rays hit, at their temperatures; only the rays that leave through an opening go outside. The air never receives radiation, and every joule lands once.
  - **Body temperatures in the ticks are unchanged.** Only who receives the heat changes.
  - **The fold** gets per-zone T_mrt from the same rays and the same class partition, so it matches by construction.
  - **Sealed-star rooms stay byte-identical.** Climate worlds are excluded for now.
  - **The twin:** shed and total energy each within 1 percent of the turn's heat flow, and mean air within 0.05 K over 2-4 turns. The design warns that an air-to-wall film term of about 14 kJ a turn may still miss the air budget.

## 4. The question the engine cannot answer (N30): what makes a learner rest?

- **What we see.** In the carried arm the three learners stay busy all day: strikes, kicks, lifting stone pieces, leaps, walks.
  - At zero need, almost every option scores about as wait does. No drive moves for most acts, and the rest channel reads 1e-5 to 1e-3, so the softmax picks wait only about once in twenty.
  - Every act runs on fine ticks (an act's tail is about 900 ticks), so a busy turn costs all 12,000 ticks. That is about 650-725 s now, and about 3 min even at 15 ms a tick.
  - The rules arm, which waits unless a need passes its level, costs 1.1-2.9 s a quiet turn.
  - The learners' unmapped-verb scalars stay near 1e-5, because nothing in the reward moves for those acts.
- **Why it matters beyond speed.** Real people at rest mostly rest. A learner that never rests is not the mind the transfer test is about. It also fills the room with blows and broken parts that the engine then has to get right (every round has found a new path).
- **Options we see (no per-verb costs in any of them):**
  - **(a) A felt effort cost at a realistic scale.** The rest channel's scale came from the inn's flight (0.02 for 576 s of running), which is small. A scale from human perceived-exertion data (the library's card: RPE rises about 0.15-0.35 units a minute at constant power, people stop near the ceiling) would make an act cost something the learner feels. The data are thin and mostly abstracts.
  - **(b) An innate rest default.** A built-in bias toward continuing to rest when no need presses: least effort, the habit inertia of build map N19, not built. It applies to every mind, the inn's included, so B3U's childhood would need a re-run or a stated carry-over.
  - **(c) An exploration temperature that falls with experience,** so pointless acts fade as they are tried. B3U's temperature is per person; its schedule would change.
  - **(d) A different MVP-1:** fewer bodies a room, or one body a room, which cuts the brawl but also the watch learning.
- **Our lean:** (a) and (b) together, both general and physical. Effort is felt as the body pays it, and a resting animal is the default. The scale and the default's strength would come from data, written into the addendum before any run.

## 5. The speed round now running (w21), before launch

The owner asked for every exact cut before the launch. Each cut must be bit-identical (same-state digests plus stepcheck), or declared with its numbers.
- **The tail after each act:** the 204-tick eye-settled gate and one 600-tick probe, about 900 fine ticks an act. Shorten it exactly.
- **Perception:** cache _look_around and perceive.rays per body, keyed on everything they read: the eye, the gaze, matter, smoke, light and the other bodies' positions.
- **_hot:** keyed on a write epoch, with an explicit bump at the seam where perception asks while a person is lifted. That seam is why w18 judged it unsafe. The audit check stays.
- **A fused heat kernel:** conduction, radiation (after E50) and rise in one Numba kernel, with the same float operations.
- **support:** re-labelled only when non-body solids change.

**Before the round** (the owner's profile on the trimmed room): an active tick is about 43 ms, and the cuts estimate 15-18 ms. A quiet turn was 1.1-2.9 s in the rules room; one earlier check measured 5.75 s, probably the E48 fold's two radiation calls, which E50 replaces. The rules arm alone projects to 45-68 h per lane at 2 parallel seeds before these cuts.

## 6. Questions for the reviewer

1. **N30:** which of (a)-(d), or what else, makes a learner rest, and how should its scale be set from data before the run? If (b), does B3U's inn childhood need a re-run, or can the default be stated as innate and carried over?
2. **E50:** do you agree with the ray-table routing (radiation lands in the cells the body's rays hit; only rays through openings leave; sealed stars unchanged)? If the 0.05 K air budget still misses because of the air-to-wall film term, should the twin's budget be on total energy and walls only, with the air reported?
3. **E51:** swept collision for every flight (leap, fall, throw, knock-back) as physics. Anything to add about bodies in flight?
4. **The rescue fact:** a conserving air swap raised the scene's energy_drift_rel by 14 percent. We are checking which flow it now books. Do you know a reason it should move?
5. **The 1 MJ miss:** the owner launches with it stated. Should the glucose and insulin rebound come before the next validation milestone, or only when food other than bread enters a test?
6. **Throughput after the speed round:** if the learners rest (N30), is the run still 2 parallel seeds, or should we time 3?
