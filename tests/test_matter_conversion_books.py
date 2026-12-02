"""Repair lane R1 (2026-12-02): an INTERNAL conversion is not mass leaving the world.

Charring, melting and setting change what a cell holds, not how much matter there is; the laws that do them
call the matter-change gate with book_mass=False. Booked to `gone` instead, every material's total would stay
frozen at its old value while the cells held the new one (iron would never appear to melt, wood never to char).
The second half tests the gate's REPLACEMENT mode: a fill puts new matter at its own temperature, and the old
matter leaves with its heat.
"""
import numpy as np
import pytest

from src.voxel import matterchange as MC
from src.voxel import sim
from src.voxel.materials import AIR, AMBIENT, CHAR, FLUID, IRON, MIRON, STONE, WOOD


def _world():
    w = sim.World(8, 8, 8, voxel_cm=5)
    w.fill(0, 8, 0, 8, 0, 1, STONE)
    return w


def _heat(w, sl, t):
    w.E[sl] = (t - AMBIENT) * w.heat_capacity()[sl]


def _iron_and_melt(w):
    return w.total_mass(IRON) + FLUID[MIRON][0] * w.total_fluid(MIRON)


def test_melting_keeps_iron_plus_molten_iron_and_shows_the_melt():
    """MUTATION: book_mass left on in the melt law: total_fluid(MIRON) never rises and the iron never falls."""
    w = _world()
    w.fill(3, 5, 3, 5, 1, 3, IRON)
    sl = (slice(3, 5), slice(3, 5), slice(1, 3))
    _heat(w, sl, 1700.0)
    g0 = _iron_and_melt(w)
    seen = 0.0
    for t in range(20):
        w.step()
        assert _iron_and_melt(w) == pytest.approx(g0, abs=0.5), t
        seen = max(seen, FLUID[MIRON][0] * w.total_fluid(MIRON))
    assert seen > 50.0, "nothing melted"
    assert w.total_mass(IRON) < g0 - 50.0, "the iron's own total did not fall as it melted"


def test_setting_keeps_iron_plus_molten_iron_and_shows_the_iron_come_back():
    """MUTATION: book_mass left on in the freeze law: the solid total never rises while the melt cools."""
    w = _world()
    w.pour(3, 3, 1, MIRON, 40.0)
    _heat(w, (slice(3, 4), slice(3, 4), slice(1, 2)), 900.0)      # below iron's melting point: it sets
    g0 = _iron_and_melt(w)
    assert g0 == pytest.approx(FLUID[MIRON][0] * 40.0, rel=1e-3)
    for t in range(30):
        w.step()
        assert _iron_and_melt(w) == pytest.approx(g0, abs=0.5), t
    assert w.total_mass(IRON) > 0.5 * g0, "the melt did not set into iron"


def test_charring_moves_the_grams_from_wood_to_char_without_booking_them_to_gone():
    """MUTATION: book_mass left on in the char law: gone[WOOD] = +m and gone[CHAR] = -m, so total_mass(WOOD)
    stays at the old grams and total_mass(CHAR) reads zero while the cells hold the char."""
    w = _world()
    w.fill(3, 5, 3, 5, 1, 3, WOOD)
    sl = (slice(3, 5), slice(3, 5), slice(1, 3))
    w.smass[sl] *= 0.1                                            # thin enough to char at once
    _heat(w, sl, 600.0)
    m0 = w.total_mass(WOOD)
    w.step()
    assert w.total_mass(WOOD) == pytest.approx(0.0, abs=0.5)
    assert w.total_mass(CHAR) == pytest.approx(m0, abs=0.5)       # (the burn takes a few hundredths of a gram)
    assert w.gone.get(WOOD, 0.0) == pytest.approx(0.0, abs=1e-6)
    assert w.gone.get(CHAR, 0.0) == pytest.approx(0.0, abs=1e-6)


def test_a_replacement_leaves_with_its_heat_and_the_new_matter_comes_at_its_own_temperature():
    """MUTATION: the old rule (replace=False) keeps min(c1, c0)/c0 of a hot cell's heat on the new matter."""
    w = _world()
    w.fill(3, 4, 3, 4, 1, 2, IRON)
    _heat(w, (slice(3, 4), slice(3, 4), slice(1, 2)), 500.0)
    E0, m = w.total_energy(), (np.array([3]), np.array([3]), np.array([1]))
    rec = MC.matter_change(w, m, mat=STONE, smass=100.0, t_in=AMBIENT, book_mass=False, replace=True)
    assert abs(w.T()[3, 3, 1] - AMBIENT) < 1e-3
    assert rec.energy_J > 0.0                                      # the old heat went out
    assert w.total_energy() == pytest.approx(E0, rel=1e-9, abs=1e-6)   # ...to the books: nothing lost


def test_an_in_place_change_still_keeps_its_heat():
    w = _world()
    w.fill(3, 4, 3, 4, 1, 2, IRON)
    _heat(w, (slice(3, 4), slice(3, 4), slice(1, 2)), 500.0)
    m = (np.array([3]), np.array([3]), np.array([1]))
    MC.matter_change(w, m, smass=float(w.smass[3, 3, 1]) / 2.0)
    assert abs(w.T()[3, 3, 1] - 500.0) < 1.0


def test_a_fill_over_a_hot_cell_comes_at_ambient():
    """fill() is a build: what it replaces takes its heat away (before: the new stone kept the old iron's heat)."""
    w = _world()
    w.fill(3, 4, 3, 4, 1, 2, IRON)
    _heat(w, (slice(3, 4), slice(3, 4), slice(1, 2)), 500.0)
    w.fill(3, 4, 3, 4, 1, 2, STONE)
    assert abs(w.T()[3, 3, 1] - AMBIENT) < 1e-3
