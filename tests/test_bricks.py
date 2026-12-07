"""Slice 2 of the perf-seams design: the bricks module on its own (no reader yet).
Exactness of the occupancy is checked against the plain numpy answer."""
import numpy as np
import pytest

from src.voxel import bricks
from src.voxel.bricks import BRICK


class _W:
    """The two things bricks reads from a world: `shape` and `E`."""
    def __init__(self, shape):
        self.shape = shape
        self.E = np.zeros(shape, np.float32)


def _ver(w, fam="E"):
    return bricks.state(w).ver[fam].copy()


def test_grid_and_initial_versions():
    w = _W((200, 160, 50))
    b = bricks.state(w)
    assert b.grid == (13, 10, 4) and b.n == 520
    assert all((b.ver[f] == 1).all() for f in bricks.FAMILIES)
    assert bricks.get(_W((4, 4, 4))) is None


def test_touch_bumps_exactly_the_overlapped_bricks():
    w = _W((40, 40, 40))
    v0 = _ver(w)
    bricks.touch(w, "E", (15, 17, 0, 1, 31, 33))   # straddles x edge 16 and z edge 32
    d = _ver(w) - v0
    want = np.zeros(d.shape, np.uint32)
    want[0:2, 0, 1:3] = 1
    assert (d == want).all()
    assert (_ver(w, "matter") == 1).all() and (_ver(w, "gas") == 1).all()


@pytest.mark.parametrize("cell", [(0, 0, 0), (15, 15, 15), (16, 16, 16), (31, 0, 17), (39, 39, 39)])
def test_one_cell_at_each_corner_and_edge_touches_one_brick(cell):
    w = _W((40, 40, 40))
    v0 = _ver(w)
    bricks.touch(w, "E", tuple(v for c in cell for v in (c, c + 1)))
    d = _ver(w) - v0
    assert d.sum() == 1 and d[tuple(c // BRICK for c in cell)] == 1


def test_half_open_box_does_not_leak_into_next_brick():
    w = _W((40, 40, 40))
    v0 = _ver(w)
    bricks.touch(w, "E", (0, 16, 0, 16, 0, 16))
    assert (_ver(w) - v0).sum() == 1


def test_empty_and_out_of_range_boxes_do_nothing_and_clip():
    w = _W((40, 40, 40))
    v0 = _ver(w)
    bricks.touch(w, "E", (5, 5, 0, 10, 0, 10))
    bricks.touch(w, "E", (50, 60, 0, 10, 0, 10))
    assert (_ver(w) == v0).all()
    bricks.touch(w, "E", (-5, 3, -5, 3, -5, 3))
    assert (_ver(w) - v0).sum() == 1


def test_touch_cells_bumps_each_brick_once():
    w = _W((40, 40, 40))
    rng = np.random.default_rng(3)
    xyz = rng.integers(0, 40, (30, 3))
    flat = np.ravel_multi_index(tuple(xyz.T), w.shape)
    bricks.touch_cells(w, "matter", flat)
    bricks.touch_cells(w, "matter", [])
    seen = {(x // BRICK, y // BRICK, z // BRICK) for x, y, z in xyz}
    d = _ver(w, "matter") - 1
    assert set(map(tuple, np.argwhere(d))) == seen and d.max() == 1


def test_touch_all_bumps_every_brick_one_family_or_all():
    w = _W((40, 40, 40))
    bricks.touch_all(w, "gas")
    assert (_ver(w, "gas") == 2).all() and (_ver(w, "E") == 1).all()
    bricks.touch_all(w)
    assert (_ver(w, "gas") == 3).all() and (_ver(w, "E") == 2).all() and (_ver(w, "matter") == 2).all()


def test_box_version_and_dirty():
    w = _W((40, 40, 40))
    seen = _ver(w, "matter")
    assert not bricks.dirty(w, "matter", seen).any()
    assert bricks.dirty(w, "matter", None).all()
    bricks.touch(w, "matter", (20, 21, 20, 21, 20, 21))
    assert bricks.box_version(w, "matter", (0, 16, 0, 16, 0, 16)) == 1
    assert bricks.box_version(w, "matter", (0, 40, 0, 40, 0, 40)) == 2
    assert bricks.box_version(w, "matter", (3, 3, 0, 1, 0, 1)) == 0
    assert bricks.dirty(w, "matter", seen).sum() == 1


def test_version_wraps_uint32_without_error():
    w = _W((16, 16, 16))
    bricks.state(w).ver["E"][:] = np.uint32(2**32 - 1)
    bricks.touch_all(w, "E")
    assert int(_ver(w)[0, 0, 0]) == 0


def _plain_box(E, pad, rest=0.0):
    nz = np.argwhere(E != rest)
    if not len(nz):
        return None
    lo, hi = nz.min(0), nz.max(0)
    return tuple(slice(max(int(lo[a]) - pad, 0), min(int(hi[a]) + 1 + pad, E.shape[a])) for a in range(3))


def test_occupancy_equals_plain_answer_across_edits():
    w = _W((50, 37, 33))
    rng = np.random.default_rng(7)
    assert not bricks.any_E(w) and bricks.nz_box(w, 2) is None
    for _ in range(25):
        x, y, z = (int(rng.integers(0, s)) for s in w.shape)
        w.E[x, y, z] = rng.choice([0.0, 1.5, -3.0])
        bricks.touch(w, "E", (x, x + 1, y, y + 1, z, z + 1))
        for pad in (0, 1, 3):
            assert bricks.nz_box(w, pad) == _plain_box(w.E, pad)
        assert bricks.any_E(w) == bool((w.E != 0).any())


def test_refresh_only_recomputes_touched_bricks():
    w = _W((40, 40, 40))
    w.E[5, 5, 5] = 1.0
    bricks.touch_all(w, "E")
    assert bricks.refresh_occ_E(w) == 27
    assert bricks.refresh_occ_E(w) == 0
    w.E[30, 30, 30] = 2.0
    bricks.touch(w, "E", (30, 31, 30, 31, 30, 31))
    assert bricks.refresh_occ_E(w) == 1


def test_a_missing_touch_is_what_breaks_exactness():
    """The control: without the writer's report the kept occupancy is stale (what the
    audit and the lint of later slices exist to catch)."""
    w = _W((40, 40, 40))
    bricks.nz_box(w)
    w.E[2, 2, 2] = 1.0          # no touch
    assert bricks.nz_box(w) is None and _plain_box(w.E, 0) is not None


def test_array_rest_is_respected():
    w = _W((40, 40, 40))
    rest = np.full(w.shape, 3.0, np.float32)
    w.E[:] = rest
    bricks.touch_all(w, "E")
    assert bricks.nz_box(w, 0, rest) is None
    w.E[20, 3, 39] = 0.0
    bricks.touch(w, "E", (20, 21, 3, 4, 39, 40))
    assert bricks.nz_box(w, 0, rest) == _plain_box(w.E, 0, rest)


def test_state_is_outside_the_world_and_resets_on_shape_change():
    w = _W((20, 20, 20))
    assert not hasattr(w, "ver") and "bricks" not in vars(w)
    bricks.touch_all(w)
    w.shape = (40, 20, 20)
    assert bricks.state(w).grid == (3, 2, 2)


def test_two_rest_values_without_a_touch_do_not_serve_stale_occupancy():
    """Reply 14, bug 1: `rest` is part of what the occupancy was computed from."""
    w = _W((40, 40, 40))
    w.E[:] = 3.0
    bricks.touch_all(w, "E")
    assert bricks.nz_box(w, 0, 0.0) == _plain_box(w.E, 0, 0.0)      # everything differs from 0
    rest = np.full(w.shape, 3.0, np.float32)
    assert bricks.nz_box(w, 0, rest) is None                         # same E, no touch, another rest
    assert bricks.any_E(w, 3.0) is False and bricks.any_E(w, 0.0) is True
    rest[7, 7, 7] = 9.0                                              # the rest array edited in place
    assert bricks.nz_box(w, 0, rest) == _plain_box(w.E, 0, rest)


def test_a_rebound_E_at_a_reused_address_is_not_taken_for_the_old_one():
    """Reply 14, bug 2: the cache keys on the array's lifetime, not on a raw address. A freed E's buffer is
    handed to a new, empty E; with no touch the old occupancy must not be served."""
    import gc
    shape = (40, 40, 40)
    for _ in range(40):
        w = _W(shape)
        w.E[1, 1, 1] = 1.0
        bricks.touch_all(w, "E")
        assert bricks.any_E(w)
        addr = w.E.ctypes.data
        w.E = None
        gc.collect()
        new = np.zeros(shape, np.float32)
        if new.ctypes.data == addr:
            w.E = new
            assert not bricks.any_E(w)
            return
    pytest.skip("the allocator never reused the address in 40 tries")


class _BodyW:
    """What `claim_key` reads from a world: `shape` and the three arrays."""
    def __init__(self, shape):
        self.shape = shape
        self.mat = np.zeros(shape, np.uint8)
        self.eid = np.zeros(shape, np.int32)
        self.moving = np.zeros(shape, bool)


def test_the_claim_key_is_the_same_while_the_arrays_are_the_same():
    w = _BodyW((20, 20, 20))
    assert bricks.claim_key(w) == bricks.claim_key(w)
    k = bricks.claim_key(w)
    bricks.touch_body(w)
    assert bricks.claim_key(w) != k                                   # the body generation is in the key
    k = bricks.claim_key(w)
    w.eid = w.eid.copy()                                              # a rebind to a live other array
    assert bricks.claim_key(w) != k


@pytest.mark.parametrize("name", ["mat", "eid", "moving"])
def test_the_body_claim_key_names_arrays_by_lifetime_never_by_address(name):
    """Reply 15, catch 1, made deterministic (the sceptic found the allocator test below passes with the old key):
    the key must not hold the array's address (an address is handed to a new array once the old one is freed), and
    the identity it holds must die with the array, so a new array is never taken for the old one."""
    import gc
    w = _BodyW((20, 20, 20))
    old = getattr(w, name)
    k = bricks.claim_key(w)
    assert id(old) not in k                                  # the old key held id(w.mat), id(w.eid), id(w.moving)
    setattr(w, name, np.zeros(old.shape, old.dtype))
    old = None
    gc.collect()
    assert bricks.claim_key(w) != k


@pytest.mark.parametrize("name", ["mat", "eid", "moving"])
def test_a_rebound_body_array_at_a_reused_address_is_not_taken_for_the_old_one(name):
    """Reply 15, catch 1: the body claim's key names each array it reads by its lifetime (weak reference, shape,
    dtype), not by `id`. A freed array's buffer is handed to a new, empty one; with no touch the old claim must
    not be served (the key built from the raw ids was equal)."""
    import gc
    shape = (20, 20, 20)
    for _ in range(40):
        w = _BodyW(shape)
        old = getattr(w, name)
        k = bricks.claim_key(w)
        addr, dt = old.ctypes.data, old.dtype
        old = None
        setattr(w, name, None)
        gc.collect()
        new = np.zeros(shape, dt)
        if new.ctypes.data == addr:
            setattr(w, name, new)
            assert bricks.claim_key(w) != k
            return
    pytest.skip("the allocator never reused the address in 40 tries")
