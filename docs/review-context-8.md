# MARK1: what we did after reply 16

2026-12-09. This follows docs/review-context-7.md and the reviewer's reply 16 (references/mark_1_reply_16.md, recorded as section 22 of docs/mark1-record.md). The plan of record is docs/build-map.md (rows E12, E40, E41, E41b, E42).

It covers the two engine rounds that followed reply 16's MVP-1 unblocking plan, what they gained, why a room-day is still 10-30 times too slow for the plan, two inexact options we measured but did not land, a satiety gap the first full room-day exposed, and questions for the reviewer.

Every result here is committed on branch sim-waves-9-13: a6884e6 (reply 16 recorded), 74d4e75 (round 1), 45a7a19 (round 2).

## 0. In one page

- **A full room-day of the MVP-1 room now takes 3.3 h of wall time**, down from 27 h. That is about 8 times better, but reply 16's plan (6 room-days x 10-15 seeds x 3 arms, 180-270 room-days) would take 596-894 h: still 10-30 times short of the target of a few wall-minutes a room-day.
- **What landed, all checked:** your hunger fix; walk rows to stores (E40), plus a real root-cause bug that had made most of the room unwalkable; awake-wait folding (E41), twin-verified, with the 300 s waiting grain; and a second round of exact cuts (fine ticks -15 to -18 percent, the fold cycle much cheaper, a stall after every meal fixed).
- **E12 as specified could not help:** body heat's own code is 0.4 ms of the tick. The cost is the lattice heat laws over the room's warm air.
- **What is left is real physics:** three 100 W bodies warm the air, the warmth spreads, and the box the heat laws work over grows to about 300,000 cells through the day.
- **Two inexact options were measured, not landed.** Per-body heat windows split nothing in this room (the warm air is one cluster). An energy floor for the hot box gives 7-29 percent with no discrete outcome changing.
- **A satiety gap:** in the full room-day one body emptied both stores (12 L of water, 4 kg of bread) and ended about 7 L over on body water; the other two never ate or drank. The hunger and thirst signals follow absorption, which lags, so nothing tells a body it is full.
- **The decision this packet asks for:** how to close the remaining 10-30 times (section 5).

## 1. Round 1 (74d4e75): reply 16's unblocking plan

**The hunger fix (your catch 1).** `digestion.hunger()` reads `plasma_glucose_mM`. A fed resting body now stays under hunger 0.3 for 6 h, awake and asleep (0.09, 0.13 and 0.17 at hours 1, 3 and 5-6; it was above 0.3 from hour 2). A fasting body still rises (0.35 at 12 h, 0.74 at 24 h). Nothing else read the raw tank where it meant blood glucose.

**E40, walk rows to stores.** The mind link offers a walk to each store the body knows that has something in it and is out of reach, scored by the need it serves; it reuses the walk-to-a-spot machinery persons use, with an `around` option so a store against a wall can be approached from any side. Walks to loose objects are not built (one routed target per thing per sweep would add a cost; left for you).

**A root-cause bug behind your catch 3.** Bodies never saw the door not because residents did not know it (they did) but because `fill(AIR)` wrote the air's own mass, 0.15 g, into the solid-mass field when a room was carved, and the walkable test reads that as packed. Only 554 of the room's 8,428 columns were walkable, so no door or store had a route. `fill(AIR)` now writes no solid mass, like open lattice air. Four golden cases that carve with `fill(AIR)` were declared moved for that reason (w13_wet_kettle, w13_wet_pond, w13_cold_yard, w13_brine_pot); no golden case with a mind moved. Two balance tests had passed only because of the phantom mass and were rewritten with the same assertions.

**E12, the body-heat cost, is not where the build map said.** All of bodyheat.py's own functions come to about 0.4 ms a tick. The extra cost with body heat on is the lattice laws (conduction, rise, the hot-box build, air, burning) running over the box of every cell with nonzero energy: 85k cells around bodies totalling 1.7k cells, because the bodies stand apart. A small exact cut landed (the body-zone geometry on body cells only, about 0.1 ms). The real lever (per-body windows) is section 3.

**E41, folding awake waits.**
- **When a world folds:** every live body is asleep or on an idle wait (`slowtwins.idle_wait`: awake, its job's step asks no limb, no goal or path, not fleeing, nothing moved for at least 13 ticks), and the world's gates (matter, fluids, heat and fire, smoke, air, sounds) are closed. A second body that walks or acts keeps everyone ticking.
- **What ends a fold:** the decision boundary (never crossed) and new watchpoints: `BodyHeatTwin.horizon` projects the body's own stores 6 h ahead in 60 s steps and stops at 0.8 of the projected time for thirst or hunger reaching the felt level, or for a stores fit falling below 0.75 (the faint line is about 0.57). The projection loses slightly more water than the body, so it stops early, never late. The fold stops 2 ticks before an event and hands back to exact ticks.
- **What carries an idle awake body:** the body-heat and breath twins, and a new exact twin for the attention bookkeeping. What the eyes stamp (beliefs about the others) follows the gaze sweep, so the perceiving laws are replayed over the last two sweeps at the end of a jump.
- **Checked against ticking at the sleeping fold's budgets:**

| fact | drift, 1 body, 90 s | budget |
|---|---|---|
| core | 0.022 C | 0.15 C |
| skin | 0.037 C | 0.4 C |
| shed | -9e-6 J | 5 J |
| air energy | 0.67 percent | 15 percent |
| water | -1.615 against -1.644 ml | 0.5 ml |
| hunger | 0.00516 against 0.00551 | 0.003 |

  With 2 bodies that see each other, and with the MVP-1 room's 3 bodies over 4,000 ticks, every person key and mind slot is equal to the bit. One test per watchpoint kind shows the fold ends before the crossing.
- **The waiting grain.** `mindlink.WAIT_GRAIN_S = 300.0`. The 2D inn's turn is 288 s (300 turns a day), so your 300 s matches the pace the carried weights learned at. The agent applied it only in a quiet room (every other awake body also waiting): applied to every wait, a duel test fell from 18 of 20 seeds to 15, because a defender stopped re-asking while an attacker closed in. A need felt during a wait ends it at once.
- **Fold re-entry:** the probe stepped a full period of 601 real ticks (about 60 s) before every fold. It now keeps a proof (the region, digest and fields of the last probe) and skips the stepping when the proof holds: 60 s to a 0.05 s digest.

**Round 1's benchmark:** about 1.8 h of wall time a waiting room-day, and a meal cost about 28 minutes. The live tree also ticked about 3 times slower in the room than base33. That turned out to be workload, not a bug (round 2).

## 2. Round 2 (45a7a19): exact cuts

**Why the live tree ticked 3 times slower:** round 1 made the room walkable, so the bodies now walk. Each step changes 300-1,150 solid cells and forces whole-block passes in support, torque, the body claim and the stride; and the warmth the walkers carry spreads the hot box. Seven exact cuts, each with its definition kept beside it in tests/test_w16_slow_cuts.py:
- `window.argwhere3` (`np.argwhere` on a 3-D mask was 38 times slower than an equivalent);
- a deed's cells read from the array the claim found;
- `_hot_make` and burning skip per-cell tests when the hottest cell is under every threshold;
- the skin tail of conduction worked out only at cells with a skin;
- one compiled pass for the surface geometry;
- the stride's entered and left cells by flat index;
- support relaxed on from a kept stone-only field, since adding cells can only raise support (compared with the definition on every call under the lazy audit). The audited T1 caught a real bug in its first version (a queue sized to the wake list); fixed, with a 30-lattice random test.

Result: -15 to -18 percent a fine tick, bit-identical to base34 over 2,000 ticks of walking bodies (40 of 40 checkpoints, every field and person).

**The fold cycle:**
- **The eyes' replay** now runs only the ticks that can stamp something (gaze-step starts, the last look, the decides, the final tick), with a fallback to the full replay whenever a fire burns, another body's eyes run, or a body has a goal or danger: 6.5 s to 0.7 s, with zero differences over all 12,731 values in the world after a 300 s advance.
- **The thermal-net structure** is cached and reused when its inputs are equal to the bit: 1.15 s to 0.17 s.
- **The stall after every meal** was a left-behind `p["_path"]` from the walk to the store, read by `idle_wait` as walking. Only the legs read `_path`, only under a goal, and every new goal overwrites it, so a left-behind route is inert; `idle_wait` now reads `goal` only. Folding resumes about 100 ticks after a meal instead of about 12,700. One loose end: the first quiet probe after a meal fails once on "a belief changed over one period" and passes on the retry, about 700 ticks per meal; not investigated.

**Gates:** stepcheck against base34 all SAME (the sceptic reran it); T1 audited 5,560 passed; the per-writer audit files and the fold tests pass.

## 3. The full room-day, and why it is still slow

One full room-day (86,400 s) of the MVP-1 room, three awake bodies, the rules chooser, body heat on, folding on: **11,913 s of wall time (3.31 h)**. 93,508 fine ticks, 3,362,492 jumped. Fine ticks took about 57 percent of the time (70-75 ms each); folds about 41 percent; decisions under 1 percent. A waiting 600 s chunk cost 37 s early in the day and 73-92 s late, because the hot box grows as the room warms: about 300,000 cells by evening.

**Projection for reply 16's plan:** 180-270 room-days x 3.31 h = 596-894 wall hours, 25-37 days on one process.

**The inexact options, measured in a throwaway copy, nothing landed** (w16/windows/report.md):
- **Per-body heat windows split nothing in this room.** Counting clusters of cells above an energy floor: at every floor below 1 J the warm air is one connected cluster (base33, before round 1's fill fix, is one cluster up to 3 J). Exact per-cluster windows at floor 0 are bit-identical to the base and no faster (one window). At a 1 J floor they separate into two windows of about 9k cells: 48 percent faster over 2,000 ticks, but temperatures move up to 2 K within 100 s and a folded hour's books drift 1.3e-3 relative. No discrete outcome changed.
- **An energy floor for the hot box** (a cell counts as busy only if its energy is more than the floor from rest; nothing is written, so no energy is lost): floors of 1e-12, 1e-9, 5e-7 and 5e-5 J give 7, 11, 17 and 29 percent faster fine ticks, with matter fields identical and person fields differing at 1e-15 to 6e-10 relative over 2,000 ticks. Over a folded hour every floor shifts the room by about 0.03 K and the books by 5e-6 to 3.6e-4 relative, apparently as a switch rather than in proportion to the floor (the fold uses its own window). No discrete outcome changed. Fold wall time barely moves.

Neither closes a 10-30 times gap. The remaining cost is the heat laws over the room's warm air every fine tick, and the folds over the same box.

## 4. The satiety gap (build map E42)

In the full room-day, body C ate when its hunger crossed 0.6, then kept eating and drinking: the two stores' combined mass fell from 15,950 g to 12,000 g by mid-morning (all 4 kg of bread gone) and to nothing by early afternoon (all 12 L of water gone), all of it C, and C ended about 7 L over on body water. A and B never ate or drank: the stores were empty before their needs crossed 0.6 (they ended at hunger 0.69 and 0.90). The reason: hunger and thirst fall only as food and water are absorbed, which takes tens of minutes, so a chooser that acts on the felt need keeps choosing to eat or drink. Real bodies stop within minutes because a filling stomach (and, for water, oropharyngeal metering) signals satiety before absorption. Until that is modelled, T-WASTE and T-DEAD cannot be fair in a multi-day run. The run kept no event log, so the two long chunks late in the day are probably A or B walking to the empty stores, unverified.

## 5. Questions for the reviewer

1. **Closing the remaining 10-30 times (blocks MVP-1).** Which levers, or which mix?
   - (a) A smaller room or thinner walls: fewer cells in every box-wide law (the carved block is 86 x 98 x 54 cells around a 4 x 4 x 2.5 m room).
   - (b) A coarser grid for air only (for example 10 cm air cells beside 5 cm solids and bodies): the largest structural lever, and a design change.
   - (c) Parallel seeds: this machine has 16 cores; one room process peaks near 300 MB and about 3 GB is free, and heat throttles the CPU above about 85 C, so perhaps 4-6 at once (25-37 days becomes 5-9).
   - (d) A smaller plan: fewer seeds, fewer room-days, or a shorter test window.
   - (e) Accept an energy floor for the hot box (11 percent at 1e-9 J, the books' own resolution; 29 percent at 5e-5 J), as a declared one-time change.
   What is the smallest MVP-1 that still answers "does inn learning transfer to the voxel room"?
2. **The fold's 0.03 K switch.** With any energy floor, a folded hour settles about 0.03 K away from the base, apparently because the fold builds its own window of nonzero energy. Should the fold share the hot box's definition, so that a floor (if accepted) changes the two paths alike?
3. **E42, satiety.** Model pre-absorptive satiety (gastric distension for food; oropharyngeal and gastric metering for water) in digestion.py, so that hunger and thirst signals fall as the stomach fills and later rise again if absorption does not follow? Or treat it in the chooser? We would ask the research library to card the timing (how fast drinking stops before rehydration; meal size against gastric fill).
4. **The waiting grain in quiet rooms only.** Agree with applying the 300 s grain only when every other awake body is also waiting (a duel test showed a defender reacting too slowly otherwise)?
5. **Walks to loose objects.** Needed for MVP-1, or later?
6. **The first probe after a meal** fails once on a belief change over one period (about 700 ticks a meal). Worth chasing now?
