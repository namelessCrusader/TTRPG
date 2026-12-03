# MindL6 B3S report: fixed2 with the two F3 repairs (f3_keep, f3_neg)

Rule: lab/mindL/PASS_RULE_B3S.txt (written 2026-12-02 before any code change or run, not edited). Numbers: tables.txt and tables.json in this folder, from the 15 stored run files per arm. Diagnosis: /home/nisargparikh/.cache/mark1-build/mindL6/B3S/diag.md.
Design as run: adult-only from the stored B3R Z childhoods (the childhood was made with the B3R mind; the repairs act in the adult only). Lethal family inn, body2, 90 nights, 15 seeds (11-25), 105 lives an arm. fixed2, fixed, rules, full are reused from earlier stages. All 15 seeds of Z_fixkeep and Z_fixkeep_k0 and seeds 11-15 of Z_fixkeep_rep finished (drive.log: missing []). The earlier 21-test pass (including the exact fixed2 "unchanged with repairs off" check) is carried from the first draft of this report and was not re-run here.
Note on history: the Cursor session crashed after the runs and tables were produced; this file replaces a short earlier draft. Nothing was re-run; every figure is from tables.txt.

## VERDICT LINES

- Z_fixkeep: NO. Failed B-DEP (depletion minus rules +0.034 [+0.005, +0.064], not entirely below 0). B-DEAD met (+0.029 [-0.029, +0.086], lower bound at or below 0). B-KIN met (ratio 1.73 [1.44, 2.02]; share 0.614 [0.578, 0.649]; testable).
- Z_fixkeep_k0 (reading): NO. Failed B-DEP only (+0.023 [+0.001, +0.042]). B-DEAD met (-0.010 [-0.038, +0.019]). B-KIN met (ratio 1.29 [1.14, 1.45]; share 0.566 [0.538, 0.591]).
- For reference, same bar: fixed2 NO (B-DEP failed, +0.047 [+0.022, +0.073]); fixed NO (B-DEP failed, +0.026 [-0.002, +0.049]). Rules never pass B-DEP against itself by construction; no arm of any stage has passed the bar.

## MEASURED

Deaths (105 lives): rules 0.019 (2), fixed 0.019 (2), fixed2 0.076 (8), Z_fixkeep 0.048 (5, all thirst), Z_fixkeep_k0 0.010 (1), full 0.267. Z_fixkeep deaths: seed 12 Oren n57 and Jon n70; seed 15 Pip n87 and Tom n89; seed 18 Sir Ada n37. Z_fixkeep minus fixed2 on dead share -0.029 [-0.095, +0.038]; minus rules +0.029 [-0.029, +0.086]. Reading (T), 0.01-0.03: Z_fixkeep (0.048) outside; k0 (0.010) inside.
Economy: depletion rules 0.026, fixed 0.051, fixed2 0.073, Z_fixkeep 0.060, k0 0.049. Burn 0.321 and X1 78.0 against rules 0.162 and 47.2 (paired +0.160 and +30.7, both exclude 0); indistinguishable from fixed2 (burn -0.002, X1 +3.6, intervals include 0). Drinks per living night 8.65 against rules 4.82.
Kin: Z_fixkeep share 0.614, ratio 1.73; fixed2 0.605 and 1.66; k0 0.566 and 1.29. k0 minus Z_fixkeep on kin share -0.048 [-0.078, -0.015].
Continuous measures (per living person-night; fixed2 recomputed from its stored files; rules and full carry no recorder fields, so none are given, not guessed):
- S stillness-lock share: fixed 0.0064, fixed2 0.0109 (99 nights), Z_fixkeep 0.0052 (47), k0 0.0038 (36). Lock deaths (last 3 nights all lock nights): fixed2 2 of 8, Z_fixkeep 2 of 5, k0 0 of 1. Z_fixkeep minus fixed2 on S -0.0056 [-0.0105, -0.0010] (15 seeds, excludes 0).
- W walks: fixed 6.86, fixed2 9.89, Z_fixkeep 7.96, k0 7.58. Z_fixkeep minus fixed2 -1.93 [-3.72, -0.34]; minus fixed +1.10 [-0.21, +2.43].
- R reversals: fixed 3.48, fixed2 6.08, Z_fixkeep 4.27, k0 3.80. Z_fixkeep minus fixed2 -1.80 [-3.04, -0.72].
- N near-death: fixed 0.0022, fixed2 0.0041, Z_fixkeep 0.0014, k0 0.0001; all paired differences include 0.

Noise floor (Z_fixkeep_rep minus Z_fixkeep, seeds 11-15, tie-break seed 7001; crude with 5 seeds). Largest absolute per-seed replicate difference: dead share 0.286, depletion 0.132, burn 0.201, W 4.83, S 0.0063. Seeds 12 and 15 flip (the replicate has fewer deaths in both: -0.143 and -0.286 per seed), so a death count in a single seed is largely tie-break luck.
Applying the rule's "above noise" test (per-seed mean difference on seeds 11-15 must exceed the largest replicate difference):
- Z_fixkeep vs fixed2: dead share, depletion, burn, W, S all WITHIN noise (S: -0.0012 against 0.0063; W: -0.03 against 4.83).
- k0 vs Z_fixkeep: dead share, depletion, burn, W within noise. S ABOVE noise (-0.0071 against 0.0063), but only just, on 5 seeds; the 15-seed paired interval for the same S difference is [-0.0050, +0.0021], which includes 0.

## WHAT THE OUTCOME MEANS, PER THE RULE

Two branches of the rule apply, and they point different ways, so both are stated.
1. "B-DEP failed with dead share met: safety bought, economy not; read W and R." B-DEAD is met, but weakly: the interval is wide (5 deaths against 2) and the point estimate is above rules. Economy is not bought: burn and X1 are unchanged from fixed2, and depletion is still above rules (excludes 0). W and R fell against fixed2 (15-seed intervals exclude 0) and sit near fixed, but those drops are within noise on the 5-seed floor. So the walking and reversal excess of fixed2 is possibly partly undone, not shown to be.
2. "Dead share and S not below fixed2 (within noise): F3 was not the lock's cause." By the rule's own noise test this is the applicable reading: dead share and S are within noise against fixed2. Against that stands the 15-seed paired S interval (excludes 0, -0.0056) and the lower walks and reversals; two of five Z_fixkeep deaths are still lock deaths. The honest summary is that the F3 repair moved S, W and R in the helpful direction by a margin the crude floor cannot separate from tie-break luck, and did not remove the lock (2 of 5 deaths still lock deaths).
3. F4 (k0 against k=3): k0 is better on dead share (0.010 against 0.048) and S, but only S passes the noise test, narrowly; dead share, depletion, burn and W are within noise. k0 pays in kin (share 0.566 against 0.614, excludes 0). Rule wording: F4 sharpening may still hurt once F3 is repaired (S only, above noise by a hair); not established for deaths.
4. B-KIN is met in both arms; B-KIN was never the failing part. B-DEP is the one that has failed in every stage since B3.

## MEASURED VERSUS INFERENCE

Measured: everything above.
Inference, not tested here: that the repair acts through the well no longer being forgotten and through retraction of missing people and objects (the run does not log which belief changed); that F4 sharpening couples to the lock (suggested by k0's lower S and one death, and by the B3R seed-20 replay); that single-seed death counts are mostly tie-break luck (supported by the replicate flips of seeds 12 and 15, only 5 seeds). Caveats: the childhood was made with the B3R mind, so this is not the full pipeline; the replicate floor uses five seeds, so with deaths this rare most "within noise" statements mean "cannot tell".

## NEXT QUESTION (the rule names it whatever B3S shows)

diag.md (read-only replay of Sir Ada, seed 20, fixed2, nights 26-29; 298 no-drink decisions) found, and I report as its measurement not mine:
- The in-room score (self._rh) is 93 percent thirst: the world model holds a phantom thirst relief for non-drink acts. For wait the learned slope is -0.108 per unit of felt thirst (mean predicted thirst change of wait/gossip -0.150, where a real non-drink act changes thirst by >= 0). Zeroing the thirst delta takes rh from 0.135 to 0.010.
- Extrapolation of the thirst input beyond the trained range is secondary: it adds about 0.03 (0.104 to 0.138); clamping alone leaves 0.10-0.11 because the slope is already present in range (0.103).
- Cross-need subtraction in F1 (the max over needs) is NOT a cause.
- Suggested origin (diag.md, untested): the delta rule fits a thirst drop (someone else drinking, a ladder step) to whichever verb was taken.
The next stage should therefore target the world model's thirst prediction for acts that never delivered water (for example learning only from the acting body's own thirst delta, or a non-negative floor), with its own rule written before its run. k and every constant stay as written in B3S; nothing was tuned after a run.

Files: /home/nisargparikh/Desktop/Fun Stuff/Mark_1/lab/results/mindL6/B3S/report.md, tables.txt, tables.json.
