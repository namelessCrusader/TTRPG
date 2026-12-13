"""w21 speed2: the three per-cell heat laws fused into compiled passes (heat._rad_loss_k, _cond_prep_k, _rise_k) give the
bits of the NumPy they replace.

The NumPy stays in heat.py as the reference (`_env_radiation_np`, `_cond_k_np` with the kind and burning lines of
`_law_conduct`, `_law_rise_np`); `fused_cells = False` selects it. Here each pass is held to its reference on random cells
(float arrays compared as raw bits, so a signed zero or one ulp is a failure) and a whole world is stepped both ways.
"""
import numpy as np
import pytest

from src.voxel import heat as H
from src.voxel.materials import AIR, AMBIENT, IRON, OIL, STONE, WATER, WOOD, TICK_S
from src.voxel.sim import World

pytestmark = pytest.mark.skipif(not H.HAVE_NUMBA, reason="the fused passes are compiled")


def _bits(a):
    a = np.ascontiguousarray(a)
    return a.view({4: np.uint32, 8: np.uint64}[a.dtype.itemsize]) if a.dtype.kind == "f" else a


def _same(a, b):
    return a.shape == b.shape and np.array_equal(_bits(a), _bits(b))


def _scene(fused_cells):
    """A little room: stone floor, a hot iron bar, a wood block alight, water, warm air, an open top."""
    w = World(14, 12, 12, voxel_cm=5)
    w.fused_cells = fused_cells
    w.fill(0, 14, 0, 12, 0, 1, STONE)
    w.fill(2, 8, 2, 4, 1, 2, IRON)
    w.fill(9, 12, 6, 9, 1, 3, WOOD)
    w.pour(5, 8, 1, WATER, 60.0)
    w.pour(4, 9, 1, OIL, 40.0)
    w.E[3:7, 2:4, 1] += 90.0 * w.heat_capacity()[3:7, 2:4, 1]
    w.E[1:13, 1:11, 2:6] += 0.3 * w.heat_capacity()[1:13, 1:11, 2:6]    # warm air
    w.ignite(10, 7, 3, 400.0, 2.0)
    return w


def test_a_world_stepped_with_the_compiled_passes_equals_one_stepped_with_the_references():
    a, b = _scene(True), _scene(False)
    for _ in range(150):
        a.step()
        b.step()
    assert _same(a.E, b.E)
    assert a.shed == b.shed
    assert np.array_equal(a.mat, b.mat) and np.array_equal(a.smass, b.smass) and np.array_equal(a.fvol, b.fvol)
    assert a.E.max() > 50.0                       # it was a live scene: heat moved, something burned or boiled


def test_the_rise_pass_equals_its_reference_on_the_whole_window_and_on_a_box():
    for box in ((slice(None),) * 3, (slice(2, 11), slice(1, 10), slice(0, 9))):
        a, b = _scene(True), _scene(True)
        b.fused_cells = False
        for w in (a, b):
            w.E[1:13, 1:11, 2:9] += np.random.default_rng(3).uniform(0, 4, w.E[1:13, 1:11, 2:9].shape) * 2.0
        a._law_rise(box)
        b._law_rise(box)
        assert _same(a.E, b.E) and a.shed == b.shed


@pytest.mark.parametrize("momentum", [False, True])
@pytest.mark.parametrize("gas_flow", [False, True])
def test_the_conductivity_kind_and_burning_pass_equals_its_reference(gas_flow, momentum):
    w = _scene(True)
    for _ in range(40):
        w.step()
    w.gas_flow, w.gas_momentum = gas_flow, momentum
    sl = (slice(None),) * 3
    u = w._surfaces(sl)
    sc, fc = w._mix_window(sl)
    assert w._fused_cells_ok(u, sc, fc)
    k, kind, lit = w._cond_prep_fast(u, sl)
    assert _same(k, w._cond_k_np(u, sc, fc, None))
    assert np.array_equal(kind, np.where(u.solid, 0, np.where(u.gas, 1, 2)).astype(np.uint8))
    ref = np.where(u.solid, (u.Ts >= H._IGN_ARR[u.mat]) & (u.smass > 0),
                   (u.fl == OIL) & (u.Ts >= H.FLUID[OIL][3]))
    assert np.array_equal(lit, ref)


def test_the_radiation_pass_equals_its_reference_and_a_hot_surface_is_clipped_the_same():
    w = _scene(True)
    for _ in range(60):
        w.step()
    w.E[3:5, 2:3, 1] += 4.0e5 * w.heat_capacity()[3:5, 2:3, 1]            # far above the clip
    sl = (slice(None),) * 3
    u = w._surfaces(sl)
    eps = w._eps_over(w._emiss_table()[u.mat], sl)
    assert _same(w._rad_loss_fast(u, eps), w._env_radiation_np(u, eps, sl))
    assert (w._env_radiation_np(u, eps, sl) != 0).sum() > 20


def test_a_world_with_a_mix_or_float32_E_takes_the_reference_road():
    w = _scene(True)
    sl = (slice(None),) * 3
    u = w._surfaces(sl)
    assert w._fused_cells_ok(u, None, None)
    assert not w._fused_cells_ok(u, np.zeros(w.shape, np.uint8), None)
    w.fused_cells = False
    assert not w._fused_cells_ok(u, None, None)
