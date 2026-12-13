"""E51 item 1, the real cause (w21): a RELOCATION is not swept, and it carried a man through a one-voxel door leaf.

The MVP-1 room (w20 integrate, seed 10, carried arm, tick 49448-49451): C, standing one cell high on a stone piece and
holding another, was over his base (`_law_footing` -> `_tip`), wedged (`theta` 0.0019), and `_land_body` -> `_lay_down`
-> `slump` moved him "back from where he fell, a whole cell at a time, at most his own height": it asked, for d = 1..36,
only whether the pose d cells back was clear, and took the first that was. Every pose between was in the way (they
overlapped the wall), so the loop jumped over the one-cell leaf and put him 18 cells away, outside, with the door
closed and barred. (No flight is involved: the sweep in `_law_bodies` was never at fault, and no tiny-world leap
reproduces it; test_w21_flight_sweep guards that.) The same hole was in `_clear_move` (a landing that is in the way is
moved to the nearest clear pose within 30 cm, which can be across a thin wall).

THE LAW NOW: a body is relocated by SLIDING: every one-cell step along the way enters only air (`_enter_clear`,
`_swept_clear`); a slide that meets a solid stops there. Where the way is open nothing changes.
"""
import numpy as np
import pytest

from tests.test_balance import FLOOR, _cells, _room, _stands
from src.voxel.sim import AIR, STONE


def _wedged(wall_gap):
    """A man tipped (`_tip`), a one-cell stone inside his upright pose (so it is in the way), and a one-cell wall
    `wall_gap` cells ahead of his leading face on the way back. Returns the world, the body, the wall's y."""
    w = _room(nx=40, ny=60, nz=60)
    p = _stands(w, 20, 30)
    w.step()
    c = _cells(w, p)
    ymin = int(c[:, 1].min())
    b = w._tip(p, c, 1, 1, float(ymin), float(FLOOR))
    assert b is not False
    b0 = b["cells"]
    ob = (int(b0[:, 0].max()), int(b0[:, 1].mean()), int(b0[:, 2].mean()))
    w.mat[ob] = STONE
    w.smass[ob] = 2500.0
    wy = None
    if wall_gap is not None:
        wy = ymin - wall_gap
        w.mat[1:39, wy, FLOOR:59] = STONE
        w.smass[1:39, wy, FLOOR:59] = 1000.0
    w._torque_solid = None
    return w, b, wy


def test_a_slump_down_a_wall_does_not_pass_through_a_one_voxel_wall():
    w, b, wy = _wedged(2)
    pose = w._lay_down(b, 0.0019)
    assert int(pose[:, 1].min()) > wy, "no cell of him is beyond the wall"
    assert int(pose[:, 1].min()) >= wy + 1


def test_the_same_slump_with_the_way_open_still_slides_him_clear():
    w, b, _ = _wedged(None)
    y0 = int(b["cells"][:, 1].min())
    pose = w._lay_down(b, 0.0019)
    assert w._in_the_way(pose) == 0, "out of the stone he was wedged on"
    assert int(pose[:, 1].min()) < y0, "slid back, as it always did"


def test_a_clear_move_never_slides_through_a_wall():
    w = _room(nx=40, ny=60, nz=60)
    w.mat[1:39, 30, FLOOR:50] = STONE
    w.smass[1:39, 30, FLOOR:50] = 1000.0
    w._torque_solid = None
    pose = np.array([[x, y, z] for x in range(18, 22) for y in range(26, 29) for z in range(FLOOR, FLOOR + 5)], np.int64)
    across = np.array([[0, 6, 0]], np.int64)               # ends in air (y 32..34), but the wall (y 30) is on the way
    assert w._in_the_way(pose + across[0]) == 0
    assert w._clear_move(pose, across) is None
    assert w._clear_move(pose, np.array([[0, -6, 0]], np.int64)) is not None, "the same slide the other way is open"
    w.mat[1:39, 30, FLOOR:50] = AIR
    w.smass[1:39, 30, FLOOR:50] = 0.0
    assert w._clear_move(pose, across) is not None, "without the wall it is a slide like any other"


def test_a_diagonal_slide_does_not_cut_a_corner_of_a_thin_wall():
    w = _room(nx=40, ny=60, nz=60)
    w.mat[1:39, 30, FLOOR:50] = STONE
    w.smass[1:39, 30, FLOOR:50] = 1000.0
    pose = np.array([[x, y, z] for x in range(18, 22) for y in range(28, 30) for z in range(FLOOR, FLOOR + 3)], np.int64)
    assert not w._swept_clear(pose, np.array([3, 4, 0]))
    assert w._swept_clear(pose, np.array([3, -4, 0]))


# ---- E51 item 2: the "19 stone cells" of the room are rubble, not new matter ----------------------------------------
def test_a_keeper_that_breaks_spreads_into_more_stone_cells_without_making_a_gram():
    """w20 integrate, seed 10: the stone-cell count went 37060 -> 37079 across turn 3, at the same time as a body took
    up "the pieces". Replayed (w21/bugs/repA_o1): the count steps +6, +7, +6 at three `breaks` events (ticks 41282,
    41928, 42311), each a door link of mode "split" whose keeper stone `_link_broken` shatters through `_shatter`; the
    total mass of the lattice and of everything in the air did not move by a gram at any of them. One cell of stone
    that shatters is several cells of rubble, each lighter: more cells, the same grams."""
    import tests.test_w17_door_energy as T
    w, mid, _p = T._door_room()
    rec = w.mechs[mid]
    lk = next(l for l in rec["links"] if l["id"] == "latch.split")
    x, y, z, _m = lk["anchor"][0]
    w.mat[x, y, z] = STONE
    w.smass[x, y, z] = 2500.0

    def grams():
        return float(w.smass[w.mat != AIR].sum()) + sum(float(b["masses"].sum()) for b in w.bodies)

    g0, n0 = grams(), int((w.mat == STONE).sum())
    w._link_broken(rec, "latch.split", "kick", F=1e6)
    assert grams() == g0, "not a gram made or lost"
    assert int((w.mat == STONE).sum()) >= n0, "the stone is spread over at least as many cells"


# ---- E51 item 5: a swing that strikes a door releases its joules once -----------------------------------------------
def test_an_arm_swing_that_strikes_a_door_releases_work_out_once_and_never_below_zero():
    """w20 integrate/engine, replayed (w21/bugs/repB_o1, tick 32983): the arm lands on the door leaf with 18.054 J. The blow
    seam hands it to `mechlaw.blow`, which books the leaf's share through `deposit(actor)` and RELEASES work_out; then
    `_book_swing` booked the same paid joules again and released them a second time (work_out -36.1 J for a swing
    paid 18.05: -4.7 J on the books after the first strike on the door, dips to -40.9 J). The books still closed
    (E +36.1 against work_out -36.1), but the room got 18 J of heat nobody paid for, every blow. Now the joules the blow
    seam took are not booked again."""
    from src.voxel import scenes_bodyheat as SB_
    import tests.test_mechlaw as TM
    from tests.test_exertion import _BHDoor
    from src.voxel.scenes import _person, _Wants
    w, mid, p = TM._room(cls=_BHDoor, flaw=False)
    w.persons.clear()
    p = _person(w, 18, 21)
    p["facing"] = (0.0, 1.0)
    w.body_heat_on(p, segs=p["segs"], sheet=SB_.stock_sheet())
    w.exertion_from_body = True
    w.policy = _Wants(hands="swing", legs="stay")
    w.step()
    lowest, struck = 0.0, 0
    base = w.work_out
    for _ in range(160):
        w.step()
        lowest = min(lowest, w.work_out - base)
    struck = sum(1 for e in w.events.rows if e.verb == "strikes")
    assert struck >= 1, "the arm reached the door leaf (the path this test is about)"
    assert lowest > -1e-6, f"work_out went {lowest:.3f} J below where it began: a swing's joules released twice"


# ---- E51 item 5: the potential a body lifted does not stay frozen in work_out when it leaves ---------------------
def test_a_body_that_leaves_with_a_lifted_stone_gives_the_potential_back_and_the_books_close():
    """w20 integrate: work_out +258 J from the first stone piece C lifted to the end of the run, C gone through the door
    in turn 4: the potential (`_pe_held_J`, in `_pe_J`) waited for a lowering that could not come. It is not in flight
    any more. On leaving, the hand opens, the joules in the thing land as heat where it falls (one deposit), and
    the rest he climbed leaves into `gone["E"]` with his own heat."""
    import tests.test_lift_climb_billing as L
    from src.voxel.materials import WOOD
    w, p = L._lifter()
    p["name"] = "him"
    own = L._cells(w, p)
    fx, fy, fz = (int(v) for v in w._fist_of(p, "right arm", own))
    w.fill(fx + 2, fx + 3, fy, fy + 1, 1, 2, WOOD)
    p["held"] = {"cell": (fx + 2, fy, 1), "mat": int(WOOD), "label": "wood", "arm": "right arm"}
    w.step()
    wo0 = w.work_out
    w._take_up(p, L._cells(w, p))
    assert w.work_out - wo0 > 0.0 and p["_pe_J"] > 0.0
    b0 = L._books(w) + w.gone.get("E", 0.0)
    comp, sl = w._person_cells(p)
    p["safe"] = True
    w._leave(p, w._claim_cells(p, comp, sl))
    assert w.work_out == pytest.approx(wo0, abs=1e-9), "the reservoir is empty again: nothing is left in flight"
    assert p["_pe_J"] == 0.0 and p["_pe_held_J"] == 0.0 and not p["held"]
    assert L._books(w) + w.gone.get("E", 0.0) == pytest.approx(b0, abs=1e-3), "and not a joule was made or lost"
