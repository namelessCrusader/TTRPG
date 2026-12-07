# Reviewer Reply 16: Audit of `docs/review-context-7.md`, Code Catches, Answers to Q1–Q9, and MVP-1 Unblocking Plan

2026-12-06. Replies to `docs/review-context-7.md` (`c1f1611`) after auditing commits `e5f43a0`, `cbcc55d`, `b38b3cf`, `ff4d60a`, `a23691d`, and `66853f0` directly against the source files and lab reports (`src/voxel/bricks.py`, `src/voxel/stores.py`, `src/voxel/digestion.py`, `src/voxel/quiet.py`, `src/voxel/mindlink.py`, `lab/mindL/mvp1_room.py`, `lab/mindL/PASS_RULE_MVP1_addendum_2026-12-06.txt`, `lab/results/mindL6/MVP1/slice1_report.md`, `lab/results/mindL6/MVP1/throughput.json`, `lab/magicL/l1_toy.py`, `docs/magic-level1-sheet.md`).

---

## 1. Verification & Concrete Code Catches

Every major claim in `docs/review-context-7.md` verifies cleanly against the committed code:
- **Engine (`ff4d60a`, `66853f0`):** `bricks._Who` weakref identity + deterministic non-patching test, body-family per-writer audit (catching 3 real unreported writers: `support._shatter`, `bodies._lift`, `bodies._put`), `stores.py` exact mass/heat conservation (`0.0 J`, `300.0 g = 300.0 g`), `E10c` test-helper fixes, and the research-library `E38` physiology (untuned match to lean starvation day 56–57, day-3 protein 78–80 g, day-1 water loss 2.61%, Adolph desert table within 0.84–1.2×, cool-rest 9.67 d) all verify cleanly.
- **Magic (`e5f43a0`):** `v1.5.3` errata (`kappa = 2.0` as dial `A13`, `T7` separated tubes, `T4` general Q invariants, `gamma_ch` `omega_store` denominator with 67 toy tests, window run 11 closing `A6`) verify cleanly.
- **Mind MVP-1 Slice 1 (`a23691d`):** Benchmarking throughput + verifying `B3U` `cn2` blob handover *before* launching any run caught both a real adapter crash (`8` vs `10` target columns + name assert, fixed and round-tripped bit-exact) and the 820–1,160 wall-day throughput wall.

### Three Concrete Code Catches

1. **Engine (`src/voxel/digestion.py:685-692` vs `:105,:473-540`) — The 1.2-hour hunger spike (Q6) is a real `digestion.py` bug, not physiology:**
   `E38` lowered `LIVER_OUT_G_MIN` from `1.0` to `0.05 g/min` (`72 g/day`, Rothman 1991) and protected `fit_glucose` by introducing `plasma_glucose_mM(st)` (`digestion.py:757-761`, `max(tank, 3.6 mM * gng_cover)`). However, resting carb demand in `_burn` (`~0.11 g/min`) exceeds `0.05 g/min`, so raw `st["gluc_g"]` empties from `5.0 g` to `0.0 g` in ~85 minutes even while the liver still holds ~100 g of glycogen. Because `hunger(st)` (`digestion.py:690`) still reads raw `st["gluc_g"]`, `0.25 * glu` slams to `+0.25` in the first hour and pushes `hunger` past `0.30` in 1.2 h even asleep.
   - **Fix:** Update `hunger(st)` line 690 to read `plasma_glucose_mM(st)` (e.g. `glu = min(max((GLUC_MM_FED - plasma_glucose_mM(st)) / GLUC_MM_FED, 0.0), 1.0)`), so normal fasting GNG (`3.6 mM`) contributes mildly (~0.07) while liver glycogen + gastric emptying ramp hunger smoothly over ~4–6 hours.

2. **Slow-time fold probe tax (`lab/results/mindL6/MVP1/throughput.json:18-22`):**
   Folding `300 s` asleep took `65.2 s` wall time, while `3600 s` asleep took `82.5 s` — meaning the extra `3300 s` (55 simulated minutes) cost only `17.3 s` (~0.3 s per simulated minute), while ~60 s was fixed startup/probe overhead (`603` slow ticks before jumping). Cutting per-jump probe overhead alongside awake-wait folding (`E41`) and `E12` is key to getting a room-day down to ~2–5 wall-minutes.

3. **Door & store visibility at room init (`lab/results/mindL6/MVP1/slice1_report.md:25`):**
   Bodies never saw the door in 1,200 ticks because the exit was not in `known`. When landing `E40` (`walk_to` rows for stores/doors), ensure resident bodies (`knows_world=True`) know the room's stores and door at start.

---

## 2. Answers to Questions 1–9 (`docs/review-context-7.md` §6)

1. **MVP-1 throughput (blocks MVP-1) — Combine `(a) + (b) + (c)` to drop total runtime from ~1,000 wall-days to ~8–14 wall-hours with 100% real 3D voxel physics:**
   - **(a) Awake-wait folding in `slowtime.py` (`E41`), strictly gated & twin-verified:** Allow `slowtime.advance` to fold when every live body is either asleep OR awake on an idle `wait` job (no active walk/act job, no fire, no moving objects, no pending percept/reflex/threat), advancing `BodyHeatTwin` up to the next decision boundary or any watchpoint (thirst/hunger/faint). The instant a mind chooses `walk_to`, `drink`, `eat`, `open`, or any watchpoint/percept fires, hand back to exact 25 ms fine ticks (a 3 m walk + drink is ~120–160 fine ticks ≈ 1–2 wall-seconds after `E12`). Eliminate the 60 s per-jump probe tax so re-entering a quiet wait jump is sub-second.
   - **(b) Coarser decision grain while waiting in a quiet room:** While a body's active job is `wait` with no threat/percept interrupt, re-ask the mind every **`300 s` (5 min)** (or immediately on any percept/watchpoint interrupt) — ~288 quiet decisions/day instead of 3.45M fine ticks, physiologically exact on hourly thirst/hunger timescales.
   - **(c) Right-size the MVP-1 plan (dated pre-run Addendum 2, BEFORE any arm runs):** Drop the redundant 30-day voxel childhood (`30` of `34` days = 88% of cost). The scientific question is whether *2D-inn childhood (`B3U`)* transfers to the 3D voxel room; 30 extra room-days overwrites the inn weights anyway (which is why `T-GAIN` already measures days 1–3 only).
   - **Smallest clean test that fully answers transfer:** Run `carried` (loaded straight from `B3U` 30-night inn blobs, learning ON), `fresh` (empty weights, learning ON), and `rules` directly in the 3D room for **6 room-days (`144 h`)** across **10–15 seeds** (180–270 room-days):
     - **`T-GAIN`:** Days **1–3** (`72 h`),
     - **`T-DEAD`:** Days **1–6** (`144 h` — covers full `E38` dehydration collapse at ~day 3–4 if neglected),
     - **`T-WASTE`:** Days **1–6** (or **3–6**, fixed pre-run in Addendum 2).
     - At ~2–3 wall-minutes/room-day after `E12` + `E41`, 10 seeds take ~6–9 wall-hours (15 seeds ~9–14 wall-hours).

2. **`E40` (walk rows to stores, doors, objects) — YES, approve and land immediately.**
   General, zero special cases, required by every arm and by playable rooms generally. Ensure resident `knows_world=True` bodies know the room's stores and door at start.

3. **`E12` (body-heat zone masks) now? — YES, land next alongside `E40` and `E41`.**
   Body heat is 20 ms of the 28 ms/tick (~71% of fine-tick cost) and is required for `M2` anyway. Landing `E12` now speeds up both fine walking ticks and `slowtime` probes by ~3×. (No conduction rewrite needed now; awake-wait folding handles quiet waiting.)

4. **Reference for "exact" (crown scene 1-ULP oxygen difference without `skip_quiet`) — Accept `skip_quiet` as the reference.**
   The lazy path matches `skip_quiet` (the production default) bit for bit. Document the 1 float32 ULP (`~1e-7`) flat-field blur difference on the legacy non-`skip_quiet` path and do not spend time rewriting it.

5. **`E38`'s desert-day reading of Adolph — Accept wholeheartedly.**
   Adolph (1947) measured Mojave Desert field survival where stated temperatures are daily afternoon highs with diurnal swings, not constant 24-hour ovens. Matching Adolph within `0.84–1.2×` alongside cool-rest `9.67 d`, lean starvation `56–57 d`, and day-3 protein `78–80 g` with zero tuning is a gold-standard validation.

6. **Hunger signal (0.24/h crossing 0.3 in 1.2 h) — Fix the `gluc_g` bug in `digestion.py:690` now.**
   Direct regression from lowering `LIVER_OUT_G_MIN` to `0.05 g/min` while `hunger()` still read raw `st["gluc_g"]` instead of `plasma_glucose_mM(st)` (Catch 1). Fix line 690 now so fed sleeping hunger stays `< 0.3` for ~5–6 h; carding ghrelin/meal timing can wait until after MVP-1.

7. **`A6` closure & `kappa` upper edge `5.0` — Accept `A6` closure as-is; keep `5.0` marked `ASM`.**
   `A6` spans 13 orders of magnitude (`[1.698, 1.34e13]`) and `var(W) ~ L^1.00` was already verified to `±0.03` over `L = 64–256`. Do not spend lab compute on `L_ring/xi_0 = 25`. Keep `kappa <= 5.0` as `ASM` (practical core-resolution / `R_2 < 1.3` ceiling); no further derivation needed until M5/M7.

8. **`stores.py` limits (250 ml / 50 g `(u)`, fixed in place, water-only) — Completely sufficient for MVP-1.**
   Clean, conserved to `0.0 g` and `0.0 J`, zero scope creep.

9. **Addendum 4 saved 42 s after toy code — No concern.**
   Pure exact algebraic identity check (`gamma_ch` half-maximum edges), not a noisy statistical bar, and `1e-9` on `df/f_0 < 1e-3` is ordinary float64 cancellation. Good disclosure; accepted.

---

## 3. Prioritized Next TODOs

1. **Unblock MVP-1 (`digestion.py:690` + `E40` + `E12` + `E41`):**
   - Fix `digestion.hunger()` to read `plasma_glucose_mM(st)` (verify fed resting hunger stays `< 0.3` for ~5–6 h).
   - Land `E40` (`walk_to` rows for known stores, doors, objects + resident `known` initialization).
   - Land `E12` (precomputed body-heat zone masks) and `E41` (awake-wait folding in `slowtime.py` with `~300 s` quiet wait decision grain and sub-second probe re-entry, twin-verified against fine ticks).
2. **Re-benchmark + MVP-1 Addendum 2 + Run:**
   - Verify 1 room-day of 3 awake bodies walking/drinking/eating runs in ~2–5 wall-minutes.
   - Write pre-run **Addendum 2** dropping the 30-day voxel childhood (direct **6 room-day** test: `T-GAIN` days 1–3, `T-DEAD` & `T-WASTE` days 1–6, 10–15 seeds).
   - Run seed-10 power smoke check (`power_check.json`) and execute **MVP-1**.
3. **After MVP-1:** Dynamic per-writer check for `E`/gas → magic ports (`E14`: P1 `store=`, P2, P3) → **Slice `M1` contact gem**.
