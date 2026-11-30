# MARK1: context for the reviewer (reply 1)

2026-11-29. This answers the reviewer's request at the end of references/mark_1_reply_1.md. It has three parts:
- two measurements that needed runs (sections A and B);
- a PROPOSED placement of the magic slices in the tick (section C);
- code excerpts from the six seams and the magic lab (sections 1-7).

Everything was measured on the live tree, which holds wave 15 batch 3, uncommitted, unless it says base26 (the last committed snapshot).

## A. Where the 1.6M-cell idle tick goes

**First finding: the benchmark scene was not idle.** The bench the lanes used builds a closed stone box, 10 m × 8 m × 2.25 m in 5 cm cells, and carves out its inside. That leaves a ceiling one cell (5 cm) thick spanning about 9 m. The support law brings that roof down over about 30 ticks:
- about 5,700 cells change from stone to air each tick;
- each change triggers the whole-structure check (`matlaws.analyse_world`, the members and beams analysis in matbeam.py), at 0.6-1.5 s per call, because the changed cells span the whole roof.

That gave a mean tick of 71-72 ms with a p99 near 1 s, on both base26 and the live tree. The physics is right, since such a slab would fall, but the scene measures a collapse, not an idle room. We could not trace which scene gave the 26.0 ms quoted in the record.

**The idle room, measured again.** The same room without a roof, with one person standing, 100 ticks timed after 20, median of 3, under the test lock:

| Tree | Mean tick | p99 |
|---|---|---|
| base26 | 18.7 ms | 48 ms |
| live (batch 3) | 21.0 ms | 51 ms |

**Per law** (live; mean ms per tick; rows marked * are gates and helpers inside the laws above them):

| Law | ms | Note |
|---|---|---|
| `_law_will` | 5.1 (p99 34) | the person's decisions; the p99 is the decision ticks |
| `_law_footing` | 4.9 | every tick, for one standing person |
| `_law_life` | 2.7 | the slow chemistry of the living |
| *`_unsettled` | 2.5 (4.3 calls per tick) | whole-lattice check |
| *`heat_capacity` | 2.3 (2.25 calls) | cached derived field, key compares |
| *`burning` | 2.0 | whole-lattice check |
| `_law_perceive` | 1.7 | |
| `_law_support` | 1.5 | |
| *`_heat_busy` | 1.5 (3.1 calls) | whole-lattice check |
| *`_pushed` | 0.9 | whole-lattice check |
| *`_hot_window` | 0.65 | |
| *`_mixing`, *`_air_regions`, `_law_identity` | 0.4, 0.4, 0.2 | |

**By function** (cProfile of 80 ticks; the profiled median is 16.2 ms):

| Share of own time | Where |
|---|---|
| 31% | src/voxel/fields.py: `_nz_window`, `_same_as_key` (cache keys compared over whole arrays), and a whole-array generator |
| 14% | numpy `nonzero` |
| 10% | numpy reductions (any, max) |
| 8% | persons.py (`_claim_bodies`) |
| 7% | routing.py (`sweep25`) |
| 6% | support.py |
| 5% | senses.py |
| 0.2 ms a tick | the tick loop itself (sim.py `step`) |

**What this says:**
1. Mixin dispatch is negligible.
2. About half of an idle tick is whole-lattice "has anything changed, is anything happening" checks: the field-cache key compares, `nonzero`, and any/max reductions over 1.6M cells. The rest is per-person work: footing, will, life and perception.
3. The float64 energy flip (batch 3) made the energy-scanning gates about 3 times slower: `_unsettled` 0.76 → 2.48 ms, `_heat_busy` 0.48 → 1.50, `_pushed` 0.30 → 0.88, `_hot_window` 0.21 → 0.65. That is +4.3 ms, partly offset elsewhere, for a net +2.3 ms against base26.
4. So the cheapest large win is to stop asking whole-lattice questions every tick: keep dirty sets or active bricks, and maintain the gates incrementally. That supports the reviewer's sparse-blocks and kernel-fusion advice.
5. Separately, the structure check's crop becomes the whole roof when a large slab falls. A collapse then costs about 1 s per check, so the check needs to be incremental or sparse.

## B. Why the learned minds die of thirst: traces of five deaths

These are replays of mindL6 stage B2, arm `full` (drives, childhood and culture), in the lethal family inn. Each replay reproduced the original death exactly. It was run under the lab lock with the lab's own Python, and was read-only apart from the traces.

**Jon** (adult innkeeper, seed 13; dies of thirst on night 26):
- **Night 22, healthy:** he walks to the cellar and drinks from the barrel 5 times. His drinks per night for nights 18-26 were 4, 3, 11, 5, 4, then 0, 0, 0, 0.
- **Night 23:** an illness episode starts and he is laid up for 4 nights. A laid-up person cannot walk or fetch, so walking leaves his menu entirely (it is offered in 0 of 883 choices on nights 23-26). Water can reach him only if he asks or someone brings it.
- **Nights 23-26:** his mind chooses "praise" 210-251 times a night. It gives the drink-related options ("ask Pip for a drink") a total chance of 0.003-0.011, and he asks for a drink twice in four nights. Others bring him something twice on night 23 and nothing afterwards.
- **His thirst** is at its cap for 238 of 300 turns on night 24 and all 300 on nights 25-26. His felt thirst is 1.85 of 2.
- **Night 26:** the 5-day water reserve runs out, on the last night of the illness.

**Three more deaths, summarised per night:**

| Person (seed, death night) | Laid up | Asked for a drink | Brought a drink | Pattern |
|---|---|---|---|---|
| Pip (22, night 7) | from night 5 | 4 and 2 times on the last two nights | 0 | laid up; others never bring |
| Oren (18, night 20) | from night 17 | 16, 0, 15, 1 times | 0 | laid up; asks often; others never bring |
| Gran (11, night 4) | never | 0 | 0 | healthy; never drinks (below) |
| Gran (14, night 41) | nights 37-38, then well | 85 and 129 times while laid up | 0 | asks constantly while ill; once well, the same loop as seed 11 |

**Gran's loop** (seed 11, night 1, traced choice by choice):
- She walks between the kitchen and the cellar 75 times a night and does nothing else.
- In the cellar, "drink from the barrel of ale" is on her menu in all 37 choices, but her mind gives it probability 0.0 and puts 1.0 on "walk to the kitchen".
- In the kitchen no drink is offered, and it puts 1.0 on "walk to the cellar".
- Her felt thirst need is 1.3 the whole time.

This is the reviewer's goal-chattering. The likely mechanism is the mind's need-by-destination channel, a one-step lookahead that credits a walk with the relief the mind expects at the far room. Here that credit beats the learned value of the consuming act itself, so each room's walk always wins. That is a diagnosis to test, not yet a fix.

**Two failure modes, neither of which is a failed drink act:**
1. **The ill die because no one brings water.** Brought drinks are zero in every laid-up death traced. This matches the stage's measurement that learned minds make about ten times fewer care acts than the rules. Whether the ill person asks varies: Jon asks almost never, Oren and Gran often.
2. **The healthy can lock into a two-room walking cycle** in which the drink is offered and never taken.

The next lab step tests both. For care: does a learned carer ever learn the value of bringing water to a visibly thirsty person (the signs carry thirst under drives2)? For the loop: remove or cap the destination credit on walks, and check whether the cycle ends.

## C. Where M1-M7 would sit in the tick (PROPOSED, for review)

The tick order is in section 3. Following the reviewer's Q9 (solve strongly coupled actors together), the proposal is:

| Slot | What runs there | Why |
|---|---|---|
| Topology (before every law) | **M7 doorways and pockets** as an adjacency change that every transport law reads (gas, fluid, heat, light, magic, bodies crossing), not as a stage | A port must carry every conserved flux identically. A ghost-cell map in the neighbour lookups does that by construction, and the gravity toll falls out of the potential across the seam. |
| Start of tick (after the slow-time hook) | **forces from the field** on matter for this tick, computed from the field state left by the previous tick | Mechanics (steps 2-6) then sees magic pushes like any other force. |
| After the mechanics block, before ignition (between steps 6 and 7) | **the magic substep:** the quasi-static near-field solve and the ray-marched pulses (M1-M3); energy handed to matter through the one `deposit` road; triggers set for ignition; and, for cells with active catalysis (M6), one coupled local solve of the field, the reaction extent and the local heat pool (Strang: half chemistry, field and heat, half chemistry) | Triggers reach ignition, conduction and burning in the same tick, and the catalytic coupling is not split across distant stages. |
| Perception and will (step 16) | **sensing** (M3) reads the field; casting decisions; **ring-up and aim-lock** are integrated in the magic substep of the next tick | |
| Slow cadence (the scheduler, like the 40-tick chemistry clock) | **M5:** border-layer relaxation, knot objects, and scar hardening and annealing | These are slow fields under the grid speed limit (G7). |

Question for the reviewer: does this placement keep the GENERIC degeneracy conditions? In particular, is computing forces from the previous tick's field (a staggered, leapfrog-like split) acceptable, or should the forces also move into the magic substep?

## 1. Reactions, the books, `deposit()` and the matter-change gate

**The row** (src/voxel/rxn.py:261-294). Species amounts are grams per gram of the key reactant, so mass closes by construction. `dH` is the joules released per gram of key. `rate` is a rate-law object; `drivers` multiply it and `gates` switch it off.

```python
class Row:
    """A reaction row. Immutable by convention (nothing in the engine writes to it)."""
    def __init__(self, id, kind, key, reactants, products, dH, rate, drivers=(),
                 gates=(), equilibrium=None, residue=None, clock=1, first_order=False,
                 closed=True, spend=None, sat=None, legacy=None):
        ...
def check(row, tol=1e-9):                       # rxn.py:~320: a closed row must conserve mass
    res = abs(sum(g for _s, g in row.reactants) - sum(g for _s, g in row.products))
    if row.closed and res > tol:
        raise ValueError("row %s: mass residual %g" % (row.id, res))
```

**One real row** (rxn.py:~591-600): calcining, CaCO₃ → CaO + CO₂. It is endothermic, at -1,783 J/g. The rate is Arrhenius, fitted to 90% calcined in 12 h at 1,000 °C for a 5 cm lump, and the equilibrium is lnK = a - b/T on the CO₂ partial pressure.

```python
_row("calcine", "gas_solid", {"CaCO3": 1}, {"CaO": 1, "CO2": 1}, "CaCO3",
     -1783.0, _calcine_rate(), drivers=(Linear("CaCO3"),),
     equilibrium=Equilibrium(math.log(4.137e12), 20474.0, {"CO2": 1}))
```

**The extent and the booking** (rxn.py:472-534). The extent is rate × drivers × gates × dt, capped by the reactant available and the room for products. An equilibrium row is clipped so it does not pass Q/K. Heat goes to the cell, and water and latent heat go to the `made` book:

```python
ext = k * drv * gate * dt
...
ratio = np.exp(np.clip(lnQ0 - lnK, -50.0, 50.0))          # Q / K
net = ext * np.clip(1.0 - ratio, -1.0, 1.0)
...
for row in rows:
    xi = extent(row, st, T, dt)
    nu = row.nu()
    for sp, g in nu.items():
        st.add(sp, g * xi)
    st.heat(row.dH * xi)
    st.chem = st.chem + row.dH * xi
    dw = sum(g for sp, g in nu.items() if sp in WATER_FORMS)
    dv = nu.get("H2O_g", 0.0)
    if dw or dv:
        st.book(water=dw * xi, latent=L0 * dv * xi)
```

**Where the reaction heat lands** (src/voxel/reactions.py:356-372). This path does not call `deposit()` or the matter-change gate. The pending energy change is added straight to `w.E`, and mass goes through `_edit_lump`. The lint lists that writer as kind OWN: it "closes its own books", with `made` holding the water and latent heat. A magic catalysis port (M6) would sit on this path, so the reviewer may want it routed through the gate first.

```python
Ef = w.E.reshape(-1)
tot = PE[self.idx] + self.dE
if w.E.dtype == np.float64:
    thr = np.zeros_like(thr)
go = np.abs(tot) >= thr
Ef[self.idx] = np.where(go, cur.astype(np.float64) + tot, cur).astype(w.E.dtype)
```

**The books** (src/voxel/ledgers.py:29-100). Each term has its owning topic, the only modules that may write it, a kind and a sign:

```python
dict(name="made", topic="T6", writers=("rxn",), via=("reactions",), kind="mass+energy", shared=False,
     parts=("water", "latent"),
     sign="signed grams of water, and joules of latent heat, a reaction row made or ate"),
dict(name="work_out", topic="T7", writers=("energetics",), via=("fatigue", "stairs", "mechanisms"),
     kind="energy", shared=False, parts=(),
     note="actor work -> work_out; an act never also books mech_in",
     sign="joules of mechanical work actors delivered to the world"),
```

**`deposit()` and the one-flow rule** (ledgers.py:~270-307). An act's joules are booked once: to `work_out` if there is an actor, to `mech_in` if there is none.

```python
def deposit(self, cells, J, actor=None):
    """THE ONE-FLOW RULE. Turn J joules into heat in `cells` and book them ONCE ..."""
    J = float(J)
    if J != J:
        raise ValueError("a deposit of NaN joules")
    J = max(J, 0.0)
    if J == 0.0:
        return "none"
    from . import mechanisms                  # the one writer of the books
    return mechanisms.deposit(self, cells, J, actor=actor, heat=self._heat_cells, debit=self._debit)
```

**`total_energy()`** (ledgers.py:223-237). Terms enter this sum only when the lane that owns them proves closure.

```python
return (float(self.E[~self.moving].sum())
        + sum(float(b["Es"].sum()) for b in self.bodies)
        + self.matter.energy()
        + self.gone.get("E", 0.0) + self.shed
        + (self.records_owned_E() if self.records is not None else 0.0)
        + (self.__dict__.get("gas_ke_J") or {}).get("ke", 0.0))
```

**The matter-change gate** (src/voxel/matterchange.py). The lattice stores E = (T - 20) × C, so a change of matter must move heat with it:
- matter that stays keeps its temperature;
- matter that leaves takes its share of heat to `gone["E"]`;
- matter that arrives brings its own temperature;
- the transformation's own latent or reaction heat (`extra_J`) is added to the cell, and the caller books it in its own term.

Every signed gram goes to `gone` unless the law converts matter into its own books. The motivating bug: at fixed E, a -5 °C stone cell that dissolved used to become -43,000 °C air.

```python
def matter_change(w, mask, *, mat=None, smass=None, fl=None, fvol=None, t_in=None, extra_J=0.0, cause="",
                  book_mass=True, to=None):
    ...
    E_new = np.where(has, E0 * (np.minimum(c1, c0) / c0s), 0.0) + np.maximum(c1 - c0, 0.0) * d_in + extra
    stored = E_new.astype(w.E.dtype)                       # what the lattice can hold: the rounding is booked too
    left = E0 - stored.astype(np.float64) + extra
    w.gone["E"] = w.gone.get("E", 0.0) + carried
```

**The lint** (tests/test_matter_change_lint.py). It walks every module's syntax tree and lists every write to E, smass, fvol, mat or fl outside the gate. That covers direct writes, view aliases, `np.add.at`, `copyto`, `putmask`, `out=`, rebinding the attribute, and numba kernels handed one of these arrays. Each allowed writer is named with a kind (FLUX, SOURCE, STATE or OWN) and a reason. A new unlisted write fails the test, and the OWN list may only shrink; it is at most 6.

## 2. The state layout, the material record, and the thin surface layers

**The lattice** (src/voxel/sim.py:196-345). It has shape (nx, ny, nz), with z up.

```python
def __init__(self, nx, ny, nz, voxel_cm=10, E_dtype=None):
    self.scale = voxel_cm / 10.0              # length ratio to the 10 cm reference
    self.vox_l = self.scale ** 3              # liters per voxel (10 cm ref = 1 L)
    self.cap = 1000.0 * self.vox_l            # ml of fluid one voxel holds
```

Every working scene passes `voxel_cm=5`. The default of 10 is stale.

| Array | dtype | Meaning |
|---|---|---|
| `mat` | uint8 | solid material id (0 = air) |
| `smass` | float32 | grams of that solid |
| `fl` | uint8 | fluid id |
| `fvol` | float32 | ml of fluid |
| `fpot` | float32 | the share of the fluid still active as a reagent |
| `E` | float64 (float32 on request) | heat above 20 °C, in joules, conserved; derived fields such as temperature stay float32 |
| `smoke` | float32 | grams of combustion gas |
| `o2` | float32 | oxygen, allocated on the first step |
| `rubble`, `moving` | bool | broken pieces; matter owned by the particle seam |
| `edge` | float32 | declared sub-voxel contact area, m² (the one shape 5 cm cannot draw) |
| `fallh`, `p_add` | float32 | free-fall height; pressure injected this tick |
| `vfall`, `fdrop` | float32, (nx, ny) | per-column fall speed and owed voxels |
| `eid` | int32 | the thing a cell belongs to |

**Lazy arrays,** made on first use (fields.py:765-776):
- `scomp` and `fcomp`: solid and fluid mix ids;
- `dmg`: damage;
- `bzone`: body-zone overlay;
- `ice_g`: grams of ice;
- `wood_sp`, `wood_grain` and `wood_bound`: wood species, grain axis, and bound water in the cell walls;
- `skin` and `char_d` (heat.py): skin temperature above the cell average, and char depth.

Records and surface layers are pools, each `None` until a scene needs it.

**The material record** (src/voxel/matrec.py). A frozen dataclass, one row per material, in SI units. `None` means the quantity does not exist for that material, and 0.0 means it exists and is nothing. Derived numbers are methods and are never stored.

```python
add(MatRec(
    key="stone", id=STONE, name="stone", family="mineral",
    rho=2700.0, cp=800.0, k=2.0, eps=0.9,
    E=5.0e10, nu=0.25, st=1.0e7, sc=1.5e8,
    sf=1.5e7, tau=2.0e7,                                             # (u)
    ductility=0.001, alpha=8.0e-6, H=6.0e9, gimp=3000.0,             # (u)
    KIc=1.5e6, weibull_m=10.0,                                       # (u)
    mu_class="rock", creep_n=40.0, t_R1_s=1.0,                       # (u) Atkinson and Meredith 1987: 30-50
    derate=_STONE_DERATE, ring=3.0e-4, span_ref=20, menu_name="stone",
    src="spec T9 v2 4.1", ...
```

**Thin surface layers** (src/voxel/layers.py, layer_data.py, layers_world.py).
- **Storage.** A sparse struct-of-arrays keyed by face, not a per-cell array. Each face holds a stack of up to 8 layers, top first, at 157 bytes per layer.
- **Lookup.** Two sorted arrays and `searchsorted`.
- **Exact books.** Mass and energy are exact, with ledgers in and out and a closure proof. Each mutating call returns host adjustments `(key, dE_J, dC_J_per_K)` for the skin node of that face's cell.
- **What is wired in the live world:** only soot deposition and an emissivity overlay. The module says the series resistance and heat capacity of a film are not wired.

```python
# Keys are int64: (tag << 58) | (id << 3) | face. tag 0 cell face (id = flat cell
# index, face 0..5 = +x -x +y -y +z -z), 1 record face, 2 body region, 3 outdoor.
def fresh_arrays():
    return dict(
        key=np.empty(0, np.int64), below=np.empty(0, np.int32),
        m=np.empty(0, np.float64), cover=np.empty(0, np.float32),
        por=..., adh=..., coh=..., t_wet=..., t_last=np.empty(0, np.float64),
        inside=np.empty(0, np.uint8), depth=np.empty(0, np.float32), pat=..., content=...,
        ckey=np.empty((0, NCOMP), np.uint32), cm=np.empty((0, NCOMP), np.float64))
```

**The body's persistent skin faces** (src/voxel/skinworld.py). They are stored per body, keyed `"bone|cell|direction"`.
- A face is made only when its exposure is hot (gas or liquid at 38 °C or more, a solid at 44 °C or more), and cool, unburned faces are pruned.
- Each face is its own 1-D column of 8 nodes down to 10 mm, carrying a temperature and burn and cold damage per node.
- Faces take convection from the neighbouring gas, a liquid boost, or contact with a neighbouring solid. There is no radiant flux, because the heat law keeps no per-face flux.

```python
BOUNDS_MM = (0.05, 0.10, 0.40, 1.00, 1.50, 2.00, 4.0, 10.0)
NODES = 8
def new_face(sheet=None, region="torso", T_start=33.0, T_core=T_ARTERIAL):
    return {"v": 1, "region": str(region), "dermis_mm": dm, "T": T,
            "omega": np.zeros(NODES), "omega_c": np.zeros(NODES), "q_in": 0.0}
```

**What this means for the reviewer's surface node.** Two pieces exist:
- the face-keyed, energy-exact layer pool;
- the body's 1-D multi-node face columns.

Neither is yet a general sub-cell thermal node on every exposed solid face. The layer pool's heat coupling into the face heat law is not wired, and the skin faces cover flesh only. So the 1-2 mm surface node is a generalisation of these two, not a new mechanism. It needs:
- a per-face flux in the heat law (today an empty seam, heat.py `_face_flux`);
- the pool's capacity and resistance coupled to that flux.

(This corrects the main session's note in docs/mark1-record.md section 13, which said the primitive already existed.)


## 3. World.step, one shadowed hook, and the exact-skip windows

**The class and its method resolution order** (src/voxel/sim.py:165-168). Methods resolve left to right through these bases, so `OutsideMixin` comes first.

```python
class World(OutsideMixin, LazyLawsMixin, HeatHistoryMixin, ReactionMixin, FickSolidsMixin, HumidMixin, LayersMixin, MechanismsMixin, FieldsMixin, FluidsMixin, HeatMixin, AirMixin, SupportMixin,
            BodiesMixin, SkeletonMixin, PoseMixin, PersonsMixin,
            PhysiologyMixin, SensesMixin, MotionMixin, HandsMixin, WillMixin,
            LedgersMixin, ThingsMixin, EventsMixin, PerceiveMixin):
```

**`World.step`** (src/voxel/sim.py:339-420, comments dropped). One fixed sequence of calls, each law gated on "is there anything to move".

```python
def step(self):
    self._tick_start()                       # before any law runs
    if self.slow is not None:                # the scheduler's hook (T5)
        self.slow.pre(self)
    ...
    self.matter.unrasterize()
    self.matter.step(TICK_S)
    self._law_bodies()
    if self._busy(self.fvol) or self.drops:
        self._law_flow(); self._law_stir(); self._law_head()
    self._law_grips(); self._law_footing(); self._law_support(); self._law_torque()
    self.matter.rasterize()
    self._after_raster()
    if getattr(self, "igniters", None):
        self._law_ignite()
    hot = self._hot_window()                 # ...and WHERE the heat is
    if hot is not None:
        self._law_conduct(hot)
        self._law_crack()
        risen = self._hot_window()           # conduction just MOVED heat, so
        if risen is not None:                # ask again before the weather works
            self._law_outdoors(risen)
    self._air_regions()
    if self._heat_busy():
        self._law_burn(); self._law_boil(); self._law_melt()
    ...
    if self._heat_busy() or self._mixing():
        self._law_o2()
    if self._pushed():
        self._law_air()
    self._law_identity(); self._law_bleed(); self._law_life()
    self._law_perceive(); self._law_will(); self._law_pose(); self._law_joints()
    ...
    self._tick_end()                         # what a tick reports at its end
    self.tick += 1
```

The comment above the laws states the rule: "Every gate below is PROVABLE rather than plausible... a law is passed over exactly when the thing it moves is absent." Setting `skip_quiet = False` runs everything over everything.

**One shadowed hook: `_tick_end`.** There are 7 definitions, in events.py:418, heathist_world.py:58, lazylaws.py:196, reactions.py:631, outside_world.py:112, wetmix.py:218 and woodwater.py:75.
- Six of them call `super()._tick_end()` first; lazylaws.py calls it last.
- The terminus is `EventsMixin`, which flushes the deferred events.
- The chain is cooperative, but nothing checks that each definition calls `super()`. The architecture audit lists that as a risk.

```python
# src/voxel/outside_world.py:112-115
def _tick_end(self):
    super()._tick_end()
    if self._in_step:
        self._uns_quiet, self._in_step = None, False

# src/voxel/heathist_world.py:58-63
def _tick_end(self):
    # World.step is defined in sim.py and wins over a mixin's step, so the
    # per-tick state step hangs on the end-of-tick seam, like reactions.py.
    super()._tick_end()
    if self.heat_history and self._hh:
        self._hh_tick()

# src/voxel/lazylaws.py:196-200  (the exception: it works first, then calls up)
def _tick_end(self):
    st = memo.get(self)
    if st is not None:
        st.live, st.mm, st.wdepth, st.hot, st.skipbump = False, 0, 0, None, False
    super()._tick_end()
```

**The exact-skip machinery.** `skip_quiet` is the master switch. `sleep_regions` is the finer switch, restricting a law to the cells it can change. Both default to True (src/voxel/sim.py:311-318; fields.py:122-124).

The dirty box is the axis-aligned bounding box of every cell where a predicate holds, grown by `pad`. It is None where the predicate holds nowhere (src/voxel/fields.py:843-856):

```python
def _window(self, there, pad):
    if not self.skip_quiet:
        return (slice(None), slice(None), slice(None))
    out = []
    for ax in range(3):
        line = there.any(axis=tuple(a for a in range(3) if a != ax))
        nz = np.flatnonzero(line)
        if not len(nz):
            return None
        out.append(slice(max(int(nz[0]) - pad, 0),
                         min(int(nz[-1]) + 1 + pad, self.shape[ax])))
    return tuple(out)

def _hot_window(self, pad=1):          # fields.py:690; asked twice per tick: heat moves one voxel per law that moves it
    return self._unsettled(pad)[0]

def _unsettled(self, pad=0):
    if self.skip_quiet and getattr(self, "lazy_exact", False):
        box = self._nz_window(self.E, pad)
        return _audit.check("unsettled", box, lambda: self._window(self.E != 0, pad)), []
    return self._window(self.E != 0, pad), []
```

These are the whole-lattice scans that section A measured: `E != 0` over 1.6M float64 cells, then reductions along the axes.

**The guard tests:**
- `test_ACTIVE_REGIONS_change_NOTHING` (tests/test_voxel.py:2505): every scene runs twice, once with whole-world sweeps and once with the skips on, and the two worlds must agree cell for cell.
- tests/test_sleep_regions.py adds a small fire in a corner giving the same bits with regions on and off, and a quiet region waking when heat, smoke or liquid reach its edge.

## 4. The twin protocol and the slow-time skip

**The scheduler hook.** `self.slow.pre(self)` in `step` is the whole per-tick cost (src/voxel/slowtime.py:598). It fires due processes from a heap, and folds or unfolds shadows.

**A jump of N ticks** is requested only at the driver level, never from inside a job, through `advance` (slowtime.py:834):

```python
def advance(w, ticks=None, *, seconds=None, until=None, who=None, approx=False,
            max_fine_ticks=None, sched=None):
    """...approx=False (the default) means tier 0 only, so golden and harvest can
    never get tier 1 by accident... With w.slow None or w.skip_quiet False this is
    exactly a loop of step()..."""
```

**The tiers:**
- Tier 0 is exact only.
- Tier 1 (`approx=True`) lets approximate twins and a thermal net own regions.
- A jump stops two ticks before the next event, so the real tick laws play the event.
- A failed jump backs off for 400 ticks.

**What a jump does** (slowtime.py:948-993, trimmed):

```python
def _jump(w, n, q, tier, sched):
    now = w.tick
    plan = q.plan
    ...
    if tier >= 1:
        sources, o2 = slownet.collect_sources(w, plan, n)
        if bool(w.E.any()) or sources:
            ok, info = slownet.advance_region(w, n, sched, sources=sources, o2_used_g=o2)
            ...
    for p, twins in plan:
        for _name, tw, ctx in twins:
            sched._book(w, tw.advance(w, p, ctx, n))
    _apply_resets(w, n, q.rates)
    ...
    w.tick = now + n
    return True, {}
```

**Quiet is proved, not counted** (src/voxel/quiet.py:566-592).
1. Cheap gates mirrored from `step` name the obvious blockers.
2. `probe` then runs one real PERIOD: the least common multiple of every `tick % n` gate in the laws, 600 when written.
3. The whole state is digested before, inside and after that period. The mid-period look catches state that leaves and comes back.

```python
def probe(w, tier=0, region=None, sched=None):
    w.step()                                  # warm-up so lazy caches exist
    d0 = digest(w, tier, region)
    c0 = read_clocks(w)
    n = period()
    mid = inside_point(n)
    for _ in range(mid):
        w.step()
    dm = digest(w, tier, region) if mid else d0
    for _ in range(n - mid):
        w.step()
    d1 = digest(w, tier, region)
    c1 = read_clocks(w)
    changed = sorted(set(diff(d0, dm)) | set(diff(d0, d1)))
    rates = {k: (c1[k] - c0[k]) / n for k in c0}
    return (not changed), changed, rates
```

**What the digest hashes.** The whole of `w.__dict__` is hashed with blake2b, apart from the non-state keys, the scheduler and a table of clocks.
- Arrays are hashed by dtype, shape and bytes, and floats as packed doubles.
- Containers are walked recursively.
- Persons and the MPM matter are split per key.
- An unlisted private stamp changes the digest. The answer is then "not quiet", a safe failure, never "quiet but changed".
- Under tier 1, the thermally driven arrays are zeroed inside the region a twin owns, so they may change there and nowhere else.

**The twin contract** (src/voxel/slowtwins.py:132-159; generalised in twinharness.py:1-20):

```python
class Twin:
    """Base class and protocol. Plain class: found by NAME in TWINS, never
    stored in a snapshot. `grade` is EXACT or APPROX; an APPROX twin states
    its `budget`: {fact name: (relative, absolute)}..."""
    name = "twin"; keys = (); grade = EXACT; budget = {}
    def applicable(self, w, p):  return False, "not implemented"
    def enter(self, w, p):       return {}
    def horizon(self, w, p, ctx): return []      # the first moment fine detail is needed again
    def advance(self, w, p, ctx, n): return {}   # returns fluxes: every ledger booked
    def power_w(self, w, p, ctx): return 0.0
    def o2_use_g(self, w, p, ctx, n): return 0.0
```

**The grades:**
- EXACT means bit for bit, to float rounding.
- APPROX means checked on facts within a stated budget, for example the body-heat twin's: air, wall and shed joules within 15% or 5 J; air rise within 25% or 0.02 K; core within 0.15 K; skin within 0.4 K.
- `twinharness.compare(...)` runs the full law and the coarse one from two identical worlds. It reports each fact's drift against its budget (`abs(drift) <= abs_ + rel * abs(full)`), checks that both worlds' conserved totals close, and, for EXACT twins, checks that the whole states are equal.

**An EXACT twin: `BreathTwin`.** It coarsens oxygen, metabolism, smoke and carbon monoxide for a sleeper in clean, still air. It refuses with a stated reason when the sleeper is awake, bleeding, burning, injured, or has smoke at the mouth. Its advance uses the tick law's own recurrence in closed form, with an error of 1.8e-12 over 432,000 ticks:

```python
def geo_relax(x0, target, r, n):
    """The closed form of the discrete relaxation x <- x + (target - x) r
    applied n times: target + (x0 - target)(1 - r)^n."""
    if n <= 0:
        return x0
    return target + (x0 - target) * _pow1m(r, n)     # (1-r)^n as exp(n log1p(-r))
```

**Booking across a jump.** Every `advance` returns a flux dict, and `Scheduler._book` applies it (slowtime.py:502). Energy leaving goes to `w.shed`, and mass going to the air goes to `w.gone`. A form's residual (its own totals before minus after) accumulates in `Scheduler.residual` and the skip report.
- **Main session:** a `slow_residual` ledger term is declared (ledgers.py:88-90), but no code writes a value into it. The residual lives only in the scheduler and the report. This is a gap to close before magic's long-lived objects (open doorways, annealing scars, charged knots) are allowed to jump.

## 5. The World, MPM and bonds handoff

**The contract** (src/mpm/matter.py:1-27). The lattice holds the authority for fields and laws. Matter that must move leaves it through one door, and units change only in this file.

```
This is a SEAM, not a plugin system ... It has one side today:
    promote(cells, vel, owner)   this cluster leaves the lattice
    step(dt)                     carry it
    unrasterize() / rasterize()  take it off the lattice before the laws that
                                 would try to move it; put it back before the
                                 laws that need to see it; and take back what
                                 those laws did to it (the write-back)
    aloft() / mass() / energy()  what the ledgers and the minds ask
```

**The order is fixed by the tick** (sim.py:357-374). This is "closed by ordering rather than by a memory".
- Support, torque and footing run while the moving matter is off the lattice, so they never see it and cannot re-promote it.
- Conduction, fire and sight run after `rasterize`, so they do see it.

**Promotion.** A promoted cell becomes `per_cell³` particles, jittered 5%. Each carries the cell's material, mass, heat, fluid, edge and thing id, and the cell is cleared. `claims` (src/bonds/store.py:112-160) sends crowns, rope and panes to bonds, along with named things when `bonds_named` is on. Anything else stays on the continuum.

**The write-back** (matter.py:1462-1508). The seam used to be one-way: a drawn block lost a torch's heat when its cells were emptied, a measured drift of -22,883 J. Now every change a law makes to a drawn cell is handed back to the particles drawn there:
- heat is shared by mass;
- grams by one ratio per cell;
- fluid only where the seam drew it;
- fire turns particles to char or ash, and a cell that became rubble cracks its particles.

**Who owns the fluid** (matter.py:1780-1828). The seam draws fluid only into cells that had none. A vat's acid stays on the lattice while its glass moves; overwriting it once deleted 1,000 ml in two ticks. The ledgers count the lattice's fluid except in cells the seam owns, plus the seam's own, including any pending write-back (ledgers.py:~189):

```python
return float(self.fvol[(self.fl == f) & ~self.matter.drawn_fluid].sum()) \
    + ... + self.matter.fluid(int(f)) + ...
```

**Bonds** (src/bonds/kernel.py:310-321). This is the Potyondy-Cundall bonded-particle model, with each bond a beam. It has stiffnesses EA/L, GA/L, EI/L and GJ/L, plus dashpots. A bond pushes its two pieces with equal and opposite forces and moments, so it adds no linear or angular momentum. A bond parts when the stress at the edge of its section passes the material's strength:

```python
mb_ = kb[b] * np.sqrt(hb0 * hb0 + hb1 * hb1 + hb2 * hb2)
mt = kt[b] * abs(tt)
st = fn_el / A[b] + mb_ * rb[b] / Ib[b]
ts = fs_el / A[b] + mt * rb[b] / Jb[b]
r = max(st / sig[b], ts / tau[b])
...
if r > 1.0:
    alive[b] = False
```

The lattice side cuts bonds when a cell cracks or burns to ash. Piece mass, centre and inertia are reweighed exactly when fire changes grams.

**Hands and forces: no path into particles or bonds.** `collide` (matter.py:1866-1870) raises `NotImplementedError`: "bodies stay on the lattice until arms and crouch migrate". Hands refuse cells the solver owns (hands.py:1016-1029), and a grip is a friction test on the lattice side (grip.py:74-107):

```python
def n_required(load_N, mu_s, n_eff=N_EFF):         # N_EFF = 2.0 opposed pads
    return float(load_N) / max(float(mu_s) * n_eff, 1e-9)
def capstan_hold(T_load_N, mu, phi_rad):            # Euler-Eytelwein
    return float(T_load_N) * math.exp(-float(mu) * float(phi_rad))
```

For magic this matters: a field pushing on matter that is in flight on MPM or bonds has no force port today. M1-M3 need one. The natural place is a body-force term in the particle and bond solvers, booked by the seam.

## 6. The mind link, perception records and the menu builder

**What the backend gives the mind** (src/voxel/mindlink.py:1-30, 297-363):
- its self-state (what it holds, what it feels, its drives);
- its percepts, which are the rows the perception law wrote;
- its beliefs: ways out it has seen, and places it tried and could not reach.

Control is inverted: the world steps and calls the policy at each decision (`will.py _decide`).

**A field becomes a perception record tied to its cause** (senses.py:1000-1058; perceive.py:252-356). A sound carries the event that made it. Each ear gets a level:
- spherical spreading;
- the mass law through walls;
- gaps, body shadows and foliage;
- the path around obstacles.

The record says only what the senses could tell: a sound heard through a wall has no actor unless the voice was known.

```python
ring = min(SOUND["ring"].get(int(m), 1e-7) for m in mats)
watts = ring * float(joules) / SOUND["impact_s"]
db = 10.0 * np.log10(watts / 1e-12) - 8.0
snd = {"tick": self.tick, "at": ..., "db": float(db), "who": who}
...
snd["src"] = ev
...
if lvl < SOUND["notice_db"] or not p["awake"]:
    return
rec = self._note(pid, "heard", src, verb=verb, actor_seen=who,
                 place=tuple(snd["at"]), db=float(lvl), data=sorted(data),
                 key=("heard", snd["tick"], tuple(snd["at"])))
```

Sight has the same shape. It integrates smoke extinction along the ray (217.5 per metre per g/L of smoke, scaled by the ambient light) against an optical-depth cutoff, then writes a record. A magic sense would be one more channel of this form: sample the field along a path, threshold it by the sensor's dials, and write a record tied to the casting event.

**The menu** (src/mind/core.py:143-210). It is pre-ranked to at most 16 options, always includes the do-nothing act, and is shown in canonical order, never by score, because a list sorted by score "tells a model the answer". A player's menu is never cut.

```python
place = [canonical(cat, o) + (o.key,) for o in options]
score = [max(a, b) + h for a, b, h in zip(prior, prior_avg, habit)]
best = sorted((i for i in range(n) if options[i].ok), key=lambda i: (-score[i], place[i]))
...
null = next((i for i in uniq if options[i].verb == cat.null_act.id), None)
if null is None:
    raise ValueError(f"a menu always has the null act ({cat.null_act.id}); bind it")
keep = uniq if player or len(uniq) <= cap else _prerank(options, uniq, score, null, cap)
keep = sorted(keep, key=place.__getitem__)       # CANONICAL order, never by score
```

**Scope, then act** (src/mind/scope.py). Up to 6 scopes (wait, keep, talk, deal, go, call), then up to 8 acts. The scopes partition the full menu, so nothing is cut. The default mode is still the flat 16-option menu (`MindConfig.menu = "flat"`).

**A pick becomes a job** (mindlink.py:791-850, 1198-1210). The verb's program (verbs.yaml) is a list of steps, each naming a limb, a menu row and a test over typed events. Rows are matched by payload (a goal cell, a thing id, a swing tag), never by label. Reactive mode makes zero model calls.

## 7. The magic lab's lattice code (lab/magicL)

**What exists.** lab/magicL/lgt.py is classical Hamiltonian compact U(1) lattice gauge theory with a compact matter phase and inertia, on a periodic cubic lattice:

```
H = sum E^2/2 + K sum_p (1-cos theta_p) + sum pi^2/(2 chi) - J sum_l cos(phi_i - phi_j - theta_ij)
Leapfrog (kick-drift-kick). Gauss law G = div E + pi is conserved to round-off by construction
(the matter kick moves E and pi by the same number; the plaquette kick has zero divergence).
```

```python
b = th[mu, s] + th[nu, smu] - th[mu, snu] - th[nu, s]
f = h * K * np.sin(b)
E[mu, s] -= f;  E[nu, smu] -= f;  E[mu, snu] += f;  E[nu, s] += f   # plaquette force, zero divergence
...
d = phi[s] - phi[sn] - th[mu, s]
f = h * J * np.sin(d)
E[mu, s] += f;  pi[s] -= f;  pi[sn] += f                           # matter kick: E and pi move together
...
th[mu, s] = _wrap(th[mu, s] + h * E[mu, s])                        # drift
phi[s]    = _wrap(phi[s] + h * pi[s] / chi)
```

- **The rest of `lgt.py`:** fixed external charges; an Andersen-type thermostat that redraws (E, π) at temperature T, then projects back onto Gauss's law with an FFT Poisson solve; and observables (plaquette, Higgs link, monopoles, vortices).
- **lab/magicL/euclid4d.py:** a control, Metropolis Monte Carlo of the 4D Euclidean Wilson action (Creutz, Jacobs and Rebbi 1979), reading Wilson loops and Creutz ratios.

**Result R2.1** (2026-11-24; pass rule fixed before the run):

| Result | Verdict | Detail |
|---|---|---|
| Gauss's law | holds | drift 1e-13 |
| Energy | holds | fluctuation about 2e-5 |
| Waves | supported | c = √(K⟨cos θ_p⟩) within 1% (1.908 against 1.913); with matter, the gap m² = J⟨cos d⟩ within 0.5% |
| Coulomb and Yukawa | supported exactly | in classical equilibrium the static potential is ½ρ(-∇² + χ)⁻¹ρ, independent of K, J, T and phase |
| Confinement | refuted (classical) | string tension 0 within 0.005; classical flux is continuous |
| Confinement (4D quantum-type control) | supported | |
| Monopoles | smooth crossover in 3D | |
| Phase boundaries | unclear | three regions visible, but the boundaries are crossovers that do not sharpen up to 16³ |

**The gap to L1-L2.** The code has one U(1) branch with continuous classical E. It has no integer or rotor-quantised flux, no Levin-Wen projectors, no second branch, and no cross-branch term. So L1-L2 are a new model, not an edit of lgt.py. What carries over:
- the diagnostics: Gauss residual, dispersion fit, Yukawa fit, monopole count, Wilson loops;
- the habit of fixing the pass rule before the run.

The stopped R2.2 run (quantised flux, a quantum rotor ground state by small exact or Monte Carlo methods, a second matter species) is the bridge.

## What preparing this found (main session)

1. **The 26 ms idle figure is not reproducible.** The lanes' benchmark room collapses under its own roof. A truly idle 1.6M room is 18.7 ms on base26 and 21.0 ms on the live tree. Half of it is whole-lattice change scans, and float64 energy made those scans about 3 times dearer.
2. **The structure check is O(world) during a large collapse** (about 1 s per check).
3. **The learned minds' thirst deaths have two causes,** neither of them a failed drink act:
   - nobody brings water to the laid-up;
   - a healthy elder can lock into a two-room walking loop with the drink on the menu.
4. **The reaction heat path bypasses `deposit()` and the matter-change gate.** It is an allowed OWN writer, but the magic catalysis port will sit on it.
5. **The `slow_residual` ledger term is declared but never written.**
6. **Nothing pushes on matter held by MPM or bonds** (`collide` is not implemented). Magic forces need that port.
7. **The surface node the reviewer proposes is partly built.** The face-keyed, energy-exact layer pool and the body's 1-D skin columns exist; the per-face heat flux and the coupling do not.
8. **The two-level menu exists, but the default is still the flat menu.**

