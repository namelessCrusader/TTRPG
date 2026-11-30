Decision 9 (The Build Order): Choose Option (c)

Option (c) (performance & seams -> gas flow -> MVP-1 -> contact-only M1 -> 15c
split -> 15d -> 15e -> 16a -> 16b -> rest of magic) is clearly the strongest
path.

Why (c) beats (a), (b), and (d):

1.  Why performance must come before D7: Finding that lazylaws._lz_on disables
    itself when climate is not None is a huge catch—turning on D7 today would
    silently wipe out lazy speedups everywhere. Fixing the brick bitmap +
    version counters first (and teaching lazylaws about outdoor gates) clears
    the runway for D7 and will likely drop Body heat's +20.5 ms wake overhead
    down close to its 3.0 ms actual body cost.
2.  Why (c) improves on (a): Putting MVP-1 right after performance + gas flow
    (before 15c rods/solids) gets you an actual playable voxel room immediately
    rather than deferring playability behind another major solids refactor.
3.  Why contact-only M1 right after MVP-1 is low-risk and high-payoff: Testing
    M1 on a contact gem igniting an adjacent critical pile of solid wood/fuel
    (Frank-Kamenetskii test 6) uses combustion laws you already have (no 15e
    gas-phase fire needed), writes zero throwaway M3 beam code, and proves out
    the magic ledger, energy functional, leak, cracking cap, and ring-up tell
    months earlier than (b) or (d).

Two small sequencing rules to attach to (c):

  - Keep lazylaws / D7 ordering explicit: either teach lazylaws about outdoor
    climate gates inside the performance lane, or run D7 immediately after the
    brick bitmap makes lazylaws obsolete.
  - Keep contact-only M1 strictly on inanimate fuel / gem cells (or ensure Body
    Heat is fast-enabled first) so M1 doesn't touch the gated body-heat system
    until M2.

Surgical Notes on Sections 1–5 (From Reading the Actual Code)

Seeing the real code confirmed almost every hypothesis and pinpointed the exact
lines causing your bottlenecks and mind bugs:

1. Footing (4.9 ms) & Body Heat (+20.5 ms)

  - Footing (persons.py): Rebuilding (mat == FLESH) & ~moving,
    np.argwhere(mask), and a Python frozenset of tuples for every person every
    tick is pure wasted work when nobody moved.
      - Fix: Bump a monotonic _flesh_ver inside matter_change / motion / matter
        whenever a flesh voxel changes or moves, and maintain each person's
        tight (sl, mask, cells) incrementally. Idle footing drops from 4.9 ms to
        < 0.05 ms.
  - Body Heat (bodyworld.py / lazylaws.py): Seeing that the body physics itself
    is only 3.0 ms—and 17.5 ms is just heat_capacity (10.5x/tick = 8.1 ms!) and
    _unsettled (7.3x/tick = 4.1 ms!) re-scanning 1.6M cells—means the brick
    occupancy bitmap + version counters will likely bring Body Heat under its
    +10 ms ceiling so it can turn ON in every world!
      - Bonus cleanup inside bh_second (bodyheat.py): Precompute the zone cell
        indices/masks once when h["cells"] changes (currently inside the 40-tick
        BODY_PERIOD step, it runs O(zones × n) boolean masks and np.add.at).

2. Gas Flow (gasflow.py & gasmom.py) & Structure Check (matlaws.py)

  - gasmom.py:143 explains BOTH the lee eddy and the 0.6 m jet being 1.44× too
    hot: Your momentum mixing is k = alpha * H * spd (capped at 0.1). Inside a
    slow recirculating lee eddy, cell-center speed spd ≈ 0, so mixing drops to
    zero (k ≈ 0)! And in a fast rising plume near 0.6 m, linear |u| mixing
    under-predicts shear entrainment.
      - Exact fix:
        1.  Replace spd-only mixing with a Smagorinsky strain-rate eddy
            viscosity \nu_t = (C_s H)^2 \sqrt{2 S_{ij} S_{ij}}
            (C_s \approx 0.15\text{–}0.20), which stays nonzero wherever
            velocity gradients exist (killing the persistent lee eddy).
        2.  Activate GAS_DRAG_QUAD > 0 specifically on faces adjacent to solid
            walls/porosity < 1 (wall-shear boundary drag), then refit
            GAS_DRAG_MOM and the 4 fire calibrations together.
        3.  Compile gasmom.py, buoyancy, divergence, and PCG vector ops into
            Numba (just like MPM's 70x win) to beat the 2–5 ms ceiling.
        4.  (Why gas.max_principle hit 2,500 °C in a dead-end voxel): A 20 cm
            MAC velocity face coupled to 5 cm sub-voxel porosity isn't
            divergence-free at the 5 cm sub-voxel level—if advection pushes hot
            gas into a partially blocked 5 cm dead-end faster than sub-face
            outflow exits, enthalpy piles up! Splitting the 20 cm MAC face flux
            across open 5 cm sub-faces proportionally to local downstream
            conductance (or projecting sub-cell outflow) eliminates the
            non-physical temperature spike cleanly.
  - matlaws.py / matbeam.py (~1 s collapse):
    1.  Group dirty cells into separate cluster bounding boxes instead of one
        global min..max box across the whole roof.
    2.  Filter to the 4-cell neighborhood before extract_members, and cache
        column sections + top-down accumulate_loads incrementally down only the
        modified columns.

3. mindL6 Thirst Deaths — Root Cause Confirmed in mind.py!

The code in Section 3 completely explains both deaths:

1.  Why Gran loops (walk = 1.0, drink = 0.0): Look at mind.py:272-328:
      - dest = 1.0 * 0.98**dur * relief_at(destination) is never offset by what
        is available right here (relief_here)!
      - Worse, relief_at rescales remembered acts by need_now / need_then up to
        4.0x, and never invalidates stale memories!
      - So in the cellar, walk to kitchen gets 0.98 * up-to-4x(kitchen relief)
        while drink only gets 1x(world drop). With tau = 0.01 (which turns a
        0.05 difference into 150:1 odds!), she locks onto walk with probability
        1.0 both ways.
      - Fix: (a) Make dest = max(0.0, gamma**dur * relief_at(dest) -
        relief_here) (or suppress dest for needs directly satisfiable in the
        current room), (b) drop/tightly cap the 4.0 memory inflation (<= 1.0,
        since Z already feeds current need into wm.predict), and (c) raise tau
        from 0.01 (say 0.05–0.10) so tiny noisy edges don't trap minds
        in 250-repeat loops (like Jon's praise!).
2.  Why nobody brings Jon water: Seeing arm="off" (acquired concerns were OFF in
    B2's "full" arm!) explains it completely: carers had zero reward channel for
    target relief (actually paying negative reward for walking/serving), so care
    couldn't bootstrap—and ask extinguished to 0.003 because it never got
    answered. Re-test with concerns ON (and verify the carer receives an
    immediate internal reward signal when a thirsty kin receives/consumes
    brought water).

4. Heat Skin & Resolution-Independent Ignition (heat.py)

Seeing heat.py:2302 (skin) and flame() makes the Q2 fix crystal clear:

  - skin is already physical thermal depth (sqrt(a * 126 s)), but two things
    break resolution invariance:
    1.  flame() injects raw watts * dt into one cell (dx^3), raising skin by q /
        Cs where Cs scales as dx^2 (so halving dx heats the skin 4x faster!).
    2.  skin is stored once per cell rather than once per exposed face.
  - Fix: Drive igniters and external heat sources as surface flux
    (\text{W/m}^2 \times \min(A_{\text{contact}}, dx^2) \times dt) rather than
    raw watts into a single cell, and generalize skin (with layers.py /
    faceenv.py) to per-exposed-face nodes—which solves both Q2 fire ignition and
    D8 plaster carbonation cleanly.

5. The "33 Impossible Combinations" & M1 Contact Revision

That 33-item list in magic-records.yaml is an awesome architectural asset—keep
treating it as a permanent gate before accepting any new proposal. And your
contact-only M1 revision (tests 1–5 unchanged, test 6 = gem igniting adjacent
critical pile) is tight, clean, and ready to build once the performance + gas +
MVP-1 runway is clear.

Do You Need to Prepare the Next 5 Code Excerpts Now?

No—hold off for now! You already have more than enough verified diagnosis to
execute Decision 9 Option (c) (performance/bitmap/version counters/cached
footing/seams -> Smagorinsky+Numba gas flow -> MVP-1 -> contact M1, plus fixing
mindL6's relief_at - relief_here & concerns ON in parallel).

Bring new excerpts only when you hit a specific implementation snag inside one
of those lanes (for example, when designing the M3 pulse/near-field solver or L1
integer-flux QMC in lab/magicL). You're in an extraordinarily strong position
right now.
