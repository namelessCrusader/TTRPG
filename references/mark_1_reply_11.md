# Reviewer Reply 11: Magic Scoping Pivot — Level 1 as Constitution, Constant Windows, and the Focused `lab/magicL` Roadmap

2026-12-02. Follow-up to `references/mark_1_reply_10.md` after owner discussion on magic scoping, Level 0 vs. Level 1, how the ~10 engine constants are determined, and where `lab/magicL` should spend its compute.

---

## 1. Constitution Change: Shift the Golden Verification Loop from Level 0 to Level 1

**Old rule (superseded):**
> *"Any failure is fixed at Level 0, never by patching Level 1."*

**New rule (adopted):**
> **Any failure in the engine (Level 2 / `src/voxel`) is fixed in the Level 1 effective theory (its GENERIC energy functional $E$, dissipation operator $M$, or couplings) — never by an ad-hoc act or trope patch in `src/voxel`. Level 0 is the UV consistency ontology (symmetries, charge quantization, exchange symmetry, topological invariants), not a blocking derivation gate.**

**What this keeps and what it drops:**
- **Kept:** 100% of the anti-hack discipline (no spell/trope special cases in `src/voxel`, strict GENERIC energy/entropy bookkeeping, guardrails G1–G7, case bank C1–C197, and the impossible-combinations log).
- **Postulated as UV axioms (taken from existing literature / world design, no standalone simulation required):**
  - Ordinary physics exists (ordinary photon, spin-1/2 fermions, heavy nuclei, static gravity) — **L1 (standalone 1-branch QSI photon)** is taken from existing work (Hermele–Fisher–Balents 2004; Shannon et al. 2012, PRL 108, 067204; Benton et al. 2012) and **L6 (linearized gravity / emergent fermions & nuclei)** are parked as non-blocking UV notes.
  - The magic substrate adds an exchange-partner U(1) branch, a charge-2 condensate, a chiral orientational sector, and a local handle-surgery move.

---

## 2. How the ~10 Engine Constants Are Actually Determined (Three Buckets)

Do **not** treat all ~10 engine constants (`docs/mark1-record.md` §11.5) as outputs of Level 0. Split them explicitly on the Level 1 Target Sheet into three buckets:

| Bucket | Constants | Source / Calibration Method |
|---|---|---|
| **A. World-scale dials** *(free parameters of the universe; Level 0 cannot fix them)* | Magic coupling strength, gem/carrier energy-density cap, body/brain power cap, air cutoff / bandwidth, surgery activation threshold | **Inverse constraint solving (windowing):** Bound each dial from *below* by human-scale usability (C1–C197: contact gem lights wood in seconds; spark costs kJ–100 kJ; 1 MJ warms a 70 kg body ~4 °C; 0.2–1 s ring-up tell is dodgeable) and from *above* by **A2** (warm granite/water/air stay inert) + **G4 extreme environments** (1 GJ lightning bolt, lava, deep crust, star core do not spontaneously open doorways or trigger runaway blasts). Pick the middle of the surviving `[min, max]` window and verify **G6** (robust over a factor of 2–10). |
| **B. Real-world inputs** | CISS spin-chirality magnitude, biological metabolic/thermal limits, bulk material properties | Literature + existing `src/voxel` material tables. |
| **C. Emergent dimensionless ratios** *(computed by `lab/magicL`)* | Hopfion unknotting barrier / pitch energy; knot fusion/splitting/nucleation thresholds (D12 / C147–C153); condensate border width $\xi/\lambda$, flux-tube quantum tension, engraving pinning force (C154–C155); (targeted UV check) loop speed split $(c_M - c)/c$ | **Mesoscopic classical PDE boxes** (chiral phase-field + charge-2 Ginzburg–Landau) → fit dimensionless ratios → combine with Bucket A dials in Level 1. |

---

## 3. Why Doing Level 1 + Constant Windows NEXT Protects the Engine

Locking the Level 1 Target Sheet and Bucket A windows **before** further engine refactors prevents rework in three engine-wide areas:

1. **Wave 15c Material Record (`MATREC`):** Fixes the exact per-material magic columns D4 requires (anisotropy/fabric coupling, chirality/CISS factor, spin density / living-tissue flag, magic index, absorption/leak, cracking energy-density cap — all zero/neutral by default) so 15c builds the schema once.
2. **Engine Ports (Performance & Seams lane):** Fixes the exact signatures and units of the 4 declared ports magic uses to touch ordinary physics:
   - thermal `deposit` (`heat.py` / `ledgers.py`);
   - metabolic fuel draw (`bodyheat.py` `stores_J`);
   - force & impulse port (`mpm` / `bonds`, including doorway anchor shear load per D13b);
   - reaction barrier/rate multiplier port (`rxn.py` / `reactions.py` per D3).
3. **Early Feasibility Check:** Discovers immediately whether a single lawful `[min, max]` window actually exists between "humans can cast" and "lightning/lava/stars stay lawful (G4)" — catching any structural conflict in the Level 1 functional *before* engine code is written.

---

## 4. Focused `lab/magicL` Roadmap (Replacing Standalone L1/L6)

Compute is not the bottleneck as long as every run directly decides a Level 1 equation, constant, or open physics question. Run `lab/magicL` in this order (after `base27` is green):

### M-Lab 1: Level 1 Target Sheet v1 + Constraint/Window Solver (`lab/magicL/l1_windows.py`)
- **Deliverable 1:** One concise, authoritative **Level 1 Target Sheet** (2–4 pages, replacing scattered prose across H3/H4/replies): exact fields on the 5 cm grid, the GENERIC functional $E$ and dissipation $M$, exact signatures of the 4 engine ports, exact `MATREC` magic columns, and the constant table split into Buckets A/B/C.
- **Deliverable 2:** A standalone Python constraint solver (`l1_windows.py`) that sweeps Bucket A dials across all human-scale cases (C1–C197), A2 quietness, and G4 extreme environments (lightning, magma, deep crust, star core), reporting the surviving `[min, max]` window and G6 robustness margin for each dial — and flagging any empty or narrow window immediately.

### M-Lab 2: Level 1 GENERIC Toy Box (`lab/magicL/l1_toy.py` — M1, M2, M3, M7)
- **Deliverable:** A standalone 150–300 line Python simulator of the Level 1 equations (no `src/voxel` dependency): gem store + leak + cracking cap + ring-up tell + body metabolic fuel draw + ray-marched dispersive pulses ($\omega^2 = \omega_0^2 + c^2 k^2$) + D13b moving doorway crossing (frame-matched transform, anchor recoil, flux creep).
- **What it decides:** Proves exact energy/momentum closure and runs **G2 closed-loop exploit tests** (no perpetual motion, no portal loop exploits) in executable code before M1–M3/M7 ever touch `src/voxel`.

### M-Lab 3: Mesoscopic Classical PDE Boxes (L3 Chiral Hopfions + Charge-2 Ginzburg–Landau)
- **M-Lab 3a (L3 Chiral Phase-Field Box, 3D classical Langevin / gradient flow):** Tests hopfion knot stability at pitch, 40–43 $kT$ retention barrier, gauge-pulse fusion/splitting/relinking, and **decides D12 (C147–C153: whether arrested chiral tangles + nucleation yield + avalanche reconnection bursts satisfy the cases, or whether the crystal sector must return)**.
- **M-Lab 3b (Charge-2 Ginzburg–Landau Box, 2D/3D classical PDE):** Measures border width $\xi / \lambda$, flux-tube tension per quantum, and pinning force on engraved geometry (C154–C155).
- **What it decides:** D12, M5's discrete knot/border/scar rules, and Bucket C's dimensionless ratios.

### M-Lab 4: L2 Two-Branch QMC *(targeted UV check, after M-Lab 1–3)*
- **Deliverable:** Two exchange-symmetric QSI branches + charge-2 Higgs SSE (using a quick 1-copy $V=0$ run purely as a unit test of the solver, with periodic lattice Green's function / $1/\hat{k}^2$ fits and diagonal $S_E(\mathbf{k}, \tau)$ per Reply 10).
- **What it decides:** Only the two genuinely UV questions: (a) loop-induced speed split $(c_M - c)/c$ stays below MARK1's resolution, and (b) the two branches coexist without spontaneously ordering together up to the chosen cross-coupling.

---

## 5. Immediate Execution Order

1. **Engine repair commit (`base27`):** Fix the 16 red tests (starting with the `matter_change` and `_face_heat` bugs from Reply 10), clean stray root files (`lane.lock`, `mind`, `python3`), and enable `pytest -n auto`.
2. **M-Lab 1 + Build Map:** Write Level 1 Target Sheet v1, run `l1_windows.py` to lock the Bucket A windows / `MATREC` columns / 4 engine ports, and write the cross-track build map.
3. **Parallel tracks after M-Lab 1:**
   - **Magic:** Run M-Lab 2 (GENERIC toy + G2 exploits) and M-Lab 3 (L3 hopfions + GL borders to decide D12).
   - **Mind:** Fix the three B3 bugs (F2/F3/F4) and re-run B3 in parallel across cores, then plan the MVP-1 1-room voxel transfer test.
   - **Engine:** Performance & seams lane (brick bitmap + version counters deleting `_matter_scan`, plus the 4 locked magic ports) → gas flow → D7 climate → MVP-1 → contact-only M1.
