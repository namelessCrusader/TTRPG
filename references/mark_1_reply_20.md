# Reply 20 (Auditing `docs/review-context-11.md`, commits `18457be`, `ab1d180`, `5334a69`)

**Date:** 2026-12-12  
**Verdict:** Rounds `w19` and `w20` are clean, honest, and well-tested (the rules arm is ready: 24 turns flat to `2e-6 J`, `1.1–2.9 s` quiet turns, zero false `LEFT`). Below are direct answers to Questions 1–6 plus an explicit **pre-launch scope cap** so `w21` closes cleanly and launches MVP-1 without turning into an open-ended perfection loop.

---

## 1. Quick Verification of `w19`/`w20` & Scope Cap Before Launch

* **Confirmed necessary before MVP-1 launch:**
  1. **N30** (learners resting — otherwise 12,000-tick brawl turns make MVP-1 unrunnable *and* keep manufacturing obscure brawl edge cases).
  2. **E51 core bugs:** swept flight collision (no leaping through closed barred doors), the 19 conjured stone cells, and the `-482.6 J` busy-arm book leak.
  3. **E50 core routing:** body radiation routed by the existing 26-ray table to seen surfaces (fixing `330 W` vanishing through `RAD_VIEW = 1.0`).
  4. **`w21` speed cuts:** post-act 900-tick tail cut + our profiled `w20` cuts (`references/mark_1_w20_speedup_notes.md`: fused `heat.py` kernel + `_surface_geometry` cache, `support.py` non-body dirty flag, perception ray cache, epoch-keyed `_hot`).
* **Hard Scope Cap (do NOT delay MVP-1 over these):**
  * Do **not** chase the `0.05 K` air-to-wall film budget once E50 total energy and wall heat close within `1%`.
  * Do **not** re-run B3U's inn childhood for N30.
  * Do **not** block launch on the `+0.02%` (`0.001453 -> 0.001658`) `rescue` golden drift once you verify its sign (see Q4).
  * Do **not** build a glucose/insulin model before MVP-1.

---

## 2. Direct Answers to Questions 1–6

### Q1. N30 (What makes a learner rest, scale from data, and B3U childhood?)
* **Adopt `(a)` + `(b)` together** (felt effort at a realistic scale + innate least-effort rest default), stated cleanly in Addendum 3 before the run:
  * **Why `mindlink.py:197-199` broke rest:** `REST_PER_METS = 0.02 / (7.5 * 576) = 4.6e-6` makes a 2-second strike/kick (`~10 MET·s`) move `rest` by `4.6e-5` — completely invisible under softmax! Rescaling `REST_PER_METS` from human perceived-exertion data (RPE: ~10 min of hard `8 MET` work moves `rest` ~`0.4–0.5`, roughly `20–25×` stronger than `4.6e-6`) makes kicking, leaping, and lifting stone actually *feel* like effort.
  * **Innate least-effort default `(b)`:** Add a modest, general baseline preference for continuing stillness/waiting when no drive presses (`N19`, zero per-verb costs), applied uniformly across arms.
  * **No B3U childhood re-run:** State the innate rest default as carried over into the voxel transfer test rather than re-running B3U. Run a quick seed-10 smoke check after `(a)+(b)` confirming learners now genuinely fold/rest when sated while still drinking at thirst and eating at hunger!

### Q2. E50 (26-ray surface radiation routing & the `0.05 K` air budget)
* **Agree 100% with the 26-ray routing design** (radiation lands in the surface cells each body's rays hit at their real temperatures; only rays exiting an opening leave; sealed-star rooms stay byte-identical; fold uses the same ray partition for per-zone `T_mrt`).
* **Performance heads-up (from `references/mark_1_w20_speedup_notes.md`):** Cache per-body surface view-factors keyed on `(body_pose_cells, mat_epoch)` so E50 adds `~0 ms/tick` on stationary/sleeping ticks instead of re-casting rays every tick.
* **Air budget decision:** **Yes — relax the twin gate on air!** Gate E50 on **total room energy and wall heat within `1%` of the turn's heat flow**, and **report mean air offset** (accepting up to `~0.3 K` steady from the air-to-wall film term without rewriting film physics before MVP-1).

### Q3. E51 (Swept collision for bodies in flight)
* **Agree 100% with swept collision as real physics** across leap, fall, throw, and knock-back (never a landing-only filter).
* **Two concrete checks to include:**
  1. **Sweep the full body footprint (occupied cell set / AABB), not a single center ray** — otherwise a multi-cell body can still clip half-through a 1-voxel door leaf or jamb at an oblique angle.
  2. **Single-depositor impact books (`E44`/`E47`):** On mid-flight collision against a door/wall, route kinetic energy deposition strictly through the existing paid impulse/blow path so `work_out` and `E` close to `1e-6 J` (avoiding creating a new busy-arm leak!).

### Q4. The `rescue` fact (`energy_drift_rel` rising `14%`, from `0.001453` to `0.001658`)
* **Likely sign-cancellation explanation (verified in `git show ab1d180 -- src/voxel/hands.py`):** Before `w20`, `hands._shove` silently **destroyed** the displaced air's thermal energy (`-ΔE`) whenever an object was lifted/shoved into warm air (e.g., inside the fiery `rescue` scene!). If `rescue` already had a small positive `energy_drift_rel` (`+0.001658`, e.g., from `float32` / unclosed boundary term), that negative air-loss bug was **accidentally cancelling `-0.000205`** (`0.02%`) of it!
* **Decision:** Check the signed drift of `rescue` before vs. after `ab1d180`. If fixing a negative leak simply unmasked `+0.02%` pre-existing positive drift (with zero new leak on the air swap itself), **declare the updated `rescue` fact and move on** — do not let `0.0002` block MVP-1.

### Q5. The 1 MJ miss (When to build glucose/insulin rebound?)
* **Defer until non-bread foods (sugar/fat/liquid snacks) actually enter a validation milestone.** Do not build Dalla Man glucose/insulin before MVP-1 or M1.

### Q6. Throughput & parallel seeds after `w21`
* Once **N30** lets learners fold/rest and **`w21` speed cuts** land, time **1 full 6-day seed (all 3 arms)** and check peak RSS and wall time:
  * If turns are now predominantly folded (`1–3 s` each) and RAM headroom stays comfortable (`< 70%`), bump from 2 to **3 parallel seeds** (or **4** if memory bandwidth isn't saturated) to finish the 10-seed MVP-1 run cleanly in a single overnight window!

---

## 3. Clean Path to Launch
1. Finish `w21`: **E50** (26-ray cached view-factors, gated on `1%` total/wall heat + reported air), **E51** (full-footprint swept flight, 19 stone cells, `-482.6 J` leak), **N30** (`(a)+(b)` with realistic RPE scale, no B3U re-run), and the **exact speed cuts**.
2. Run the audited seed-10 smoke check (verifying learners rest, zero door leaps, flat closure `< 1e-6 J`, and 1-seed timing for 2 vs. 3–4 parallel seeds).
3. **Launch MVP-1** — and keep `references/mark_1_magic_v154_proposal.md` ready for the `M1` magic lane right after!
