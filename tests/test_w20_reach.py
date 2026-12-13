"""w20/engine item 2 (E46): ONE reach test everywhere. `skeleton._reach_clear` (a straight, clear line from the shoulder to the part) is the
occlusion half of every reach in the engine: `_in_reach` (hands take / hold / haul / give, first aid, stores, will's wanted thing, pose,
bodies), the menu's `_objects_within_reach`, and the mechanism rows (mech_near, mech_affords, _work_bar) share it, there is no second copy.
Nothing behind solid stone can be taken, held, lifted or operated; the same things in the open are reachable (the controls)."""
import numpy as np
import pytest

from src.voxel import bodysheet as BS
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, STONE, WOOD
from src.voxel.policy import TablePolicy
from src.voxel.scenes import _person
from src.voxel import mechlaw, skeleton


class _Stay(TablePolicy):
    def pick(self, situation, menu):
        return 0


def _world(wall=True):
    """A floor, a person at x=12, a wood block 3 cells beyond a 2-cell stone wall (x=15,16) when `wall`, else in the open; a second person
    beyond the wall too. Everything within the arm's box (the distance test passes), only the line differs."""
    w = BodyWorld(40, 24, 40, voxel_cm=5)
    w.fill(0, 40, 0, 24, 0, 1, STONE)
    if wall:
        w.fill(15, 17, 0, 24, 1, 40, STONE)
    w.fill(17, 19, 11, 13, 1, 3, WOOD)                  # the block (a thing) just past the wall
    w.policy = _Stay()
    p = _person(w, 12, 12, sheet=BS.get_sheet("adult male"))
    q = _person(w, 19, 8, sheet=BS.get_sheet("adult female"))
    for _ in range(3):
        w.step()
    return w, p, q


def _own(w, p):
    c, sl = w._person_cells(p)
    return w._claim_cells(p, c, sl)


def _block_cells(w):
    return np.argwhere(w.mat[17:19, 11:13, 1:3] == WOOD) + np.array([17, 11, 1])


def test_one_copy_of_the_reach_test():
    """mechlaw has no copy: its rows call the one in skeleton."""
    assert "_reach_clear" not in mechlaw.MechanismsMixin.__dict__
    assert "_reach_clear" in skeleton.SkeletonMixin.__dict__


@pytest.mark.parametrize("wall", [True, False])
def test_take_menu_and_wanted_thing_and_in_reach(wall):
    w, p, q = _world(wall)
    own = _own(w, p)
    blk = _block_cells(w)
    R = 12
    assert w._in_reach(own, blk, R) is (not wall)                        # the arm test (hold, haul, give, aid, stores)
    rows = w._objects_within_reach(p, own)
    have = any(tuple(r["cell"]) in {tuple(c) for c in blk.tolist()} for r in rows)
    assert have is (not wall)                                            # the take menu
    want = w._wanted_thing(p, own, tuple(int(v) for v in blk[0]))
    assert (want is not None) is (not wall)                              # a mind's intent to take it


def test_a_person_behind_stone_cannot_be_held_or_aided():
    w, p, q = _world(True)
    own = _own(w, p)
    assert q not in w._within_reach(p, own)
    qc = _own(w, q)
    w2, p2, q2 = _world(False)
    assert not w._in_reach(own, qc, 12)
    qc2 = _own(w2, q2)
    assert w2._in_reach(_own(w2, p2), qc2, 12)


def test_a_held_thing_is_let_go_when_stone_comes_between():
    """The grip's own per-tick test is `_in_reach`: the same line."""
    w, p, q = _world(False)
    blk = _block_cells(w)
    assert w._in_reach(_own(w, p), blk, 12)
    w.fill(15, 17, 0, 24, 1, 40, STONE)                                  # a wall rises between them
    assert not w._in_reach(_own(w, p), blk, 12)


def test_no_mechanism_row_through_stone():
    """mech_near / mech_affords / _work_bar use the same line (E46 as built in w19)."""
    from lab.mindL import mvp1_room as R
    from tests.test_w19_door_bar import _world as door_world
    w, mid, p = door_world("bar")
    rec = w.mechs[mid]
    own = w._person_cells_of(p)
    bar = w._cells_of(rec["bar"]["eid"])
    assert not w._reach_clear(own, bar)
    assert w._work_bar(p, rec)["result"] == "out of reach"
    assert not any(r.get("op") == "bar" for r in w.mech_affords(p))
