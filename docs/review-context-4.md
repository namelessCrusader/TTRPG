# MARK1: what we did after reply 12

2026-12-02. This follows docs/review-context-3.md and the reviewer's replies 10, 11 and 12 (references/mark_1_reply_10.md to _12.md).

It covers:
- the seven owner decisions O1-O7, with what the main session checked and corrected;
- the Level 1 sheet frozen at v1.5, and the window solver against measured inputs;
- two answers from the research library;
- M-Lab 2, the Level 1 toy in code;
- the mind lab's B3 re-run with the three bugs from reply 10 corrected;
- the engine: the below-absolute-zero fix and the performance-and-seams design;
- questions for the reviewer.

Every result named here is committed on branch sim-waves-9-13 (last commit c099c6f).

## 0. In one page

**Magic.**
- The Level 1 sheet went through five sceptic rounds and is frozen at v1.5 (docs/magic-level1-sheet.md, derivations in docs/magic-level1-notes.md).
- The owner settled O1-O7. O3 (how long a body-only burst may take) was then reopened by measured body power.
- The window solver (lab/magicL/l1_windows.py, run 8, 84 tests) now uses measured inputs from the library.
- M-Lab 2 (lab/magicL/l1_toy.py) runs every closure check and all seven G2 exploits from reply 11 in code. They all close, and 12 mutation tests show the checks can fail.
- M-Lab 2 found six places where the sheet is unclear or missing a law. The biggest is that there is no law for paid charging of a store (W_d), which slice M1 needs.

**Mind.**
- Reply 10's three bugs (F2, F3, F4) were corrected and B3 was re-run over 15 seeds.
- The verdict is NO, and worse than B3: deaths 0.076 against 0.019, food wasted 0.073 against 0.051, walking up 45 percent.
- The diagnosis is that deaths come from a "stillness lock": a person at full thirst sits while the well is one room away.
- An ablation is proposed. It has not been run.

**Engine.**
- A real bug was traced and fixed: the per-cell surface skin store did not move with falling matter, so surface temperatures went below absolute zero.
- The performance-and-seams lane has a written design (docs/perf-seams-design.md) with measurements. Nothing in it is built yet.

**Corrections to the reviewer's own claims, made with sources:**
- the remanence of polycrystalline ore;
- the steam explosion of a cracked gem;
- the speed of shards from a cracked gem;
- the 1-2 mm lime skin.

## 1. The owner decisions O1-O7

These are recorded in docs/magic-records.yaml (ids O1-O7) and docs/magic-science.md.

**O1, how much energy a gem holds.** The owner adopted the reviewer's pick (reply 12): e_1 = 4e5 J/kg, r = e_cap/e_1 = 4, and no cap on the size of ore deposits.
- **What it gives:** a 0.1 kg gem holds about 40 kJ, one Q12 burst, and cracks at about 160 kJ. That is about 10 times weaker than TNT and 30 times weaker than wood, so C10 holds.
- **The tonne-of-ore ceiling** (e_1 r M_ore <= E_bolt) is removed. C146 is now met by two checks: no runaway, and a cap on natural accumulation.
- **The reviewer's second argument was corrected.** Polycrystalline ore does not have near-zero alignment. A random assembly of grains keeps up to half its saturation remanence (Stoner and Wohlfarth 1948, the ideal ceiling). The library's measurements give a median of 0.24 in basalts and 0.10-0.26 in lodestones.
- **The reviewer's first argument holds, with more margin than it claimed.** A bolt's magic field is about eps_x times its ordinary field, about 6e-5 T at 1 cm from a 30 kA channel. A gem-class store needs B_c0 = 4,800 T to be written, about 8e7 times more. So lightning cannot passively write a gem-class store at all. Lodestones stay an analogy for ordinary magnetism only.
- **Strike rates:** one deposit gets 0.1-1 strikes a year; 5 a year happens only on a prominent summit (Eriksson's law, via the library). The natural-accumulation table is now a loose upper bound.

**O2, slow bolts.** There is no slow light. The air-cutoff route needs omega within about 5e-15 of omega_0, which fails G6. Slow, dodgeable magic comes from three routes:
1. **The wind-up tell** (IR11, C183). The tell is whatever the ring-up physically gives off: warmth, compass twitches, and magic-sense spikes through M3. A silent, cool ring-up gives an ordinary person nothing to see.
2. **Slow ordinary payloads launched by magic** (P3, P1, MPM): a stone, or a burning glob of pitch. A burning vortex-ring fireball would need the gas-flow lane, because at 5 cm cells its core is one or two cells wide.
3. **Thrown self-bound packets** (M5). The reviewer's inertia check holds, and the sheet makes it sharper:
   - Both magic sectors in v1.5 are overdamped (IR3, and relaxational TDGL), so nothing magical coasts on its own.
   - A knot's rest energy gives about 1e-14 kg per kJ, which is no use as inertia.
   - v1.5 carries Q_ij with matter (L3), so a thrown knot rides its carrier, such as a vortex ring of air, with the carrier's mass and drag.
   - M-Lab 3a must check that a knot stays bound to a moving carrier.

C187 is revised to match.

**O3, how long a body-only burst may take.**
- **First decision:** option (c), up to about 60 s, which gave eta_b in [0.2, 1.0] with a pick of 0.45.
- **Then the library measured** fuel power sustained over about 60 s at about 2.0 kW for a trained person (31 W/kg over 49 s) and 1.5 kW for a fit one. The main session had used 2.5 kW, which is a peak of a few seconds.
- **Effect:** the 0.45 pick now has a lower margin of only 1.35-1.8, below G6's 2. O3 is reopened.
- **The main session recommends** "a fit adult within about 2 minutes". That gives the window [0.17, 1.0], a pick of 0.41 and a margin of 2.4. A burst then takes about 37 s for a trained person and 49 s for a fit one. The owner has not answered yet.

**O4, a cracked gem.** The owner adopted option (d): there is no f_k dial (A12 is deleted). The store's whole energy goes as heat into its own cells over the crack time, and the violence emerges from ordinary physics. Corrections:
- **Peak temperature:** the reviewer's "+2,000 K, about 2,200 K" leaves out latent heat and the rise of heat capacity with temperature. The gem reaches roughly its melting point.
- **"A genuine steam explosion near water" is too strong.** A hot solid in water film-boils, which is what the engine's quench-film law does. A real steam explosion needs molten material breaking up finely in the water.
- **Gas pop:** the "air-expansion pop in gasflow" needs the gas-flow law, which is off by default.
- **Shard speed:** the library found that shards driven by stored elastic energy at fracture fly only 1-2 m/s from glass or quartz, and under 1 m/s from rock. 10 m/s or more needs a gas driver. The earlier "20-60 m/s" (reviewer) and "100-200 m/s" (main session) are both withdrawn.
- **New engine row E34:** sudden heating fractures a brittle solid and throws its fragments. It is ordinary physics, shared with lightning on rock.

**O5, the lightning pump.**
- Magic carriers carry no ordinary charge.
- A 1 GJ bolt may pump at most 100 kJ into the magic field. So k_x is in [1.4e-6, 1e-2] with a pick of 1e-4 (margins 72 and 100), and g_M <= 63.

**O6, the casting band:** 1-100 GHz. The sheet's earlier recommendation of 1 MHz-1 GHz was withdrawn, because its brain-rhythm reason does not hold. Three reasons decided it:
- **Aim:** a beam spreads by about 1.22 lambda/D, so only this band lets a hand-sized emitter aim.
- **Gems:** a 2-5 cm gem rings at c/(2nL), about 2-10 GHz, so it is both store and emitter.
- **Rays:** the engine's rays are mostly valid at these wavelengths. The band bottom, 1-6 GHz, is a mixed regime where M3's rays need a diffraction spread.

**O7, two approvals.**
- `deposit` gets an explicit `store=` route. The one-flow rule becomes "exactly one of work_out, mech_in or store per act".
- The radiated-push figure is corrected from 5 GW to 147 GW at c (74 GW with a mirror).

## 2. The Level 1 sheet, frozen at v1.5

**Rounds 3-5** added three general laws, so that each event is derived from them rather than patched case by case:
- **L1, impulse energy:** an impulse p to a mass M moving at v changes its kinetic energy by p.v + |p|^2/2M, and the giver pays.
- **L2, one owner per joule:** coarse summaries are masked stores.
- **L3, forces and affinities from E.**

**The rounds also fixed:**
- the electrochemical TDGL, with Q >= 0 proven and the fixed reference n_c;
- the pulse's ponderomotive term as part of the matter's free energy (the freeze-melt loop closes);
- the Fresnel split at a moving face;
- n_s mu_p written undivided (reply 12).

**Reply 12's advice was followed:** the prose is frozen, and further checks are executable.

**Window solver, run 8** (lab/results/magicL/M1/report.md):

| Dial | Window | Pick | Margins |
|---|---|---|---|
| A2 e_1, r | one-sided: e_1 >= 1e4 J/kg, r >= 2 | 4e5 J/kg, 4 (O1) | 40, 2 |
| A3 eta_b | [0.25, 0.9992] trained, [0.33, 0.9992] fit | 0.45 (O3, reopened) | 1.8 / 1.35 low |
| A4 omega_0,air/omega_bot | [1e-7, 0.045] | 6.7e-5 (67 kHz) | about 670 |
| A5 f_max | [2e11, 5.7e12] Hz | 1.1e12 Hz | 5.5, 5.2 |
| A7 k_x | [1.4e-6, 1e-2] | 1e-4 (O5) | 72, 100 |
| A1 g_M | upper 63 (leak at the k_x pick) | none until the brain normalisation (OQ15) | |

A6 and A8-A11 wait on M-Lab 3 and the open questions they name.

**F7 was rewritten after the library's lava numbers.** Lava is safe because of the store law, not because of how big the flow is: a passively written store never exceeds |s| = 1, below the crack point at 2, and it releases only by slow leak.
- **A world feature that follows:** a large flow cooling in a strong (0.35 T) regional field becomes a saturated natural store of 0.7-200 GJ at low density. These are "charged lava fields". They are not a hazard.

## 3. The research library's answers

**Lime carbonation** (Library responses/2026-11-29-mark1-lime-carbonation.md). This corrects the reviewer's D8 check.
- **The pore law is right.** 2.4 mm per square-root-day fits the plaster test; porous Ca(OH)2 measures 2.5-3.2 (Criado and Abanades 2022). Real 1:3 sand-lime mortar moves about 1.3 (Oliveira et al. 2021).
- **No measurement supports a 1-2 mm skin.** Dense portlandite stalls behind a calcite skin of 3-6 micrometres in about 20 days at 93% RH (Ruiz-Agudo et al. 2013). Porous lime never seals unless its starting porosity is below about 0.10.
- **The engine will track a front depth x_f per exposed face** with its own Stefan law, not a fixed 1-2 mm node. A fixed node would carbonate dense lime about 300 times too deep.
- **The humidity gate AwWindow(0.5, 0.8) is wrong.** Thin samples carbonate fastest at 90-97% RH. It is replaced by a conversion ceiling X_max(aw) plus Millington-Quirk saturation.
- **Lime diffusivities are about 1-3e-6 m2/s.** Concrete-style values are 50-100 times too low.

**The magic window inputs** (Library responses/2026-12-02-mark1-magic-window-inputs.md). Measured values replaced eleven unverified inputs:
- body power over a minute (section 1, O3);
- body heat capacity 3.0 kJ/(kg K), not 3.5;
- a safe heat dose of about 0.7 MJ (core to 40 C), not 1.2;
- a wood ignition surface-loss term of about 14 kW/m2;
- the compass edge from the horizontal field;
- lightning energy, current and strike rates;
- remanence;
- lava sizes, and titanomagnetite as basalt's real carrier, with a Curie point often 200-400 C.

## 4. M-Lab 2: the Level 1 toy in code

lab/magicL/l1_toy.py holds the core laws (188 lines) and l1_toy_checks.py the drivers. The pass rule was written before any code (PASS_RULE_M2.txt). An addendum, written before the extra checks, adds checks and changes no threshold.

**Passes, with event closure to 1e-14 or better and 20,000 seeded draws per check:**
- M-1, the pulse in a wire with a density gradient;
- M-2, the Fresnel split at a moving face, plus a chain of 600 bounces between two recoiling mirrors;
- the Doppler loop;
- freeze-melt under a pulse;
- doorway crossings with finite anchors;
- store write, erase and overcharge cycles;
- ring quench;
- the cart;
- a ray-marched pulse through a moving lens;
- resonator ring-up and the aim-jerk dump;
- the seven G2 exploits: waterfall, heat pump, granite loop, write-discharge, crack release, cooling lava, and a gem through a coil. Each deliberately broken control does gain.

**How it was checked.** A first sceptic found checks that could not fail by construction: C2's scale factor, and C7 and G2e comparing a number with itself. They were rebuilt. Twelve mutation tests now each break one law, for example dropping |p|^2/2M, and require the matching check to fail. Tests: 42.

**What it found in the sheet:**
- **A, cosmetic:** the T5 numbers are printed to 2 significant figures (1.4e-8 against the law's 1.354e-8).
- **B, the frame of a recoiling face is not defined.** The midpoint velocity v + p/2M makes the split exact with no free parameter. This follows from L1, because p.v + p^2/2M = p.(v + p/2M). The sheet should state it.
- **C, a doorway ring's energy is not fully owned.** E_pair = (Phi_0M^2/2L)(W^2 - W_th^2) owns only the part above threshold, so the quench heat is ambiguous by (Phi_0M^2/2L) W_th^2.
- **D, launch refusal.** The sheet says a launch is "not refusable", while R < 0 must be refused. Under N28, R < 0 never happens, so the refusal is only a guard.
- **E, W_max has no value.** It should be tied to the wire's critical current (B9).
- **F, there is no law for paid driving W_d**: how a caster's resonator charges a store. Slice M1 cannot be built without it.
- **Smaller:**
  - where crack heat goes in a chain of gems;
  - when a coil's lap counts as closed;
  - how E_r splits when an aim jerk dumps it.

## 5. The mind lab: B3 re-run (lab/results/mindL6/B3R/report.md)

**The re-run.**
- **Rule:** PASS_RULE_B3R.txt, written before any change.
- **Corrections, exactly as reply 10 described them:**
  - F2 assigns the remembered need directly;
  - F3 gives negative evidence only when a fixture the option needs is missing;
  - F4 uses tau_eff = tau/(1 + kD) with k = 3 (u). The reviewer gave no number; this one was read off reply 10's own worked case, and the rule fixed it before any run.
- **Setup:** a new 30-night childhood made by the same mind, then 90 adult nights, 15 seeds and 105 lives.

**Result: VERDICT NO.**

| | rules | fixed (B3) | fixed2 (B3R) |
|---|---|---|---|
| dead share | 0.019 | 0.019 | 0.076 (8: 7 thirst, 1 hunger) |
| depletion | 0.026 | 0.051 | 0.073 |
| X1 | 47.2 | 79.0 | 74.4 |
| walks per person-night | | 6.9 | 10.1 |
| reversals with relief offered | | 0.40 | 0.56 |
| kin ratio | 1.04 | 1.33 | 1.66 |

- **The diagnosis in reply 10 is not supported for the waste.** Depletion went up, not down (paired +0.022 [+0.007, +0.036] against fixed).
- **Confound:** fixed2 also has a new childhood, so the three corrections alone cannot be blamed yet.

**Diagnosis from the stored runs and one exact replay** (seed 20, Sir Ada, night 30):
- **Deaths are a "stillness lock".** The 7 who died of thirst made 0 or 1 walks and drank nothing over their last 3 or more nights.
- **In the replay:**
  - at thirst 1.0 she picks "sit down" 60 or more times a night, and walking to the yard, where the well is, has probability about 0.001;
  - the remembered well's confidence falls 0.66, 0.48, 0.35, 0.27, 0.20 over nights 26-30, because F3's decay (toward 0.05, half-life 2 nights, unchanged since B3) applies to every remembered option, including fixtures that never move;
  - F1's marginal destination credit leaves 0.006-0.009 and then 0 for the walk;
  - the action term favours sitting (+0.175 against -0.036);
  - F4's sharper tau at high drive makes the near-tie decisive.
- **Not explained:** the best act in a room with no water scores 0.11-0.18 for a person at full thirst, and rises.
- **The extra walking is two-room ping-pong**, concentrated in a few households (seeds 18 and 21 hold half of it).

**Proposed ablation (not run).** Adult-only arms reuse the stored childhoods, which removes the childhood confound. Each arm gets its own rule first:
- **Z_k0:** F4 off.
- **Z_bugs:** the old F2/F3/F4, with the new childhood.
- **Z_fixkeep:** no decay for fixture-backed memories. This needs a small code change.
- **A replicate** with a different tie-break seed, as a noise floor.

It would be read on continuous measures: stillness-lock nights, walks and near-death nights. Deaths are too few to separate the arms. The cost is about 4-4.5 hours of lab compute.

**MVP-1 plan:** docs/mvp1-plan.md. Its first slice reads this report, and the learner port waits while the waste stays at B3's level.

## 6. The engine

**The below-absolute-zero fix (reply 12's open item 3).**
- **Cause:** the per-cell skin store was missing from `bodies.CARRIED_OPT`. When a hot cell fell, its skin stayed behind, so the surface temperature AMBIENT + E/C + skin reached -315 to -544 C (fuzz seed 92, tick 4).
- **Not the cause:** batch 3c's removal of the 0 C floor. The bug was older; batch 3's removal of a clip in `temp()` only uncovered it.
- **Fix:** add skin to CARRIED_OPT.
- **Checks:**
  - the fuzzer, now with a strict mode in which a sub-0 K value fails, ran clean over 150 worlds with seed 92 as a named regression;
  - stepcheck against base27 passed, with 5 declared moves;
  - the full suite had 0 failed.
- **Left:** when a cell turns into loose particles (MPM), it still drops its skin, as before. No world shows an effect.
- **New base:** base28.

**The performance-and-seams design** (docs/perf-seams-design.md). Measured on base27, idle room with one person:
- idle tick median 19.4 ms;
- `_matter_scan` 4.2 ms of that;
- whole-lattice checks 55 percent of profiled time;
- the arrays shadowing every cell take 28.8 MB resident, 57.6 MB at a rescan. The record's "about 51 MB a world" could not be reproduced.

**The plan is 16 slices:**
- idle measurement;
- bricks;
- every writer reports its box, and `_matter_scan` is deleted;
- energy and gas gates on bricks;
- the climate gates on the lazy path;
- footing and structure caches;
- the super() lint;
- slow_residual wired;
- the four ports P1-P4, with zero effect without magic;
- body heat re-measured, then turned on.

Each slice must be "exact and not slower"; only the body-heat flip may move goldens.

**The design asks eight questions.** The main session's proposed answers are in its section 8b:
- a store is an id in a table owned by magic;
- joules are always positive, and the payer sets the direction;
- bricks decide where, never how;
- body heat flips in this lane;
- an idle median under 10 ms is a goal, not a gate.

## 7. Questions for the reviewer

1. **W_d, paid charging of a store.** What law should drive a store from a resonator? It needs the rate, its dependence on detuning, and what is booked where. Slice M1 needs it.
2. **The recoiling-face frame.** Do you agree the Fresnel split at a finite-mass face is taken in the frame of the midpoint velocity v + p/2M?
3. **Ring energy at quench.** Who owns (Phi_0M^2/2L) W_th^2, the part of a doorway ring's energy below the threshold winding?
4. **B3R.** Do you accept that the three corrections did not fix the waste? Which ablation arms would you run? Is fixture-memory decay a design flaw (object permanence for fixed places)? What should make the best in-room act score 0.11-0.18 for a person at full thirst in a room with no water?
5. **O3, reopened.** Do you agree with "a fit adult within about 2 minutes" (eta_b 0.41, margin 2.4)?
6. **The engine design.** Do you agree with the eight proposed answers? Is "exact and not slower" the right gate, with the idle target as a goal?
7. **Charged lava fields.** In strong regional fields, big cooling flows become saturated, low-density natural stores of up to hundreds of GJ. Is that consistent with your view of C146 and A2?
8. **Lime (D8).** Do you agree with a front depth per face by the Stefan law in place of the 1-2 mm node?
