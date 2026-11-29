First, let’s acknowledge what you have actually built here: 83,528 lines, 5,188
passing tests, float64 energy closure, a 27-term write-linted ledger, a 208-row
switch ledger, bit/fact goldens, a convergence harness, and an adversarial
verifier. That engineering discipline is rare even in commercial simulation
codebases. Most of your architecture—especially "model the cause, not the case,"
keeping data out of code, zero-magic golden isolation, and the sceptical
verifier—is genuinely first-rate.

Below is my candid review: (1) Decision 8, (2) the biggest
architectural/performance risks and what I would do differently, (3) direct
answers to all 11 questions in Section 12, (4) the exact domains/literature to
look at, and (5) what extra context would help most next.

1. Decision 8 (Plaster Carbonation): Pick Option (a) — With One Subgrid Check

Option (a) (merge into the pore-diffusion law and delete the surface law)
is 100% the right call. Real lime carbonation is \text{CO}_2 pore diffusion +
reaction + pore-clogging self-passivation (x \propto \sqrt{t}), so dense lime
naturally forms a thin limestone skin and stalls without any artificial porosity
threshold.

  - One subtle catch to check: In dense lime, that passivating limestone skin is
    only 1–2 mm thick—much thinner than a 5 cm voxel! If the pore law averages
    porosity uniformly across a whole 5 cm cell, dense lime might take too long
    to seal its outer face. Make sure your pore law tracks the thin surface
    layer / 1D sub-cell penetration depth on exposed faces (see Q2 below—the
    exact same trick fixes fire ignition!).

2. What I Would Do Differently (Top 5 Risks & Optimizations)

A. Performance & Scaling Is Already at Its Ceiling (26.0 ms > 25 ms)

Look closely at Section 7 and Section 9:

  - An idle person in a 1.6M-cell world already takes 26.0 ms/tick—above your 25
    ms real-time budget before you even turn on Body heat (+15.5 ms), Gas flow
    (+6.4 ms), 15d Light, 15c Articulated bodies, or Magic!
  - And a felled tree in MPM takes 6.1 seconds/tick (244x slower than real
    time), while the serial test suite takes 62 minutes.

What to do differently:

1.  Apply your MPM lesson to dense grid solvers: Compiling MPM took a 400k grid
    from 143 ms down to 2 ms (70x faster). Moving gas flow,
    conduction/radiation, and magic fields out of Python/NumPy stage loops into
    fused Numba/Taichi kernels is likely the single fastest way to pull Body
    heat and Gas flow under their ms ceilings without turning off laws.
2.  Sparse active blocks instead of 1.6M dense arrays: Even with sleep windows,
    dense 3D float64 allocations over 1.6M cells hurt cache locality. As you
    plan the regional world-size interface, consider chunked sparse blocks
    (e.g., 16^3 active bricks, OpenVDB-style) for fields that are zero almost
    everywhere (smoke, fluid, magic scars, \Phi borders).
3.  Parallelize the test suite (pytest-xdist): 62 minutes under a single lock
    will slowly strangle iteration speed once 15c–16b and Magic land.

B. Stop Growing the "38 Mixins Shadowing 35 Names" Inheritance Chain

Right now World is one class with 38 mixins and 35 shadowed method names, and
World.step runs 18 sequential hand-ordered stages.

  - Why this is dangerous right before 15c–16b + Magic: 35 shadowed names means
    subtle Python MRO (Method Resolution Order) coupling—adding Magic or Light
    mixins can silently break or skip a parent hook.
  - What to do differently: Keep World as the facade if you must, but build new
    domains (15d Light, 16a/b, Magic) as explicit composed subsystem objects
    talking to World through narrow typed interfaces (the way src/mind is
    cleanly isolated!), rather than adding more mixins to World.

C. Diagnose the mindL6 B2 Thirst Paradox Before Tuning More Childhood

Look closely at 10.3 (mindL6 B2):

"The learned minds drink more often than the rules (8–13 against 4.8 times a
night), yet still deplete, and they make about ten times fewer care acts... The
cause is the mind, not the world."

Think mechanically about how an agent can drink twice as often as the rules and
still die of thirst:

1.  Goal-chattering / Micro-dosing: Without action persistence (hysteresis),
    when two drives cross near threshold, the agent takes a sip or starts toward
    water, switches to safety/rest/wealth a tick later, burns exertion walking
    back and forth, and never finishes refilling its reserve!
2.  Failed or empty drink acts / Delayed credit: If drink is picked when no
    water is in reach (or from a dry cup), or if caring for kin in a 16-option
    two-level menu has rewards delayed by 20–50 steps, model-free
    actor-critic/eligibility traces drown in noise.

  - What to check first: Log a trace of one fatal night for the full mind: did
    drink fail preconditions, give tiny water per act, or get interrupted? And
    consider using the mind's world model explicitly for short 3–5 step rollouts
    (model-based planning / Active Inference) plus commitment hysteresis rather
    than pure model-free actor-critic!

D. De-Risk lab/magicL (L2–L6) So It Doesn't Stall Magic For Years

Your Level 0–2 structure is awesome, and L1 (U(1) Quantum Spin Ice QMC,
following Shannon et al. 2012) is completely solid—it cleanly produces emergent
Maxwell photons and monopoles without a fermion sign problem.

  - Where the lab plan gets over-ambitious:
      - L2–L3 (QMC sign problem trap): Adding chiral twist terms (L3), Berry
        phases, or off-diagonal couplings to Euclidean QMC breaks sign-free
        Monte Carlo. Don't spend months trying to force L3/L4 through QMC! Run
        L1–L2 (pure bosonic double-U(1)/charge-2) with QMC, and switch to
        classical/semiclassical Langevin dynamics or Phase-Field Crystal PDEs
        for L3 (chiral knots) and L4 (yield-hardening)!
      - L5–L6 (Handle surgery & Gu–Wen gravity): Treat L5 (surgery move) and L6
        (weak-field gravity) via small-cluster exact checks + analytical
        derivation, not full 3D quantum simulation.

E. Watch M2's Dependency on Gated-Off Body Heat

Notice Section 9 lists Body heat as OFF (costing +15.5 ms vs. +10 ms ceiling),
yet Section 11.5 lists M2: "1 MJ warms a 70 kg body about 4 °C." Make sure M2's
thermal test uses a unified fast per-person heat pool (which probably shouldn't
take 15.5 ms per person in compiled code!) rather than branching around a
gated-off body-heat module.

3. Direct Answers to Your 11 Reviewer Questions (Section 12)

Engine (Q1–Q5)

1.  Gas flow & Lee eddy:
      - Yes, refit the burn law to the real gas flow—keeping fire calibrations
        that were fitted to a broken eddy-conductivity stand-in guarantees
        failure when real advection turns on.
      - For the 0.6 m ceiling jet (1.44\times too hot) and lee eddy:
        semi-Lagrangian advection on 5 cm cells lacks subgrid turbulent mixing
        near the plume and boundary-layer drag at walls. Adding a Smagorinsky
        subgrid eddy-viscosity + a wall-shear/log-law drag term (standard in
        NIST's Fire Dynamics Simulator, FDS) fixes both the lee eddy and
        excessive near-source ceiling heat. Also compile the
        advection/projection kernel with Numba/Taichi to beat the 2–5 ms
        ceiling.
2.  Resolution-independent ignition on a 5 cm, 25 ms grid:
      - Heating a whole 5 cm block of wood (125\text{ cm}^3) takes orders of
        magnitude too much heat compared to charring a real 1–2 mm surface skin.
      - Cleanest fix: Track a 1D subgrid thermally-thick surface node
        (T_{\text{surf}}, ~1–2 mm effective thickness) on air-exposed solid
        faces (the exact standard method in fire engineering / FDS). Surface
        ignition then occurs at the true physical timescale independent of
        whether the bulk voxel is 5 cm or 10 cm—and the exact same subgrid face
        thickness solves Decision 8's dense-lime crust!
3.  Stiff slender things on rods (XPBD / implicit bonds) + MPM for soft matter:
      - 100% sound. Real-stiffness wood (E \sim 10\text{ GPa}) at 5 cm
        explicitly requires \sim 2{,}000+ substeps per 25 ms tick. Moving beams,
        trees, ropes, and skeletons onto Cosserat rods / XPBD or implicit
        constraint solvers while keeping MPM for compliant/granular/shattered
        bulk matter is industry best practice.
4.  Float64 conservation vs. integer quanta:
      - Float64 is plenty. It gives \sim 10^{-16} relative precision per
        step—even 10^7 ticks drift by less than 10^{-10}, whereas integer quanta
        create nasty rounding stalls on slow diffusive fluxes (Fick/pore
        carbonation). Just use compensated (Kahan) summation or delta buffers
        anywhere tiny fluxes (10^{-9}) are repeatedly added to huge pools
        (10^9).
5.  Light & radiation (15d: 4 SW + 2 LW bands, shared patches):
      - Band count is great (e.g., R, G, B + NIR for 4 shortwave bands gives
        true colored shadows/chlorophyll/heating, plus 2 thermal LW bands for
        glass/greenhouse effects).
      - Cost warning: Patch-to-patch radiosity view factors scale quadratically
        unless carefully clustered. Use hierarchical patch clustering /
        hemisphere Monte Carlo ray probes with temporal caching (recompute view
        factors only inside dirty chunks when geometry changes).

Magic (Q6–Q11)

6.  Two exchange-symmetric U(1) branches on one rotor lattice:
      - Yes, they coexist stably in the Coulomb phase as long as cross-branch
        plaquette coupling isn't pushed so high that it triggers a joint
        magnetic/"squiggle" ordering transition (as seen in QSI phase diagrams).
      - With unequal low-energy matter, radiative loop corrections split the
        speeds by roughly
        \frac{g^2}{16\pi^2}\ln(\Lambda/m) \sim 10^{-4}\text{–}10^{-3},
        completely invisible at your 5 cm / 25 ms engine resolution (where
        massless waves are quasi-static / ray-marched anyway!).
7.  Is a 10-constant export enough, or curves?
      - Export curves/tables for nonlinear transitions, scalars for linear
        couplings. Specifically: you'll want curves/surfaces for the \Phi
        pairing threshold \mu^2(T, \rho, \text{twist}), the plastic
        yield–hardening–annealing curve, and air/material dispersion &
        absorption spectra; scalars are fine for
        \epsilon, g_M, m_\chi, \omega_0.
8.  Slice order (M1–M7):
      - Starting with M1 (gem fireball) as a narrow end-to-end smoke test of the
        ledger, ring-up, waste heat, and fire handoff is great—just avoid
        throwing away M1's pulse/propagation code when M3 lands (build M1 on top
        of a minimal stub of M3's ray/near-field port, and watch M2's thermal
        reliance on the gated-off Body Heat module!).
9.  Coarse-graining / GENERIC degeneracy conditions across seams:
      - Watch your sequential splitting in World.step! Magic catalysis (M6) and
        doorways (M7) couple multiple domains tightly. Splitting "magic field
        update" and "reaction heat release" and "doorway gravity toll" across
        distant stages of World.step breaks GENERIC's degeneracy condition
        (M\,\delta E = 0) and introduces spurious energy/entropy drift at stiff
        boundaries. Group strongly coupled actors into Strang-split or locally
        coupled substeps (e.g., chemistry + local magic field + local thermal
        pool solved together).
10. Local lattice move for handle surgery (L5):
      - Yes: on a 3D cubic/dual cell complex or triangulated mesh, it is a
        3D 0-surgery / 1-handle attachment (excise two small dual-balls
        B^3_1, B^3_2 inside adjacent rings and identify/stitch their S^2
        boundaries via a short cylindrical link collar S^2 \times I), followed
        by local Pachner / edge-flip moves along the rim as the mouth glides
        (like a Volterra dislocation loop gliding through a crystal). Note that
        in a fixed cubic lattice, the collar rim naturally carries lattice
        curvature/disclination defects—giving you the rim's physical tension and
        drag!
11. Automated early warnings for G1 violations beyond per-tick ΔE = 0: Add these
    four physics invariants to your test suite:
    1.  Clausius–Duhem / Total Entropy Monotonicity
        (\Delta S_{\text{tot}} \ge 0) in isolated adiabatic runs (catches
        Maxwell's Demon / 2nd-law leaks that still conserve energy!).
    2.  Equilibrium Null-Flux / Onsager Test: Uniform resting matter (granite,
        water, air, closed-loop doorway between identical rooms at equal T) must
        produce zero net drift, force, or chemistry forever.
    3.  Closed-Cycle Work Test: Automatically transport a test mass/charge
        around closed loops (through a doorway, catalytic vat, and hardened
        scar); net extracted work minus spent fuel must be \le 0.
    4.  Half-Timestep Seam Audit: Run coupled Magic + Fire/Chemistry scenes at
        dt = 25 ms vs. dt = 5 ms; large divergence exposes operator-splitting
        bugs immediately.

4. Domains & Literature to Consult for Specific Fixes

  - Gas Flow, Lee Eddy & Subgrid Ignition (Q1, Q2, D8): NIST Fire Dynamics
    Simulator (FDS) Technical Reference Guide (McGrattan et al.) — specifically
    Smagorinsky LES viscosity, wall boundary-layer drag, and 1D thermally-thick
    subgrid surface pyrolysis.
  - Stiff Rods & Skeletons (Q3): Macklin, Müller, & Chentanez (2016), "XPBD:
    Position-Based Simulation of Compliant Constrained Dynamics"; Kugelstadt &
    Schömer (2016), "Position and orientation based Cosserat rods."
  - Learned Minds (mindL6 thirst failure): Sutton, Precup, & Singh (1999) on
    Hierarchical RL / Options (temporal abstraction & goal persistence); Active
    Inference / Expected Free Energy (Friston / Pezzulo) for using an internal
    world model to plan multi-step homeostatic trajectories before crisis.
  - QSI / Magic Lab (L1–L4): Shannon et al. (2012, Phys. Rev. Lett. 108, 067204)
    for sign-free L1 U(1) quantum spin ice; Phase-Field Crystal / Langevin TDGL
    for L3–L4 to avoid the QMC sign problem.
  - Engine Architecture: Sparse block grids (NanoVDB/OpenVDB spatial hashing
    patterns) + Numba/Taichi kernel fusion for the 1.6M-cell latency ceiling.

5. What Specific Extra Context Would Help Most Next?

If you want to dig into any of the active bottlenecks next, the four most
high-leverage pieces of context to share would be:

1.  A single fatal-night trace from mindL6 (showing the full mind's reserve,
    water location, chosen acts, and urgency values) to pinpoint why it
    drinks 8–13 times yet still dies of thirst.
2.  A quick profiler breakdown of the 26.0 ms idle person (1.6M cells)—how much
    is dense NumPy overhead vs. mixin dispatch vs. perception/body heat?
3.  The exact lab/magicL lattice Hamiltonian / code you already have, so we can
    check the L1 \to L2 extension concretely.
4.  Where in World.step's 18-step tick you plan to slot M1–M7 relative to
    Ignition (7), Conduction (8), Burning (10), and Chemistry (15).
 

Seeing short 20–50 line
pseudocode slices (or schema definitions) of six specific seams in src/voxel
would immediately take my feedback from general physics/architecture advice to
exact, surgical guidance for 15c–16b and M1–M7:

1. rxn.py + ledgers.py (deposit() and the Matter-Change Gate)

  - Why it helps: This is the heart of Axiom A3 / G1 ("every joule booked") and
    where Magic Chemistry (M6 / D3) and Waste Heat (M1) have to plug in cleanly.
  - What I’d look for: How a reaction row currently specifies activation
    thresholds, enthalpy release, and deposit() calls, and how the write-linting
    / one-flow rule works. That lets me design the exact GENERIC-safe catalytic
    & thermal port so magic never trips a Second-Law or ledger bug.

2. The Voxel State Layout + matrec.py + thin surface layers

  - Why it helps: Wave 15c is unifying material numbers across Lattice, Bonds,
    and MPM—and reserving zero-default per-voxel magic fields, while performance
    on 1.6M cells is already at 26.0 ms.
  - What I’d look for: The exact array shapes/dtypes on World, one sample row of
    matrec.py, and how thin surface layers (soot/dew/skin) store per-face or
    per-cell data. Seeing this tells me right away:
      - Whether our 1D subgrid surface-skin fix (for both resolution-independent
        fire ignition Q2 and dense-lime carbonation D8) drops cleanly into your
        existing thin surface layers;
      - How to pack magic’s sparse fields without hurting cache performance on
        the 1.6M-cell grid.

3. World.step + One Shadowed Mixin Example + Exact-Skip Windows

  - Why it helps: With 38 mixins shadowing 35 names and 18 sequential stages in
    World.step, knowing how mixins chain (super() hooks vs. state flags) and how
    hot window / sleep regions guard dirty boxes is huge.
  - What I’d look for: The actual 18-step World.step body and one representative
    shadowed method (plus how skip_quiet defines dirty bounding boxes). That
    lets us design clean subsystem composition for 15d Light and M1–M7 without
    deepening the mixin tangle—and ensure magic’s "idle world pays almost
    nothing" gate works cleanly with your skip windows.

4. The Twin Protocol & Slow-Time Night-Skip Interface

  - Why it helps: Night skips and slow-time jumps are a superpower of your
    engine, but magic adds tricky long-lived objects: open doorways venting
    air/heat (C144), annealing scars (D1), charging/decaying knots, and
    continuous metabolic CISS/ley flows.
  - What I’d look for: The interface/contract for a Twin (how it fast-forwards
    and how the quiet detector hashes state). Seeing that lets us make sure
    magic knots, scars, and doorways jump across hours of game time cleanly
    without drifting out of energy conservation or breaking the quiet detector.

5. The World ↔ MPM ↔ Bonds Force/Momentum Handoff

  - Why it helps: Magic pushes on matter (telekinesis/blast M1, doorway closure
    pinching against bond strength D5, breaking/shattering), and Wave 15c is
    moving stiff rods onto XPBD/implicit bonds.
  - What I’d look for: How World extracts cells into MPM (step 2), transfers
    forces/grips (step 5), and writes particles back (step 6), plus how
    src/bonds registers with both. That prevents double-counting forces or
    leaking momentum when magic pushes a body made of lattice + bonds + MPM!

6. mindlink.py + perception Records + Menu Builder (src/mind)

  - Why it helps: Because of your "Who looked?" rule (no god channel) and
    ring-up/aim-lock tells (D6), magic only becomes playable—and learnable by
    mindL NPCs—if minds perceive precursors and select magic actions through the
    exact same perception/menu pipeline.
  - What I’d look for: How a field (like temperature, smoke, or sound) gets
    sampled into a Perception record and turned into a two-level menu row (<= 16
    options). That lets us design magic sensing, C30 thermometer/ley discovery,
    and dodge reflexes cleanly inside your existing src/mind contract—and might
    even expose why mindL6 agents fail to finish drinking!

If you want to share just 1 or 2 of those first (for example, World.step +
rxn.py/ledgers.py, or mindlink.py + the mindL6 drink loop), that alone will give
us plenty to work with cleanly!
