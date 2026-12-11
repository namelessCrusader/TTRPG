# Reviewer Reply 18: Audit of `docs/review-context-9.md` (`c713caa`), 3 Code Catches, Answers to Q1–Q7, and Next TODOs

2026-12-11. Replies to `docs/review-context-9.md` (`c713caa`) after auditing the live diff and code (`src/voxel/bodyworld.py`, `src/voxel/bodyheat.py`, `src/voxel/mechlaw.py`, `src/voxel/digestion.py`, `src/voxel/mindlink.py`, `src/voxel/quiet.py`, `lab/mindL/seam_adapter.py`, `lab/mindL/reader.py`, `lab/mindL/mind.py`, `lab/mindL/mvp1_run.py`, `tests/test_w17_door_energy.py`, `tests/test_e42_satiety.py`, and the seed-10 check JSONs).

---

## 1. Verification & 3 Code-Level Catches

**Verified clean in `c713caa`:**
- **E43 (both energy faults):** Fixed cleanly at the law level. `BodyWorld._law_life`, `BodyHeatMixin._law_body_heat`, and `BodyHeatMixin._star_bodies` now skip `p.get("safe")` cleanly (frozen `pool_J`/`stores_J` stay on the books; air cells are no longer heated). `MechanismsMixin._book_split` now bills door pushers via `note_work(..., "swing")` + `release_work` and routes any unpayable shortfall to `mech_in`. All 4 regression tests in `tests/test_w17_door_energy.py` are clean.
- **E42 (pre-absorptive satiety):** Physiological, library-carded implementation in `src/voxel/digestion.py` (oropharyngeal `O`, hypotonic gut confirmation `W`, dry-mouth reset `M`, gastric distension `G`, oral food `O_food`, duodenal rate `D`, calorie-scaled meal clock; discomfort is a felt signal, never a gate). Disclosed miss (`60 mL/min` satiety at 870 vs 450 mL) and `rules` thirst-scale side effect are properly surfaced.
- **E44 (blocked-kick double-booking):** Confirmed verbatim in `src/voxel/mechlaw.py:837-844` and `1039-1041`.
- **MVP-1 runner & learning unit tests:** All 21 tests pass (`12` learning + `9` runner); resume is bit-identical.

**3 catches that must be corrected before MVP-1 runs:**

1. **Section 3 (and `build-map.md` N27) misstates which room verbs are unmapped — and Option (a) as proposed has a silent freeze trap:**
   - The packet claims `strike`, `kick_in`, `shout_fire`, `flee_to`, `open` *"have no lab verb in the inn"* and *"score 0"*.
   - **Verified in `lab/mindL/reader.py` (`reader.VI`) and the seed-10 B3U blobs (`childU_10_Jon_30.pkl`):** **`strike` (`cnt=96.8`), `flee to` (`cnt=44.7`), and `open` (`cnt=3.3`) ARE mapped!** Only **`kick_in`**, **`shout_fire`**, and **`close_door`** are actually unmapped (confirmed in `day_01.json`'s `weights.unmapped`).
   - **Trap in Option (a):** In `lab/mindL/seam_adapter.py:193, 210-216`, any unmapped verb (`kick_in`, `shout_fire`, `close_door`) sets `st["a"] = None`, which **skips both `wm.update` and `ac.actor_update`!** Even if pain/effort enters the reward, unmapped verbs remain permanently frozen at logit `0.0` — the learner literally *cannot* learn to stop picking them.
   - **Why mapped `strike` / `flee_to` / `open` were still picked so often:** At `need = 0`, Jon/Mara/Pip's carried actor scores for `wait`, `strike`, `flee to`, and `open` all sit within `±0.02` (against `tau ≈ 0.086–0.102`), because in `lab/world2/world.py` those acts moved **`safety`** (`hurt`/`fear`) and **`rest`** (`EXERT` fatigue), whereas `src/voxel/mindlink.py:body()` sends only `("hunger", "thirst")` in `Seen.body`, leaving B3U's *already-existing* `safety` and `rest` drive channels pinned at `0.0`.

2. **Measured cause of the 1,090 s active turns & 83–87 s half-active turns (and 5 huge exact optimization wins):**
   - We ran read-only profiling and blocker probes directly on `c713caa` (full measured numbers in Section 4 below).
   - **Opening the door does NOT break folding** (`+100..400` ticks after opening in a quiet room: `door_open=True, sink_mix=False, blockers=[]`).
   - **What actually caused the 12,000-tick (`1,090 s`) carried turns:** All 3 bodies stayed permanently in `awake person` blockers (`strike`, `kick_in`, `open`, `flee_to`, `walk_to`) — every time one body struck or kicked the door, its `sounds` / percepts interrupted the other two waiting bodies, triggering another random non-wait pick in an endless self-sustaining cascade.
   - **What caused the `83–87 s` (`643–923` tick) half-active turns:** Even a single brief walk triggers `PROBE_BACKOFF = 600` fine ticks before folding resumes (`trimmed quiet turn 1: 33.17 s, stepped=643, jumped=11357`).
   - **Better yet:** Live `cProfile` on `c713caa` exposed **5 exact, zero-physics-change optimizations** across both quiet turns (`6.8 s -> ~1.0–1.5 s`) and fine ticks (`87 ms -> ~15–20 ms` trimmed), detailed in Section 4.

3. **Watch-update wording confirmed against `lab/mindL/mind.py`:**
   - `Mind._watch` (`lab/mindL/mind.py:497-508`) loops `for X, es in by.items(): if len(es) != 1: continue` — firing **per other body `X` whose act count in the interval is exactly 1**. `seam_adapter.py:255-260` matches `Mind._watch` exactly; only Addendum 2's prose was loose.

---

## 2. Answers to Questions 1–7 (`docs/review-context-9.md` §5)

1. **Dynamic per-writer E check before MVP-1?**
   - **Yes** to running the **seed-10 power smoke check with the per-writer E audit on** (one seed only — cheap insurance against any other door/combat/crowd writer leak).
   - **No** to pulling the entire general dynamic E + gas check workstream ahead of MVP-1 once E44 lands and the audited seed-10 smoke check is clean. Keep the general dynamic check immediately after MVP-1 as planned.

2. **The menu question (`strike`, `kick_in`, `shout_fire`, `flee_to`, `open`):**
   - Correct the factual record first (`strike`/`flee_to`/`open` are mapped; only `kick_in`/`shout_fire`/`close_door` are unmapped).
   - **Adopt a clean Option (a) without re-running B3U childhoods and without per-verb hacks** (all 3 arms keep identical menus):
     1. **Reuse B3U's existing `safety` and `rest` drive channels:** Expose existing voxel `hurt` (tissue damage / pain) → `safety` and simple physical exertion/fatigue (derived from existing `p["met"]` / `P_act_w` in body-heat) → `rest` in `Seen.body`. No change to B3U's reward formula (`r = D(before) - D(after)`), no per-verb cost table, and **no B3U childhood re-run**.
     2. **Fix the `a is None` freeze in `seam_adapter.py`:** Give unmapped verbs (`kick_in`, `shout_fire`, `close_door`, or any future unmapped verb) a single learnable scalar actor weight (initialized to `0.0`, updated by the exact same TD actor rule `lr * delta` and included in `pi`), so learners can actually learn from felt effort/time cost that pointless unmapped acts do not help.
     3. Document both pre-run in **Addendum 3**.

3. **Throughput (quiet 5.2 s / active 1,090 s; optional room trim & optimization check):**
   - **First:** diagnose the exact `cheap_blockers(w, tier=1)` causing 12,000-tick active turns in both `rules` and `carried` (and fix any stuck-walk / broken-seal fold blocker that shouldn't last all 300 s), AND do a brief **profile-driven optimization check** on both `5.2 s` quiet turns and `~90 ms` fine ticks (exact cuts only — no 10 cm grid rewrite, no energy floor).
   - **Second — YES to the optional modest room trim (`3.2 × 3.2 × 2.2 m`, 2-cell walls) now:** Quiet room-days are already ~25–26 min (`5.2 s × 288`), past Reply 17's 20-minute trigger even before E42 adds meals. Halving cell count (~45% fewer cells) cuts both quiet turns and active fine ticks cleanly. Re-benchmark 1 full room-day on seed 10 after E44 + Q2/Q5/Q6 + trim + optimization check before starting the 10-seed run.

4. **Watch-update wording:**
   - **Per other body that acted exactly once** (matches `lab/mindL/mind.py:501-502`). Keep `seam_adapter.py` unchanged; record the wording clarification in Addendum 3.

5. **A body that leaves the room (`safe = True`) + locking the door for MVP-1:**
   - **Track `LEFT` (`safe = True`) explicitly as a third outcome** in `mvp1_run.py` and Addendum 3 (never silently counted as an alive 6-day survivor with frozen stores; exclude post-exit frozen time from `T-WASTE`/`X`, and print `LEFT` right beside `LOST`).
   - **Bar/lock the MVP-1 room door from the outside** (no key inside): characters still see `open` and `kick_in` on the menu (preserving "characters may choose anything"), while preventing bored minds from casually strolling out into the unsimulated void on turn 1 and unsealing the room's air-sink.

6. **The felt level under E42 (`rules` took 0 drinks/meals in 5.2 h):**
   - **Do NOT** artificially start bodies half-dehydrated just to mask a bad threshold.
   - **Yes — ask the research library for one quick card on measured human voluntary drinking and meal onset on a 0–1 VAS scale** (expected ~0.15–0.25 thirst at ~0.8–1.0% deficit, ~0.25–0.35 hunger) and update the catalog's `(u)` `0.6` thresholds accordingly (or let `rules` ramp continuously above the physiological onset), so `rules` is an honest baseline rather than a blindfolded strawman.

7. **E44 (blocked-kick double-booking in `src/voxel/mechlaw.py`):**
   - Enforce **one single depositor (`_book_blow`)**: remove the `self.deposit(block[:_HEAT_MAX_CELLS], ke0, ...)` inside `_start_swing` (`mechlaw.py:1039-1040`), and have `_start_swing` return the blocker cells / reason (or pass them back) so `_book_blow` deposits `leaf_dissipated` **once** — onto the **blocker cells** when a blocker stops the swing, and onto the **hinge/frame cells** when stopped at its stop/latch. Add the regression test asserting a blocked kick closes to `< 1e-6 J`.

---

## 3. Prioritized Next TODOs

1. **Land E44** (single-owner `_book_blow` deposit + blocked-kick `< 1e-6 J` regression test).
2. **Apply the top exact optimizations from Section 4 + room trim (`3.2 × 3.2 × 2.2 m`, 2-cell walls):**
   - Quiet-turn cuts: skip/shorten the redundant 42-tick re-probe on consecutive pure-wait grid turns (`slowtime.py:898`) and Numba `@njit` `dyn_face_g`/`dyn_eval` (`slowforms.py:1638`, plus verify why `_nl_piece` still called `spec.at` ~410× per 300 s turn).
   - Fine-tick cuts: `E_epoch` cache invalidation for `lazylaws._hot()` (`lazylaws.py:256`) + per-brick `max_E` short-circuit on `burning()` (`fields.py:417`), windowing `_law_conduct`/`_env_radiation`/`_law_rise` to `_hot().box` (`heat.py:1801`), and brick-level O2 dirty tracking (`air.py:357`).
   - Also check `PROBE_BACKOFF = 600` (`slowtime.py`) for half-active turns (`643–923` fine ticks after a single brief walk).
3. **Research library quick card for Q6** (human voluntary drinking & meal onset thresholds under E42) → update catalog thresholds so `rules` drinks/eats realistically.
4. **Land Q2 + Q5 + Q3 room trim + pre-run Addendum 3:**
   - Wire `hurt` → `safety` and metabolic exertion → `rest` in `Seen.body`; add the learnable scalar actor weight for unmapped verbs in `seam_adapter.py`.
   - Bar the MVP-1 room door from the outside, track `LEFT` as a third outcome in `mvp1_run.py`, apply the `3.2 × 3.2 × 2.2 m` (2-cell wall) room trim, and clarify the watch-update wording in Addendum 3.
5. **Re-benchmark 1 full room-day on seed 10** (verify quiet/active mix fits comfortably in ~1 overnight wall budget) → run **audited seed-10 power smoke check** (per-writer E audit ON) → launch **MVP-1** (10 seeds × 3 arms × 6 room-days, 4 parallel).
6. **After MVP-1:** General dynamic E + gas per-writer check → magic ports (`E14`) → **Slice `M1` contact gem**.

---

## 4. Measured Profiling & Exact Optimization Targets (`c713caa`, Read-Only Benchmark)

Measured directly on `c713caa` (`seed 10`, `mvp1_run.Run`, `cProfile` + blocker probe + in-memory room trim):

### A. Room Trim Impact (`3.2 × 3.2 × 2.2 m`, 2-cell walls: `255,680` vs `460,032` cells)

| Metric | Current `4×4×2.5 m` | Trimmed `3.2×3.2×2.2 m` | Speedup |
|---|---|---|---|
| Build + warm-up | `84.95 s` | `49.73 s` | **1.71×** |
| Quiet 300 s turn | `6.75–6.96 s` (`stepped=42`) | `3.86–4.47 s` (`stepped=42`) | **1.68×** (~18.5 min/day pre-opt) |
| Active fine tick | `87.0–106 ms/tick` | `47.8 ms/tick` | **1.82–2.2×** |

### B. Quiet 300 s Turn Breakdown (`23.20 s` across 3 turns = `~7.7 s/turn` profiled, `6.8 s` turns 2–3)

1. **`slowtime.py:898` (`Q.quiet(..., probe_=True)`) — `11.31 s` (`48.7%` = `3.77 s/turn`):**
   - Every single quiet 300 s turn steps **42 fine ticks** (`40`-tick probe + `2` ticks) even when all 3 bodies woke at the shared grid tick and immediately re-picked `wait` with unchanged `matter_epoch`, `body_gen`, and zero sounds/events.
   - **Exact fix:** Skip/shorten the 40-tick re-probe on consecutive pure-wait grid turns when the world state outside body-time/thermal-net did not change → saves **`~3.5 s/turn`** (~50% off quiet turns immediately).
2. **`slowforms.py:1638` (`dyn_face_g`) + `1690` (`dyn_eval`) — `5.25 s` (`22.6%` of total, `85%` of `_nl_piece`):**
   - Called **`1,229` times across 3 turns (`410×` per single 300 s turn!)** in pure Python/NumPy, re-masking `d.kind == 0/1/2` and calling `np.cbrt` + `np.bincount` every pass.
   - **Exact fixes:** (i) Pre-split dynamic face arrays by `kind` once at net build and Numba `@njit` `dyn_face_g` + `dyn_eval` (**15–20× faster**, bit-identical: `1.75 s -> ~0.10 s/turn`); (ii) check why `_nl_piece` still ran ~410 evaluations per 300 s turn despite Round 3's carried `hold` (confirm `hold` persists across turns in `slownet.advance_region` and check if one node triggers `r > NL_REL` halving).
3. **`quiet.py:694` (`quiet`) — `2.77 s` (`11.9%`, 9 calls)** and **`slowtwins.py:605` (`replay_attention`) — `1.74 s` (`7.5%`, 3 calls)**.

### C. Active Fine Tick Breakdown (`8.70 s` for 100 ticks = `87.0 ms/tick` on `4×4×2.5 m`)

| Rank | Function (`file:line`) | Time / 100 ticks | Share | Exact Zero-Physics-Change Fix |
|---|---|---|---|---|
| 1 | `heat.py:1801` (`_law_conduct`) | `3.53 s` (`35.3 ms/t`) | **40.6%** | Window to `_hot().box` (+1 pad) instead of all 460k cells (dead walls + outside air); reuse `qs`/`qc`/`kind` scratch buffers; skip `lit`/`bc`/`eff` when `burn_asleep` / no boiling water |
| 2 | `air.py:357` (`_law_o2`) | `1.57 s` (`15.7 ms/t`) | **18.0%** | Currently scans full 460k `self.o2 != O2_PER_L * self.vox_l` twice per tick (lines 380, 418) even with zero fire & uniform sealed `RegionSink` O2; add brick-level O2 dirty tracking + fast Numba skip |
| 3 | `lazylaws.py:272` (`_hot_make`) + `fields.py:417` (`_burning_scan`) + `fields.py:361` (`_T_of`) | `~1.60 s` (`16.0 ms/t`) | **18.4%** | `_hot_make` ran **392× in 100 ticks** (4×/tick!) because `lazylaws.py:256` drops `st.hot` whenever `wdepth > 0`; `_burning_scan` ran **175× in 100 ticks** in a 20–37 °C room with zero fire. Invalidate `_hot()` on an `E_epoch` write counter instead of `wdepth > 0`, and short-circuit `burning()` via per-brick max-`E` whenever max temp `< _CATCH_MIN` |
| 4 | `heat.py:2124` (`_env_radiation`) + `heat.py:2163` (`_law_rise`) | `1.05 s` (`10.5 ms/t`) | **12.1%** | Window both to `_hot().box` (+1 pad) / Numba-fuse `_law_rise` |
| 5 | `senses.py:481` (`_look_around` via `will.py:1569`) | `0.62 s` (`6.2 ms/t`) | **7.1%** | 75 calls / 100 ticks; lower priority than #1–#4 |

**Combined exact projection:** Room trim (`1.8×`) + #1–#2 quiet-turn cuts (`~1.0–1.5 s/turn` = ~5–7 min/room-day) + #1–#4 fine-tick cuts (`~15–20 ms/tick` trimmed) + Q2/Q5 (ending the carried-arm brawl) brings **180 room-days on 4 parallel seeds down to ~4–7 wall-hours** with 100% exact physics.

