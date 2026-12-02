"""The pressure solve's compiled matrix-vector product is the numpy one to the bit (wave 15, lane 3e).

`_pcg` spends most of its time in `L v`. `_mv_nb` does that sum in one pass, the same float64
operations in the same order for every cell, so the compiled solve gives the same pressure, bit
for bit, as the numpy one (the definition)."""
import numpy as np
import pytest

from src.voxel import gasflow
from src.voxel.gasflow import _mv_nb, _pcg, _sl



@pytest.fixture(autouse=True)
def _gate_on(monkeypatch):
    """The gas flow is a gate (wave 15 batch 3, repair 3r), off in a new world. These tests are
    about the flow, so every world they build starts with the gate on."""
    from src.voxel import air
    monkeypatch.setattr(air, "GAS_FLOW", True)

def _problem(shape, seed):
    rng = np.random.default_rng(seed)
    cond = []
    for ax in range(3):
        s = list(shape)
        s[ax] -= 1
        c = rng.random(s)
        c[rng.random(s) < 0.2] = 0.0                      # walls
        cond.append(c)
    D = np.zeros(shape)
    for ax in range(3):
        D[_sl(ax, slice(None, -1))] += cond[ax]
        D[_sl(ax, slice(1, None))] += cond[ax]
    D += (rng.random(shape) < 0.05) * 0.5                 # a cell with a way out (the open edge)
    return rng, cond, D


@pytest.mark.parametrize("shape", [(5, 4, 6), (1, 7, 3), (9, 1, 1), (12, 10, 8)])
def test_the_compiled_matrix_product_is_the_numpy_one_to_the_bit(shape):
    rng, cond, D = _problem(shape, 3)
    v = rng.normal(size=shape)
    y = D * v
    for ax in range(3):
        a, b = _sl(ax, slice(None, -1)), _sl(ax, slice(1, None))
        y[a] -= cond[ax] * v[b]
        y[b] -= cond[ax] * v[a]
    got = _mv_nb(D, v, cond[0], cond[1], cond[2], np.empty_like(v))
    assert got.tobytes() == y.tobytes()


def test_the_compiled_solve_and_the_numpy_solve_agree_to_the_bit():
    shape = (10, 9, 8)
    rng, cond, D = _problem(shape, 7)
    active = D > 0
    d = np.where(active, rng.normal(size=shape), 0.0)
    d -= d[active].mean() * 0.0
    x0 = np.zeros(shape)
    a = _pcg(x0.copy(), d, cond, D, active, 1e-8, 200, True)
    b = _pcg(x0.copy(), d, cond, D, active, 1e-8, 200, False)
    assert a[0].tobytes() == b[0].tobytes() and a[1:] == b[1:]


def test_the_compiled_heat_placement_is_the_numpy_one_to_the_bit():
    """`_gf_heat` (the kinetic-energy books putting joules into the heat of the gas) compiled
    against its numpy lines, to the bit, with walls, liquid-filled voxels and signed joules."""
    from src.voxel.gasflow import _block_sum, _gf_place_nb
    from src.voxel.materials import AIR, STONE
    rng = np.random.default_rng(11)
    cs = 4
    shape = (11, 9, 13)
    nc = tuple(-(-n // cs) for n in shape)
    mat = np.where(rng.random(shape) < 0.3, STONE, AIR).astype(np.uint8)
    fvol = np.where(rng.random(shape) < 0.1, 500.0, 0.0).astype(np.float32)
    E = rng.normal(size=shape) * 10.0
    w = rng.normal(size=nc) * 1e-3
    gas = (mat == AIR) & (fvol <= 10.0)
    ng = _block_sum(gas.astype(np.float32), cs).astype(np.float64)
    per = np.where(ng > 0, w / np.maximum(ng, 1.0), 0.0)
    up = np.repeat(np.repeat(np.repeat(per, cs, 0), cs, 1), cs, 2)[:shape[0], :shape[1], :shape[2]]
    want = E.copy()
    want += np.where(gas, up, 0.0).astype(E.dtype)
    got = E.copy()
    _gf_place_nb(got, mat, fvol, AIR, np.float32(10.0), np.ascontiguousarray(w), cs)
    assert got.tobytes() == want.tobytes()


def _numpy_ends(gas, E0, C, f0, carried, bound):
    """The numpy lines of `_gf_carry`'s end, `_gf_bound` and the tail flush: the definition."""
    E1 = np.where(gas, f0, E0 + (f0 - carried))
    shed = 0.0
    if bound:
        th = np.where(gas, E0 / C, -np.inf)
        hi = th.copy()
        for ax in range(3):
            lo_, up_ = _sl(ax, slice(None, -1)), _sl(ax, slice(1, None))
            nxt = hi.copy()
            nxt[lo_] = np.maximum(nxt[lo_], hi[up_])
            nxt[up_] = np.maximum(nxt[up_], hi[lo_])
            hi = nxt
        cap = np.maximum(hi, 0.0) * C
        cap = cap + 1e-5 * np.abs(cap) + 1e-9
        over = gas & (E1 > cap)
        shed = float(np.where(over, E1 - cap, 0.0).sum(dtype=np.float64))
        E1 = np.where(over, cap, E1)
    rest = gas & (E1 != 0.0) & (np.abs(E1) < 1e-9)
    shed += float(E1[rest].sum(dtype=np.float64))
    return np.where(rest, 0.0, E1), shed, int(rest.sum())


def test_the_compiled_carry_ends_are_the_numpy_lines_to_the_bit():
    """`_gf_carry`'s first and last lines, `_gf_bound` and the flush of tails, compiled
    (`_gf_pre_nb`, `_gf_post_nb`) against the numpy lines that define them: E1 to the bit (the
    joules taken out are the same sum in another order: equal to 1e-9 of themselves), with
    solids, porous solids, voxels above their neighbours' flame, tails of 1e-11 J, bound on and off."""
    from src.voxel.gasflow import _gf_post_nb, _gf_pre_nb
    rng = np.random.default_rng(5)
    shape = (9, 8, 7)
    gas = rng.random(shape) < 0.7
    por = np.where(gas, 1.0, rng.random(shape) * 0.5).astype(np.float32)
    C = (0.02 + rng.random(shape)).astype(np.float32)
    E0 = rng.normal(size=shape) * 30.0 * C
    cair = np.float32(0.15)
    want = np.where(gas, E0, (por * cair) * (E0 / C)).astype(np.float32)
    got = np.empty(shape, np.float32)
    _gf_pre_nb(E0, C, por, gas, cair, got)
    assert got.tobytes() == want.tobytes()
    f0 = (want + rng.normal(size=shape).astype(np.float32) * 20.0 * C).astype(np.float32)
    f0[rng.random(shape) < 0.05] *= 40.0                    # some voxels collect heat past any flame
    tails = np.unravel_index(np.flatnonzero(gas)[[1, 4, 7]], shape)
    f0[tails] = (1e-12, -3e-11, 5e-14)                       # the far tail of the mixing
    for bound in (True, False):
        want_E, shed, n_rest = _numpy_ends(gas, E0, C, f0, want, bound)
        assert n_rest >= 3
        out = np.empty(shape)
        j = _gf_post_nb(E0, C, gas, f0, want, bound, out, np.empty(shape), np.empty(shape), 1e-9)
        assert out.tobytes() == np.asarray(want_E, np.float64).tobytes()
        assert j == pytest.approx(shed, rel=1e-9, abs=1e-12)
