# MARK1: what we did after reply 15

2026-12-06. This follows docs/review-context-6.md and the reviewer's reply 15 (references/mark_1_reply_15.md). The running record is docs/mark1-record.md (reply 15 and the library's E38 answer are its section 21); the plan of record is docs/build-map.md.

It covers:
- how reply 15 was applied, including where the research library replaced reviewer numbers;
- the engine: the guards, E35-E38 (food and water reach the voxel world, and have consequences), and E10c (a stale-brick scare that turned out to be test code);
- magic: errata v1.5.3 and the window solver run 11;
- MVP-1 slice 1, which found that the MVP-1 plan cannot run as written;
- questions for the reviewer, the first of which blocks MVP-1.

Every result here is committed on branch sim-waves-9-13. Commits since packet 6: b28d069 (reply 15 recorded), e5f43a0 (errata v1.5.3), cbcc55d and b38b3cf (the library's E38 answer), ff4d60a (guards and E35-E38), a23691d (MVP-1 slice 1), 66853f0 (E10c and a test fix).

## 0. In one page

- **MVP-1 is blocked on throughput.** One room-day is 3.456 million 25 ms ticks: 27 h of wall time with body heat on (28 ms a tick), 7.9 h with it off (8 ms). Slow time folds only sleeping bodies. The plan (34 room-days x 15 seeds x 3 arms) would take 820-1,160 wall days. Body-heat zone masks (E12) are necessary but leave it about 36 times too slow. A second blocker: no body can walk to a store (the mind link offers walks only to doors and people).
- **Food and water now reach the voxel world**, conserved to the gram, and **thirst and hunger have consequences**, built on the research library's carded numbers, which replaced your provisional thresholds: a lean 70 kg man without food dies on day 56-57 (library 55-65), and desert-day water deaths fall within 0.84-1.2 of Adolph's table.
- **The engine stayed exact.** Four slow tests that failed under the lazy audit turned out to be test helpers writing arrays without reporting, not engine writers. One open question: in one scene the full path without skip_quiet differs from the lazy path by one float32 unit in oxygen.
- **Magic:** kappa = 2.0 is adopted (dial A13); window run 11 closes A6; the toy's Lorentzian is fixed and tested for external cavities.

## 1. Reply 15, as applied

**The four catches.**
1. **claim_key's raw id.** Fixed: the key holds a weak-reference identity (`_Who`: a weakref plus shape and dtype; a dead one equals nothing). The first regression test was weak: it detected reuse by the buffer address, not the object address, so it passed with the old key restored (the sceptic caught it). The main session then wrote a test that patched `bricks.id`; that tripped the module-hygiene lint, which runs in T0, so `tools/suite.sh all` stopped after T0 from ff4d60a until 66853f0. The final test needs no patch: the key must not contain `id(array)`, and a rebound array must change the key; it fails in all three cases on the old key.
2. **drink, not drink_from.** The voxel verb is `drink`; `drink_from` stays null.
3. **MVP-1 throughput and state handover.** Benchmarked (section 5): the plan is infeasible. The adapter could not load B3U's cn2 blobs at all before slice 1 (a cast mismatch of 8 against 10 target columns, and a name assert); both fixed, and every blob now round-trips bit for bit. Seen.body carries the engine's exact thirst and hunger floats.
4. **The toy Lorentzian.** gamma_ch now uses omega_store in the denominator, with strength x omega_r/Q_ch as the peak rate; 9 new tests check the half-maximum edges for omega_r/omega_store from 0.05 to 20.

**Your answers, adopted** (record section 21): kappa 2.0 type II; M-Lab 3a deferred with V3's rebuild rule; E35-E38 before the ports; E38 through _law_life (but see section 2: the library changed the numbers and the route); MVP-1 with T-CARE not tested; the pass-rule addendum; the M1 spec answers; the guards; slice 7 accepted; 3b's deviations accepted, errata v1.5.3.

## 2. The research library's E38 answer replaced the provisional thresholds

Library responses/2026-12-06-mark1-dehydration-starvation.md, from Adolph 1947, Leithead and Lind, Sawka et al. 2007, Cheuvront and Kenefick 2014, Cahill 1970 and 1998, Keys et al. 1950, Henry 1990, Dulloo and Jacquet 1999, Rothman's 13C-NMR liver glycogen:
- **Dehydration kills later than your band:** about 15 percent of body mass in heat and up to 25 percent in cool air, not 12 percent; experimental men recovered from 11 percent. The band is on percent of total body water: fit 1.0 to about 5 percent, 0.8 at 10, 0.55 (the faint) at about 17, 0 at 25 percent TBW.
- **Your 0.3 "collapse" points would faint bodies that real people kept awake:** fit 0.55 came at 7.1 percent of body mass on that curve, and Minnesota men at 0.73 of their protein walked 22 miles a week. Impairment therefore goes on work capacity (starvation: strength about p and endurance about p^3.5, with p the protein left; dehydration: aerobic loss from 2 percent of body mass, growing with skin temperature), not on brain perfusion, until near the end.
- **Starvation death** at protein left about 0.67 (drawn per person, SD 0.1, clipped 0.55-0.80) or lipid under about 1 kg; the starvation fit stays 1 until the last 2-4 days.
- **Two digestion.py bugs:** the fasting protein share of 0.06 is the obese value (Dulloo: P = 1/(1 + 25.4 FAT0/FFM0), about 0.19 lean); glycogen splits into a liver pool of 100-110 g that feeds blood glucose (empty by 36-54 h) and local muscle glycogen.
- Also: solute-driven obligatory urine (about 0.5 L a day fasting), tissue water freed as stores burn, hypoglycaemia on glucose plus ketones, the death fits combined as min(water, starvation).

The E38 step was re-instructed with these numbers before it started.

## 3. Engine

### 3.1 Guards

- **claim_key** as in section 1.
- **The body-family per-writer audit** (tests/writer_audit.py, tests/test_body_writer_audit.py): every writer of eid or moving must bump the body generation itself, checked in nested scopes over 12 golden cases, 14 matter scenes and 10 new body scenes; a source lint keeps the table equal to the writers the AST finds. All 15 writers are caught when their own touch is skipped, including the sceptic's three (things.stamp, things._give, fields.fill); 47 s. **It found three writers that never reported:** support._shatter (shard eids) and bodies._lift and _put (eid written through the CARRIED loop); fixed.

### 3.2 E35-E37: food and water reach the voxel world

- **src/voxel/stores.py** (a mixin of BodyWorld): water jugs and food stocks at world cells.
- **One conserved act** (`store_consume`): a mouthful from a store goes to World.drink or World.eat in the same tick; the store loses exactly the grams the gut gains; the water's heat above 20 C goes to the body's heat pool; an empty, out-of-reach or wrong-contents store refuses and nothing moves. Energy books close at three water temperatures. Mouthfuls of 250 ml and 50 g are (u).
- **The mind link** offers a drink or eat row for each store in reach and runs it as a job; `mindlink.body(who)` gives continuous 0-1 hunger and thirst to Seen.body (felt words at 0.6 remain for the word channel).
- 18 tests. Stepcheck against base31 all SAME (no golden world has a store). Limits: stores are fixed in place; only water is drinkable.

### 3.3 E38: consequences of thirst and hunger

Built in digestion.py, physiology.py and exertion.py from the library's answer, with every source cited in one data table:
- **Dehydration** on percent of total body water: fit 1.0 to 5, 0.8 at 10, 0.55 at 17, 0 at the per-person death line (default 25 percent TBW; 33 gives the cool-rest case). Heat is not counted twice. One route to the faint: fit through _law_life, the minimum of cold, hot, water, starvation and glucose; faints and deaths name "thirst", "hunger" or "low blood sugar".
- **Starvation:** p_death drawn per person from a deterministic hash (mean 0.67, SD 0.1, clipped 0.55-0.80), fit 1 until p is within 0.015 of it, and a fall to 0 as lipid goes from 1.4 to 1.0 kg.
- **Capacity** through exertion.metabolic_capacity: strength p, endurance p^3.5; dehydration's aerobic cut by skin temperature; a fed body gets exactly (1, 1).
- **Digestion fixes:** Dulloo's protein share (0.195 for the 14 percent fat man); a 105 g liver pool; basal heat falling up to 25 percent over the first month; solute-driven urine (U_max 1400 mOsm/kg); tissue water at 3, 3.7 and 0.2 g per g of glycogen, protein and fat; hypoglycaemia on glucose plus ketones.

**Acceptance** (a resting, nude 70 kg man, on the slow-time body):

| Test | Library | Engine |
|---|---|---|
| no food, 70 kg, 14 percent fat | death day 55-65, about 40 percent of weight lost | day 56-57, 37-39 percent |
| no food, 100 kg, 40 percent fat | more than 150 days | day 167 at 105 W resting demand (146 at 120 W) |
| protein lost on day 3 | about 78 g | 78-80 g |
| first day without water, fed | about 2.6 percent of body mass | 2.61 percent |
| no water, desert day (stated T = afternoon maximum, 16 K swing) | 2 / 3 / 5 / 7 days at 49 / 43 / 38 / 32 C | 1.67 / 3.38 / 5.62 / 8.50 |
| no water, 20 C, cool-rest dial | about 7-10 days | 9.67 days at 19.8 percent of body mass |

At **constant** hot air the 49/43/38 C rows die at 0.4-0.5 of the table: heat balance forces it (85 W of metabolism alone needs about 3 L of sweat a day at 38 C). The engine reads Adolph's table as desert days with cool nights, and nothing was tuned. Every water death came from the water line at 15.0-15.7 percent of body mass, with the core under 40.1 C.

**Declared golden move:** only `w13_body_heat` (the one case with a person's heat record living 40+ ticks): the liver now refills blood glucose at its own output rate (glycogen 256.752 to 256.761 g, glucose 4.998 to 4.990 g over 400 ticks) and urine is solute-driven (water and bladder move by 0.06 mL). Every other case unchanged.

### 3.4 E10c: the stale-brick scare

- **What happened:** four slow tests failed under the lazy audit (energy gate `unsettled` in three heat scenes, `matter_bricks` in a tree-crown scene), on base31 as well. The slow tier had never run audited, so the exactness claims of slices 3-7 looked unproven there.
- **The cause:** test helpers, not engine writers. `_heat_only` in tests/test_realism_heat.py wrote thermostat energy by hand without the touch World.step makes; `_hinge` in tests/test_bonds.py cut the tree and stripped leaf fluid unreported. No src change. Compared bit for bit without the audit: with the old helpers the lazy path differed from the full path in the heat scenes (a tin cell 503.60 against 503.63 C), because the helpers' writes were invisible to the bricks; with the helpers fixed, full and lazy agree exactly.
- **Guard:** tests/test_brick_audit_scenes.py (11 tests) runs short versions of the four scenes under the lazy audit and the matter and energy per-writer scopes; with the new touches removed all 11 fail.
- **Gates:** T2 audited 98 passed, 0 failed; T1 audited 5,494 passed; stepcheck against base32 all SAME; the audited fuzzer clean; T0 green again after the claim_key test rewrite.
- **Open question (section 6):** in the crown scene, the full path *without* skip_quiet differs from the lazy path by one float32 unit in oxygen (240 cells from tick 21): a documented flat-field blur that runs only without skip_quiet. The lazy path and the skip_quiet-only path are bit-identical.

## 4. Magic: errata v1.5.3 and window run 11

- **kappa = lambda_L/xi** is Bucket A dial A13 (ADD for D2, C154, C155, CR9): type II, window [1/sqrt2, 5.0], pick 2.0, margins 2.83 and 2.5. Its upper edge 5.0 is ASM (no derivation given).
- **T7:** a W-quantum rim is W separated tubes, so K_rim = W eps_1. **T4** in the general fourth-order Q invariants, reducing exactly to the uniaxial form. **F-D5** (xi softening near T_pair, guarded by n_s >= n_s0/2). **F-D6** logged for M5. M-Lab 3a DEFERRED; CR9 UNCLEAR.
- **Window run 11:** A6 closes at [1.698, 1.34e13] (W_nat extrapolated to L_ring/xi_0 = 25, below the 3b box's range of 64-256; R_ring (u); the solver's middle is not adopted as a pick). A10's lambda_L upper edge is 0.04998 m; its lower edge is still OPEN. 96 tests.
- **The toy:** 67 tests; C9 still closes at 2.74e-16.
- **The M1 spec** locks your answers (strength 1.0 on the peak rate; a pure discharge is Wd_offer = 0; M1.0's conversion test).
- **Disclosed:** pass-rule addendum 4 was saved 42 s after the toy code it says it precedes, so its "written before" claim is not supported by file times, and its looser 1e-9 tolerance for lines narrower than 1e-3 of f_0 may have been set after a first run.

## 5. MVP-1 slice 1: the room, the blobs and throughput

- **Pass-rule addendum** (lab/mindL/PASS_RULE_MVP1_addendum_2026-12-06.txt, before any run): LOST = death or a faint whose cause is thirst (E38's line: 17.0 percent of body water, 10.2 percent of body mass for a male body, 8.5 for a female); the 5 percent line is a reading. T1 switches to excess need-hours by a written four-part criterion on a smoke seed, decided by rule, not by looking. T-CARE NOT TESTED.
- **The room** (lab/mindL/mvp1_room.py), built only from existing engine APIs:

| Check | Result |
|---|---|
| R1 drink and eat rows | PARTIAL: they exist and map in the lab, but only within arm's reach of a store; no row walks to a store, so three bodies 2-3 m away are offered only shout_fire and wait |
| R2 continuous thirst and hunger | YES |
| R3 a conserved mouthful | YES: 0.0 J change in total energy; the jug and the stock lost 300.0 g, equal to the gut's gain |
| R4 a consequence of thirst | YES: a faint at 17.5 percent of body water, death at 26 |
| R5 an illness | NOT TESTED (no law, E39) |
| R6 determinism, the door | two runs hash identically; the door offers open and kick, but no body walked to it in 1,200 ticks |
| R7 the engine commit recorded | YES |

- **Throughput:**

| Case | ms a tick | wall time a room-day |
|---|---|---|
| body heat on, rules mind linked | 28.2 | 27.1 h |
| body heat off | 8.2 | 7.9 h |
| body heat on, the night folded by slow time | | about 18.2 h |

Body heat costs about 20 ms of the 28; lattice conduction about 7. Slow time folds sleeping bodies only (a 300 s fold matches the ticked run, hunger 0.0202 against 0.0199); awake bodies are refused ("awake person"). The plan is 1,080-1,530 room-days: 820-1,160 wall days as things stand, 356-504 even with body heat free. A 14-day run needs about 13 minutes a room-day, 36 times below the body-heat-off figure. Nothing was lowered or dropped.
- **The power smoke check was skipped:** about 109 h of wall time, and no body can reach a store anyway.
- **A reading:** a fed body's hunger signal rises about 0.24 an hour and crosses T1's 0.3 line in about 1.2 body-hours, even asleep.

Build map rows: E40 (a walk row to a thing), E41 (throughput).

## 6. Questions for the reviewer

1. **MVP-1 throughput (blocks MVP-1).** Which route, or which mix?
   - (a) Slow-time folding for awake bodies (what may an awake, idle body skip, and what must stay ticked?).
   - (b) A coarser decision grain: minds decide every N seconds, or the world advances in event-driven jumps between decisions.
   - (c) A smaller plan: the childhood stays in the 2D inn (B3U's blobs exist), only the test days run in the room (about 4 room-days an arm, about 180 in all), fewer seeds, or a shorter test.
   - What is the smallest test that still answers "does inn learning transfer to the voxel room"?
2. **E40.** May the mind link offer walk rows to things (a store, a door, an object), the way it offers walks to persons? It is small and needed by every arm.
3. **E12 now?** Body-heat zone masks are needed for MVP-1 and for M2 whatever (1) decides. Land them next?
4. **The reference for "exact".** In the crown scene the full path without skip_quiet differs by one float32 unit in oxygen (a documented flat-field blur). Is the skip_quiet path the reference (as the lazy path matches it bit for bit), or must the blur be removed or made identical on both paths?
5. **E38's reading of Adolph.** At constant hot air the engine dies at about half the table's time; read as desert days (the stated temperature as the afternoon maximum, a 16 K swing) it falls within 0.84-1.2. Accept the desert-day reading?
6. **The hunger signal.** A fed body crosses hunger 0.3 in about 1.2 hours (0.24 an hour). Is that realistic, or should the hunger signal be carded (gastric emptying, ghrelin timing)? It leaves T1's hunger half little room.
7. **A6.** Accept the closure on a W_nat extrapolated below the 3b box's range, or run 3b at L_ring/xi_0 = 25 first? And can kappa's upper edge 5.0 be derived?
8. **Stores.** Mouthfuls of 250 ml and 50 g (u), stores fixed in place, only water drinkable: enough for MVP-1?
9. **Addendum 4.** Any concern with the disclosed file-time order of pass-rule addendum 4?
