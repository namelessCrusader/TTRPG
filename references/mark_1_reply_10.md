# Reviewer Reply 10: Code Audit & Answers to `docs/review-context-3.md`

2026-12-02. This replies to `docs/review-context-3.md` (and audits the live uncommitted engine tree, Mind Lab B3 commit `404261c`, and Magic Lab L0/L1 commit `440968b` directly against the code).

Discipline on pre-registered pass rules and honest reporting is strong. However, auditing the actual code surfaced **real correctness bugs** in both the engine and Mind Lab B3, a **periodic-torus physics error** in `PASS_RULE_L1.txt`, and several **efficiency and scope issues** that should be fixed before any new building.

---

## Part I. Direct Code Audit Findings (Correctness & Efficiency)

### 1. Engine Track (Uncommitted Wave 15 Batch 3 + F1–F4)

#### A. Real Correctness Bugs Behind the 16 Red Tests
The 16 failing tests are **not** merely stale expectations; at least three real physics/ledger bugs were introduced in Batch 3:

1. **`matter_change` `book_mass=True` default corrupts `w.gone` on internal species conversions**
   - **Where:** `src/voxel/heat.py:2870-2872` (`_law_melt` melting), `src/voxel/heat.py:2891-2893` (`_law_melt` freezing), and `src/voxel/heat.py:2511-2521` (`_law_burn` charring).
   - **Bug:** All four call `_MC.matter_change(...)` without passing `book_mass=False` (note that `src/voxel/heat.py:2528` for `"burns out"` *did* pass `book_mass=False`, confirming the omission was accidental). Because `src/voxel/matterchange.py:132-136` books every signed solid/fluid delta to `w.gone` when `book_mass=True`, melting 100 g of `IRON` into `MIRON` adds `+100` to `w.gone[IRON]` and `-100/rho` to `w.gone[("fluid", MIRON)]`. Since `src/voxel/ledgers.py:188-218` sums `w.gone` into `total_mass()` and `total_fluid()`, `total_fluid(MIRON)` cancels out to `0.0` while `total_mass(IRON)` stays inflated.
   - **Impact:** Directly causes both `test_mpm_seam.py::test_MELTING_A_DRAWN_IRON_CELL_KEEPS_THE_IRON` failures, and silently corrupts `total_mass(WOOD)` and `total_mass(CHAR)` whenever wood chars.
   - **Fix:** Pass `book_mass=False` on all internal phase/species conversions (`melts`, `sets`, `chars`) and verify `total_mass(IRON) + rho * total_fluid(MIRON)` and `total_mass(CHAR)` directly.

2. **`_face_heat` overlay asymmetry silently reverts to legacy constant `H_CONV`**
   - **Where:** `src/voxel/heat.py:412-442`.
   - **Bug:** When `oid == 0` (no face overlay), `_face_heat` calls `_hconv(...)` (the new Churchill–Usagi natural + forced convection law). When `oid != 0` (any face overlay row — series resistance, area factor, or even a default row with `hnat == 0`), it falls back to `hc = hconv` (the old constant `H_CONV = 10` W/m²K).
   - **Impact:** Any surface carrying an overlay silently switches convection laws, breaking physical consistency and directly causing all 10 `tests/test_w13_face_env.py` failures (including `test_an_active_bundle_of_default_rows_gives_the_bits_of_no_bundle`).
   - **Fix:** In the `oid != 0` branch, default `hc` to `_hconv(...)` when `ov[oid, OV_HNAT] <= 0` (only overriding with `hn * dT^(1/4)` when an explicit overlay `hnat > 0` is set), and update the `test_w13_face_env.py` baseline to match the new default convection law + `_relax`.

3. **`matter_change` leaks old heat into newly placed material when `c1 > c0`**
   - **Where:** `src/voxel/matterchange.py:109`, called by `src/voxel/fields.py:415,427` (`fill()`).
   - **Bug:**
     ```python
     E_new = np.where(has, E0 * (np.minimum(c1, c0) / c0s), 0.0) + np.maximum(c1 - c0, 0.0) * d_in + extra
     ```
     This assumes `min(c1, c0)` of the *old* matter stayed in the cell even when `mat0 != mat1` and `t_in=AMBIENT` was explicitly requested. Overwriting a 500 °C wood cell (`c0 = 500`) with 20 °C stone (`c1 = 2000`, `t_in = 20`) leaves all of the wood's heat inside the brand-new stone instead of carrying it away as `fields.py:425` claims.
   - **Fix:** Distinguish *in-place modification/addition* (same material, `keep_frac` of `c0` stays) from *replacement* (`replace=True` or `mat0 != mat1` with explicit `t_in`), where old capacity `c0` leaves with its heat `E0` and new capacity `c1` enters at `t_in`.

4. **Remaining 4 red tests (wiring drift from Batch 3):**
   - `test_w13_cross.py`: `gas_ke_J` writer `gasflow` is not declared in `tools/w13_manifest.py`.
   - `test_w13_mixins.py`: `OutsideMixin` was moved into `World.__mro__` (`src/voxel/sim.py`), so `type("Cold", (OutsideMixin, World), {})` raises a Python MRO `TypeError`.
   - `test_w13_snapshot.py` & `test_w13_probes_smoke.py`: new instance attributes and changed defaults need syncing with `ALLOWED_NEW` and probe expectations.

#### B. Engine Efficiency & Design Improvements
- **Root cause of F4 `float64`'s `+16%` idle cost (`22.35 ms -> 26.01 ms`):**
  - `_matter_scan` / `_same_as_key` (`src/voxel/fields.py:152-160`) keeps a full shadow copy of `(mat, smass, fl, fvol)` and diffs all 1.6M cells byte-by-byte. Promoting `smass` and `fvol` to `float64` increased that scan from 32 MB to **57.6 MB per scan** (+80% memory traffic) and added **~51 MB RAM per world**, while `_cap_of` (`src/voxel/fields.py:87-89`) computes full `float64` temporaries only to downcast back to `float32`.
  - **What to do differently:** Keep `float64` (no dual `float32` path), and **eliminate `_matter_scan` and its shadow arrays completely** in the performance lane by bumping a dirty version counter + brick bitmap inside `matter_change` and the few remaining writers (`mixtable`, `fluids`). That wins back far more than `+16%` and reclaims ~51 MB/world.
- **Gravitational PE as a state function rather than a per-person wallet (`p["_pe_J"]`):**
  - F2 (`src/voxel/pathlaw.py:436-445`, `src/voxel/hands.py:741-754`) pools both body-climb PE and held-object PE into one scalar `p["_pe_J"]` on the person. Dropping or handing off a crate breaks the link with `work_out`, and climbing down after lifting a crate drains crate PE through the person's feet.
  - **What to do differently:** In the next ledger cleanup, compute gravitational PE as a **state function of matter height** ($U_g = \sum m_i g z_i$ over lattice/bodies/MPM) in `total_energy()` — or at minimum separate body PE from held-object PE.
- **Stiff explicit Python diffusion loop (`src/voxel/fick_solids.py:69-108`):**
  - `diffuse()` runs an explicit Euler loop in Python up to `MAX_SUB = 50000` calling `np.bincount` per species per substep, and silently truncates (`short_s`) when stiffness exceeds 50k steps.
  - **What to do differently:** Replace with a single sparse **Backward Euler** solve `(I + dt * L) c_new = c_old` (unconditionally stable M-matrix, exact mass conservation, preserves maximum principle, zero `short_s` truncation) or a Numba kernel.

---

### 2. Mind Lab Stage B3 (`lab/mindL/`): Three Bugs Causing the Hunger/Depletion Regression

In B3 (`lab/results/mindL6/B3/report.md`), dead share fell from `0.267 -> 0.019`, **but `X1` (turns at the hunger cap) worsened dramatically compared to even the broken B2 `full` arm**:
- `rules`: `47.2`
- `full (B2, tau=0.01, no fixes)`: `58.0`
- `fixed (B3)`: `79.0` (**+21.0 worse than `full`**)
- `fixed_nocn (B3)`: `89.2` (**+31.2 worse than `full`**)

Inspecting `lab/mindL/mind.py` and `lab/world2/world.py` pinpoints **three concrete bugs** in F2, F3, and F4 that left thirst healthy while degrading hunger:

1. **Bug in F3 (`_see`) wipes kitchen food confidence to `0.0` right after eating or whenever the cook steps out**
   - **Where:** `lab/mindL/mind.py:314-324` interacting with `lab/world2/world.py:1079,1343-1352`.
   - **Bug:** Under `field`, `eat` is removed from `opts` whenever `p.hunger <= self.full` (`0.25`), and `buy`/`work` disappear whenever the pot-holder steps out of the room. `_see()` treats *every* remembered act absent from `opts` as negative world evidence (`cf[k] = (0.0, now)`, recovering toward `0.05` with a 2-night half-life!).
   - **Why thirst didn't break:** Water sources are fixed in place and `drink` is *never* gated off `opts` by `p.thirst` (`world.py:1103-1106`). So F3 never blanks water, but constantly blanks kitchen food to ~0 confidence!
   - **Fix:** Only apply negative evidence when a **room fixture/resource** is actually missing — never when an act is suppressed by the agent's own internal precondition (satiety) or belongs to a mobile person rather than the room.

2. **Bug in F2 (`f2_max = 1.0`) prevents upward rescaling of remembered hunger**
   - **Where:** `lab/mindL/mind.py:371`.
   - **Bug:** `scale[r] = np.clip(float(raw[col]) / max(float(x[2]), 0.1), 0.0, 1.0)`. If an agent remembers `eat`/`buy`/`work` while moderately hungry (`own = 0.25`) and is later starving (`raw[col] = 1.0`), clipping the ratio at `1.0` leaves `Z[r, k] = 0.25` instead of `1.0`, systematically undervaluing food in other rooms.
   - **Fix:** `_remember()` (`mind.py:342-347`) already verified `abs(raw[col] - own) < 1e-6`, meaning `Z[r, k]` literally *was* `raw[col]`. Drop the ratio rescaling completely and **assign `Z[r, k] = raw[col]` directly**. That removes both the old `4.0x` inflation and the `1.0` underestimation bug.

3. **Bug in F4 (fixed constant `tau = 0.08-0.12`) drowns out moderate hunger**
   - **Where:** `lab/mindL/mind.py:249,536`.
   - **Bug:** At `hunger = 0.5-0.7`, the convex drive drop `D(now) - D(after)` is only `~0.12-0.20`. At constant `tau = 0.10`, a `0.15` drop is only `1.5 * tau` against ~20 competing zero-score options (`exp(1.5) / (exp(1.5) + 20) ≈ 18%`), so agents waste turns praising/waiting/walking until hunger pins at `1.0`. Thirst survived only because its 5-day reserve drives `WATER_RUNGS` up to `felt = 1.5-2.0`, overpowering `tau = 0.10`.
   - **Fix:** Implement **drive-adaptive temperature** (`tau_eff = tau / (1 + k * D(e))` — exploratory when calm, sharp focus as `D` rises), as originally suggested in `mark_1_reply_9-com.md`.

4. **Efficiency:** Run the 15 independent seeds in **parallel across CPU cores** (`ProcessPoolExecutor` / `xargs -P`) instead of serially on 1 core — cutting a 67-minute run to ~8–10 minutes.

---

### 3. Magic Lab (L0 & L1): Scope, Physics & Implementation Audit

1. **Scope / Efficiency Check: Do not run standalone L1 QMC just to rediscover a 2012 paper**
   - That pyrochlore ring-exchange QSI ($H = -g \sum U + V \sum P$) has a gapless U(1) photon with $c \propto \sqrt{1 - V/g}$ is already established (Hermele–Fisher–Balents 2004; Shannon et al. 2012, PRL 108, 067204; Benton et al. 2012).
   - Ordinary $c$ and $e$ are unit-setting scales, **not** dimensionless engine exports. As `review-context-3.md` §4 rightly admits, nothing yet ties L1 to an engine constant.
   - **What to do differently:** Do **not** invest days and multi-hour compute runs into a standalone 1-copy L1 SSE + GFMC suite before the Level 1 Target Sheet exists. Only build the SSE solver when it is designed directly for **L2** (two coupled copies + charge-2 Higgs condensate, where dimensionless ratios like $c_M/c$ and screening length actually feed Level 1), using a quick 1-copy $V=0$ point solely as a unit test of the L2 code.

2. **Real Physics Bug in `lab/magicL/PASS_RULE_L1.txt` item (d) (Coulomb fit on a periodic $L = 6$ torus):**
   - Fitting $E(r) \propto r^{-p}$ for $r < L/2 = 3$ leaves only **two integer separations** ($r = 1, 2$), and periodic image charges distort $E(r)$ by 30–50% even for an *exact* continuum Maxwell field (by symmetry, $E(L/2) = 0$).
   - **Fix:** Fit against the **exact periodic lattice Coulomb Green's function** (Ewald sum) or measure $G(\mathbf{k}) \propto 1/\hat{k}^2$ in momentum space, where periodic images vanish analytically.

3. **Algorithmic Efficiency (`L1_DESIGN.md` & `PASS_RULE_L1.txt` item (b)):**
   - Measuring $S_B(k)$ where $B_h = \frac{1}{2i}(U_h - U_h^\dagger)$ is **off-diagonal** in the $S^z$ basis and far noisier/harder in SSE than measuring $S_E(\mathbf{k}, \tau)$ (diagonal). At low $T$, $S_E(\mathbf{k}, \tau) \propto \frac{k}{g_E} e^{-c k \tau}$ already yields both $\omega(k) = c k$ and stiffness cleanly without needing $S_B(k)$.

4. **Code & Memory Nits in `lab/magicL/qsi_ed.py`:**
   - Lines `398-399`: `if len(b) == 1 and V * nflip[b[0]] > 0 and best is not None: pass` is dead code (missing `continue`).
   - The 64-site 800 MB OOM was caused by `int64` COO/CSR indices + `float64` ones (~60 B/nnz) plus holding all 2.89M states and `(2.89M, 3)` `int64` windings in RAM at once; using `int32` indices + `float32`/bool adjacency cuts peak memory ~3–4×.

---

## Part II. Direct Answers to Questions 1–7 (`docs/review-context-3.md` §6)

1. **The reconciliation:**
   - **Yes — strongly endorsed.** Freeze all new magic lab runs and new mind features until:
     1. The 16 red engine tests (including the real `matter_change` and `_face_heat` bugs above) are fixed and `base27` is committed cleanly (also clean stray root files `lane.lock`, `mind`, `python3`).
     2. **Level 1 Magic Target Sheet v1** is written. Minimum required before L1/L2 or M1 starts: (a) the exact macroscopic PDE/field equations to be stepped on the 5 cm voxel grid, (b) the conserved ledger terms and force/heat ports (`deposit`, `matter_change`, force port), (c) a table of every dimensionless constant entering `src/voxel` mapped to its provisional value, the specific lab step (L2/L3/etc.) that measures it, and the cases it decides — **cutting any lab step that exports no engine constant**.
     3. The cross-track build map and track interfaces (`magic <-> engine`, `mind <-> engine`, `magic <-> mind`) are recorded.

2. **The minds' economy gap (`X1 = 79` vs `47`):**
   - **None of the four new mechanisms yet.** Fix the three bugs in B3 first:
     1. **F3 (`_see`):** stop zeroing food confidence when `eat` is satiety-gated or the cook steps out;
     2. **F2 (`relief_at`):** replace `clip(raw/own, 0, 1)` with direct `Z[r, k] = raw[col]`;
     3. **F4 (`tau`):** make `tau` drive-adaptive (`tau_eff = tau / (1 + k * D(e))`) instead of flat `0.08–0.12`.
   - Only if depletion still loses to rules *after* those three bugs are fixed should you test k-step world-model rollouts.

3. **The next mind step & the 67-minute loop check (L):**
   - **Close B-DEP first** via the F2/F3/F4 bug fixes above (fast, decisive, cleans the foundation before adding traces/loss asymmetry/rollouts).
   - **Do NOT run the 67-minute `full_rec` loop check (L).** Measuring reversals on a superseded broken baseline wastes an hour and changes no decision. Parallelize future B3 runs across CPU cores.

4. **The mind's road to the voxel world:**
   - Your proposed **MVP-1 single-household voxel transfer test** is the right smallest step: one voxel room, 2–3 bodies, 1 water source, 1 food source, 1 illness/wound, running the *actual* `lab/mindL` learner wired through `src/voxel/mindlink.py` against the rules baseline. Do not let `lab/mindL` and `src/mind` keep diverging as separate codebases.

5. **L1 Part B:**
   - **Defer standalone L1 Part B** until the Level 1 Target Sheet exists, then design the SSE code directly for **L2** (two coupled branches + charge-2 Higgs), using 1-copy $V=0$ as its validation test.
   - **SSE updates:** Yes, winding-changing loop/worm moves are necessary for ergodicity (plaquette flips freeze in winding sectors).
   - **Cleanest $V/g$ and $k$ points:** Stay in the middle of the U(1) Coulomb liquid away from both the negative-$V$ ordering transition and the RK softening limit — e.g. $V/g \in \{0.0, 0.4, 0.7\}$ at $L = 4, 6$ along $[001]$ and $[110]$ with $n = 1, 2$ — measuring diagonal $S_E(\mathbf{k}, \tau)$ and fitting Coulomb against the **periodic lattice Green's function** (not raw $r^{-p}$).
   - **Nonzero-winding ground states on 16 and 32 sites:** Expected finite-size artifact, not a code bug. Any axis with $L_\alpha = 1$ has torus circumference **4 diamond bonds < 6-bond hexagon length**, which is why ground states sit at `(2,0,0)` on `(1,1,1)` and `(0,4,0)` on `(2,1,1)` (strictly along $L=1$ axes, never along $L_x=2$). Note that `(2,2,1)` still has $L_z=1$, so restricting `(2,2,1)` to $W=(0,0,0)$ did not prove $(0,0,0)$ is its global ground sector. At $L \ge 3$ (circumference $\ge 12$), this artifact disappears.

6. **The engine's two small calls:**
   - **Fire test (F1):** Keep **both** — the 17% cut at 10 s as the passing guard *and* "halves within 30 s" as a strict `xfail` naming the fluid law's missing cling/soak.
   - **Brine fact (F4):** **Yes**, redefine `energy_drift_rel` as drift relative to energy injected and re-record.

7. **`float64`'s `+16%` cost:**
   - **Accept `float64` (do not keep a dual `float32` path).** The `+16%` is overwhelmingly `_matter_scan`'s 57.6 MB shadow-array comparison; deleting `_matter_scan` via dirty version counters + brick bitmaps in the performance lane will more than pay it back and save ~51 MB/world.

---

## Part III. Process Fix (Prevent Future Red Trees)

Running 5,332 tests serially under a lock took **1 h 12 min**, which is the structural reason Batch 3 merged without a full-suite run and sat red undetected. Before starting the performance lane:
1. Enable parallel test execution (`pytest -n auto` via `pytest-xdist`), and separate fast unit/invariant tests (< 30 s) from slow realism/fuzzer/golden runs (`-m slow`) so a full-suite check takes ~5–10 minutes instead of 72 minutes.
2. Keep commits small and per-lane (do not accumulate 76 modified + 19 untracked files uncommitted across multiple waves).
