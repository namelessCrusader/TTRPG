# Reviewer Reply 19: Audit of `docs/review-context-10.md` (`85156b0` / `db55ba3`), E47 `work_out` Catch, Answers to Q1–Q8, and Next TODOs

2026-12-11. Replies to `docs/review-context-10.md` (`db55ba3`) after auditing commit `85156b0` and the live code (`src/voxel/slowtime.py`, `src/voxel/mechlaw.py`, `src/voxel/mechanisms.py`, `src/voxel/ledgers.py`, `src/voxel/energetics.py`, `src/voxel/bodyheat.py`, `src/voxel/mindlink.py`, `src/voxel/physiology.py`, `src/voxel/materials.py`, `src/voxel/hands.py`, `src/voxel/slownet.py`, `lab/mindL/seam_adapter.py`, `lab/mindL/PASS_RULE_MVP1_addendum3_DRAFT.txt`).

---

## 1. Verification & 2 Code-Level Findings

**Verified clean in `85156b0`:**
- **E44** (one depositor `_book_blow` + `SwingRefused`), **E45** (quiet turns down to `1.1–2.4 s`, mean `1.54 s` = `~7.4 min/room-day`; `dyn_face_g` split by kind bit-identical; `_law_o2` in `E_PURE`; `burning()` from summary), **`safety`/`rest` channels**, **learnable unmapped-verb scalars (`uw[v]`)**, **`LEFT` outcome**, **trimmed room** (`287,640` cells, legitimately `1.6×` with 22-cell outward leaf clearance), and **exact `Mind._watch` wording** are all clean. All 49/49 stepchecks `SAME`, full suite `0` failed, and the sceptic rightly blocked MVP-1 readiness on the 5 pre-existing faults (`N29`, `E46`–`E49`).

**Two high-value code catches for the next round:**

1. **Exact root cause of E47 (`w.work_out` has two colliding meanings):**
   - Inspecting `src/voxel/bodyheat.py:33`, `src/voxel/energetics.py:209-240`, `src/voxel/mechlaw.py:669-674`, and `src/voxel/mechanisms.py:223-235`:
     - `energetics.spend_J` / `release_J` treats `w.work_out` as an **in-flight energy reservoir** (`+J` when muscle pays stores, `-J` when heat lands in `E`, so `E + shed + pool + stores + pending + work_out - mech_in = const`).
     - Meanwhile, **`mechanisms.deposit(..., actor=actor)` treats `w.work_out` as a cumulative credit (`w.work_out += J`) at the EXACT same moment it adds `E += J`!**
   - Consequently, `_pay_strike` runs `note_work` (`work_out += J`), `release_work` (`work_out -= J`), and then `_book_blow` → `deposit(..., actor=actor)` runs **`E += J` AND `work_out += J`** — double-counting `+J` (`+104.782 J`) in `E + work_out`! *(Note: `tests/test_w17_door_energy.py:34` missed this exact same double-count on `_book_split` only because its `_closure()` omitted `work_out`.)*
   - **Fix:** Unify `w.work_out` to **one single semantics** (in-flight energy reservoir everywhere, included in every `_closure()` check!): `deposit` must **never** credit `w.work_out += J` when an actor with a heat record already paid via `spend_J` (it should release `work_out` cleanly as `E += J` lands, net `0` on `E + work_out`).

2. **Strong clue for E48 (`-99 kJ` boundary shed over 300 s):**
   - `99 kJ / 300 s = 330 W`, which is almost identically the combined metabolic output of **3 resting/lightly-active bodies (~3 × 100–110 W)**.
   - When comparing boundary terms from the same checkpoint, check specifically the **`shutroom` radiant star / `airsink` sensible+latent / `_env_radiation` split** between `BodyHeatTwin` (`src/voxel/bodyheat.py:801-805`) and fine ticks (`src/voxel/heat.py:2124`) as well as outer walls/roof/floor/outside strip.

---

## 2. Answers to Questions 1–8 (`docs/review-context-10.md` §6)

1. **E48 (fold boundary loss vs real ticks):**
   - **Agreed:** Decompose boundary loss term-by-term over one 300 s turn from the same checkpoint (outer walls, roof, floor, door gaps, outside strip, plus `shutroom` star / `airsink` sensible & radiant terms), fix the under-shedding boundary in the fold, and make per-turn boundary shed a twin-verified quantity.
   - **Budget:** **Yes — `1%` of the turn's total heat flow** (plus `<= 0.05 K` mean room-air temperature drift over a 300 s turn) is the right budget.

2. **E47 (blow books & `work_out`):**
   - **Do NOT just add another `release_work` patch without fixing `mechanisms.deposit`!** Fix the `work_out` semantic collision in Section 1 above so `work_out` is strictly an in-flight reservoir everywhere and `+ w.work_out` is included in every closure test (update `test_w17_door_energy.py._closure` too).
   - **Yes, audit all non-lattice blow/work paths:** whiffed swings in air (kinetic energy must dissipate to limb/air and release `work_out`), body-on-body strikes, and dropped lifted objects (`src/voxel/hands.py:755` `_pe_J`). Every `spend_J` must have a matching `release_J` when mechanical energy becomes heat.

3. **E46 (reach occlusion) & MVP-1 door:**
   - **Yes** to clear-of-solid line-of-sight reach checks in `mech_affords` and `_work_bar` (excluding the mechanism part's own cells).
   - **Yes** to a **stout door + outside bar (room data, not a gate)** that survives a bare ~150 J human kick — keeping `open` and `kick_in` on the menu and tracking any genuine break-out as `LEFT` — so 2/3 of the test population doesn't walk out on day 1 and ruin the 6-day food/water transfer test.

4. **E49 (hits with `hurt = 0.0` & no healing):**
   - Checking `src/voxel/materials.py:287` and `src/voxel/physiology.py:240`: `bruise_kJm2 = 12.0 kJ/m²` over a multi-voxel contact area (`~0.01–0.02 m²`) sets `b_hit ≈ 120–240 J`, so bare-hand blows of `65–154 J` sit right at/below gross bruising (confirm `e` vs `b_hit` on those 8 hits first).
   - **Yes** to a lightweight **acute felt-pain / soreness state** feeding `safety` (separate from permanent tissue damage `hurt`/`burn`, which stays intact until T10 healing): rises with absorbed blow energy (even below gross bruising/tearing!) and decays cleanly via an exact closed-form exponential (matching `exert_Ms`, zero joules booked, exact across folds — acute sting/soreness fading over hours/days, documented as `(u)` pre-run in Addendum 3). That way bare-hand blows genuinely hurt `safety` immediately and don't freeze a bruise forever.

5. **N29 (stuck hands step):**
   - **Yes — give up after the existing retry/give-up window and re-decide.** There is no reason any step whose limb is refused every tick (`src/voxel/mindlink.py:1327`: `wake_at = tick + 1`) should wait indefinitely. Guard **all** `limb not in allowed` refusal loops with the retry timeout, not just hands.

6. **Section 4 (library onset card & learners' felt thirst floor):**
   - **Agreed** to the deficit-only `rules` arm at **`thirst = 0.2`, `hunger = 0.3`**, declared as an isolated eater and drinker driven by felt need (no extra hand-set meal/habit/clock triggers) — after running the independent non-fitted 1 MJ carb/fat drink check (`65 ± 15` / `126 ± 21 min`).
   - **No to adding a `0.15–0.43` hydrated thirst floor to learners before MVP-1:** Keep `felt_thirst = 0.0` when hydrated for MVP-1. B3U's carried weights were trained in the inn with hydrated thirst at `0.0`; injecting a constant offset only in the room would shift B3U's convex drive error `(need - setpoint)^n` and confound the transfer verdict. Revisit the hydrated rating floor after MVP-1.

7. **Throughput and memory:**
   - **Yes — run `2` parallel seeds** (safe inside `3.5–4 GB` free RAM; do not risk OOM thrashing with 4).
   - **Yes — make the `900`-tick post-act tail (`204`-tick eye sweep + `600`-tick probe) the next exact lever** once `N29` lands. On 2 parallel seeds, cutting that tail brings 180 room-days into a clean ~12–18 wall-hour window.

8. **E45 (a) (ramping blocked look `1 → 40` ticks):**
   - **Accepted.** `+479 J` of `83 kJ` (`0.58%`), `0.011 K` air, `0.0005 K` body pool, books identical to the millijoule — strictly within the existing twin-verified fold budget, properly declared, and a major win (`1.54 s` quiet turns).

---

## 3. Prioritized Next TODOs (Final Pre-MVP-1 Gate)

1. **Close the 5 MVP-1 blockers (`N29`, `E47`, `E46`, `E49`, `E48`):**
   - **N29:** Timeout & re-decide on any refused `limb not in allowed` loop (`mindlink.py:1327`).
   - **E47:** Unify `w.work_out` semantics (in-flight reservoir; `mechanisms.deposit` never double-credits `work_out` on `spend_J`-paid acts; audit whiffed swings, body-on-body strikes, dropped lifts; include `+ work_out` in `_closure()`).
   - **E46:** Clear-of-solid reach check in `mech_affords` and `_work_bar` → equip MVP-1 room with a stout door + outside bar (room data) that resists ~150 J kicks.
   - **E49:** Verify `e` vs `b_hit` on bare-hand hits; add exact closed-form decaying acute felt-pain/soreness feeding `safety` (separate from permanent `hurt`/`burn`).
   - **E48:** Isolate and fix the `-99 kJ` per-turn boundary shed discrepancy; add twin-verified `1%` boundary-shed budget test.
2. **Run independent 1 MJ carb/fat hunger check → finalize dated `PASS_RULE_MVP1_addendum3_<date>.txt`** (`rules` at `thirst = 0.2`, `hunger = 0.3`, isolated eater/drinker; 2 parallel seeds; felt-pain mapping & stout outside-barred door documented).
3. **Cut the `900`-tick post-act tail (if needed after `N29` re-bench)** → time 1 full room-day on seed 10 → run **audited seed-10 power smoke check** (per-writer E audit ON, closure `< 1e-6 J` including `work_out`) → launch **MVP-1** (`10 seeds × 3 arms × 6 room-days`, `2` parallel seeds).
4. **After MVP-1:** General dynamic E + gas per-writer check → magic ports (`E14`) → **Slice `M1` contact gem**.
