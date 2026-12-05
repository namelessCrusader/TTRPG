# MVP-1 room spec: the one-room household, as data

Written 2026-12-05 (slice 1 on paper, with the slice 0 reading). Companion to `docs/mvp1-plan.md` and `lab/mindL/PASS_RULE_MVP1.txt`. This is a paper spec. Nothing here was built or run, and nothing under `src/voxel` was touched (the engine lane is editing it). Every sentence about the engine is from reading the files named; each needs checking on the committed engine (section 7).

## 1. Slice 0 result: the illness check

Question: which existing law lays a body up so that it needs another body's care, in a closed room, without a new law?

What the engine has that puts a body down:

| State | Where | Lays up? | Cared for by a drink? |
|---|---|---|---|
| Blood loss (a wound) | `physiology._law_life` faints at the blood fraction set by `vasculature.faint_loss_frac` (36 percent lost faints, 50 percent kills); wounds from `physiology._blow`, vessels from `bleeding.make_cuts` / `step_wound_cuts` | Yes: `p["awake"]` false, comes round when `_delivered_o2` recovers | No. Care is first aid: the catalog's voxel rows `press_wound`, `bind_wound`, `tourniquet_limb` (`src/mind/data/verbs.yaml`, `firstaid.py`, `aidlaw.py`) |
| Cold core | `bodyheat.py` writes `h["fit"]` from `COLD_BAND` (35 C: 1.0, 32: 0.8, 30: 0.3, 24: 0); `_law_life` scales the brain's oxygen by it, faints "the cold", wakes on warming, kills at 0 | Yes, slowly (hours of cold). Needs a body heat record (`BodyWorld`) and a cold room (`set_climate` / `outside_world.py`, or a cold start lattice) | No. Care is warmth |
| A head blow | `injury.head_blow` sets `ko_until` | Yes, minutes | No |
| Pain or fear faint | `injury.vagal_step`, per-person `vagal_threshold` | Yes, short | No |
| Broken leg | `bonestate.gait`, `leg_ratio`: limp, hop, crawl (both legs under 0.3) | Partly: a body that crawls is slow, not down | A drink could be brought, but no law makes a crawl hold for days (healing: bones heal by the callus law; wounds do not heal yet, `docs/healing-design.md`) |
| Burns | `skinburn.py`, burn shock in `injury.shock_loss` | Yes, and permanent (the burn integral only climbs) | No |
| Dehydration, hunger | `digestion.py` (`thirst`, `hunger` signals), `bodyheat.py` (sweat falls with the deficit) | No. `_law_life` does not read them: nothing in the engine faints or kills a body from thirst or hunger (read: `physiology._law_life`, the `fit` bands, `body_heat_death`) | |
| Infection | none (build map E22 is after E21) | | |

Verdict:

1. A laid-up state exists (blood loss, cold, a knock-out). Two of them give a body that cannot walk to the water: a wound that made it faint, and a deep cold. No existing law connects a laid-up body to a need for a drink. The thirst law of the engine has no consequence (no faint, no death), so a down body gains nothing from a drink that a mind could measure.
2. On the voxel backend there are no rows for the care the plan names: `give`, `eat`, `drink`, `drink_from`, `help_up`, `bandage` all have `voxel: null` in the catalog, and the drives `thirst` and `hunger` are `voxel: null`. The felt states `SelfState` offers (`mindlink.self_state`) are hurt, short of breath, bleeding, pressed, bound, tourniqueted, afraid, and no thirst or hunger. `World.eat` and `World.drink` exist as engine calls (`bodyheat.py`) but no hand or mouth act reaches them.
3. So the care test as written (a drink or a portion brought to a laid-up body) is NOT TESTED in the room, and slice 0 does not offer an existing law that makes it testable. The plan's own fallback holds: the illness is dropped from MVP-1, the room keeps two needs (water and food), and T-CARE reads NOT TESTED, said plainly.
4. What could be tested later with no new law, said as an option for the owner, not built: a different care, first aid, for a body that bleeds (the three first-aid rows exist and the wound law is real). It needs a source of the wound in a one-room household (a fall on a stair or a blow), which is a hazard, not an illness, and a score for first aid in the learner that the inn did not have (the inn's "care" was drinks and portions). It is a different test and is not part of MVP-1.
5. Cold is a poor stand-in: it hits all three bodies alike, takes hours of a cold lattice, needs the climate seam, and its care (warmth, clothing) has no voxel row either.

The owner's question in the plan (section 3) therefore has an answer: no existing law gives it; the illness is dropped; T-CARE NOT TESTED.

## 2. The room

Built only from existing laws. Class `BodyWorld` (`bodyworld.py`: bodies are heat engines with stores; `body_heat` capability on). Voxel size 5 cm (the size the body scenes use, `tests/test_c6_bodyworld.py::_room`).

- Size: a floor of 4.0 m by 4.0 m (80 by 80 cells) and 2.5 m high (50 cells): 320,000 cells, inside the 1,200 MB cap by the scale tests' figures (to be measured in slice 1, plan slice 0 item).
- Floor: stone, one cell thick. Walls: stone, 3 cells (15 cm), the shell used by `scenes_cold._hut`. Roof: stone or wood slab. No window.
- One door: a wood door in the wall (a mechanism record, `mechlaw`), shut and unbarred. A body can open it (the link offers `open`) and can leave; a body that leaves is counted LEFT, reported beside LOST and not hidden (plan: "one closed room with one door out"). Whether leaving is by walk or by flight is read from the link at the commit (section 7, R6).
- Air: the room's own air, the start temperature 20 C, no climate (no outside), so no cold and no wind. The heat law holds the body near 37 C against 20 C air in light clothing (the sheet's garment).
- Light, sound, fire: none placed. No fire, no hearth, no fuel. Nothing hand-placed beyond the room, the door, the water, the food and the bodies.

## 3. The water source

One. A jug or a barrel of drinking water, the plan's "finite store". Option W1 (the preferred one): a vessel record (`vessel.new_vessel`, `vessel.make_layer`, species water, 20 C), whose matter the record owns, with `vessel.take_top` as the act that takes a portion out. The stock is 12 litres (u: three bodies need about 2 to 3 litres a day each in a room at 20 C; 4 days is about 30 litres, so 12 litres makes scarcity real from day 2 and a body cannot take all of it without another going short; the exact volume is set in slice 1 by the thirst test of section 6 and then fixed before the pass rule's run, not tuned after). Option W2: water voxels in a stone basin (`World.pour`, `fluids.py`), which has gravity, spill and sorption, and makes a drink a matter removal from the lattice. W2 is more physical and costlier; W1 is cheaper and the books count the record's matter (`owned()`, ledger term `records_owned`).

The drink itself is `World.drink(p, ml)` (`bodyheat.py`), which makes the water an ingested food record, its chemical energy entering the books as the named injection `food`. The contract in the docstring: "the food thing leaves the world through its own ledger", that is, the caller takes the matter out of the room first. The pair (`vessel.take_top`, then `World.drink`) is one act in the interface and no existing law joins them as one physical law. That is a real gap (see section 7, R3). Where the water sits: against the north wall, 3 m from the door; the bodies start spread, 2 to 3 m from it.

## 4. The food

One store, finite: a sack or basket of bread (`digestion.FOOD_ROWS["bread"]`, 49 percent carbohydrate, 9 protein, 3 fat, 3 fibre, 36 water per 100 g; cook 1.0), as a lot (`lots.py`, a sack of items as one record) or as individual things (one loaf, about 500 g, is about 1,100 kcal). Stock: 8 loaves, about 4 kg and 9,000 kcal (u: three adults at about 2,000 kcal a day would use it in 1.5 days if they ate only this; with the body's own fat store the bodies do not starve in 4 days, so food is scarce enough for waste to show, not for deaths; this is said, not hidden). A body takes a portion by hand (`take`, the `took` event) and eats it (`World.eat`, the same call as the drink). Same gap as water: the pair (take from the store, eat) is an interface act. Placed on the east side, 3 m from the water, so the two needs are different walks.

## 5. The bodies

Three. Sheets from `bodysheet.get_sheet(name, **override)`: the dials are the sheet (mass, height, fat fraction, age, sex), strength, skills; the stores come from `digestion.new_stores(mass_kg, fat_frac, sex, full)`. No trait flag: the bodies differ by their dials and state only.

| Body | Sheet | State at the start |
|---|---|---|
| A | adult, mass and fat at the stock sheet | fed, hydrated (`full` 1.0) |
| B | adult, other sex, a different mass | fed, hydrated |
| C (low reserve) | adult, low body mass and low fat fraction (for example 50 kg, fat 0.10) | glycogen low (`full` 0.4, u), water deficit near 1 percent (u, a body that had a short day), the one low-reserve body, for the same reason Sir Ada was the lone casualty of both minds in the inn |

The low reserve is a start STATE and a DIAL, not a flag. The mind it carries is the same mind. The 2-body variant (A and C) is the cheaper one. Names are data. They know the room (`knows_world=True`, the usual case of people in a place they live).

Each carries a mind at a different level: the rules chooser, or the B3U mind through the seam. The mind is not placed here.

## 6. What the room must show (slice 1's tests, the "what must be true" list)

Tests the plan names for slice 1, in the room's terms:

1. Needs fall and rise by the laws: with the rules chooser doing nothing (waiting), `thirst` and `hunger` rise by `digestion.thirst/hunger` as the heat law loses water (`bodyheat.py`, line near `st["water_ml"] -= sweat_made + diffuse_g + ins_g`) and burns stores; after a drink of 500 ml `deficit_pct` falls by its share. Read: `DG.signals`.
2. A body left alone with no water: its deficit grows and the thirst signal reaches 1.0 at about 2.5 percent (`digestion.thirst`). What it then does is what the engine does today: nothing, no faint, no death, from thirst (section 1, row "Dehydration"). The test says so and PASS_RULE_MVP1.txt's LOST therefore counts a critical thirst of 5.0 percent as a loss. "A body left alone dies of thirst in the expected time" in the plan's slice 1 is NOT TESTABLE until the engine has a law that kills or faints a body from dehydration. It is reported to the owner as a gap in the engine (the thirst law has a signal and no consequence), not filled here.
3. Conservation: the books close (`bh_terms`: pool, stores, pending, injected) with a drink and a meal taken from the finite stores; the sum of the water in the jug and the bodies' `water_ml` and the matter on the floor is the same before and after. Check the new pair-act by its own audit as the engine's writers do.
4. Nothing hand-placed beyond the room, the door, the water, the food and the bodies.
5. The stocks (12 L water, 8 loaves) are chosen so that the rules chooser alone neither runs out in the first day nor leaves everything unused at 4 days; chosen once on one seed, written, fixed. This one is a calibration, not a bar.

## 7. What must be checked once the engine commits land

Each is a yes or no on the committed engine, written into the report header (PASS_RULE_MVP1.txt, pre-run check 2). None can be settled now; the engine lane is editing `src/voxel`.

- R1. A mouth or hand act to drink and to eat on the voxel backend: the catalog rows `drink_from`, `drink`, `eat` (and `give` for sharing) have a voxel program (today `voxel: null`), and `mindlink` offers them with the jug and the loaf as targets. If not, the room needs them added by the engine lane in `mindlink.py` and the catalog (plan slice 2). The learner cannot learn "drink relieves thirst" with no row to drink from.
- R2. Thirst and hunger are drives and felt states in the link: catalog `drives.thirst` / `drives.hunger` voxel tests exist (today `null`), and `SelfState` carries them (from `h["thirst"]`, `h["hunger"]`, `bodyheat.py`) as `feels` or as typed numbers through the typed `SelfState` (not by widening `DecisionRequest`). The reward is the drop in these.
- R3. The finite stores are conserved by one act: taking water or food from its record or lot and putting it in the body leaves nothing created or lost in the matter and energy books (the `food` injection against the lot's own ledger term). If the pair is two separate acts the mass book may open for one tick; check the audit tools the engine lane has (the per-writer check, `tests/writer_audit.py`).
- R4. What the engine does to a body that stays thirsty or hungry: nothing (today), or a new law landed by then. The answer sets what M1 (a) reads; M1 (b) stays as written.
- R5. The illness: still dropped, unless a law connecting a laid-up body to a need exists at the commit. The room spec's illness row reads NOT TESTED.
- R6. The room fits: the memory of one seed under the 1,200 MB cap (the engine lane's idle measurement tool gives the baseline, 303 MB peak RSS for its scene); the door row: leaving the room is by `walk_to` / `flee_to` through a door, counted as LEFT; the room's trace with the rules chooser is bit for bit the same before and after the seam (zero-change golden, plan section 6).
- R7. The engine commit: every MVP-1 run records it; the rules baseline and the arms are run on one commit.

## 8. Not done here

No new law, no new verb, no code, no run, no edit under `src/voxel`. The two real gaps found (no voxel rows or drives for drink and eat; no consequence for thirst or hunger in the engine) are the engine lane's decision, and the first one blocks slice 2 for the learning test: without it the learner has nothing to learn thirst relief from. They are reported to the owner and the reviewer with this spec.
