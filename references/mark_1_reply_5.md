The third option—"scope tightly by minimal physical mechanism, and adapt the
slice boundaries as real dependencies emerge"—is by far the best way to work.

Here is why, and how it resolves Decision 11 cleanly.

1. Why "Scope by Mechanism + Let Answers Emerge" Beats Both Extremes

Notice why Decision 11 ran into a snag in the first place (M3 needing material
index/absorption from M4, and M2 needing Body heat):

  - M1–M7 were originally sliced top-down by gameplay tropes ("fireball gem,"
    "body spark," "counterspells," "materials").
  - Tropes almost never map 1-to-1 onto clean software or physics boundaries—so
    slicing by tropes forces either hidden stubs/crutches (switches.py already
    has 109!) or unexpected dependency collisions.

Comparing your three scoping approaches:

1.  Manual mega-bundling (M2+M3+M4 together): Bad for verification. Big
    multi-mechanism diffs make it much harder to isolate which law broke energy
    closure (ledgers.py) or shifted a golden.
2.  Pure un-scoped "emergent" (no upfront plan): Risky in a codebase with 5,188
    tests and strict lane ownership—you need clear slice gates so you don't
    wander into half-built fields.
3.  Mechanism-first scoping with adaptive boundaries (Your 3rd idea): The sweet
    spot.
      - You plan each slice around one clean physical mechanism / interface (not
        a trope list), keep it small enough to verify atomically, and let
        the 140 test cases tell you what phenomena emerge—adjusting the next
        slice's boundary whenever a real dependency shows up (just like trimming
        M1 to contact-only and pulling index/absorption into M3!).

2. Verdict on Decision 11: Choose Option (a) (M3 -> M2 -> M4–M7)

Option (a) already embodies that mechanism-first logic:

1.  M1 (Contact Store & Ledger) proves energy storage, ring-up, dissipation, and
    deposit() handoff.
2.  M3 (Wave & Force Machinery) adds the reusable spatial propagation engine:
    near-field + ray pulses, interference/counterspells, sensing,
    Velocity-Verlet, and the MPM/bonds force port. Once M3 exists, every later
    slice plugs straight into real physics instead of stubs.
3.  M2 (Body Source + Weak EM Link) lands once the performance lane brings Body
    heat online—and because M3 is already built, a caster's brain/nerve spark
    immediately gets real propagation, sensing, and EM tells for free.
4.  M4–M7 layer on richer material tensors/CISS (M4), borders/knots (M5),
    catalysis (M6), and doorways (M7).

One Anti-Crutch Tip for the M3 / M4 Dependency

Don't build a temporary "minimal M3 material table" that M4 has to delete later.
Since matrec.py already uses None / 0.0 defaults per field (and Wave 15c unifies
MatRec), put magic_n (index) and magic_abs (absorption) directly onto MatRec
inside M3 with neutral defaults (1.0, 0.0) and provisional values for basic
classes (air, water, stone, wood, iron, copper). Then M4 never rewrites M3's
lookup—it simply adds the remaining columns (spin, chirality, anisotropy tensor,
CISS) onto the exact same MatRec records.

Ready for Decisions 12 and 13 (deferring the crystal sector and doorway upkeep)
whenever you are!
