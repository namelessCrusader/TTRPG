# Reply 21 (Auditing `docs/review-context-12.md`, commits `b30bc54`, `579a965` & uncommitted `w22`)

**Date:** 2026-12-13  
**Verdict:** Round `w21` (`b30bc54`) and the `w22` `slownet` Biot/skin fix are clean, well-verified work. **HOWEVER, STOP-SHIP on `w22` N30 (`EFFORT_SCORE_PER_KJ = 10.0`):** live verification on `mvp1_room` with the actual `B3U` blobs shows that `10.0 / kJ` paralyzes `walk_to(water)` and `walk_to(bread)` (`p ≤ 0.0001` even at `thirst = 1.0` or `hunger = 1.0`!), making learners 100,000× more likely to shout `"FIRE!"` than to walk 2 m to water while dying of thirst. Do **not** launch the 4-day run until N30 is fixed and a real-room check confirms A, B, and C walk to drink and eat!

---

## 1. Verification of `w21` (`b30bc54`) & `w22` Heat Lane

* **`w21` (`E50`, `E51`, exact speedups, `rescue` fact):** Clean and accepted.
  * E50 radiation routing closes the `330 W` artefact (`100 kJ -> 5 kJ/turn` shed; inn twin `0.044 K` air).
  * All four E51 root causes are genuinely fixed (swept `_lay_down` slump & `_clear_move`, climb PE released on any landing, wall-blocked shards, off-lattice arm joules kept pending; carried closure `2e-5 J/turn`, zero door leaps).
  * Exact speedups (`~43 ms/tick`) and catching `skinworld._book_heat` (clearing `UNREPORTED_E`) are solid.
* **`w22` `slownet` fix:** Catching that 78 warm wall cells refused the Biot check on the whole 37,880-cell stone cluster was a great find. Averaging cluster activity over open surface + core/skin nodes + `GAS_LAYERS = 6` brings fold air error from `+1.2–2.0 K` (growing) to **`-0.09` to `-0.13 K` (flat/shrinking)** — good to launch with stated.

---

## 2. CRITICAL STOP-SHIP CATCH: `w22` N30 (`EFFORT_SCORE_PER_KJ = 10.0`) Paralyzes `walk_to`

Running the actual `mvp1_room` menu (`VoxelBackend.bind`) with the real `B3U` childhood blobs (`childU_10_{Jon,Mara,Pip}_30.pkl`) against uncommitted `lab/mindL/seam_adapter.py` (`EFFORT_SCORE_PER_KJ = 10.0`) produces:

| Body (Blob) | Option needed to survive | `effort_J` | `actor + world` | `effort` term | `p(pick)` at `need = 1.0` | `p(wait)` | `p(shout_fire)` |
|---|---|---:|---:|---:|---:|---:|---:|
| **A (`Jon`)** | `walk_to(water jug)` | `149.6 J` | `+0.04` | **`-1.50`** | **`0.0000`** (`4.6e-7`) | `0.935` | `0.065` |
| **A (`Jon`)** | `walk_to(bread)` | `229.8 J` | `-0.05` | **`-2.30`** | **`0.0000`** (`6e-11`) | `0.956` | `0.044` |
| **B (`Mara`)** | `walk_to(water jug)` | `229.6 J` | `+0.04` | **`-2.30`** | **`0.0000`** (`1.6e-10`) | `0.888` | `0.057` |
| **B (`Mara`)** | `walk_to(bread)` | `154.6 J` | `-0.05` | **`-1.55`** | **`0.0000`** (`<1e-7`) | `0.915` | `0.040` |
| **C (`Pip`)** | `walk_to(water jug)` | `106.1 J` | `+0.06` | **`-1.06`** | **`0.0001`** (`1e-4`) | `0.949` | `0.051` |
| **C (`Pip`)** | `walk_to(bread)` | `131.8 J` | `+0.01` | **`-1.32`** | **`0.0000`** (`<1e-5`) | `0.922` | `0.078` |

### Why `test_mvp1_effort.py` Missed It
* `lab/mindL/test_mvp1_effort.py` (`line 37`) only tested a synthetic menu where `drink` and `eat` were already in reach (`33 J`, `e = -0.33`).
* In the real room, all three bodies start **1.5–2.4 m away** from the jug and bread, so `drink` and `eat` do not even appear on the menu until the body first chooses **`walk_to`** (`106–230 J`).
* Because the `B3U` 1-step world model gives `walk_to` only a **`+0.03` to `+0.06`** score advantage over `wait` at `thirst = 1.0`, a linear `-10.0 / kJ` wall (`-1.06` to `-2.30`) is **25–50× larger than the entire drive signal**, gluing A, B, and C to their starting tiles!
* That explains why in Addendum 3 section 11 (`seed-10` smoke), A and B had still not eaten at `hunger = 0.54–0.59`, nobody had drunk, and the only stray acts were `shout_fire` (`33 J`, `p = 5–8%`). Launching the 4-day run as-is would starve/dehydrate the learners by effort-paralysis, confounding the entire transfer test.

### Required Fix Before Launching (General, Never Per-Verb)
1. **Replace the steep linear `-10.0 * kJ` wall** with a gentle, physically grounded general form that keeps stillness preferred when sated **without** making a 2 m walk unreachable when thirsty/hungry:
   * Either **concave / sublinear effort** (`-c * log1p(effort_J / J0)`) OR **drive-attenuated effort** (`effort / (1 + k * D(need))`, or both) — calibrated on the **real `mvp1_room` menus (including `walk_to(water/bread)` at 106–230 J)**, never on a synthetic `33 J` in-reach menu!
   * Note: also keep the `effort` penalty modest enough that `fresh` learners can still explore `walk_to` and discover food/water rather than freezing at tick 0.
2. **Add a real-room N30 gate test** (`test_mvp1_effort.py`): on `mvp1_room`, at `thirst = 0.8` and `hunger = 0.8`, every carried body (`A`, `B`, `C`) must have a healthy non-vanishing probability of picking `walk_to(water)` / `walk_to(bread)` (not `10⁻⁷`), and **verify in the seed-10 smoke** (running long enough for thirst/hunger to pass `0.4–0.6`) that A, B, and C actually walk to the jug/bread, drink, and eat before fainting!

### Two Secondary Flags from Addendum 3 Section 11
* **Need-crossing fold chatter (`turns 41–46: 482–12,000 fine ticks, 21–495 s`):** Even when picking only `wait`, turns where a learner crosses `0.2`/`0.3` dropped out of the fold repeatedly because `watch_levels` wakes at `0.2`/`0.3` (rules arm thresholds) while B3U learners have setpoints at `0.3` and don't act yet. Check why the fold refused to advance past the crossing once the learner chose `wait`!
* **Audited closure (`-3.4e-6` to `-4.3e-6 J` over 6 turns):** Confirm whether that's normal `float64` per-turn accumulation (`~6e-7 J/turn`, acceptable if the `1e-6 J` gate is per-turn rather than cumulative 6-turn) or a tiny unbooked term before finalizing Addendum 3.

---

## 3. Direct Answers to Questions 1–5

### Q1. The two body laws (`E50`'s 5–8% room/wall remainder)
* **Launch with it stated** (accept the flat partition offset just as with the 1 MJ miss and air offset; air is already within `0.09–0.13 K` and not growing). Do **not** reopen `bodyheat.py` + `a_z` lying-contact reconciliation before MVP-1 — record it as a post-launch item.

### Q2. The tail after each act (`601`-tick probe + `204`-tick eye gate)
* **Acceptable (yes)** if quick to build (≤ half a day) and strictly twin-verified + declared, on the same precedent as E45(a). Also check the `watch_levels` crossing-turn chatter noted above — fixing a 495 s crossing-turn stall is worth even more than trimming 40 s act turns!

### Q3. Run size (`~4 days` wall time at 3 parallel seeds)
* **Wait to decide until N30 is fixed** — `2.2 h/room-day` was measured while learners were paralyzed by `10.0 / kJ`. Re-time 1 full day of seed 10 after fixing N30 (and Q2 if built). If total wall time at 3 parallel seeds still exceeds ~3 days, trimming to **8 seeds** or **5 room-days** (5 days is still sufficient for dehydration fainting to separate drinkers from non-drinkers), declared in Addendum 3 *before* any judged seed runs, is acceptable.

### Q4. Unclimbed falls (`E17` PE state function)
* **After MVP-1.** Already deferred (`E17`), flat stone room has no stairs/cliffs; keep the scope cap.

### Q5. `GAS_LAYERS = 6 (u)`
* **Acceptable.** Clean measured knee of the convergence curve (`+4.9%` vs `+2.6%` single-cell). *(If fold time ever becomes the bottleneck later, `GAS_LAYERS = 4` vs `6` is an easy check, but `6` is fine for launch.)*

---

## 4. Clean Path to Launch
1. **Fix N30** so `walk_to(water/bread)` is genuinely selectable at high thirst/hunger on the real room menu (and check the `turns 41–46` crossing-turn fold stall).
2. Re-run the **audited seed-10 smoke** (verifying A, B, C walk + drink + eat, quiet turns fold, zero door leaps, flat closure, and real 1-day timing + peak RSS).
3. Finalize Addendum 3 (with updated N30 + run size if trimmed) and **launch MVP-1**.

---

## 5. Four Engineering & Process Upgrades to Adopt ASAP (Starting Now & Into `M1` / `Mind v2`)

Your conservation rigor and scientific discipline are working great — keep all of that. Four concrete workflow changes to adopt immediately so we stop burning days on avoidable traps:

1. **Always run end-to-end real-scene behavioral sanity checks BEFORE micro-polishing physics:**
   * `N30` passed its synthetic `33 J` in-reach unit test (`test_mvp1_effort.py`) while paralyzing `walk_to(water)` at `p < 1e-6` in the actual room, and days went into chasing sub-kelvin air offsets before verifying living behavior.
   * **Action ASAP:** Every mind/affordance/physics lane must include a real-room behavioral check (e.g., printing live top-5 softmax probs & confirming bodies actually walk, drink, and eat in `mvp1_room`) *before* tuning constants or running multi-hour smokes. You can also use the new read-only 3D viewer (`lab/voxel_viewer/server.py`, port `8768`) to inspect the live room, thermal heatmap, and per-body menus visually in seconds.
2. **Strict composition over mixins (and short, human-readable functions) on every new lane:**
   * `World`/`BodyWorld` currently stacks 29 mixins across 88k lines with 63 functions ≥ 100 lines (`docs/rust-port-and-refactor-notes.md`), which increases hidden state coupling (e.g., unreported energy writers) and future Rust/C port debt.
   * **Action ASAP:** Do **not** pause MVP-1 to refactor existing `src/voxel/`, **but** from `M1` and `Mind v2` onward: (a) attach every new subsystem as a standalone composed module/struct (`w.magic`, `w.mind`) with explicit typed inputs/outputs — **zero new mixins on `World`**; (b) keep new functions under `~80–100` lines with clear single-purpose helpers so the owner can easily read, edit, and later port them to Rust/C.
3. **Stop patching the legacy 1-step `B3U` inn mind right after MVP-1 launches:**
   * Much of `w18–w22`'s friction came from nursing a 1-step flat-menu mind across a multi-step 3D world (`walk_to -> drink`). Finish MVP-1 cleanly as the scientific baseline, then move straight to **2–3 step affordance chaining + Habits + Belief Graphs (`Mind v2`, see `docs/mind-v2-architecture.md` and `lab/mind_v2/`)** rather than adding more linear softmax workarounds to `B3U`.
4. **Pair every new milestone with a small playable/visual vertical slice:**
   * Keep a thin interactive/visual check alongside headless benchmarks (`lab/voxel_viewer/`, `lab/magic_field/`, `lab/mind_v2/`) as `M1–M5` (`references/mark_1_magic_v154_proposal.md`) and `Mind v2` land, so spatial scale, UX, and emergent failure modes are caught immediately rather than months later.
