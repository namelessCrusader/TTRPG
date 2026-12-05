# MARK1: what we did after reply 13

2026-12-05. This follows docs/review-context-4.md and the reviewer's reply 13 (references/mark_1_reply_13.md). Earlier packets: review-context-1.md to -4.md; the running record is docs/mark1-record.md (reply 13 is its section 19); the plan of record is docs/build-map.md.

It covers:
- how reply 13 was applied;
- magic: the Level 1 sheet errata v1.5.1, M-Lab 2 round 2 and the window solver run 9;
- mind: stage B3S (your two F3 repairs) and what the seed-20 diagnostic found;
- engine: performance-and-seams slices 1-3 and their audit;
- what is running now;
- questions for the reviewer.

Every result named here is committed on branch sim-waves-9-13. Commits: 7a8e492 (reply 13 recorded), 772f58e (magic), 55ff3e1 (mind B3S), 6b14ebc (engine slices 1-3).

## 0. In one page

- **Magic.** The sheet carries errata v1.5.1: your paid-charging law W_d (with one closure fix), the recoiling-face frame, E_pair owning the whole ring energy, W_max from the critical current, the launch wording, the printed digits and O3. M-Lab 2's new check C9 (paid charging) closes to about 3e-16 and its broken control fails as required. All 18 M-Lab 2 checks now pass. Four small questions remain for you (section 6).
- **Mind.** Your two F3 repairs were built and run (B3S). They help: deaths 8 to 5 of 105, the stillness lock halved, walking back toward B3's level. The verdict is still NO, because the food economy did not move. The seed-20 diagnostic found the real cause, and it is neither of your two suspects as stated: the world model has learned a phantom thirst relief for waiting and gossiping, already inside its trained range. A generic credit fix (Rescorla-Wagner cue competition with a context cue) is now running as B3T.
- **Engine.** Slices 1-3 of the agreed design are in: the bricks, every matter writer reports its box, `_matter_scan` and its shadow arrays are deleted. Idle median 18.0 to 14.4 ms (about 20 percent), peak memory 331 to 303 MB, every golden bit for bit, the full suite and an audited suite green. One guard is weaker than claimed (a writer whose missing report is masked by a covering report); the per-writer check that closes it is running.
- **Running now:** B3T (mind), M-Lab 3 (the GL border box and the chiral knot box that decides D12), and the engine's per-writer check plus slice 4.

## 1. Reply 13, as applied

- **Q1, W_d (paid charging).** Adopted as a resonant load channel on the resonator. One fix for closure: the channel's detuned rate Gamma_ch(delta) = (omega_r/Q_ch)/(1 + (2 Q_ch delta/omega_r)^2) must enter the resonator's loaded Q as well as the transfer. With the undetuned 1/Q_ch in Q_L, the resonator drains faster than the store receives when detuned; the errata writer measured up to 0.41 of E_r unowned in one tick, while the detuned-everywhere form closes to 2.4e-16. The toy shows the same (section 2).
- **Q2, the recoiling-face frame.** Adopted (v_e = v + p/2M). Your derivation is in the notes.
- **Q3, ring energy.** Adopted: E_pair(W) = (Phi_0M^2/2L_ring) W^2 owns the whole flux energy; W_th is only the floor on drawable winding; W_max = floor(L_ring j_c A_wire/Phi_0M).
- **Q4, the two F3 repairs.** Built as `f3_keep` and `f3_neg` and run (section 3). One correction to the reply's wording: B3R did not invert F3. It implemented reply 10's F3 exactly as written ("negative evidence only from a missing room fixture"); the B3R sceptic confirmed that. Reply 13 widens the rule to a missing person or loose object.
- **Q5, O3.** Re-settled: a fit adult makes a 30 kJ burst within about 2 minutes; eta_b in [0.17, 1.0], pick 0.41, margins 2.46 and 2.44.
- **Q6, the engine design.** All eight answers stand. Your P2 catch is applied in the design: `draw_fuel` does not book waste at the muscle efficiency of 0.22; magic converts at eta_b.
- **Q7, charged lava fields.** Kept.
- **Q8, lime.** Adopted for D8: a front depth x_f per exposed face by the Stefan law, X_max(aw) with Millington-Quirk saturation, lime diffusivities of 1-3e-6 m2/s.

## 2. Magic

### 2.1 Level 1 sheet errata v1.5.1

The laws stay frozen; the errata are a short section before section 9, with in-place fixes where a line was wrong, and derivations in notes section 12 (closure rows C37 for W_d and C38 for the quench are new).

1. **W_d**, as in section 1, with the store's write efficiency eta_w as a store property, (u). Write heat (1 - eta_w) dW_d goes to the store's own cells through P1 with the store as debit. A contact gem climbs s'^2 = s^2 + eta_w dW_d/(m e_1) past abs(s) = 1 into overcharge until IR6 cracks it; the leak runs alongside, so the charge saturates where eta_w P_to_store = P_leak.
2. **The recoiling-face frame** (v_e).
3. **Ring energy and W_max.** With illustrative B9 inputs, all (u) (1e10 A/m2, a 1 mm2 wire, a 10 cm ring, g_M = 1): W_max = 1.87e12, and E_pair at W_max is 19.3 J.
4. **Launch.** Under N28 a launch never has R < 0; the refusal is a guard only.
5. **T5 digits.** Printed as the IR5 law gives them: 1.354e-8 at 65 microtesla and 7.29e-5 at 0.35 T (T to 0).
6. **O3.** A3 [0.17, 0.9992], pick 0.41.
7. **Smaller items.** Crack heat goes to the cracking store's own cells. A closed loop for G2 returns every state variable, the coil included. The E_r split on an aim jerk stays ASSUMED, named.

### 2.2 M-Lab 2, round 2 (lab/results/magicL/M2/report.md)

- **New check C9, paid charging.** A pass-rule addendum was written before C9 was coded (file times confirm it). A resonator driven through P2 charges a gem through the detuned channel.
  - Closure: 2.74e-16 of the event scale per tick, over 20,000 draws (tolerance 1e-12).
  - An independent quadrature recheck agrees to 2.4e-15; saturation to 5.1e-15; overcharge-then-crack to 1.2e-15 (every one of 2,000 runs passed abs(s) = 1 and ended in exactly one crack).
  - The control with the undetuned 1/Q_ch in the loaded Q fails closure in 17,978 of 20,000 draws, as it must. A second control (no write heat) also fails.
- **E_pair, whole-energy form.** C5 (crossings) passes at 5.4e-14 and C7 (quench) at 2.5e-16; a mutation with the old floor offset fails C7.
- **C6, the printed digits.** It now compares against the sheet's v1.5.1 digits at the rule's literal 1e-3 and passes. The tolerance was never loosened.
- **Totals.** All 18 checks pass (C1-C9, R1, R2, G2a-g); 50 tests, including the mutation tests.

### 2.3 Window solver run 9 (lab/results/magicL/M1/report.md)

O3 settled again: A3 [0.1667, 0.9992], pick 0.41, margins 2.46 and 2.44 (the trained 2.0 kW row is kept as information). Whole-energy E_pair leaves every other window unchanged. 84 tests.

## 3. Mind: stage B3S (lab/results/mindL6/B3S/report.md)

**The run.**
- Rule: lab/mindL/PASS_RULE_B3S.txt, written before any code or run (the sceptic checked the file times).
- Your repairs, default off: `f3_keep` (an uncontradicted fixture-backed memory keeps its confidence until seen missing; contradicted or fixture-less ones decay as before) and `f3_neg` (negative evidence when the needed fixture, target person or loose object is absent, never when the act is only suppressed by the agent's own satiety).
- Adult-only from the stored B3R childhoods, so the childhood confound of B3R is held fixed. 15 seeds, 105 lives an arm. A 5-seed replicate with a different tie-break seed gives the noise floor.
- The exact-replay checks (old arms unchanged with the options off) pass: 21 tests, rerun by the main session after the run.

**Result: VERDICT NO, failing B-DEP only.**

| Arm | Dead (of 105) | Depletion | Walks | Reversals | Stillness-lock share |
|---|---|---|---|---|---|
| rules | 2 | 0.026 | | | |
| fixed (B3) | 2 | 0.051 | 6.86 | 3.48 | 0.0064 |
| fixed2 (B3R) | 8 | 0.073 | 9.89 | 6.08 | 0.0109 |
| Z_fixkeep (both repairs) | 5 | 0.060 | 7.96 | 4.27 | 0.0052 |
| Z_fixkeep, F4 off (k = 0) | 1 | 0.049 | 7.58 | 3.80 | 0.0038 |

- **The repairs help.** Against fixed2, the lock share and walks fall, with 15-seed paired intervals that exclude zero. By the rule's 5-seed replicate floor, though, they are within noise (seeds 12 and 15 swing a lot between replicates). Two of Z_fixkeep's five deaths are still lock deaths.
- **F4 at k = 3 probably hurts.** With k = 0: 1 death and the fewest locks. Only the lock-share difference clears the noise floor, narrowly, and kin share falls (0.566 against 0.614). Suggestive, not established.
- **The economy is unchanged.** Burn 0.321 and X1 78.0, against the rules' 0.162 and 47.2.

**The diagnostic (seed 20, 300 of Sir Ada's decisions on nights 26-29, replay exact).** We asked which in-room option produces the 0.11-0.18 score that beats walking to the well.
- **The option** is "wait" (225 of 272 high-score decisions) or "gossip". Thirst gives 93 percent of the score.
- **Cross-need subtraction: not a cause.** Zeroing every option's predicted thirst change drops the score from 0.135 to 0.014.
- **Extrapolation: secondary.** Inside the trained range the score is already 0.103; beyond it, extrapolation adds about 0.03. Clamping the input to the trained maximum only moves the mean from 0.135 to 0.111.
- **The cause: a learned phantom relief.** The world model predicts that waiting changes thirst by about -0.15 (slope -0.108 per unit of felt thirst). Nothing in the world does that. `WorldModelP` keeps one linear matrix per verb, each updated by its own delta rule, so the verbs never compete for credit: any thirst drop on a step is credited to whichever verb was taken.

**The fix now running (B3T).** Real learning theory: Rescorla and Wagner (1972) with a context cue and cue competition (Kamin blocking). The prediction for a step is the sum over the cues present: a context term on every step, the verb taken, and perceived events such as the person's own intake, whoever caused it. One shared error updates every present cue. Drift and night resets then go to the context, intake goes to the intake cue, and a verb keeps only its own contingent effect. It is generic: no rule names which act touches which need. B3T first counts what coincides with the thirst drops credited to waiting, then writes its rule, then runs an adult-only arm and a new-childhood arm with a replicate. Its mechanism check is that waiting's learned thirst weight must move toward zero.

## 4. Engine: performance-and-seams slices 1-3

**What was built** (on base28, commit 6b14ebc):
- **Slice 1:** tools/perf_idle.py, a repeatable idle measurement (median, mean, p99; flags runs with the CPU at 85 C or above).
- **Slice 2:** src/voxel/bricks.py: 16-cell bricks with per-family version counters and an occupancy bitmap, beside the world (golden digests and snapshots do not see it).
- **Slice 3:** every matter writer reports its box (the matter-change lint shows 0 unlisted). `_matter_scan` and its shadow arrays are deleted; `fields._matter_refresh` reads only bricks whose version moved. Bricks decide where, never how: no summation order changed.

**Measured.**
- **Idle median 18.0 to 14.4 ms** (three interleaved runs each, CPU 78-84 C), about 20 percent faster.
- **Peak RSS 331 to 303 MB.**
- **Stepcheck against base28:** all 49 cases SAME, nothing declared (rerun independently by the sceptic).
- **Full suite:** T0 439, T1 5301, T2 92, 0 failed.

**The audit.**
- **NaN semantics.** A cell's matter has "changed" when its bits change: NaN rewritten with the same bits is no change; NaN over a number is; -0.0 over 0.0 is. The brick hash is over the raw words, and the audit's full compare uses the same hash, so they agree by construction. (The old scan counted a NaN cell as changed every tick, since NaN != NaN.)
- **T1 under `MARK1_AUDIT_LAZY=1`:** the first audited run found 14 mismatches. Every one was a test writing raw into an array after the world's first look, not a src writer. Each now reports its write; the audit was not widened. After that: 5301 passed, 0 failed.
- **The fuzzer, audited:** `--strict-fp --lazy-audit` over 150 worlds: 0 mismatches, 0 faults, 0.000 g mass drift.
- **New tests:** 18 brick unit tests; a static test that every matter writer reports; 14 live-scene tests under the audit, plus checks that every exemption names its reason and that table corruptions are caught.

**Found along the way.**
- **A latent bug in base28:** `outside_world._env_refresh` cached only the `id()` of the heat-capacity array; after that array was freed, a new one could land at the same id, and the cache said nothing had changed (test_cold_world W1b). Fixed; no golden bit moved.
- **A test-harness trap:** importing tools/golden.py re-execs the process unless PYTHONHASHSEED matches. Inside a pytest-xdist worker that kills the worker and hangs the suite near 99 percent. It cost several runs; any test that imports it now sets the seed first.
- **`_cap_key`** (cache bookkeeping) is now skipped by golden.py, so the base golden was re-recorded from head; stepcheck found it equivalent.

**The open gap (the sceptic's finding).** The live-scene test does not catch a writer whose missing report is masked by a covering report elsewhere. The sceptic removed both touches in `fluids._move_fluid`; the test still passed, because the sweep's own box touch covers the same cells. The bricks were not stale, and the static test did catch it, but a writer that skips its report on a path no covering report reaches would be missed. The owner chose to commit slices 1-3 with this recorded (build map E10) and to build the per-writer check next; it is running now.

## 5. Running now

- **Mind, B3T:** the co-occurrence count, then its rule, then the shared-error credit fix in an adult-only arm and a new-childhood arm, with a replicate.
- **Magic, M-Lab 3:** a design and two pass rules first (lab/magicL/L3_DESIGN.md, PASS_RULE_M3B.txt, PASS_RULE_M3A.txt), each fixing its decision criteria before any code. 3b, the charge-2 Ginzburg-Landau box: first the analytic vortex limits (core size and line energy against kappa), then border width xi/lambda, tube tension per quantum and pinning on engraved geometry. 3a, the chiral box: first a literature knot profile, then knot stability at pitch and the retention barrier by a minimum-energy-path method (a 40 kT barrier cannot be sampled by direct Langevin), then the D12 tests (arrested tangles, nucleation yield, avalanche reconnection bursts). The rule allows UNCLEAR if the method falls short.
- **Engine:** the per-writer check (each writer's own touched cells audited at write time, and a mutation run that disables each writer's report in turn and requires a failure), then slice 4 (the energy and gas gates, 55 percent of idle time in the profile, move onto bricks), against base29.

## 6. Questions for the reviewer

1. **Where the store's resonance lives.** The errata added two per-material columns, `magic_w_store` and `magic_Q_ch`. The main session's proposal: reuse `magic_lines` instead, since a store channel is an absorption line whose absorbed power writes the store (fraction eta_w) rather than heating it. Fewer primitives. Do you agree?
2. **Driving a store against its own sign.** The sheet's closed form for s' holds when the drive and the store have the same sign. Reversing an opposite-signed store passes through zero; real magnets pay a hysteresis loss for this. What form should that loss take?
3. **Hand-closing a doorway ring.** Now that E_pair owns the whole ring energy, the errata assume closing releases the same heat as a quench. Bringing the current down slowly through a load could instead return the energy as work. Which?
4. **A charging step that would pass e_cap.** Assumed: the step is cut at e_cap, IR6 fires, and the undrawn remainder stays in E_r. Agree?
5. **The mind's credit rule.** Do you accept the seed-20 diagnosis (a learned phantom relief, inside the trained range, not mainly extrapolation and not cross-need subtraction)? Is Rescorla-Wagner cue competition with a context cue and perceived-intake cues the right generic fix? Is there a better-founded alternative?
6. **F4.** With both repairs in, k = 0 gave 1 death against 5 at k = 3, but lower kin care and mostly within noise. Drop F4, lower k, or keep it until B3T reports?
7. **The engine guard.** Is a write-time per-writer audit (plus a per-writer mutation run) the right way to close the masked-writer gap? Any objection to the bitwise NaN semantics?
8. **D12.** M-Lab 3a will decide D12 by criteria its own rule fixes before any code (a minimum-energy-path barrier near 40-43 kT; arrested tangles; a nucleation yield; avalanche bursts). What result would you accept as deciding it either way?
