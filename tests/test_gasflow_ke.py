"""The gas flow's kinetic energy is on the books (wave 15, batch 3, lane 3e; audit F1).

`gas_ke_J` holds what the flow has (J), the work buoyancy did on it (paid out of the heat of the
gas), what a moving surface or the wind put in from outside, and what drag, mixing and the edge
gave back to the heat. `total_energy()` includes the kinetic energy, so it moves only by the work
put in from outside (`push`, `wind_in`). Each test is small (under 30 s).
"""
import numpy as np
import pytest

from src.voxel.gasflow import _ke_J
from src.voxel.materials import STONE, TICK_S
from src.voxel.scenes_push import bellows
from src.voxel.sim import World

H = 0.2                                              # a cell, m



@pytest.fixture(autouse=True)
def _gate_on(monkeypatch):
    """The gas flow is a gate (wave 15 batch 3, repair 3r), off in a new world. These tests are
    about the flow, so every world they build starts with the gate on."""
    from src.voxel import air
    monkeypatch.setattr(air, "GAS_FLOW", True)

def _plume(seconds, watts=3000.0):
    n = 36
    w = World(n, n, 64, voxel_cm=5)
    w.fill(0, n, 0, n, 0, 1, STONE)
    e0, put = w.total_energy(), 0.0
    for _ in range(int(seconds / TICK_S)):
        w.E[16:20, 16:20, 1:5] += watts * TICK_S / 64
        put += watts * TICK_S
        w.step()
    return w, e0, put


def test_a_world_with_nothing_warm_has_no_flow_and_no_book():
    w = World(24, 24, 24, voxel_cm=5)
    w.fill(0, 24, 0, 24, 0, 1, STONE)
    for _ in range(30):
        w.step()
    assert "gas_ke_J" not in w.__dict__ and w.books()["gas_ke_J"] == {}


def test_a_plume_books_its_kinetic_energy_and_the_total_closes_to_the_heat_put_in():
    w, e0, put = _plume(6.0)
    b = w.books()["gas_ke_J"]
    assert b["ke"] > 0.0 and b["buoyancy"] >= b["ke"] > 0.0 and b["dissipated"] >= 0.0
    assert b["push"] == 0.0 and b["wind_in"] == 0.0
    # the book is the energy of the speeds, to the bit
    assert b["ke"] == pytest.approx(_ke_J(w._gf["u"], H), rel=1e-12)
    # buoyancy work in, dissipation out, what is left is the kinetic energy
    assert b["buoyancy"] - b["dissipated"] == pytest.approx(b["ke"], rel=1e-9, abs=1e-12)
    # the whole world, kinetic energy included, holds what was put in (float rounding of E only)
    assert abs(w.total_energy() - e0 - put) < 1e-6 * put


def test_the_work_buoyancy_does_comes_out_of_the_heat_of_the_gas():
    """Same plume with the kinetic energy left out of the total: the heat is LOWER by what the
    flow holds (the gas cooled by the work it did), to the energy booked."""
    w, e0, put = _plume(4.0)
    b = w.books()["gas_ke_J"]
    heat_only = w.total_energy() - b["ke"]
    assert (e0 + put) - heat_only == pytest.approx(b["ke"], rel=2e-3, abs=2e-3)


def test_a_surface_that_pushes_the_gas_is_an_input_the_total_gains_exactly_that_work():
    br = bellows(speed=0.3, stroke=0.3)
    e0 = br.w.total_energy()
    br.start(1.0)
    br.step(30)
    b = br.w.books()["gas_ke_J"]
    assert b["push"] > 0.0
    gained = br.w.total_energy() - e0
    assert gained == pytest.approx(b["push"] + b["wind_in"], rel=0.02)


def test_a_flow_that_dies_hands_its_energy_back_as_heat():
    w, e0, put = _plume(3.0)
    for _ in range(1500):                              # the fire is out, the drag takes the flow
        w.step()
    b = w.books()["gas_ke_J"]
    assert b["ke"] < 0.1 * b["buoyancy"]
    assert abs(w.total_energy() - e0 - put) < 1e-6 * put
