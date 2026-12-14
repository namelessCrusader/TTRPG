# MARK1: after reply 21, two design questions (N30)

2026-12-14. This follows docs/review-context-12.md and the reviewer's reply 21 (references/mark_1_reply_21.md, recorded as section 27 of docs/mark1-record.md).

Round w22 is paused after its mind lane, before its timing day. Nothing in w22 is committed yet. This short packet asks two design questions about N30 and reports what the round did and what it is fixing meanwhile.

## 0. In one page

- **The stop-ship is fixed.** The innate effort cost is now concave in the joules and eased by the learner's drive:

  effort = -C ln(1 + J / J0) / (1 + K D)

  - C = 1.0 and K = 160 are free numbers (u), set on the real room menus before any room run.
  - J0 = 33.4 J is the raised arm.
  - The results:
    - at thirst or hunger 0.8, p(walk to the jug or the bread) is 0.08-0.21 per decision for every carried body (it was 1e-4 or less);
    - a sated body waits 99.5-99.8 percent of its picks;
    - a fresh learner still explores the walk (0.12-0.14).
  - In the smoke, A, B and C all walked to the jug and drank, and B and C ate. Sated turns fold again in about 2 s.
- **Two problems remain. They are the questions.**
  1. Needy bodies brawl.
  2. Body A never ate.
- **Meanwhile three clear faults are being fixed:**
  - the learners cannot tell the jug from the bread;
  - the fold's thirst forecast runs 2.4 times slow;
  - the E50 test must be updated to the remainder reply 21 accepted.

  The first may change both questions, so the fix round re-measures the decision table after it.

## 1. Question 1: needy bodies brawl

- **What we see.** The drive term (1 + K D) eases the cost of EVERY option once any need presses, not only the options that serve it.
  - At thirst 0.8 a carried body picks per decision:
    - strike 0.08-0.09;
    - kick the door 0.09-0.11;
    - open the door 0.10-0.13;
    - shout 0.14-0.18.

    With no effort cost at all those would be 0.11-0.14 each; the cost restrains a sated body, not a needy one.
  - In a hunger-0.8 smoke, one turn had B making 52 shouts, 22 strikes and 17 kicks: 10,746 fine ticks and 509 s of wall.
  - So a room-day's wall time now depends on how long the bodies stay needy. That is why we did not run the timing day.
- **Why the walk needed the easing.** The inn's one-step world model gives walk_to only +0.03 to +0.06 over waiting, even at need 1.0. The walk does not relieve the need; the drink after it does. Any effort cost large enough to make a sated body wait therefore also buries the walk, unless something lifts the walk.
- **Options (all general, never per verb):**
  - **(a) Ease each option's effort by the relief the learner itself expects from it** (its own world model's predicted drop in drive), not by the drive as a whole. Acts that serve nothing keep their cost when needy. The walk's predicted relief is small, so this may not lift it enough on its own.
  - **(b) Let the walk inherit the value of what it reaches:** a two-step look-ahead on the learner's own model (walk, then the drink it enables), the reviewer's earlier k-step rollout upgrade (build map N16). It changes how the mind decides, not what it has learned, so no childhood re-run. It is a larger mind change.
  - **(c) Accept a restless needy room.** Measure how long needs last when bodies walk and drink at 0.08-0.21 per decision, and time the run from that.
  - **(d) Fix the typed targets first (section 3), then re-measure.** If the inn's learned walk-to-the-well when thirsty carries over once the jug reads as water, the walk may no longer need the drive easing, and a plain concave cost could restrain the needy too.
- **Our lean: (d), then (a) if needed.** (b) is the most principled, but it is the larger change.

## 2. Question 2: body A never ate

- **What we see.** In 4 runs (hunger 0.45-0.9, 7-14 turns each), A walked to the jug and drank but never walked to the bread.
  - Its p(walk to bread) is 0.08-0.10 per decision.
  - In a quiet room a waiting body decides only about once a turn, because the quiet-wait grain is 300 s. So A's expected wait for a meal is about 50 minutes of room time even when it is hungry.
  - B and C ate (C has the bread in reach).
- **Two parts:**
  - **(i) The decision rate when needy.** The fold wakes a body at the rules arm's need levels (0.2 and 0.3). The learner then waits, and its next decision is a whole grain later. A real hungry person reconsiders more often.
    - One option: the waiting grain shortens as the drive rises (a body-side rule, not a mind rule, applied to every arm).
    - Another: the learners wake at their own setpoints.
  - **(ii) The walk's score**, as in question 1. With typed targets A may simply prefer the bread when hungry.
- **Options:** (a) a need-scaled waiting grain; (b) leave the grain and rely on (d) of question 1; (c) accept slow meals and let T-DEAD and T-WASTE judge them.
- **Our lean:** see after the typed targets. If A still does not eat, (a), because it is about time and attention, not about what the mind values.

## 3. What w22 did and what is being fixed now

**Done in w22 (not committed; its gate passed stepcheck, with door_jam_learn and door_flee declared from the effort feature, and stopped before the suite at the owner's request):**
- **The heat lane** (packet 12): the slow net no longer refuses MVP-1 turns. The fold's air is within 0.09-0.13 K; room and walls are 5-8 percent high from the compact body law, launched as stated per reply 21 Q1. The speed notes for bodyheat are done.
- **The mind lane:**
  - **The effort form and its real-room gate test.** Floors: sated p(wait) above 0.97; at thirst 0.8 p(walk to the jug) above 0.10; fresh above 0.05.
  - **The fold's chatter at need crossings.** watch_horizon now replays the step that first sees a crossing in 1 s steps: 2,124 stepped ticks become 302. Declared, not bit-identical.
  - **The closure.** The 3e-6 J residual is float64 rounding on two cancelling 1.8e9 J terms. The criterion is per turn: at most 1e-6 J + 1e-8 J x fine ticks.
  - **A dated Addendum 4** supersedes Addendum 3's effort section.

**Being fixed now (the owner asked work to go on while these questions are open):**
1. **Typed targets.** The reader gives a store's walk_to target the type "none", so a learner cannot tell the jug (water) from the bread (food) and walks to either. Stores are to carry what they hold as the walk's target type, mapped to the inn's equivalent places or things, so the inn's learned weights apply.
2. **The fold's thirst forecast runs about 2.4 times slower than the body.** C's thirst was 0.198, the forecast put 0.2 about 17 turns away, and the body's own rate said 7. A fold can therefore run through a thirst crossing and the mind sees it up to one turn late, which breaks the fold's "stops early, never late" contract. The likely cause is that the forecast omits the water the heat law takes through skin and breath. To be fixed in the law.
3. **The E50 fold-air test** is to be updated to the remainder reply 21 accepted, with the reason.

After these, the decision table is re-measured with the typed targets, so the answers to questions 1 and 2 rest on it. No timing day and no launch until both are answered.

## 4. Questions for the reviewer

1. **Needy bodies brawl:** (a), (b), (c) or (d)? If (a), is the learner's own predicted relief the right per-option measure? If (b), is a two-step look-ahead on the inn-trained world model acceptable without a new childhood?
2. **Body A never ate:** a need-scaled waiting grain applied to every arm (a body rule, not a mind rule), or leave the grain and let the typed targets and the outcome measures decide?
3. **The thirst crossing:** we treat "the fold may reach a crossing up to one turn late" as a bug in the forecast, not a tolerance. Agree?
