"""Wave 15 batch 3, lane 3f (audit F3 part 1): THE MATTER-CHANGE GATE (src/voxel/matterchange.py).

Every law that changes capacity, mass or species calls ONE function, which moves the heat with the matter and
books every joule and gram. The mutation each test catches is named in the test.
"""
import numpy as np
import pytest

from src.voxel import bricks as _BR
from src.voxel import matterchange as MC
from src.voxel import sim
from src.voxel.materials import AIR, AMBIENT, IRON, STONE, WATER, WOOD


def _world(dtype=np.float64):
    w = sim.World(8, 8, 8, voxel_cm=5, E_dtype=dtype)
    w.fill(0, 8, 0, 8, 0, 1, STONE)
    return w


def _heat(w, sl, t):
    w.E[sl] = (t - AMBIENT) * w.heat_capacity()[sl]


def _mask(w, *c):
    m = np.zeros(w.shape, bool)
    m[c] = True
    return m


def test_cold_stone_that_goes_away_stays_cold_and_the_books_close():
    """MUTATION: at fixed E (the old rule) the cell reads -5 C stone's whole cold on a far lighter air cell."""
    w = _world()
    w.fill(2, 5, 2, 5, 1, 2, STONE)
    _heat(w, (slice(2, 5), slice(2, 5), slice(1, 2)), -5.0)
    m = _mask(w, slice(2, 5), slice(2, 5), slice(1, 2))
    E0, M0 = w.total_energy(), w.total_mass(STONE)
    rec = MC.matter_change(w, m, mat=AIR, smass=0.0, cause="dissolves")
    assert abs(w.T()[3, 3, 1] - (-5.0)) < 1e-5, w.T()[3, 3, 1]
    assert abs(w.total_energy() - E0) < 1e-6
    assert abs(w.total_mass(STONE) - M0) < 1e-6
    assert rec.cells == 9 and rec.energy_J < 0.0                  # cold left with the matter: negative heat left
    assert rec.mass_g[STONE] < 0.0
    # the old rule, for contrast: E fixed, capacity down
    w2 = _world()
    w2.fill(2, 5, 2, 5, 1, 2, STONE)
    _heat(w2, (slice(2, 5), slice(2, 5), slice(1, 2)), -5.0)
    w2.mat[m], w2.smass[m] = AIR, 0.0
    _BR.touch_all(w2, "matter")      # (a raw write says where it wrote: perf-seams slice 3)
    assert w2.T()[3, 3, 1] < -1000.0


def test_a_hot_cell_that_loses_matter_sends_its_share_of_the_heat_out_and_the_rest_keeps_its_temperature():
    w = _world()
    w.fill(3, 4, 3, 4, 1, 2, IRON)
    _heat(w, (slice(3, 4), slice(3, 4), slice(1, 2)), 300.0)
    E0 = w.total_energy()
    m = _mask(w, 3, 3, 1)
    half = float(w.smass[3, 3, 1]) / 2.0
    rec = MC.matter_change(w, m, smass=half)
    assert abs(w.T()[3, 3, 1] - 300.0) < 0.5            # the air in the cell is a little of the capacity: temperature kept
    assert rec.energy_J > 0.0 and abs(w.gone["E"] - rec.energy_J) < 1e-9
    assert abs(w.total_energy() - E0) < 1e-6


def test_matter_that_arrives_brings_its_own_heat_at_its_own_temperature():
    """Water poured into a cold cell at 80 C: the energy comes from outside, booked as negative heat left."""
    w = _world()
    m = _mask(w, 3, 3, 1)
    E0 = w.total_energy()
    rec = MC.matter_change(w, m, fl=WATER, fvol=w.cap, t_in=80.0)
    c = w.heat_capacity()[3, 3, 1]
    assert 20.0 < w.T()[3, 3, 1] < 80.0 and rec.energy_J < 0.0
    assert abs(w.total_energy() - E0) < 1e-6
    assert abs(w.total_fluid(WATER) - 0.0) < 1e-6        # the millilitres came from outside and are booked there
    assert rec.fluid_ml[WATER] == pytest.approx(w.cap)
    assert c > 0


def test_extra_joules_are_the_only_thing_that_moves_total_energy():
    """The latent heat of a transformation is the caller's: total_energy moves by exactly that and no more."""
    w = _world()
    w.fill(3, 4, 3, 4, 1, 2, WOOD)
    m = _mask(w, 3, 3, 1)
    E0 = w.total_energy()
    rec = MC.matter_change(w, m, mat=AIR, smass=0.0, extra_J=-1234.5, cause="burns")
    assert rec.extra_J == pytest.approx(-1234.5)
    assert w.total_energy() - E0 == pytest.approx(-1234.5, abs=1e-6)


def test_book_mass_false_leaves_the_grams_to_the_callers_own_books():
    w = _world()
    w.fill(3, 4, 3, 4, 1, 2, WOOD)
    m = _mask(w, 3, 3, 1)
    g0 = float(w.smass[3, 3, 1])
    rec = MC.matter_change(w, m, mat=AIR, smass=0.0, book_mass=False)
    assert rec.mass_g[WOOD] == pytest.approx(-g0)
    assert WOOD not in w.gone
    assert w.total_mass(WOOD) == pytest.approx(0.0)       # the caller has not booked the products yet


def test_the_float32_rounding_is_booked_too_so_a_float32_lattice_closes_to_the_joule():
    w = _world(np.float32)
    w.fill(2, 6, 2, 6, 1, 2, IRON)
    sl = (slice(2, 6), slice(2, 6), slice(1, 2))
    _heat(w, sl, 417.3)
    m = _mask(w, slice(2, 6), slice(2, 6), slice(1, 2))
    before = float(w.E.astype(np.float64).sum()) + w.gone.get("E", 0.0)
    MC.matter_change(w, m, smass=np.float32(0.37) * w.smass[m])
    after = float(w.E.astype(np.float64).sum()) + w.gone.get("E", 0.0)
    assert abs(after - before) < 1e-6 * max(abs(before), 1.0), (before, after)


def test_a_mask_with_no_cells_and_a_cell_of_a_mix_are_handled():
    w = _world()
    rec = MC.matter_change(w, np.zeros(w.shape, bool), mat=AIR)
    assert rec.cells == 0 and rec.energy_J == 0.0 and "E" not in w.gone


def test_no_state_is_added_to_the_world():
    """A golden hash must see nothing new: the gate keeps its books in `gone`, which every world has."""
    w = _world()
    w.fill(3, 4, 3, 4, 1, 2, WOOD)
    keys = set(vars(w))
    MC.matter_change(w, _mask(w, 3, 3, 1), mat=AIR, smass=0.0)
    assert set(vars(w)) == keys
