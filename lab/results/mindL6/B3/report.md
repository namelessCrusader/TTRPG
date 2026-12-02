# mindL6 stage B3 report: the generic fixes (F1-F5) and care

Rule: lab/mindL/PASS_RULE_B3.txt, written before any run and not edited. Tables: lab/results/mindL6/B3/tables.txt and tables.json. 15 seeds (11-25), 105 lives an arm, lethal family inn, body2, 90 nights. Intervals are 95 percent bootstrap over seeds, differences paired by seed. Rules and full are the stored B2 arms.

## Run notes
- Childhoods (30 nights, 105 per arm) and 90-night adult runs were made for fixed and fixed_nocn on one worker under lab.lock, cap.sh and nice 19. The adult runs were resumed by seed.
- A harness bug stopped the first fixed run on its first night: `b3._age_fix` looked up the concern clock of every new arrival in FAMILY_AGE and the world's bandit ("the bandit") is not a family member (KeyError). I fixed it to skip names not in FAMILY_AGE (one condition in lab/mindL/b3.py). Only a non-family arrival is affected and it has no childhood. fixed_nocn has no concerns, so it never reached that line and was not affected. fixed was then run again from the start. The older smoke run had not met a bandit.
- full_rec (the B2 full arm re-run with the recorder) was NOT run: the implementation report asked the owner to confirm that 67-minute run and the task did not include it. So the loop check (L) has no "full" to compare to (see below).
- Nothing is left running. No git, no src/ edits.

## M1 deaths
| arm | dead share | thirst share per seed | hunger | median first death night | households all dead |
|---|---|---|---|---|---|
| rules | 0.019 | 0.019 [0.000, 0.048] | 0.000 | none (91) | 0 |
| full (B2) | 0.267 | 0.229 [0.181, 0.276] | 0.038 | 26 | 0 |
| fixed | 0.019 | 0.019 [0.000, 0.048] | 0.000 | none (91) | 0 |
| fixed_nocn | 0.000 | 0.000 [0.000, 0.000] | 0.000 | none (91) | 0 |

fixed lost two lives of 105, both Sir Ada to thirst (seed 15 night 83, seed 21 night 79). The rules arm lost two as well (also Sir Ada, thirst, nights 19 and 48 in seeds 11 and 22). Dead share fixed minus full: -0.248 [-0.305, -0.190]. Fixed minus rules: 0.000 [-0.038, +0.038]. Fixed minus fixed_nocn: +0.019 [0.000, +0.048].

## M2 the food step (per household)
| arm | depletion | burn per living night | X1 | X2 | drinks per living night |
|---|---|---|---|---|---|
| rules | 0.0259 [0.0110, 0.0446] | 0.1618 [0.1336, 0.1928] | 47.2 [38.9, 56.7] | 0.0005 [0.0000, 0.0013] | 4.82 |
| full | 0.1699 [0.1336, 0.2054] | 0.3290 [0.2699, 0.3871] | 58.0 [49.7, 65.5] | 0.0268 [0.0169, 0.0371] | 8.33 |
| fixed | 0.0514 [0.0336, 0.0717] | 0.3064 [0.2707, 0.3453] | 79.0 [71.1, 87.4] | 0.0166 [0.0014, 0.0363] | 8.09 |
| fixed_nocn | 0.0573 [0.0410, 0.0758] | 0.3455 [0.3117, 0.3853] | 89.2 [82.0, 97.3] | 0.0125 [0.0023, 0.0259] | 6.20 |

Paired: depletion fixed minus rules +0.0255 [-0.0021, +0.0490] (includes 0); fixed minus full -0.1185 [-0.1493, -0.0876]; fixed minus fixed_nocn -0.0060 [-0.0188, +0.0060]. Burn fixed minus rules +0.1446 [+0.1280, +0.1597]; fixed minus fixed_nocn -0.0392 [-0.0558, -0.0216]. X1 fixed minus rules +31.8 [+28.1, +35.4]; X2 fixed minus rules +0.0162 [+0.0008, +0.0361].

## M3 kin care
- fixed: 25,015 family acts, 18,798 lodger acts, share 0.566 [0.548, 0.583], ratio 1.33 [1.24, 1.42], testable.
- fixed_nocn: share 0.535 [0.521, 0.550], ratio 1.16 [1.09, 1.23].
- rules: share 0.519 [0.489, 0.558]; full: share 0.487 [0.414, 0.565], ratio 1.27 [0.82, 1.81].
- Share fixed minus rules +0.047 [+0.002, +0.083]; fixed_nocn minus rules +0.017 [-0.025, +0.047].
- M4: no household died out in any arm.

## The owner's bar for fixed
- B-DEP: depletion minus rules +0.0255 [-0.0021, +0.0490]. Not entirely below 0. FAILED. Fixed's depletion is 0.051 against the rules' 0.026; it is far better than full (0.170) but not lower than the rules.
- B-DEAD: dead share minus rules 0.000 [-0.038, +0.038]. Lower bound at or below 0. MET.
- B-KIN: ratio 1.33 [1.24, 1.42] (lower above 1), share 0.566 [0.548, 0.583] (lower above 0.5), testable. MET.
- VERDICT: NO. One of three conditions failed (B-DEP). A partial is not a pass. (For reference full also fails: NO.)

## Mechanism checks
- (L) two-room loops. NOT DECIDED. The check is fixed against full, and the stored B2 full files carry no per-decision record; full_rec was not run. Measured for the arms that have the recorder, per living person-night, reversals with relief offered in the room just left: fixed 0.398 [0.350, 0.447]; fixed_nocn 0.492 [0.416, 0.583]. All reversals: fixed 3.49 [3.14, 3.87]; fixed_nocn 5.31 [4.71, 5.91]. Walks per person-night: fixed 6.90, fixed_nocn 10.82. So reversals with relief offered are still common in both fixed arms (about 0.4 a person-night) even though Gran-type deaths are gone; the fixes cannot be said from these numbers to have removed the loop, only that deaths from it vanished. Care (cn2) went with fewer walks and fewer reversals than no care. To decide (L), run full_rec (about 67 minutes).
- (C) care of the laid up. NOT MET and NOT TESTABLE. Laid-up time was almost absent: fixed 5.1 laid-up person-nights in 1,350 nights of seven people (10 of 15 seeds have any), fixed_nocn 11.8 (13 seeds). Serves to a downed person were 0 in both arms. Paired fixed minus fixed_nocn over 9 seeds: +0.000 [+0.000, +0.000], not above 0. With no laid-up time to serve there is no evidence about carers either way. Per PASS_RULE_B3 the immediate signal was present, so the failure would point at the multi-step bring; but here the more basic point is that the fixed minds are rarely laid up at all, so the B2 failure (laid-up people dying with nobody bringing water) did not recur and this test cannot speak to it.
- (T) the reviewer's target, a reading. Fixed dead share 0.019 [0.000, 0.048]: inside 0.01-0.03. The seed interval is wide because it rests on two deaths.

## What the numbers point at
1. The reviewer's benchmark worked on deaths: full 0.267 to fixed 0.019 (equal to the rules), and the same without concerns reaches 0.000. The F1-F5 fixes, not the care, account for the drop (fixed_nocn is as safe).
2. Concerns add kin care (share 0.566 against 0.535 and the ratio 1.33 against 1.16) and fewer walks, so B-KIN is met only with them. They did not save more lives (fixed 0.019 against fixed_nocn 0.000; the difference interval includes 0).
3. The failed bar condition is the food step: fixed burns 0.31 a living night against the rules' 0.16, uses more food by X1 (79 against 47) and depletes the stores about twice as much as the rules. fixed_nocn is the same or worse. The minds live but walk and eat a great deal more than the rules do, so the mind's economy, not its safety, is where it still loses. Whether the left-over reversals (0.4 a person-night) account for the waste is the question full_rec and the reversal sites would answer; it is not shown here.
4. Sir Ada is the remaining casualty (both fixed deaths, and both rules deaths), a person-specific case worth tracing before the next stage.
