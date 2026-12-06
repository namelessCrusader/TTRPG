# Slice M1: the contact-only gem. Locked spec (2026-12-05; reply 15 answers locked 2026-12-06)

Authority: `docs/magic-level1-sheet.md` v1.5.3 (the constitution; section and law names below are its), derivations in `docs/magic-level1-notes.md` (12.1, 12.8). Build map row G20. Decision D11 (slice order: M1 contact gem, then M3, M2, M4, M5, M6, M7; slice by one physical mechanism or interface). Reviewer reply 14 (Priority 3: lock the M1 contact-gem spec so it can start the day MVP-1 lands).

Executable oracle: `lab/magicL/l1_toy.py` and `l1_toy_checks.py` (M-Lab 2 toy checks toy-C6, toy-C9, toy-C10, toy-G2c-f, toy-R2 are the checks this slice must reproduce in the engine). The engine is built against the toy's functions, not the other way round. A disagreement is reported against the sheet, never patched in the engine.

Marks: (u) unverified input, OQ open question. This spec fixes interfaces and tests; every number it quotes is the sheet's.

## 1. What M1 is, in one sentence

A palm gem (a store with a store-coupled resonance) is charged by a held, scripted, inanimate source through a resonator, kept in the world's books, and released as heat in its own cells when triggered or cracked; the heat then belongs to the ordinary fire and heat laws. Nothing leaves the gem except heat. No pulse crosses a cell face, no field is read from a distance.

Why this cut (D11): it exercises exactly one new interface chain, source to resonator to store to heat, on the three existing ports (P1, P2, P3) and the matter-change gate, with no wave solver, no body, no condensate.

## 2. Scope (in)

| Part | Content | Sheet |
|---|---|---|
| Ledger | `magic_E` (the energy term all of magic lives in), `magic_ext_in`, `magic_split_residual`, `anchor_work` lines; masked stores E_S and E_r; the ledger closes every tick (gate 2) | section 3 (L2), section 3 ledger lines, notes 10 |
| Store | s per gem cell (signed, material axis); T5 energy with the clipped moment and e_dm; IR5 passive write and leak (target, barrier, theta); T_c; overcharge past abs(s) = 1 by paid drive only; IR6 crack at e_1 s^2 = e_cap | T5, IR5, IR6 |
| Paid charging | W_d through the store-coupled line: Gamma_ch Lorentzian, one detuned rate in Q_L and in the transfer, the exit-rate split of the energy that leaves E_r, eta_w write fraction, write heat, the e_cap cut with the remainder in E_r | errata 1, IR11, notes 12.1 |
| Reversal and discharge | driving against the store's sign: leg 1 erase (m F(s) to heat, nothing returned), leg 2 W_d in the new sign. A **discharge** is a reversal whose leg 2 draws nothing | errata v1.5.2 item 2, notes 12.8 |
| Trigger | the scripted command that flips the drive's sign at the gem (the discharge), or the over-drive that cracks it; contact only, instant at tick resolution (one tick) | IR5, IR6 |
| Ring-up tell | the observable duration of a charge, t = E_S/(eta_w P_to_store), plus the gem's own warmth from write heat and loss heat | C183 (the contact part) |
| Waste split | fuel P_in/eta_b (P2): (1/eta_b - 1) P_in is the source's heat; inside E_r the energy that leaves is split loss : (radiation) : store by the exit rates; write heat (1 - eta_w) dW_d to the gem's cells | IR11, T8, notes 12.1 |
| Hand-off to fire | every joule that reaches the world is a P1 heat deposit in cells; the ordinary heat, ignition and thermal-shock laws take it from there; no magic code writes fire, `mat`, `smass`, `fl` or `fvol` | section 5 (P1, I1b) |

## 3. The ports M1 uses, exactly

1. **P1 deposit with `store=`** (`deposit(w, cells, joules, actor=None, heat=None, debit=None, work_out=None, *, store=None)`; O7 approved: exactly one of work_out, mech_in, store per act). Three uses and no others. (a) W_d into the gem: `store=gem_id` moves eta_w dW_d from E_r to E_S inside `magic_E`, and the rest, (1 - eta_w) dW_d, as an ordinary heat deposit in the gem's cells. (b) Leg 1 of a reversal and a crack: the stored energy leaves E_S as a heat deposit in the gem's own cells (IR6, O4: own cells, over one tick; neighbours warm only by the ordinary heat laws). (c) Loss heat of E_r: heat deposit in the gem's cells. A deposit never creates joules: payer minus, `magic_E` or the pool plus, closing in the same call.
2. **P2 `draw_fuel(person, J_chem, dt) -> float`** at eta_b (A3; pick 0.41, errata 6): chem = P_in dt/eta_b taken from the source's `stores_J`, the rest (1/eta_b - 1) P_in dt as the source's heat (never at 0.22 muscle efficiency; reply 13 Q6). **M1 source is inanimate** (G20: "inanimate fuel and gem only until M2"): a scripted actor with a `stores_J` stock of chemical joules and a pool of cells that takes the waste heat; it uses the same P2 signature, so M2 swaps in a body without touching M1. `couple(person)` returns a scripted (Q_M, P_drive); P_drive in W and a drive frequency, both set by the test or the scenario, no brain coupling. READING (u, OQ-M1-1, approved by reply 15, section 11a): eta_b is a body property in A3; for a scripted source M1 uses the same pick so the ledger is the one M2 will have. If the reviewer would rather give the scripted source eta = 1 it is a one-line constant in the scenario, not the engine.
3. **P3 `push(... kick, debit)` under L1**, used for one law: **L3 force on a gem from T5's field terms in a prescribed B_ext** (the Zeeman term -m(s) B with the clipped moment, B_ext the planet's 25-65 microtesla, a gradient from the world's `magic_ext_in` field if the scene has one). `debit=("ext", None)`, the L1 kinetic term p.v + abs(p)^2/(2M) booked to `magic_ext_in` (prescribed B_ext, sheet L3). In a uniform B_ext the force is zero and only the ledger row is exercised; in a gradient it is m(s) grad(B), below any scene's resolution at the charged-gem 1e-8 level and visible at s of order 1. Nothing else in M1 moves matter by magic: a crack launches no shards (they wait for the ordinary fracture-launch law, O4 note 4).
4. **I1b matter-change gate** (`matter_change(w, mask, *, mat, smass, fl, fvol, t_in, extra_J, cause, book_mass, to, replace) -> Receipt`). M1 never writes `mat`, `smass`, `fl`, `fvol` itself and is listed in the "no unlisted writer" lint BEFORE the slice starts. Any melting of the gem, thermal-shock fracture, or ignition of what it touches goes through ordinary laws and the gate. No pulse is held in any cell in M1, so dJ = 0 in the gate's affinity (the pulse term is M3's).

## 4. Material columns M1 reads (all neutral = None or 0.0 = today's engine)

Read, on the **gem material** (the new class; the neutral value is the zero-coupling world):

| Column | Role in M1 | Gem pick (all (u) except rho) |
|---|---|---|
| `magic_carr` (1/m^3; None) | n_c; None means no store, no condensate: the master switch | with `magic_moment` such that m_1 n_c = M_s = 5e5 J/(T m^3) |
| `magic_moment` (J/T_M) | m_1: sets the Zeeman slope and e_dm | as above |
| `magic_e1_Jkg` | e_1 | 4e5 J/kg (A2 pick) |
| `magic_cap_Jkg` | e_cap > e_1 | 1.6e6 J/kg (r = 4) |
| `magic_Tc_K` | T_c | 858 K (magnetite Curie, B5) |
| `magic_leak_Eb` (J) | E_b0 | 40 k_B 300 K = 1.66e-19 J (B5) |
| `magic_leak_tau0` (s) | tau_0 | 1e-9 s (u) |
| `magic_Bc0_T` | B_c0, default 2 e_1 rho/(m_1 n_c) | default (4,800 T at the picks) |
| `magic_lines` | one **store-coupled line** (f_lo, f_hi, strength, eta_w): omega_store and Q_ch from its half-maximum edges, eta_w its tag (v1.5.2 item 1); **strength is a dimensionless multiplier on the peak channel rate and is 1.0 for every M1 store line** (reply 15 answer 7, section 11); the same column carries any ordinary absorbing lines | f_0 in the casting band 1-100 GHz, Q_ch a free (u) input (OQ-M1-2), eta_w in (0, 1] (u) |
| `magic_n` | index of the gem: sets the cavity pitch f_r = c/(2 n L) of a 2-5 cm gem (2-10 GHz) | (u), 1 <= n <= c/v_e |
| `magic_abs` (1/m), `magic_w0` (rad/s) | Q_loss = omega_r/(alpha v_g), v_g as the sheet's dispersion (omega >> omega_0) | (u) |
| `rho`, heat capacity, conductivity (existing columns) | mass m = rho V cell, where the heat goes | ordinary rows |

Read on **every other material** in the scene (air, wood, stone, holder): nothing but the existing ordinary columns. `magic_lines` on a non-gem is empty, so no channel couples there.

Not read in M1 (stay neutral, owned by later slices): `magic_fabric`, `magic_grain_m`, `magic_stress_k`, `magic_ciss`, `magic_rot`, `magic_spin` (M4, M5), `magic_dip` (M6), the doorway fields (M7). The radiation exit of the resonator is **off** in M1 (1/Q_rad = 0): a radiated pulse needs the ray machinery of M3, so a contact gem in M1 has two exits, loss and store. M3 turns the third exit on without changing the other two (the split law is the same function). (u: the gem's real Q_rad is a number M3 needs from OQ5.)

## 5. State and where it lives

- `s` per gem cell, float64, signed; zero outside gem cells; a brick with s = 0 everywhere and no drive is skipped (gate 10, idle world free).
- Per gem record (a connected set of gem cells, one resonator): E_r >= 0, omega_r, the line's omega_store and Q_ch, eta_w, mass; the source it is coupled to and the drive (P_drive, omega_drive).
- `magic_E` per brick, the sum of E_S and E_r and the (empty in M1) pulse and ring terms; every writer reports its own touched cells (the per-writer audit of the engine lane).
- Cadence: IR11, W_d, crack and the trigger run in the **magic substep between mechanics 2-6 and ignition 7** at every tick the gem has a drive or a command; the passive leak is slow cadence (40 ticks), and a hit above 0.1 of a barrier wakes the brick (sheet section 8). Within a tick the resonator uses the exact solution `ring_E` over dt (the toy's), because Q_L/omega_r is nanoseconds against dt = 0.025 s.
- Order inside a magic substep: P2 draw, E_r tick (`store_tick`), store write, crack, trigger/reversal, then the P1 heat deposits. The leak runs in the slow pass.

## 6. The tell, the waste, the hand-off, as testable statements

- **Tell (C183, contact part).** Charge time from s = 0 to a target stored energy E at steady drive is t = E/(eta_w P_to_store), P_to_store = Gamma_ch E_r(steady); the gem and its holder warm by the write heat (1 - eta_w) dW_d plus the loss share. The magic-sense, compass, ozone and spark tells need T3 and the body (M2, M4) and are out of M1.
- **Waste split.** For any detuning, fuel = source heat + (E_r' - E_r) + (E_S' - E_S) + write heat + loss heat + crack heat to 1e-12 of S per tick (C9's ledger, without the radiation term).
- **Hand-off.** A crack at e_cap = 1.6e6 J/kg of a 0.1 kg gem puts 160 kJ in the gem's cells; at c about 800 J/(kg K) that is about +2,000 K at once; ordinary heat conduction and the existing ignition and thermal-shock laws then do whatever they do to wood, cloth, oil or water in contact (O4: white-hot, severe contact burn, ignition; film boiling in water, not a steam explosion; a cracked gem flashes and cracks in place; no flying shards).

## 7. Cases M1 must pass (names from `docs/magic-science.md`)

| Case | Its contact reading in M1 | Pass |
|---|---|---|
| **C183** a caster charges a large working | a scripted source charges a gem; tell length = stored energy over source power; warmth from write and loss heat | measured t equals E/(eta_w P_to_store) to 1e-3; a bigger gem or weaker source gives a longer tell; gem warming equals the booked heat |
| **C184** aim jerk late in the charge | the drive detunes off the line: E_r dumps as heat in the gem's cells and, the store share, into the store, by the exit rates (IR11); the store draw falls with the detuned Gamma_ch | closure of the dump to 1e-12 S; stored energy after is at most before plus the store's exit share |
| **C185** fire spell at a target 50 m away | **contact half only**: the trigger acts at once (one tick) and the fire then spreads at its ordinary speed. The 50 m projection is M3's and stays UNTESTED here | trigger heat appears the same tick; fire spread speed is the engine's own (no magic writer in the fire cells); the distance half is named as not covered |
| **case C10** a fireball by gathering gas and sparking it | the gem is the trigger and the energy is chemical: the heat released in the gem is at most the stored energy, far below the fuel's chemical energy | heat deposited <= m F(s) (1e-12 S); the burning energy is the ordinary combustion row |
| **C22** a non-mage uses an engraved battery-and-trigger device | the gem was charged earlier (a scripted source), the trigger is a command with no body | works with the scripted source and a zero-magic bystander; the store holds the energy for the leak time |
| **C134** a weak mage uses a carved battery-and-trigger device | released power far above the charging power: the discharge dumps m F(s) in one tick, the charge took E/P_in | release power / charging power >= 1e3 for a 40 kJ gem at 250 W-class P_in (the ratio is recorded) |
| **C36** a charged crystal is heated in a forge | above T_c the target is 0: the store relaxes passively, Q >= 0, the energy goes to heat, never above abs(s) = 1 on the passive side | s reaches the target at the IR5 rate; Q = F(s) - F(s') >= 0 every step; the toy's C6 and G2f numbers reproduce |
| **C153** a sloppy, mismatched spell | a drive detuned from the store line puts its energy into loss heat, not into the store | the share into the store falls as Gamma_ch/(sum of exits); the rest is heat; ledger closes |
| **C146 (i) and G2e** no runaway | a crack releases at most the energy pumped in; a chain of 100 gems has no amplification; a neighbour is never pumped by a field from a crack | total heat <= total pumped; neighbours change only by ordinary heat and their own IR5 |
| **C150 heat flash** (the crack's own row, O4) | an over-driven gem cracks and its whole energy is heat in its own cells over one tick | crack heat = m F(s_cap) to 1e-12 S, the store is gone (s = 0) |

Not claimed by M1 (they need later slices): C169, C26 and C132 (the body, M2), C161-C174 (spin and the D4 couplings, M4), C39 (a lodestone compass needs the moment's reaction on a free needle: the L3 force of section 3 item 3 is built, but a compass scene is an M4 case), C147-C155 other than the shared crack row (M5), C183's non-thermal tells (M2/M4), C185's 50 m (M3).

## 8. Tests (written before the code, in `tests/test_magic_m1_*.py`; the toy is the oracle)

1. **Gate 1, zero coupling.** With every magic column neutral, all goldens bit for bit (the whole existing suite, no edits to expected values). A mutation that sets `magic_carr` on air must be caught by a golden or the lint.
2. **Lint.** The "no unlisted writer" lint lists M1's writers (P1 store/heat deposits, P3 Zeeman push, `store` state writes); a direct write of `mat`, `smass`, `fl`, `fvol` from M1 fails it. The per-writer brick audit sees every M1 writer's cells (skipping a report fails).
3. **Ledger.** `magic_E` closes every tick in a mixed scene (charging, leaking, crack, trigger, a bystander): each event row of notes 10 (C23, C24, C25, C37, C39) to 1e-12 of its S; Q >= 0 on every row; closure of a whole run to 1e-9 S.
4. **Differential against the toy.** The same draws through the engine and through `l1_toy.store_tick`, `store_step`, `crack`, `reverse_store`, `draw_fuel`, `ring_E`: equal to 1e-12 relative on at least 2,000 random draws; branches (detuned, overcharge, crack cut, reversal, passive leak above and below T_c) each seen in 1% of draws.
5. **Toy checks reproduced in the engine.** toy-C6 (T5 numbers 1.354e-8 at 65 microtesla and 7.29e-5 at 0.35 T, the limiter, overcharge relaxes at the leak rate), C9 (a, b, c), C10 (reversal closure, zero return, closed cycle), G2d (write-discharge cycle gains nothing), G2e (crack release, 100-gem chain), G2f (cooling lava 1e6 kg through T_c in 65 microtesla: s <= 5.1e-4, stored energy < 1 J, nothing opens), G2c (granite, water and air with every magic column at the picks: quiet).
6. **Mutations, each must fail a named test:** the undetuned Q_ch in Q_L; write heat dropped; leg 1 returns its energy; crack keeps 10 percent; Zeeman without the e_dm clip; the e_cap cut not leaving the remainder in E_r; fuel drawn at 0.22 or at 1.0 instead of eta_b; heat deposited outside the gem's own cells; a magic writer that touches `mat`.
7. **Scenarios (small, deterministic):** S1 palm gem 0.1 kg charged by a scripted 5 kW source at the line to 40 kJ, tell length checked, holder warmth checked; S2 the same gem triggered against dry wood in air: 40 kJ in the gem's cells, wood ignition and spread by the engine's own rows, the books close; S3 over-driven to the crack: 160 kJ in the cells, the gem gone from the store record, thermal-shock path of the ordinary law; S4 the gem in a forge above T_c; S5 a detuned drive then a jerk (C184, C153); S6 a 100-gem chain (C146).
8. **Idle cost.** An idle world with magic columns set and no gem charged pays under 0.1 ms per tick over the zero-magic world (gate 10). A charged idle gem pays only the 40-tick slow pass.

## 9. Out of scope (stated so M1 stays one mechanism)

- Any pulse, ray, near field, dispersion beyond the gem's own cavity pitch, interference, counterspell, sensing, distance projection: M3. No radiation exit (1/Q_rad = 0).
- The body as a source (person coupling, c_b, g_b, sigma, brain current, ephaptic, the heat dose, collapse): M2. The weak electromagnetic link (T3): sparks, compass twitches, wire pickups: M2/M4.
- Spin and shape (T6), chirality, the D4 couplings, CISS, the bear: M4.
- Condensate, carriers, TDGL (IR2), chiral order, knots, scars, annealing, the avalanche: M5.
- Chemistry control (P4): M6. Doorways, rings, E_pair, quench, hand close, creep: M7.
- Coil discharge of a store (the moment dragged through a coil: G2g) and any engineered load other than heat in the gem's own cells.
- Flying shards from a crack (waits for the ordinary fracture-launch law).
- Hiss (IR10), back-reaction (IR7), catalyst wear (IR8), drag (IR9).
- The IR5 barrier for the opposite direction in a reversal (not read in v1.5.2; the erasure speed is OQ-M1-3, approved as tick resolution, section 11a).
- Any magic-aware mind behaviour (NPCs deciding to use a gem): behind the mind seam, later.

## 10. Entry and exit

**Entry (all of them, so M1 can start the day MVP-1 lands):** MVP-1 landed (E21); `magic_*` columns reserved on MatRec with neutral defaults (wave 15c reserve) and read through `matrec` lookups, not copies; matterchange gate and its lint live (built); the per-writer brick audit live (engine lane w16 done); P1 `store=` and P2 signatures as in section 3; the toy at v1.5.3 with `PASS_RULE_M2_addendum3` and `PASS_RULE_M2_addendum4_2026-12-06` (the omega_store denominator and `line_to_resonance`).

**Slices inside M1 (atomic, each lands with its tests and goldens):** M1.0 columns, lint, goldens, `magic_E` plumbing with nothing coupled, and the line-to-resonance conversion test of section 11a item 3; M1.1 the passive store (T5, IR5 leak, T_c, B_ext, the P3 Zeeman force): C36, G2c, G2f, C6; M1.2 the scripted source, P2 at eta_b, IR11 and paid charging: C183, C153, C9; M1.3 trigger, reversal, crack and hand-off: C185 contact, C134, C10, C150 row, S2, S3; M1.4 the exploit set (G2d, G2e chain C146) and idle cost.

**Exit:** every test of section 8 green, zero-magic goldens bit for bit, `magic_E` closes every tick of every scenario, a report in `lab/results/` naming each case of section 7 as PASS, UNTESTED (and why) or REFUTES (a sheet finding), each (u) input listed with where it came from, and the build map row G20 moved from specified to built.

## 11a. Locked by reviewer reply 15 (answers 7; record section 21), errata v1.5.3

1. **`strength` (third entry of a store-coupled `magic_lines` tuple)** is a dimensionless multiplier strength > 0 on the PEAK channel rate: Gamma_ch(delta_s) = strength (omega_r/Q_ch)/(1 + (2 Q_ch delta_s/omega_store)^2), the detuning against omega_store (not omega_r, reply 15 catch 4). **strength = 1.0 for every M1 store line**: zero new dial, `l1_toy.gamma_ch` verbatim, the tuple schema uniform, room for weakly coupled narrow lines in M3 and M4. M1 never reads any other value.
2. **A pure discharge is Wd_offer = 0** (the resonator idle, or a zero-power impulse trigger), matching `l1_toy.reverse_store(s, 0.0, ...)`: leg 2 of a reversal draws nothing because nothing is offered, **never because the drive is detuned** (a Lorentzian tail is never zero, so a detuned drive still charges). The trigger of section 2 is a scripted command with Wd_offer = 0.
3. **M1.0's conversion test (written into slice M1.0, tests of section 8).** The engine's conversion from a `magic_lines` store line equals `l1_toy.line_to_resonance`: omega_store = pi (f_lo + f_hi) and Q_ch = (f_lo + f_hi)/(2 (f_hi - f_lo)); AND gamma_ch(2 pi f_lo) = gamma_ch(2 pi f_hi) = 0.5 gamma_ch(omega_store), to 1e-12 relative (1e-9 for lines narrower than 1e-3 of f_0, where the test's own detuning subtraction carries the noise), both when omega_r = omega_store and when omega_r != omega_store (omega_r/omega_store from 0.05 to 20, at least 30% of the draws outside 0.5 to 2). The toy's own test is `lab/magicL/test_l1_toy.py` class LineConversion (addendum 4, `lab/magicL/PASS_RULE_M2_addendum4_2026-12-06.txt`); the engine test reuses its draws.
4. **OQ-M1-1 approved:** eta_b = 0.41 for the scripted inanimate source (one constant in the scenario, same ledger as M2).
5. **OQ-M1-3 approved:** erasure (leg 1) is instantaneous heat at tick resolution, bounded by the stored energy (never above what was pumped in; C146 (i) holds). A rate for the erasure would be a sheet change, not an M1 change.

## 11. Open points this spec makes visible (for the reviewer)

- **OQ-M1-2.** The gem's Q_ch and eta_w have no sourced values (Bucket A, OPEN edges); the scenarios use values chosen only to put charge times inside 0.2-60 s, and the tests hold for any value in range.
- **OQ-M1-4.** The radiation exit off (1/Q_rad = 0) is a scope cut, not a physics claim. The gem's drive power into a real world also radiates; M3 owns that.
- **OQ-M1-5.** E_surg is irrelevant to M1 (doorways are M7), but the sheet gap found while building C7 (notes 12.9: a ring record must carry E_surg as its own number) is noted for M7.

## Naming and open items (main session, 2026-12-05, after the errata sceptic)

- **Names.** "case Cn" is a case of docs/magic-science.md; "toy-Cn" is a check of lab/magicL/l1_toy_checks.py. The two numberings are unrelated (case C10 is the gathered-gas fireball; toy-C10 is the two-leg store reversal).
- **Settled by reviewer reply 15 (2026-12-06), no longer open:** see section 11a.
