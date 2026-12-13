"""E51 items 2 and 3 (w21 bugs2): a landing gives back the climb, and a shard does not cross a wall."""
import numpy as np
import pytest

import tests.test_lift_climb_billing as L
from src.voxel.sim import AIR, STONE
from tests.test_balance import FLOOR, _room


def test_climb_then_fall_closes_the_books_and_empties_work_out():
    """A climb put m g dz in work_out (and `_pe_J`); a walked descent gave it back, a fall never did (w20 integrate:
    210-320 J stuck in work_out). Now the landing releases min(m g drop, `_pe_J`) as heat in his feet and the floor."""
    w, p = L._world(kerb=6)
    b0 = L._books(w)
    L._walk(w, p, (24, 12), 140)
    c = L._cells(w, p)
    assert int(c[:, 2].min()) == 7, "he stands on the kerb"
    up = w.work_out
    assert up > 50.0 and p["_pe_J"] == pytest.approx(up, rel=1e-9)
    w._leap(p, c, goal=(14, 12))
    for _ in range(200):
        w.step()
    assert int(L._cells(w, p)[:, 2].min()) == 1, "he came down off the kerb"
    assert w.work_out == pytest.approx(0.0, abs=1e-6), "work_out is back at its start"
    assert p["_pe_J"] == pytest.approx(0.0, abs=1e-6)
    assert L._books(w) == pytest.approx(b0, abs=1e-6), "every joule booked, work_out included"
    assert w.mech_in == 0.0


def test_a_fall_with_nothing_climbed_releases_nothing():
    w, p = L._world(kerb=6)
    p["_pe_J"] = 0.0
    c = L._cells(w, p)
    wo0 = w.work_out
    assert wo0 == 0.0 and w._give_back_climb(p, 500.0, c) == 0.0 and w.work_out == 0.0


def _shatter_beside_a_wall(wall_x, over):
    w = _room(nx=40, ny=40, nz=30)
    w.mat[20, 20, FLOOR] = STONE
    w.smass[20, 20, FLOOR] = 2500.0
    if wall_x is not None:
        w.mat[wall_x, 1:39, FLOOR - 1:FLOOR + 6] = STONE      # one cell thick, in the way of the +x spray
        w.smass[wall_x, 1:39, FLOOR - 1:FLOOR + 6] = 1000.0
    m0 = float(w.smass[w.mat != AIR].sum())
    w._shatter(20, 20, FLOOR, over)
    return w, m0


def test_a_shard_does_not_cross_a_one_cell_wall():
    w, m0 = _shatter_beside_a_wall(21, 3.0)
    far = w.mat[22:24, 1:39, FLOOR:FLOOR + 6]
    assert not (far != AIR).any(), "nothing landed beyond the wall"
    assert float(w.smass[w.mat != AIR].sum()) == pytest.approx(m0, abs=1e-6), "and not a gram was lost"


def test_a_shard_still_sprays_two_cells_where_the_way_is_open():
    w, _ = _shatter_beside_a_wall(None, 3.0)
    assert (w.mat[22, 20, FLOOR] != AIR) or (w.mat[18, 20, FLOOR] != AIR), "the distance-2 spray is unchanged"


def test_a_diagonal_shard_does_not_squeeze_between_two_solids():
    w = _room(nx=40, ny=40, nz=30)
    w.mat[20, 20, FLOOR] = STONE
    w.smass[20, 20, FLOOR] = 2500.0
    for c in ((21, 20), (20, 21)):
        w.mat[c[0], c[1], FLOOR] = STONE
        w.smass[c[0], c[1], FLOOR] = 1000.0
    w._shatter(20, 20, FLOOR, 3.0)
    assert w.mat[21, 21, FLOOR] == AIR
