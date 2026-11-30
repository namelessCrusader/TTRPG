# MARK1: context for the reviewer (reply 2)

2026-11-29. This answers the five requests at the end of references/mark_1_reply_2.md and sets out Decision 9 (the build order) for the reviewer's view. The measurements were taken on the live tree (wave 15 batch 3, uncommitted), in the open idle room of docs/review-context-1.md section A, under the test lock. Code excerpts are verbatim, trimmed with "...".

## 0. Decision 9: the build order (for the reviewer's view)

**The current decided order:**
1. the wave 15 batch 3 follow-up;
2. smithing corrections, and the default climate (D7);
3. healing;
4. 15c: solids (one material record, rods, the articulated skeleton, adult bodies), the heart and perfusion, pharmacokinetics;
5. 15d: light;
6. 15e: gas-phase fire;
7. 16a: the primitive action layer;
8. 16b: knowledge and plans;
9. magic.

A playable voxel scene (MVP-1) was decided for "after batch 2 is committed" and has not been built.

**The options:**
- **(a) The reviewer's re-plan:**
  1. performance first, then gas flow on;
  2. 15c split, with the material record and rods first and the heart, perfusion and pharmacokinetics after a playable scene;
  3. a one-room voxel MVP plus a contact-only M1;
  4. the two-level menus as the default now.
- **(b) Fix and play first, magic last:**
  1. a performance-and-seams lane (the brick bitmap, version counters, cached footing, an incremental structure check, reaction heat through the gate, `slow_residual`, the hook lint, the force port);
  2. a gas-flow lane (refit the four fire calibrations to the real flow, subgrid mixing, wall drag, a compiled kernel, on for every world);
  3. MVP-1, one voxel room, with the two-level menus there and their behaviour changes declared;
  4. then 15c split, 15d, 15e, 16a, 16b, then magic.
- **(c) As (b), plus a contact-only M1 right after MVP-1,** as an early test of the magic ledger, store, ring-up, waste heat and fire hand-off, using existing laws and provisional constants. This relaxes, for one small slice, the owner's earlier rule that gas-phase fire, knowledge and primitives come before the first magic slice.
- **(d) Keep the current order.**

The main session recommends (c). The owner will decide after the reviewer's view.

**An interaction found while preparing this.** The lazy-exact speedups switch themselves off in any world with a climate: `_lz_on` requires `climate is None` (lazylaws.py:~205-209; the docstring says "a world with a climate keeps its own gates"). D7 gives every world a default climate, so as built, D7 would turn the lazy speedups off everywhere. Either the lazy path learns the outdoor laws first, or D7 waits for that. This is a further reason to put the performance lane before the D7 climate lane.

## 1. Footing and body heat

### 1.1 What the profile says

These are the open idle room's figures: one person standing, 1.6M cells, 100 ticks timed, median of 3.

**`_law_footing`: 4.9 ms a tick.** Almost all of it is one callee. Over 80 profiled ticks, `persons._person_cells` costs 0.387 s of footing's time, while `_underfoot`, `_overbalanced` and `_pulled_over` together cost under 0.03 s. `_person_cells` triggers `_claim_bodies` once a tick, which rebuilds every person's cell set from whole-lattice arrays (excerpts below).

**Body heat (BodyWorld): step mean 41.5 ms, against 21.0 ms without it (+20.5 ms).** The body model itself (`_law_life`, which runs the body law once per body second per person) costs 3.0 ms. The rest is laws woken because warm flesh makes E nonzero:

| ms per tick | Law or helper |
|---|---|
| 8.1 | `heat_capacity`, called 10.5 times a tick |
| 4.1 | `_unsettled`, 7.3 calls |
| 3.6 | `_law_burn` (`_burn_cells` 2.2) |
| 3.2 | `_law_conduct` |
| 2.9 | `_law_o2` |
| 2.8 | `burning` |
| 2.6 | `_law_air` |
| 2.2 | `_law_outdoors` |
| 2.2 | `_law_rise` |
| 1.4 | `_law_melt` |
| 1.35 | `_surfaces` |
| 1.3 | `_hot_window` |
| 1.1 | `_surface_geometry` |
| 1.0 | `_floor` |
| 1.0 | `_law_skin_water` |

By function, the top costs are:
- `_same_as_key` (whole-array cache compares): 4.9 ms a tick;
- `_nz_window`: 4.4;
- numpy reductions: 3.5;
- numpy `nonzero`: 3.5.

So the reviewer's bitmap and version counters attack exactly the body-heat cost. The heat-capacity cache alone is rebuilt or compared about 10 times a tick.

### 1.2 The code

**The footing law** (motion.py:1253-1315). It loops over people; for one balanced standing person the path is claim, `_claim_cells`, `_underfoot`, `_pulled_over`, `_overbalanced`, then on to the next person.

```python
    def _law_footing(self):
        ...
        aloft = {b.get("owner") for b in self.bodies} | self.matter.aloft_owners()
        holders = {q["dragging"]: q for q in self.persons if q.get("dragging")}
        for p in self.persons:
            ...
            comp, sl = self._person_cells(p)
            if comp is None or not comp.any():
                continue
            cells = self._claim_cells(p, comp, sl)
            ...
            standing = self._underfoot(cells)
            if standing:
                over = self._pulled_over(p, cells)
                if over is None:
                    over = self._overbalanced(p, cells)
                    if over is None:
                        if p.get("_reflex") or p.get("_v"):
                            self._steadied(p, cells)
                        continue
```

**The claim: the whole-lattice step, rebuilt every tick** (persons.py:78-93, 154-205, 310-322):

```python
        if p.get("_claim_tick") != self.tick:
            self._claim_bodies()
        return p.get("_claim_mask"), p.get("_claim_sl")
...
        flesh = (self.mat == FLESH) & ~self.moving
        lab = np.where(flesh, self.eid, 0)
        ...
        if live and (flesh & (lab == 0)).any():
            self._adopt_flesh(live, flesh, lab)
        ...
        for q in self.persons:
            ...
            mine = None if gone else self.body_by_eid(q["eid"], lab)       # lab == e: one full mask per person
            if id(q) in here and mine.any():
                self._own_claim(q, mine, (slice(0, nx), slice(0, ny), slice(None)))
...
        got = np.argwhere(mask)                                            # a full-lattice scan
        cells = frozenset(zip(got[:, 0], got[:, 1], got[:, 2]))            # a Python set of every flesh voxel
        q["_claim_mask"], q["_claim_sl"], q["_claim_tick"] = mask, sl, self.tick
```

Each tick, for everyone, it computes `mat == FLESH`, `~moving`, `np.where(flesh, eid, 0)` and `(flesh & (lab == 0)).any()`. For each person it computes `lab == e`, `np.argwhere` and a frozenset of tuples. Nothing is windowed to the person's box, and nothing checks whether the flesh moved.

The rest of the law (`_underfoot`, `_overbalanced`, `_footing`, `_contact`) works on the person's own cells, vectorised. A cache keyed on the person's eid-cell version would make an idle standing person nearly free.

**Body heat: the gate and the stagger** (bodyworld.py:36-41, 182-205; `BODY_PERIOD = 40` at bodyheat.py:63):

```python
class BodyWorld(BodyHeatMixin, ColdWorld):
    E_dtype = np.float64
    body_heat = True
...
    def _law_life(self):
        super()._law_life()
        if not self.body_heat:
            return
        period = self._bh_period()
        for p in self.persons:
            if (self.tick + p.get("pid", 0)) % period:
                continue
            h = p.get("heat")
            ...
            self._bh_follow(p, h)
            self._bh_sync_in(p, h)
            self.bh_second(p, h)
```

**Following the body once a body second** reads the claim mask's whole-lattice window (bodyworld.py:150-173):

```python
        mask, sl = self._person_cells(p)
        sub = bz[sl]
        sel = mask & (sub > base) & (sub <= base + BN.NZ)
        cells = np.argwhere(sel) + off
        if len(cells) == len(h["cells"]) and np.array_equal(cells, h["cells"]):
            return
```

**The node update** (bodyheat.py:380-607, `bh_second`) works per flesh voxel, but has O(zones × n) loops and `np.add.at` scatters:

```python
        zw = {TI.ZONES[z]: float(C[(zi == z)].sum()) for z in range(BN.NZ)}
        ...
            for zn, wt in EN.heat_share(EN.USE[row], zw).items():
                z = TI.ZONE_INDEX[zn]
                m = zi == z
                if m.any():
                    work_v[m] += power * wt * C[m] / C[m].sum()
        ...
        for z in range(BN.NZ):
            ev = BN.evap_zone(Tz, e, g["A_true"][z], hc, sweat_zone[TI.ZONES[z]], film[z], dt)
            msk = np.nonzero(sh[surf] * (zi[surf] == z))[0]
            if len(msk):
                wts = Av[surf][msk]
                Qs[msk] -= ev["latent_w"] * wts / wts.sum()
        ...
        Tn, Tp1, B = TI.pennes_step(T_all, C_all, g_all, Q_all, dt, Tp, h["C_pool"], Q_o, eps_all)
        self._bh_write(idx, E1, s1)
```

**The wake cost, in the code's own words** (lazylaws.py:1-8):

```
A warm body keeps "heat is here" true for ever (E != 0), so every law that
asks it wakes and sweeps the whole lattice: the burn law, the oxygen law, the
pneumatic air law, a dozen derived-field checks. The person's own cells are a
few thousand voxels of 1.6 million; the rest of the world is at rest and
contributes nothing.
```

**The switch-ledger row** (switches.py:106-113). It says the first person costs +15.5 ms against a ceiling of +10, and each extra person about +1.5 against +3. What is left of the wake, per the row: the conduct law 4.8 ms, its geometry check 3.0, the air law 4.1 on its coarse 25k-cell passes, and the whole-lattice `T()` that `_law_life` asks for.

## 2. Gas flow and momentum, and the structure check

### 2.1 Gas flow (src/voxel/gasflow.py, gasmom.py; off by default, `air.GAS_FLOW = False`)

**Two corrections to the reviewer's premise.** Only the face momentum is semi-Lagrangian; heat, smoke and O₂ are carried by a van Leer limited, flux-form upwind scheme at voxel level. And the pressure step is a real projection: Jacobi-preconditioned conjugate gradients, warm-started.

**State.** A coarse MAC grid of 20 cm cells (4 voxels): float32 face speeds per axis and a float64 potential φ per cell. Wall openness per face comes from the voxels' porosity lanes, so a one-voxel wall inside a cell still shuts the face. The geometry is re-read every 20 ticks.

**The constants that matter for drag and turbulence** (gasflow.py):

```python
GAS_DRAG = 0.75          # 1/s ... (no-momentum drag)
GAS_ENTRAIN = 0.05       # scalars diffuse with K = GAS_ENTRAIN * (cell width) * (local speed)
GAS_RI_COEF = 3.33       # Munk and Anderson (1948) ... K0 (1 + 3.33 Ri)^(-3/2)
GAS_DRAG_QUAD = 0.0      # du/dt = -GAS_DRAG_QUAD * |u| * u / (cell width). Zero until a check wants it
GAS_DRAG_MOM = 0.4       # 1/s. The steady drag while momentum is carried (fitted jointly to Alpert, Heskestad, Zukoski)
GAS_MOM_CORRECT = True   # the MacCormack correction of the momentum step
GAS_MIX_MOM = 1.0        # momentum mixes with GAS_ENTRAIN times this
GAS_CFL = 0.8 ; GAS_SUBSTEPS_MAX = 8 ; GAS_UMAX = 60.0
```

**The tick:**
1. Momentum is advected semi-Lagrangian with a MacCormack correction and a min/max clamp, then mixed, then dragged (toward the wind speed outdoors).
2. Buoyancy is added on the vertical faces, from each cell's excess temperature; the expansion source comes from warming.
3. Projection: the divergence is built and φ solved by PCG (tolerance 1e-5, at most 400 iterations), then the face speeds are corrected.
4. Courant substeps for the scalars; above 8 substeps the whole flow is slowed, which is a hidden speed cap.
5. Flux-form scalar carry.
6. Scalar eddy mixing.

```python
# gasmom.py:92-126  semi-Lagrangian momentum, MacCormack, max-principle clamp (numpy, over the moving box)
for c in range(3):
    P = _grid(sub[c].shape, c)
    V = [sub[c] if b == c else _sample(sub[b], b, P) for b in range(3)]
    Pd = [P[a] - k * V[a] for a in range(3)]
    if correct:
        fwd, lo, hi = _sample(sub[c], c, Pd, want_range=True)
        Pb = [P[a] + k * V[a] for a in range(3)]
        back = _sample(fwd, c, Pb)
        new = fwd + np.float32(0.5) * (sub[c] - back)
        new = np.minimum(np.maximum(new, lo), hi)

# gasmom.py:143-197  the only subgrid mixing of momentum: K = alpha * H * |u_cell|
spd = np.sqrt(vc[0] ** 2 + vc[1] ** 2 + vc[2] ** 2)
k = np.float32(alpha * H) * spd
kk = np.minimum(0.5 * (kf[lo] + kf[hi]) * coef, np.float32(kmax))   # capped at 0.1
q = kk * (f[hi] - f[lo]); f[lo] += q; f[hi] -= q

# gasflow.py:1073-1088  scalar eddy diffusivity, damped in stable layers
kc = (GAS_ENTRAIN * H * speed).astype(np.float32)
kc = (kc * (1.0 + GAS_RI_COEF * n2 * H * H / (speed * speed + GAS_RI_U0 ** 2)) ** -1.5)
```

**What is missing, in the code's own terms.**
- **No strain-rate closure:** K depends only on local speed, so a slow lee eddy gets almost no mixing.
- **No wall model:** wall drag is only the openness factor on swaps plus the uniform linear drag `GAS_DRAG_MOM`.
- **A quadratic drag hook exists but is zero** (`GAS_DRAG_QUAD`).

The switch ledger's own exit conditions name the fixes:
- `gas.drag_mom` is replaced by "a wall-friction (shear stress at solids) law";
- `gas.mix_mom` by "a turbulence closure (Smagorinsky or k-epsilon)";
- `gas.max_principle` (a heat clamp, needed because the voxel fluxes seen through the pores are not divergence-consistent with the cell projection; once a dead-end voxel reached 2,500 °C at a 1,000 °C flame) by "cut-cell face fluxes".

**Energy.** The kinetic energy is booked (`gas_ke_J`):
- buoyancy and push work are debited from the cells' heat;
- everything else the kinetic energy loses (drag, mixing, the advection's numerical viscosity, kinetic energy leaving at the edge) is booked as dissipation and returned as heat, weighted by where the kinetic energy is.

So a new drag or turbulence term is booked automatically (tests/test_gasflow_ke.py).

**Cost.** The stencils and flux kernels are numba. Still numpy or Python every tick:
- all of gasmom.py;
- the buoyancy;
- the divergence build;
- the PCG vector algebra;
- the velocity update from φ;
- the Courant sums;
- the eddy diffusivity;
- the kinetic-energy booking;
- the per-field slicing in the scalar carry.

The forge costs +6.4 ms against a ceiling of 2-5. The ledger row estimates that one fused pass for the heat, smoke and O₂ carries would save 1.6 ms of that.

### 2.2 The structure check (src/voxel/matlaws.py, matbeam.py)

**When it runs.** Every 10 ticks, or 40 while something structural is hot, or 2 after a break. Each time, a full `w.mat` comparison against a stored copy gives the changed cells, flesh and air swaps excepted.

**The crop** (matlaws.py:216-246). It is one bounding box of all changed cells, grown by 24 cells (1.2 m) sideways, running from the floor to the top solid; its edge counts as a support. Member extraction and load accumulation run over the whole crop. Only the final analysis is filtered to members within 4 cells of a change:

```python
pts = np.concatenate([np.asarray(a, np.int64).reshape(-1, 3) for a in want])
lo = np.maximum(pts.min(0) - CROP_MARGIN, 0)
hi = np.minimum(pts.max(0) + CROP_MARGIN + 1, w.shape)
zt = np.flatnonzero(solid.any(axis=(0, 1)))
lo[2], hi[2] = 0, int(zt[-1]) + 2
...
m = B.extract_members(sub(solid), fill, mat, eid, ..., edge_supports=True)
loads = B.accumulate_loads(m, W)
...
res = B.analyse(m, rec, loads, only_runs=runs, only_cols=cols)
```

**Member extraction** (matbeam.py:716-817) is rebuilt from scratch on every call:
- a per-layer loop over the hanging member cells;
- a pure-Python 4-connected flood fill over sets of (x, y) tuples (`_components`);
- Python loops building runs and columns.

**Load accumulation** (matbeam.py:1070-1171) allocates dense (2, nx, ny, nz) float64 arrays and sweeps from the top down, so each layer depends on all the layers above it.

**Why a roof collapse costs about 1 s per check, and keeps costing it.**
1. The changed cells span the whole slab, and one bounding box plus 1.2 m becomes the whole roof.
2. The broken cells become the next dirty set, so the check repeats every 2 ticks over the same box, rebuilt from scratch, for as long as the collapse lasts.

**What could be kept between calls:**
- members per hanging component, re-extracted only where a cell changed;
- the load arrays, re-swept only from the highest changed layer and only down the columns whose load can change;
- per-cluster boxes or a dirty mask instead of one bounding box;
- the 4-cell filter applied before extraction, not after;
- column sections cached per column.

The whole-world `np.array_equal` and the whole-world temperature in the veto itself would go to the brick bitmap and the version counters.

## 3. How the learned mind scores options and learns (lab/mindL)

**The arm traced** (household.py, childhood.py). Stage B2's "full" arm is `run_full(arm="off", extra=childhood.ADULT)`, with drives2 `SCBDW`, per-person drive dials, `watch_age`, `taste`, and effects on. Note that `arm="off"` means **acquired concerns are off**. Traces are off too (`traces=False`, so the TD learning is one-step).

**The pick** (mind.py:471-477). The logit is the plain sum of the terms divided by τ = 0.01, then softmaxed and sampled:

```python
def pick(self, w, p, opts, menu, need, s):
    T = self.terms(w, p, opts, menu, need)
    score = sum(T.values())
    pi = softmax(score / self.cfg["tau"])
    a = int(self.rng.choice(len(opts), p=pi))
```

With τ = 0.01, a score gap of 0.05 is a probability ratio of about 150, so the policy is close to a hard argmax.

The probabilities in docs/review-context-1.md section B are this softmax π: the trace read `Step.pi` from the mind's last step, not the one-hot readout of `PerCharacter.probs`. So Gran's 1.0 against 0.0 is the real policy.

**The terms** (mind.py:399-453):

```
actor     = W[verb] . Z + U[verb, target]         (learned; Z = [1, option features, all needs, dest relief])
habit     = 0.05 * habit.strength(room, act)
valence   = 0.5  * val.value(cue)                  (liking of a person, room or thing; lr 0.2)
world     = 1.0  * D.drop(kind, need, wm.predict(menu))   (the option's own predicted relief, in drive units)
dest      = b_dest(1.0) * gamma(0.98)**dur * relief_at(destination)    (walk options only)
partner   = b_partner(2.0) * fx_term(...)          (a person's likely answer x its past effect on my needs)
episodic  = 0.5 * ep.lookup(...)
curiosity = 0.5 * cur.bonus(...)
concern   = (absent in this arm)
```

**Need by destination** (mind.py:272-328):

```python
for i, o in enumerate(opts):
    if self.moves_me(o, p.room):
        if o["target"] not in rel:
            rel[o["target"]] = self.relief_at(o["target"], p.kind, need, raw)
        menu.Z[i, -1] = rel[o["target"]]
...
def relief_at(...):          # the best remembered act at the destination, rescaled to the needs now
    Z[:, c0:c0 + nd] = need
    ...
    scale[r] = np.clip(float(raw[col]) / max(float(x[2]), 0.1), 0.0, 4.0)
    Z[:, k] *= scale
    pred = np.einsum("ndz,nz->nd", self.wm.M[vs], Z)
    return float(max(0.0, self.D.drop(kind, need, pred).max()))
```

What the code does:
- The relief available here is **not** subtracted.
- The travel discount is `0.98**dur`, a few percent.
- A remembered option's need is rescaled by need now over need then, floored at 0.1 and clipped at 4. So an act remembered when the need was small can count up to 4 times its live value.
- Remembered options are never invalidated. A remembered barrel counts even if it is now empty or out of reach.

**The reward** (drives2.py:121-143; mind.py:539-573; actor_critic.py):

```python
def D(self, kind, need):
    e = self.errors(kind, need)                     # weights * max(0, need - setpoint)
    return (e ** self.n).sum(axis=-1) ** (1.0 / self.m)     # convex (Keramati-Gutkin), m in [1.5, 3], n = m + [0.5, 2.5]
def reward(e0, e1): return e0 - e1
...
r = self.D.reward(st.E, E)                          # own drive, pick to next decision
delta = r + gamma**dt * V(s') - V(s)                # TD(0), semi-Markov; no traces in this arm
critic: c += 0.1 * delta * s / |s|^2
actor:  W[v_a] += 0.01 * delta * z_a ;  W[v_b] -= 0.01 * delta * pi_b * z_b ;  U likewise
```

**"Ask for a drink" and "bring X a drink"** (world2/world.py:1297-1327, 1703-1731):
- **The asker.** An ask only records a request on the other person. It changes nothing in the asker's body, so its world term is about 0, and its reward is 0 unless water arrives within the step. Its only route to value is the partner term, which is about 0 when no carer has ever answered an ask with water.
- **The carer.** A bring costs the serve plus a walk there and back. The carer's reward is the change in its own drive only, so it is zero or negative. With concerns off, nothing rewards the target's relief; the target's affection for the carer rises by 0.3, but the carer's learner never reads that.

**The equations behind the two failures, as the code reads** (to be confirmed with the per-term logs `Mind.last["terms"]` at those decision points):
1. **Gran's loop.** In the cellar, "walk to the kitchen" gets `0.98**dur × relief_at(kitchen)`, the best remembered kitchen act rescaled up to 4 times with nothing subtracted for what is here. "Drink from the barrel" gets only its live `drop(wm)`. With τ = 0.01 the walk wins at probability about 1. The same holds in reverse in the kitchen.
2. **Jon's death.** No carer is ever rewarded for bringing water (concerns are off in this arm), so no one brings it. "Ask" therefore never pays, so it is never chosen. "Praise" wins through terms not yet traced (valence, partner, curiosity or habit). At τ = 0.01 a small edge repeats 250 times a night, and habit grows with each repeat.

**What this changes in the main session's earlier reading** (docs/review-context-1.md section B).
- The care failure is partly a design gap of the arm, not a learning failure: the B2 "full" arm had no channel through which caring could pay.
- The next lab step is therefore not only Gran's destination fix. It also needs:
  - a full arm with acquired concerns on;
  - a look at τ: 0.01 makes every small score gap decisive.

## 4. Conduction, the face-flux seam, and the outdoor sky sink

**Conduction** (heat.py:1791-1997). An explicit face-by-face pass per axis over the window, numba-compiled with an exact numpy twin.
- The face conductance is the harmonic mean of the two half-cells' k times dx, plus radiation across the pores of porous cells. Solid-gas and solid-liquid faces use h·A times the two area factors instead.
- Each face is an exact two-body relaxation over the tick, `(1 - e^-x)/x` with `x = G dt / C_eff`, then clipped at 15% of the two nodes' gap.
- A gas-facing side meets its neighbour with its **skin**, a buried side with its **core**.
- The cell's E stays the one conserved quantity; the skin only redistributes heat inside the cell.

```python
ua = (sa & ~sb) | (wa & gb)                  # a meets b with its skin
uc = (sb & ~sa) | (wb & ga)
Ta = np.where(ua, Ts[a], Tb[a]); Tc = np.where(uc, Ts[b], Tb[b])
...
xr = G * dt * (Ca + Cc) / np.where(okc, Ca * Cc, f32(1.0))        # g dt / Ceff
...
lim = f32(FACE_CLIP) * np.minimum(Ca, Cc) * np.abs(d)
q = np.clip(q, -lim, lim)
```

**The skin is already a sub-cell surface node, but one per cell.**
- **Depth:** physical, `sqrt(a × 126 s)` (`SKIN_T` in materials.py).
- **Capacity:** `min(ρc × depth × open-face area, 0.5 × the cell's own)`, so it scales with the cell's face area.
- **Who has one:** only cells whose depth is under a quarter of the cell (iron, tin and lead have none).
- **Persistent state:** one float32 per cell, the skin's temperature above the cell average.

**The empty seam** (heat.py:2090-2094). It is read-only by contract and cannot write back:

```python
def _face_flux(self, sl, fluxes):
    """THE SEAM for the flux readout (T10): called once a tick, after the
    face law, only when the bundle asks (`ff`), with the joules each face
    carried, one array per axis, signed from the lower cell to the higher.
    Nothing to do by default; a reader must write nothing back."""
```

The plug for a layer or a garment is elsewhere: faceenv.py's overlay puts a series resistance and an area factor on the exchange at faces where a surface cell meets gas or liquid (`exchange_np`, `series_np`). So the 1-2 mm surface node needs two things. The skin must go from one node per cell to one node per exposed face; and the overlay's series resistance and the layer pool's heat capacity must couple into the exchange. `_face_flux` stays a readout.

**The ignition path and why it depends on cell size** (heat.py:2302-2305, 2451, 1437-1501).
- Ignition reads the skin temperature `T + skin`.
- The igniter puts `watts × dt` into one whole cell, and the skin gets `q/Cs` on top.
- Cs scales with the cell's face area (dx²), so the same watts raise a 5 cm cell's skin a quarter as much as a 2.5 cm cell's.
- The neighbours' conduction (G scales with dx) and the 0.5 × own cap (mass, dx³) change with dx too.

(Main session: part of the fix is the source. An igniter should deliver a heat flux in W/m² over its contact area, not watts into a cell. With a per-face skin node of physical depth, ignition time would then be independent of dx.)

```python
# heat.py:2451
w = ((self.mat == m) & (self.smass > 0) & (Tsur >= ign) & (n_open > 0))
# flame():
E += q
if u.has.any():
    s[u.has] += q * (1.0 / u.Cs[u.has] - 1.0 / u.C[u.has])
```

**The outdoor sky sink** (outside_world.py:305-411; outside.py:488-658; climate.py:455-476).

How radiation leaves outdoor and indoor faces:
- **Outdoor faces** radiate to a per-cell environment temperature, `T_env⁴ = (w_sky T_sky⁴ + (n_out - w_sky) T_out⁴) / n_out`.
- **The sky weight:** an up face adds the sky-view factor ψ (Johnson and Watson 1984: the mean over 16 directions of cos²β, out to at most 12 m); a side face adds 0.5ψ.
- **The sky temperature** is Berdahl and Martin's clear-sky emissivity plus cloud: `T_sky⁴ = (1 - cloud) T_clear⁴ + cloud T_cb⁴`.
- **Indoor faces** exchange through their room's single radiant node. Surfaces at 450 °C and above radiate to that node.

The air, the ground and the sun:
- **Outdoor air** relaxes toward T_out at 1/s where it touches a surface and 0.1/s in free air, exact and clamped. Plumes (100 K above T_out, or smoky) are left alone.
- **The ground reservoir** exchanges only through the bottom layer, with a fixed k of 2.0 W/m K (a TODO says to use the cell's own k).
- **The shortwave (sun) seam** `sw` exists in the radiation kernel but every call passes 0.0. Hence the climate code's own rule: a diurnal climate only at night or overcast, since a clear daytime sky would wrongly chill sunlit surfaces.
- **The climate** is published every 40 ticks. The outdoor cache refreshes every 8 ticks, and only on a change of structure.


## 5. The M1 design and the list of impossible combinations

### 5.1 M1 as designed (docs/magic-design.md Q16; PHASE 2)

**The slice.** The fireball from a gem, as the first end-to-end proof, "because it tests the ledger, the store, the trigger and the site heat with the fewest pieces, and it uses fire and combustion that already exist."

**The design numbers:**
- **The energy.** A fireball needs about 0.9 GJ (about 200 kg of TNT). All the fat in a body holds about 0.37 GJ, so body-only magic is weak by physics, and strong magic needs a store or the local field.
- **The store.** A charged crystal with density, leak and barrier. A pocket gem holding one fireball must beat chemistry by 100 to 1e4 times; a great gem of 9 g at 1e5 MJ/kg sits between chemical and nuclear densities. Each material class has a cap, and over-driving a store cracks or melts it.
- **The effect,** as first written: `Effect(store(gem), sphere 6 m at a seen point, heat 0.8 + light 0.1 + kinetic 0.1 of 0.9 GJ, impulse)`. It takes about 35-40 bits of pattern, about 1 s by voice.
- **Why it works:** the pattern is only a valve. "Small push, big release" is lawful when something already holds the energy, so lighting fuel with a few kJ releases MJ, and a trigger on a charged gem releases what the gem holds and no more.

**The tests, fixed before building:**
1. A 9 g gem at 1e5 MJ/kg releases 0.9 GJ ± 1e-9 in the ledger, with work, light and site heat summing to 1.
2. The trigger gain E_released / E_trigger is reported.
3. A release never exceeds the store.
4. Over-driving past the cap cracks the gem.
5. The leak follows exp(-t/τ).
6. A critical-size pile of fuel ignites and a smaller one does not (Frank-Kamenetskii: slab 0.88, cylinder 2.0, sphere 3.32).

**The reviewer's proposed change: a contact-only M1.** No projection to a seen point: ring-up, store, waste heat and the hand-off to fire happen at the gem's own and adjacent cells, so no throwaway beam code is written before M3. Under that change:
- tests 1-5 stand unchanged;
- test 6 becomes the gem igniting what touches it (a critical fuel pile beside the gem);
- the 6 m sphere moves to M3.

### 5.2 The combinations known to be impossible (docs/magic-records.yaml, 33 entries)

A proposal is checked against these first.
1. A scalar (spin-0) magic field with A2: a scalar couples to all matter with one sign.
2. A classical continuous-E compact U(1) medium with electric confinement of static charge (lab R2.1, exact).
3. Charge-1 condensing matter with three sharp phases (Fradkin-Shenker: confined and Higgs are one phase).
4. Chameleon-type screening by bulk density with A2.
5. A radiated push at light-like speed holding 50 kg at modest power (force = power / speed, about 5 GW).
6. An explicit field update on 5 cm voxels at 25 ms at light-like speed (stable only to about 1.15 m/s).
7. A perfectly returned, uncorrelated catalyst, an enabled change, and exact conservation (the pattern's wear or correlation pays).
8. Raw synchrony amplitude as the coupling measure, with anaesthesia unable to cast.
9. Emergent light in the classical medium with a derived speed (it is quantum only).
10. The vortex-charge duality as exact in 3+1 dimensions.
11. V2 (the mind shapes the field directly) with A2 and Q2.1.
12. Belief making reality, with A5.
13. True creation of mass, with A6.
14. An exact copy of a person, with a finite information budget.
15. Planting beliefs in strangers.
16. A monthly forecast.
17. Information bits as an energy budget.
18. Alice threads with the electromagnetic mixing, or with Meissner borders (D2).
19. A constant-coefficient coupling to reaction affinities in matter at rest (Onsager: a free-energy machine).
20. Raw entropy production as the coupling measure, with brains out-coupling sunlit rock.
21. Exact charge-conjugation symmetry (no leftovers) with the weak electromagnetic link.
22. An enzyme-scale field projected through open air, for catalysis at a distance (air breaks down at about 0.03 MV/cm).
23. Unconstrained dynamic adjacency (full quantum graphity) with stable flat 3D space.
24. A ring that only lowers long-range link cost, giving clean paired doorways (it frays into disordered locality).
25. A pocket made by stretching lattice links, with fixed physics inside.
26. A doorway gate set by raw energy density, under G4's extreme environments.
27. A slow-air pack by a flat huge refractive index, with A2 and no Cherenkov static.
28. A vacuum top speed for magic below fast electrons' speeds, with quiet metals and lightning.
29. Independently set wave speeds on a global-clock lattice, with no preferred-frame leak.
30. A magic climate preset that overrides temperature, with A3 and a traceable cause.
31. Sign-free Euclidean quantum Monte Carlo with chiral twist terms or Berry phases.
32. A quasi-static field re-solved from new positions with forces from the old field, with exact energy closure.
33. Thermal hiss materialised in every warm voxel every tick, with an idle world paying almost nothing.

## 6. What preparing this found (main session)

1. **Footing's 4.9 ms is the per-tick claim rebuild.** It is a whole-lattice eid scan with a Python set of every flesh voxel, rebuilt whether or not the flesh moved. A version-keyed claim makes an idle person nearly free.
2. **Body heat's +20.5 ms is mostly the laws a warm body wakes,** with heat capacity rebuilt or compared 10 times a tick. The body model itself costs 3 ms. So the reviewer's bitmap and counters are the fix for body heat as well.
3. **The lazy-exact path is off in any world with a climate,** so D7 as built would switch it off everywhere. Do the performance lane first.
4. **The gas flow has no strain-rate closure and no wall model;** only the eddy K ∝ |u| and a uniform drag. The hooks for both exist (the quadratic drag at zero, the ledger's named replacements).
5. **The structure check rebuilds everything over one bounding box every 2 ticks during a collapse;** caching members per component and re-sweeping loads only below a change makes it incremental.
6. **The B2 "full" arm had acquired concerns off,** so care could not pay in that arm. τ = 0.01 makes the policy a near-argmax. The destination credit is never offset by the relief available here and can be inflated up to 4 times by stale memory.
7. **The existing per-cell skin is already a physical-depth surface node,** but one per cell with capacity tied to the cell's face area. The igniter's watts-into-a-cell is the other half of the resolution dependence.

