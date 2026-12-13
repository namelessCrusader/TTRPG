"""w20/engine item 1: the MVP-1 room's exit is a place OUTSIDE, past the leaf's whole swing, reached only through an open way.
w19 integration finding 1: the exit cell was the closed leaf's own cell and arrival is "within 12 cm of the exit cell" (will.py), so a body
at the shut, barred door counted as LEFT. Tiny world of the room's door (tests/test_w19_door_bar.py) and the room's own constants."""
import numpy as np
from collections import deque

from lab.mindL import mvp1_room as R
from src.voxel.materials import AIR
from src.voxel.will import WILL
from tests.test_w19_door_bar import _world, Y0


def _reaches(w, a, b, z=2):
    """Is there a 4-connected walk of AIR cells in the plane z from a to b (the body's floor plane at the doorway)?"""
    air = (w.mat[:, :, z] == AIR)
    seen, q = {tuple(a)}, deque([tuple(a)])
    while q:
        x, y = q.popleft()
        if (x, y) == tuple(b):
            return True
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < air.shape[0] and 0 <= ny < air.shape[1] and air[nx, ny] and (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append((nx, ny))
    return False


def _exit_cell():
    xh = (R.NX // 2) - R.DOOR_W // 2                     # the room's hinge cell, as shell() computes it for the room
    return (xh + R.DOOR_W // 2, R.OUT_Y - R.EXIT_BEYOND)


def _tiny_xh(w):
    return w.mechs[next(iter(w.mechs))]


def test_the_exit_is_past_the_whole_swing_of_the_leaf_and_far_from_every_cell_inside():
    ex = _exit_cell()
    assert ex[1] == R.OUT_Y - R.DOOR_W - 2 >= 0                              # on the ground slab's air, beyond the swing and on the lattice
    arrive_cells = WILL["arrive_m"] / (0.01 * R.VOXEL_CM)                    # the arrival radius in cells
    assert arrive_cells < 3
    # the nearest cell a body can stand on inside the room is the doorway's inner row, y0 + 1 (the leaf row itself is y0)
    assert (R.OUT_Y + 1) - ex[1] > arrive_cells + R.DOOR_W - 1               # farther than the leaf's reach plus the arrival radius


def test_a_barred_door_keeps_the_exit_unreachable_and_an_open_way_reaches_it():
    w, mid, p = _world("bar")
    rec = w.mechs[mid]
    ex = _exit_cell()
    inside = (R.NX // 2, Y0 + 6)
    assert w.mat[ex[0], ex[1], 2] == AIR and w.mat[inside[0], inside[1], 2] == AIR
    assert not _reaches(w, inside, ex), "the shut, barred door must separate the exit from the room"
    # the bar alone does not make a way (the leaf is still shut); with the leaf gone (swung clear or broken) there is one connected way
    assert w.bar_seated(rec)
    w.lift_bar(mid)
    assert not _reaches(w, inside, ex)
    lc = np.asarray(w._cells_of(rec["leaf"]))
    w.mat[tuple(lc.T)] = AIR
    assert _reaches(w, inside, ex), "an open doorway is a way to the exit"
