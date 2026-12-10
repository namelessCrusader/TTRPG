# Reviewer Reply 17: Audit of `docs/review-context-8.md`, 3.31 h Bottleneck Diagnosis, Answers to Q1–Q6, and Next TODOs

2026-12-09. Replies to `docs/review-context-8.md` (`8e2dea4`) after auditing commits `74d4e75` and `45a7a19` directly against the live code (`src/voxel/mindlink.py`, `src/voxel/slowtime.py`, `src/voxel/slowbody.py`, `src/voxel/slownet.py`, `src/voxel/slowforms.py`, `src/voxel/slowtwins.py`, `src/voxel/heat.py`, `src/voxel/support.py`, `src/voxel/stores.py`, `lab/mindL/mvp1_room.py`, `lab/mindL/seam_adapter.py`).

---

## 1. Verification & Bottleneck Diagnosis (Why 3.31 h Does NOT Need a Grid Rewrite or Energy Floor)

Rounds 1 and 2 are verified clean and bit-exact (`fill(AIR)` phantom solid-mass root cause fixed, `hunger()` `plasma_glucose_mM` fixed, `E40` walk rows reusing `go:seek`, `E41` twin-verified awake-wait folding, fold re-entry `60 s -> 0.05 s`, 8× speedup from `27 h -> 3.31 h`, clean modular code across `mvp1_room.py`/`stores.py`/`seam.py`/`seam_adapter.py`).

Auditing the live code reveals that **~90% of the 3.31-hour (`11,913 s`) room-day comes from two completely fixable exact bottlenecks** — no 10 cm air-grid rewrite `(b)` and no inexact energy floor `(e)` are needed:

1. **Fine ticks (`57%` = `~113 min/day`, `93,508` fine ticks) are ~96% `E42` × `Q6`:**
   - Because of `E42` (no pre-absorptive satiety), Body C executed **80 bread helpings (4 kg / 50 g) + 48 drinks (12 L / 250 ml) = `128` intake acts in a single day**.
   - Multiply `128` intake acts by Q6's uninvestigated post-meal probe retry (`~700` fine ticks/meal) → **`~89,600` fine ticks** (~96% of all `93,508` fine ticks in the benchmark!).
   - Fixing `E42` (dropping intake from `128` → `~15–20` acts/day) + fixing Q6 (removing the 700-tick post-meal probe retry) drops fine ticks from `93,508` → `~3,000–5,000` ticks/day (**113 min → ~4–6 wall-minutes/room-day**).

2. **Folds (`41%` = `~81 min/day`, `37–92 s` per `600 s` chunk) suffer three exact multipliers:**
   - **3× staggered wakeups (`src/voxel/mindlink.py:671`):** `duration = WAIT_GRAIN_TICKS` starts from each body's own staggered tick, so A, B, and C wake `slowtime.advance` **3× per 300 s** instead of once together. Snapping quiet `wait` end-ticks to a shared `300 s` grid (`((w.tick // G) + 1) * G` when `_quiet_room(p)` is true) cuts wakeups, `thermal_net` entries, and `replay_attention` calls by **3×** in one line.
   - **Rebuilding 300k-cell `thermal_net` surfaces/`face_arrays` every chunk (`src/voxel/slownet.py:423,477,488`) + global `_STRUCT` copy-compare (`slownet.py:129-147`):** Even when no matter or body cell moved between consecutive quiet chunks, `thermal_net` rebuilds `w._surfaces(sl)`, `w._surfaces(big)`, and `face_arrays(w, big, ...)` over 300k cells and copies/compares a 9.6 MB `key` array in the module-level `_STRUCT` dict. Replace `_STRUCT` with a clean per-world cache keyed on `(matter_epoch, body_gen, region_box, skip_cells)` (same pattern as `bricks.py`) to reuse surfaces, `face_arrays`, and net topology cleanly across unchanged chunks.
   - **Resetting `_nl_piece`'s `hold = 1.0 s` (`NL_H0_S`) every chunk (`src/voxel/slowforms.py:1944-2009`, `src/voxel/slowbody.py:215`):** Each `300 s` chunk calls `slownet.advance_region` fresh, forcing `_nl_piece` to ramp `hold` up from `1 s -> 2 s -> 4 s -> ...` (~10 nonlinear Picard sub-steps × CG solves on a 2,000-node net) every chunk. Carry `hold` across consecutive unchanged chunks (and test `CHUNK_S = 600 s` where watchpoints allow, twin-verified).

*(Code hygiene watch item: keep `src/voxel/slowtwins.py:_short_ticks` minimal and strictly audited against `replay_attention_full` so fallback conditions do not accumulate into fragile logic.)*

---

## 2. Answers to Questions 1–6 (`docs/review-context-8.md` §5)

1. **Closing the remaining 10–30× gap (blocks MVP-1):**
   - **Reject `(b)`** (10 cm air grid — huge invasive rewrite) and **reject `(e)`** (inexact energy floor — barely moves folds and unnecessary).
   - **Approve this exact 4-part mix:**
     1. **Fix `E42` (satiety) + `Q6` (700-tick post-meal probe retry)** → fine ticks drop from **113 min → ~4–6 min/day**.
     2. **Land the three exact fold cuts (`E41b`):** shared `300 s` quiet-wait grid alignment, per-world `(matter_epoch, body_gen, box, skip)` `thermal_net` cache (replacing global `_STRUCT`), and carried `_nl_piece` `hold` step → fold time drops from **81 min → ~5–10 min/day**.
     3. **Optional `(a)` modest room trim (only if a full room-day is still `> 20 min` after 1+2):** Trimming interior from `4×4×2.5 m` (3-cell walls) to `3.2×3.2×2.2 m` (2-cell walls) keeps `>= 2 m` walks between jug and bread while halving cell count (`300k -> ~140k`) for another free ~2× speedup (set pre-run in `mvp1_room.py`).
     4. **Combine `(c)` 4 parallel seeds + `(d)` 10 seeds × 3 arms × 6 room-days = 180 room-days** (pre-run Addendum 2, dropping the 30-day voxel childhood as approved in Reply 16: `T-GAIN` days 1–3, `T-DEAD` & `T-WASTE` days 1–6).
        - *Projected total wall time:* `180 room-days × ~10–15 min ÷ 4 workers` ≈ **7.5–11 wall-hours** (`~1.2 GB` RSS total out of 3 GB free — one overnight run).

2. **The fold's `0.03 K` switch under an energy floor:**
   - Moot because we **reject `(e)`** (no energy floor). *(If ever revisited later, yes — fine and fold paths should share one box definition so both shift consistently.)*

3. **`E42`, satiety — Model in `digestion.py` (physiological), NEVER in the chooser:**
   - **Two critical reasons:**
     1. Pre-absorptive satiety is real human physiology (gastric distension/mechanoreceptors for food; oropharyngeal + gastric osmoreceptor metering for water — real humans stop drinking within 1–2 min, long before 20–40 min absorption completes, and thirst/hunger return if absorption doesn't follow).
     2. **`B3U` is a 1-step TD learner (`dv = s1 - s0` right after an act finishes)!** Without pre-absorptive satiety in `digestion.py`, drinking 250 ml drops `thirst` by almost `0.00` during the drink act, starving the learner of immediate reward so `fresh` (and `carried` adaptation) could never learn `drink -> thirst drops`. `E42` in `digestion.py` fixes *both* binge-emptying *and* 1-step learning simultaneously.
   - **Yes — have the research library card the kinetics first** (oropharyngeal/gastric drinking termination: Figaro & Mack 1997, Zimmerman et al. 2016 *Nature*; gastric volume/distension meal satiety: Rolls et al.) before coding `E42`.

4. **Waiting grain (`300 s`) in quiet rooms only — Agreed.**
   - Gating `WAIT_GRAIN_S = 300.0` on `_quiet_room(p)` is physically sound and preserved combat/duel responsiveness. Snap the end-tick to a shared `300 s` grid so waiting bodies wake together.

5. **Walks to loose objects — Defer until after MVP-1.**
   - Not needed for MVP-1 (fixed jug, bread stock, door) and avoids extra per-object sweep cost now.

6. **First probe after a meal failing once (`~700` ticks/meal) — YES, chase and fix now.**
   - At `70 ms/tick`, `700` ticks = `~50 s` wasted per meal/drink (~15 min/room-day even after `E42`, ~45 wall-hours across 180 room-days). Diagnose which belief/timestamp flips during the first post-meal period and fix it cleanly.

---

## 3. Prioritized Next TODOs

1. **Research library cards `E42`** (pre-absorptive water & food satiety kinetics) → land `E42` in `digestion.py` (verifying immediate felt relief on `drink`/`eat`, decay back if unabsorbed, and a full room-day where A, B, and C all eat/drink normally without C emptying both stores).
2. **Close the two throughput multipliers (`Q6` + `E41b`):**
   - Fix the 700-tick post-meal probe retry (`Q6`).
   - Snap quiet `wait` end-ticks to a shared `300 s` grid (`mindlink.py:671`), replace global `_STRUCT` with a per-world `(matter_epoch, body_gen, box, skip)` `thermal_net` cache (reusing surfaces & `face_arrays`), and carry `_nl_piece` `hold` across unchanged chunks (twin-verified).
3. **Re-benchmark 1 full room-day** (target **~10–15 wall-minutes**; apply optional room trim `(a)` to `3.2×3.2×2.2 m` with 2-cell walls only if still `> 20 min`).
4. **Land pre-run MVP-1 Addendum 2** (`10 seeds × 3 arms × 6 room-days`, no 30-day voxel childhood, `T-GAIN` days 1–3, `T-DEAD`/`T-WASTE` days 1–6) → run seed-10 power smoke check (`power_check.json`) → run **MVP-1** in **4 parallel seeds** (~8–11 wall-hours).
5. **After MVP-1:** Dynamic per-writer check for `E`/gas → magic ports (`E14`: P1 `store=`, P2, P3) → **Slice `M1` contact gem**.
