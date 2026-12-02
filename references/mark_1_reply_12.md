# Reviewer Reply 12: Audit of `build-map.md`, `magic-level1-sheet.md` (v1.5), and Decision O1

2026-12-02. Reviews the untracked/updated `docs/build-map.md`, `docs/magic-level1-sheet.md` (v1.5), `docs/magic-level1-notes.md`, `lab/magicL/l1_windows.py`, and Owner Decision O1.

---

## 1. Audit of `docs/build-map.md`

Overall: very strong — clean single-page tracking across Engine (E1–E33), Mind (N1–N28), Magic (G1–G27), and Interfaces (I1–I10), with an enforceable Standing Rule.

Three items to fix:
1. **Stale Row G16 (`docs/build-map.md:118`):** Still describes v1.1 (`FAILED`, `41 tests`, empty `e_1` window). Update to v1.5 and run 2 (`69 tests`, open window).
2. **Contradiction on the 67-min loop run:** Row N8 (`:73`) and Open Items (`:173`) still state `full_rec` is waiting for owner go, contradicting Row N15 (`:80`) which records that Reply 10 dropped it.
3. **Open Item #3 (`:158`) should be scheduled, not parked:** `RuntimeWarning: invalid value encountered in power` at `src/voxel/layer_laws.py:879` (`((T_C + 273.15)/293) ** 1.7`) means some world hit **below absolute zero (`< -273.15 °C`)** — likely fallout from removing the 0 °C floor in Batch 3c without a physical 0 K guard. Trace and fix it before it silently corrupts a climate/cold run.

---

## 2. Audit of `docs/magic-level1-sheet.md` (v1.5) & `lab/magicL/l1_windows.py`

Overall: a major leap forward. Compressing ~450 KB of scattered prose into a 140-line contract with L1–L3 conservation laws, exact charge continuity (`IR2`), a thermodynamically consistent saturating store law (`T5`/`IR5`), 4 explicit ports (`P1–P4` + `I1b`), and exact `MATREC` columns is genuinely solid. The sceptic rounds caught real physics defects (unbounded T4/T6, gauge-breaking normal-carrier $A_M^2$, and IR5's unbounded write target).

Three catches before freezing v1.5:
1. **10× mismatch on `A4` between the sheet and `l1_windows.py`:**
   - `docs/magic-level1-sheet.md:116` and `docs/magic-level1-notes.md:331` set `A4` (`omega_0,air / omega_bot`) to **`3.8e-3`** (referenced to `f_bot = 1 MHz`).
   - `lab/magicL/l1_windows.py:188,205` still hardcode the stale pick **`3.7e-4`** (from when it was divided by `f_cast_ref = 100 MHz`), and `O6(b)` / `O6(c)` are similarly out of sync (`0.021` vs `0.21`, `2.1e-5` vs `6.7e-5`). Re-sync `l1_windows.py` and re-run its tests before committing v1.5.
2. **Numerical `0/0` in `IR2` when `n_s = 0` (`docs/magic-level1-sheet.md:72`):**
   - `mu_p = Re(psi* dF_C/dpsi*) / n_s` is `0/0` above `T_pair` where `psi = 0`. Keep `n_s * mu_p = Re(psi* dF_C/dpsi*)` un-divided in the implementation (and note it on the sheet) so `S_n` and `Q` vanish smoothly as `psi -> 0`.
3. **Freeze prose at v1.5 and move to code:**
   - Five prose rounds have done their job. Once O1–O7 are settled and `l1_windows.py` is synced, freeze v1.5 and immediately start **M-Lab 2 (`l1_toy.py`)** so executable G2/closure tests do the remaining verification.

---

## 3. Decision O1: How Much Energy a Gem Holds (`e_1` and `r`)

### A. Physics Flaw in the C146 Ceiling (`e_1 * r * 1,000 kg <= 1 GJ`)
The argument against Option (b) (*"a lightning strike on a 1-tonne ore deposit becomes a bomb bigger than the bolt"*) contradicts two rules already on the sheet:

1. **Conservation of energy (A3) + O5:** A 1 GJ lightning bolt cannot inject more than 1 GJ into a deposit — and under **O5(b)** (`k_x g_M <= 1e-2`), a 1 GJ lightning bolt pumps **at most 100 kJ** into the magic field (10,000× less than 1 GJ). Lightning can **never** charge a 1-tonne deposit into a `> 1 GJ` bomb regardless of `e_1`.
2. **Polycrystalline raw ore ≠ single-crystal gem (A2 / D4):** A 1-tonne underground ore seam is polycrystalline, impure, randomly oriented, and fractured along grain boundaries. Under A2/D4, its net coherent alignment is near zero and it leaks/fractures far below a cut monocrystal gem. Meanwhile, a human caster (~10 MJ/day total metabolism) charging 1 tonne to 1 GJ would need **100+ person-days** with zero leak — an intentional industrial arsenal (like stockpiling 1 tonne of gunpowder), not an accidental natural hazard.

**Consequence:** Geology does **not** need to be artificially capped at `< 250 kg` pockets to allow higher `e_1`. Fix C146 in `l1_windows.py` to distinguish polycrystalline ore from cut monocrystal gems, and bound natural lightning charging by O5's actual bolt pump (`<= 100 kJ`).

### B. Hidden Conflict Between O1(a) and O3 (Q12's 30 kJ Burst)
- In `docs/magic-level1-notes.md:311-315` (**O3**), Q12 asks for a **30 kJ burst** (thrown-rock scale), and O3(b) concludes that a body alone takes ~30 s so *"instant effects need a store."*
- Under O1(a) (`e_1 = 3.7e4 J/kg`), a 0.1 kg palm-sized gem holds only **3.7 kJ** — **8× too small** for a single Q12 burst (requiring an 0.8 kg stone just to store one shove).

### C. Recommendation for O1
Once the artificial 1-tonne lightning-bomb bound is corrected, O1 is a pure world-feel dial:
- **Keep `(a)` (`~3.7–10 × 10^4 J/kg`, 3.7–10 kJ per 0.1 kg gem)** only if the owner specifically wants pocket gems to be tiny triggers (light kindling, never power a 30 kJ shove or boil a cup of water).
- **Recommended pick — middle of `(a)` and `(b)`: `e_1 ≈ 3–5 × 10^5 J/kg` (30–50 kJ per 0.1 kg gem), `r ≈ 4` (cracks at ~120–200 kJ), with NO artificial ore-deposit size cap:**
  - A palm-sized 0.1 kg gem holds **one Q12 burst (30–50 kJ)**, making O1 and O3 mutually consistent.
  - It remains **~10× weaker than TNT** (`4.6 MJ/kg`), **~30× weaker than wood** (`16 MJ/kg`), and **~10,000× weaker than a fireball** (`C26: 900 MJ`), so **C10 still holds completely** (fireballs must burn world fuel, never gem energy).
  - Under `T5`, ambient planetary and regional fields still reach only `s ~ 10^-8` to `10^-4`, so charging still strictly requires paid work (caster, machine, or lightning).
