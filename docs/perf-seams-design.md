# Performance and seams lane: design (wave 16)

Status: design only, 2026-12-02. No code in `src/` or `tests/` changed. Rows filled: E10, E12, E14, E32, I1 to I4 (and I1b, I6 where noted) of `docs/build-map.md`.
Marks: (m) measured in this lane, (r) taken from a record or a reply, (u) unverified.

## 0. What this lane does, in five lines

1. It stops the world asking whole-lattice questions every tick. Writers say what they touched; readers look only there.
2. It deletes `_matter_scan` and its shadow arrays (28.8 MB a world, (m)).
3. It caches footing and makes the structure check incremental.
4. It builds the four magic ports as seams that do nothing until magic calls them.
5. It turns body heat on for every world once it is under its cost ceiling.

Rule for all of it: **exact, never approximate.** A skip is allowed only when it can be proved to give the bits the full path gives. Audit mode (`MARK1_AUDIT_LAZY=1`, `src/voxel/lazyaudit.py`) is how we prove it.

## 1. Measured now (base27, one scene, test.lock, MEM_CAP 1500M)

Scene: the idle room of `docs/review-context-1.md` section A (200 x 160 x 50 cells, 1.6 M, stone floor and walls, no roof, one standing person). Script: the `room` branch of `WORK/w15f/END/bench.py` plus a profile (kept in the lane scratch dir, `WORK/w16/design/`). 100 ticks after 20 warm-up. The CPU was at 87 C and the cap script waited 90 s to cool, so the mean and p99 are noisy. Use the median.

| Quantity | Value | Mark |
|---|---|---|
| Idle tick, median | 19.4 ms | (m) |
| Idle tick, mean / p99 | 27.1 / 71.7 ms | (m), noisy (hot CPU) |
| Idle tick, w15f END run on the same scene | median 18.2 to 19.0, mean 25.7 to 26.1 | (r) |
| `_matter_scan`, no change, one call | 1.78 ms | (m) |
| `_matter_moved` (the memo path), one call | 1.52 ms | (m) |
| `_matter_scan` calls per tick | 2.35 | (m) |
| So `_same_as_key` alone, per tick | about 4.2 ms (0.253 s over 60 ticks in the profile) | (m) |
| Whole-lattice gate cost in the profile (`_same_as_key`, `nonzero`, the `_busy` generator, `reduce`, `_nz_window`) | 0.925 s of 1.671 s, 55 percent of profiled own time | (m) |
| Shadow key `_cap_key`: mat 1.6 MB, smass 12.8, fl 1.6, fvol 12.8 | **28.8 MB resident** | (m) |
| A full rescan makes four copies on top | +28.8 MB transient, 57.6 MB at the peak (this is the reply 10 figure) | (m) |
| Kept capacity field (`_KEPT`) | 6.4 MB, stays: it is a derived field, not a shadow | (m) |
| `slack_mat` (support's own shadow) | 1.6 MB | (m) |
| Peak RSS of the process | 395 MB | (m) |
| "About 51 MB a world" of the record | not reproduced: resident is 28.8 MB, 57.6 MB at a rescan | (m) |
| Per-person: `_law_footing` 4.9 ms, `_law_will` 5.1, `_law_life` 2.7, `_claim_bodies` about 5 ms cumulative | the footing and will figures are (r); `_claim_bodies` is (m) from the profile (0.32 s over 60 ticks) | (m), (r) |

Reading: the whole-lattice gates are about half the tick. The shadow compare alone is about 4 ms of 19. The reviewer's 21 to 8-9 ms target (r) needs the gates, the footing cache and `_claim_bodies` together. We do not promise the number. We measure it after each slice (section 7).

Not measured (u): body heat cost on the idle room today (E32 says +15.5 ms for the first person, (r)); structure-check cost on a small change (the 0.6 to 1.5 s figure is a roof collapse, (r)).

## 2. Brick bitmap and version counters (E10)

### 2.1 The idea in plain terms

Cut the lattice into bricks of 16 x 16 x 16 cells. The 1.6 M room has 13 x 10 x 4 = 520 bricks. Each brick has an integer **version** per field family. A writer that changes cells calls `touch(family, box)`. That bumps the version of every brick the box overlaps. A reader keeps the version it last saw and recomputes only the bricks whose version moved. The recompute reads the real arrays, so it is exact by construction. The box a writer reports may be bigger than what it changed. That only costs a little recompute. It never gives a wrong answer. A box that is too small is the only way to break exactness, and that is what the audit and the lint catch (2.5).

### 2.2 The new module and what it holds

New file `src/voxel/bricks.py`. One object per world, kept beside the world like `lazymemo` (a weak dictionary, so golden digests and snapshots see nothing new; the `test_w13_snapshot.py` rule).

| Item | Type | Meaning |
|---|---|---|
| `ver_matter[b]` | uint32 per brick | bumped by any write to mat, smass, fl, fvol, scomp, fcomp |
| `ver_E[b]` | uint32 per brick | bumped by any write to E (and skin where it rides E) |
| `ver_gas[b]` | uint32 per brick | bumped by any write to o2, smoke, p_add, pcell, vcell, gas stores |
| `occ_E[b]` | per brick: has a non-rest cell, plus the box of those cells | filled lazily: recomputed when `ver_E` moved |
| `cap_dirty[b]` | bool | matter changed here since the capacity and porosity were last built |
| `o2_min[b]`, `o2_max[b]` | float32 | for `_mixing` (lo != hi) |

API (all in `bricks.py`; the world's methods are thin calls):

| Call | Does |
|---|---|
| `touch(w, fam, box)` | `box` = (x0, x1, y0, y1, z0, z1) half-open. Bumps the versions. O(bricks in box). |
| `touch_cells(w, fam, flat_idx)` | For writers that hold an index list: bumps the bricks of the cells (numba helper, one pass). |
| `touch_all(w, fam)` | Whole world. For `__init__`, snapshot restore, scene builders, a rebind of the array. |
| `nz_box(w, pad)` | The exact box of non-rest E cells grown by `pad`: refreshes dirty bricks only, then merges per-brick boxes. Replaces `_nz_window` and the E branch of `_unsettled`. |
| `any_E(w)` | Replaces `_heat_busy` / `_busy(self.E)`. |
| `cap_dirty_boxes(w)` | The boxes the capacity and porosity must be rebuilt for. Replaces `_matter_scan`. |

"Rest" is read through the existing seam `_rest_cell()` (fields.py:748), so a climate world's rest is respected. This is what teaches the lazy path the outdoor gates (4.3).

### 2.3 Every writer of cell state, and what it must report

The list comes from the matter-change lint (`tests/test_matter_change_lint.py`, ALLOWED table), which watches writes to E, smass, fvol, mat, fl. Count today (m, parsed from the file): **67 allowed writers** = 23 FLUX, 30 SOURCE, 8 STATE, 6 OWN. Plus the gate `matterchange.matter_change`. Plus scene builders (`scenes*`, `demo`, `harvest`, 68 writes in 12 modules), which call `touch_all` once after building.

| Kind | Writers (module.function) | How it reports |
|---|---|---|
| Gate | `matterchange.matter_change` (also `fill()` replace mode, `fields.fill`) | One place: the gate calls `touch(matter, box of mask)` and `touch(E, same box)`. This covers every law routed through it (burn, char, melt, freeze, boil, unmake, fill, pour, set_mat, set_wood, acid). |
| FLUX, fluids (11) | `_move`, `_swap_layers`, `_sweep`, `_sweep_stop`, `_head`, `_move_fluid`, `_move_mixed`, `_fly_drops`, `_deposit_drop`, `_law_stir`, `_splash` | Each touches the box of its source and destination cells, matter and E. The compiled sweeps (`_sweep`, `_sweep_stop`, `_head`) return or take a touched-cell list from the kernel. |
| FLUX, gas (4) | `gasflow._gf_place_nb`, `_gf_flux_nb`, `_law_gasflow`, `_gf_heat`, `_gf_carry` | Gas flow is off by default (E18 owns it). Report the box of the flow window; E and gas families. |
| FLUX, other (6) | `heat._law_conduct`, `heat._land`, `heat._flame_zone`, `matlaws.spall_pass`, `support._shatter`, `edgewear._deposit`, `woodwater._law_wood_pools` | `_law_conduct` writes inside the `hot` window it was given (`_hot_window` + 1), so it touches that window for E. `_land` and `_shatter` touch the landing and source cells. |
| SOURCE (30) | `heat._burn_cells`, `heat._top_sink`, `heat._law_skin_water`, `bodyheat._bh_write`, `bodyheat._star_credit`, `contact._book_adj`, `hands._rub`, `ledgers._heat_cells`, `outside._shift_nb`, `_relax_nb`, `outside_world._top_sink`, `_rest_post`, `_law_ground`, `soak`, `airsink_world._heat`, `records_world._records_census`, `record.add`, `room.torch`, `slownet.write_back`, `sim.step` (the thermostat and floor lines), `wetmix.*` (7), `fluids._law_acid`, `heatmix.boil_mixed`, `_melt_group` | Each touches the cells it writes (E, and matter where it writes mass). `ledgers._heat_cells` is the road `deposit` uses, so P1 is covered here. `slownet.write_back` touches the whole box of the skip. |
| STATE (8) | `sim.__init__`, `physiology.__init__`, `record.__init__`, `rxn.__init__`, `rxn.heat`, `rxn.evaporate`, `rxn.freeze_melt`, `things._unmake_at_rest` | `__init__`: `touch_all`. The `rxn.*` ones write a reactor's own array, not the world's (lint kind STATE): no report. `_unmake_at_rest`: touches its cells. |
| OWN (6) | `fields.set_solid`, `set_fluid`, `_fluid_commit`, `heatmix._store_fvol`, `_clear_fluid`, `reactions._edit_lump` | These are the "not yet in the gate" list. Each gets a `touch` now. The OWN list may only shrink, so this slice does not grow it. |
| Particle round trip | `matter.unrasterize` and `matter.rasterize` (MPM and bonds) | Take the cells promoted off and put back. Touch the union box each way. Today the lazy matter memo is switched off while they run (`lazymemo`, wdepth). |
| Falling and carried state | `support._settle`, `bodies.CARRIED_OPT` fields | `_settle` moves E, mass and fluid together: touch both ends. CARRIED_OPT fields move with matter; they ride the same report. |
| Non-lattice shadows | `mixtable` writers of `scomp` / `fcomp` | Touch `matter` (a mix changes a cell without changing the four arrays; this is why `_mix_key` exists today). |

The ledger and manifest need no change for this: no joule or gram moves.

### 2.4 What replaces `_matter_scan` and its shadow arrays

| Today (`fields.py`) | After |
|---|---|
| `_cap_key` (4 shadow arrays, 28.8 MB) | **deleted** |
| `_mix_key` (scomp, fcomp copies) | **deleted** |
| `_same_as_key`, `_same_as_key_np`, `same4`, `_diff4` | **deleted** (and the numba kernels `same4`, `_diff4`) |
| `_matter_scan` | replaced by `_matter_refresh()`: take `cap_dirty_boxes`, run `_cap_of` and `_por_of` over just those boxes, write into new copies of the kept arrays (same hand-out-as-new-arrays rule as today, so identity-based readers such as `_surface_geometry` still see a change), clear the flags |
| `_matter_moved()` | returns `any cap_dirty` (O(520)). The `lazymemo` matter memo (`mm` states) stays only as the audit comparator, then goes in 2.7. |
| `_matter_gen` | now a counter bumped when `ver_matter` moves, so the "has matter moved since I last looked" readers keep the stamp they compare |

Exactness: `_cap_of` and `_por_of` are functions of a cell's own four fields (stated in the `_matter_scan` docstring). Recomputing a whole dirty brick gives the same bits for unchanged cells as the kept array holds. The old code already relies on this for "only where it moved".

Memory reclaimed: **28.8 MB resident, and the 28.8 MB transient at a full rescan** (m). Added: 520 bricks x a few arrays, under 50 KB (u: not built; arithmetic).

### 2.5 The guard: audit mode and the lint

1. **Audit mode** gains two checks in `lazyaudit.py`. (a) After every law, in audit mode only, hash each brick of each watched array (a numba pass, never run outside audit) and compare against the hash at the last law; any brick whose content changed but whose version did not move raises `LazyMismatch` naming the law. (b) Every answer from `nz_box`, `any_E`, `_matter_moved` is computed the old way beside it and compared (the same pattern `_audit.check` uses today).
2. **The lint grows a second rule.** `test_matter_change_lint.py` keeps its ALLOWED table. A new test, `tests/test_brick_reports.py`, reads every ALLOWED function with `ast` and requires that its body contain a call to `touch`, `touch_cells` or `touch_all`, or that its kind is STATE with a "own array" reason. A new writer outside the gate that is not in ALLOWED already fails the old lint. A writer that is in ALLOWED but forgets to report fails the new one. Exceptions are listed with a reason, the way ALLOWED is.
3. **Fuzz.** `tools/fuzz_bodies.py` (150 worlds) runs once in audit mode at the end of slices 3 and 4. Any mismatch is a missed report.
4. **Run the suite with audit on.** T1 with `MARK1_AUDIT_LAZY=1` at the end of slices 3 and 4. (u: the cost of T1 in audit mode is not measured; plan one targeted run first.)

### 2.6 Idle-tick target and how it is measured

| Step | Target (r) / expected (u) |
|---|---|
| Today | median 19.4 ms (m) |
| After slice 3 (`_matter_scan` gone) | about 19.4 - 4.2 = 15 ms expected (u: the 4.2 ms is the compare; the replacement costs under 0.1 ms) |
| After slice 4 (E and gas gates on bricks) | the other whole-lattice gates, about 10 ms of profiled time (m: `nonzero`, `_busy` generator, `reduce`, `_nz_window` = 0.672 s of 1.671 s). Expected about 9 to 10 ms median (u) |
| After slices 5 and 6 (footing, `_claim_bodies`) | the reviewer's 8-9 ms (r) is the goal. We report what we get. |

Measuring: a new tool `tools/perf_idle.py` (no src change) = the bench above made repeatable: builds the idle room, 20 warm-up and 100 timed ticks, median of 3, prints median, mean, p99, `_matter_scan` calls, and peak RSS. It runs under `test.lock` and `cap.sh`, and it waits for the CPU to cool (cap.sh already does) so the numbers are comparable. It runs on the declared base (`base27`) and on `mine` after each slice, same session. The same tool runs the open room with 5 people and the tree-fall scene from `w15f/END/bench.py` (cost ceilings for crowd and tree_fell, (r) +5.6 percent and +7.5 percent from batch 3).

### 2.7 Goldens

Nothing physical changes. Every golden case must be SAME, bit for bit, with no declared cases. The reasons it holds: (1) the bricks answer the same questions the scans answered, from the same arrays; (2) the audit mode proves each answer equals the full answer; (3) the capacity and porosity recompute is on a superset of the changed cells and is a pure function of each cell. Gate: `tools/stepcheck.sh` with `.` and no declared cases, then T1 and T2.

One place that could change a bit: the order of floating-point sums if a reader sums over bricks instead of over the whole array. Rule: bricks decide *where to look*. They never replace a sum. Any sum still runs over the same cells in the same order. A slice that finds it cannot keep that rule stops and reports (open question Q3).

## 3. Version-keyed footing and an incremental structure check

### 3.1 Footing (`motion._law_footing`, motion.py:1253; 4.9 ms for one standing person, (r))

What the record says (r): a cached footing answer for a standing person, keyed on the pose and the local floor.

Design:
- Key = (person's pose digest, the matter versions of the bricks under the feet box and the box one cell around it, `_rub_gen`, grips and borne cells set, `persons` list version).
- The pose digest is the tuple the law already reads (feet cells, lowest voxels, anchor). It is computed per person each tick (cheap, not over the lattice).
- On a hit the law returns "stands" and skips the foot test. On a miss it runs unchanged and stores the new key.
- What invalidates: any `ver_matter` move in the bricks of the feet box. Support moves cells, `_settle` reports, so a floor that burns out under the feet bumps the version that tick.
- It caches only a "stands, nothing to do" answer. A fall, a topple or a pulled-over body is never cached. So the law's side effects (promotion to a free body, events) always run fresh.
- Files: `src/voxel/motion.py` (`_law_footing`), `src/voxel/persons.py` (`_claim_bodies`, same key idea: owned cells change only when matter near the body moved, 5 ms a tick (m)), `src/voxel/bricks.py` (a `box_version(w, fam, box)` helper that returns the max version in a box).
- `_claim_bodies` is part of this slice because the profile puts it at about 5 ms, more than footing's share (m). It is keyed on the eid-carrying cells: a body's claim stays the same until the bricks it occupies change.
- Tests that guard it: `tests/test_footing_cache.py` (new): same result as uncached for 300 ticks on stand, walk, step off a ledge, floor burned out, shove, grip; audit mode compares cached to full each tick. Existing: the footing tests in `tests/test_motion*.py`, `test_body_contact.py`, `test_stairs_long.py` (which must pass untouched). (u: names of the existing footing tests; confirm by grep in the slice.)
- Goldens: bit for bit. The cache returns what the law would return. A cached tick must not skip any write the law makes on a stand (u: read the law end to end in the slice; if a stand tick writes anything, that write moves under the key too).

### 3.2 Incremental structure check (`matlaws.analyse_world`, matlaws.py:216, matbeam)

What the record says (r): per-cluster boxes, the 4-cell filter before extraction, cached columns and loads. The cost today is 0.6 to 1.5 s a call when the changed cells span a whole roof, and the check fires on every change (r).

Design:
1. **Per-cluster boxes.** `analyse_world` crops to the box of *all* `want` cells grown by `CROP_MARGIN`, floor to top of solids. Change it to group `want` cells into clusters (connected within `TOUCH` cells) and crop each cluster alone. A roof falling in two places stops being one giant box. Same members, same loads, a smaller crop each.
2. **The 4-cell filter before extraction.** Cells whose neighbourhood did not change in the bricks (`ver_matter`) and that were analysed last tick are not extracted again. (r: the reviewer's term; exact meaning (u) until the code is read in the slice. The slice starts by writing it down from the code.)
3. **Cached columns and loads.** Dead-weight loads pass down columns. Cache per column, keyed on the matter version of the bricks the column crosses. A column whose bricks did not move keeps its load.
4. **Crop edge stays a support** (the existing rule: it can only make a member look safer). Exactness caveat: cropping each cluster separately changes what the crop edge touches. A split crop could change a result where two clusters share a load path. Rule: clusters are merged whenever their grown boxes overlap, so any shared member is analysed once, in one crop. Audit mode compares the clustered answer against the whole-box answer on the fall scenes.
- Files: `src/voxel/matlaws.py` (`analyse_world`, `CROP_MARGIN`), `src/voxel/matbeam.py` (`_components`, line 604), `src/voxel/bricks.py`.
- Tests: `tests/test_structure_incremental.py` (new): clustered equals whole-box on 20 scenes (arch, roof slab, tree, two separate collapses); the roofed-box bench as a timing test with a generous bound. Existing: `tests/test_matlaws*.py`, `test_matbeam*.py`, `test_support*.py`.
- Goldens: bit for bit if the merge rule holds. The roof-collapse scene is the one most at risk; if clustered and whole-box results differ at all, the slice reports a declared diff with the reason or drops clustering and keeps only items 2 and 3.
- Measure: the roofed-box scene (it measures a collapse: 71 to 72 ms mean, p99 near 1 s, (r)), so a timing is a separate row from the idle tick (section 7).

## 4. The four magic ports (I1 to I4), as zero-coupling seams

Signatures and units are locked by the frozen Level 1 sheet v1.5, section 5 (`docs/magic-level1-sheet.md`). They are not changed here. Where code needs a decision the sheet does not make, it is an open question (section 8).

**Zero-coupling rule for all four:** the default argument or default state is today's behaviour. A world with no magic never calls them. Each port has a "neutral" test: call it with nothing to do and require the world bytes and every book unchanged. Goldens: SAME, no declared cases.

### 4.1 P1 deposit with `store=` (owner decision O7, approved 2026-12-02)

| Item | Value |
|---|---|
| Sheet signature | `deposit(w, cells: int64[n], joules: float, actor=None, heat=None, debit=None, work_out=None, *, store=None) -> "work_out" \| "mech_in" \| "store"` |
| Units | joules (float), cells are flat int64 indices into the lattice, z up |
| Files | `src/voxel/mechanisms.py` `deposit` (line 223, the one writer of both books); `src/voxel/ledgers.py` `World.deposit` (line 288) forwards `store=`; `src/voxel/ledgers.py` BOOKS gets the new term (below) |
| The one-flow rule | exactly one of `work_out`, `mech_in`, `store` per act. `actor` given: `work_out`. Neither: `mech_in`. `store` given: `store`. `store` and `actor` together: `ValueError`, before anything is booked. |
| Order | validate first (NaN, negative, no cells, both routes), then place the heat, then book. Same order as today's function. |
| Book for the store route | `store` is the payer. Its debit is booked in a new energy term `magic_E` (writers: the store write and the deposit; topic for the sheet's `magic_E` line, sheet section 3). Neither `work_out` nor `mech_in` moves. `total_energy() + magic_E` stays the closed quantity, as `gas_ke_J` and `phase_J` already do. |
| Return | "store" |
| The test that holds the rule | `tests/test_ledger_books.py` gets a new test: for every route, exactly one of the three books moves by J and the other two by 0; both routes together raise; the `ast` check "no other function writes both books" becomes "no other function writes any two of the three". |
| Zero coupling | `store=None` is the default and the old code path runs unchanged: same two returns, same books. |

LEDGER LINES (the end lane applies them; this lane may not edit `src/voxel/ledgers.py` or `tools/w13_manifest.py` in the current rules, and the real edit is slice 10):

| kind | id | owner | why | deleted_when | probe |
|---|---|---|---|---|---|
| book | `magic_E` | magic (P1 writer) | joules that moved between a store and the cell pool (sheet section 3) | never (a permanent term; it is the third one-flow book) | `total_energy() + magic_E` conserved in `tests/test_ledger_books.py` (the probe and its name are (u) until the slice) |

### 4.2 P2 fuel draw (`bodyheat.py` `stores_J`)

| Item | Value |
|---|---|
| Sheet signature | `draw_fuel(person, J_chem, dt) -> float` joules taken, no magic cap. Also `couple(person) -> (Q_M [A m, 3], P_drive [W])` (this one is M2's, not built here: the sheet fixes the shape only; build it when M2 is cut). |
| Units | `J_chem` joules, `dt` seconds, returns joules actually taken |
| Files | `src/voxel/digestion.py` (`stores_J` at 454 is the sum the draw must reduce; add `draw_stores(st, J)` beside it, taking from the same tanks in the order the body's own metabolic draw uses: sugar tanks first, then fat, then lean, then ethanol; the exact order is read from the body's draw in the slice, (u)), `src/voxel/bodyheat.py` (`draw_fuel` calls it on `h["stores"]`, and debits J_chem from the tanks only; it does NOT route through `energetics.spend_J` at the muscle efficiency of 0.22 (reviewer reply 13, Q6): magic converts fuel at eta_b (O3), so the caller books eta_b J_chem into the resonator (P_in) and deposits (1 - eta_b) J_chem to body heat through P1, or passes eta explicitly to spend_J), `src/voxel/energetics.py` |
| Rule | the draw never exceeds what the tanks hold: it returns less, never negative stores. The caller (magic) turns the return into a deposit through P1. A person who draws everything they have is dead of starvation by the body's own laws, not by a cap. |
| Books | stores fall by J. The body's books close as today: `E_sum + shed + pool_J + stores_J + work_out = constant`. For P1 with an actor, the joules go to `work_out`. With a store, the draw feeds the store write (M1 later). |
| Needs | body heat on for the world (4.5): without a body-heat record there is no `h["stores"]` to draw from. A person with no record: `draw_fuel` returns 0.0 and raises nothing. |
| Tests | `tests/test_draw_fuel.py` (new): returns at most the tank sum; stores fall by exactly the return; `stores_J` before minus after equals the return to float rounding; a tick with no draw is bit-identical to a tick without the call; the books close over 1,000 ticks of draws. |
| Zero coupling | not called without magic. The new function adds no state to `h`. |

### 4.3 P3 force and impulse into MPM and bonds, under L1

| Item | Value |
|---|---|
| Sheet signature | `push(target: "lattice"\|"mpm"\|"bond", ids: int64[n], F: float64[n,3] [N] = None, J: float64[n,3] [N s] = None, *, kick: bool, debit: ("store", id)\|("actor", dict)\|("anchor", None)\|("ext", None)) -> None` |
| Units | F in newton, J in newton-second, ids are particle, piece or cell indices by `target` |
| L1 | every push is booked. An impulse p to a mass M at velocity v changes kinetic energy by `p.v + abs(p)^2 / (2 M)`, paid by the giver. `F` over the step `dt` is the impulse `F dt` with the same rule (velocity Verlet half-kicks per the sheet, section 8). |
| New module | `src/voxel/pushport.py` (the port itself; no physics of its own beyond the L1 bookkeeping) |
| MPM route | `src/mpm/matter.py`: add `Matter.push_mpm(ids, J, ...)` that does `m.v[ids] += J / m.m[ids]` (the same operation `_cross_push_mpm` already does at line 899, with the same cluster spreading for bound particles: a share on a bound cluster is spread over the cluster, a rigid push). It returns the kinetic energy it added. |
| Bond route | `src/bonds/store.py`: add `Bonds.push(pieces, F, J)`: `J` adds to `pv`; `F` adds to `pfext` (the per-piece external force the kernel already reads, store.py:310 and 1025). It returns the kinetic energy added. (u: whether `pfext` is cleared each step by the kernel; read `src/bonds/kernel.py` in the slice. If it is not cleared the port must clear it.) |
| Lattice route | a lattice cell is not a moving thing. `push(target="lattice")` first promotes the cells (`Matter.promote`, matter.py:363), then pushes as MPM or bonds. A cell that cannot be promoted is refused, not nudged. |
| Booking | KE added `dK = p.v + abs(p)^2/(2M)` is booked in `w.cross` for MPM (the existing external-push book: `cross += [P, L]` at line 925) and in the bonds `ledger` (store.py:333, the kernel's outside-push ledger). The giver's side (store, actor, anchor, ext) pays through P1's routes: `("store", id)` is the store route, `("actor", dict)` is `work_out`, `("ext", None)` is `mech_in`. `("anchor", None)` is the doorway case: the anchor's reservoir pays; booked in the sheet's `magic_ext_in` (the sheet's own term; not built here). A negative `dK` (a push against the motion) returns joules to the giver, as the sheet's "a negative X is paid by the reservoir" says. |
| Residual | the Verlet split residual goes to `magic_split_residual` per the sheet (N32). Not built here; the port leaves the hook (a book name that is None until M3). |
| Doorway helper | `anchor_shear(m, w, v_A, v_B, R, M_A, M_B) -> (J_A, J_B, dE_res)` is a pure function (no state) in `pushport.py`. The sheet gives the formulas, so it is testable now (momentum closes: `J_A + J_B + m (v_out - v_in) = 0`; kinetic gain `abs(J_A)^2/(2 M_A) + abs(J_B)^2/(2 M_B)`). |
| Tests | `tests/test_push_port.py` (new): (1) a push on a free particle changes KE by `p.v + abs(p)^2/2M` to 1e-12 relative; (2) momentum of the world plus the giver closes; (3) the energy booked equals the energy the solver then holds (`Matter._energy`, the existing tap); (4) a push on a bound cluster moves the cluster rigidly; (5) `anchor_shear` closes momentum and L1 on random inputs; (6) a push with `J = 0` and `F = 0` leaves the world bytes unchanged. Existing guards: `tests/test_mpm_seam.py`, `tests/test_bonds.py`, `tests/test_mpm_lazy.py`, and the doorway cases that exist (u). |
| Zero coupling | nothing calls `push` without magic. `pfext` stays zero. The solver loops are not edited; only new methods are added beside them. |

### 4.4 P4 reaction barrier and rate multiplier (`rxn.py`, `reactions.py`)

| Item | Value |
|---|---|
| Sheet signature | `rate_multiplier(row_id, cells) -> float64[n]` (1.0 neutral); `bias_work(row_id, cells, W_molar [J/mol]) -> None` |
| Units | dimensionless multiplier; `W_molar` in J/mol |
| Law (sheet) | `f_M = exp(mu_t E_res / (k_B T))`, forward and reverse alike (ASSUMED). dH and K are untouched; paid bias shifts `ln K_eff` by `W_molar / (R T)`. |
| Files | `src/voxel/rxn.py`: `extent()` (the row's progress per step) and `_ln_q` (the quotient log used for the equilibrium cap, near line 505); `src/voxel/reactions.py` calls them. The multiplier scales the rate constant (the `Arrhenius`, `Const`, `Monod` rate objects return `value(T, x)`; the multiplier multiplies that value, so a forward and reverse row get the same factor). The bias shifts `lnK` in the equilibrium cap (`crossed` and the bisection at rxn.py ~495-505). |
| Seam | a world-level table `w.rate_mult` (None = neutral). `extent()` reads `w.rate_mult` only when it is not None. `rate_multiplier` returns an array of ones when it is None. |
| Books | a multiplier moves no joule. A bias is paid work: `bias_work` takes its joules through P1 (the payer) and the shift in `ln K` is the stored work (it appears in the reaction's `dH` accounting through `st.chem`, as an energy already booked). The conserved quantity is unchanged. (u: where the bias joules sit on the books until M6; the slice states it before coding.) |
| Tests | `tests/test_rate_port.py` (new): (1) multiplier 1.0 gives the same `extent` bits as today for every catalogue row; (2) multiplier 2.0 doubles the early-time extent of a first-order row; (3) a bias leaves dH and K as they were and shifts the equilibrium by `exp(W/RT)`; (4) the equilibrium is the same from both directions (detailed balance); (5) `chem` and the books close. Existing guards: the reaction tests (`tests/test_t6_rxn.py` and the reaction catalogue tests). |
| Zero coupling | `w.rate_mult is None` by default; `extent` takes the old path. Golden: SAME. |

### 4.5 What "zero-coupling seam" is checked by

One test file, `tests/test_ports_zero_coupling.py` (new): builds three scenes (the idle room, a fire room, a tree fall) and steps each 100 ticks (a) as today, (b) after calling every port in its neutral form (`deposit` with `joules=0`, `draw_fuel` with 0, `push` with empty ids, `rate_multiplier` with empty cells). World bytes, all books and the golden digest must be identical. Plus the stepcheck golden run with `.` and no declared cases.

## 5. Slow residual, the super() lint, outdoor gates, body heat (E14, E12, E32)

### 5.1 `slow_residual` wired into the books

State today (m: grep): the term is declared (`ledgers.py:88`, writers `slowtime` and `slownet`, kind energy, "signed joules and grams a skip could not place"). `slownet.write_back` writes `sched.residual[("E",)]` (slownet.py:832). `slowtime.py:521` accumulates `self.residual[k]`. `tests/test_ledger_books.py:79` lists it among the names. It is not part of the closed quantity the books test checks.

What to do (files `src/voxel/slowtime.py`, `slownet.py`, `ledgers.py`, `tests/test_ledger_books.py`):
- Make `World.slow_residual` a real float book that `sched.residual` settles into at the end of each skip (`sched.total_residual` is a sum of absolute values, line 523; the book needs the *signed* sum per kind).
- Add the term to the conserved check: `total_energy() + phase_J + slow_residual_E` is conserved across a skip. Grams are a separate sum (`slow_residual_g`) closing `total_mass`.
- Tests: `tests/test_ledger_books.py` gains a skip scenario (night skip of a room with a person): the conserved sum before and after the skip agrees to the stated tolerance, and the residual is below a bound named from the twin budgets (`slowtwins.BUDGETS`, (r)).
- Goldens: the slow-time cases are the only ones that can move, and only if the book is added to a printed fact. Rule: the book is added as state outside the golden digest (the class attribute pattern used for `_matter_gen`). Expected SAME. (u until run.)

### 5.2 The `super()` hook lint

Why (r, reply 2): `_tick_end` and `_tick_start` are shadowed across mixins (`events.py:316,418`, `lazylaws.py:183,196`, `heathist_world.py:58`, `outside_world.py:106,112`, `reactions.py:627`, `wetmix.py:218`, `woodwater.py:75`, `scenes_slow.py:41`). A mixin that forgets `super()` silently drops every later hook. grep counts 58 `super()` calls in `src/voxel` (m).

Design: `tests/test_hooks_call_super.py` (new, no src change):
1. With `ast`, for each module class that defines a name in HOOKS = {`_tick_start`, `_tick_end`, `step`, plus every other name defined by two or more mixins; the list is computed, not typed}, require a `super().<name>(` call in the body, or an entry in an allow list with a reason (the world's own base definition has none).
2. A runtime check: build `World` and count calls through the MRO with a counter mixin; every definer in the MRO must be reached once per tick.
- Also: `tests/test_w13_mixins.py` already says "the mixin shadows no method of any other world mixin" (`test_body_contact.py:230`); the new test generalises it.
- Goldens: none (a test only). If the lint finds a real missing `super()`, fixing it changes behaviour and is a declared diff in its own small slice.

### 5.3 The lazy path taught the outdoor gates, before D7

Today (r): a world with a climate keeps its own gates because the rest of a cell outside the box is not 20 C (`lazylaws.py` header lines 40 to 42, and `lazylaws.py:205-208` `getattr(self, "climate", None) is None`). The lazy path turns itself off for a climate world, so the default climate (D7) would lose every speedup.

Design: with the bricks, "not at rest" is `E != rest(cell)` where `rest` comes from `_rest_cell()` (an array in a world with an outside, `fields.py:748`, `outside_world`). The brick occupancy stores the box of cells that differ from rest. So `nz_box` and `any_E` are exact in a climate world too, with no special case. The outdoor laws (`_law_outdoors`, `_law_outdoor`, `_law_ground`, `_law_climate`, `_law_radiate`, listed at lazylaws.py:75) become gated on the bricks. When the climate itself changes the rest of a region, that is a writer: it reports the box (`outside._shift_nb`, `_relax_nb`, `outside_world._rest_post`, already in the writer table 2.3).
- Files: `src/voxel/lazylaws.py` (drop the climate exclusion at line 205-208 once the audit passes), `src/voxel/outside_world.py` (`_unsettled` at 412), `src/voxel/bricks.py`.
- Tests: `tests/test_lazy_laws.py` gets a climate-world twin: lazy and full agree for 200 ticks of a day cycle, audit mode on. Existing: `tests/test_w13_face_env.py`, the climate tests, `tests/test_slownet.py`.
- Goldens: SAME for every case; D7 is not turned on here. The climate cases in the golden set must stay bit for bit with the lazy path now active for them (so this slice also proves the exclusion was only a speed gate, not physics).
- Measure: a climate world idle tick before and after (new row in `perf_idle.py`). (u: the number.)

### 5.4 Body heat on for every world (E12) and re-measured

State (r, build-map E12 and E32): `BodyWorld.body_heat = True` is the class capability (`bodyworld.py:46`); the plain World has no body-heat record (the gate is per world). Cost: first person +15.5 ms, four people +20.5 ms, ceiling +10 ms plus 3 ms each. So it is over the ceiling today, and M2 (body magic) waits on it.

Design:
1. **Zone masks precomputed** (decision D9 item 2, r): the zone masks that `body_heat_on` / `_law_body_heat` (bodyheat.py:258, 370) rebuild each tick are built when the body's cells change, keyed on the matter versions of the bricks the body occupies (the same key as footing, 3.1). A standing body does not change, so the masks are built once.
2. Re-measure with `tools/perf_idle.py` in three rows: idle room with one person, with four, and the crowd scene of w15f/END. Ceiling rule (r): +10 ms for the first and +3 ms for each more.
3. **If under the ceiling:** turn the gate on for every world (a declared change; see goldens). If over: do not flip it, report the number and the biggest remaining line. The flip is its own slice, so a failure leaves everything before it in.
4. Goldens: **this is the only slice that is allowed to move goldens.** Body heat changes the physics of people (their flesh now holds a heat pool). Every case with a person is declared, with before and after values and the physical reason (the fact goldens `tools/golden.py facts check` must hold within tolerance). All other cases SAME.
5. Files: `src/voxel/bodyheat.py`, `src/voxel/bodyworld.py`, `src/voxel/switches.py` (a ledger row; the shared-file rule means the row text goes in the report), `tools/golden.py` only for the declared list.
6. Tests: `tests/test_w13_probes_smoke.py` (the wake probe, `wake_ms_per_tick_per_person`), `tests/test_bodyheat*.py`, the books test (`E_sum + shed + pool_J + stores_J + work_out` conserved), the fuzzer (mass drift must stay 0.000 g, (r)).

## 6. Order of work, in small slices

One mechanism each. Each slice ends with: its own tests, the stepcheck (`tools/stepcheck.sh <id> "<declared>" <owned paths>`, never inside flock), then the T1 suite (`tools/suite.sh T1`, N at most 2, MEM_CAP 1800M, memory checked first), and T2 at the end of each group. Memory rule (r, RULES): if available memory is under 2,000 MB run targeted tests and T0 first and wait.

| # | Slice | Mechanism | Files | Stepcheck declared | Suite gate | Perf row |
|---|---|---|---|---|---|---|
| 0 | Skin carried with falling matter (the below-0 K fix) | CARRIED_OPT | `src/voxel/bodies.py`, `tests/test_skin_falls.py`, `tools/fuzz_bodies.py` | the fuzz-seed cases only if any golden moves (declared by that lane) | T1 plus fuzzer seed 92 for 300 ticks | none |
| 1 | `tools/perf_idle.py` | measurement | `tools/perf_idle.py`, `docs` | none (no src) | runs on base27 and gives the baseline table | baseline |
| 2 | Bricks scaffold, no consumer | version counters | `src/voxel/bricks.py`, `lazyaudit.py` (hash check), `tests/test_bricks.py` | none | T1; new unit tests | no change (must not cost more than 0.1 ms) |
| 3 | Matter writers report; `_matter_scan` deleted | matter version | gate, `fields.py`, the writer list of 2.3 for matter, `tests/test_brick_reports.py` | none | T1 and T2 in audit mode; fuzzer 150 | idle median, memory |
| 4 | E and gas gates on bricks (`nz_box`, `any_E`, `_busy`, `_mixing`, `_pushed`) | occupancy | `fields.py`, `air.py`, `outside_world.py` (`_unsettled`), E writers of 2.3 | none | T1 and T2 in audit mode; fuzzer | idle median |
| 5 | Lazy path taught the climate gates | rest-aware occupancy | `lazylaws.py`, `outside_world.py` | none | T1 + the climate twin test | climate idle |
| 6 | Footing and body-claim cache | version-keyed claim | `motion.py`, `persons.py`, `bricks.py` | none | T1 + footing cache test; audit | idle median |
| 7 | Incremental structure check | per-cluster crop, cached columns | `matlaws.py`, `matbeam.py` | declare a case only if a collapse result moves, with the reason | T1 + T2 (the structure tests are slow) | roof-collapse timing |
| 8 | `super()` lint | hook chain | `tests/test_hooks_call_super.py` | none | T0 + the new test | none |
| 9 | `slow_residual` wired | books | `slowtime.py`, `slownet.py`, `ledgers.py`, books test | none expected | T1 + the slow tests | none |
| 10 | P1 deposit `store=` and `magic_E` | one-flow rule | `mechanisms.py`, `ledgers.py`, `test_ledger_books.py`, `w13_manifest.py` (end lane) | none | T1 + books test | none |
| 11 | P2 fuel draw | stores | `digestion.py`, `bodyheat.py` | none | T1 + `test_draw_fuel.py` | none |
| 12 | P4 rate multiplier | rate seam | `rxn.py`, `reactions.py` | none | T1 + reaction tests | none |
| 13 | P3 push port and `anchor_shear` | force, impulse | `pushport.py`, `src/mpm/matter.py`, `src/bonds/store.py` | none | T1 + `test_push_port.py` + MPM and bonds tests | none |
| 14 | Zero-coupling test of all ports | seam check | `tests/test_ports_zero_coupling.py` | none | T1 | none |
| 15 | Zone masks precomputed, body heat re-measured | body heat cost | `bodyheat.py` | none (the flip is next) | T1 + the wake probe | body heat rows |
| 16 | Body heat on for every world | gate flip | `bodyworld.py`, switch ledger row | every case with a person, each with its reason | T0, T1, T2, fact goldens, fuzzer | after |
| END | Whole tree | | | `.` with the declared union | `tools/suite.sh all` 0 failed; facts; fuzzer 150 | final table |

Dependencies: 3 needs 2. 4 needs 3. 5 needs 4. 6 needs 2 (and 3 for the matter key). 7 needs 2. 15 needs 6. 16 needs 15. Slices 8, 9, 10, 11, 12, 13 need nothing from 2 to 7 and can run in parallel with them if memory allows (one heavy run at a time). 14 needs 10 to 13.

Why this order: the reviewer's three next moves (r) put the bitmap and the counters first; 3 removes the largest single cost and the 28.8 MB; 4 to 6 take the rest of the idle tick; the ports are cheap, independent, and block magic's M-Lab results from reaching the engine, so they come as a group after the perf work with zero risk to it; body heat last because it is the only slice that moves goldens and it needs the footing key.

## 7. Risks and how each is detected

| Risk | What breaks | How we see it |
|---|---|---|
| A writer forgets to report its box | A brick keeps a stale occupancy or a stale capacity; a law skips a cell that changed | The `ast` test `test_brick_reports.py` (static); audit mode brick hash (runtime); fuzzer in audit mode; stepcheck golden (a stale answer shows as a diff in a fire case) |
| A writer reports too small a box (off by one at a brick edge) | Same, but only at brick edges | Unit tests that write one cell at each brick corner and edge and require the version of every neighbouring brick that the reader window needs to be right; the audit hash |
| Numba kernel writes cells and returns no list | The report is a guess | Kernels that write take a touched-count or return the box; the lint already lists every kernel that writes a watched array. Slice 3 and 4 add each to the report list. |
| Particle round trip (`unrasterize` and `rasterize`) bumps whole boxes every tick when a body or a tree is moving | The speedup is lost in a busy world, not wrong | Perf rows for crowd and tree_fell against the ceilings (+5.6 percent and +7.5 percent were the batch 3 costs, r); the slice must not worsen them |
| A reader summed over bricks changes the float order | Golden bits differ | Rule in 2.7 (bricks decide where, never how); stepcheck with no declared cases; any diff is a stop |
| Capacity rebuilt over a dirty brick differs from a full build | Heat capacity bits differ | Audit compare of the kept field against `_cap_of` of the whole array on every tick in audit mode (this is what `_matter_scan`'s docstring claims; we test it) |
| Footing cache returns "stands" when the law would write something | Missed event or a skipped promotion | Audit compares cached and full each tick; the key includes grips, `_rub_gen`, pose digest; only the stand answer is cached |
| Clustered structure check disagrees with the whole-box check | A wall that should fall stands, or the other way | Merge-on-overlap rule; the clustered-vs-whole test on 20 scenes; a declared diff or a fallback to items 2 and 3 only |
| `store=` hides a double booking | A joule is booked twice or not at all | The three-book rule test (3.1 of 4.1); `magic_E` closes in the books test; a mutation test that books both and must fail |
| `push` adds energy the solver does not hold (L1 broken) | Perpetual-motion exploit when magic arrives | Test (3) of 4.3 reads the solver's own energy; M-Lab 2's G2 exploits (outside this lane) |
| Climate lazy path differs from the full path | A day cycle drifts | The climate twin test for 200 ticks in audit mode; slice 5 is separate so it can be reverted alone |
| Body heat is over the ceiling | The flip is refused | Measured in slice 15 before slice 16 is allowed; the number goes in the report; build-map E12 stays "over the ceiling" |
| Measurement noise (hot CPU: the cap script waited 90 s at 87 C, mean 27.1 vs median 19.4) | A false win or loss | Always median of 3 runs, base and mine in the same session, same lock, cooling gate on |
| Memory (the machine has about 2 GB free) | Out-of-memory kills a run | `MEM_CAP=1800M`, `N` at most 2, one heavy thing at a time; the bricks add under 50 KB (u) and the deletion frees 28.8 MB a world (m) |
| Lab and magic names drift from the engine | Port signatures differ from the sheet | Port signatures are copied from the sheet section 5 into docstrings and tested by `inspect.signature` in `test_ports_zero_coupling.py`; any change goes back to the sheet first |

## 8. Open questions for the owner

1. **What is `store`?** The sheet says `store=None` and `debit=("store", id)`. Is a store (a gem or a body-side reservoir) an object on the world with an id and a joule balance, or a callable the caller passes? The design assumes an id into a table owned by magic (`magic_E` holds the sum) and that `deposit` refuses a store that cannot pay. (u: the table does not exist yet; M1 builds it.)
2. **Can a deposit go the other way** (heat out of cells into a store, for example condensation or a cooling gem)? `deposit` refuses a negative J today. The doorway credit case (`C < 0`) in P3 pays the giver back. P1 as written is positive only. Allow a signed `store` route, or add a separate `withdraw`?
3. **Float order.** If a reader must sum over bricks to be fast, the sum order changes and bits differ. May a slice declare such a diff (with a fact-golden check), or must the rule "bricks decide where, never how" hold strictly? The design holds it strictly.
4. **Body heat flip (slice 16).** The flip changes every golden case with a person. Do it in this lane after the number is under its ceiling, or leave the flip for the lane that cuts M2? The design builds the cost fix (15) and flips only if under the ceiling.
5. **Slice 0.** `docs/build-map.md` open item 3 calls the skin fix the first item of this lane. A lane `w16skin` exists. Confirm that lane owns slice 0 and that slice 1 onward waits for it to land.
6. **The `magic_E` ledger term** is shared-file work (`ledgers.py`, `w13_manifest.py`). The current RULES say a lane writes ledger lines in its report and the end lane applies them. Confirm that holds for slice 10, or that slice 10 may edit them.
7. **`pfext` and `rate_mult`** are new World attributes (class defaults, so a snapshot still restores). `test_w13_snapshot.py` needs them in `ALLOWED_NEW` with a reason. Any objection to these two names?
8. **Idle target.** The reviewer's 8 to 9 ms (r) is an estimate. The design reports what each slice measures and does not stop at a number. Is a median under 10 ms on this scene the line for "done", or is every slice judged only by "exact and not slower"?

### 8b. Answers (main session 2026-12-02; AGREED by the reviewer, reply 13 Q6, with the P2 efficiency catch applied above)

1. **A store is an id into a table owned by magic**, not a callable. A table is data the ledger tests can audit; a callable could move joules nobody books. `magic_E` is the sum of the table. `deposit` refuses a store that cannot pay (no energy from nowhere).
2. **No negative deposit and no `withdraw`.** Joules are always positive; the direction is set by which side pays. Charging a store: the payer (fuel through P2, or work) is the debit and the store is the destination. A store discharging or leaking: the store is the debit (`debit=("store", id)`) and the destination is heat in cells. Heat never flows into a store directly: by the second law that needs work, and in the sheet passive writing is paid by field free energy (IR5), not by the cell pool.
3. **Hold "bricks decide where, never how" strictly.** Exact always (the owner's rule): a speed-up that changes bits is not taken.
4. **Flip body heat in this lane, as its last slice, declared,** once the cost fix (slice 15) brings it under its ceiling. Reply 11 puts the body-heat re-measure in this lane, and the M2 slice (body-only spark) needs body heat on anyway, so M2 stays a pure magic slice.
5. **Done:** slice 0 landed in f967307 (fuzzer clean, stepcheck passed with 5 declared moves, full suite 0 failed). Slices 1 onward start from base28.
6. **Slice 10 may edit `ledgers.py` and `w13_manifest.py`,** because this lane runs alone on src; the edit is guarded by the ledger and manifest tests. If another src lane ever runs in parallel, the end-lane rule returns.
7. **No objection** to `pfext` and `rate_mult` as class defaults, each listed in `ALLOWED_NEW` with its reason.
8. **The gate is "exact and not slower" for every slice.** The idle median (target under 10 ms on this scene) is measured and reported each slice as a goal, not a gate (the owner's "optimize first": take usable speed-ups at once, exact always).

## 9. Files this design touches (index)

| File | Slices |
|---|---|
| `src/voxel/bricks.py` (new) | 2, 3, 4, 5, 6, 7, 15 |
| `src/voxel/fields.py` | 3, 4 |
| `src/voxel/matterchange.py` | 3 |
| `src/voxel/lazyaudit.py`, `lazylaws.py`, `lazymemo.py` | 2, 3, 5 |
| `src/voxel/air.py`, `outside_world.py`, `outside.py` | 4, 5 |
| Writers in 2.3 (`fluids.py`, `heat.py`, `gasflow.py`, `wetmix.py`, `heatmix.py`, `support.py`, `edgewear.py`, `woodwater.py`, `record.py`, `records_world.py`, `slownet.py`, `bodyheat.py`, `hands.py`, `contact.py`, `airsink_world.py`, `things.py`, `reactions.py`, `matlaws.py`, `ledgers.py`, `sim.py`) | 3, 4 |
| `src/voxel/motion.py`, `persons.py` | 6 |
| `src/voxel/matlaws.py`, `matbeam.py` | 7 |
| `src/voxel/slowtime.py`, `slownet.py`, `ledgers.py` | 9, 10 |
| `src/voxel/mechanisms.py` | 10 |
| `src/voxel/digestion.py`, `bodyheat.py`, `energetics.py` | 11, 15 |
| `src/voxel/rxn.py`, `reactions.py` | 12 |
| `src/voxel/pushport.py` (new), `src/mpm/matter.py`, `src/bonds/store.py` | 13 |
| `src/voxel/bodyworld.py`, `switches.py` | 16 |
| `tools/perf_idle.py` (new) | 1 and every later perf row |
| Tests (new): `test_bricks.py`, `test_brick_reports.py`, `test_footing_cache.py`, `test_structure_incremental.py`, `test_hooks_call_super.py`, `test_draw_fuel.py`, `test_rate_port.py`, `test_push_port.py`, `test_ports_zero_coupling.py` | by slice |
| Tests (extended): `test_ledger_books.py`, `test_lazy_laws.py`, `test_matter_change_lint.py` (unchanged table; the new test reads it), `test_w13_snapshot.py` (`ALLOWED_NEW`) | by slice |
