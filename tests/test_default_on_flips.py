"""BATCH 3c, the default-on flips (owner W15-Q8: a gate flips for every world once measured under its
ceiling, each flip a declared diff). What flipped, and what stayed off with its measured number.

ON for every world now: the reaction runner and the Fick kernel (they start, with the catalogue's
default rows, the first time the world holds matter they can act on), mech_menu, door_route,
aid_menu, heat_history, lazy_exact, and cold (OutsideMixin is World's first base; ColdWorld is World).
OFF, over their ceiling: body heat (BodyWorld), grip_law, the gas flow, the stance footprint.
"""
import numpy as np

from src.voxel import scenes_mixtures as MX
from src.voxel import scenes_reactions as S
from src.voxel.sim import World
from src.voxel.materials import STONE, AIR


def test_the_gates_that_flipped_are_on_and_the_ones_over_their_ceiling_are_off():
    for name in ("mech_menu", "door_route", "aid_menu", "heat_history", "lazy_exact", "rx_default", "fk_default"):
        assert getattr(World, name) is True, name
    for name in ("grip_law", "stance_footprint"):
        assert getattr(World, name) is False, name
    from src.voxel import air
    from src.voxel.bodyworld import BodyWorld
    from src.voxel.coldworld import ColdWorld
    assert ColdWorld is World and BodyWorld.__mro__[1].__name__ == "BodyHeatMixin"
    assert air.GAS_FLOW is False


def test_a_world_with_nothing_for_the_rows_to_act_on_never_starts_them():
    w = World(12, 12, 12, voxel_cm=10)
    w.fill(0, 12, 0, 12, 0, 1, STONE)
    for _ in range(90):
        w.step()
    assert w.rx is None and w.fk is None and w.chemclk is None


def test_the_first_mix_starts_the_default_rows_and_the_kernel():
    w = MX.brine_pot(MX.BRINE20)
    assert w.rx is None and w.fk is None
    for _ in range(3):
        w.step()
    assert [r.id for r in w.rx.rows] == list(World.DEFAULT_RX_ROWS)
    assert list(w.fk.species) == list(World.DEFAULT_FICK_SPECIES) and not w.fk.wood
    assert "carbonate_pore" not in [r.id for r in w.rx.rows]       # one carbonation law per lump


def test_a_pure_lump_of_a_reactant_starts_the_runner_and_equals_the_explicit_runner():
    def build(explicit):
        w = World(5, 5, 5, voxel_cm=5)
        w.fill(0, 5, 0, 5, 0, 1, STONE)
        S._lump(w, (2, 2, 1), 16, 100.0)                           # calcite
        if explicit:
            w.set_reactions(["calcine"])
        return w
    a, b = build(True), build(False)
    for _ in range(130):
        for w in (a, b):
            w.E[2, 2, 1] = np.float32((1000.0 - 20.0) * float(w.heat_capacity()[2, 2, 1]))   # held at 1000 C: a kiln fire
            w.step()
    assert b.rx is not None and b.rx.extents["calcine"] > 0.0 and a.rx.extents == b.rx.extents
    assert np.array_equal(a.smass, b.smass) and np.array_equal(a.mat, b.mat)


def test_a_scene_that_names_its_rows_keeps_them_and_an_explicit_off_stays_off():
    w, _cell = S.slake_cell()
    for _ in range(3):
        w.step()
    assert [r.id for r in w.rx.rows] == ["slake"]
    v = MX.brine_pot(MX.BRINE20)
    v.reactions_off()
    v.fick_off()
    for _ in range(90):
        v.step()
    assert v.rx is None and v.fk is None


def test_the_class_switch_off_is_the_old_world(monkeypatch):
    monkeypatch.setattr(World, "rx_default", False)
    monkeypatch.setattr(World, "fk_default", False)
    w = MX.brine_pot(MX.BRINE20)
    for _ in range(90):
        w.step()
    assert w.rx is None and w.fk is None


def test_a_wood_pool_starts_the_kernel_with_the_wood_hook():
    w, _cells = S.wood_plank()
    w.fick_off()
    w.fk_default = True
    for _ in range(3):
        w.step()
    assert w.fk is not None and w.fk.wood


def test_a_bare_world_can_be_given_a_climate_and_with_none_it_is_the_indoor_world():
    from src.voxel import climate as K
    w = World(20, 16, 10, voxel_cm=10)
    w.fill(0, 20, 0, 16, 0, 1, STONE)
    assert w.climate is None
    w.set_climate(K.Climate.reference(t_c=-5.0), soak=True)
    for _ in range(10):
        w.step()
    assert w.t_out is not None
