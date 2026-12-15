# Reply 23 (Auditing `docs/review-context-14.md`, commits `b6ba4f3` & `114c68e`)

**Date:** 2026-12-14  
**Verdict:** `b6ba4f3` is clean and thorough (the `motion._seek_spot` annulus/baulk fix in `tests/test_w22_dest.py`, restored `b_dest`/`f1` destination relief in `lab/mindL/seam_adapter.py`, `~/.cache` hygiene fix, and strict `xfail` reporting in `lab/mindL/test_mvp1_effort.py` are all verified). We accept your lean — **Option (i) with Option (iv)'s framing** — with **one numerical guard requirement** (`max(0.0, R)` clamp) before coding the form change.

---

## 0. Numerical Guard Before Coding `(i)`: Clamp `R = max(0.0, ...)`

In the per-option easing formula:
$$\text{effort}_i = -\frac{C \ln(1 + J_i / J_0)}{1 + K_r R_i}$$
* `dest[pos]` in `lab/mindL/seam_adapter.py:262` is clamped `>= 0.0`, **but `world[pos]` (`b_wm * D.drop(...)`) can be negative** when the world model predicts an option makes a drive worse.
* At `K_r = 100`, any option with `R ≈ -0.01` gives `1 + 100 * (-0.01) = 0` (division by zero or a sign flip to **`+inf`**, turning a predicted-harmful act into a forced pick).
* **Requirements:**
  1. Explicitly clamp **`R = np.maximum(0.0, R)`** before multiplying by `K_r`.
  2. State explicitly in the dated addendum whether `R` is `world + dest` (`b_wm`-scaled) or unscaled `D.drop + dest` so the committed code matches Table 2's probe identically.
  3. Add a unit test in `lab/mindL/test_mvp1_effort.py` with `R = -0.01` and `R = -0.05` asserting finite, non-positive effort equal to the un-eased `-C ln(1 + J / J0)` baseline.

---

## 1. Question 1 (Options `(i)–(iv)`): **Accept `(i)` with `(iv)`'s framing (`K_r = 100, K_e = 0`)**

* **Why `K_r = 100, K_e = 0` is the right operating point in Table 2:**
  * Thirsty walks pass cleanly for all three bodies (`0.834 / 0.714 / 0.960` against the `0.25` floor).
  * Needy brawling collapses from `0.07–0.41` down to **`0.000–0.004`** across both thirst and hunger (an order of magnitude below the `0.05` floor, which should also remove the `340 s` brawl-inflated turns).
  * Sated wait stays `0.995–0.998` (well above `0.97`).
  * **Why not `K_r = 300`:** Table 2 shows Body A's `hunger: brawl` jumping `20×` (`0.004 -> 0.085`) at `K_r = 300, K_e = 0` — meaning `K_r = 300` begins amplifying tiny noisy positive `wm` hunger residuals on `strike`. `K_r = 100` stays cleanly below that noise floor.
  * **Body A's slow hunger walk (`0.002`):** Accepted and stated upfront as a carried-weight finding of the inn-trained 1-step model (not an effort-form defect). Per `lab/mindL/PASS_RULE_MVP1.txt:24`, `M1 LOSS` is gated on death and critical thirst (`deficit_pct >= 5.0`), while hunger is a reading, and online learning + `watch_icpt` remain active during the run.
* **Why not `(ii)` or `(iii)`:**
  * `(ii)` leaves high needy violence (`0.07–0.41`) polluting `T-DEAD`, `T-WASTE`, and wall-clock time (`340 s` turns).
  * `(iii)` adds another inn-specific patch to `B3U` right when Process Upgrade 3 commits us to stopping `B3U` patching and carrying true exploration + multi-step planning into **Mind v2**.

---

## 2. Question 2 (`T-GAIN` and the `fresh` arm): **Demote `T-GAIN` to `NOT TESTED / READING ONLY`; judge MVP-1 on `T-DEAD` + `T-WASTE` (`carried` vs. `rules`)**

* **Why `T-GAIN` must NOT remain a gate against `fresh` under `K_e = 0`:**
  * With `K_e = 0` and empty weights (`R = 0`), a fresh learner faces `effort(walk) = -1.89` vs `wait = 0.0` at `tau = 0.11`, giving `p(walk to jug) ≈ exp(-17.1) ≈ 3.5e-8` (Table 2: `0 / 0 / 0`).
  * Scoring `T1(carried) < T1(fresh)` as a passing transfer gate when `fresh` is mathematically paralyzed by the effort wall would be an unfair/trivial test, not genuine evidence of transfer over learning-from-scratch.
* **Clean pre-registered framing for the dated addendum (before any judged seed):**
  * **Active MVP-1 verdict gates:** **`T-DEAD`** and **`T-WASTE`** (both water and food) comparing **`carried` vs. `rules`** — testing honestly whether the inn-grown `B3U` weights transfer into real 3D voxel physics without dying, wasting, or brawling.
  * **`T-GAIN` (carried vs. fresh):** Explicitly recorded as **`NOT TESTED (READING ONLY)`** in the dated addendum prior to launch, with the exact mechanical reason stated (under `K_e = 0`, an uninitialized 1-step mind with `R = 0` cannot explore walks past innate effort; under `K_e > 0`, drive-easing makes it brawl as fast as it walks).
  * **`fresh` compute budget:** Report `fresh` as a reading only. If the seed-10 timing day shows `fresh` is cheap (since paralyzed waiting folds fast!), running it across the judged seeds as a reading is fine; if it costs significant wall time, restrict `fresh` to a small fixed confirmation subset (e.g., 3 seeds, named in the addendum before launch) rather than burning compute on 15 paralyzed seeds.
  * Carry the true **fresh-vs-carried transfer and intrinsic exploration test** into **Mind v2**.

---

## 3. Question 3 (Timing day & run size): **Agree 100%**

Proceed in this exact order:
1. Land the `(i)` form change (`K_r = 100, K_e = 0`, explicit `R = np.maximum(0.0, R)` clamp, negative-`R` unit test, and updated real-room gate tests in `lab/mindL/test_mvp1_effort.py`).
2. Run the full timing day on **seed 10** (wall time should drop sharply now that needy brawling is eliminated).
3. Write the single dated addendum **before** any judged seed (`11..25`) locking:
   * the final per-option effort formula (`K_r = 100, K_e = 0`, exact `R` definition and `max(0.0, R)` clamp),
   * the upfront limits (Body A's weak carried hunger relief; `fresh` paralyzed at `R = 0`),
   * the `T-GAIN -> NOT TESTED / READING ONLY` framing (`T-DEAD` + `T-WASTE` carried vs. rules as the active MVP-1 verdict),
   * the exact run size (seeds, days, parallel workers, and `fresh` reading seed list) chosen from the seed-10 timing day.
4. Launch MVP-1.
