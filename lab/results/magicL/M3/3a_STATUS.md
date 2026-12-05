# M-Lab 3a status (2026-12-05): INCOMPLETE, no D12 verdict

Scope set by reviewer reply 14: the G1 decisive subset only (G2, G3 string refinements deferred until slice M5 approaches).

Built (lab/magicL): m3a_chiral.py (Q-tensor energy with exact gradient, minimiser, gradient flow, Lanczos Hessian, Hopf-index and defect tools), m3a_drive.py (drivers for V1-V6, T1, T2, T4, T5, T6, with checkpoints), test_m3a_chiral.py.

Gate results (PASS_RULE_M3A Part A; 3a_V*.json):
- V1 exact gradient: FAIL as recorded (max relative error 5.05e-7 on G2, 1.5e-7 on G1 at Cf 0.8, against 1e-7; other geometries 7e-9 to 2e-8). The builder suspects finite-difference roundoff and switched to a 4th-order stencil; the rerun never ran.
- V2 helix: PASS (pitch 0.9987 q0, energy within 2e-4; handedness reverses).
- V3 Belavin-Polyakov: FAIL as recorded (1.95e-3 against 1e-3 at rho0/h = 16; order 2.0). The sceptic found that V3's bp_energy is a standalone bond formula and does not exercise the box's own elastic term (Box.terms), so the gate as built does not test the box.
- V4 Hopf tool, V6 flow invariants: crashed on a NaN in the linking routine; fixed, not rerun.
- V5 unwinding field: PASS (Cc 2.476 against 2.467, 0.35 percent).
- V7 barrier grid study: not run.
No T-test ran (no c_ret, CR4, f_arr, c_a or f_burst). By the rule a Part A failure stops Part B, so the D12 verdict is UNCLEAR.

Why it stopped: the lab lock was contended (other lab jobs) and the agent's slot ended with its corrected gate batch queued. Sceptic verdict: fail (the report was not written; V1 and V3 failed; V4, V6, V7 and T1-T6 missing).

Open for the owner and reviewer: whether to finish 3a now (rerun the gates, rebuild V3 on the box's own energy, then the G1 T-tests, about 4-6 h) or defer it with slice M5, as reply 14 allows; and whether V3's resolution rule stays at rho0/h = 16 (meeting 1e-3 needs a different stencil or a finer core, which the rule says needs a new dated rule).
