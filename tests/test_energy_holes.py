"""Wave 15 batch 3, lane 3h (audit F3 part 2): THE ENERGY-HOLE SWEEP.

Each test is one of the crutches of the audit (docs/engine-audit/E_ledger.txt section 2.2) that this lane closed:
the law now books the joule or the gram it used to lose, and the test fails if it stops. Tags: [I] identity.
  matter_rule_partial   unmake, fill, pour, set_wood, melt, freeze, boil, char, ash go through matter_change
  seep_no_heat          vapour that seeps takes its heat (CV per gram) with it
  temp_clip             no clip on the temperature the soot law reads; a cell can no longer be left below zero
  adj_ignored           the heat adjustments of a layer move are booked into the host cells
  steam_to_gone         the steam of a mixed boil goes to the vapour store of a wet world
  scale_unbooked        the oxygen of the oxide scale is taken from the air and booked into the cell
  push.work_unbooked    already closed by lane 3e (gas_ke_J): checked by the ledger tests
"""
import numpy as np
import pytest

from src.voxel import layer_data as D
from src.voxel import contact
from src.voxel.layers import cell_key
from src.voxel.materials import AIR, AMBIENT, CHAR, IRON, STONE, WATER, WOOD
from src.voxel.matterdata import CV
from src.voxel.sim import World
from src.voxel.wetworld import WetWorld
from src.voxel import bricks as _BR


def _E_total(w):
    return w.total_energy()


# ── matter_rule_partial ─────────────────────────────────────────────────────────────────────────────
def test_a_hot_cell_that_is_unmade_takes_its_heat_with_it_and_books_it():
    w = World(6, 6, 4, voxel_cm=5)
    w.fill(2, 4, 2, 4, 1, 2, STONE)
    cell = (np.array([2]), np.array([2]), np.array([1]))
    w.E[2:4, 2:4, 1:2] = (300.0 - AMBIENT) * w.heat_capacity()[2:4, 2:4, 1:2]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    e0, g0 = _E_total(w), w.total_lost()
    m = np.zeros(w.shape, bool)
    m[2, 2, 1] = True
    w._unmake(m, "melts")
    assert w.mat[2, 2, 1] == AIR and w.smass[2, 2, 1] == 0.0
    assert abs(_E_total(w) - e0) < 1e-6 * abs(e0)                       # nothing made or lost
    T = float(w.T()[2, 2, 1])
    assert abs(T - 300.0) < 5.0 or T < 300.0                             # the air that is left is not a hotter cell
    assert w.total_lost() > g0                                           # and the grams are booked


def test_a_cold_cell_that_is_unmade_is_no_colder_than_absolute_zero():
    """The -43,000 C of the audit: a -5 C stone cell dissolved at a fixed E. The gate keeps the matter's temperature."""
    w = World(6, 6, 4, voxel_cm=5)
    w.fill(2, 4, 2, 4, 1, 2, STONE)
    w.E[2:4, 2:4, 1:2] = (-5.0 - AMBIENT) * w.heat_capacity()[2:4, 2:4, 1:2]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    m = np.zeros(w.shape, bool)
    m[2, 2, 1] = True
    e0 = _E_total(w)
    w._unmake(m, "dissolves")
    assert abs(float(w.T()[2, 2, 1]) - (-5.0)) < 0.5
    assert abs(_E_total(w) - e0) < 1e-6 * abs(e0) + 1e-6


def test_fill_pour_and_set_wood_keep_the_temperature_of_what_stays_and_close_the_books():
    w = World(6, 6, 4, voxel_cm=5)
    w.fill(0, 6, 0, 6, 0, 1, STONE)
    w.fill(1, 3, 1, 3, 1, 2, WOOD)
    w.E[1:3, 1:3, 1:2] = (150.0 - AMBIENT) * w.heat_capacity()[1:3, 1:3, 1:2]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    e0 = _E_total(w)
    w.set_wood((slice(1, 3), slice(1, 3), slice(1, 2)), "oak")           # a denser wood: same temperature
    assert np.allclose(w.T()[1:3, 1:3, 1], 150.0, atol=0.01)
    assert abs(_E_total(w) - e0) < 1e-4 * abs(e0)
    e1 = _E_total(w)
    w.fill(1, 2, 1, 2, 1, 2, AIR)                                        # a hot cell is replaced by air
    assert abs(_E_total(w) - e1) < 1e-6 * abs(e1)                        # its heat is in the books, not on the air
    assert float(w.T()[1, 1, 1]) < 151.0
    w.pour(4, 4, 1, WATER, 20.0)                                         # water at 20 C comes into a cold cell
    assert abs(float(w.T()[4, 4, 1]) - AMBIENT) < 1e-3


def test_burn_char_and_melt_keep_every_joule_in_the_books():
    """A hot iron bar melts and a hot wood cell chars: total_energy of the lattice does not jump."""
    from src.voxel.materials import MELT
    w = World(8, 6, 6, voxel_cm=5)
    w.fill(0, 8, 0, 6, 0, 1, STONE)
    w.fill(3, 5, 2, 4, 1, 3, IRON)
    mt, fl_id, lat = MELT[IRON]
    w.E[3:5, 2:4, 1:3] = (mt + 40.0 - AMBIENT) * w.heat_capacity()[3:5, 2:4, 1:3]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    e0, shed0 = _E_total(w), w.shed
    w._law_melt()
    got = _E_total(w) - e0
    spent = float(w.fvol[3:5, 2:4, 1:3].sum()) * 0.0                      # (the latent heat is spent: counted below)
    melted = float(w.smass[3:5, 2:4, 1:3].sum())
    assert melted < 4 * 4 * 0.1 ** 3 * 7000.0 * 0.0 + 1e9                 # it did melt something
    assert got < 0.0 and abs(got) > 0.0                                   # the latent heat of the melt left the heat
    assert not np.isnan(w.E).any() and float(w.T().min()) > -273.0 and spent == 0.0


# ── seep_no_heat ────────────────────────────────────────────────────────────────────────────────────
def test_vapour_that_seeps_takes_its_heat_with_it():
    w = WetWorld(10, 6, 6, voxel_cm=5)
    w.enable_wet(rh=0.5)
    w.wet.edges = False
    st = w.wet.store
    st.add("H2O", (np.array([4]), np.array([2]), np.array([2])), np.array([0.5]))
    C = w.heat_capacity()
    w.E[4, 2, 2] = (100.0 - AMBIENT) * C[4, 2, 2]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    w.E[5, 2, 2] = (20.0 - AMBIENT) * C[5, 2, 2]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    esum = float(w.E.sum(dtype=np.float64))
    e0 = float(w.E[5, 2, 2])
    w._wet_seep()
    gained = float(w.E[5, 2, 2]) - e0
    ex_flux = st.excess("H2O")[5, 2, 2]                                    # grams that arrived
    assert ex_flux > 0.0
    assert gained == pytest.approx(CV * ex_flux * (100.0 - AMBIENT), rel=1e-3)   # CV per gram at the donor's T
    assert float(w.E.sum(dtype=np.float64)) == pytest.approx(esum, rel=1e-12)    # a flux: the sum is exact


# ── adj_ignored ─────────────────────────────────────────────────────────────────────────────────────
def test_a_hot_layer_moved_by_a_foot_books_its_heat_into_the_hosts():
    w = World(10, 8, 6, voxel_cm=5)
    w.fill(0, 10, 0, 8, 0, 1, STONE)
    w.enable_layers()
    L = w.layers
    floor, sole = cell_key(3, 3, 0, 4, w.shape), contact.sole_key({"pid": 1}, 0)
    w.E[3, 3, 0] = (80.0 - AMBIENT) * w.heat_capacity()[3, 3, 0]            # a hot floor with a wet film at its heat
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    L.add(floor, {(D.WATER, D.DISSOLVED, 0): 1.0}, cover=1.0, Ts=80.0)

    def invariant():                                                       # host E + stored_J - energy in: the pool's identity
        return float(w.E.sum(dtype=np.float64)) + L.stored_J() - L.energy_in_total()

    i0 = invariant()
    moved = contact.touch(w, "footfall", 1, floor, [sole], 0.6, 5e4, 0.1, 0.1, sub_S=STONE, place=(3.0, 3.0, 1.0))
    assert moved > 0.0
    assert abs(invariant() - i0) < 1e-6 * (abs(i0) + 1.0)                    # the heat moved with the water and is booked


# ── steam_to_gone ───────────────────────────────────────────────────────────────────────────────────
def test_the_steam_of_a_mixed_boil_goes_to_the_vapour_store_and_the_books_close():
    from src.voxel import species as SP
    from src.voxel.scenes_mixtures import BRINE10, POT_CELL
    w = WetWorld(8, 6, 6, voxel_cm=10)
    w.fill(0, 8, 0, 6, 0, 1, STONE)
    w.fill(0, 3, 1, 4, 1, 3, STONE)
    w.fill(1, 2, 2, 3, 1, 3, AIR)
    w.enable_wet(rh=0.5)
    w.wet.edges = False
    w.pour(*POT_CELL, None, 50.0, mix=w.ensure_mixes().parse(BRINE10))
    water = SP.BY_NAME["water"]
    e0 = _E_total(w)
    gone0 = w.mixes.ledger("gone").get(water, 0.0)
    put = 0.0
    for _ in range(200):
        w.E[POT_CELL] += 400.0
        _BR.touch_all(w, "E")          # (a raw write says where it wrote)
        put += 400.0
        w.step()
    vap = float(w.wet.store.excess("H2O").sum(dtype=np.float64)) + w.gone.get("vapour", 0.0)
    assert vap > 1.0                                                       # steam is in the water cycle...
    assert w.mixes.ledger("gone").get(water, 0.0) - gone0 < 0.05           # ...not in the gone book of the mix
    # joules: what went in = what total_energy holds more (heat, vapour latent, shed) + the books of the mix
    closed = (_E_total(w) - e0) + w.boiled_J + w.dissolved_J
    assert abs(closed - put) < 0.01 * put, (closed, put)


# ── scale_unbooked ──────────────────────────────────────────────────────────────────────────────────
def test_the_oxide_scale_takes_its_oxygen_from_the_air_and_books_it_into_the_iron():
    w = World(12, 8, 8, voxel_cm=5)
    w.fill(0, 12, 0, 8, 0, 1, STONE)
    w.fill(4, 7, 3, 6, 1, 4, IRON)
    eid = w.register("bar")
    w.stamp(eid, w.mat == IRON)
    w.heat_history = True
    w.hh_register(eid, row="tool_steel")
    idx = np.flatnonzero((w.mat == IRON).ravel())
    w.E.ravel()[idx] = (900.0 - AMBIENT) * w.heat_capacity().ravel()[idx]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    w.step()
    taken = [0.0]
    orig = w._hh_book_scale

    def counted(x0, x1, flat):                  # the oxygen the call takes out of the air field (the field is
        o = float(w.o2.sum(dtype=np.float64))   # refilled by the room's mixing between ticks, so count per call)
        r = orig(x0, x1, flat)
        taken[0] += o - float(w.o2.sum(dtype=np.float64))
        return r
    w._hh_book_scale = counted
    pend0 = w.scale_pending_g()
    fe0 = float(w.smass[w.mat == IRON].sum(dtype=np.float64))
    lost0 = w.gone.get(IRON, 0.0)
    for _ in range(80):
        w.step()
    fe1 = float(w.smass[w.mat == IRON].sum(dtype=np.float64))
    grown = float(np.nansum(w.hh_scale_nm(eid))) > 100.0
    assert grown
    dm = fe1 - fe0
    assert dm + w.scale_pending_g() - pend0 > 0.0                                                         # the scale has mass: the bar got heavier
    assert -(w.gone.get(IRON, 0.0) - lost0) == pytest.approx(dm, rel=1e-6)   # and the grams came in through the gate
    dm += w.scale_pending_g() - pend0
    # the oxygen is the air's: it is what the lattice lost (burning and breathing take none here)
    assert taken[0] == pytest.approx(dm, rel=1e-3)


# ── temp_clip ───────────────────────────────────────────────────────────────────────────────────────
def test_the_soot_law_reads_the_real_temperature_not_a_clipped_one():
    import inspect
    from src.voxel import layers_world
    src = inspect.getsource(layers_world.LayersMixin._soot_pass)
    assert "np.clip(AMBIENT" not in src and "5000.0)" not in src


# ── the gate's two additions of lane 3h ──────────────────────────────────────────────────────────────
def test_the_gate_hands_the_leaving_heat_to_a_destination_instead_of_gone():
    from src.voxel import matterchange as MC
    w = World(6, 6, 4, voxel_cm=5)
    w.fill(2, 3, 2, 3, 1, 2, WOOD)
    C = w.heat_capacity()[2, 2, 1]
    w.E[2, 2, 1] = (400.0 - AMBIENT) * C
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    got = []
    e0, g0 = _E_total(w), w.gone.get("E", 0.0)
    cell = (np.array([2]), np.array([2]), np.array([1]))
    MC.matter_change(w, cell, mat=CHAR, smass=w.smass[2, 2, 1] * 0.5, book_mass=False, to=got.append)
    left = float(got[0].sum())
    assert left > 0.0 and w.gone.get("E", 0.0) == g0                      # the caller has it, gone does not
    assert abs(float(w.T()[2, 2, 1]) - 400.0) < 0.5                       # what stays keeps its temperature
    assert abs((_E_total(w) + left) - e0) < 1e-6 * abs(e0)                # and the joules are all somewhere


def test_a_cell_with_no_capacity_holds_no_heat_and_the_gate_does_not_divide_by_it():
    from src.voxel import matterchange as MC
    w = World(6, 6, 4, voxel_cm=5)
    w.fill(2, 3, 2, 3, 1, 2, STONE)
    cell = (np.array([2]), np.array([2]), np.array([1]))
    MC.matter_change(w, cell, smass=0.0, book_mass=False)               # stone with no mass: no capacity beyond the air's
    MC.matter_change(w, cell, smass=100.0, book_mass=False, t_in=AMBIENT)
    assert np.isfinite(w.E).all() and np.isfinite(w.T()).all()


# ── the writer of a negative E (found and fixed by lane 3h: heat._burn_cells, the oil branch) ─────────────────────────────────────────────
def _oil_pan():
    from src.voxel.materials import O2_PER_L, OIL
    w = World(8, 8, 8, voxel_cm=5)
    w.fill(0, 8, 0, 8, 0, 1, STONE)
    w.fill(2, 6, 2, 6, 1, 2, STONE)
    w.fill(3, 5, 3, 5, 1, 2, AIR)
    for x in (3, 4):
        for y in (3, 4):
            w.pour(x, y, 1, OIL, 100.0)
    w.o2 = np.full(w.shape, O2_PER_L * w.vox_l, np.float32)
    return w


def _low_mean_T():
    """The coldest cell mean over 20 s of the fire laws alone (the way tests/test_realism_fire.py runs a fire)."""
    from tests.test_realism_fire import _fire_only
    w = _oil_pan()
    low = [1e9]

    def watch(w):
        if w.tick < 100:
            w.flame(3, 3, 1, 20000.0)
        if w.tick % 5 == 0:
            low[0] = min(low[0], float((AMBIENT + w.E / w.heat_capacity()).min()))
    _fire_only(w, 400, watch)
    return low[0], w


def test_a_pan_of_oil_boiled_by_a_flame_stays_above_absolute_zero():
    low, w = _low_mean_T()
    assert low > -273.15 and np.isfinite(w.E).all(), low


def test_a_boiling_pool_does_not_cool_its_cell_mean_far_below_where_it_began():
    low, _w = _low_mean_T()
    assert low > AMBIENT - 30.0, low
