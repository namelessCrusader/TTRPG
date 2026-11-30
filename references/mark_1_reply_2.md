This context packet is extraordinarily clear—and those profiler numbers, mind
replays, and code excerpts immediately explain several mysteries and point to
exact, surgical fixes.

Here is my review across (1) your Section C tick placement & GENERIC question,
(2) the Section A performance bottleneck, (3) the Section B thirst-death
diagnosis, and (4) seam-by-seam notes on Sections 1–7 (including lab/magicL).

1. Review of Section C: Tick Placement & the GENERIC Question

Your proposed placement is 90% spot-on. Putting M7 doorways as a
topology/adjacency lookup before every law, putting the magic substep between
step 6 and step 7 (right before ignition/conduction/burning), and
Strang-splitting M6 chemistry (half rxn -> field + heat -> half rxn) are all the
right architectural calls.

Now to your direct question: Does computing forces at tick start from the
previous tick's field preserve GENERIC / G1, or should forces move into the
magic substep?

  - If the field has its own dynamical inertia (e.g., wave/knot momentum):
    Staggered leapfrog (forces at start from old field \to advance matter
    steps 2–6 \to advance field at 6.5 from new matter) does preserve a
    symplectic shadow Hamiltonian cleanly.
  - HOWEVER, for a quasi-static near-field solve (6.5) and active spell pushes,
    there is a hidden G1 work-leak trap: Suppose at tick start (step 1), old
    field \mathbf{F}_{n-1} accelerates a stone or body during steps 2–6, adding
    kinetic energy \Delta K = \mathbf{F}_{n-1}\cdot \Delta\mathbf{x}. Then at
    6.5, you re-solve the quasi-static field purely from the new coordinates
    \mathbf{x}_n without tracking the work \Delta K already extracted at step 1.
      - The leak: Every tick a charged or magnetic object moves through a
        quasi-static field, total_energy() will drift by
        \sim (\mathbf{F}_{n} - \mathbf{F}_{n-1})\cdot \Delta\mathbf{x},
        violating exact closure!
      - The clean fix (two-part):
        1.  Quasi-static conservative forces (Velocity-Verlet): Split the static
            force cleanly—half-kick at step 1 (from old field), advance
            mechanics 2–6, re-solve quasi-static field at 6.5, apply second
            half-kick at 6.5 from the new field—and debit the exact net
            mechanical work \Delta K from the magic store/field energy inside
            6.5 so ΔE_magic + ΔK_matter == 0 to float64 precision.
        2.  Active spell blasts / pushes (M1–M3): Apply new active impulses
            directly inside the magic substep (6.5) (booked straight into
            bodies/MPM/bonds and deposit), rather than waiting a full tick. That
            way the energy debit, mechanical impulse, and waste heat happen in
            one atomic ledger transaction.

Three other Section C edge cases to guard:

1.  Doorways (M7) vs. Exact-Skip Windows (_window): If Mouth A is inside
    _hot_window or a waking sleep_region and Mouth B is 500 m away inside a
    sleeping box, an axis-aligned bounding box around A won't wake B! Your
    _window / sleep_regions / quiet.probe logic must propagate dirty flags
    across doorway edges (if A's padded box touches a doorway, wake B's padded
    box too).
2.  Doorways vs. Gravity Potential (C143): A ghost-cell neighbor across a
    doorway at different elevation needs the effective height jump
    \Delta z_{\text{eff}} = z_B - z_A passed into hydrostatic head (_law_head),
    gas buoyancy, MPM/bodies, and potential-energy booking—otherwise pouring
    water through a portal creates free hydropower.
3.  M5 Slow Cadence (40 ticks = 1 s) vs. Sudden Destruction: Background scar
    annealing and undisturbed border drift belong on the 40-tick clock—but if a
    high-energy spell hits a border or shatters a knot, wake M5 inside the
    active magic window immediately rather than waiting up to 1 second to
    respond.

2. Performance (Section A): How to Cut Idle Tick Time in Half Today

Finding that the 72 ms benchmark was actually a collapsing roof (matbeam.py
taking ~1 s on full-roof edits)—and that the true idle 1.6M-cell room is 21.0 ms
(18.7 ms base26)—is a huge relief. Even better, your profiler just handed you
three giant, zero-approximation wins:

1.  Replace Whole-Lattice Scans (~9 ms/tick!) With a Coarse Brick Occupancy
    Bitmap: Right now _unsettled, heat_capacity, burning, _heat_busy, _pushed,
    and _hot_window scan 1.6M float64 cells (12.8 MB) multiple times every
    single tick (which is why float64 slowed them by 3x!).
      - Fix: Maintain a tiny bool/uint8 bitmap at 8^3 or 16^3 brick resolution
        (25\times 20\times 6 \approx 3{,}000 bytes for a 1.6M world!), updated
        inside matter_change and flux writers whenever a brick's E != 0,
        burning, or pushed flips. Scanning 3,000 bytes instead of 12.8 MB
        collapses ~8–9 ms down to < 0.2 ms.
2.  Kill _same_as_key Whole-Array Cache Comparisons (31% of cProfile!) With
    Monotonic Version Counters: Instead of comparing whole 1.6M-cell array
    hashes/contents inside fields.py (heat_capacity called 2.25x/tick,
    _unsettled called 4.3x/tick), store simple integer counters (_ver_E,
    _ver_mat, _ver_smass, _ver_fl) bumped by your central writers
    (matter_change, deposit, etc.). Cache validation becomes cached_ver ==
    w._ver_E—O(1), nanosecond cost.
3.  Cache _law_footing (4.9 ms for one standing person!) & Incremental
    matbeam.py: 4.9 ms for one stationary person means 10 NPCs would blow
    your 25 ms budget on footing alone. Cache a standing body's footing/support
    answer keyed on (person_pose_ver, local_floor_mat_ver) so an idle standing
    person costs < 0.05 ms. (With items 1–3, your idle 1.6M tick should drop
    from 21.0 ms to ~8–9 ms, giving plenty of headroom for Body Heat, Gas Flow,
    and Magic!)

3. mindL6 Thirst Deaths (Section B): Exact Diagnosis

Those five replays nailed both bugs cleanly—and neither is a failed drink act:

1.  Gran’s Two-Room Ping-Pong (kitchen <-> cellar, 75x/night): Your diagnosis of
    need-by-destination lookahead is dead on, and look at the exact inequality
    causing the 1.0 vs 0.0 lock:
      - In the cellar, drink is available, yet walk to kitchen gets 1.0
        (probably because kitchen carries destination credit for
        food/company/warmth/safety, or walk was over-credited in childhood), and
        softmax/argmax picks 1.0. Once in the kitchen, cellar gives thirst
        destination credit so walk to cellar gets 1.0—trapping her forever!
      - Fix to test: (a) A movement option's destination credit for need X must
        be strictly discounted (e.g., \gamma \le 0.5\times) relative to actually
        satisfying X in the current room, and suppressed if X is already
        directly satisfiable right where you stand; (b) add a short
        revisit/backtrack penalty on reversing the last room transition (A -> B
        -> A) unless a new goal event arrived.
2.  Why Jon Praises 210–251 Times/Night While Dying (and Zero Brought Drinks):
    Look at the reinforcement loop:
      - "praise" pays a reliable immediate social/company/standing bump every
        time.
      - "ask Pip for a drink" only pays off if Pip actually brings water!
        Because Pip has learned almost no care behavior (10x fewer care acts,
        concerns sitting at noise), Jon’s requests go unfulfilled \implies "ask
        for a drink" extinguishes to near-zero value (0.003–0.011) while
        "praise" wins!
      - Fix to test: Check the reward signal on the carer's side first! Does the
        carer receive an immediate, un-attenuated internal kin-relief signal at
        the moment a visibly thirsty kin receives/drinks brought water? If the
        carer's reward only arrives after a long multi-step delay (or is smaller
        than the effort/opportunity cost of walking + fetching), care can never
        bootstrap—and without reliable care, ask will always extinguish in the
        sick person!

4. Code Seams Audit (Sections 1–7)

1.  rxn.py & reactions.py (Section 1) \to Ideal M6 Port:
      - rxn.py is already structured almost perfectly for Decision 3 / Axiom A6:
        Row separates dH and equilibrium (K(T)) from rate * drivers * gates.
      - Rule for M6: Magic catalysis may only modify rate * drivers (or supply
        an electrochemical redox bias), never dH or equilibrium—guaranteeing A6
        by construction!
      - Action item: Route reactions.py:356-372's Ef / _edit_lump update through
        matter_change (or an explicit deposit-style heat/mass transaction)
        before plugging M6 onto it, so mixed-cell heat capacities and float64
        residuals stay airtight.
2.  layers.py + skinworld.py (Section 2) \to The 1–2 mm Surface Skin Fix:
      - Seeing layers.py (key = (tag << 58) | (id << 3) | face, exact (key,
        dE_J, dC_J_per_K) books!) and heat.py's empty _face_flux seam is great
        news: wiring _face_flux and extending layers.py's face pool (or a
        generalized 1–2 mm exposed-face node alongside skinworld.py) solves both
        resolution-independent fire ignition (Q2) and dense-lime carbonation
        crust (D8) with one existing mechanism!
3.  _tick_end Mixin Risk (Section 3):
      - Having 7 _tick_end definitions where lazylaws.py calls super() last and
        nothing verifies super() calls is an accident waiting to happen. Add a
        lightweight AST/unit test enforcing super()._tick_end() in every mixin
        (just like your matter-change lint!), and build 15d Light and Magic as
        composed subsystems attached to World rather than adding mixin #39 and
        #40.
4.  slowtime.py + quiet.py (Section 4):
      - Action item: Wire slow_residual into ledgers.py before any magic twin
        jumps. For early magic slices (M1–M7), simply have any active magic
        region (magic_busy, or any doorway pair whose rooms aren't in mutual
        equilibrium) return not quiet to quiet.probe until dedicated
        MagicAnnealTwin / DoorwayTwin classes are verified against twinharness.
5.  matter.py & bonds/kernel.py (Section 5):
      - Because collide raises NotImplementedError and hands reject solver-owned
        cells, M1–M3 need an explicit add_body_force(cell_or_eid, F) /
        add_impulse(cell_or_eid, J_imp) port into src/mpm/matter.py and
        src/bonds/kernel.py (just like gravity g), with mechanical work booked
        at the seam. Also, bonds/kernel.py's exact stress rupture r > 1.0
        already gives you the physical threshold for D5 doorway-closure
        resistance against atomic/material bonds!
6.  mindlink.py, senses.py, & scope.py (Section 6):
      - senses.py's event-linked perception records (self._note(pid, ...,
        src=ev)) are tailor-made for magic sense and C30 indirect tells
        (thermometer drift, compass/spark detection, ring-up warning)—no god
        channel needed.
      - Important note on MindConfig.menu = "flat": With a 16-option cap on flat
        menus, adding magic actions (sense, charge, release, maintain, cancel)
        will crowd out survival acts for NPCs (like drink!). Switching to
        scope.py (2-level menus)—or giving magic its own scope—will be important
        before testing learned minds with magic.
7.  lab/magicL/lgt.py & Result R2.1 (Section 7):
      - This excerpt explains why R2.1 saw zero confinement! lgt.py simulates
        classical continuous compact U(1) leapfrog (E continuous real numbers),
        where thermal equipartition destroys confinement and yields continuous
        Yukawa screening (½ρ(-∇² + χ)⁻¹ρ), whereas euclid4d.py (quantum-type
        Wilson loops) confined!
      - To jump to L1 (Quantum Spin Ice / U(1) rotor), don't patch lgt.py's
        continuous leapfrog—keep lgt.py's diagnostics (Gauss residual,
        dispersion, Yukawa, monopoles, Wilson loops) and build L1 with discrete
        integer/half-integer electric flux links obeying the vertex divergence
        rule + plaquette ring-exchange via loop/worldline QMC or GFMC (Banerjee
        et al. 2008; Shannon et al. 2012). That is the exact mathematical leap
        that unlocks true quantized flux tubes and clean phase borders in L2!

Immediate Next 3 High-Leverage Moves:

1.  Add the coarse brick bitmap + version counters in fields.py (to drop the
    idle tick from 21 ms to ~9 ms and reclaim headroom for Body Heat & Gas
    Flow).
2.  Fix Gran's destination-credit loop & test carer kin-reward in mindL6.
3.  Close the two small ledger/seam gaps spotted while preparing this
    (reactions.py through matter_change, and slow_residual in ledgers.py) before
    starting 15c/15d and Magic.

1. What Other Information Would Be Most Beneficial Next?

Given what Reply 1 already uncovered, these five focused pieces of code/data
would give the biggest immediate payoff:

1.  _law_footing (4.9 ms) and the gated-off Body heat code (+15.5 ms): One idle
    standing person currently spends 4.9 ms just on footing, and Body heat costs
    +15.5 ms for the first person. Seeing those two functions would almost
    certainly reveal redundant per-voxel Python loops that can be collapsed
    10x–50x (unlocking Body heat for every world and clearing the way for M2).
2.  The gas flow kernel + matbeam.py (0.6–1.5 s collapse check): Seeing the
    semi-Lagrangian advection/pressure step and how matbeam.py crops structures
    will let us pinpoint how to add subgrid turbulence/wall drag (fixing the 0.6
    m jet and lee eddy), speed up gas flow under its 2–5 ms ceiling, and make
    matbeam.py incremental.
3.  lab/mindL’s action-scoring & reward code (specifically need-by-destination
    and care/kin concerns): We now know what happened in Jon and Gran's traces
    (walk = 1.0 vs drink = 0.0, praise beating ask), so seeing the ~50 lines
    where need-by-destination, concerns, and actor-critic combine into
    probabilities will pinpoint the exact equation causing both failure modes.
4.  heat.py (_face_flux, _law_conduct) and the outdoor climate sky-sink code:
    Since D7 (default climate) and the 1–2 mm surface node (for Q2 fire ignition
    + D8 plaster carbonation) are right at the front of your build queue, seeing
    _face_flux lets us wire layers.py into heat.py cleanly on the first pass.
5.  The M1 (gem fireball) design + the "30 impossible combinations" list from
    magic-records.yaml: Seeing what you already proved impossible (so I don't
    accidentally re-suggest dead ends) and how M1 is scoped ensures M1 doesn't
    introduce temporary beam crutches that get thrown away in M3.

2. What Options / Choices I Would Have Done Differently

Looking across the whole engine, minds, lab, and magic decisions together, here
are the six biggest things I would do differently:

1. Make Decision 4’s "Thermal Hiss & 1% Leftovers" Lazy-Evaluated on Read (Critical Performance Catch!)

In Decision 4, you chose Option (a) ("leftovers at natural size: per-voxel
response value and a thermal hiss noise source").

  - The collision we just uncovered in Section A: Whole-lattice scans (E != 0,
    etc.) already eat half your idle tick. If "warm matter's thermal magic hiss"
    actually injects nonzero magic fluctuations into every warm voxel on every
    tick, no room at 20 °C is ever "magic-quiet"! That breaks your
    exact-skipping windows (_window / sleep_regions) and violates Magic Gate 8
    ("an idle world pays almost nothing").
  - What I’d do differently: Keep all the physics of Decision 4(a), but compute
    thermal hiss and 1% grain noise lazily on demand—only inside senses /
    _law_perceive when a magic sensor/mind actually samples a cell, or along an
    active spell ray! Never materialize background hiss across idle voxels.

2. Reorder Magic Slices M1–M3 (and Avoid Another Crutch)

You currently have 109 crutches in switches.py. Right now your slice plan is: M1
(gem fireball) -> M2 (body spark) -> M3 (waves/pulses/sensing).

  - The problem: Doing a fireball (M1) before wave propagation (M3) forces M1 to
    write a fake stand-in trigger/beam stub, and M2 tests "1 MJ warms a 70 kg
    body by 4 °C" while Body heat is still gated off!
  - What I’d do differently:
    1.  Make M1 a contact-only gem ignition (no distance projection yet: ring-up
        tell + magic store + waste heat + fire handoff right on the gem's
        adjacent cells). Zero throwaway beam code!
    2.  Do M3 (near-field + ray pulses + sensing) second, so distance projection
        is real from day one.
    3.  Do M2 (body spark) third, after Body heat is fast enough to turn ON
        everywhere.

3. Drop (or Defer) Sector (c) Crystal Hardening and L5 Doorway Surgery from lab/magicL

Right now lab/magicL has 7 stages (L1–L7), including L4 (crystal work-hardening)
and L5 (prove stable handle surgery + linearized gravity around it).

  - What I’d do differently:
      - For D1: Stick with 2 sectors (Gauge + Chiral) initially—because tangled
        chiral knots/disclinations already give local jamming/stiffening that
        heals when relaxed! Only add a separate 3rd Crystal sector (L4 + sparse
        scar arrays) after Tier 1–2 magic is running, if test cases genuinely
        miss permanent metallic space-scarring.
      - For D5 (L5): Keep M7 Doorways in the engine as your clean ghost-cell
        adjacency seam, but don't gate magic on proving topological lattice
        handle-surgery + gravity in lab/magicL (L5–L6) first. Treat L5 and L6 as
        analytical checks/specifications rather than multi-month lattice
        research gates.
      - One D5 balance tweak: Consider adding a tiny flux/maintenance drag or
        \log(\text{distance}) baseline upkeep on permanently open city-to-city
        doorways. Right now a fixed 5 cm throat with zero ongoing distance cost
        makes permanent worldwide transit networks completely free once carried.

4. Fix Gas Flow & Brick Caching Before Building Wave 15e or M7

In Section 9, Gas flow is still gated OFF (causing 4 fire calibrations to fail),
yet Wave 15e plans fuel vapour, flash points, room pressure, and smell on the
gas carrier, and M7 expects pressure winds (C144).

  - What I’d do differently: Before adding 15c–15e complexity, prioritize (a)
    the brick occupancy bitmap + version counters (dropping idle ticks from 21
    ms to ~9 ms), (b) compiling gas flow + adding Smagorinsky/wall drag so it
    turns ON permanently, and (c) retiring the gas stand-in crutches so 15e and
    M7 build on real physics rather than stand-ins.

5. Don’t Gate Playable Voxel MVP & Early Magic Behind Every Physiological Detail (15c–16b)

Look at your build order in Section 9: batch 3 follow-up -> D7/smithing ->
healing -> 15c (full articulated skeleton, rods, heart, perfusion,
pharmacokinetics) -> 15d (4-band light, aurora, touch/pain) -> 15e (gas fire,
smell) -> 16a (primitive actions) -> 16b (knowledge/plan cache) -> THEN Magic &
Voxel MVP.

  - The risk: That is 7 huge simulation waves before you ever play one voxel
    scene or test magic in src/voxel—while mindL is still failing in lab/world2
    (0.267 vs 0.019 deaths) and switches.py already carries 109 crutches!
  - What I’d do differently:
      - Split 15c so material unification + XPBD rods land first (unblocking
        broken stone/tree MPM), while heart perfusion & pharmacokinetics move
        behind the Playable Voxel MVP.
      - Pull a minimal 1-room Voxel Playable MVP + M1 contact gem much earlier
        in the schedule, and flip MindConfig.menu default to "scope" now so
        mindL develops against the real scoped menu structure it will eventually
        need for magic.

6. Put L3–L4 in lab/magicL on Classical PDEs / Langevin From Day One

Right now Section 11.4 treats L1–L4 as one sequential quantum lattice track,
noting only at the end that fermions have a sign problem. Actually, chiral twist
terms (L3) also trigger a sign problem in Euclidean/GFMC QMC.

  - What I’d do differently: Explicitly split lab/magicL into two clean tools:
    1.  Discrete-flux loop QMC (L1–L2) for quantized photons, double-gauge
        mixing, charge-2 confinement, and monopoles;
    2.  3D Phase-Field Crystal / Chiral Langevin PDE (L3–L4) for knot stability
        (40–43 kT), pitch switching, and yield thresholds. Trying to do both
        inside one quantum Monte Carlo code will burn months unnecessarily.
