# MINDL6 B3R report: the B3 mind with the three named bugs corrected

Rule: lab/mindL/PASS_RULE_B3R.txt, written 2026-12-02 before any code change or run, never edited after. Tables: lab/results/mindL6/B3R/tables.txt and tables.json (from `python -m lab.mindL.b3r analyze`). 15 seeds (11-25), 105 lives an arm, the lethal family inn, body2, 90 nights. Arms: rules and full reused from B2, fixed reused from B3, fixed2 new (corrected F2, F3, F4 with k = 3, and a new 30-night childhood made by the same mind). fixed2_nocn was not run. Intervals are 95 percent seed bootstrap (numpy default_rng(2026), 2,000 draws), differences paired by seed.

Written by the main session from the diagnosis agent's text (the harness did not let the subagent write this file); the numbers are the agent's, from the stored run files and tables.txt, and a sceptic checks this file.

VERDICT: NO. B-DEP failed: depletion is 0.073, against fixed 0.051 and rules 0.026 (paired fixed2 minus rules +0.047 [+0.022, +0.073]). B-DEAD is met only at its edge, +0.057 [+0.000, +0.114]. B-KIN is met, with ratio 1.66 [1.30, 2.16] and share 0.605 [0.570, 0.645].

Under the rule's outcome section this is the branch "B-DEP failed and depletion not lower than B3's". The three corrected bugs are not shown to be the cause of the waste (the rule: the diagnosis is not supported for depletion; the new childhood is a confound, below). Depletion rose by +0.022 [+0.007, +0.036] against fixed, burn did not move (+0.017 [-0.009, +0.046]), and X1 fell slightly (-4.6 [-8.4, -0.5]).

Tables, the owner's bar and the reading of (C) and (T) are as in `tables.txt`. Two readings need a note:
- **(L) not met.** Reversals with relief offered rose from 0.398 to 0.563 per person-night, and the paired difference is +0.165 [+0.038, +0.315].
- **(C) not tested.** `fixed2_nocn` was not run.

## DIAGNOSIS

**Summary.**
1. Deaths and walking are two different failures. The 7 thirst deaths were people standing still: 0 or 1 walks and 0 drinks in their last 3 or more nights, with the reserve falling about 0.2 a night (measured as walk and drink counts; what they did instead is known only for seed 20). The hunger death (seed 18) had zero walks in its last nights; zero drinks is irrelevant to it.
2. The likely driver of deaths is F4, as an inference. In the seed 20 replay (Sir Ada, night 30), tau_eff was 0.02 to 0.034 and she picked `sit down` 60 or more times a night, with probability 0.5 to 0.99. `walk to the yard`, where the well is, had probability 0.0006 to 0.003.
3. The likely drivers of the extra walking and reversals are F3 then F2, amplified by F4, also an inference. F3 now keeps confidence in options missing for non-fixture reasons, and F2 values remembered places at today's need. Both raise the pull to remembered places, which fits two-room ping-pong. The new childhood is a confound that has not been excluded.

**Measured, walking and drinking (stored files, fixed vs fixed2).**
- **Walks and reversals.** Walks per living person-night went from 6.90 to 10.08 (6.86 to 9.88 when walks on a person's death night are left out; sceptic recomputation). Reversals per walk went from 0.51 to 0.62. Drinks per living night barely moved, 8.09 to 8.54.
- **Concentration.** The excess is concentrated in a few households: total walks 65,026 vs 93,265. Seeds 18 and 21 are 53% of the excess, and seeds 14, 16, 18, 19, 21 and 23 together are 89%. In seeds 18 and 21 fixed2 had 12 to 13 reversals per person-night, against 2.3 and 4.3 for fixed. Seeds 11, 17 and 25 walk less in fixed2.
- **Front-loading.** The excess is front-loaded. Walks per person-night by 30-night block were 8.11, 6.36, 6.10 for fixed and 12.16, 9.84, 7.54 for fixed2.
- **Who walks.** Every person walks more. Pip went from 8.95 to 14.81 and Oren from 6.82 to 12.92.
- **Near-death.** Alive person-nights with min reserve below 0.1 went from 5 to 14.
- **Stillness lock.** Nights with min below 0.5 and zero drinks and zero walks went from 58 of 157 to 92 of 175. The lock already existed in fixed and is 1.6 times more frequent now.
- **Drinking tails.** Drinking is heavy-tailed. Some people drink 30 to 70 times a night at reserve near 1.0, while a housemate in the same household dies with no water.

**The 8 deaths (measured unless marked).** All eight ended with zero drinks and almost no walks in the last nights. "What they did instead" is known only for seed 20, which I replayed. For the other seven the stored files do not record the choice, so stillness is an inference.

| seed | who | night | cause | before death |
|---|---|---|---|---|
| 12 | Jon | 88 | thirst | min 0.47, 0.25, 0.02, 0.02 over nights 81-84, a brief recovery to 0.58 on night 85, then 0.42, 0.20, 0.00. 1 drink (night 84), no walks. Pip drank 46-71 a night in the same household. |
| 13 | Oren | 72 | thirst | min 0.74, 0.53, 0.85, 0.83, 0.66, 0.43, 0.21, 0.00. 1 drink each on nights 64, 66 and 68, then 0 drinks from night 69 (corrected by the sceptic). One walk each on nights 70 and 71, neither reached water. |
| 18 | Sir Ada | 47 | hunger | min falling about 0.02 a night from 0.16 on night 40. 0 drinks and 0 walks on nights 40-46. This was the worst reversal household, 18.9 walks and 13.2 reversals per person-night, and it had the lowest household drinks (2-4.7 a night). |
| 19 | Sir Ada | 76 | thirst | Night 70: 17 walks, 11 reversals, 4 drinks. Then still for nights 73-76, 0 drinks, reserve 0.67, 0.45, 0.22, 0.00. Her life average is 15.8 walks a night, the highest of the eight. |
| 20 | Sir Ada | 30 | thirst | Replayed (details below). min 0.90, 0.67, 0.45, 0.22, 0.00 over nights 26-30, 0 drinks on nights 27-30. |
| 24 | Jon | 80 | thirst | min 0.71, 0.48, 0.26, 0.03, 0.00 over nights 76-80. 0 drinks on nights 75-80, 1 walk (night 79). |
| 25 | Oren | 72 | thirst | Drank 45, 56, 9 on nights 64-66, then 0 drinks and no walks. Household mean drinks fell from 15.4 to 1.7. |
| 25 | Jon | 73 | thirst | Drank 30, 17, 19, 25 on nights 66-69 at reserve 1.00, then 0 drinks and no walks for 4 nights. Tom nearly died too (min 0.25). |

Sir Ada accounts for 3 of the 8 (seeds 18, 19, 20), Jon for 3 and Oren for 2. Her two B3 deaths were in seeds 15 and 21, which both survive in fixed2, so the casualty list moved rather than shrank.

**Replay, seed 20, 31 nights.** I ran a read-only logging hook on the stored fixed2 run. It reproduced the stored reserves and the death exactly. From night 26 her thirst reads 1.0, and she picks `sit down` 30, 60, 66, 62 and 63 times on nights 26 to 30 (of 83, 73, 72, 72, 66 picks). She remembers `drink the well` in the yard with confidence 0.48, decaying 0.48 (night 27), 0.35 (28), 0.27 (29), 0.20 (30) because she never goes there. The expected relief of the yard is 0.126 against 0.109 for the best act in her room. After the F1 marginal credit the destination term is 0.006 to 0.009, then 0.0. The `actor` term is +0.175 for sitting against -0.036 for walking to the yard. A gap of about 0.15 at tau_eff 0.034 is decisive.

**Confound (measured fact about the design).** fixed2 differs from fixed in two ways at once: the three corrections in the adult mind, and a new childhood (tag Z) made by the corrected mind. The data on hand cannot separate them.

**Not read.** I did not log why `sit down` scores as high as it does, and I replayed only seed 20.

## Proposed ablation

All arms are adult-only, from the stored Z childhoods (105 files, no new childhood), so the childhood confound is held fixed. Each adult seed took about 342 s. One process at a time under `lab.lock`, `cap.sh`, nice 19. Each arm needs its own rule written before its run, and k stays 3 for fixed2.

- **Stage 1 (no code change), about 2.9 h:** 30 runs over seeds 11-25.
  - **`Z_k0`:** `f4_k = 0` in the adult flags, which equals B3's F4 with corrected F2 and F3.
  - **`Z_bugs`:** `b3_bugs = True` in the adult, with the Z childhoods.
  - **Reading `Z_k0`:** if deaths drop to about 2 of 105 and the stillness-lock count falls to fixed's range while walks stay near 10, F4 drives deaths and not walking.
  - **Reading `Z_bugs`:** if walks are about 6.9, the adult corrections drive the walking. If they are about 10, the childhood does.
- **Stage 2, about 2.1 h, only if Stage 1 points at the adult corrections:** 22 runs. It needs a code change by you: split `b3_bugs` in `lab/mindL/mind.py` into per-fix switches. Then run one-bug-restored arms (`Z_bugF3`, `Z_bugF2`) on 11 seeds: 12, 13, 14, 16, 18, 19, 20, 21, 23, 24, 25. Whichever arm brings walks back toward 6.9 names the driver.
- **Quickest first read:** `Z_k0` on seeds 18, 19, 20, 21, 25, about 29 minutes. It shows whether the deaths and the seed 18 and 21 loops react to F4 alone, but it cannot settle the childhood confound.

Files are in /home/nisargparikh/.cache/mark1-build/mindL6/B3R/diag/ (`an.py`, `deaths.py`, `more.py`, `replay.py`). Nothing under `lab/mindL` was edited and no git was run.

## Main-session note (inference, to test)

In the seed 20 replay Sir Ada's confidence in `drink the well` fell 0.66, 0.48, 0.35, 0.27, 0.20 over nights 26-30 (sceptic replay) because she stopped going to the yard. F3's decay (toward p0 = 0.05, half-life 2 nights, unchanged from B3) applies to every remembered option, including options backed by a fixture that never moves. Real memory of a fixed landmark does not fade in two nights. A falling confidence lowers the remembered relief of the yard, F1's marginal credit then leaves almost nothing for the walk (0.006-0.009, then 0), the `actor` term favours sitting (+0.175 against -0.036), and F4's sharper tau at high thirst makes that near-tie decisive. So the stillness lock may need two causes together: decay of fixture-backed memories (F3 as specified in B3, not one of the three corrections) and F4's sharpening. A third arm would test it: Z_fixkeep, the fixed2 adult with no decay for options whose fixture is known (negative evidence only when the fixture is seen missing), from the stored Z childhoods.

Caveats from the sceptic (2026-12-02): (1) the decay hypothesis does not explain why the best in-room act scores 0.11-0.18 and rises for a person at thirst 1.0 in a room with no water (the `actor` term or the world model; not yet examined), so decay is plausible, not established; (2) with 2-8 deaths an arm, death counts cannot separate arms: read the ablation on continuous measures (stillness-lock nights, walks, near-death nights) and add a replicate of the same seeds with a different tie-break seed as a noise floor; (3) the Z childhoods were made under k = 3, so every Stage 1 arm shares the childhood effect of F4; (4) Z_fixkeep needs a small code change (the fixture is already stored per entry, ent[4]).
