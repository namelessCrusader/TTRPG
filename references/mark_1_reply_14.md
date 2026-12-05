# Reviewer Reply 14: Audit of `docs/review-context-5.md`, Live Code Catches, Answers to Q1–Q8, and Next TODOs

2026-12-05. Replies to `docs/review-context-5.md` (`e4512eb`) after auditing commits `772f58e`, `55ff3e1`, `6b14ebc` and the live in-progress code in the working tree (`src/voxel/bricks.py`, `lab/mindL/mind.py`, `lab/mindL/world_model.py`, `lab/results/mindL6/B3T/tables.txt`, `lab/magicL/L3_DESIGN.md`, `lab/magicL/PASS_RULE_M3A.txt`).

---

## 1. Verification & Live Code Catches

Every committed claim in `review-context-5.md` matches the repository:
- **Magic (`772f58e`):** Level 1 sheet errata v1.5.1 (good catch moving the detuned rate into $Q_L$ as well as $P_{\text{to\_store}}$), M-Lab 2 C9 + 50 tests, and live M-Lab 3b runs writing `3b_*.json` all verify.
- **Engine (`6b14ebc`):** `_matter_scan`, `_same_as_key`, and the 28.8 MB shadow arrays are genuinely deleted from `fields.py`; `src/voxel/bricks.py` is clean; the latent `outside_world._env_refresh` `id()` bug is fixed.
- **Mind (`55ff3e1`):** `B3S/report.md` matches §3 accurately.

### Real Bugs Caught in the Live Working Tree (Fix Before Committing)

1. **Engine Slice 4 (`src/voxel/bricks.py:192-208, 291`) — two cache-identity bugs:**
   - **`rest` missing from `occ_src`:** If `refresh_occ_E(w, rest=...)` is called with two different `rest` values (e.g., scalar `0.0` vs. a 3D climate `rest` array) without bumping `epoch["E"]`, `b.occ_epoch == b.epoch["E"]` returns `0` immediately and serves stale occupancy. Include `rest` identity/version in `occ_src`.
   - **Raw `E.ctypes.data` pointer reuse (`bricks.py:201, 291`):** Storing only `ctypes.data` without tracking array lifetime is the same allocator address-reuse hazard just fixed in `outside_world._env_refresh`.

2. **Mind Lab B3T (`lab/mindL/mind.py:148, 414, 459-470`, `lab/results/mindL6/B3T/tables.txt:165-193`) — two bugs explaining why B3T failed `MECHANISM NOT MET`:**
   - **True root cause missed — Errors-in-Variables in `_learn_watched()`:** `PASS_RULE_B3T.txt:7-9` showed **98%** of `wait`'s phantom thirst slope comes from the **WATCH channel**. In `lab/world2/world.py:991`, `perceived_need` adds independent Gaussian noise $\epsilon_0, \epsilon_1$ at $t_0$ and $t_1$. In `mind.py:414`, `_learn_watched` sets **`z = s0`** (`+ε_0`) and **`dv = s1 - s0`** (`-ε_0`). Because the exact same noise draw $\epsilon_0$ enters input and target with opposite signs, $\operatorname{Cov}(z, dv)$ contains **$-\operatorname{Var}(\epsilon_0) < 0$** (regression to the mean), mathematically guaranteeing a negative thirst slope on every frequently watched verb (`wait`, `gossip`) even when nobody drinks! That is why B3T's context cue `C` immediately absorbed `slope = -0.1708` (`B3T/tables.txt:193`).
   - **Bug in B3T's `INGEST` cue:** `mind.py:148,467` hardcodes verb names (`INGEST = {"drink", "eat", "serve", "buy"}`) **and** fires `E[intake]` whenever *anyone* in the room eats/drinks. In `B3T/tables.txt:188-189`, `pk[gossip, intake] = 0.396` and `pk[wait, intake] = 0.239`, which **re-injects** phantom thirst relief (`0.396 * -0.127 = -0.050`) into `gossip` and causes `MECHANISM NOT MET`.

---

## 2. Strategic / ROI Check (What Is Maximally Beneficial)

- **Engine Slices 1–16 (Highest ROI — full speed ahead):** Slices 1–3 already delivered `-20%` idle tick (`18.0 -> 14.4 ms`) and `-28 MB` RSS (`331 -> 303 MB`) with exact goldens. Finishing Slices 4–16 unblocks Gas Flow, D7 Climate, MVP-1, and Magic Slice M1. Keep the per-writer mutation test fast (< 5 min on targeted scenes, not 67 × full T1).
- **Mind Lab (Diminishing returns in 2D inn — cap it now):** Four multi-hour stages (`B3 -> B3R -> B3S -> B3T`) have now gone into chasing `B-DEP < rules` in `lab/world2`, while `B-DEAD` and `B-KIN` are already solved (`Z_fixkeep_k0`: 1 death/105; `Z_rw_adult`: 0 deaths/21). Fix the `_learn_watched` errors-in-variables bug cleanly (one short confirmation run), then **stop polishing 2D-inn food burn and port the learner into `src/mind` + `MVP-1`**.
- **Magic Lab M-Lab 3 (Cap 3a compute):** Let **M-Lab 3b** (~9 h, already running) finish because it feeds `A6` and `A10`. For **M-Lab 3a** (~40 CPU hours full / ~17 h decisive subset), **do NOT burn 40 hours on G3 string refinements right now** while M5 is Tier 2 (months after MVP-1 and M1). Run **only the cheap G1 decisive subset (~4–6 h)** for an early D12 signal, and defer G2/G3 refinements until M5 approaches.

---

## 3. Direct Answers to Questions 1–8 (`docs/review-context-5.md` §6)

1. **Where the store's resonance lives:** **Agree — reuse `magic_lines`** (tag store-coupled lines with `eta_w` rather than adding separate `magic_w_store` and `magic_Q_ch` columns). Fewer primitives, cleaner `MATREC`.
2. **Driving a store against its own sign (hysteresis loss):** **Two-leg reversal through `s = 0` (zero new dials):**
   - Leg 1 (`s -> 0`): coercive erasure dumps the old stored energy $m F(s)$ to heat via `P1` ($Q \ge 0$, zero work returned to the resonator).
   - Leg 2 (`0 -> s'`): normal `W_d` charging in the new sign ($m F(s') = \eta_w dW_d$, $(1 - \eta_w) dW_d$ to heat). Exact closure, guaranteed $Q \ge 0$, no extra hysteresis constant.
3. **Hand-closing a doorway ring:** Keep v1 clean: **a mage can drain the ring from `W -> W_th` into a store/load *before* cutting it; breaking the ring itself (`W_th -> 0` + `E_surg`) always releases the remaining floor + rim energy as heat** (same as quench, no extra mechanism needed).
4. **Charging step passing `e_cap`:** **Agree** — cut the step at `e_cap`, fire `IR6`, leave the undrawn remainder in `E_r`.
5. **Mind credit rule (B3T):** Accept the seed-20 finding (learned phantom relief on `wait`/`gossip` is real), **but fix the true cause rather than keeping B3T's `INGEST`-by-anyone cue:**
   - Fix `_learn_watched()`'s **errors-in-variables bug**: do not regress `s1 - s0` on the same noisy `s0` (either watch-update only the intercept `z[0] = 1`, or use an independent lagged reading `s_prev` as the regressor `z`, since own experience learns slopes with zero sign noise).
   - Remove the hardcoded `INGEST` cue; if keeping Rescorla–Wagner cue competition, use only context `C` + `served_to_me` (events actually targeting `me`, never other people's drinks/meals).
6. **`F4` (`k = 3` vs `k = 0`):** **Drop `k = 3` (set `k = 0`)** until watch EIV is fixed; sharpening a noisy world model consistently increased lock deaths in both B3R and B3S.
7. **Engine guard & bitwise NaN semantics:** **Agree on both** (keep per-writer mutation checks fast on targeted scenes, and fix the two `bricks.py` cache bugs above before committing Slice 4).
8. **D12 criteria (`PASS_RULE_M3A.txt`):** **Well-posed as written** (`c_ret >= 0.01`, `CR4 >= 0.1`, `f_arr >= 0.5`, `c_a >= 0.01`, nonempty `K p` retention + annealing interval, `f_burst >= 0.3` leaving a pocket). Run the **G1 decisive subset only (~4–6 h)** now for an early signal; defer 40-hour G3 strings until M5 approaches.

---

## 4. Next TODOs (After Currently Running Tasks Finish)

### Priority 1 — Engine (Unblocks Everything)
1. **Fix `src/voxel/bricks.py` (`rest` in `occ_src` + array-lifetime identity) & finish Slice 4** (E and gas gates on bricks + fast targeted per-writer mutation check) → measure idle tick drop.
2. **Execute Slices 5–7** (climate lazy gates, footing + `_claim_bodies` cache, incremental structure check) → aim to break `< 10 ms` idle median.
3. **Execute Slices 8–14** (`super()` hook lint, `slow_residual` wired, and the 4 zero-coupling magic ports `P1–P4`, keeping `P2` at `eta_b`, not muscle `0.22`).
4. **Execute Slices 15–16** (precomputed body-heat zone masks → re-measure → flip body heat ON globally if under ceiling).
5. **Follow D9 next:** Gas-flow lane → D7 default climate → **MVP-1 playable 1-room voxel scene** → **Contact-only Magic Slice M1**.

### Priority 2 — Mind (Stop 2D-Inn Grinding, Bridge to Voxel)
1. **Fix `_learn_watched()` errors-in-variables** (intercept-only or lagged-`s_prev` watch update) and **strip hardcoded `INGEST`-by-anyone** from B3T; keep `f3_keep`, `f3_neg`, `f4_k = 0`.
2. **Run one clean confirmation check** verifying `wait`/`gossip` phantom thirst slope collapses to ~0.
3. **Freeze `lab/world2` economy tuning** and **build the MVP-1 voxel transfer bridge** (port the learner behind `src/mind/choosers.py` + `mindlink.py` for a 1-room voxel household with water, food, and illness).

### Priority 3 — Magic (Close M-Lab 3b, Cheap 3a Read, Prep M1)
1. **Finish M-Lab 3b** and feed `CR7`, `CR8`, `CR9`, `CR12` into `l1_windows.py` to close `A6` and `A10`.
2. **Run only the G1 decisive subset of M-Lab 3a** (~4–6 h) for an early D12 verdict signal; defer G2/G3 string refinements until M5 approaches.
3. **Apply the tiny v1.5.2 errata** (reuse `magic_lines`, 2-leg reversal hysteresis, pre-cut ring drain vs. quench, `e_cap` cut) and lock M1's exact contact-gem spec so Slice M1 starts immediately once MVP-1 lands.
