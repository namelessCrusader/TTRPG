Short answer: Look closely at what each option actually does, and you’ll notice
something surprising—this isn’t really a balanced choice, and you definitely
shouldn't spend lab time building both right now.

Your own earlier axioms already force Option A (Charge-2 threads), because
Option B (Alice threads) silently collides with three of MARK1’s core pillars.

Here is why.

1. Three Hidden Collisions Inside "Alice Threads" (Option B)

Option B sounds wildly creative on paper—Cheshire vaults! Flipping a curse's
sign by walking it around a loop!—but real-world physics ("Alice
electrodynamics," studied by Schwarz, Preskill, Alford, and Bais) comes with
three major catches your summary didn't flag:

1.  Alice threads don't give you Meissner dead-zone borders! In a pure Alice
    phase, an \text{SU}(2) or \text{SO}(3) symmetry breaks down to
    O(2) \cong \text{U}(1) \rtimes \mathbb{Z}_2. Notice that the \text{U}(1)
    magic field is still unbroken—it travels freely everywhere! You get weird
    sign-flipping strings, not superconducting flux expulsion. If you try to add
    pair condensation on top to force sharp dead-zone borders, the non-local
    electric "Cheshire charge" gets screened and the Alice strings tangle into
    complex non-abelian flux tubes.
2.  Alice threads break your link to ordinary electricity (Kinetic Mixing
    \epsilon)! In your H3 spec, lightning, nerves, and copper coils couple to
    magic because magic charge conjugation C_M is not an exact symmetry,
    allowing linear mixing \epsilon F_{\mu\nu} M^{\mu\nu}.
      - Alice threads require C_M (B_\mu \to -B_\mu) to be an exact local gauge
        symmetry.
      - Think about what happens if you walk a magic field around an Alice loop
        so M_{\mu\nu} flips sign (M \to -M), while ordinary electromagnetism
        F_{\mu\nu} does not flip sign (otherwise protons would turn into
        antiprotons!). Then \epsilon F_{\mu\nu} M^{\mu\nu} isn't even
        mathematically consistent around the loop.
      - Breaking C_M with kinetic mixing means Alice strings can no longer exist
        freely—every Alice loop gets trapped at the edge of a massive domain
        wall stretching across space.
3.  They wreck 5 cm voxel bookkeeping (and destabilize monopoles): In a
    classical voxel engine, you want each cell to store clean local quantities
    (charge density \rho_M, field \mathbf{E}_M, \mathbf{B}_M). With Alice
    threads, "is this charge + or -?" depends on which path around loops you
    took to measure it—requiring global branch cuts or path-history tracking
    across the grid. Worse, ordinary monopoles in Alice electrodynamics can
    spontaneously destabilize and inflate into Alice rings.

2. Is This Choice Needed? (And How It Fits Your Bottom-Up Plan)

No—not as a dramatic fork, and not right now:

1.  In your current H3 / top-down design: You don't have a real dilemma. You
    need sharp dead-zone borders (R0 T10), linear EM coupling for
    brains/coils/lightning (Q5.1), and clean voxel charge conservation. Only
    Option A (Charge-2 threads) satisfies those.
2.  In your bottom-up Choice-A workflow: You shouldn't be picking thread types
    off a menu at all before building your Level-0 rotor/string-net model! Once
    you build the minimal Level-0 Hamiltonian in lab/magicL, the emergent
    threads follow from whatever symmetry-breaking pattern Level 0 prefers.
3.  Avoid Option (c) ("build both in the lab now"): That is pure scope creep.
    You already have Decision 1 (sectors / Level-0 unification) and Tier-1
    field/matter coupling to nail down. Building a full non-abelian Alice
    electrodynamics lattice simulation in parallel right now will split your
    focus for almost no immediate return.

(One quick sanity check on Option A's wording:) Notice Option A mentions "its
quantum phase flips (Aharonov–Bohm)... so a thread can be sensed from a
distance." Keep in mind that in your classical 5 cm engine, single carried
particles don't carry a macroscopic quantum wavefunction—waves do! So in the
engine, this manifests cleanly as wave interference (a magic wave beam splitting
around a thread cancels destructively on the far side), which works smoothly
with ray-marched phase pulses.

3. Wait—What If You Still Love the "Walk Around a Thread to Flip Something" Magic?

Here is a neat workaround: you can get almost all the cool gameplay of
"mirror/inversion loops" without gauged Alice electrodynamics!

If you keep the Chiral / Orientational sector from Decision 1
(liquid-crystal-like directional arrows/twists), ordinary uniaxial liquid
crystals naturally have half-integer disclination loops where the local
alignment arrow flips head-to-tail (\hat{\mathbf{n}} \to -\hat{\mathbf{n}}) when
you walk around the loop—without flipping the global +/- charge of the gauge
sector!

  - That gives you polarization-flipping / chirality-inverting loops (walk a
    helical or polarized spell around a loop and its handedness/polarity
    inverts!) while keeping +/- charge globally unambiguous and keeping your
    electromagnetic coupling \epsilon 100% intact.

Verdict on Options (a), (b), and (c)

  - Pick Option (a) [Charge-2 default] — with one edit: Lock in Charge-2 threads
    cleanly, but drop the requirement to "build Alice threads in the lab now."
    Treat Alice threads (or safer chiral-inversion loops) as a possible future
    regional/pack idea only after your core Charge-2 + Level-0 foundation is
    running and verified.
  - Reject (b) (breaks EM mixing, dead zones, and voxel simplicity).
  - Reject (c) (unnecessary distraction right now).
