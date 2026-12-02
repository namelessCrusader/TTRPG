"""Wave 15 batch 3a: THE STAIRS HULL AND REFLEX, the one-lump swing, the hold read.

THE CAUSE the trace named (tools/stairs_trace.py, lane 1c report): a FLAT step
was taken whenever ANY sole column had something under it, and a flat step was
never asked whether the centre of mass was still over what was left. Two
writers on one path (the will's own roam, and the test driver) walked the body
back over a tread's lip on a third of its soles; the footing law then had no
firm contact and made it a free body (6 x 15 cm, with the will: tick 170).
Asking a flat step the footing law's own question WHEN it leaves a sole over
nothing (`_soles_hang_over_air`) is a general stance rule: stairs, kerb, slope.

These tests guard: the repro now climbs; a MUTATION (the rule off) brings the
free body back; a kerb, a gentle slope and a lip are the same rule; a full floor
is never asked; the swing that cut a body in two (fuzzer seed 70, tick 218) and
its mutation; the hand's squeeze caps a haul only when the grip law is on.
"""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))

from src.voxel import sim                                      # noqa: E402
from src.voxel.materials import STONE                           # noqa: E402
from src.voxel.scenes import _person                            # noqa: E402
from src.voxel.scenes_stairs import stair_flight, kerb_yard     # noqa: E402


def _cells(w, p):
    comp, sl = w._person_cells(p)
    return w._claim_cells(p, comp, sl)


def _drive(w, p, goal, ticks, top, solo=False):
    """The way tests/test_stairs_on.py drives: `_stride` toward the goal, then
    step() (the person's own will stays ON: two writers, the trace's repro)."""
    zmax, free = 0, None
    if solo:
        w._law_will = lambda: None          # ONE writer of the route
    for t in range(ticks):
        cells = _cells(w, p)
        zmax = max(zmax, int(cells[:, 2].min()))
        w._stride(p, cells, goal, float(cells[:, 0].mean()),
                  float(cells[:, 1].mean()))
        w.step()
        if w.bodies and free is None:
            free = t
        if zmax >= top or free is not None:
            break
    return zmax, free


def test_the_trace_repro_climbs_6_x_15_cm_with_the_will_on():
    w, p = stair_flight(steps=6, riser=3, tread=6)
    zmax, free = _drive(w, p, (w.shape[0] - 6, 7), 1000, 1 + 6 * 3)
    assert free is None and not w.bodies
    assert zmax >= 1 + 6 * 3


def test_MUTATION_the_flat_step_unasked_brings_the_free_body_back(monkeypatch):
    """With the rule off (a flat step is never asked) the trace's repro does
    not reach the landing (stuck on the third tread; with the lunge route fix
    off as well it was a free body at tick 170)."""
    monkeypatch.setattr(sim.World, "_soles_hang_over_air", lambda self, c: False)
    w, p = stair_flight(steps=6, riser=3, tread=6)
    zmax, free = _drive(w, p, (w.shape[0] - 6, 7), 1000, 1 + 6 * 3)
    assert not (zmax >= 1 + 6 * 3 and free is None), "the rule is what climbs it"


def test_a_12_x_20_cm_flight_is_climbed_by_one_driver_and_never_tips_with_two():
    w, p = stair_flight(steps=12, riser=4, tread=6)
    zmax, free = _drive(w, p, (w.shape[0] - 6, 7), 1500, 1 + 12 * 4, solo=True)
    assert free is None and zmax >= 1 + 12 * 4
    # two writers on one route (the will's roam and the driver): stuck on a
    # tread at best (open problem 2), but never a free body
    w, p = stair_flight(steps=12, riser=4, tread=6)
    zmax, free = _drive(w, p, (w.shape[0] - 6, 7), 600, 1 + 12 * 4)
    assert free is None


def test_a_full_floor_is_never_asked():
    w, p = kerb_yard()
    c = _cells(w, p)
    assert w._soles_hang_over_air(c) is False
    # and with a hole under one sole column it is
    z = int(c[:, 2].min())
    sole = c[c[:, 2] == z][0]
    w.mat[sole[0], sole[1], z - 1] = 0
    assert w._soles_hang_over_air(c) is True


def test_a_flat_step_that_leaves_a_foot_over_nothing_is_balance_tested():
    """A tread 6 deep; the body (5 deep, soles 3 long) at the lip: the step
    that would leave one third of the soles on the tread and the weight over
    the drop is refused as a flat step, whichever direction asked it."""
    w, p = stair_flight(steps=1, riser=3, tread=40, landing=2)
    # stand on the tread, then walk (x+) to the lip and ask for ONE more step
    # at each cell: no accepted flat step may leave the weight past the base
    cells = _cells(w, p)
    for _ in range(80):
        w._stride(p, cells, (w.shape[0] - 3, 7), float(cells[:, 0].mean()),
                  float(cells[:, 1].mean()))
        w.step()
        cells = _cells(w, p)
        assert not w.bodies, "walked off the lip on a half-supported flat step"


def _ramp(rise_cells, run_cells, n):
    """A gentle slope: every `run_cells` columns it goes up `rise_cells`."""
    nx = 8 + n * run_cells + 14
    w = sim.World(nx, 14, 1 + n * rise_cells + 40, voxel_cm=5)
    w.fill(0, nx, 0, 14, 0, 1, STONE)
    for i in range(n):
        w.fill(14 + i * run_cells, nx, 0, 14, 1, 1 + (i + 1) * rise_cells, STONE)
    _person(w, 6, 7)
    w.step()
    return w, w.persons[0]


def test_a_slope_and_a_kerb_are_the_same_rule_up_and_down():
    w, p = _ramp(1, 8, 8)                       # 5 cm in 40 cm: 1 in 8 (7 degrees)
    zmax, free = _drive(w, p, (w.shape[0] - 6, 7), 800, 1 + 8, solo=True)
    assert free is None and zmax >= 1 + 8
    # the kerb: 3 cells up, then back down to the foot
    w, p = kerb_yard(height_cells=3, x_kerb=20, nx=48)
    zmax, free = _drive(w, p, (44, 12), 300, 1 + 3, solo=True)
    assert free is None and zmax >= 1 + 3


def test_a_steep_ramp_is_climbed_by_one_driver_with_either_footprint():
    """1 in 4 (14 degrees), one driver: the default whole-shadow footprint and
    the `stance_footprint` gate both climb it. (With the will's roam writing
    the route too, only the stance footprint plans it: open problem 1.)"""
    for fp in (False, True):
        w, p = _ramp(1, 4, 8)
        w.stance_footprint = fp
        zmax, free = _drive(w, p, (w.shape[0] - 6, 7), 800, 1 + 8, solo=True)
        assert free is None and zmax >= 1 + 8


# ── the swing that cut a body in two (seed 70, tick 218) ─────────────────────

def test_leaves_one_piece_is_the_connectivity_of_the_rest():
    from src.voxel.pose import PoseMixin
    line = np.array([(x, 0, 0) for x in range(6)], np.int64)
    assert PoseMixin._leaves_one_piece(line, line[4:])          # an end: yes
    assert not PoseMixin._leaves_one_piece(line, line[2:3])     # the middle: cut
    assert PoseMixin._leaves_one_piece(line, line)              # nothing left


def _lumps_through(seed, t0, t1):
    from tools import fuzz_bodies as F
    from src.voxel import harvest
    w, people, lip = harvest.world(seed)
    people = F._ensure_two(w, people, lip)
    w.policy = harvest.Roam(seed)
    bad = []
    for t in range(t1):
        w.step()
        if t < t0:
            continue
        for q in people:
            if not q["alive"] or q.get("safe"):
                continue
            w._person_cells(q)
            own = q.get("_own") or frozenset()
            if own and not F._flood_lump(own):
                bad.append((t, q["name"]))
    return bad


def test_fuzz_seed_70_stays_one_lump_through_the_wake_swing_and_lean():
    assert _lumps_through(70, 215, 222) == []


def test_MUTATION_the_one_piece_guard_off_cuts_seed_70_again(monkeypatch):
    from src.voxel.pose import PoseMixin
    monkeypatch.setattr(PoseMixin, "_leaves_one_piece",
                        staticmethod(lambda own, part: True))
    assert (218, "two") in _lumps_through(70, 215, 222)


# ── the hold read (batch 2 leftover): a haul rides on the hand ───────────────

def _hauler(grip_law, hand_state=None):
    w, p = kerb_yard()
    w.grip_law = grip_law
    if hand_state is not None:
        p["strength_N"] = hand_state
    return w, p


def test_the_pace_of_a_haul_reads_the_hand_only_with_the_grip_law():
    # a body hauling: the pace slows by strength / (strength - haul); with the
    # stock hand the grip read is the strength itself, so nothing moves
    w, p = _hauler(False)
    cells = _cells(w, p)
    off = w._pace(p, 100.0)
    w.grip_law = True
    on = w._pace(p, 100.0)
    assert on == pytest.approx(off)
    # a hand weaker than the body: monkeypatch the hand read to 150 N
    import src.voxel.motion as mo
    orig = mo._grip.hand_rested_N
    mo._grip.hand_rested_N = lambda p_, arm: 150.0
    try:
        weak_on = w._pace(p, 100.0)
        w.grip_law = False
        weak_off = w._pace(p, 100.0)
    finally:
        mo._grip.hand_rested_N = orig
    assert weak_off == pytest.approx(off)          # gate off: the old read
    assert weak_on > off                           # weaker hand: more ticks a voxel
    S = w._strength(p)
    # pace = base * full / max(full - haul, 0.05 full), with full = 150 N
    assert weak_on == pytest.approx(off / (S / max(S - 100.0, 0.05 * S))
                                    * (150.0 / max(150.0 - 100.0, 7.5)), rel=1e-6)


def test_a_lunge_does_not_step_back_to_a_cell_it_stepped_over():
    """The back step the trace counted after a lunge: the route's head was the
    cell one behind the new place. One driver (the will off), a 4 x 15 cm
    flight: the centre never goes back in x. (On base26 it steps back at tick
    17 and every lunge after.)"""
    w, p = stair_flight()
    w._law_will = lambda: None
    goal = (w.shape[0] - 4, w.shape[1] // 2)
    xs = []
    for _ in range(120):
        c = _cells(w, p)
        xs.append(float(c[:, 0].mean()))
        w._stride(p, c, goal, xs[-1], float(c[:, 1].mean()))
        w.step()
    assert all(b >= a for a, b in zip(xs, xs[1:])), "a step back"
    assert xs[-1] > xs[0] + 20
