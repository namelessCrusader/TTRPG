# MARK1: the record so far

Status 2026-11-29. Written for the owner and for review by the consulting physicist. It records what has been built for the voxel engine and the learned minds, the decisions behind them, where each stands, and how magic will be built on top.

Sources: docs/voxel-roadmap.md (entries 1-108), the build records of waves O to 15 (kept outside the repo), the decision log, the code in src/voxel, the lab, and docs/magic-science.md. Numbers are the sources' own. "(u)" marks a number the sources flag as unverified.

**Contents**
1. What MARK1 is
2. The rules the engine is built by
3. The engine's architecture today
4. What the engine simulates, by domain
5. How the engine is verified
6. History, phase by phase
7. Performance
8. Known gaps and open defects
9. Current state and what comes next
10. The learned minds
11. Magic: the decisions and the implementation plan
12. Questions for the reviewer

---

## 1. What MARK1 is

MARK1 is a solo substitute for a tabletop RPG, which the owner plays alone. It is non-commercial. It has three parts:
- a **voxel world with conserved physics** (the engine);
- **characters run by learned minds**;
- **magic added as physics**, not as rules.

A small language model handles only the player's input and the narration. The latency budget is 6 GB of VRAM, and reactive play costs zero model calls for non-player characters.

| Item | Value |
|---|---|
| Cell | 5 cm (see the note below) |
| Tick | 25 ms (`TICK_S = 0.025`) |
| Engine code | src/voxel: 167 modules, 83,528 lines |
| Tests | 225 files; last green full suite 5,188 passed, 0 failed (snapshot base26) |
| Repository | public; branch sim-waves-9-13 |

The note on cell size: every working scene runs at 5 cm (56 call sites pass `voxel_cm=5`). But `World.__init__` still defaults to `voxel_cm=10`, and sim.py's top docstring still says 10 cm. Both are stale and should be fixed.

## 2. The rules the engine is built by

**The rulings (case law; docs/rulings.md):**
- **Ruling 1: model the cause, not the case.** The stopping rule: model a quantity explicitly at the moment two cases the owner wants to differ would otherwise come out the same.
- **Ruling 2: read continuous fields, not binary questions.** Objects declare how they were built, and tables must not hide cases.

**Working principles:**
- **Ask the flesh.** Read where the matter is, not the intention or a flag.
- **Who looked?** Every field a mind reads must be perceived. There is no god channel; the old omniscient floor channel was removed.
- **Detail follows consequence, not distance** (2026-09-13). When a local act needs information from, or changes, something running coarse, the smallest affected area is promoted to fine detail.
- **The simulation is authoritative.** Learning belongs only at the menu seam (2026-09-09).
- **Optimise first** (2026-10-10). An exact speedup is applied once the goldens are the same. An approximation is applied only if the facts are kept.

**The owner's standing rules:**
- **Model real life as closely as we can,** with the fewest primitives, similar interfaces and replaceable insides, and one physical-interaction interface rather than a hundred special ones (2026-11-21).
- **Causation only:** x affects y only if they share a cause or y depends on x (2026-11-20).
- **Every joule and every gram is booked.** Effort comes from the body (dials plus history plus state), never from a fixed constant or a trait flag.
- **Every law on in every world.** A gate flips for every world once it is measured under its cost ceiling, and each flip is a declared golden difference (W15-Q8, 2026-11-21).
- **One connected world:** mixins plus gates, with no new World subclasses (2026-11-20).
- **Every number carries its origin.** The tags are WORLD, MEASURED, DERIVED, DECLARED and GUESS; later modules use (v) read, (k) from memory and (u) unverified.
- **Every special thing acts through existing laws,** including magic, monsters and the "System" of LitRPG fiction: it is a source acting through laws that already exist, never a special case (roadmap 95).
- **Other engines are a source of ideas, not code,** unless their licence allows the code. Powder Toy and OpenWorld are ideas only. The MPM solver is ported from Hu et al. (2018) and the Taichi examples (MIT and Apache licences).

## 3. The engine's architecture today

**The World.** One class built from a chain of mixins (the architecture audit counts 38, with 35 shadowed names), among them:
- outside, lazy laws, heat history, reactions and Fick transport in solids;
- humidity, layers, mechanisms and fields;
- fluids, heat, air and support;
- bodies, skeleton, pose and persons;
- physiology, senses, motion, hands and will;
- ledgers, things, events and perception.

**State.** Dense numpy lattices over (x, y, z), with z up: material id, solid mass, fluid id and volume, thermal energy E (float64 since wave 15 batch 3), smoke, O2 and more. Temperature is derived as T = 20 + E/C. Sparse and lazy state sits beside the lattices: wood species and bound-water pools, the layer pool, the mixture table, gas stores, records of things thinner than a cell, bodies, and each person's Mind.

**The tick** (`World.step`) runs a hand-ordered list:
1. The tick-start hooks and the slow-time scheduler.
2. Particle (MPM) matter comes off the lattice and is stepped.
3. Bodies.
4. Fluid flow, stirring and hydrostatic head.
5. Grips, footing, support and torque.
6. MPM matter goes back on the lattice.
7. Ignition.
8. Inside the hot window: conduction, thermal-shock cracking and the outdoor laws.
9. Airspace labelling.
10. Burning, boiling and melting.
11. Acid.
12. Smoke.
13. Oxygen.
14. The pneumatic field.
15. Identity, bleeding and the slow chemistry of the living.
16. Perception, will (decisions and reflexes), pose and joints.
17. Thermostats.
18. The tick-end hooks.

**Exact skipping.** Laws run only where something can happen: the hot window, the oxygen box, sleeping airspaces and sleep regions. Each skip has a guard test proving it changes nothing, and `skip_quiet=False` runs everything.

**Data, not code.** Numbers live in data files:
- one SI row per material (matrec.py);
- the species registry and the mixture tables;
- reaction rows (rxn.py, run by one adapter);
- body sheets, the climate record, wood species and steel data.

No craft word appears in the engine. Crafts are proved from general laws.

**Events and causes.** Every event is a typed record with an actor and a cause, and `why()` walks the chain. Every decision is an event. Things have ids and names ("the haft of the axe"). Perception writes records into each mind, and beliefs keep the event that made them.

**The books** (ledgers.py). 27 ledger terms covering mass, energy, volume and both together. Each term has an owner, a list of modules allowed to write it, and a sign convention.
- There is one road for a joule from an act into the world (`deposit`).
- The one-flow rule: an act books either the actor's work or a release, never both.
- A matter-change gate moves a cell's heat with its matter.
- A strict lint holds every energy write to a listed writer.

**The switch ledger** (switches.py). 208 rows: 38 gates, 109 crutches (stand-ins kept until a general law replaces them), 58 estimates and 3 permanent rows. Each row has an owner, a reason, a "deleted when" condition and a probe, and a test fails on any row that breaks these rules.

**Slow time.**
- A scheduler, plus a quiet detector that proves stillness by comparing whole-state digests before and after one real period.
- Closed forms, plus twins that apply a law's own recurrence at jump time.
- A harness that grades each twin EXACT or APPROXIMATE against a stated drift budget.

**Lazy exact speedups** (memos and windows), with an audit mode that recomputes the full answer and fails on any difference.

**The seams to other solvers:**
- MLS-MPM in src/mpm, compiled with numba, for matter off the grid;
- bonds in src/bonds, for things that must part;
- the mind link (src/voxel/mindlink.py), which makes a World a backend for src/mind.

**The other packages:**
- src/mind is the world-free mind interface;
- src/rooms is the inn, a second backend;
- src/core is an older core, now frozen;
- src/play, the play loop, is planned and not yet built.

## 4. What the engine simulates, by domain

Status tags: **on** (every world), **off** (built, gated off), **per-world** (opt-in by design), **stand-in** (a crutch with a "deleted when").

### Matter and materials
- **Materials** as SI rows: woods by species and grain, stone, iron and steel, flesh, glass, ash and char, tin, lead, the lime family, rope, soil and grass, and others.
- **Porosity** is derived from how full a cell is, and so is span strength. Burning wood opens up as it thins.
- **Mixtures:** water activity, boiling-point rise, freezing-point drop, Raoult and Van Laar distillation (a pot enriches spirit with no still code), alloys, slags, eutectics, solubility, Henry's law, pH, and gas-solid equilibria. **On.**
- **Records** for things thinner than a cell. **Thin surface layers** (soot, dew, mud, blood) with exact mass and energy. **On.**

### Heat
- **Conduction** with T⁴ radiation, the radiation computed every 6 ticks.
- **One surface heat-transfer coefficient,** including the boiling curve and a Churchill-Usagi blend of natural and forced convection.
- **Thin plates** with their real area.
- **Energy in float64,** which made closure about 1,000 times tighter and moved no fact. **On.**
- **A sealed room** as one radiant star.
- **Steel's heat history:** quench, temper and temper colours, using the Andrews, Koistinen-Marburger, Hollomon-Jaffe and Scheil laws. **On.** The quench film collapse constants are (u).
- **Gap:** the sun heats nothing, and light does not exist yet (wave 15d).

### Fire
- **Combustion** uses each airspace's own oxygen.
- **Flame temperature** is derived from the fuel and air (wave 12; the old fixed ceiling is gone), with Heskestad flame height.
- **Ceiling heating** is capped by the flame temperature.
- **Oil** cannot pass its fire point.
- **The forge** sees its bed as a cavity, and the bellows is a case of the general push law. The bed reaches 1,010 °C in 10 s against 746 °C on natural draught, which is still short of a real 1,100-1,300 °C.
- **Four fire calibrations** were fitted while the gas-flow stand-ins were in place: sealed-room O2, a spill beside a pool, a bucket on a crib, and crib spread.
- **Open:**
  - gas-phase combustion: fuel vapour, flash point as the lower flammability limit, smouldering and room pressure (wave 15e);
  - the water-on-burning-wood test sits on a knife edge (33 s against a 30 s limit).

### Gases and air
- **Air:**
  - a coarse pneumatic field of 4-voxel cells;
  - airspaces with two-zone oxygen stirring;
  - smoke transport, ignored below 10⁻⁶ g, where its mass is still counted;
  - a store of named gas species;
  - sinks for breath (open air and sealed rooms).
- **Buoyant gas flow with momentum** (semi-Lagrangian face velocities), with one push law for bellows, fans, hands and wind. It is **off**.
  - It costs the forge +6.4 ms a tick, against a 2-5 ms ceiling.
  - Four fire calibrations fail with it on.
  - Against Alpert's ceiling-jet data it is within 12% at 1.0 and 1.4 m, but 1.44 times too hot at 0.6 m.
  - Stand-ins run in its place: eddy conductivity, capped rise and the pneumatic field.

### Fluids and water
- Fluids fall, spread, find their level, fly as drops, splash and soak in.
- Each liquid leaves a film and a retained coat.
- Wood takes up water by its sorptivity, with its water held in two pools, free and bound.
- **Humidity is in every world, set by the scene's setting** (arid 0.10, indoor 0.40, temperate 0.50, damp 0.75, humid 0.90; the values are a judgement). **On.**
- Vessels, pipes and siphons.
- Blood is the ninth fluid.
- **Gap:** liquids have no momentum.

### Chemistry
- **Reaction rows:**
  - calcining, slaking and carbonating lime;
  - fermenting, by a Monod and Pirt yeast law, with its heat (501 J/g glucose) checked by Hess's law;
  - vegetable tanning.
- **Fick transport in solids:** tannin, salt, sugar and ethanol, CO₂ in pore air, and wood's bound water.
- Both start themselves wherever there is matter to act on. **On.**
- Acid attacks at measured rates.
- **Open:** whether plaster carbonates through its pores by default (owner call D8).

### Solids and structure
- **Support** by slack relaxation. Hanging from above needs a tension bond (a hand), so a ceiling is not a hook. Span depends on how full the cells are.
- **Toppling and falling:** torque and toppling, falling with drag and substeps.
- **Breaking:**
  - impacts paid against Charpy-class toughness;
  - shattering (shards rest and hold nothing);
  - thermal-shock cracking.
- **Wear and joining:**
  - edge wear and pair friction;
  - beam and arch checks;
  - joinery, fasteners and locks.
- **Mechanisms:** doors, latches, bars and springs, plus stairs and routing.
- **The damage law is built and off.**
- **MPM** for matter off the grid:
  - free fall matches ½gt² to three decimals;
  - the compiled solver took a 400k grid from 143 to 2 ms per substep;
  - the fused substep is bit-exact.
- **Bonds** for things that must part (trees and leaves, rope, panes), and the continuum for impacts and flow.
- **Gaps:**
  - MPM stiffness is scaled by 10⁻⁴ to fit the time step;
  - MPM's stone (8 MPa) is weaker than its wood (10 MPa);
  - there is no granular law and no penetration law;
  - collapse falls straight down.

  Rods and an XPBD or implicit bond solver come in wave 15c.

### Bodies
- **The skeleton:**
  - a body is a tree of segments;
  - arms are two voxels across;
  - the shoulder is a socket inside the body (0 of 1,089 poses leave the body in pieces);
  - joints have two axes, with three-shear rotation;
  - a crouch is a compression;
  - free joints swing under gravity (the pendulum period is within 3%);
  - bodies turn, hold poses, and sweep their volume.
- **Balance and falling:**
  - a balance reflex using Hof's extrapolated centre of mass, with a 90-120 ms delay drawn per person, an ankle limit, counter-rotation and a hand on a hold;
  - slips read the floor's friction;
  - falls are prepared for according to the warning time (owner D3);
  - fall tables give an LD50 near 14 m and 12% mortality at 6 m (anchors (u)), with soft ground rows.
- **Exertion comes from the body:** strike energy = force × stroke × technique × person × state. The median kick is about 115 J, the population 75-217 J, paid from the body's books at 22% efficiency. **On.**
- **Body-on-body contact:** restitution 0.20, friction 0.5 (u). **On.**
- **The grip law is built and off** (cost).
- **Movement:** throwing, catching, hauling, rolling and jumping.
- **Gaps:**
  - the body is still a rigid stand-in, moving with a hop instead of a gait;
  - a broken leg still bears weight.

  The articulated skeleton and adult bodies come in wave 15c.

### Physiology and injury
- **Wounds** come from energy:
  - skin parts at 0.1 J/mm²;
  - depth is the leftover energy over about 1.5 MPa × area;
  - armour is a layer thinner than a cell that an edge passes only by shearing a plug;
  - the blade's direction counts.
- **Bleeding per vessel** (**on**):
  - clotting seals about 1 cm² a minute;
  - pressing, binding and tourniquets work, and ischaemia weakens a limb;
  - blood loss acts as oxygen shortage: collapse near a third lost, death past half (ATLS classes).
- **Burns** persist on skin faces.
- **Faints:** pain can cause one (vagal), and each person has a vasovagal dial.
- **Breathing:** a held breath faints at 143 s and kills at 5.8 min. CO clears with a 320-minute half-life. Hypoxia follows the haemoglobin curve.
- **First aid** as acts.
- **Body heat:** heat nodes, thermoregulation, clothing, digestion and energetics. **Per-world,** because waking it costs +15.5 ms against a +10 ms ceiling.
- **Gaps:** no heart or perfusion, and no pharmacokinetics (wave 15c). Healing is wave 15 batch 4.

### Senses and perception
- **Sight:**
  - sight is optical depth (Beer-Lambert);
  - sight through smoke depends on the ambient light;
  - light reaches over the band from the feet to the eyes.
- **Sound:**
  - hearing follows the mass law (5 cm of masonry takes 50 dB);
  - impact loudness comes from how the two materials ring (glass on stone about 105 dB, a footstep about 60);
  - voices run from a 40 dB whisper to a 90 dB shout at 1 m, with the Lombard effect;
  - sleepers wake at 60 dB, and the awake notice at 35.
- **Perception records** are tied to their cause events and become beliefs.
- **Gaps:** there is no light field yet (everything is lit), hearing is not in octave bands, and smell comes in wave 15e.

### The engine side of the minds
These are covered in section 10:
- the menu seam;
- actions as a grammar of limbs;
- two-level menus;
- batched menus;
- the decision harvest;
- the mind link.

### Outdoors and time
- **The climate is data:**
  - seasons and a daily temperature curve built per solar cycle;
  - dew point and sky temperature;
  - ground temperature, frost, dew and pond ice.
- **The outdoor laws:** outdoor air relaxes toward the day's temperature, surfaces radiate to the sky, and the ground is a heat reservoir. The old 0 °C floor is deleted.
- **A world is outdoors only if it has a climate.** Decision D7 gives every world a default climate; it is not yet built.
- **Slow time:** the scheduler, the quiet detector, night skips and twins.

## 5. How the engine is verified

- **Bit goldens.** 48 cases, 41 quick and 7 slow. Each one hashes the whole world, field by field, after every tick, and reports the first case, tick and field to differ.
- **Step checks.** Each step is checked in its own sandbox: the base snapshot plus the step's own files. A step passes only if every case not declared stays the same.
- **Fact goldens.** 48 cases and 897 facts: ignition time, flame height, temperatures, survival, time to cool, and mass and energy closure. The tolerance is the largest of three: an absolute floor, a relative share, and 1.5 × the convergence spread.
- **The convergence harness.** It halves the tick and halves the cell. It found that ignition time depends on cell size by construction.
- **Audits:**
  - the switch ledger, the books, and the matter-change lint (188 writes in 72 functions brought to 0 unlisted);
  - the lazy audit;
  - a body fuzzer over 150 random worlds;
  - exactness guards kept in the fast test tier.
- **Test growth:**

  | Stage | Tests |
  |---|---|
  | early September | about 250 |
  | waves 1-5 | 394 → 666 |
  | wave O | 852 |
  | wave 11a | 910 |
  | wave 12 | 1,037 |
  | wave 13c | 4,818 |
  | wave 14a | 4,911 |
  | wave 14b | 4,986 |
  | wave 15 batch 2 | 5,188 |

  The full suite takes about 62 minutes serially under one lock.
- **Process.**
  - Work comes in waves of lanes that own disjoint files.
  - Each lane is built, then checked by a sceptical verifier.
  - Golden differences must be declared, with a before/after table.
  - A base snapshot is taken after each wave (base13 to base26), then the wave is committed and pushed.

## 6. History, phase by phase

| When | What landed | Check |
|---|---|---|
| 2026-09-03 to 09-13 (roadmap 1-71) | Fluid fall and spread, support, torque, conduction and radiation, combustion per airspace, boiling, dissolution, smoke. Porosity from fill; mass and energy books; falling with velocity and free bodies; a body with segments, joints, poses, a crouch and balance; grip, throw, catch, haul, jump; injury; sight, hearing and belief; the menu seam. Exact speedups: a quiet room went from 98 to 1 ms. | about 250 tests |
| 09-13 to 09-17 (72-87) | Render sweep of 23 scenes; a ceiling is not a hook; shards are pieces; two-voxel arms; the shoulder socket; ownership fixed in crowds; the decision harvest and the seam text; meanings for heard lines; giving up and baulking; a fuzzer. Bug 87 (two falling men sharing a body) left open. | 131 tests |
| 09-17 to 09-22 (88-94) | MPM ported and the seam to it built; the old free-body protocol (about 1,000 lines) deleted. Owner: MPM is for facts, motion included; done means five broken scenes fixed. | 132 voxel + 12 MPM |
| 09-22 to 09-28 (95-97) | Owner: non-magic scenarios first, one at a time. Wounds, bleeding, projectiles, sound; bodies turn to walk. | |
| 10-01 to 10-03 (108) | sim.py (8,794 lines) split into about 20 mixins with identical behaviour; the golden and step-check tools; src/mind. Waves 1-5: test tiers, compiled MPM, the event core, one labeller and an id on all matter, things and names, holding by id, perception records. | 394 → 666 tests; suite 21 → 10 min |
| waves 6-8 (October; no separate reports, landed in the big commit) | The attention law; beliefs and sightings of things; reach and adopt-on-take; the cause log; named scenes and seam v2; MPM islands; the voxel mind link and a body audit. | |
| wave O (10-10) | Exact speedups: house 182 → 38.7 ms, fire alarm 160 → 86.7, crowd 26.9 → 9.7; the MPM fused substep (plank 77.5 → 9.4 ms). | 852 passed |
| wave 9 (10-10) | The offline model gate (NO-GO); approach bands; bonds and continuum both kept; the breathing clock. | 832 passed (3 stale fixed) |
| wave 10 (10-10) | Two-level menus; body ids replace claims; the fire clock and cooling. The verifier caught a second-law violation, fixed in 11a. | 886 passed |
| wave 11a (10-16) | Ceilings heat only to flame temperature; bodies land whole (4,108 bad ticks → 1); bond softening. | 910 passed |
| wave 11b (10-18) | Named things go to bonds; rope; walls shared across solvers; sleep regions (fire alarm 85.4 → 61.9 ms). | 926 passed |
| wave 12 (10-30) | Scale (an idle person at 1.6M cells, 64.3 → 25.6 ms); the reflex contract and Hof balance; voice levels; flame temperature from fuel and air, Heskestad, the boiling curve; liquid films; gas flow built but off. | 1,037 passed |
| wave 13 (10-29 to 11-01) | 163 new files: species and mixtures, records, layers, the scheduler and twins, matter processes, body heat, cold, the material record, injury, mechanisms and stairs. Four switches; the switch ledger. Committed as f487bf8 (11-08). | 4,818 passed |
| wave 14a (11-19 to 11-21) | Gas momentum and one push law; wood soak by species and grain; sight in smoke; falls; the forge cavity; humidity everywhere. Commit b500e86. | 4,911 passed |
| wave 14b (11-21 to 11-22) | Effort from the body; body contact; slips; hypoxia; batched menus. Commit 879f157. | 4,986 passed |
| wave 15 batches 1-2 (11-22 to 11-24) | Lazy MPM arrays; one surface coefficient; the crowd kernel; the reaction runner and Fick transport; smithing heat history; doors as menu rows and route edges; bleeding per vessel; burns on skin faces; fall preparation; the sealed-room star; the twin harness; quench film. Commit 006b4bb, snapshot base26. | 5,188 passed |
| wave 15 batch 3 (11-24, uncommitted) | The convergence harness and fact goldens; the matter-change gate and lint; stairs fixes; fermentation and pore carbonation; thin plates, real convection, float64 energy; blade direction and first aid; the energy-hole sweep (7 of 8 closed); the default-on flips. Gas flow was tried on for every world and re-gated off. | lanes green; no full suite on the merged tree yet |

## 7. Performance

| Measure | Result |
|---|---|
| Quiet room, 317k cells | 98 → 1 ms per tick (exact skipping) |
| 400k-cell world, early | 630 → 158 ms per tick |
| House scene | 182 → 38.7 (wave O) → 23.0 ms (wave 14b) |
| Fire alarm scene | 160 → 86.7 (O) → 97 (wave 10's new laws) → 61.9 ms (sleep regions) |
| Idle person at 1.6M cells | 64.3 → 25.6 (wave 12) → 26.0 ms (14b) |
| Crowd | 26.9 → 9.7 ms |
| MPM | a 400k grid 143 → 2 ms per substep; plank 77.5 → 9.4 ms per tick; a felled tree at 5 cm takes 6.1 s per tick (3,261 particles, 215 substeps) |
| Wave 15 batch 3 flips | a quiet 1.6M world got 10.6% faster; no scene slowed by more than 2% |
| Test suite | 21 → 10 minutes (waves 1-5); now about 62 minutes serially for 5,000+ tests |

## 8. Known gaps and open defects

**The realism audit's ten root causes** (2026-11-22):
1. Stiffness is paid for in time steps: MPM moduli × 10⁻⁴ and a limited bond budget.
2. The grid is the only geometry. A cell is a mass fraction, with no surface normal or offset.
3. Laws are built but off, with stand-ins in their place. Gas flow is the largest single error in fire scenes.
4. One number stands where a field belongs: light, room radiation, sun, convection, smoke, sound.
5. A rigid stand-in plays a compliant person.
6. Physiology is closed by one scalar: no heart, no pharmacology.
7. Rates depend on the clock and the cell size.
8. Conservation holds by accounting, not by construction.
9. Three solvers carry three sets of material numbers.
10. A veto stands in place of structural analysis, and the world is one dense box.

**Status of the audit's top fixes:**

| Fix | Status |
|---|---|
| F1, gas flow | tried on for every world, still off |
| F2, convergence and fact goldens | done |
| F3, energy-hole sweep and matter-change gate | done; 7 of 8 holes closed |
| F4, one material record | partial |
| F5, rods and elastic shape-keeping | decided, not built |
| F20, float64 energy | done |
| The rest | scheduled in waves 15c-15e or later |

**Open defects and test debts:**
- The water-on-burning-wood test is on a knife edge. Its rewrite to the source's band (within a factor of 3, over several runs) is approved and not built.
- Strict expected failures:
  - the lee eddy behind a block with gas flow on;
  - no faint at 25,000 ft;
  - the fall force ratios of Zhang 2017.
- Bounds loosened, to be fixed, not kept:
  - two room-twin bounds (air rise 5% → 12%, plume layers 8% → 20%);
  - the thin-blade limit (0.6 → 0.75);
  - the crown-loss bound (10% → 20%).
- Smaller defects:
  - the MPM seam test runs dry;
  - a one-tick transient where a body is not one lump (fuzz seed 70);
  - an unreproduced warning in the 48-case run.
- Bug 87 (bodies sharing cells): largely addressed by body ids (wave 10) and bodies landing whole (wave 11a). Its residue is the seed-70 transient.

## 9. Current state and what comes next

**Committed:** f487bf8 (waves 9-13), b500e86 (14a), 879f157 (14b) and 006b4bb (wave 15 batches 1-2), plus the magic-science documents. base26 is the last engine snapshot.

**Uncommitted:** wave 15 batch 3 (about 85 files changed or new). Its end checks, the base27 snapshot, the commit and the push are paused, with base26 as the rollback point.

**Gates left off,** with their measured costs:

| Gate | Cost | Ceiling | Why off |
|---|---|---|---|
| Body heat | first person +15.5 ms; four people +20.5 ms | +10 ms, plus +3 per extra person | over by 5.5 ms |
| Grip law | +0.2 to +0.7 ms per holder | 0.1 ms per holder | 2-7 times over |
| Gas flow | forge +6.4 ms; fire scenes +2.8 to +3.7 ms | 2-5 ms | forge over; four fire calibrations fail; lee-eddy test |
| Stance footprint | not measured | +0.3 ms per route | a 7-wide body could be planned through a 5-wide door |

**Open owner calls:**
- **D8:** whether plaster carbonates through its pores (one merged pore law is recommended).
- **D9:** keep the lee-eddy expected failure, or write a wall-friction law.
- **D10:** fix the three loosened limits.
- **Pending a lane:** the quench-film constants, until the smithing-corrections lane.

**The build order (decided):**
1. **Wave 15 batch 3 follow-up:**
   - the water-on-wood test rewritten to the source band;
   - mass and fluid in float64;
   - potential energy for lifting and climbing;
   - then the end checks, base27, commit and push.
2. **Then two lanes:**
   - smithing corrections from the library's values;
   - the default climate from each setting (D7), with every fire scene's change declared.
3. **Batch 4, healing:** one tissue-repair law, generalising bone's callus law; infection as a population in the wound; lasting effects; fast-forward by twins.
4. **15c, solids:**
   - one material record for the lattice, bonds and MPM;
   - rods plus elastic shape-keeping with XPBD or an implicit bond solver, deleting the 10⁻⁴ softening;
   - the first slice of the articulated skeleton, and adult bodies;
   - fractures read, and medical function records;
   - the heart and perfusion, and pharmacokinetics.

   Real-stiffness wood cannot run in 5 cm MPM (about 2,700 substeps a tick), so stiff, slender things go to rods and bonds.
5. **15d, light:**
   - a light field and radiant exchange on shared patches, with true darkness;
   - natural sources: the sun with its sky, twilight and seasons; the moon with phases; stars; lightning; incandescence; bioluminescence; aurora;
   - sight by contrast;
   - the senses of touch, proprioception and pain.
6. **15e, gas-phase fire:** fuel vapour, flash point, smouldering, combustion species, room pressure, and smell on the gas carrier.
7. **16a, the primitive action layer:** built on exertion, contact and grip, with today's 28 verbs re-expressed as shortcuts, plus the body clock.
8. **16b, knowledge and plans:** the knowledge layer and the plan cache.
9. **Then magic** (section 11).

Beside these:
- **A playable MVP:** first on the rooms inn (a four-call session API and a narrator that sees only the character's own percepts), then on one voxel scene.
- **The world-size interface:** designed now so it can scale to a region or a continent. A small area is built correctly first.

## 10. The learned minds

### 10.1 The goal and the principles

The goal is characters run by minds that learn from what they live through inside the world, not by hand-written rules and not by a large language model. The plan's question (2026-10-18): "Can a character choose like a person when its choices come from what it has LIVED, and not from a sentence about its personality?" Hand-built cognitive processes are scaffolds behind a replaceable mind interface (2026-11-21).

The owner's principles:
- **The work is in the world** (2026-10-30). Select for what persists. A rich, connected, reactive world should give the behaviour, not explicit models of behaviour. "Good" is subjective (needs plus worldly hunger), so the simulation never picks between a martyr and a tyrant.
- **No trait flags.** Cowardly, reckless or proud are descriptions computed afterwards from dials, history and current state.
- **Blind rewards and generic learning.** The mind gets a few reward signals from the body (hunger, pain, fatigue, cold), generic learning and prediction, and a few continuous temperament dials. Patterns are written over measured quantities, never labels. The owner prefers local learning rules: Hebbian or three-factor rules, delta-rule memory, predictive coding (2026-11-21).
- **Senses are dials** (gain, threshold, noise, delay, adaptation) that can break. Others are perceived through visible signs, never a god channel.
- **Life experience has three parts** (2026-11-23), and experience overrides the first two:
  - a primed childhood (priming in simpler worlds with the same laws is fine);
  - evolved drives, separate physical drives whose urgency grows with the deficit;
  - cultural priors from watching others and being told, which are lossy.
  There is never an act-level rule such as "if thirsty, drink".
- **The test is possibility, not selection** (2026-11-19). Every real behaviour must be reachable under some settings and controllable by a known dial. Measured effects from the literature become acceptance tests, not rules.
- **Latency.** Reactive play costs zero model calls for non-player characters.
- **The target** (AQ4, 2026-11-22). The learned mind becomes the default for every NPC once it beats the normal rules. It also needs a coarse version for off-screen play. The owner raised its priority.

### 10.2 The small-language-model track, and why it moved on (August to October 2026)

**Readers and choosers:**
- Frozen small models were tried as readers and choosers (Qwen3-0.6B, then Laya, GLiClass and GLiNER).
- They read a player's line well: Laya got intent right 60% of the time, against 10% chance.
- None beat guessing at what a character does next.
- Flat option lists decayed with size: 19 of 20 right at 4 options, 3 of 20 at 64.

**The settled chooser** (plan v4, 2026-09-29) was GLiNER2.5-Decide (340M parameters, about 30 ms a choice).
- It matched whatever the scene named: a named useless item was picked 100% of the time.
- It used needs and beliefs.
- It ignored who the character was. Removing the persona changed its score by +0.8 points, and removing the history by +0.4.

**The offline model gate** (wave 9) was NO-GO: recall was 71.6% against a 95% bar.

**The decision** (2026-10-18): nothing pretrained may choose actions. Models read and speak, the simulation decides, and the mind is built from the character's own life.

### 10.3 The learned-mind lab (lab/mindL)

**The lab's world and learners:**
- **The world:** the inn (lab/world2), with numpy learners. No pretrained model is fine-tuned.
- **The modules:** homeostasis (reward is the drop in weighted drive error), valence, actor-critic, habit, a world model, one model per partner, episodic memory and curiosity.
- **The drives:** energy, safety, company, standing, wealth, rest and curiosity.
- **The baselines,** in the same world: a contextual bandit, PPO, the hand-written rules and random choice.
- **The tests:**
  - L0, keeps itself well;
  - L1, people raised alike act alike;
  - L2, one partner treated one way;
  - L3, betrayal;
  - L4, drives rather than a designer's reward;
  - L5, order effects.

| Stage | What changed | Key results | Verdict |
|---|---|---|---|
| Round 1 (reviewed 10-29) | 300 nights, 10 seeds | Drive error: mind 0.852, rules 0.735, random 1.679, PPO 0.610. Deaths over 10 lives: mind 3, bandit 43, PPO 83, rules 110, random 808. The inner models learned (hit-back chance +0.247), but behaviour did not follow. An exploit: 18-50 provocations a night. | L0 passes weakly; L1-L5 fail |
| Round 2 | Reprisal and wear added to the world | The exploit was closed by the world alone (70 → 1.3 provocations a night). Over 600 nights: drive error mind 0.599 against rules 0.947; deaths 2 against 111. | L1-L5 still fail |
| Round 3 (10-30 to 11-20) | "Does the world pay?": an archetype tournament | 1 of 5 pass rules, and that one hollow. Oracle gap 0.061 (ceiling 0.130), and -0.003 after the inn fix. Luck, needs only others can meet, and stakes each left it at 1 of 5 (oracle upper bound 0.068 and 0.095, under the 0.1 bar). Delayed credit by eligibility traces moved nothing. A registry of 28 human patterns, each with a mirror "alien" pattern, was drafted (report-only). | the world does not yet reward social skill |
| mindL4 (11-21 to 11-22) | Social value: visible signs, act meanings learned from effects, acquired concerns | Act meanings learned (9 of 9 mechanism tests). Learned worths tiny. An averaging bug was found and fixed, and an "amoral learner" found. Concerns pass synthetic controls but sit at noise in real inns. The lethal world was too deadly; its retry was underpowered; food from sources gave 0 deaths in 600 person-years. | world check still fails |
| mindL5 (11-23) | A family inn; kin from cues, no kin flag | Rules: 2 deaths in 210 lives. Learned arms: 175 and 184 (83-88% dead by night 90). Kin care ratio 1.46, against 1.05 for rules. Root cause: the minds loaded only concern states from their coarse past, so a 30-year-old innkeeper had never learned to drink. | owner's bar not met |
| mindL6 (11-23 to 11-24) | Drives and childhood: a separate thirst drive (Keramati-Gutkin convex reward), felt depletion, a primed childhood | Stage A: thirst deaths 89% → 67%, against 2% for rules. B1: the stepparent test fails. B2 below. | partial |

**The latest result** (mindL6 stage B2): the lethal family inn, 90 nights, 15 seeds, 105 lives per arm.

| Arm | Dead share | Thirst deaths | Median first-death night |
|---|---|---|---|
| rules | 0.019 | 0.019 | none by night 91 |
| naive learner | 0.552 | 0.410 | 4 |
| with childhood | 0.352 | 0.267 | 23 |
| full (drives, childhood, culture) | 0.267 | 0.229 | 26 |
| old childhood | 0.562 | 0.543 | 19 |

**What B2 shows:**
- Every learned arm is worse than the rules on all four food measures. For the full mind against the rules, depletion is +0.144 [+0.108, +0.181] and dead share +0.248 [+0.181, +0.314].
- The order of effect is drives, then childhood, then culture, and none closes the gap.
- The learned minds drink more often than the rules (8-13 against 4.8 times a night), yet still deplete, and they make about ten times fewer care acts.
- The cause is the mind, not the world.

### 10.4 Current state and next step

- **The lab is idle** since stage B, which is committed (e93b589).
- **Proposed, not started:** diagnose the full mind's thirst deaths, then retry. The diagnosis checks:
  - its water reserve;
  - where the water was;
  - whether drinking was chosen;
  - whether the felt urgency reaches the choice in time.

  More childhood is not the first thing to try: B1 saw no difference between 30 and 90 nights of childhood.
- **Caveats:**
  - the coarse pre-history is validated only against the noise-relative yardstick;
  - concerns sit at noise level in real inns;
  - several constants are (u).
- **The record so far:** learned minds have beaten the rules only on avoiding deaths in the plain inn (3 against 110, then 2 against 111), never in the lethal family inn.

### 10.5 How the minds connect to the engine

- **src/mind** is the world-free mind interface, using the standard library plus YAML. It imports no voxel, rooms or lab code.
  - A backend writes its world into percepts, beliefs, self-state and options.
  - The mind builds the menu: pre-ranked to 16 options or fewer, in a canonical order, with a "do nothing" option. It also writes the scene's description.
  - A chooser picks. The choosers are rules, random, gated, combined, replay, the player, and a remote model.
  - The verb catalog is src/mind/data/verbs.yaml. Menus are two-level (choose a scope, then an act) and can be batched by tournament.
- **The voxel link** (src/voxel/mindlink.py) makes a World a backend. The world steps and calls the policy at each decision.
  - Jobs are catalog verbs whose steps match menu rows by payload, never by label.
  - The reflex tier makes no model calls.
- **No learned chooser is in src yet.** A lab mind is ported only once it beats the rules. Its coarse off-screen twin is planned under the twin protocol.
- **Waves 16a and 16b** build what the minds will act through:
  - **16a:** the primitive action layer, habits as chunked primitive sequences, and the body clock.
  - **16b:** the knowledge layer (typed beliefs and records) and the plan cache. In the plan cache, a model proposes a plan built only from existing actions, the simulation runs it and checks it against the intent and the books, and the plan is cached with re-adjudication. A plan that cannot be built marks a missing general law.

## 11. Magic: the decisions and the implementation plan

### 11.1 What magic is

Magic is one change to physics: a mind can move energy and momentum at a distance through a medium, and every joule is booked.

The owner's aim is as many magical things as possible that don't contradict each other, so coverage comes first, then minimality. When a wanted kind of magic doesn't fit, it goes through four checks, in order:
1. Does it emerge on its own?
2. Does a bounded version fit?
3. What is the smallest revision to the theory?
4. Only if an axiom must change does it become an optional pack.

The walk that settled the theory, one question at a time, is in docs/magic-science.md. Its records are in docs/magic-records.yaml (77 records and 30 combinations known to be impossible), and its case bank runs to C193.

### 11.2 Three levels, each derived from the one below

| Level | What it is | Where it runs |
|---|---|---|
| 0, the constitution | One microscopic energy rule on a fixed 3D lattice, seeded from Levin and Wen's rotor and string-net model. It has two gauge branches, ordinary electromagnetism and magic, related by an exchange symmetry. It also has the chiral and crystal-like orders and one local surgery move. | lab/magicL, offline |
| 1, the effective theory | The target sheet: fields, carriers, the charge-2 condensate and the couplings, with every constant a formula of Level 0's few parameters. | derivation plus small lab boxes |
| 2, the engine | GENERIC form on the 5 cm grid: a quasi-static near field, ray-marched pulses, a Ginzburg-Landau border layer, knots as discrete objects, sparse thresholded scars, paired ports for doorways. | src/voxel |

**Rules that bind every level:**
- **The Golden Verification Loop.** Any failure is fixed at Level 0, never by patching Level 1.
- **The offline boundary.** The lab exports about ten calibrated constants, with error bars, into the engine's tables. Until then the engine uses provisional values, which are marked in the switch ledger.
- **No blocking.** Engine slices use the effective form as a contract.
- **Magic reads and writes ordinary physics only through declared ports.**
- **Guardrails G1-G7:**
  - G1: one energy functional, with no one-way rules;
  - G2: closed-loop exploit tests;
  - G3: no ghosts;
  - G4: extreme natural environments;
  - G5: verify in 3D;
  - G6: robust regimes;
  - G7: the grid's speed limit.

### 11.3 The decisions and their engine forms

| Decision | What was decided | Engine form | Cases |
|---|---|---|---|
| D1 the medium | One substrate with three sectors: gauge (the field, waves, charges, threads, borders), chiral orientational (stable knots) and crystal-like (places that harden with use). Hardening has thresholds: elastic, plastic, cataclysmic. Loops must be semi-closed with an output port, and mismatch leaks. | a field solver, discrete knot objects, sparse scar records | C147-C153 |
| D2 threads | A charge-2, superconductor-like condensate: sharp borders by screening, and quantised flux tubes. Alice threads are rejected. A thread is sensed by wave interference. Handedness-inverting loops come from the chiral sector. | a Ginzburg-Landau field (charge 2); tubes pinned to engravings | C154-C155 |
| D3 chemistry | Three local mechanisms: pocket and surface oriented fields with alignment; redox and charge shuttling at 1-3 V; spin-state and resonant-mode driving. No varying constants, and no thermal polaritons. | rate and barrier terms on the existing reaction rows | C156-C160 |
| D4 arrangement, not bulk | Ordinary matter couples only through the weak electromagnetic link and a spin-and-shape coupling. The medium's bandwidth filters out incoherent heat. Leftovers are explicit at their natural size. Handedness enters through chiral-induced spin selectivity. Living tissue keeps a metabolic spin activity that stops at death. Fuel draw comes from back-reaction. | a per-voxel response tensor, spin density and noise source; the fuel store as a state variable | C46, C161-C174 |
| D5 doorways | Local handle surgery on a fixed 3D lattice, triggered by organisation, not raw energy. Mouths are born together and one is carried away. The throat length is fixed, closing is resisted by bonds, and pockets borrow volume. | paired ports that transfer every conserved flux | C24, C143-C144, C175-C182 |
| D6 speed | One top speed for all massless waves, protected by the exchange symmetry. Dodging comes from ring-up, aim-lock, precursors and self-bound packets. A slow-air pack is a cutoff in air. | quasi-static near fields plus ray-marched pulses with ω² = ω₀² + c²k² | C183-C189 |
| D7 climate | Every world takes a climate from its setting. There are no magic climate presets: micro-climates come only from traceable fluxes. | engine-wide | C190-C193 |

### 11.4 The lab track (Levels 0 to 1)

Each step has a pass rule fixed before the run and is followed by mutation tests.

| Step | Content | Pass rule |
|---|---|---|
| L0 | The minimal target universe on one page: one light fermion, one heavy core, one photon, linearised gravity, the magic branch | the reviewer's sign-off |
| L1 | The seed: emergent photons and conserved charges from one rotor rule, by sign-free quantum Monte Carlo on a U(1) quantum-spin-ice-type model (Banerjee et al. 2008; Shannon et al. 2012) | linear dispersion; Coulomb force within 1%; exact charge conservation; in 3D |
| L2 | The magic branch on the same lattice, exchange-symmetric. This absorbs the stopped runs R2.2 (charge-2 matter) and R2.3 (monopoles). | two photons at equal speed; the mixing derived; the charge-2 condensate with sharp borders; monopoles; magic cancels in uniform matter |
| L3 | The chiral sector | knots stable with a pitch; a retention barrier of 40-43 kT; gauge pulses fuse, split and relink knots |
| L4 | The crystal-like sector | thresholded hardening; annealing heals |
| L5 | Surgery | a local, stable handle move; triggered by organisation only; mouths glide with drag |
| L6 | Linearised gravity, last (Gu and Wen) | the weak-field law, including around a handle |
| L7 | Export | the constants with error bars, plus benchmark boxes |

The bosonic sectors can be simulated. Emergent fermions carry a sign problem, so they and gravity are checked analytically. Compute is one laptop.

### 11.5 The engine track: the magic slices, after wave 16b

Slice M1 was decided earlier (magic question Q16). The numbering of the rest is PROPOSED.

| Slice | Content | Tier | Key tests |
|---|---|---|---|
| M1 | The fireball from a gem: the magic ledger, the store, the trigger, the ring-up tell, the waste split, the hand-off to fire | 1 | zero-magic goldens bit for bit; the ledger closes; C185 |
| M2 | The body-only spark: power and heat caps, the fuel draw, the brain's coupling, the weak electromagnetic link | 1 | C169; 1 MJ warms a 70 kg body about 4 °C |
| M3 | The wave machinery: near field plus pulses, dispersion and air's cutoff, interference and counterspells, sensing | 1 | C183-C189, C162 |
| M4 | Materials and the D4 couplings | 1 | C46, C161-C174, C170 |
| M5 | The border layer, knots as sub-grid objects, sparse scars | 2 | C147-C155 |
| M6 | Chemistry control | 3 | C156-C160, C171 |
| M7 | Doorways and pockets | 3 | C24, C143-C144, C175-C182, C190 |
| later | Spirits as self-sustaining patterns, bounded rebuild, planes, the regional layer, packs | - | - |

The physicist estimated that tier 1 passes about 60% of the cases, tier 2 about 85% and tier 3 about 100%.

PROPOSED: wave 15c's one material record reserves magic's per-voxel fields, all zero by default. The zero-magic world then stays exactly today's engine.

**The gates every magic slice passes:**
1. With every coupling at zero, all goldens stay bit for bit.
2. One energy functional, with the ledger closing every tick.
3. Closed-loop exploit tests.
4. No ghosts, and nothing fast on the explicit grid.
5. Each threshold is run in a molten core, a lightning channel, deep crust and a star's interior.
6. Each effect is robust over a factor of 2-10 in its parameters.
7. Case-bank tests and mutation tests.
8. An idle world pays almost nothing.

**The constants exported (PROPOSED):**
- the mixing strength;
- the magic coupling;
- the carrier scale;
- air's cutoff;
- the condensate threshold;
- the flux-tube tension and the pinning strength;
- the knot barrier;
- the yield and fracture thresholds;
- the surgery gate and rim tension;
- the spin coupling;
- the bandwidth.

Measured inputs, such as the size of chiral-induced spin selectivity, come from sources.

## 12. Questions for the reviewer

**The engine:**
1. **Gas flow.** Should we refit the burn law to the flow, using crib and pool data, and delete the stand-ins? Or is there a better route? Is a wall-friction law the right fix for the lee eddy?
2. **Resolution.** Ignition time depends on cell size by construction. What is the cleanest way to make rate laws independent of resolution on a 5 cm, 25 ms grid?
3. **Stiffness.** Is it sound to put slender stiff things on rods with XPBD or an implicit bond solver, and keep MPM for soft matter?
4. **Conservation.** We chose float64 for energy, mass and fluid, with integer quanta only if rounding is shown to hide real error. Is that enough?
5. **Light and radiation (15d).** Are shared patches with 4 shortwave and 2 thermal bands and a few bounces reasonable at 5 cm?

**Magic:**

6. **Two branches on one lattice.** Can a second, exchange-symmetric gauge branch live on the same rotor lattice without destroying the first branch's photon? With unequal matter in the two branches, does the softly broken symmetry keep the speed split below the engine's resolution?
7. **The export.** Are about ten constants enough, or does the engine need curves?
8. **Slice order.** Should anything move earlier, for example the wave machinery before the gem slice?
9. **Coarse-graining.** Do the engine forms keep GENERIC's degeneracy conditions, or does one break G1 at its seams?
10. **Surgery.** Is there a known local move on a rotor or string-net lattice that attaches a handle?
11. **Early warnings.** Which automatic checks catch a G1 violation early, beyond the per-tick ledger?

## 13. Reviewer reply 1 (2026-11-29) and what it changes

The reviewer's reply is references/mark_1_reply_1.md. "Main session" marks points this session added or corrected.

**Decided:**
- **D8 (owner, with the reviewer): one carbonation law.** The pore-diffusion law becomes the only carbonation law and the surface law is deleted. Dense lime forms its skin and stalls.
- **The check that goes with D8.** The skin is only about 1-2 mm thick, far thinner than a 5 cm cell, so the law must resolve it on exposed faces (the surface node below).
- **A library request was sent** for measured lime carbonation rates (Library requests/2026-11-29-mark1-lime-carbonation.md).
- **The library answered (2026-12-02, Library responses/2026-11-29-mark1-lime-carbonation.md).** It keeps D8 and changes how it is built:
  - The pore law is right. Its 2.4 mm per square-root-day fits the plaster test (porosity 0.80; porous Ca(OH)2 measures 2.5-3.2 at 400 ppm and 52% RH, Criado and Abanades 2022). Real 1:3 sand-lime mortar moves about 1.3 mm per square-root-day (0.7-2.4; 12 mm at 90 days, 60% RH, Oliveira et al. 2021). The rate must come out of porosity, lime content, the conversion ceiling and saturation, not one number.
  - CORRECTION of the reviewer's check: no measurement supports a 1-2 mm skin. Dense portlandite stalls behind a calcite skin of about 3-6 micrometres in about 20 days at 93% RH (Ruiz-Agudo et al. 2013). Porous lime never seals unless its starting porosity is below about 0.10 (calcite takes 11.6% more volume, 33.0 to 36.9 cm3/mol).
  - So the per-face sub-cell state is a front depth x_f advanced by the engine's own Stefan law (dx_f/dt = D_eff C / (a x_f)), from micrometres up to the cell size, then handed to the cell-level pore law; not a fixed 1-2 mm node (that would carbonate dense lime about 300 times too deep).
  - Both carbonation rows' AwWindow(0.5, 0.8) is contradicted: thin samples carbonate fastest at 90-97% RH. Use a conversion ceiling X_max(aw) (at most 0.05 dry, 0.6-0.76 at 50-60%, 0.9-1.0 at 90% and above) and let pore saturation (Millington-Quirk, (1 - S)^(10/3)) give the wet slowdown. Below 50% RH carbonation is slow, not zero (under 0.2 mm per square-root-day at 34% RH, Ergenc et al. 2018).
  - Lime diffusivities are about 1-3e-6 m2/s for mortar; concrete-style values are 50-100 times too low. The 1539 J/g reaction heat (liquid water) is right.

**Adopted into the plan.** These are technical; each lands in the wave named.
- **A surface node on exposed faces.** A 1-D sub-cell node of about 1-2 mm on exposed solid faces: the thermally thick surface that fire models use. It makes ignition independent of the cell size, and it also holds the lime skin.
  - Main session (corrected after reading the code; docs/review-context-1.md section 2): two pieces exist. The thin-layer pool is keyed by face and exact in energy, but its heat coupling is not wired. The body's skin faces are 1-D 8-node columns, but they cover flesh only. The general node needs a per-face flux in the heat law (today an empty seam) plus those two pieces generalised. So it is one face-node law, active only where the heat flux matters, but not a primitive that already exists.
  - PROPOSED: the first slice lands with D8's carbonation lane and is extended to ignition in 15e.
- **Gas flow (the reviewer's input to D9).**
  - Refit the burn law to the real flow.
  - Add a subgrid eddy viscosity and a wall-shear (log-law) drag.
  - Compile the advection and projection kernel.
  - Main session: FDS 6's default turbulence closure is Deardorff's model, with constant Smagorinsky as an option, plus a log-law wall model. Also check each calibration fire's plume resolution (FDS's D*/δx guidance), because the overheating at 0.6 m may be under-resolution rather than missing mixing.
- **Performance.**
  - Fused, compiled kernels for the dense grid passes (heat, gas, light, magic). These passes are memory-bound, so fusion (fewer passes over memory) is what helps; wave 15 batch 2 found that Rust alone gained nothing.
  - Sparse active bricks (16³, in the style of OpenVDB) for fields that are zero almost everywhere, alongside the chunk interface (EA5).
  - Parallel tests: xdist, plus the slot pool from the architecture audit.
  - Main session: the 25 ms tick is not a hard real-time limit (EA7). Heavy ticks slow the clock only when play is watched live; paused or turn-based play pays nothing. Also, the 26.0 ms figure was measured on a loaded machine. The concern about headroom stands.
- **Architecture.** New domains (15d light, 16a and 16b, magic) are built as composed subsystem objects behind narrow typed interfaces, like src/mind, not as more mixins. This fits the staged law registry already decided.
- **Conservation.** Float64 stays, with mass and fluid next. Add compensated (Kahan) summation or delta buffers wherever tiny fluxes add into huge pools.
- **Light (15d).** Use hierarchical patch clustering or hemisphere ray probes with temporal caching, recomputed only in chunks whose geometry changed.
- **Stiff solids (15c).** Rods with XPBD, or Cosserat rods (Macklin, Müller and Chentanez 2016; Kugelstadt and Schömer 2016). MPM keeps soft, granular and shattered matter.
- **Splitting.** Strongly coupled actors are solved together in one Strang-split or locally coupled substep, not across distant stages of the tick.
- **Four invariant tests for every wave,** not only magic:
  1. Total entropy never falls in isolated runs.
  2. Uniform resting matter gives zero net flux.
  3. A closed cycle yields no net work.
  4. A half-timestep audit of the seams between laws.
- **Minds: the thirst paradox.** Two likely mechanisms:
  - goal chattering with no commitment, so the mind starts toward water, switches, and never refills;
  - drink acts that fail or come up empty, together with delayed credit.

  First look at the trace of one fatal night. Then consider short model-based rollouts (3-5 steps) and commitment: options for temporal abstraction (Sutton, Precup and Singh 1999), or active inference.
  - Main session: commitment must stay generic (temporal abstraction, a learned persistence), never an act-level rule, by the owner's principle.
- **Magic.** See the review entry in docs/magic-science.md:
  - lab de-risking: Monte Carlo for L1-L2, Langevin, Ginzburg-Landau or phase-field-crystal dynamics for L3-L4, analytic checks for L5-L6;
  - curves for the nonlinear transitions;
  - M1 built on a stub of M3;
  - body heat on before M2;
  - surgery as a 1-handle attachment;
  - four early-warning tests;
  - C189 revised.

**Context the reviewer asked for next.** Two items need runs, which wait for the owner's go:
- a profile of the 26 ms idle person;
- one fatal night's trace from mindL6.

The rest are code slices that can be extracted without running anything:
- the reaction rows, `deposit` and the matter-change gate;
- the state layout, a material record row and the surface layers;
- `World.step` with one shadowed mixin and the skip windows;
- the twin protocol and the quiet detector;
- the World, MPM and bonds handoff;
- the mind link, perception records and the menu builder;
- the magic lab's lattice code;
- where M1-M7 slot into the tick.

## 14. Reviewer reply 2 (2026-11-29) and what it changes

The reviewer's reply is references/mark_1_reply_2.md, on docs/review-context-1.md. The magic parts are in docs/magic-science.md (REVIEW 2).

**Adopted (technical):**
- **Performance, exact, no approximation:**
  1. **A coarse brick occupancy bitmap** (8³ or 16³ cells per brick; about 3,000 bytes for 1.6M cells) for the "is anything happening" gates: E nonzero, burning, pushed. It replaces the whole-lattice scans, about 9 ms of a 21 ms idle tick.
  2. **Integer version counters** bumped by the writers. They replace the whole-array cache compares (`_same_as_key`), 31% of the profiled idle tick.
  3. **A cached footing answer for a standing person,** keyed on the pose and the local floor (4.9 ms for one idle person today).
  4. **An incremental structure check.**

  The reviewer estimates 21 → about 8-9 ms for the idle tick.
  - Main session: both the bitmap and the counters need every writer to report what it wrote. The matter-change lint already enumerates the writers (0 unlisted), so each law can re-flag only the box it wrote. That keeps it exact.
- **Seams:**
  - reaction heat through the matter-change gate;
  - `slow_residual` wired into the books;
  - a test that every `_tick_end` and similar shadowed hook calls `super()`;
  - new domains (15d light, magic) as composed subsystems, not mixins 39 and 40;
  - a force and impulse port into MPM and bonds.
- **Minds (to test in the lab):**
  - **Gran's loop.** The destination credit on a walk must be discounted relative to satisfying the need where one stands, and suppressed when the need can be met here.
    - Main session: in its generic form, the credit is the relief there minus the relief here, discounted by travel time. That makes the two-room cycle impossible without any act-level rule. The reviewer's second fix, a penalty on reversing the last move, is a special-case rule, kept only as a fallback.
  - **Jon's death.** First check the carer's reward: does a carer get an immediate signal when a visibly thirsty person drinks the water it brought? Without reliable care, "ask for a drink" extinguishes in the sick, which is what Jon's trace shows.

**The reviewer's three next moves:**
1. the bitmap and the counters;
2. Gran's loop fix and the carer-reward test;
3. the two ledger and seam gaps.

**Owner calls raised by this reply** (taken one at a time):
1. **The build order.** Do performance and gas flow before 15c-15e. Split 15c so the material record and rods land first, with heart, perfusion and pharmacokinetics after a playable voxel MVP. Pull a one-room voxel MVP and a contact-only M1 much earlier. Switch the NPC menu default to the two-level scope menu now. This also settles D9, since gas flow goes on before 15e and M7.
2. **The magic slice order:** M1 contact-only, then M3, then M2 after body heat is on.
3. **Defer sector (c)** (crystal hardening) until tiers 1-2 run, if chiral knots' jamming covers the metallurgy-of-places cases.
4. **A distance-scaled upkeep on permanent doorways.**

**More context the reviewer asked for** (all read-only):
- `_law_footing` and the body-heat code;
- the gas-flow kernel and matbeam.py's crop;
- the mind lab's action scoring and reward code (the destination credit, concerns, actor-critic);
- heat.py's `_face_flux` and `_law_conduct`, and the sky sink;
- the M1 design and the 31 impossible combinations.


## 15. Decision 9: the build order (2026-11-29)

**Decided: option (c),** with the reviewer's agreement (references/mark_1_reply_3.md). This replaces the build order in section 9.

1. **The wave 15 batch 3 follow-up:**
   - the water-on-wood test rewritten to the source band;
   - mass and fluid in float64;
   - potential energy for lifting and climbing;
   - then the end checks, base27, commit and push.
2. **The performance-and-seams lane:**
   - the brick occupancy bitmap and version counters, each writer re-flagging its own box;
   - a version-keyed claim, so idle footing drops from 4.9 ms to about 0;
   - zone masks in the body-heat step precomputed when the body's cells change;
   - an incremental structure check: per-cluster boxes, the 4-cell filter before extraction, cached columns and loads;
   - reaction heat through the matter-change gate, `slow_residual` wired into the books, the `super()` hook lint, and the force and impulse port into MPM and bonds;
   - **the lazy path taught the outdoor gates,** or made obsolete by the bitmap, before D7 (sequencing rule 1);
   - body heat measured again, and turned on for every world if it is under its ceiling.
3. **The gas-flow lane:**
   - a Smagorinsky eddy viscosity, ν_t = (C_s H)² √(2 S_ij S_ij), with C_s about 0.15-0.20, replacing the speed-only mixing;
   - a quadratic wall-shear drag (`GAS_DRAG_QUAD`) on faces next to solids, with `GAS_DRAG_MOM` and the four fire calibrations refitted together;
   - the 20 cm face flux split across the open 5 cm sub-faces by downstream conductance, which retires the max-principle clamp;
   - gasmom, buoyancy, divergence and the PCG vector algebra compiled;
   - then gas flow on for every world, with the stand-ins deleted.
4. **The default climate (D7),** after the lazy path handles climates. Also the smithing corrections.
5. **MVP-1:** a playable one-room voxel scene, with two-level menus on and their behaviour changes declared.
6. **M1, contact-only:** the gem ignites what touches it. It must stay on inanimate fuel and gem cells, away from body heat, until M2 (sequencing rule 2).
7. **Then:** batch 4 (healing), 15c split (the material record and rods first; the skeleton and adult bodies; the heart, perfusion and pharmacokinetics last), 15d, 15e, 16a, 16b, then the rest of magic.

**Alongside, in the lab** (minds), the next run tests:
- **destination credit** = max(0, γ^dur × relief there - relief here);
- **remembered reliefs** capped at 1× and invalidated when stale or contradicted on arrival;
- **τ raised** from 0.01. Main session: as a per-person decisiveness dial in about 0.05-0.10, not one constant, since traits are dials;
- **the full arm with acquired concerns on,** checking that the carer gets an immediate signal when a thirsty person drinks the water it brought.

**Also adopted:** igniters and external heat sources are given as a surface flux in W/m² over their contact area, and the per-cell skin becomes a per-exposed-face node (with layers.py and faceenv.py). Together these fix the cell-size dependence of ignition and resolve D8's lime skin.

**Decision 10 (2026-11-29): the loosened test limits, option (a),** with the reviewer's agreement (references/mark_1_reply_4.md). In the batch 3 follow-up, diagnose all four limits before base27:
- **The room twin (5 → 12%, 8 → 20%).** Check first whether the full law gained physics in batch 3 (real convection, thin plates, float64) that the twin's closed form was not updated to match. If so, update the twin now, or log it against the gas-flow lane (deleted when: gas flow on and the twin refitted).
- **The thin blade (0.6 → 0.75).** Is it a bug in batch 3's partial-cell or thin-plate math (fix now), or the one-skin-node-per-cell averaging across a thin heated edge (deleted when: the per-face skin node lands)?
- **The tree crown loss (10 → 20%).** Neither gas flow nor face heat touches it. Is it a bug in the MPM or bond write-back seam (fix now), or the 10⁻⁴ MPM softening (deleted when: 15c's rods and bond solver)?

Any limit that is a bug is restored at once. Any limit whose cause is due to be replaced gets a switch-ledger row naming that lane. Nothing stays loose without a named cause and a named fix.

## 16. The learned minds at scale: the reviewer's assessment (2026-12-01)

The reviewer's assessment is references/mark_1_reply_9-com.md. Its final position keeps to the owner's principles: no social rules, the complexity in the world, general learning biases, and measured effects as acceptance tests.

**The research it cites** (to be checked by the library before any number enters code):
- homeostatic reinforcement learning over long lifetimes: the Keramati-Gutkin line (Yoshida et al. 2024 and 2026);
- empathic coupling of homeostatic states as what makes care emerge (Yoshida and Man): self-regulating agents do not reliably learn to help unless another's visible distress enters their own drive error;
- compact world-model agents without language models (AXIOM, 2025; schema-based active inference, 2026);
- loss of plasticity in lifelong learners (Dohare, Sutton et al., Nature 2024; Javed and Sutton's Big World Hypothesis).

**Its estimates:**

| Scale | Odds |
|---|---|
| Computational scale (hundreds of NPCs, no GPU per tick) | about 90-95% |
| Survival scale, as mindL6 stands (one-step TD, a linear policy, τ 0.01) | about 25% |
| Survival scale, with the upgrades and the 16a/16b hierarchy | about 75-85% |
| "Emergent humanity", given the cultural copying and the plan cache already planned | about 85% for temperament, trust, grudges, kin care and learning hazards by getting burned |

**What the minds need, in the owner's terms** (each general; none mentions people, promises or magic):
1. **The fixes now** (stage B3, running): marginal destination credit, no memory inflation, confidence on remembered options, τ as a per-person dial, habituation, care through concerns or empathic coupling, from visible signs only.
2. **Social complexity in the world, not the mind:**
   - tasks one body cannot do (a 120 kg beam, holding a wound while another binds it, watch while others sleep);
   - consequences that depend on who saw;
   - real scarcity and unequal vulnerability.
3. **Three general cognitive upgrades:**
   - k-step world-model rollouts (k = 2-4), treating others as moving parts of the world (replacing the destination credit);
   - surprise-scaled learning and episodic memory with eligibility traces on (one burn or one betrayal is remembered);
   - talk as uninterpreted perceived tokens whose reliability the listener learns.
4. **Biological learning biases:**
   - convex homeostasis (built);
   - a bounded horizon with habit inertia;
   - habituation;
   - losses weighted about 1.5-2.5 times gains;
   - a bias to copy peers seen succeeding.
5. **The hierarchy:**
   - the mind chooses what to pursue (scope menus);
   - habits (16a), cultural imitation and the plan cache (16b) carry out how;
   - sleep consolidation prunes stale entries and keeps plasticity.
6. **The budget:** reflexes every tick; choices only when a habit ends or something interrupts, staggered; off-screen people as coarse twins.

**Acceptance tests from psychology** (passed by tuning general dials only):
1. outcome devaluation and habit lag (Dickinson);
2. the partial-reinforcement extinction effect;
3. one-trial aversion;
4. risk sensitivity under scarcity;
5. social learning and order effects (L1-L5).

## 17. Reviewer reply 10: a code audit (2026-12-02)

The reply is references/mark_1_reply_10.md. The reviewer read the code itself. The main session verified the main claims against the code before acting on them.

**Engine, confirmed in the code** (src/voxel/heat.py, matterchange.py):
1. **Mass bookkeeping on internal conversions.** Charring (two calls), melting and setting call the matter-change gate without `book_mass=False`; "burns out" passes it. So melting iron books the iron to `gone` and cancels the molten metal's fluid total. Charring does the same to wood and char.
2. **The face overlay.** A face with an overlay row and no natural-convection value falls back to the old constant h (`H_CONV`) instead of the new convection law, so a default row changes the physics.
3. **Replacement.** The matter-change gate keeps the old matter's heat in place: a 500 °C wood cell overwritten by 20 °C stone becomes about 140 °C stone.

The reviewer names these as the real bugs behind most of the 16 red tests. The remaining four are wiring drift: the manifest, the mixin MRO, the snapshot attributes and the probe defaults.

**Efficiency (the reviewer):**
- float64's +16% is mostly `_matter_scan`'s whole-array shadow comparison (57.6 MB a scan, about 51 MB extra per world). Delete it with version counters and bricks.
- Gravitational potential energy belongs as a state function of matter height, or at least body PE should be separate from held-object PE; F2 pools both in one wallet per person.
- Fick transport in solids should be one backward-Euler sparse solve, not an explicit loop truncated at 50,000 substeps.

**Mind lab B3, confirmed in the code** (lab/mindL/mind.py). These explain the hunger regression (79 turns a night at the hunger cap, against 58 for B2 full and 47 for the rules):
1. **F3** zeroes a remembered option whenever it is missing from the menu, including when it is missing only because the agent is sated or the cook stepped out. Negative evidence should come only from a missing room fixture.
2. **F2** clips the rescale at 1, so food remembered when slightly hungry is undervalued when starving. Assign the remembered need directly.
3. **F4** fixes τ per person, so a moderate hunger drop cannot stand out. Make τ adaptive to the drive, τ_eff = τ / (1 + k D), which is generic.

Do not run the 67-minute loop check against the superseded baseline. Run seeds in parallel.

**Magic lab:**
- Do not run a standalone L1 just to rediscover a 2012 paper. Design the SSE code for L2 (two coupled copies and the charge-2 condensate, where dimensionless ratios feed Level 1), with a one-copy V = 0 point as its unit test.
- **A physics error in PASS_RULE_L1 item (d).** A Coulomb fit on a periodic L = 6 torus has only two separations and 30-50% image distortion; fit the periodic lattice Green's function (Ewald) or 1/k̂² in momentum space instead.
- Measure the diagonal S_E(k, τ), not the off-diagonal S_B(k).
- Nonzero-winding ground states on the 16- and 32-site clusters are an artefact (a torus circumference of 4 bonds against the 6-bond hexagon) that disappears at L ≥ 3.
- Two nits in the ED: dead code, and memory (int32 indices would cut the peak 3-4 times).

**Answers to the seven questions:**
- The reconciliation is strongly endorsed.
- New magic runs and new mind features are frozen until three things are done:
  - the 16 red tests are fixed and base27 is committed, with the stray root files cleaned;
  - Level 1 sheet v1 exists, with three contents: (a) the macroscopic equations stepped on the 5 cm grid; (b) the ledger terms and ports; (c) every dimensionless constant entering src/voxel, with its provisional value, the lab step that measures it, and its cases. Any lab step that exports no engine constant is cut;
  - the build map and the interfaces are recorded.
- The minds' first step is the three B3 bug fixes; k-step rollouts only if depletion still loses.
- The voxel transfer test is MVP-1: one room, 2-3 bodies, one water source, one food source, one illness, with the actual lab learner wired through mindlink against the rules. lab/mindL and src/mind should not keep diverging.
- The fire test keeps both checks.
- The brine fact is redefined against the energy injected.
- float64 is accepted, with no float32 path.

**Process:** pytest-xdist and test tiers, so a full suite takes about 5-10 minutes, not 72; small commits per lane.

## 18. The constitution change: Level 1 is the constitution (2026-12-02)

The owner adopted this after discussion with the reviewer (references/mark_1_reply_11.md). Full text: docs/magic-science.md, "CONSTITUTION CHANGE"; record CONST2.

**The rule.** An engine failure is fixed in the Level 1 effective theory (its energy functional, its dissipation operator, its couplings), never by a patch in src/voxel. Level 0 is a postulated UV consistency ontology, not a derivation gate. The standalone photon run (L1 Part B) and L6 are parked. The anti-hack discipline is unchanged.

**The constants come in three buckets:**
- **A, world-scale dials,** windowed between human-scale use and A2 / G4. The main session's note: take the geometric middle of the window for dials spanning orders of magnitude; an empty window is a structural conflict found before any code.
- **B, real-world inputs.**
- **C, emergent dimensionless ratios** from mesoscopic boxes.

**The magic lab, refocused:**
- **M-Lab 1:** the Level 1 sheet and the window solver.
- **M-Lab 2:** the GENERIC toy box with the G2 exploit tests.
- **M-Lab 3:** the chiral knot box (decides D12) and the charge-2 border box.
- **M-Lab 4:** the two-branch quantum check, last.

**The execution order:**
1. The engine repair, then base27.
2. M-Lab 1 and the build map.
3. Then in parallel:
   - magic: M-Lab 2 and 3;
   - mind: the B3 bug fixes and re-run, then the MVP-1 transfer plan;
   - engine: the performance and seams lane, with the four magic ports locked by M-Lab 1, then gas flow → D7 → MVP-1 → contact-only M1.

## 19. Reviewer reply 13: answers to review packet 4 (2026-12-02)

Source: references/mark_1_reply_13.md, answering docs/review-context-4.md. The reviewer accepted the four library-backed corrections (random-grain remanence 0.10-0.26, film boiling rather than a steam explosion, 1-2 m/s elastic shards, the 3-6 micrometre lime skin), the below-0 K fix (f967307) and M-Lab 2 (09e701e).

- **Q1, paid charging W_d (for slice M1).** The store is an extra resonant load channel on the resonator (IR11): P_to_store = Gamma_ch(delta) E_r with a Lorentzian in the detuning delta = omega_drive - omega_store; inside the store, dF = eta_w dW_d and Q_write = (1 - eta_w) dW_d >= 0 to the gem cells through P1; for a contact gem s'^2 = s^2 + eta_w dW_d/(m e_1), climbing past abs(s) = 1 into overcharge until IR6 cracks; the passive leak runs alongside, so the charge saturates where eta_w P_to_store = P_leak(s). Books: P2 draws P_in/eta_b, P_in enters E_r, (1/eta_b - 1) P_in is body heat; dW_d moves within magic_E. MAIN-SESSION NUANCE: the channel's detuned rate Gamma_ch(delta) = (omega_r/Q_ch)/(1 + (2 Q_ch delta/omega_r)^2) must enter both the resonator's loaded Q and the transfer (one owner per joule); the reply's 1/Q_L uses the undetuned 1/Q_ch, which drains E_r faster than the store receives when detuned. eta_w is a per-material store column, (u).
- **Q2.** Agreed: a recoiling face's Fresnel split is taken in the frame of the midpoint velocity v_e = v + p/2M, where the face's kinetic energy is unchanged; back in the lab frame the face gains p.v_e = p.v + p^2/2M (exact L1). Goes into the sheet.
- **Q3.** E_pair owns the ring's whole flux energy, (Phi_0M^2/2 L_ring) W^2; W_th is only the floor on drawable winding. Opening pays E_pair(W_0) + E_surg; a quench releases both as heat; W_max = floor(L_ring j_c A_wire/Phi_0M) (closes M-Lab 2 finding E).
- **Q4, the mind (B3R).** Accepted as failed. Two code-level causes in lab/mindL/mind.py: (A) `_confidence` decays every remembered option toward p0 = 0.05 with a 2-night half-life, including uncontradicted fixtures (the well): a design flaw against object permanence; fixtures keep confidence until seen missing, and only contradicted or mobile entries decay. (B) `_see` gives negative evidence only for a missing fixture, so an option that needs a person or a loose object (buy, work: the cook and the pot) keeps its confidence when the person has left, which drives two-room ping-pong; negative evidence must fire when the needed fixture, person or loose object is absent, but not when the act is only suppressed by the agent's own satiety. MAIN-SESSION NUANCE: B3R implemented reply 10's F3 exactly as written ("negative evidence only from a missing room fixture"; checked by the B3R sceptic); the walking rise traces to that specification, which reply 13 now widens. The 0.11-0.18 in-room score has two suspects: the world model's linear extrapolation of felt thirst beyond its trained range (world_model.py) and F1 subtracting a cross-need maximum (mind.py line 305 takes the largest drive drop over all needs). Next: print, on the stored seed-20 replay, which in-room option gives that score and its predicted vector; then arms Z_fixkeep (both F3 fixes) and Z_k0 (F4 off), from the stored childhoods, in parallel; Z_bugs only if these two do not separate walking and deaths.
- **Q5.** O3 re-settled: a fit adult within about 2 minutes; eta_b 0.41, margin 2.4.
- **Q6.** All eight answers of the performance-and-seams design agreed; "exact and not slower" is the gate, under 10 ms idle a goal. Catch applied: P2 `draw_fuel` does not book waste at the muscle efficiency of 0.22; magic converts at eta_b.
- **Q7.** Charged lava fields stay: passive cooling saturates at abs(s) <= 1, below the crack point, at about 0.05 J/kg in basalt; real thermoremanence.
- **Q8.** D8 adopts the per-face front depth x_f by the Stefan law, X_max(aw) with Millington-Quirk saturation, and lime diffusivities of 1-3e-6 m2/s.

## 20. Reviewer reply 14: audit of packet 5 and the live work, answers, next TODOs (2026-12-05)

Source: references/mark_1_reply_14.md, answering docs/review-context-5.md (e4512eb) after auditing commits 772f58e, 55ff3e1 and 6b14ebc and the work in progress in the tree. Every committed claim in packet 5 was confirmed.

**Live catches, acted on the same day.**
- Engine slice 4 (in progress): two cache-identity bugs in src/voxel/bricks.py: `refresh_occ_E(w, rest=...)` leaves `rest` out of `occ_src`, so two calls with different `rest` values and no epoch bump serve stale occupancy; and the cache keys on the raw `E.ctypes.data` pointer without the array's lifetime (the address-reuse hazard just fixed in outside_world). The slice 4 step was stopped and resumed with both fixes and a test for each, plus the reviewer's limit that the per-writer mutation check run in under 5 minutes on targeted scenes.
- Mind B3T (in progress): stopped (lab/results/mindL6/B3T/STATUS.txt). Its interim tables show MECHANISM NOT MET in both arms. The true root cause is errors-in-variables in `_learn_watched`: the watch update regresses dv = s1 - s0 on z = s0 while perceived needs carry independent noise at t0 and t1, so the same noise draw enters input and target with opposite signs and Cov(z, dv) carries -Var(eps0): regression to the mean makes a negative thirst slope on every often-watched verb even when nobody drinks (B3T's own diagnosis put 98 percent of wait's slope in the watch channel). B3T's INGEST cue also hard-coded verb names and fired when anyone in the room ate or drank, re-injecting phantom relief.

**Strategy (reply 14 section 2), adopted.** The engine lane has the highest return (slices 1-3 gave about 20 percent idle and 28 MB with exact goldens; slices 4-16 unblock gas flow, D7, MVP-1 and M1). The mind lab stops chasing B-DEP in the 2D inn: fix the watch bug, one short confirmation run, then freeze lab/world2 economy tuning and build the MVP-1 transfer bridge. M-Lab 3b runs to the end (it feeds A6 and A10); M-Lab 3a runs only its G1 decisive subset (about 4-6 h of the about 40 CPU hours), with G2 and G3 deferred until slice M5 approaches.

**Answers to packet 5's questions, adopted as decisions.**
1. The store's resonance lives in `magic_lines`: a store-coupled line is tagged with eta_w; the two v1.5.1 columns are removed (errata v1.5.2).
2. Driving a store against its own sign: a two-leg reversal through s = 0 with no new dial: leg 1 dumps the old stored energy m F(s) as heat (nothing returned), leg 2 is normal W_d charging in the new sign (errata v1.5.2; a new toy check C10).
3. Closing a doorway ring: a mage may first drain W down to W_th into a store or load; breaking the ring (W_th to 0, plus E_surg) always releases the floor and rim energy as heat, as a quench (errata v1.5.2).
4. A charging step past e_cap is cut at e_cap, IR6 fires, the remainder stays in E_r (agreed).
5. The mind's credit rule: fix the watch update (intercept-only or an independent lagged regressor) and strip the INGEST cue; if cue competition is kept, only the context cue and served-to-me events.
6. F4: k = 0 until the watch bug is fixed.
7. The per-writer audit and the bitwise NaN semantics: agreed.
8. D12: PASS_RULE_M3A's criteria are well posed (c_ret >= 0.01, CR4 >= 0.1, f_arr >= 0.5, c_a >= 0.01, a non-empty K p retention and annealing interval, f_burst >= 0.3 leaving a pocket); run the G1 decisive subset now.

**Next TODOs (reply 14 section 4).** Engine: fix bricks.py and finish slice 4; slices 5-7 (aim under 10 ms idle); 8-14 (the super() lint, slow_residual, the four zero-coupling ports with P2 at eta_b); 15-16 (body heat); then D9: gas flow, D7 climate, MVP-1, contact-only M1. Mind: the watch fix and one confirmation (B3U, running), freeze lab/world2, the MVP-1 bridge behind src/mind/choosers.py and mindlink.py. Magic: finish 3b and feed CR7, CR8, CR9, CR12 into the window solver (A6, A10); the 3a G1 subset; errata v1.5.2 and the locked M1 contact-gem spec.

## 21. Reviewer reply 15: audit of packet 6, catches, answers, next TODOs (2026-12-06)

Source: references/mark_1_reply_15.md, answering docs/review-context-6.md (b091482) after auditing the seven commits against the code and reports. Every major claim verified.

**Catches (each confirmed in the code by the main session).**
1. `bricks.claim_key` returns raw `id(w.mat)`, `id(w.eid)`, `id(w.moving)`: the address-reuse hazard just fixed in `_ident`. Switch to `_ident`.
2. The lab reader knows `drink`, not `drink from`: a voxel room offering `drink_from` would silently score zero in the adapter and kill T-GAIN. The room exposes the verb `drink` (on a reachable vessel, or `take` then `drink`); no synonym in the adapter.
3. MVP-1 throughput: a room-day is about 3.5 million 25 ms ticks, so the 34-room-day, 15-seed, 3-arm plan is impossible tick by tick; slice 1 must benchmark one room-day of BodyWorld with `slowtime` folding of body heat and digestion before any multi-seed run; check the adapter loads B3U's `cn2` blobs; E36 must hand continuous 0-1 thirst and hunger to `Seen.body`, not words.
4. The toy's `gamma_ch` puts omega_r in the Lorentzian's denominator; it must be omega_store, so that f_lo and f_hi stay the half-maximum edges when an external cavity has omega_r != omega_store.

**Answers, adopted as decisions.**
1. kappa = lambda_L/xi is a Bucket A dial: type II, window [1/sqrt2, 5.0], pick 2.0 (stable, quantised, pinnable tubes need type II; at kappa 2 the border is one cell at lambda_L = dx, closing A10 at 0.05 m and A6 wide). T7: in type II a W-quantum rim is W separated single-quantum tubes, so K_rim = W eps_1 to leading order.
2. M-Lab 3a DEFERRED until M5 pre-work (D12 UNCLEAR). When resumed, V3 is rebuilt on `Box.terms` and may go to rho0/h = 32 by a new dated rule if it shows clean O(h^2) over 8, 16, 32.
3. Engine order: the claim_key fix and the body-family per-writer check, then E35-E38, ahead of the magic ports. Then benchmark one MVP-1 room-day; if body heat dominates, land E12 (zone masks) then, otherwise before M2.
4. E38 through `_law_life`'s existing fit and perfusion path, like COLD_BAND, no trope kill-switch. Dehydration on `deficit_pct` (percent of body mass): 3 percent fit 1.0, 6 percent 0.7, 9 percent 0.3 (collapse, faint), 12 percent 0.0 (death). Starvation on lean_frac = lean_g / lean0_g (lean0_g added at init): 0.85 fit 1.0, 0.70 0.3 (collapse), 0.60 0.0 (death), plus acute hypoglycaemic impairment when unmet energy persists with glycogen and glucose depleted. MAIN-SESSION NUANCE: the commonly cited fatal water loss is 15-25 percent of body water, about 9-15 percent of body mass, so the 12 percent death threshold sits at the early end; all thresholds stay (u) until the research library cards Adolph 1947, Sawka et al. 2007, Cheuvront and Kenefick 2014, Cahill 1970, Keys et al. 1950 and Henry 1990 (request 2026-12-06).
5. E39: MVP-1 runs with T-CARE NOT TESTED; care returns with E22 (healing, infection).
6. PASS_RULE_MVP1, by a dated pre-run addendum: LOST = dead or E38's dehydration collapse (about 8-9 percent of body mass); the 5 percent line stays a reading. T-WASTE weaker form and T-GAIN over the first 3 room-days agreed, with a smoke check of fresh against carried variance on one seed; if a single-hit T1 is compressed, T1 becomes excess need-hours (the integral of max(0, need - 0.3)) over the first 3 room-days, by a dated pre-run revision.
7. M1 spec: `strength` is a dimensionless multiplier on the peak channel rate, fixed at 1.0 for every M1 store line; a pure discharge is Wd_offer = 0, never a detuning; M1.0 tests the line-to-resonance conversion and that gamma_ch at 2 pi f_lo and 2 pi f_hi is half of gamma_ch at omega_store, also when omega_r != omega_store. OQ-M1-1 (eta_b 0.41 for the scripted source) and OQ-M1-3 (tick-resolution erasure) approved.
8. Engine guards: the body-family per-writer check now; the dynamic E and gas per-writer check after MVP-1, right before M1 adds E writers.
9. Slice 7's exact vectorisation accepted; cached extraction (E13) deferred.
10. 3b's three deviations accepted (A4 is the kappa-to-infinity asymptote; A6's square-root form is the true small-kappa asymptotics; A7 a rule-text sign typo); CR9 stays UNCLEAR until M5 or M7. Errata v1.5.3 takes F-D1 (the general fourth-order Q invariants), F-D3 (kappa = 2.0 and the T7 separated-tubes note) and F-D5 (xi softening near T_pair, guarded by n_s >= n_s0/2); F-D6 (no flow alignment, C149) is an M5 open item.

**Next TODOs (reply 15 section 3):** the engine guard closure; MVP-1 blockers E35-E38; MVP-1 slice 1 with the throughput benchmark and the pass-rule addendum; magic errata v1.5.3 with window run 11; after MVP-1: the dynamic E and gas per-writer check, the magic ports, slice M1.

**Library answer on E38 (2026-12-06, Library responses/2026-12-06-mark1-dehydration-starvation.md), REPLACING the reviewer's provisional thresholds.**
- Dehydration death is about 15 percent of body mass in heat and up to 25 percent in cool air (Adolph 1947; Leithead and Lind), not 12 percent; experimental men recovered from 11 percent. The band is on percent of total body water: fit 1.0 to about 5 percent TBW, about 0.8 at 10, 0.55 (the faint) at about 17, 0 at 25 percent TBW.
- The reviewer's 0.3 "collapse" points would make bodies faint where real people were awake (fit 0.55 came at 7.1 percent of body mass on that curve; Minnesota men at 0.73 protein left walked 22 miles a week). Impairment goes on work capacity (starvation: strength about p, endurance about p^3.5 with p the protein left; dehydration: aerobic loss growing with skin temperature), not on brain perfusion, until near the end.
- Starvation death at protein left about 0.67 (SD 0.1, clipped 0.55-0.80, drawn per person) or lipid under about 1 kg; fit_starve stays 1 until the last 2-4 days.
- Two digestion.py corrections: PROTEIN_SHARE_FAST 0.06 is the obese value (Dulloo: P = 1/(1 + 25.4 FAT0/FFM0), about 0.19 lean); glycogen splits into a liver pool of 100-110 g that feeds glucose (empty by 36-54 h) and local muscle glycogen. Obligatory urine becomes solute-driven (about 0.5 L/day fasting, 0.2 L/day on 100 g glucose); stores free tissue water as they burn (3 g per g glycogen, 3.7 per g protein). Hypoglycaemia thresholds on glucose plus ketones. The death fits combine as min(water, starvation); water sets the clock (median about 7 days when both stop).
- Acceptance tests: death at 2/3/5/7 days at 49/43/38/32 C resting without water (Adolph); a lean 70 kg man without food dies at about day 55-65.
- The E38 step of the running engine round was re-instructed with these numbers before it started.

## 22. Reviewer reply 16: audit of packet 7, catches, answers, the MVP-1 unblocking plan (2026-12-06)

Source: references/mark_1_reply_16.md, answering docs/review-context-7.md (c1f1611). Every major claim verified, including the untuned E38 acceptance ("a gold-standard validation").

**Catches (each confirmed in the code by the main session).**
1. The hunger spike is a digestion.py bug: E38 lowered LIVER_OUT_G_MIN to 0.05 g/min (Rothman), but resting carbohydrate demand is about 0.11 g/min, so the raw glucose tank st["gluc_g"] empties in about 85 minutes while the liver still holds about 100 g; hunger() reads the raw tank, not plasma_glucose_mM(st), so hunger passes 0.3 in 1.2 h even asleep. Fix: hunger reads plasma_glucose_mM (fed resting hunger stays under 0.3 for about 5-6 h).
2. Slow time's fixed cost: a 300 s fold took 65.2 s of wall time and a 3,600 s fold 82.5 s, so about 60 s of each fold is probe overhead (603 slow ticks before the jump); cut it.
3. Resident bodies never saw the door because it was not in what they know; with E40, bodies that know their world start knowing the room's stores and door.

**Answers, adopted as decisions.**
1. MVP-1 throughput: combine all three routes. (a) Awake-wait folding in slowtime.py (E41), strictly gated and twin-verified: fold when every live body is asleep or awake on an idle wait job (no walk or act job, no fire, nothing moving, no pending percept, reflex or threat), up to the next decision boundary or watchpoint (thirst, hunger, faint); hand back to exact 25 ms ticks the moment a mind acts or a watchpoint fires; sub-second re-entry. (b) While a body waits in a quiet room, re-ask its mind every 300 s, or at once on a percept or watchpoint. (c) Drop the 30-day voxel childhood (88 percent of the cost): carried (B3U inn blobs, learning on), fresh (empty, learning on) and rules run directly in the room for 6 room-days over 10-15 seeds; T-GAIN days 1-3, T-DEAD and T-WASTE days 1-6, fixed in a dated pre-run Addendum 2. Target about 2-5 wall-minutes a room-day.
2. E40 approved: walk rows to known stores, doors and objects; resident bodies know the room's stores and door at start.
3. E12 (body-heat zone masks) now, with E40 and E41.
4. skip_quiet is the reference for "exact"; the legacy non-skip_quiet flat-field blur (one float32 ulp in o2) is documented, not rewritten.
5. E38's desert-day reading of Adolph accepted.
6. Fix the hunger bug now; carding ghrelin and meal timing waits until after MVP-1.
7. A6's closure accepted as is; kappa's upper edge 5.0 stays ASM.
8. stores.py's limits are sufficient for MVP-1.
9. Addendum 4's file-time order: no concern.

**Main-session notes for the plan (not yet acted on).** (i) The 300 s waiting grain changes when minds act, not the physics; all arms share it, but the carried weights were learned at the inn's own decision cadence, so the voxel grain should be set against the inn's step length (checked and stated in Addendum 2) for the transfer test to be fair. (ii) Awake-wait folding is the riskiest piece: it must be twin-verified so a folded wait gives the same body state as ticked waiting to the engine's tolerance, and every watchpoint must break the fold. (iii) The hunger fix changes a signal minds read, so golden cases with minds may move; each declared with its reason.

**Next (reply 16 section 3):** the hunger fix, E40, E12 and E41 with a re-benchmark (one room-day of three awake bodies walking, drinking and eating in about 2-5 wall-minutes); Addendum 2 and the seed-10 power smoke check; then the MVP-1 run. After MVP-1: the dynamic E and gas per-writer check, the magic ports, slice M1.

## 23. Reviewer reply 17: the 3.31 h room-day diagnosed, answers, next TODOs (2026-12-09)

Source: references/mark_1_reply_17.md, answering docs/review-context-8.md (8e2dea4). Rounds 1 and 2 verified clean and bit-exact.

**The reviewer's diagnosis, and the main session's check.**
1. Fine ticks (57 percent of the day): the reply attributes about 96 percent of the 93,508 fine ticks to E42 times Q6 (body C's 128 intake acts, 80 helpings of bread and 48 drinks, each followed by the 700-tick probe retry). MAIN-SESSION CHECK, NOT SUPPORTED by the bench's per-chunk data (w16/bench2/day_24.json): the 8 largest chunks, which include the two in which C emptied the stores, hold only 15 percent of the fine ticks, and the median 600 s chunk has 659 fine ticks while everyone waits. Most fine ticks are a per-fold overhead spread through the day; the likely source is the remainder of each 300 s advance below two probe periods, which is ticked (about 193 ticks, e41 report), multiplied by staggered wakeups. E42 and Q6 remain real and worth fixing (behaviour, learning, the spikes), but they are not the main fine-tick cost.
2. Folds (41 percent): three exact multipliers, each confirmed in the code. (a) Staggered wakeups: the quiet wait's duration WAIT_GRAIN_TICKS counts from each body's own tick (mindlink.py about line 671), so three bodies wake the fold three times per 300 s; snap quiet wait end-ticks to a shared 300 s grid. MAIN-SESSION NOTE: the grid (12,000 ticks) is a whole multiple of the probe period (600 ticks), so snapping may also remove the ticked remainder of point 1, which would make it the largest lever on fine ticks as well. (b) thermal_net rebuilds surfaces and face arrays over about 300k cells every chunk, and the module-level _STRUCT cache copies and compares whole input arrays (about 9.6 MB): replace it with a per-world cache keyed on (matter epoch, body generation, region box, skip cells), as in bricks.py. (c) The nonlinear piece's hold restarts at NL_H0_S = 1.0 s every chunk and ramps up again (about 10 Picard sub-steps with CG solves on a 2,000-node net); carry it across unchanged chunks, and test a 600 s chunk where the watchpoints allow, twin-verified.
3. Hygiene: keep slowtwins._short_ticks minimal and audited against replay_attention_full.

**Answers, adopted as decisions.**
1. Reject (b) the 10 cm air grid and (e) the energy floor. The mix: fix E42 and Q6; land the three fold cuts; an optional room trim (a) to 3.2 x 3.2 x 2.2 m with 2-cell walls, only if a room-day is still over 20 minutes; then 10 seeds x 3 arms x 6 room-days (180 room-days) in 4 parallel seeds, about 7.5-11 wall hours at 10-15 minutes a room-day.
2. The fold's 0.03 K switch is moot without a floor (if a floor ever returns, the fine and fold paths share one box definition).
3. E42 in digestion.py, physiological, never in the chooser: real bodies stop drinking within 1-2 minutes by oropharyngeal and gastric metering and stop eating by gastric distension, long before absorption, and need returns if absorption does not follow. And B3U is a one-step TD learner (dv = s1 - s0 right after an act): without pre-absorptive satiety a drink moves thirst by almost nothing during the act, so no arm could learn that drinking relieves thirst. E42 fixes the binge and the learning signal together. The research library cards the kinetics first (Figaro and Mack 1997; Zimmerman et al. 2016, Nature; Rolls et al. on gastric volume and meal satiety).
4. The 300 s grain only in quiet rooms is agreed, with end-ticks snapped to a shared grid.
5. Walks to loose objects are deferred until after MVP-1.
6. Chase and fix the first post-meal probe failure now.

**Next (reply 17 section 3):** the library cards E42, then E42 lands; Q6 and the three fold cuts; a full room-day re-benchmark (target 10-15 wall minutes; trim the room only if over 20); MVP-1 Addendum 2 (10 seeds x 3 arms x 6 room-days, no voxel childhood, T-GAIN days 1-3, T-DEAD and T-WASTE days 1-6), the seed-10 power smoke check, and MVP-1 in 4 parallel seeds. After MVP-1: the dynamic E and gas per-writer check, the magic ports, slice M1.


## 24. Reviewer reply 18: audit of packet 9, three catches, answers, measured profile, next TODOs (2026-12-11)

Source: references/mark_1_reply_18.md, answering docs/review-context-9.md (c713caa). E43 (both energy faults), E42 and the runner's 21 tests are verified clean; E44 is confirmed at mechlaw.py lines 837-844 and 1039-1041.

**The catches, and the main session's check.**
1. **The menu question was misstated (CONFIRMED; our error).** Of the rows packet 9 called unmapped, strike, flee_to and open ARE lab verbs ("strike", "flee to", "open" are in world2's DUR, so in reader.VI). Only kick_in, shout_fire and close_door are unmapped. Our own check output says so (day_01.json weights.unmapped: kick_in 6-8, shout_fire 9, close_door 1). The build lane's report claimed otherwise, and packet 9 and build map N27 repeated it without checking that file.
   - **A trap in option (a) (CONFIRMED).** In seam_adapter.open_step, an unmapped pick gets a = None, so close_step skips both wm.update and actor_update. An unmapped verb's logit stays 0 forever, and no reward could teach the learner to drop it.
   - **Why the mapped acts were picked so often (CONFIRMED in part).** mindlink.BODY_SIGNALS is ("hunger", "thirst") only. B3U's drives include safety and rest (world2 DRIVES: energy, safety, company, standing, wealth, rest, curiosity). In the inn, strike, flee and open moved safety and rest, so with those channels pinned at 0 in the room, their scores sit near wait's. The reply's per-blob numbers (counts 96.8, 44.7 and 3.3; scores within 0.02 of wait at tau 0.086-0.102) were not re-measured here.
2. **What made the active turns.** The cascade was this: each strike or kick interrupts the other waiting bodies through sounds and percepts, and they make another non-wait pick. Opening the door does not stop folding (measured by the reviewer). One brief walk costs PROBE_BACKOFF = 600 fine ticks before folding resumes, which gives the 643-923-tick half-active turns.
3. **Watch-update wording (CONFIRMED).** Mind._watch (mind.py lines 501-502) fires per other body whose act count in the interval is exactly 1. The adapter matches it; only Addendum 2's prose was loose.

**Answers, adopted as decisions.**
1. Run the seed-10 power smoke check with the per-writer E audit on. The general dynamic E and gas check stays right after MVP-1.
2. **The menu: a clean option (a), with identical menus in all arms, no per-verb costs and no B3U childhood re-run.**
   - **Body channels:** expose the voxel body's harm as safety and its exertion as rest in Seen.body, beside hunger and thirst, with the reward unchanged (the drop of the drive).
   - **Unmapped verbs:** give each unmapped verb a learnable scalar actor weight (starting at 0, the same TD actor rule, included in pi).
   - **Addendum 3:** both are written down in it before the run.
   - MAIN-SESSION NUANCES:
     - The body's harm exists as wounds and harm boxes (physiology.py), and exertion as the met level in the body-heat record (bodyworld.py: h["met"]). There is no ready 0-1 "safety" or "rest" number. Addendum 3 must fix how each maps onto the inn's scale before the run, with the mapping stated and not tuned on room outcomes. Otherwise the transfer test also measures our scaling.
     - The rules arm's use of the two new channels is fixed in Addendum 3 too.
     - One scalar per unmapped verb, not one shared by all.
3. **Throughput.**
   - **First:** find what keeps active turns at 12,000 ticks (the strike and kick cascade, any stuck-walk or seal blocker), and take the measured exact cuts.
   - **Then:** the room trim to 3.2 x 3.2 x 2.2 m with 2-cell walls NOW (a quiet room-day is about 25 minutes, past reply 17's 20-minute trigger).
   - **Then:** re-benchmark one full room-day on seed 10 before the 10-seed run.
   - **The reviewer's profile (section 4 of the reply):**
     - the trim gives 1.7-2.2x (255,680 against 460,032 cells);
     - the 42-tick re-probe is about half of a quiet turn;
     - dyn_face_g and dyn_eval are called about 410 times per turn;
     - _hot_make runs 4 times a tick, because lazylaws._hot drops the record inside any law that can write;
     - _burning_scan runs 175 times per 100 ticks with no fire;
     - _law_o2 scans the whole field twice a tick;
     - the projection is 4-7 wall-hours for 180 room-days.
   - MAIN-SESSION NUANCES:
     - **Conduction is already windowed:** _law_conduct runs on _hot_window() (sim.py line 383), not on all 460k cells. Its cost is that the window spreads over most of the warm room (packet 8 section 3), so the "window it to the hot box" win will be small. The trim and the faster face kernel are the real levers there.
     - **The re-probe is real fine ticks:** skipping or shortening it must be shown exact (twin-verified or bit-identical), because those 42 ticks advance the world.
     - **A Numba kernel is accepted only bit-identical** (no fastmath).
     - **An epoch-keyed _hot** keeps the existing audit check against _hot_make.
4. The watch update is per other body that acted exactly once; the adapter stays, and Addendum 3 fixes the wording.
5. **A body that leaves.**
   - **LEFT** is a third outcome in mvp1_run.py and Addendum 3. It is printed beside LOST, never counted as a 6-day survivor, and the time after the exit is excluded from T-WASTE and X.
   - **The door is barred from the outside** (no key inside). open and kick_in stay on the menu.
   - MAIN-SESSION NOTE: the engine has physical bars and bolts (mechlaw: "Barred is a bar ..."), so this is room data, not a gate. A kick may still break a bar if the physics allows.
6. **The felt level.**
   - Do NOT start bodies half-dehydrated.
   - Ask the research library for one card on measured voluntary drinking and meal onset (the reply expects about 0.15-0.25 felt thirst at a 0.8-1.0 percent deficit, and 0.25-0.35 hunger).
   - Set the catalog's (u) 0.6 from it, or let rules ramp continuously above the onset, so rules is an honest baseline.
7. **E44:**
   - one depositor, _book_blow;
   - _start_swing deposits nothing and returns the blocker cells;
   - the leaf's energy lands once: on the blockers when a blocker stops it, on the hinge and frame at a stop or latch;
   - a test that a blocked kick closes to 1e-6 J.

**Next (reply 18 section 3):**
1. E44.
2. The exact cuts and the room trim, and a check of PROBE_BACKOFF.
3. The library card on drinking and meal onset, then the catalog's level.
4. Body channels and unmapped scalars in the adapter, the barred door, LEFT, the trim and Addendum 3.
5. One full room-day on seed 10, then the audited seed-10 smoke check, then MVP-1 (10 seeds x 3 arms x 6 room-days, 4 parallel).
6. After MVP-1: the dynamic E and gas check, the magic ports, M1.


## 25. Reviewer reply 19: audit of packet 10, the work_out catch, answers, the final pre-MVP-1 gate (2026-12-11)

Source: references/mark_1_reply_19.md, answering docs/review-context-10.md (db55ba3), with commit 85156b0 audited. E44, E45, the body channels, the unmapped scalars, LEFT, the trimmed room (1.6x accepted) and the watch wording are verified clean.

**The catches, and the main session's check.**
1. **E47's root cause: work_out has two meanings (CONFIRMED).**
   - energetics.spend_J credits books.work_out with the mechanical joules and release_J debits them. That makes work_out an in-flight reservoir, and the ledger in bodyheat.py (E_sum + shed + pool_J + stores_J + work_out = constant) counts it.
   - mechanisms.deposit with an actor also adds the joules to w.work_out as it puts them into E.
   - So a paid blow does three things: _pay_strike (note_work, then release_work) and _book_blow (deposit with the actor). The net is E + J and work_out + J, which counts the blow twice.
   - OUR ERROR: E43's door-push fix used the same pattern (note_work, release_work, deposit with the actor), and tests/test_w17_door_energy.py's _closure leaves work_out out ("a credit, not a store"). The test therefore could not see the same double count on pushes.
2. **E48, a clue.** 99 kJ over 300 s is 330 W, about three bodies' heat. Look at the twin's split: in BodyHeatTwin, radiation goes to the walls through the star and sensible and latent heat go to the air sink. Compare that with the fine path (_env_radiation), as well as the outer walls, roof, floor and outside strip. Checked in the code: the twin delivers sensible minus radiated heat to _airsink() and credits the radiation to the walls it sees.
3. **E49.** physiology raises harm only for blow energy above BODY["bruise_kJm2"] x contact area (12 kJ/m2, about 120-240 J at 0.01-0.02 m2). So 65-154 J bare-hand blows can sit below it. Confirm e against b_hit on the 8 hits. CONFIRMED in the code: `if e > b_hit: self._wound(p, e - b_hit)`.

**Answers, adopted as decisions.**
1. **E48:** decompose the boundary loss term by term over one turn from the same checkpoint, including the star and the air sink. Fix the under-shedding boundary, and make the per-turn boundary shed twin-verified. The budget is 1 percent of the turn's heat flow and at most 0.05 K of mean air drift per 300 s turn.
2. **E47:** one meaning for work_out, the in-flight reservoir, everywhere. deposit never credits work_out for an act already paid through spend_J (the landing joules release it), and every closure test includes work_out, test_w17_door_energy._closure among them. Audit every non-lattice work path: whiffed swings (the kinetic energy goes to the limb and the air), body-on-body strikes, and dropped lifts (hands.py _pe_J). Every spend_J needs a matching release when the mechanical energy becomes heat.
3. **E46:** reach by a clear-of-solid line in mech_affords and _work_bar, excluding the part's own cells. The MVP-1 room gets a stout door and a bar outside that survive a bare human kick of about 150 J. This is room data, not a gate: open and kick_in stay on the menu, and a real break-out is LEFT.
4. **E49:** confirm e against b_hit first. Then add an acute felt pain, or soreness, feeding safety. It rises with absorbed blow energy, even below bruising. It is separate from tissue damage (hurt and burn stay until a healing law). It decays by an exact closed-form exponential (zero joules booked, exact across folds; hours to days, (u)), and is written into Addendum 3 before the run.
5. **N29:** after the existing retry and give-up window, give up and re-decide, for EVERY limb-refusal loop, not only the hands.
6. **The felt levels.**
   - The rules arm is deficit-only at thirst 0.2 and hunger 0.3, declared an isolated eater and drinker, after the independent 1 MJ carbohydrate and fat check (65 +- 15 and 126 +- 21 min).
   - NO hydrated thirst floor for learners before MVP-1: B3U was trained with hydrated thirst at 0, and an offset only in the room would confound the transfer verdict. Revisit after MVP-1.
7. **Throughput:** 2 parallel seeds. Then the 900-tick tail after each act (the 204-tick eye sweep and the 600-tick probe) is the next exact lever, once N29 lands. The reviewer projects 12-18 wall-hours at 2 parallel.
8. **E45 (a)** is accepted (+479 J of 83 kJ, 0.011 K, books identical).

**Next (reply 19 section 3):**
1. Close N29, E47, E46, E49 and E48.
2. Run the 1 MJ check, then finalise a dated Addendum 3: rules at 0.2 and 0.3, an isolated eater and drinker, 2 parallel seeds, the felt-pain mapping, the stout barred door.
3. Cut the post-act tail if still needed, then time one full room-day on seed 10.
4. Run the audited seed-10 smoke check (per-writer E audit on, closure under 1e-6 J including work_out).
5. Run MVP-1: 10 seeds x 3 arms x 6 room-days, 2 parallel.
6. After MVP-1: the dynamic E and gas check, the magic ports, M1.

**Owner decisions, 2026-12-12 (after the w19 round).**
1. **The 1 MJ miss (option a): launch, and state the miss in Addendum 3.**
   - The miss: hunger returns to 0.3 at 264 min after both 1 MJ drinks, against Melanson's 65 +- 15 min (sugar) and 126 +- 21 min (fat).
   - Why it misses: E42's meal clock is calorie-only, with no glucose and insulin rebound.
   - Why launching is acceptable: the MVP-1 room has bread only, meal-sized loads match the Callahan fit, and all arms share the same digestion.
   - A glucose and insulin model comes after MVP-1, from the library's Dalla Man meal model.
2. **E50 (the fold's mean air after one turn is 0.47 K colder than real ticks): a conditional rule on a 4-turn side-by-side measurement.** It prints, per turn, the air offset, the wall-temperature offset and the bodies' water-loss difference.
   - A roughly flat offset, with room and wall heat tracking within about 0.35 percent, is a partition offset. It is accepted, and its daily sweat and water effect is stated in Addendum 3.
   - An offset that grows turn over turn is a cumulative wattage mismatch. The two body laws are then reconciled before MVP-1.
3. **E50, decided by the owner 2026-12-12: option (A), fix the physics.** The 4-turn measurement (w20/heat) fell on the reconcile branch:
   - The air offset was -0.47, -0.01, -0.30 and -0.42 K, unsettled; a crude extrapolation gives about -0.8 K.
   - The fold's walls gained 12-19 kJ less per turn, -29.6 kJ over 4 turns: a lasting 8-10 W per body.
   - The root, CONFIRMED in shutroom.room_of: the engine sends body radiation to the room's surfaces (the star) only when the room is air-tight. Our room has a gap under the door, so both paths radiate the bodies to a fixed 20 C outside world at view 1.0 (RAD_VIEW, a placeholder "until C6 measures R1"). About 330 W leave the room at once instead of landing on the walls.
   - The decision: radiation goes to the surfaces each body sees (the engine's ray machinery), whatever the air-tightness. Only the share that sees through an opening leaves. The fold uses the same rule, and the twin is re-verified to 1 percent of the turn's heat flow and 0.05 K of air.
   - This changes the reference physics, so the golden cases with bodies in unsealed rooms will move and are to be declared. A fold-only patch was rejected because it would keep the room cold for the wrong reason.


## 26. Reviewer reply 20: audit of packet 11, a pre-launch scope cap, answers (2026-12-12)

Source: references/mark_1_reply_20.md, answering docs/review-context-11.md (5334a69), with 18457be and ab1d180 audited. w19 and w20 are verified clean, and the rules arm is ready.

**The scope cap, adopted.**
- **Before launch:**
  - N30 (learners rest);
  - E51's core (swept flight, the 19 stone cells, the -482.6 J busy-arm leak);
  - E50's routing;
  - the w21 speed cuts.
- **Not before launch:**
  - the 0.05 K air budget, once total energy and wall heat close within 1 percent;
  - a B3U childhood re-run;
  - the rescue fact, once its sign is checked;
  - a glucose and insulin model.

**Answers, adopted as decisions.**
1. **N30: (a) and (b) together, stated in Addendum 3 before the run. No childhood re-run.**
   - **(a) Effort at a real scale.** REST_PER_METS (mindlink.py line 199, CONFIRMED: 0.02 / ((FLEE_MET - 1) x 576 s), about 4.6e-6 per MET-second) makes a 2-second kick move rest by about 5e-5, invisible under the softmax. The reviewer's reading of the perceived-exertion data is that 10 minutes of hard work at 8 MET moves rest by about 0.4-0.5, so the scale is about 20-25 times stronger. Library card 2026-12-11 S5.1 gives RPE rising about 0.15-0.35 units a minute at constant power, with people stopping near the ceiling. The scale is (u) and is written before any run.
   - **(b) An innate least-effort rest default:** general, applied the same in every arm, stated as innate and carried over.
   - **The check:** a seed-10 smoke check that the learners now rest and fold when sated, and still drink at thirst and eat at hunger.
   - MAIN-SESSION NUANCE: (b) must not be a per-verb bias. The general form is each option's own expected physical effort (the engine's act energy) as a prior cost, with continued stillness costing about nothing.
2. **E50:**
   - The ray routing is agreed.
   - Cache each body's view factors keyed on its pose cells and the matter epoch, so a still body costs about nothing extra.
   - **The gate:** total room energy change and wall heat each within 1 percent of the turn's heat flow. The mean air offset is reported, and up to about 0.3 K steady is accepted.
   - (Passed to the running rad lane.)
3. **E51:**
   - Swept collision as physics for every flight.
   - Sweep the body's full footprint, not one centre ray.
   - A mid-flight impact's kinetic energy goes through the paid blow path, closing E and work_out to 1e-6 J.
   - (Passed to the running bugs lane.)
4. **The rescue fact.** The likely cause is sign cancellation: the old _shove destroyed the displaced air's heat, which hid part of a pre-existing positive drift. Check the signed drift before and after ab1d180. If the swap only unmasked it, with no new leak, declare and re-record the fact. (The reviewer's "+0.02 percent" is the absolute change, 0.000205 of the total energy; the relative change of the fact is +14 percent.)
5. **The 1 MJ miss.** The glucose and insulin rebound is deferred until non-bread foods enter a validation milestone. Not before MVP-1 or M1.
6. **Throughput.** After N30 and the w21 cuts, time one full 6-day seed (all three arms) with its peak RSS. If turns are mostly folded (1-3 s) and memory stays under 70 percent, go to 3 parallel seeds, or 4 if memory bandwidth allows.

**Path to launch:**
1. Finish w21: E50, E51 and the speed cuts.
2. N30 (a) and (b), then a final, dated Addendum 3.
3. The audited seed-10 smoke check: the learners rest, no door leaps, closure under 1e-6 J, and one-seed timing.
4. MVP-1.
5. Then the M1 magic lane, with references/mark_1_magic_v154_proposal.md.


## 27. Reviewer reply 21: audit of packet 12, a STOP-SHIP on N30's effort scale, answers (2026-12-13)

Source: references/mark_1_reply_21.md, answering docs/review-context-12.md (579a965), with b30bc54 and the uncommitted w22 tree audited.
- w21 is accepted.
- The w22 slownet fix (cluster activity over the open surface, core and skin nodes, GAS_LAYERS = 6) is accepted, launching with the air offset stated.

**STOP-SHIP (CONFIRMED in the code).** The w22 mind lane's innate least-effort default sets EFFORT_SCORE_PER_KJ = 10.0 (lab/mindL/seam_adapter.py line 78).
- **The paralysis.** In the real room every body starts 1.5-2.4 m from the jug and the bread, so drinking and eating need a walk_to first (106-230 J). At 10 per kJ that walk costs -1.06 to -2.30 against a drive advantage over waiting of only +0.03 to +0.06 at need 1.0. The reviewer measured it with the real B3U blobs:
  - p(walk_to water or bread) is 1e-4 or less at thirst or hunger 1.0;
  - p(shout_fire) is 0.04-0.08.
- **Why our test missed it.** The lane calibrated on a menu with the jug already in reach (a 33 J mouthful), never on the walk. Our own smoke showed the symptom: A and B never ate at hunger 0.54-0.59, and nobody drank.
- The gate run was stopped at once (the w22 workflow and its orphaned suite run).

**Decisions:**
1. **N30, the effort form.** Replace the linear wall with a general, physically grounded form: concave effort, -c x log1p(effort_J / J0), and/or effort attenuated by drive, effort / (1 + k x D(need)). Calibrate it on the REAL room menus, including walk_to water and bread at 106-230 J, never on an in-reach menu.
   - Keep it mild enough that fresh learners still explore.
   - A real-room gate test: at thirst 0.8 and hunger 0.8 every carried body has a healthy, non-vanishing p(walk_to water or bread).
   - A seed-10 smoke long enough for the needs to pass 0.4-0.6, showing A, B and C walk, drink and eat.
   - Addendum 3 (2026-12-13) was written with the wrong scale. It stays as written (never edited), and a dated Addendum 4 supersedes its effort section before any judged run.
2. **The fold's chatter at need crossings.** In the smoke's turns 41-46 a learner choosing only wait still dropped out of the fold for 482-12,000 fine ticks (21-495 s). watch_levels wakes at the rules arm's levels (0.2 and 0.3), and the learner then waits. Find why the fold will not resume past the crossing. This is worth more than the act tail.
3. **The audited closure of -3.4e-6 to -4.3e-6 J over 6 turns:** confirm it is float64 accumulation (about 6e-7 J a turn, inside a per-turn 1e-6 J gate) and not an unbooked term.
4. **Q1:** launch with E50's 5-8 percent room and wall remainder stated. The compact-law contact and a_z reconciliation comes after MVP-1.
5. **Q2:** the twin-level shortcut for the tail after an act is acceptable if quick (half a day or less), twin-verified and declared.
6. **Q3:** decide the run size after N30 is fixed and one full day of seed 10 is re-timed. If 3 parallel seeds would still take more than about 3 days, trim to 8 seeds or 5 room-days, declared in the addendum before any judged seed.
7. **Q4:** unclimbed falls (E17) after MVP-1.
8. **Q5:** GAS_LAYERS = 6 is accepted.
9. **After MVP-1, new subsystems (M1-M5, Mind v2, WorldMJ)** follow the forward-only rules in the owner's docs/rust-port-and-refactor-notes.md section 3:
   - composition, not a 30th mixin on World (for example w.magic);
   - functions under about 80-100 lines;
   - explicit state ownership with write epochs;
   - the Python tests as the cross-language oracle.


## 28. Reviewer reply 22: answers to packet 13's N30 questions (2026-12-14)

Source: references/mark_1_reply_22.md, answering docs/review-context-13.md (e169e4f), with the uncommitted w22 tree inspected.

**The finding (CONFIRMED in the code).** The walk was weak because the seam adapter left out B3U's own destination term. In the inn, B3U did not reach water or food through the one-step world model. It used drives2's destination term:
- b_dest = 1.0 with the f1 marginal relief, dest_credit(walk) = max(0, gamma^dur x relief_at(dest) - relief_here) (lab/mindL/mind.py lines 96-109 and 586, relief_at at line 423).
- seam_adapter's slice 4 omitted the destination term (its header says so), because the link did not yet pass a destination's contents.
- The fix lane's typed targets now attach goal_drink and goal_food to store walks (mindlink.py line 680).
- The global drive easing 1 / (1 + K D) with K = 160 cuts every option's effort about 40 times at D = 0.24 (a strike from -2.7 to -0.068). That is the brawl.

**Answers, adopted as decisions.**
1. **Question 1: (d) first, then (b); not (a) and not (c).**
   - **(d):** re-measure the real-room decision table with the typed targets.
   - **The gate to stop at (d):** with K reduced or removed, at thirst 0.8 or hunger 0.8:
     - p(walk to the needed store) is at least 0.25;
     - p(strike) + p(kick_in) + p(shout_fire) is under 0.05;
     - sated p(wait) is above 0.97;
     - fresh walk exploration is above 0.05.
   - **If (d) misses, (b):** restore B3U's b_dest and f1 destination relief on the existing inn-trained world model (no new childhood). Any move option whose typed destination advertises an affordance is credited with the learner's own predicted marginal relief there. The walk to the jug then inherits about +0.30 to +0.60 when thirsty, while strike, kick and shout inherit 0. K drops to 0 or near it.
   - **Why not (a):** one-step predicted relief has the same bottleneck and fails fresh learners.
   - **Why not (c):** brawl turns break the wall-time budget and inject violence into the arms.
2. **Question 2:** check A after question 1. Only if it still dawdles, add a body-side waiting grain scaled by need, the same in every arm: the full 300 s while max need is under 0.2, then a smooth fall to 60 s by 0.6 and above. Never shorten the grain while needy brawling is unfixed.
3. **Question 3:** the thirst forecast is a bug, never a tolerance; "stops early, never late" is non-negotiable.
   - The fix: persist the water the heat law takes (sweat, diffusion, breath) per second from both the tick and skip paths, so watch_horizon reads it.
   - A regression test: a body at thirst 0.195 right after a bh_skip fold, with the forecast stopping strictly before 0.20.
4. **Hygiene:** lab/mindL/test_mvp1_effort.py hard-codes the home path. Use os.path.expanduser or an environment variable.
5. **Go:**
   1. Finish the three fixes and the test path.
   2. Run the (d) gate, then (b) if needed.
   3. A smoke where A, B and C walk, drink and eat with no brawl storms (the grain only if A still dawdles).
   4. Commit w22.
   5. The timing day.
   6. MVP-1, with Addendum 4's final constants in a dated addendum.


## 29. Reviewer reply 23: packet 14 answered; the N30 form and MVP-1's verdict fixed (2026-12-14)

Source: references/mark_1_reply_23.md, answering docs/review-context-14.md (114c68e), with b6ba4f3 audited clean.

**Decisions:**
1. **The effort form: option (i) with (iv)'s framing,** at K_r = 100 and K_e = 0:

   effort_i = -C ln(1 + J_i / J0) / (1 + K_r R_i)

   - **Why this point.** On the real menus:
     - thirsty walks are 0.834, 0.714 and 0.960;
     - needy brawling falls to 0.000-0.004 (the floor is 0.05);
     - sated wait stays at 0.995-0.998.
   - **Why not 300:** at 300, A's hungry brawl rises twenty times (0.004 to 0.085) on noise in the world model's hunger residuals.
   - **A's slow hunger walk** (0.002) is stated up front as a finding about the carried weights. Hunger is a reading in PASS_RULE_MVP1, and online learning stays on.
2. **A guard, CONFIRMED in the code.** The destination term is clamped at 0 or above (seam_adapter.py line 262), but the world term b_wm x D.drop(...) (line 257) can be negative, so 1 + K_r R could reach 0 or flip sign. So:
   - clamp R = max(0, R);
   - state in the dated addendum that R = world + dest (b_wm-scaled, as in the probe);
   - add a unit test with R = -0.01 and -0.05 giving a finite effort equal to the un-eased -C ln(1 + J/J0).
3. **T-GAIN is demoted to NOT TESTED (READING ONLY).**
   - **The reason.** With K_e = 0 and empty weights, a fresh learner's walk scores -1.89 against wait's 0 at tau 0.11, so p(walk) is about 3.5e-8. Comparing carried against fresh would then be a trivial test. With K_e above 0, drive easing makes it brawl as fast as it walks.
   - **The verdict gates:** T-DEAD and T-WASTE (water and food), carried against rules.
   - **The fresh arm is a reading:** on every seed if the timing day shows it is cheap, otherwise on a small fixed subset named in the addendum (for example 3 seeds).
   - Fresh-versus-carried transfer and intrinsic exploration move to Mind v2.
4. **The order:**
   1. the form (K_r 100, K_e 0, the clamp, the negative-R test, the real-room gate tests updated);
   2. the full timing day on seed 10;
   3. one dated addendum before any judged seed, locking:
      - the formula and the R definition;
      - the stated limits (A's weak carried hunger relief; fresh paralysed at R = 0);
      - the T-GAIN reading-only framing;
      - the run size (seeds, days, parallel workers, the fresh seed list) from the timing day;
   4. the launch.

## 30. Owner decision: MVP-1 closed, not judged (2026-12-18)

After the w23b round (6b32f65: a decision that leaves no goal ends the emergency) and the seed-10 timing days, the owner closed MVP-1 without the judged run.

**The decision:**
- The pre-registered judged run is not launched, and no further addendum is written. T-DEAD and T-WASTE are NOT TESTED for the one-step B3U mind. T-GAIN was already reading only (section 29).
- **Why.** The owner is building Mind v2 on the side, and the one-step B3U mind will be replaced whatever its verdict. The judged run would cost about 4.4 days of laptop time at 3 parallel for 10 seeds × 6 days (about 2 days for 5 seeds) to grade a mind that will not be used. That is a poor trade.
- **What stands:**
  - all engine work: E42-E51, the fold, the heat net and the emergency fix;
  - the room, the runner and the rules arm, as the test bench Mind v2 will be judged on.
- **What is shelved:** the B3U-only work (N30's effort form, the seam adapter's tuning). It stays in the code. Per reply 21's process upgrade 3, B3U is no longer patched, starting now rather than after a launch.
- **What Mind v2 inherits:** the T-DEAD and T-WASTE design, the runner and the addenda's lessons. Its own pass rule is written when it reaches the room, and the rules baseline is measured then, on the engine of that day.

**The reading: seed 10, one room-day per arm, not judged** (WORK w23b/timing/report.md; the rules day is after 6b32f65, the carried and fresh days before it):

| | carried | fresh | rules |
|---|---|---|---|
| wall | 1.20 h | 0.39 h | 3.69 h |
| intake events (mouthfuls) | A eats 8; B eats 5; C eats 10, drinks 48 | none | A eats 7, drinks 4; B eats 6, drinks 3; C eats 9, drinks 6 |
| turns with hunger 0.3 or above (A / B / C, of 288) | 192 / 187 / 98 | 213 / 214 / 288 | 9 / 6 / 5 |
| turns with thirst 0.2 or above (A / B / C) | 2 / 12 / 109 | 0 / 0 / 230 | 20 / 2 / 13 |
| non-wait picks | walks 10, eats 23, drinks 48; no brawl | none | not recorded (the probe misses the rules chooser) |
| faints, deaths, exits | none | none | none |

- **What the reading says.** On this one seed and day, the rules kept all three bodies fed and watered. The carried learners ate, but late and too little: A and B were hungry for about two thirds of the day. C drank 48 times and was still thirsty for 109 turns.
- **What it does not say.** One seed and one day prove nothing, and no body came near death.

**The closure check** (owner's step 2; data only, no new run). Over the three days, 39 of 864 turns exceed Addendum 4's per-turn bound (1e-6 J + 1e-8 J × fine ticks), by up to 2.1 times. Per-turn closure was taken two ways, from numpy sums and from math.fsum of the big arrays, and the two agree to the last digit. So the summation order is not the cause.
1. **The overshoots are rounding.**
   - 33 of the 39 are fold turns with 3-33 fine ticks, where the bound is about its 1e-6 J floor.
   - That floor is about four ulps of the books' largest terms (about 1.8e9 J; ulp 2.4e-7 J), and a fold turn does arithmetic on those terms that the bound does not credit.
   - On quiet turns the excursions average out: the summed quiet-turn closure is -2.1e-6 J (carried) and -7.4e-6 J (fresh) over a day.
2. **There is also a small systematic term per fine tick:**
   - carried +8.2e-10 J a tick (t +3.8);
   - rules -1.56e-9 J a tick (t -6.3);
   - fresh -3.8e-10 J a tick (t -1.4, not significant).

   It is 6-12 times under the bound's per-tick allowance, so it caused none of the overshoots. Random rounding would average to zero, though, and this does not, and its sign differs by arm. Over the rules day it sums to -3.4e-4 J, 97 percent of it on busy turns: about 2e-13 of the books, so no physics leak of any size that matters.
   - **The likely cause, not proven:** biased rounding where a flux moves joules between cells of very different size, so the rounding does not cancel when heat flows mostly one way.
   - **How to place it:** a per-writer audit over a busy window. The diag checkpoint w23b/diag/ck160.pkl (the rules day at turn 160, saved on the tree before the fix) is a starting point near rules turn 162 (12,000 fine ticks, -3.0e-5 J).

   Build map E53.
3. **For any future judged run,** the bound's floor needs an ulp-scaled constant, with the per-tick part kept. About 5e-6 J a turn is twice the largest quiet-turn excursion seen (2.5e-6 J on turns of 50 fine ticks or fewer).

**The next engine items, for Mind v2's room runs:**
- **The partial fold refusal (E52).** Quiet turns step 500-2,000 ticks with no body moving. It is most of the rules arm's cost.
- **The rules-picks hook (N27).**
- **The closure term (E53).**

## 31. Reviewer reply 24: packet 15 answered; a refactor checkpoint before Mind v2 and M1 (2026-12-18)

Source: references/mark_1_reply_24.md, answering docs/review-context-15.md (e342020). The function sizes it quotes were checked against the tree and match to within a line. src/voxel has 61 functions over 100 lines.

**Decisions:**
1. **The bench.**
   - Start E52 part 2 and the rules-chooser hook now; the target is a rules room-day of about 0.9 h, from 3.69 h.
   - mvp1_room becomes **Bench 1**: survival, effort and time in need, against the rules. It does not test what defines Mind v2 (multi-step chaining, habit transfer to an unseen vessel, occlusion, proposals). A light **Bench 2** follows once Mind v2 lands: two rooms, a closed door and an unseen vessel.
   - While in mvp1_run.py: replace its hard-coded cache paths, and once the rules picks are recorded, check why carried C drank 48 mouthfuls yet stayed thirsty on 109 of 288 turns.
2. **E53 does not block Mind v2.** Mind v2's pass rule takes the ulp-scaled floor (about 5e-6 J a turn) plus 1e-8 J per fine tick. E53 stays as low-priority hygiene, revisited only if a new writer pushes the drift above 1e-8 J a tick.
3. **Mind v2's pass rule:**
   - **T-NEED** joins T-DEAD and T-WASTE: paired (mind minus rules) turns with hunger at 0.3 or above or thirst at 0.2 or above.
   - **T-GAIN** (carried against fresh) is restored, because Mind v2 explores and plans.
   - **Run shape:** 2-3 room-days across 8-10 seeds, plus a 2-seed 6-day endurance check.
4. **A refactor checkpoint, strictly behaviour-preserving and bounded.** T0, T1, T2, facts 49 of 49 and stepcheck ALL SAME hold on every commit. The order:
   1. a composition seam, so no subsystem becomes mixin 30;
   2. decompose the largest functions in the files E52, Mind v2 and M1 touch;
   3. path hygiene.

**The refactor plan.** The owner chose Sonnet workflow lanes for the edits. The main session reviews every diff, and one sceptic checks each round.
- **Round R1, now, beside E52 part 2.** One lane per file, each file owned by one lane.

  | lane | file | functions (lines) |
  |---|---|---|
  | R1a | heat.py | _burn_cells (382), _law_conduct (211); Python orchestration only, the numba kernels untouched |
  | R1b | motion.py | _stride (195), _law_footing (213) |
  | R1c | bodies.py | _land_body (458), only where cleanly separable |
  | R1d | the 26 live Python scripts and tests under lab/mindL, tests and tools/w13_* | path hygiene |

  - R1d leaves the records (lab/results, tools/protos, golden_facts.json and the pass-rule texts) as written.
  - The E52 lane owns mvp1_run.py (the hook and its paths) and the fold's files.
- **Round R2, after E52 part 2 is committed and snapshotted as the new base:** will.py (_menu 401, _law_will 349, _carry_out 220) and bodyheat.py (bh_second 257). They wait because E52 may touch them.
- **Round R3, the composition seam, built with M1's first commit, not before:**
  - **The port:** one attachment port on World (w.magic, w.mind) with a small protocol:
    - a step at a named place in the law order;
    - its own state;
    - its own books term reported to the closure;
    - its own snapshot keys.
  - **Its first clients** are M1's magic ledger and Mind v2's policy.
  - **Read-only state views** (grid, thermal, fluid, body) are added one at a time, when a port client needs them, never in bulk.
  - The reviewer sees this shape in the next packet before it is built.
- **Every refactor commit's gate:**
  - stepcheck ALL SAME against the base, with no declared case;
  - the file's tests, plus the source-scanning tests (matter-change lint, the w21 tripwire, brick reports);
  - facts 49 of 49 in the sandbox;
  - no per-law slowdown above about 2 percent;
  - a list of the old function's branches that the goldens and tests never reach, each re-read by hand.

  The full suite runs once per round.
- **Non-goals:**
  - no mixin merging and no MRO changes;
  - no renaming of law names or anything _E_WRITERS, the goldens or the snapshots read;
  - no numba kernel edits;
  - no change to the order of float arithmetic (bit-identical, not merely close);
  - no new features;
  - the other 52 long functions wait until a lane touches their file (the forward-only rule);
  - no Rust port.
- **Footprint:** R1 rewrites about 1,460 lines of function bodies as named helpers across three files; R2 about 1,230 lines across two.

## 32. Round w24: E52 part 2, the rules hook, refactor R1 (2026-12-19)

Six Sonnet agents worked file-disjoint lanes in the live tree: e52, heat, motion, bodies, paths, plus one sceptic. The sceptic passed every lane and the whole-tree stepcheck against base43 (only flee and fire_alarm differ, both declared; facts 49 of 49). The main session read the refactor diffs. Reports: WORK w24/<lane>/report.md and w24/sceptic.json. Build map rows E52, E54 and E55, and the E42 open items.

1. **E52 part 2: the cause was skin faces.**
   - **The cause.** A gas at 38 C or more beside a body started a skin face. A body with a settling face has no twin, so quiet turns probed and stepped.
   - **The fixes:**
     - Faces now start at the burn law's own 44 C, below which a face reads nothing.
     - A held proof now jumps a short hop of 300-1,199 ticks.
   - **Exactness:** both are declared, not bit-identical; the twins are within budget.
   - **The result:** rules turns 94-133 went from 56.5 s to 32.0 s a turn, so a day projects to about 2.25 h, against the reviewer's 0.9 h.
2. **E54, a physics-accuracy fault behind the rest: the fold under-cools a warm room.**
   - From a 30 C room, ticks shed 102.7 kJ in a turn; the fold sheds 2.1 kJ. At 21 C they agree.
   - So in a folded day the seed-10 room climbed to 38-47 C, which feeds sweat and thirst in every arm. The MVP-1 reading's later hours are suspect for that reason.
   - The likely terms are slownet's TWIN_CONVECTION and TWIN_FILM, both (u) and fitted near ambient.
3. **The rules-chooser hook.** RulesLog in mvp1_run.py records the rules arm's picks in the same log as the mind arms. On 10 turns with the hook on and off, the world is bit-identical (tick, digest, E hash, bodies).
4. **Carried C's 48 drinks.**
   - 106 of its 109 thirsty turns were before its first drink: the mind did not walk to the jug.
   - After a cup, the oral credit fades as designed. One cup is a quarter of a 1 L deficit.
   - 44 cups came at thirst 0.0. A water cup counts as food in the mouth for hunger, so hunger fell and C kept drinking until the 12 L jug was empty, leaving A and B none. This is for the owner to judge (build map, E42 open items).
5. **Refactor R1 is done:**

   | function | lines before | lines after |
   |---|---|---|
   | _law_conduct | 211 | 71 |
   | _burn_cells | 382 | 97 |
   | _stride | 195 | 59 |
   | _law_footing | 213 | 43 |
   | _land_body | 458 | 63 |

   - Every file is ALL SAME with no declared case, and facts hold 49 of 49.
   - The slowdown is at most 0.6 percent.
   - 551 of the 588 old statements carried over word for word. The rest were traced by hand.
   - 29 cache paths in 26 files are portable.
6. **One test was corrected.** test_e41's boundary property now holds a jump made after the decision to the next wait's boundary, rather than skipping it.
