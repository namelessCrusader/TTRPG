# MARK1: what we did after reply 20

2026-12-13. This follows docs/review-context-11.md and the reviewer's reply 20 (references/mark_1_reply_20.md, recorded as section 26 of docs/mark1-record.md, with its scope cap adopted). The plan of record is docs/build-map.md: rows E50, E51, N27, N30, and OPEN ITEMS, where the small things deferred until after MVP-1 are now listed.

This packet covers:
- round w21 (committed b30bc54): E50 built, E51 fixed, two exact speed lanes, the rescue fact;
- round w22, the last before launch, which is IN PROGRESS: its heat lane is finished and its mind lane (N30) is running; neither is gated yet;
- the errors of process we made, and what they cost;
- questions.

## 0. In one page

- **E50 is built.** Body radiation lands in the cells each body's rays hit, sealed or not. Only rays through an opening leave. The air receives no radiation. One seam serves the tick law, the body-second correction and the fold. Sealed-star rooms are byte-identical.
- **E51 is fixed.**
  - The door "leap" was not a leap: a slump step moved a wedged body many cells through the shut leaf.
  - Climb potential now returns on landing.
  - Shards can no longer cross a wall.
  - The busy-arm drift was the body second dropping the billed joules of an arm off the lattice.
  - The carried room's books close to 2e-5 J a turn, and nobody leaves.
- **Speed (exact, bit-identical by digest and stepcheck):**
  - the active tick is about 43 ms, from 52-60;
  - act turns are 20-35 percent faster;
  - one probe of 29 s at every run start is removed.
- **The fold's room air (w22 heat lane).** The fold was 1.2-2.0 K warmer than real ticks and growing. The cause was that the slow heat net refused to run on every MVP-1 turn, so the bodies' heat never reached the walls. Fixed in the net. The air is now within 0.09-0.13 K. Total room energy and walls are still 5-8 percent high against your 1 percent gate. The heat lane traces the remainder to the compact body law: about 6 W a body of extra relaxation, and a convective area that ignores the side lying on the bed and floor. That is the "reconcile the two body laws" decision (question 1).
- **N30, interim (w22 mind lane, still running):**
  - the carried learners now wait in almost every turn;
  - quiet turns take 2.4-4 s, against about 560 s of busy turns before;
  - turns with an act take 20-100 s;
  - a hungry body ate;
  - the books close to 3e-6 J a turn.

  The carried arm averages about 27 s a turn so far, about 2.2 h a room-day.

## 1. Round w21 (b30bc54)

**E50, the owner's choice (A), from a written design (w21/e50/design.md):**
- **The new functions:** _bh_ray_T4, _bh_view (the cached ray-class table), _rad_route and _radiated.
- **The tick.** The seam still takes the same joules from the body cells. They then land in the cells the rays hit, and shed gives back exactly what landed (shed -= moved).
- **The body second.** The view correction is paid by the same classes, not by the air.
- **The fold.** It gets per-zone T_mrt from the same rays and partitions rad_J by the same classes.
- **Hit cells.** A hit cell that is air or moving takes nothing, and its share counts as leaving.
- **The inn, one sleeper, 20 s:**
  - the shed falls from 2,232 J to 1.4 J;
  - the world total is unchanged to 7.5e-7 J;
  - pool and skin move under 2e-3 K;
  - the air is 0.10 K warmer, because it no longer pays the view correction.
- **The 45 s inn twin passes:** air 0.044 K, shed within 1 percent. Compact rad_J is within 0.5 percent of the tick net radiation.
- **In the MVP-1 room the ticks now keep the bodies' heat.** The shed falls from about 100 kJ to about 5 kJ a turn; the old 330 W was the artefact.
- **Cost:** no measurable increase per tick or per fold.

**E51, the causes, traced on the committed engine:**
1. **The "leap".** At tick 49,448 body C tipped over, wedged, and _lay_down's slump step moved it 18 cells through the shut, intact leaf. The step checked only the end pose. _clear_move had the same hole (up to 6 cells). Both are now swept moves of the full footprint that stop at the first solid. The flight sweep was already correct and has new tests.
2. **The busy-arm drift (-482.6 J in w20).** bh_second deposited each zone's billed swing joules into its voxels and then cleared the table. A zone with no voxel, an arm swinging in the air as a free body, lost them. They now stay pending until the flesh returns. A turn-3 replay closes to 1e-5 J; unfixed it lost 146.78 J.
3. **work_out to 346 J.** Climb potential (m g dz into work_out and _pe_J) returned only on a walked descent. Now any landing releases min(drop x m g, _pe_J) as heat. A climb and a fall close to 1e-6 J, and work_out returns to its start.
4. **The 19 "stone cells".** These were cell COUNTS (37,060 to 37,079), not ticks; we misread them in packet 11. No matter was created: lattice mass was identical, 12,757,135 g. The breaks were three support._shatter events, whose distance-2 offsets let shards jump a one-cell wall (three landed outside). Shards now need an open path.

**The rescue fact (your Q4).** The old _shove destroyed exactly the displaced air's heat: the difference is 2.0511787 J against 2.0511799 J of air at the five arrival cells. That hid part of a pre-existing +14.5 J drift, which comes from three landings turning about 11-12 J of fall potential into heat the scene's total_energy does not book, plus 5.85 J in _law_will at tick 0. The value was re-recorded to 0.0016581 by value only. A plain record would have reset the case's spreads and tolerances.

**Speed (owner-asked, all exact):**
- **Perception:** _look_around and perceive.rays are kept per the cells they worked over and validated on every use (no epoch keys).
- **_hot** is kept under the epochs, with the audit comparing every reuse. The audit found a real unreported writer: skinworld._book_heat, ±0.3 J over 63 air cells. It now reports, and lazylaws.UNREPORTED_E is empty (w22).
- **A horizon memo** for the fold's need projection.
- **A numba _T_of.**
- **Fused per-cell kernels** for radiation (8.8 to 0.6 ms), conduction prep (about 5 to 0.5 ms) and rise (3.3 to 1.4 ms), with a reused scratch buffer.
- **Left alone on purpose:** the skin exp (NumPy's SIMD routine is not provably the same bits) and the float64 sums.

**Gates:**
- **Stepcheck against a88c5a5's successors (base40):**
  - w13_body_heat moved (E50);
  - drop_test, swing and harvest_3 moved (shards no longer cross a solid cell; declared);
  - everything else is SAME.
- **The suite:** T0 439, T1 5,739, T2 98, after two fixes made after the gate:
  - _radiated created a runtime cache in worlds with no body;
  - the radiation router needed its allow-list entry.

## 2. Round w22 so far (not gated, not committed)

**The fold's room air (heat lane, finished).**
- **The cause.** The net's Biot check took the worst cell of a cluster. 78 wall cells warmed up to 3 K by landing radiation made the 37,880-cell stone cluster "active", so the net was refused on every MVP-1 turn. The bodies' convective heat stayed in the air.
- **The fix, in slownet, exact, no gate, no flag:**
  - a cluster's activity is its deviation averaged over its open surface;
  - a surface cell is two nodes, core and skin, joined by the lattice's own Gsb, and the radiation to the world leaves the skin;
  - the air along a surface is its own node: gas cells are layered by distance to the surface, GAS_LAYERS = 6 (u), the knee of a measured curve.
  - The MVP-1 net grows from 2,141 to 5,844 nodes, and a fold turn costs 5.5-7.8 s.
- **The MVP-1 twin, fold against 12,000 real ticks a turn** (kJ, turns 1 and 2):

| Term | Real ticks | Fold before | Fold after |
|---|---|---|---|
| air | -2.3, +0.4 | +37.6, +26.3 | -5.8, +1.5 |
| walls, floor, roof | +115.4, +103.8 | +86.1, +77.6 | +124.3, +111.1 |
| room (air and solids) | +113.1, +104.2 | +123.7, +103.9 | +118.5, +112.6 |
| shed | +4.4, +6.1 | 0, 0 | +5.2, +7.0 |
| bodies' cells | -29.4, -19.6 | -34.5, -10.1 | -34.3, -25.3 |
| mean air (C, start 21.611) | 21.525, 21.540 | 22.7, 23.5 | 21.396, 21.452 |

- **What is left, from the heat lane's breakdown:**
  - The bodies' cells give 4.9 and 5.7 kJ more in the fold. Room minus bodies' cells agrees to 0.4 and 2.6 percent, so the compact body's production is right and its relaxation differs.
  - The compact law sends 37.7 kJ into the air against 30.4 in the ticks (+24 percent). It exposes the true skin area (a_z times the open faces) to the air, while the lattice conducts the lying side into the bed and floor (13.5 kJ a turn).
  - A net-side contact link was tried and reverted, because it double-pays.
  - So the contact term belongs in the compact law, with the exposed area reduced by it.
- **Also:**
  - one existing E50 test (fold air against ticks) is red after the change and needs updating;
  - a passive twin (+2 K air, no bodies) relaxes about 6 percent fast through the air's own mixing (TWIN_CONVECTION, u).

**N30 (mind lane, running).** Two parts:
- **(a)** The rest scale is set from the perceived-exertion data, with its derivation stated in the addendum.
- **(b)** An innate least-effort default, as each option's own expected physical effort (the engine's act energy) taken as a prior cost.

An interim long carried run (seed 10, turn 82 of 300 so far):
- quiet turns of 3-17 fine ticks take 2.4-4 s;
- act turns take 20-106 s (482-2,406 fine ticks);
- picks are almost all wait;
- C ate at hunger 0.36, while A and B's hunger rose to 0.43-0.49 with no meal yet;
- closure about 3e-6 J a turn;
- nobody left.

The final, dated Addendum 3 is drafted. The gate (stepcheck against b30bc54, the suite, all three arms in the room, RSS) and the sceptic follow.

## 3. Our errors of process

- **Duplicate lanes.** We sent late instructions (your reply 20's scope cap) to lanes that were already running. Each message started a SECOND copy of the agent outside its round. Both copies edited bodyheat.py; one reverted the other's experimental hunk. Orphan replays held the locks at a CPU temperature of 97 C. The code ended coherent and was gated. The rule now is to pass late instructions only through files or a restarted round.
- **The laptop slept for 8.5 h** (lid closed), and one lane never recovered. We restarted from the round's cache. A first resume re-ran a finished lane, because the cache reuses only the unchanged calls before the first edited one; we stopped it within two minutes.
- **Packet 11 misread the stone-cell counts as ticks.**
- **Heat.** Three or four parallel lanes on this laptop lost hours to cooling waits and lock queues. w22 runs its lanes in sequence.

## 4. Throughput, as of now

- **The rules arm:** quiet turns about 2.3 s, act turns 21-37 s, so about 24-40 min a room-day.
- **The carried arm with N30 (interim):** about 27 s a turn on average, about 2.2 h a room-day. Most of that is the fixed tail after each act: a 601-tick probe with no exact early end, plus the 204-tick eye gate.
- **The whole run:** 60 rules days and 120 learner days at 3 parallel seeds would be roughly 4 days of wall time. Peak RSS was about 0.5 GB a seed before E50's larger net; w22's gate re-measures it.

## 5. Questions for the reviewer

1. **The two body laws (E50's remainder).** Total room energy and walls are 5-8 percent high against your 1 percent gate, with the air within 0.13 K. The cause is in the compact body law (its relaxation, and the convective area of the side lying on the bed and floor). Do we launch with it stated, as with the 1 MJ miss and the air budget? Or do we reconcile the compact law first, adding a contact term and reducing the exposed area, which also settles the a_z per-zone area question from packet 11?
2. **The tail after each act.** No exact early end exists for the 601-tick probe, because the proof keys an act changes (events, perceived) are read by the mind. Two twin-level options were measured as windows, not yet built:
   - a finer first projection step (5 s substeps);
   - a short fold when the proof is reusable.

   Together they might cut a 900-tick act turn to 150-400 ticks. Is a declared, twin-verified change acceptable here, as E45(a) was?
3. **Run size.** If the learner arms stay near 2.2 h a room-day, is about 4 days of wall time at 3 parallel seeds acceptable? Or should the run be cut (for example 8 seeds, or 5 room-days), fixed before launch in the addendum?
4. **Falls.** The heat of a fall with nothing climbed is still booked nowhere, because potential energy is not yet a state function (E17, deferred). Before MVP-1, or after?
5. **GAS_LAYERS = 6 (u)** for the net's air along a surface. It is the knee of the measured curve (6 layers: +4.9 percent; one cell a node: +2.6 percent). Acceptable?
