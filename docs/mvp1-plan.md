# MVP-1 plan: the one-room voxel transfer test of the lab learner

Written 2026-12-02, revised 2026-12-05 to reply 14 and B3U. Sources: reply 11 section 5, reply 14 (sections 1 and 4, Priority 2), build map rows I7, I8, I10, E21, N27, `src/voxel/mindlink.py`, `src/mind/api.py`, `src/mind/choosers.py`, `lab/mindL/mind.py`, `lab/mindL/PASS_RULE_B3U.txt`, `lab/results/mindL6/B3U/report.md`, `lab/results/mindL6/B3R/report.md`.

This is a plan, not a result. Nothing here has been built or run. Constants named here are fixed before any run and not changed after.

## 1. What the test asks

One question: does a learner that grew up in the lab's inn (lab/mindL, the B3U mind) still choose well in a different world, the voxel room, where the physics is real and the menus are different?

"Transfer" means two things at once. The mind keeps what is general (needs, drives, how to value an act by the drop in a need). It relearns what is local (which act in this room reaches which need, where things are). If the mind only works in the inn, the test shows it. That is a useful result too.

No GPU. No model calls for NPCs in reactive mode. Light enough to run beside the magic lab.

## 2. Where the mind stands (B3U, reply 14)

Updated 2026-12-05. This replaces the old B3R decision table.

The history in short. B3 was safe and kind but wasteful. B3R fixed three bugs and still failed B-DEP (depletion 0.073 against rules 0.026). B3S and B3T chased the cause. Reply 14 found it: the watch update (`_learn_watched` in `lab/mindL/mind.py`) regressed the change in need on the same noisy reading that produced it. The noise entered the input and the target with opposite signs. Every often-watched verb got a negative slope, so `wait` and `gossip` looked like they relieved thirst when nobody drank. That phantom relief was the waste.

B3U fixed it (option `watch_icpt`: the watch update moves only the intercept), kept `f3_keep` and `f3_neg`, set `f4_k = 0`, and removed B3T's hardcoded INGEST cue. Result, from `lab/results/mindL6/B3U/report.md`: MECHANISM MET at all three points. `wait` and `gossip` are clean (absolute mean at most 0.02) at the end of childhood, at adult night 45 and at the end. Deaths 0 of 42 lives. Drinking is still learned (drink slope -0.16 to -0.30, from the body's own drinks).

Decisions that follow (reply 14, Priority 2):

1. `lab/world2` economy tuning is FROZEN. No more B-DEP chasing in the 2D inn.
2. The learner that is ported is the B3U mind: `f3_keep`, `f3_neg`, `f4_k = 0`, and the `watch_icpt` watch fix. Nothing else is added. No INGEST cue and no verb-name cue.
3. The port goes behind `src/mind/choosers.py` and `src/voxel/mindlink.py`, into a one-room voxel household with water, food and an illness (section 3).
4. Nothing blocks the port. Caveats, stated: B3U is one 6-seed confirmation, and no old arm was re-run in the same harness (the comparison numbers are stored ones). Walks per living person-night were high (7.9). That is a reading in the inn. In the room, walking is cheap, so the room will show if it is the mind or the inn. Stillness-lock nights were 16 of 3,780 (no lock deaths).
5. B-DEP in the inn was never formally met. The room does not need it. T-WASTE (section 6) is judged in the room, and its form is fixed before any run.

Two facts shape the room. First, laid-up time was almost absent in the inn (5 person-nights in 1,350), so care of the laid up was never tested. The room's illness is built to make laid-up time common. Second, Sir Ada was the lone casualty of both minds and rules. The room has one low-reserve body for the same reason.

The mind is used exactly as B3U leaves it. Its constants are not re-tuned for the room.

## 3. The room

One closed room with one door out. Real voxel physics (conserved mass and energy). Nothing is scripted to be fair.

- Water source: one. A basin or well. It is a fixed place the bodies walk to. It can run low (a finite store), so scarcity is real (row I10).
- Food source: one. A store of food items that can be taken and eaten. Finite. One body cannot carry for all.
- Illness: one. A body that becomes laid up and cannot walk to the water. It then needs another body to bring a drink. This is B3's test (C), which could not be tested there.
- Bodies: 3. Two are healthy at the start, one has a low reserve. A 2-body run is the cheaper variant. Each body has its own dials (the voxel sheet), no trait flags.
- Time: a few in-world days, enough for thirst and hunger to cycle several times. The exact length is fixed in the pass rule.

OPEN QUESTION for the owner (the one real gap): the voxel engine has no infection law yet (build map E22, "infection as a population", is after E21). There is digestion, thirst and hunger (src/voxel/digestion.py), heat (thermoreg.py), bleeding and bone. So the illness cannot be a germ. Proposed stand-in, built only from laws that exist: the body is laid up by a real physical state (for example cold exposure, or a wound that makes it down). The test needs only "a body is down for a while and cannot reach water". Slice 0 checks which existing state does this without a new law. If none does, the illness is dropped from MVP-1, the room keeps two needs, and the care test stays NOT TESTED, said plainly.

## 4. The learner behind the chooser interface

The interface already exists. The mind link (`src/voxel/mindlink.py`) makes the world a backend of the mind interface (`src/mind/api.py`). A job is a catalog verb with its roles filled, run as steps on the limb menus. The step finds its menu row by payload, never by label. The reflex tier answers falling and flinch with no model call.

What the learner must be given. The lab learner reads numbers, not text: the frozen reader turns each option's features into a vector (verb, target, the keys of `o["f"]`, the body's own needs). The chooser interface hands a chooser only a `DecisionRequest` (texts and rule scores). So the learner cannot sit behind the interface as it stands. This is the main design risk and it is decided in slice 2:

- Preferred: the learner sits as a chooser that is also given the typed `Menu` and `SelfState` (they already carry `Option.features` and the felt states). No `lab` code is imported by `src/mind` (that rule in api.py stays). Instead `lab/mindL` supplies an adapter that imports `src/mind`, never the other way.
- Not chosen: widening `DecisionRequest` with numbers. A model chooser must not get numbers it should not see, and the file says so.

The adapter does these things:

1. Reads the menu rows the link made (two-level scope menus on, as E21 declares) and turns each row's verb, target and features into the lab reader's vector.
2. Reads the body's needs from `SelfState` and the voxel state (thirst and hunger from digestion.py), through the same drive function the lab uses.
3. Picks one row. The link runs it as a job.
4. After the job ends, reads the typed events of the body's own steps and the new need. The learning reward is the drop in need (blind reward, as in the lab). The learner updates. No hand-written reward per act.
5. Logs each pick as a typed delta, as the engine rule requires.

The learner is a per-body object, as `PerCharacter` is in the lab. It can be saved and loaded as bytes (`Mind.dump`, `Mind.load`). That is how a childhood is carried in.

Reactive mode costs zero NPC model calls. The learner is a small linear model run on the CPU, with no extra cost from the watch fix. The player's own parse and the reply of an addressed NPC are the only model calls (the latency budget, section 8).

## 5. What is transferred and what is relearned

| Part | Transfers as is | Relearned in the room |
|---|---|---|
| Drive model (convex drive of need, felt depletion) | yes, the same function, same constants | no |
| Value of an act as the drop in need (the reward form, F1) | yes | no |
| Sharper choice when the drive is high (F4) | no longer used: f4_k = 0 | no |
| Learner weights per verb (the mapping from act to need relief) | start from the inn childhood | adjust in the room, using the fixed watch update (intercept only) |
| Weights per (verb, target) | no: targets are different objects | learned fresh |
| Remembered options and places (F2, F3: f3_keep, f3_neg) | no: the inn's places do not exist | learned fresh |
| Memory rules (decay, half-life, p0) | yes | no |
| Concerns and kin care | yes | the carer habit is relearned with the new bodies |

The cut is by cause. A weight whose meaning is "this kind of act drops this kind of need" is general and carries over. A weight tied to a named place or person is local and starts empty.

Three starting conditions are run, so the transfer is measured and not assumed:

- Carried: the mind with the inn childhood weights, then 30 room-days of childhood, then the test.
- Fresh: the same mind with empty weights, the same 30 room-days of childhood, then the test.
- Rules: the rules chooser, no learning.

Transfer is the gap between carried and fresh.

A possible fourth arm, if compute allows: carried with the general weights only (local weights wiped). It says which part carried the gain.

## 6. The pass rule (to be written before the run)

A separate file, `lab/mindL/PASS_RULE_MVP1.txt`, is written and dated before any room run. It is not edited after. It fixes:

- The seeds (15, as in B3, one fixed list), the room length, the childhood length, the confidence level (95 percent bootstrap over seeds, differences paired by seed, the same generator as B2/B3).
- The measures, all read from the engine's own typed events and the body state, not from the mind's belief:
  - M1 deaths by cause (thirst, hunger, illness) and the dead share.
  - M2 waste: water and food used beyond need (depletion and burn as in B3U), and walks per body-day.
  - M3 care: serves to the laid-up body (a drink brought, a portion given), per laid-up body-day. Testable only if laid-up time exceeds a floor written into the rule.
  - M4 reversals: turns back while relief was offered where the body just was.
- Transfer success, written as the owner's bar for the carried arm:
  - T-DEAD: the paired (carried minus rules) dead share has its lower bound at or below 0 (not more deaths than the rules).
  - T-WASTE: the paired (carried minus rules) depletion interval is entirely below 0, or at least not above 0 (the rule states which, before the run, and the bar is not lowered after the result).
  - T-GAIN: the paired (carried minus fresh) interval of time to first correct need-relief (or of waste) is entirely in the good direction. This is the transfer itself. Without it the carried mind is only a mind that works, not one that transferred.
  - T-CARE: the care measure above the floor and above the fresh arm. NOT TESTED if laid-up time is under the floor.
- Verdict YES only if T-DEAD, T-WASTE and T-GAIN all hold. A partial is not a pass. T-CARE is a reading, as (C) was in B3.
- A reading, not a gate: the reflex tier and the job link make zero model calls in reactive mode (counted, section 8).
- What each outcome means, written in advance: for example "T-GAIN failed with T-DEAD met: the learner works in the room but learned nothing it could carry; the weights are local, and the transfer idea is wrong for this learner".
- Constants fixed now: none are tuned on the room. The mind's constants are B3U's.

A check that must pass before the run, not part of the bar: with learning off and the rules chooser, the room gives the same trace as before the chooser seam was added (zero-change golden), and the default switch to scope menus is declared and tested (E21).

## 7. Order of work, in small slices

Each slice is one mechanism, ends with a test, and can stop there.

0. Done: B3U read, port decided (section 2). Still to do: check which existing state can lay a body up (the illness question). Measure one lab seed's peak memory; the room run must fit in the 1,200 MB cap. No code.
1. The room as data: one water, one food, 2-3 bodies, built from existing voxel laws (no new law). Test: needs fall and rise by the laws; a body left alone with no water dies of thirst in the expected time; nothing hand-placed beyond the room and the bodies. Plain rules chooser only.
2. The chooser seam: give a chooser the typed `Menu` and `SelfState` through the link, without widening `DecisionRequest`. Test: the rules chooser through the seam reproduces slice 1's trace bit for bit.
3. The rules baseline: run the rules arm over the seeds, store the results. This is the arm every later one is judged against.
4. The adapter: the lab learner behind the seam, learning off. Test: it picks the same row as the lab learner would on the same numbers; every pick is logged as a typed delta; zero model calls counted.
5. Learning on, in the room, one body, one seed: the reward is the drop in need only. Test: the weight of "drink" for thirst rises; no reward is hand-written.
6. The pass rule file, written and dated. No run yet. Reviewer reads it.
7. The childhoods: carried and fresh, 30 room-days each, per seed and body, saved as bytes. One seed per locked call.
8. The test runs: carried, fresh, rules over the seeds. One seed per locked call (lab.lock, the cap script, nice 19). Resumable.
9. The report: tables against the pass rule, the verdict, and what it changes in the plan. Then, only if YES, the next step is to put the same learner into a second world (the magic row is later, after M2).

### Running beside the engine lane

The engine lane is editing `src/voxel` now (performance-and-seams slices; the per-writer check and slice 4 are in progress). Rule: MVP-1 work that touches only `lab/mindL`, `src/mind` and docs can run now. Anything that needs a settled `src/voxel`, or a golden or a run on it, waits for the engine's commits. Every MVP-1 run records the engine commit it ran on.

| Slice | Beside the engine lane? |
|---|---|
| 0 illness check (reading, no code) | Yes. |
| 1 room as data | Wait for the engine commits. The room is new data, but it is built and tested on `src/voxel`, which is moving. Draft the room spec on paper now. |
| 2 chooser seam | The `src/mind` side can go now. Edits to `src/voxel/mindlink.py` wait, unless the engine lane confirms it does not touch that file. The zero-change golden needs a committed engine. |
| 3 rules baseline | Wait. The arm every later one is judged against must run on a fixed engine commit. |
| 4 adapter (learner behind the seam, learning off) | Yes for the `lab/mindL` and `src/mind` code and its unit tests. The integration test with the link waits for slice 2. |
| 5 learning on, one body | Wait for slice 1. |
| 6 pass rule file | Yes. It is a document. |
| 7 childhoods, 8 test runs | Wait. Fix the engine commit first. If the engine changes behaviour after that (not exact goldens), the baseline and the arms are re-run together, never mixed. |
| 9 report | After 8. |

The engine's slices are exact against its goldens, so most of its changes should not move the room. The commit check in slice 3 settles that, not an assumption.

## 8. Latency budget

- Reactive mode: zero NPC model calls on every tick, including interrupt ticks. The learner is a CPU linear model. The job link and the reflex tier use no model. This is counted in the run, not assumed (a counter of model calls, which must read 0).
- Only the player's parse and the addressed NPC's reply may call a model.
- Featured mode (not in MVP-1): at most one outstanding request per featured body.
- Compute: no GPU (6 GB VRAM is kept for the language model). Memory: about 2 GB is free; one seed at a time unless two fit the cap.

## 9. Risks

1. The seam gap (section 4). The learner needs numbers that the interface hides. If the adapter cannot get them without leaking lab code into src/mind, the port stops at slice 2 and goes back to the reviewer.
2. The illness has no law (section 3). Mitigation: stand-in from existing laws, or drop it and say care is NOT TESTED.
3. Waste in the room is not fixed by the watch fix alone (B-DEP was never formally met in the inn). The pass rule says first which form of T-WASTE applies. The bar is not lowered after the result.
4. Divergence: lab/mindL and src/mind keep drifting (row I8). The adapter is the only place the two meet, and a test holds the lab's option features and the menu's features to the same names.
5. Too few laid-up days, as in B3. The floor in the pass rule says NOT TESTED rather than a false pass.
6. Overfit to the room: one room, one water, one food. A pass shows transfer to one new world, not to all worlds. The report says so.
7. The scope-menu default switch (E21) changes the NPCs' behaviour. It is declared in the commit message and the goldens are re-blessed deliberately.
8. Sample size: three bodies by 15 seeds is few lives, so intervals are wide. The pass rule can add seeds before the run, never after.
9. Compute and memory are tight. The room is light; the risk is the shared lab lock with the magic lab. One seed per locked call.
10. The no-trait-flags principle: the bodies must differ only by dials, history and state. No "careful" flag in the carried mind.

## 10. What this plan does not do

It does not train a model, use a GPU, add a new physical law, or run anything. It does not widen the scope beyond one room. It does not choose the illness; that is the owner's call (section 3).
