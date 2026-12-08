"""Wave 16 lane SLOW: the room with three walking bodies ticked 3x slower than the standing one. Every cut here gives
the bits of the code it stands in for, and each test asks the definition beside the cut.

* `argwhere3` is `np.argwhere` of a 3-D mask (the claim of a body ran it on the whole lattice three times a tick);
* `_own_array` / `_owners_of` / `_hear_pairs` read the cells of a deed from the array the claim found;
* `_hot_make` leaves the per-cell tests out when the hottest cell is under every threshold;
* `moved_near` is the five comparisons and the six-neighbour spread of `_surface_geometry`;
* `_relax_split` is the support field of the world with its flesh taken out, relaxed on with the flesh;
* the step of a body lists the cells it enters and leaves by flat index, not by sets of tuples."""
import numpy as np
import pytest

from src.voxel import bricks as _BR, lazylaws as LL
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, BOIL, FLESH, STONE, WOOD
from src.voxel.scenes import _person
from src.voxel.support import SupportMixin
from src.voxel.window import argwhere3, moved_near


# ----------------------------------------------------------------------------------------- argwhere3
@pytest.mark.parametrize("shape,p", [((86, 98, 54), 0.001), ((9, 7, 5), 0.5), ((4, 4, 4), 0.0), ((4, 4, 4), 1.0)])
def test_argwhere3_is_argwhere(shape, p):
    rng = np.random.default_rng(3)
    m = rng.random(shape) < p
    a, b = argwhere3(m), np.argwhere(m)
    assert a.dtype == b.dtype and a.shape == b.shape and (a == b).all()
    big = rng.random((shape[0] + 2, shape[1], shape[2])) < p          # a non-contiguous view
    v = big[1:-1]
    assert (argwhere3(v) == np.argwhere(v)).all()


# ------------------------------------------------------------------------------------------ the world
def _room(n_people=2):
    w = BodyWorld(48, 36, 40, voxel_cm=5)
    w.fill(0, 48, 0, 36, 0, 1, STONE)                                   # the floor
    w.fill(0, 48, 0, 2, 1, 14, STONE)                                   # a wall
    people = [_person(w, 12 + 14 * i, 14 + 3 * i) for i in range(n_people)]
    for _ in range(6):
        w.step()
    return w, people


def _walk(w, p, dx):
    """The body one cell along x, by the exchange a step uses."""
    cells = np.argwhere(w._person_cells(p)[0]).astype(np.int64)
    sl = w._person_cells(p)[1]
    cells[:, 0] += sl[0].start or 0
    cells[:, 1] += sl[1].start or 0
    lifted = w._lift(tuple(cells.T))
    new = cells + np.array([dx, 0, 0])
    w._put(tuple(new.T), lifted)
    w._carry_own(p, dx, 0, 0)
    w._torque_solid = None


# --------------------------------------------------------------------------------------- the deed array
def test_own_array_is_the_cells_of_the_deed_and_owners_of_is_unchanged():
    w, people = _room()
    w._claim_bodies()
    for p in people:
        arr = w._own_array(p)
        assert arr is not None and arr.dtype == np.int64
        assert set(map(tuple, arr.tolist())) == set(map(tuple, map(lambda c: tuple(int(v) for v in c), p["_own"])))
    # the definition of `_owners_of`: the deed read cell by cell
    keys, who = [], []
    for i, q in enumerate(w.persons):
        own = q.get("_own")
        if own:
            c = np.fromiter((v for cell in own for v in cell), np.int64, count=3 * len(own)).reshape(-1, 3)
            keys.append(np.ravel_multi_index(c.T, w.shape))
            who.append(np.full(len(own), i, np.int64))
    k, pp = np.concatenate(keys), np.concatenate(who)
    o = np.argsort(k, kind="stable")
    a, b = w._owners_of()
    assert (a == k[o]).all() and (b == pp[o]).all()
    # a deed a mover shifted is another object: the array is not offered for it
    _walk(w, people[0], 1)
    assert w._own_array(people[0]) is None
    w._claim_bodies()
    assert w._own_array(people[0]) is not None


# -------------------------------------------------------------------------------------------- hot_make
def _hot_by_definition(w, h):
    skin = getattr(w, "skin", None)
    if skin is not None and skin.shape != w.shape:
        skin = None
    box = h.box
    if box is None:
        return True, True, False
    sk = skin[box] if skin is not None else 0.0
    T = h.T
    hi = T + (np.abs(sk) if skin is not None else 0.0)
    mat = w.mat[box]
    from src.voxel.materials import FLUID, OIL, _IGN_ARR
    warm = (hi >= _IGN_ARR[mat]) & (w.smass[box] > 0)
    oil = (w.fl[box] == OIL) & (w.fvol[box] > 0) & (hi >= FLUID[OIL][3])
    return (not (warm.any() or oil.any()), not ((T + sk) > BOIL).any(), bool(((T > 45.0) & (mat == AIR)).any()))


def test_hot_make_shortcuts_give_the_per_cell_answers():
    assert LL._EXACT32
    w, _ = _room(1)
    w.fill(30, 33, 20, 23, 1, 4, WOOD)
    for _ in range(3):
        w.step()
    seen = set()
    for heat in (0.0, 5.0e3, 4.0e5):                  # at rest, warm, past the wood's ignition point
        w.E[31, 21, 2] = heat
        w.E[40, 30, 20] = heat                        # and a cell of air
        _BR.touch_index(w, "E", (np.array([31, 40]), np.array([21, 30]), np.array([2, 20])))
        h = w._hot_make()
        got = (h.burn_asleep, h.skin_quiet, h.hot45)
        assert got == _hot_by_definition(w, h), (heat, got)
        seen.add(got)
        w.E[31, 21, 2] = 0.0
        w.E[40, 30, 20] = 0.0
        _BR.touch_index(w, "E", (np.array([31, 40]), np.array([21, 30]), np.array([2, 20])))
    assert len(seen) >= 2, "the three heats must not all give the same answers, or the test sees nothing"


# ------------------------------------------------------------------------------------------ moved_near
def test_moved_near_is_the_numpy_comparison_and_spread():
    rng = np.random.default_rng(5)
    shape = (12, 9, 7)
    gm, gs = rng.integers(0, 3, shape).astype(np.uint8), rng.random(shape)
    gf, gv = rng.integers(0, 2, shape).astype(np.uint8), rng.random(shape)
    gc = rng.random(shape).astype(np.float32)
    m, s, f, v, c = gm.copy(), gs.copy(), gf.copy(), gv.copy(), gc.copy()
    for arr, val in ((m, 7), (s, np.nan), (f, 9), (v, 5.0), (c, 3.0)):
        arr[tuple(rng.integers(0, n) for n in shape)] = val
    arr = m
    arr[0, 0, 0] = gm[0, 0, 0] ^ 1                       # on every corner (the spread must not wrap)
    arr[-1, -1, -1] = gm[-1, -1, -1] ^ 1
    moved = (gm != m) | (gs != s) | (gf != f) | (gv != v)
    moved |= (gc != c)
    near = moved.copy()
    near[1:] |= moved[:-1]
    near[:-1] |= moved[1:]
    near[:, 1:] |= moved[:, :-1]
    near[:, :-1] |= moved[:, 1:]
    near[:, :, 1:] |= moved[:, :, :-1]
    near[:, :, :-1] |= moved[:, :, 1:]
    mv, nr = np.zeros(shape, bool), np.zeros(shape, bool)
    moved_near(gm, m, gs, s, gf, f, gv, v, gc, c, mv, nr)
    assert (mv == moved).all() and (nr == near).all() and mv.any()


# --------------------------------------------------------------------------------------------- support
def _grip(w):
    return (w._grip_cells() | w._borne_cells()) if w.persons else frozenset()


def test_relax_split_is_the_definition_while_bodies_walk_and_the_stone_changes():
    w, people = _room()
    solid = w.mat != AIR
    assert SupportMixin._relax_split(w, solid, _grip(w)) is not None
    took = 0
    for t in range(14):
        _walk(w, people[t % 2], 1 if t < 7 else -1)
        if t == 9:
            w.fill(20, 22, 20, 22, 1, 6, STONE)            # the stone moves: the kept field is dropped
        if t == 11:
            w.smass[30, 1, 5] *= 0.3                       # a stone cell's mass moves: dropped too
            _BR.touch_index(w, "matter", (np.array([30]), np.array([1]), np.array([5])))   # (a writer reports)
        w.step()
        solid = w.mat != AIR
        grip = _grip(w)
        got = SupportMixin._relax_split(w, solid, grip)
        want = w._relax_slack_full(solid, grip)
        if got is not None:
            took += 1
            assert got.dtype == want.dtype and (got == want).all(), t
    assert took >= 10


def test_relax_split_stands_aside_for_a_load_that_is_not_flesh_and_for_no_flesh():
    w, people = _room(1)
    solid = w.mat != AIR
    grip = frozenset({(30, 20, 1)})                         # a stone cell held in a hand
    w.fill(30, 31, 20, 21, 1, 2, STONE)
    solid = w.mat != AIR
    assert SupportMixin._relax_split(w, solid, grip) is None
    # the public road still answers (the definition)
    assert (w._relax_slack(solid, grip) == w._relax_slack_full(solid, grip)).all()
    empty = BodyWorld(20, 20, 20, voxel_cm=5)
    empty.fill(0, 20, 0, 20, 0, 1, STONE)
    assert SupportMixin._relax_split(empty, empty.mat != AIR) is None


# ------------------------------------------------------------------------------------------------ steps
def test_a_walked_world_is_the_same_with_the_split_and_without_it(monkeypatch):
    def run(split):
        if not split:
            monkeypatch.setattr(SupportMixin, "_relax_split", lambda self, solid, grip=frozenset(): None)
        w, people = _room()
        for t in range(12):
            _walk(w, people[0], 1)
            w.step()
        out = (w.mat.tobytes(), w.E.tobytes(), w.smass.tobytes(), w.eid.tobytes())
        monkeypatch.undo()
        return out
    assert run(True) == run(False)


def test_relax_split_on_random_lattices_with_flesh_rubble_and_a_grip_of_flesh():
    """Random blocks of every material (flesh among them), part-full cells, rubble, and a grip on some of the flesh:
    the field relaxed on from the world without its flesh is the definition's, cell for cell. (The queue of the
    relaxation must be able to hold every solid cell the flesh wakes, not only the flesh it starts with: with a
    queue the size of the list a wake overran it and flesh cells stayed unsupported.)"""
    from src.voxel.materials import ASH, GLASS, IRON
    from src.voxel.sim import World
    rng = np.random.default_rng(23)
    used = 0
    for trial in range(30):
        shape = tuple(int(v) for v in rng.integers(3, 26, 3))
        w = World(*shape, voxel_cm=int(rng.choice([5, 10])))
        for _ in range(4 * max(shape)):
            lo = rng.integers(0, np.array(shape))
            hi = np.minimum(lo + rng.integers(1, 8, 3), shape)
            w.fill(int(lo[0]), int(hi[0]), int(lo[1]), int(hi[1]), int(lo[2]), int(hi[2]),
                   int(rng.choice([0, STONE, WOOD, IRON, GLASS, ASH, FLESH])),
                   frac=float(rng.choice([1.0, 0.6, 0.3, 0.1])))
        w.rubble = (rng.random(shape) < 0.15) & (rng.random(shape) < 0.9)
        solid = w.mat != AIR
        fl = np.argwhere(w.mat == FLESH)
        pick = fl[rng.random(len(fl)) < 0.2] if len(fl) else fl
        for grip in (frozenset(), frozenset(map(tuple, pick))):
            rub = w.rubble.copy()
            got = SupportMixin._relax_split(w, solid, grip)
            w.rubble = rub
            want = w._relax_slack_full(solid, grip)
            if got is not None:
                used += 1
                assert got.dtype == want.dtype and np.array_equal(got, want), (trial, len(grip))
    assert used >= 20
