"""w22 dest, item 2: a store is reached from any cell of the annulus around it, not only the four axis lines (`motion._seek_spot`, `around`). Hand-built grids, no room.

    PYTHONHASHSEED=0 PYTHONPATH=. python3 -m pytest tests/test_w22_dest.py
"""
import math

import numpy as np

from src.voxel.motion import MotionMixin


class _Self:
    tick = 1000


def _spot(sk, fit, cells, baulked=None):
    p = {"known": np.ones(fit.shape, bool)}
    if baulked:
        p["_baulked"] = baulked
    return MotionMixin._seek_spot(_Self(), np.asarray(cells), fit, p, sk)


STORE = {"who": "s0:jug", "at": [10, 20], "around": True, "band": [3, 5]}
BODY = [[10, 2, 0], [11, 2, 0]]


def test_a_store_with_its_axis_cells_taken_is_still_reachable_from_the_disc_around_it():
    fit = np.zeros((40, 40), bool)
    fit[12, 16] = True                                    # off the axis: centre distance 4.47, inside the band [3, 5]
    got = _spot(STORE, fit, BODY)
    assert got == (12, 16)
    assert 3 <= math.hypot(got[0] - 10, got[1] - 20) <= 5      # a cell of the annulus: the arm reaches the store from it


def test_no_cell_of_the_annulus_free_means_no_spot_and_cells_outside_the_band_are_never_chosen():
    fit = np.zeros((40, 40), bool)
    fit[10, 10] = fit[10, 18] = fit[13, 21] = fit[8, 20] = fit[8, 21] = True      # 10 away; 2 away; 3.2 away (inside); 2 away; 2.2 away
    got = _spot(STORE, fit, BODY)
    assert got == (13, 21)
    fit[13, 21] = False
    assert _spot(STORE, fit, BODY) is None


def test_the_nearest_free_cell_of_the_annulus_wins_and_a_man_is_still_approached_in_line():
    fit = np.ones((40, 40), bool)
    near = _spot(STORE, fit, BODY)
    assert near is not None and abs(near[0] - 10) <= 1 and near[1] == 15     # from the south, the closest cells of the band (r = 5)
    man = {"who": "B", "at": [10, 20], "band": [3, 5]}
    assert _spot(man, fit, BODY) == (10, 15)                                 # not `around`: along the axis it comes from, as before


def test_a_baulked_spot_is_skipped_for_the_next_nearest_not_the_whole_walk_lost():
    fit = np.ones((40, 40), bool)
    first = _spot(STORE, fit, BODY)
    other = _spot(STORE, fit, BODY, baulked={first: 900})                 # tried it 100 ticks ago (baulk_for is 400): not a candidate
    assert other is not None and other != first and 3 <= math.hypot(other[0] - 10, other[1] - 20) <= 5
    assert _spot(STORE, fit, BODY, baulked={first: 0}) == first            # long ago: a candidate again
    man = {"who": "B", "at": [10, 20], "band": [3, 5]}
    assert _spot(man, fit, BODY, baulked={(10, 15): 900}) in (None, (10, 16), (10, 17))   # a man, in line: the next cell of the line
