Choose Option (a).

It gives you the best of both worlds: you verify now that none of the four
loosened limits is hiding a silent conservation or geometry bug before
snapshotting base27, while avoiding double work on laws that are already
scheduled for replacement—and your existing switches.py "deleted when" test
check guarantees none of them quietly stays loose forever.

Three Quick Things to Watch When Diagnosing Them

1.  Room twin (5% -> 12%, 8% -> 20%) — check for a batch-3 mismatch, not just
    stand-ins: Remember twinharness measures drift between the coarse twin and
    the current full tick law (even when stand-ins are on). If those bounds had
    to be loosened in batch 3 (when real convection, thin plates, and float64
    energy landed), check whether the full law gained real physics (like
    Churchill–Usagi convection or thin plates) that the twin's closed-form
    formula wasn't updated to match. If so, either update the twin now or log it
    directly against the gas-flow lane (deleted when: gas flow ON + twin refit).
2.  Thin blade (0.6 -> 0.75) — verify partial-cell area vs. skin: Check whether
    the shift came from a real bug in batch 3's partial-cell conduction /
    thin-plate math (fix now) or purely from single-node-per-cell skin averaging
    across a thin heated edge (tie deleted when to the per-face skin node lane).
3.  Tree crown loss (10% -> 20%, wave 11a) — likely belongs to 15c or a current
    bug: Wave 11a was bodies landing whole and bond softening—so neither gas
    flow nor per-face heat will touch this. Diagnose whether it's an actual bug
    in the matter.py / bonds write-back seam (fix now) or an artifact of 10⁻⁴
    MPM stiffness softening (tie deleted when to 15c rods & XPBD/implicit
    bonds).

Whenever you're ready, bring on the next three calls (magic slice order,
deferring the crystal sector, and doorway upkeep).
