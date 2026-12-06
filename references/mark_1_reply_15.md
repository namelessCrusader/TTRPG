# Reviewer Reply 15: Audit of `docs/review-context-6.md`, Code Catches, Answers to Q1–Q10, and Next TODOs

2026-12-05. Replies to `docs/review-context-6.md` (`b091482`) after auditing commits `544cffd`, `43d4523`, `46d926c`, `21d9b1f`, `d4d99cc`, `a76079b`, and `ee05b9a` directly against the source files and lab reports (`src/voxel/bricks.py`, `src/voxel/lazylaws.py`, `src/voxel/outside_world.py`, `src/voxel/persons.py`, `src/voxel/physiology.py`, `src/voxel/matbeam.py`, `src/voxel/digestion.py`, `src/voxel/bodyheat.py`, `src/mind/seam.py`, `src/mind/data/verbs.yaml`, `lab/mindL/seam_adapter.py`, `lab/mindL/PASS_RULE_MVP1.txt`, `lab/mindL/b3u.py`, `lab/mindL/reader.py`, `lab/results/mindL6/B3U/report.md`, `lab/results/magicL/M3/3b_report.md`, `lab/results/magicL/M3/3a_STATUS.md`, `lab/magicL/l1_toy.py`, `docs/magic-level1-sheet.md`, `docs/m1-contact-gem-spec.md`, `docs/mvp1-room-spec.md`, `docs/build-map.md`).

---

## 1. Verification & Concrete Code Catches

Every major claim in `docs/review-context-6.md` verifies cleanly against the committed code:
- **Engine (`544cffd`, `ee05b9a`):** Both Reply 14 `bricks.py` fixes landed cleanly (`_ident` uses `weakref.ref` + shape + dtype; `_rest_key` uses O(1) weakref identity on the read-only climate `rest_e` array and private copy-compare only for writable arrays). Slice 7's vectorization in `src/voxel/matbeam.py:188-242` (`_build_run` unregistered fast path and `_column_stacks`) is mathematically identical to the old loops (`_stack_up` exits immediately when `eid <= 0 or not registered`). Idle tick fell to **3.8 ms indoors / 3.9 ms climate** with bit-exact goldens and 303 MB RSS.
- **Mind (`43d4523`, `46d926c`, `21d9b1f`):** `B3U` (`lab/results/mindL6/B3U/report.md`) confirmed intercept-only watch updates cleanly (`wait` `-0.0008`, `gossip` `-0.0081`, 0 deaths of 42). `src/mind/seam.py` leaves `DecisionRequest` unchanged and imports no `lab` code. Blockers `E35–E39` are real and verified.
- **Magic (`d4d99cc`, `a76079b`):** `M-Lab 3b` (`lab/results/magicL/M3/3b_report.md`) passed Bogomolny, Abrikosov, and London checks with honest deviation disclosure. Errata `v1.5.2` and `docs/m1-contact-gem-spec.md` accurately implement Reply 14.

### Four Code/Design Catches to Fix Before the Next Runs

1. **Engine (`src/voxel/bricks.py:150-154`) — raw `id(...)` address-reuse bug reintroduced in `claim_key`:**
   `claim_key(w)` returns `(b.epoch["matter"], b.body_gen, id(w.mat), id(w.eid), id(w.moving))`. None of those three arrays is strongly referenced by `b.claim`, so freeing and rebinding `w.mat`, `w.eid`, or `w.moving` can reuse an object address and silently serve a stale body claim — the exact bug just fixed in `_ident(a)`. Switch `claim_key` to use `_ident(...)` / `_same_ident(...)`.

2. **Mind MVP-1 (`lab/mindL/seam_adapter.py:42-46` vs `src/mind/data/verbs.yaml`) — silent `T-GAIN` killer on `drink_from`:**
   `lab/mindL/reader.py` (`reader.VERBS`) contains `'drink'` and `'eat'`, **not** `'drink from'`. `lab_option` turns `o.verb.replace("_", " ")` straight into `reader.VI` and returns `None` (unmapped, score `0`) when missing. If the voxel room's jug offers `drink_from` (as `docs/mvp1-room-spec.md:80` mentions), the carried inn weights for `drink` will never fire, silently zeroing transfer on a pure naming mismatch. Wire the voxel room to expose the verb `drink` (either directly on a reachable vessel/jug or via `take` + `drink`) rather than adding a synonym hack in the adapter.

3. **Mind MVP-1 (`docs/mvp1-room-spec.md:34`, `lab/mindL/seam_adapter.py:37,73-86`) — throughput & state-handover checks:**
   - `BodyWorld` (`body_heat` ON) currently adds **+15.5 to +20.5 ms/tick** (`E12`), and `PASS_RULE_MVP1.txt` runs **34 room-days × 15 seeds × 3 arms** (~117M fine ticks/seed if stepped tick-by-tick). Slice 1 must explicitly verify `slowtime.py` shadow folding for `BodyHeat` + `digestion` water/store burn and benchmark **1 room-day wall time** before launching multi-seed runs.
   - Verify `seam_adapter.py` (`concerns=False`, line 37) cleanly loads `B3U`'s `concerns="cn2"` childhood blobs (`b3u.py:29`) without dropping or misaligning weights.
   - Ensure `E36` passes continuous `0..1` `thirst` and `hunger` in `Seen.body` (not coarse `feels` words, which `seam_adapter.py:84-86` flattens to `0.0` / `0.6` and blinds smooth drive-drop learning).

4. **Magic (`lab/magicL/l1_toy.py:307-309`) — Lorentzian linewidth denominator when `omega_r != omega_store`:**
   `gamma_ch(wr, Qch, dels)` uses `(wr / Qch) / (1 + (2 * Qch * dels / wr) ** 2)`. When `omega_r == omega_store` (self-resonant gem) the half-maximum edges match `(f_lo, f_hi)`; when an external cavity has `omega_r != omega_store`, the detuning denominator must use `omega_store` (`2 * Q_ch * dels / omega_store`), not `wr`, for `f_lo` and `f_hi` to remain the true half-maximum edges. Catch this in `M1.0`'s conversion test.

---

## 2. Answers to Questions 1–10 (`docs/review-context-6.md` §5)

1. **`kappa = lambda_L / xi` — Adopt as a Bucket A dial (Type II), window `[1/sqrt(2), 5.0]`, pick `kappa = 2.0`.**
   - **Why Type II is physically required:** D2 (`C154`, `C155`, `CR9`) requires stable, quantized, pinnable flux tubes (Abrikosov vortices) and sharp borders (`CR7`: `<= 4` cells at `n_c = 1`). In Type I (`kappa < 1/sqrt(2)`), isolated flux tubes are thermodynamically unstable — flux enters as macroscopic normal domains at `H_c` and multi-quantum tubes coalesce (`R_W < 1`), making pinned quantized threads unphysical.
   - **Why `kappa = 2.0`:** Strictly Type II (`2.8x` above `1/sqrt(2)`, `H_c1/H_c = 0.549`) and `2.5x` below `5`; at `kappa = 2.0`, `CR7` gives `max(w_psi, lambda_B)/lambda_L = 1.0005` (1 cell wide at `lambda_L = dx = 5 cm`), closing `A10` at its full sheet upper edge `0.05 m` and closing `A6` wide open (`W_nat ~ 1–3` vs `1.34e13`).
   - **Resolves the `R_W` finding:** Clarify in `T7` that in Type II, a `W`-quantum doorway rim is the ground state of **`W` separated single-quantum flux tubes** (not one metastable merged axisymmetric core), so `K_rim = W * eps_1` holds to leading order.

2. **M-Lab 3a — Defer until Slice M5 approaches.**
   - M5 is four magic slices away (`M1 -> M3 -> M2 -> M4 -> M5`), and `3a` unblocks nothing on MVP-1 or `M1–M4`. Keep `lab/results/magicL/M3/3a_STATUS.md` labelled `DEFERRED (until M5 pre-work), D12 UNCLEAR`.
   - **Raising V3 to `rho0/h = 32` when resumed:** **Approved**, via a new dated pre-run rule, *provided* `V3` is first rebuilt on `Box.terms` (the box's actual elastic energy) and still demonstrates clean $O(h^2)$ convergence across grids (`8, 16, 32`).

3. **Engine order — Put `E35–E38` right after the body-family per-writer check (and `claim_key` fix), ahead of magic ports (`E14`).**
   - Idle tick is already 3.8 ms, and MVP-1 (`E21`) is the next D9 milestone and precedes `M1`.
   - **Conditional `E12` gate:** Immediately after `E35–E38` land, benchmark 1 room-day of MVP-1 Slice 1 (`BodyWorld`, 3 bodies, with `slowtime` folding if used). If `bodyheat.py` dominates wall time, land `E12` (body-heat zone masks, also needed for `M2`) right then; otherwise run MVP-1 first and land `E12` before `M2`.

4. **`E38` (thirst and hunger consequences) — Route through `_law_life`'s existing `fit` / brain-O2 perfusion pathway (like `COLD_BAND`), no trope kill-switch.**
   - **Unit check:** `src/voxel/digestion.py:501-504` defines `deficit_pct` as **% of body mass** (not % of TBW — a `1.7x` difference), which already matches clinical dehydration literature.
   - **Dehydration (`DEHYD_BAND` on `deficit_pct`, % body mass):** `3% -> fit 1.0`, `6% -> 0.7`, `9% -> 0.3` (hypovolemic collapse/faint in `_law_life`), `12% -> 0.0` (death). *Research library to card:* Adolph (1947) *Physiology of Man in the Desert*; Sawka et al. (2007) ACSM Position Stand; Cheuvront & Kenefick (2014) *Compr. Physiol.*
   - **Starvation (do NOT gate death on `stores_J == 0` alone):** Track `lean_frac = st["lean_g"] / st["lean0_g"]` (add `lean0_g` at init in `digestion.py`). Ramp `fit`: `0.85 -> 1.0`, `0.70 -> 0.3` (collapse/faint at 30% lean protein loss), `0.60 -> 0.0` (death at ~40% lean protein loss), plus acute hypoglycemic impairment if `unmet_J > 0` persists with depleted glycogen/glucose. *Research library to card:* Cahill (1970) *NEJM*; Keys et al. (1950) *Minnesota Starvation Experiment*; Henry (1990) *Eur. J. Clin. Nutr.*

5. **`E39` (illness needing care) — Run MVP-1 with `T-CARE NOT TESTED`.**
   - Do not build a contrived fever or force a wound-in-a-stone-room (first aid is not a verb `B3U` trained on for care). Keeping `T-CARE NOT TESTED` is honest and keeps MVP-1 cleanly scoped; revisit care once `E22` (healing/infection) lands.

6. **`PASS_RULE_MVP1.txt`'s three choices:**
   - **`LOST`:** Because `E38` will now land *before* MVP-1 runs, revise `PASS_RULE_MVP1.txt` pre-run so `LOST = dead OR dehydration collapse (E38's faint threshold, ~8–9% body mass)` instead of the arbitrary `5.0% (u)` cutoff (at 20 °C rest, a 50–70 kg adult loses ~2.5–3.5% body mass/day without water, so a neglected body actually collapses by day 3 and dies by day 4). Keep `>= 5.0%` as a secondary reading.
   - **`T-WASTE` (weaker form, "not shown worse than rules"):** **Agreed**, with the strong-form interval printed as a reading.
   - **`T-GAIN` over the first 3 room-days:** **Agreed**, with one pre-run power check: in a small ~6–8 option menu, even a random `fresh` mind may hit a single `drink` within ~1 hour, compressing single-hit `T1`. Check `fresh` vs `carried` variance on 1 smoke seed before locking the full run; if single-hit `T1` is compressed/noisy, revise `T1` (dated pre-run) to **excess need-hours** ($\int \max(0, \text{need} - 0.3)\,dt$) over the first 3 room-days.

7. **M1 spec open items (`docs/m1-contact-gem-spec.md:132`):**
   - **Role of `strength` in `(f_lo, f_hi, strength, eta_w)`:** Dimensionless multiplier `strength > 0` on the peak channel rate, $\Gamma_{\text{ch}}(\delta_s) = \text{strength} \cdot \frac{\omega_r / Q_{\text{ch}}}{1 + (2 Q_{\text{ch}} \delta_s / \omega_{\text{store}})^2}$, fixed to `1.0` for all M1 store-coupled lines (zero new dial, reproduces `l1_toy.gamma_ch` verbatim, keeps tuple schema uniform, leaves room for weakly coupled narrow lines in M3/M4).
   - **Pure discharge (leg 2 draws nothing):** Defined strictly by **`Wd_offer == 0`** (resonator idle / zero-power impulse trigger), matching `l1_toy.reverse_store(s, 0.0, ...)`. Never rely on detuning (a Lorentzian tail is always nonzero).
   - **Line-to-resonance conversion test:** **Approved** for `M1.0` — verify `omega_store = pi * (f_lo + f_hi)`, `Q_ch = (f_lo + f_hi) / (2 * (f_hi - f_lo))`, **and** verify `gamma_ch(2*pi*f_lo) == gamma_ch(2*pi*f_hi) == 0.5 * gamma_ch(omega_store)` even when `omega_r != omega_store` (Catch 4).
   - `OQ-M1-1` (`eta_b = 0.41` for the scripted inanimate source) and `OQ-M1-3` (tick-resolution erasure for M1) are both approved.

8. **Engine guards:**
   - **Body-family per-writer check:** **Build now** (together with the `bricks.claim_key` `_ident` fix). Small scope, closes Slice 6's sceptic finding, protects MVP-1.
   - **Dynamic per-writer check for E and gas:** **Defer until after MVP-1, right before M1 starts** (the exact moment M1 adds new `E` writers via P1 `deposit`).

9. **Slice 7:**
   - **Accept the exact vectorization** in place of per-cluster crops (verified bit-exact, `-37%` roof cost, zero correctness risk).
   - **Do NOT pursue cached extraction (`E13`) now.** Idle ticks never run it, and active fire/collapse scenes churn temperature/damage/fill continuously. Leave `E13` deferred unless profiling an actual collapse scenario later demands it.

10. **`3b` rule deviations and Level 1 findings:**
    - **Accept all three disclosed deviations:** `A4` (`0.5832` is strictly the $\kappa \to \infty$ Pitaevskii–Gross asymptote, not $\kappa = 20$); `A6` ($\sigma(\kappa) = \frac{2\sqrt{2}}{3} - c\sqrt{\kappa}$ is the true non-analytic small-$\kappa$ GL asymptotic form; polynomial in $\kappa$ was the wrong basis); `A7` (rule text sign typo). Keep `CR9` hole pinning marked `UNCLEAR` and do not spend compute fixing it until M5/M7.
    - **Accept `F-D1`, `F-D3`, `F-D5`, `F-D6` for errata `v1.5.3`:** close `F-D3` now with `kappa = 2.0` + the `T7` separated-tubes clarification; fold `F-D1` (general 4th-order $Q$-invariant) and `F-D5` ($\xi$ softening near $T_{\text{pair}}$ guarded by $n_s \ge n_{s0}/2$) into the erratum; log `F-D6` (missing Leslie–Ericksen / Beris–Edwards flow-alignment for C149 ley lines) as an explicit M5 open item.

---

## 3. Prioritized Next TODOs

1. **Engine guard closure:** Fix `bricks.claim_key` (`src/voxel/bricks.py:154`) to use `_ident(...)` instead of raw `id(...)`, and land the body-family per-writer check.
2. **MVP-1 blockers (`E35–E38`):** Research library cards `E38` dehydration/starvation sources; land `E35` (`eat`/`drink` voxel rows using verb `drink`, not `drink_from`), `E36` (continuous `0..1` `thirst`/`hunger` in `Seen.body`), `E37` (atomic conserved vessel/stock-to-mouth act), and `E38` (`DEHYD_BAND` + `lean_frac` in `_law_life`).
3. **MVP-1 Slice 1 & throughput check:** Update `PASS_RULE_MVP1.txt` pre-run (`LOST` tied to `E38` collapse; smoke-check `T1` statistical power), verify `B3U` `cn2` blob loading into `seam_adapter`, and benchmark 1 room-day of `BodyWorld` (+ `slowtime` folding) to decide whether `E12` (body-heat zone masks) runs before or after the 15-seed MVP-1 run.
4. **Magic erratum `v1.5.3` (no lab compute):** Adopt `kappa = 2.0` (`[1/sqrt(2), 5.0]`), run window solver run 11 to close `A6` and `A10`, fold `F-D1`/`F-D5`/`F-D6` + `T7` separated-tubes note, lock Q7 answers into `docs/m1-contact-gem-spec.md`, and fix `gamma_ch` `omega_store` denominator in `lab/magicL/l1_toy.py`. Leave `M-Lab 3a` and `CR9` holes deferred.
5. **After MVP-1:** Dynamic per-writer check for `E`/gas → magic ports (`E14`: P1 `store=`, P2, P3) → Slice `M1` contact gem.
