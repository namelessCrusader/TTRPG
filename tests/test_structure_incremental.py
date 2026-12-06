"""Slice 7 (w16): the structure check's column stacks are made over the whole array.
The old per-column walk is kept here as the reference; the new function must give the
same stacks in the same order on random arrays (exactness is also held by stepcheck)."""
import numpy as np
import pytest
from src.voxel import matbeam as B


def _walk(colm, mat, eid):
    stacks = []
    for x, y in np.argwhere(colm.any(2)):
        zs = np.nonzero(colm[x, y])[0]
        z0 = prev = int(zs[0])
        for z in list(zs[1:]) + [None]:
            end = z is None or z != prev + 1 or mat[x, y, z] != mat[x, y, z0] or eid[x, y, z] != eid[x, y, z0]
            if end:
                stacks.append((int(x), int(y), z0, prev))
                if z is not None:
                    z0 = int(z)
            if z is not None:
                prev = int(z)
    return stacks


@pytest.mark.parametrize("seed", range(6))
def test_column_stacks_equal_the_per_column_walk(seed):
    rng = np.random.default_rng(seed)
    shape = (9, 7, 14)
    colm = rng.random(shape) < 0.6
    mat = rng.integers(1, 3, shape)
    eid = rng.integers(0, 3, shape)
    assert B._column_stacks(colm, mat, eid) == _walk(colm, mat, eid)


def test_no_columns_is_no_stacks():
    z = np.zeros((3, 3, 3), bool)
    assert B._column_stacks(z, np.ones((3, 3, 3), int), np.zeros((3, 3, 3), int)) == []
