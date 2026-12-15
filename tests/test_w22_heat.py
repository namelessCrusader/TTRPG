"""w22 heat: the fold of a room with bodies passes the heat from the air to the walls the way the ticks do.

What the MVP-1 room showed (w22/heat): every 300 s fold of the room was REFUSED, so nothing moved from the air to the walls for a
turn and the body's heat stayed in the air (+1.2 K and +2.0 K after turns 1 and 2). The refusal was the Biot check on the room's
stone: 78 wall cells where a body's radiation landed were 3 K warm and made a 37,000-cell cluster 'thermally active'. Fixed in
three places of one law, each tested here:
  (a) the activity of a cluster is the deviation over its open SURFACE, not its worst cell;
  (b) a surface cell is two nodes of the net, its skin and its core, as in the lattice (`_surfaces`), joined by Gsb;
  (c) the air along a surface is its own thin node (the boundary layer), so the film meets it and not the room's bulk.
And two small things the lane carried: the class default of `_rad_parts` (no key added by the first night fold) and the skin face's
heat book reporting its cells to the bricks (`UNREPORTED_E` is empty).
"""
import numpy as np
import pytest

from src.voxel import bricks as _BR
from src.voxel import lazylaws
from src.voxel import skinworld as SW
from src.voxel import slownet as N
from src.voxel.materials import AIR, AMBIENT, STONE, TICK_S
from tests.test_slownet import SlowWorld, _room


def _closed_box(n=20, ny=18, nz=20):
    w = _room(n, ny, nz)
    w.step()
    return w


# ------------------------------------------------------------------ (a) the activity of a cluster
def test_a_few_warm_wall_cells_do_not_make_a_whole_room_of_walls_active_but_a_warm_wall_does():
    w = _closed_box()
    C = w.heat_capacity()
    hot = [(5, 0, 5), (6, 0, 5), (7, 0, 5)]                 # three cells of the wall, 3 K warm (a body's radiation landed there)
    for c in hot:
        w.E[c] += 3.0 * C[c]
    _BR.touch_all(w, "E")
    res = N.thermal_net(w, max_nodes=2000)
    assert not [r for r in N.refusals(w, res) if r[0] == "biot"]
    # the whole of one wall 3 K warm IS active: the lump error is a share of a real flow through a real surface
    w2 = _closed_box()
    C2 = w2.heat_capacity()
    w2.E[:, 0, :] += 3.0 * C2[:, 0, :]
    _BR.touch_all(w2, "E")
    res2 = N.thermal_net(w2, max_nodes=2000)
    assert [r for r in N.refusals(w2, res2) if r[0] == "biot"]


# ------------------------------------------------------------------ (b) the skin is a node
def test_a_surface_cell_is_a_skin_node_and_a_core_node_and_the_net_holds_the_lattices_energy():
    w = _closed_box()
    C = w.heat_capacity()
    c = (10, 0, 10)                                          # a wall cell with an open face
    w.E[c] += 2.0 * C[c]
    _BR.touch_all(w, "E")
    res = N.thermal_net(w, max_nodes=100000)                 # one cell a node
    assert res.B == 1
    assert res.skin_of[c] >= 0 and res.skin_of[c] != res.node_of[c]
    assert res.Cn[res.skin_of[c]] == pytest.approx(float(res.cell_Cs[c]))
    assert res.Cn[res.node_of[c]] == pytest.approx(float(res.cell_Cb[c]))
    assert float(np.sum(res.Cn)) == pytest.approx(float(C.sum()), rel=1e-6)
    assert float(np.dot(res.Cn, res.T0 - AMBIENT)) == pytest.approx(float(w.E.sum(dtype=np.float64)), abs=1e-3)
    # the skin is joined to its core by the lattice's own Gsb
    u = w._surfaces(res.box)
    i, j = sorted((int(res.skin_of[c]), int(res.node_of[c])))
    k = np.flatnonzero((res.spec.rows == i) & (res.spec.cols == j))
    assert len(k) == 1 and res.spec.g[k[0]] >= float(u.Gsb[c]) * (1 - 1e-6)


def test_the_write_back_sets_the_skin_offset_the_lattice_would_hold_and_adds_exactly_what_the_skin_took():
    w = _closed_box()
    res = N.thermal_net(w, max_nodes=100000)
    c = (10, 0, 10)
    s = int(res.skin_of[c])
    T1 = res.T0.copy()
    T1[s] += 1.0                                             # the skin of one cell 1 K warmer, its core as it was
    e0 = float(w.E[c])
    N.write_back(w, res, T1, snap=False)
    assert float(w.E[c]) - e0 == pytest.approx(float(res.cell_Cs[c]), rel=1e-5)
    # Ts - Tb = 1 K  ->  s = (Ts - Tb) Cb / C
    want = float(res.cell_Cb[c] / res.cell_C[c])
    assert float(w.skin[c]) == pytest.approx(want, rel=1e-4)
    # and the lattice reads the same two temperatures back
    u = w._surfaces((slice(0, w.shape[0]),) * 3)
    assert float(u.Ts[c] - u.Tb[c]) == pytest.approx(1.0, rel=1e-3)


# ------------------------------------------------------------------ (c) the boundary layer of the air
def test_the_air_next_to_a_wall_is_its_own_node_when_cells_are_lumped():
    w = _closed_box(24, 20, 24)
    res = N.thermal_net(w, max_nodes=300)
    assert res.B >= 2
    wall_air = res.node_of[10, 1, 10]                        # one cell off the wall (y = 0 is stone)
    deep = res.node_of[10, 1 + N.GAS_LAYERS, 10]             # the room's bulk in the same column
    assert wall_air != deep
    # the cells of one layer-0 node all touch a surface
    cells = np.argwhere(res.node_of == wall_air)
    u = w._surfaces(res.box)
    touching = u.n_gas[tuple(cells.T)] >= 0
    assert touching.all() and (res.layer[tuple(cells.T)] == 0).all()


def test_a_closed_box_of_warm_air_gives_its_walls_what_the_ticks_give_them_within_8_percent():
    """The cooling of 2 K of warm air in a closed stone box, 45 s: the jump of the net against the ticks. (The old net, one node for
    a wall cell and one block of the air at the wall, passed 45 percent too much on the MVP-1 room's 300 s; here the box is small,
    so the bound is the lumping at blocks of 2.) (u) the bound is measured, w22/heat/box.py: 4 percent at blocks of 2."""
    def world():
        w = _closed_box()
        C = w.heat_capacity()
        air = w.mat == AIR
        w.E[air] += 2.0 * C[air]
        _BR.touch_all(w, "E")
        return w, air

    wt, air = world()
    s0 = float(wt.E[~air].sum(dtype=np.float64))
    for _ in range(int(45.0 / TICK_S)):
        wt.step()
    ticks = float(wt.E[~air].sum(dtype=np.float64)) - s0 + float(wt.shed)
    wf, air = world()
    s0 = float(wf.E[~air].sum(dtype=np.float64))
    ok, info = N.advance_region(wf, int(45.0 / TICK_S), None)
    assert ok, info
    fold = float(wf.E[~air].sum(dtype=np.float64)) - s0 + float(wf.shed)
    assert abs(fold - ticks) < 0.08 * ticks
    # the books of the fold close: what the air lost is in the walls and in shed, to the joule
    air_lost = float(wf.E[air].sum(dtype=np.float64)) - 2.0 * float(wf.heat_capacity()[air].sum())
    assert air_lost + (float(wf.E[~air].sum(dtype=np.float64)) - s0) + float(wf.shed) == pytest.approx(0.0, abs=0.5)


# ------------------------------------------------------------------ the small things
def test_a_night_fold_leaves_no_rad_parts_key_in_the_world_and_the_skin_book_reports_its_cells():
    from src.voxel.bodyheat import BodyHeatMixin
    assert BodyHeatMixin._rad_parts is None
    assert lazylaws.UNREPORTED_E == frozenset()
    w = SlowWorld(12, 12, 12, voxel_cm=5)
    w.fill(0, 12, 0, 12, 0, 1, STONE)
    w.step()
    C = w.heat_capacity()
    w.E[5, 5, 5] += 1.0 * C[5, 5, 5]
    _BR.touch_all(w, "E")
    rec = {}
    T = AMBIENT + w.E / C
    ep = _BR.state(w).epoch["E"]
    e0 = float(w.E[5, 5, 5])
    SW._book_heat(w, rec, [[5, 5, 5]], np.array([0.1]), np.array([AMBIENT]), T)
    assert _BR.state(w).epoch["E"] > ep                     # the bricks were told
    assert e0 - float(w.E[5, 5, 5]) == pytest.approx(0.1, abs=1e-6)
    assert w.gone["E"] == pytest.approx(0.1, abs=1e-6)


def test_the_first_night_fold_of_the_old_radiation_law_adds_no_key_to_the_world(monkeypatch):
    """With the E48 law (`bh_ray_landing` off) the fold asked the lattice's radiation seam, which wrote `_rad_parts = None` on the world:
    a new key mid-run, so the build-time proof of quiet failed and the next fold paid a 601-tick probe (29 s) at every run start."""
    from src.voxel import slowtime as ST
    from tests.test_e50_ray_landing import _open_inn
    w = _open_inn()
    monkeypatch.setattr(type(w), "bh_ray_landing", False)
    assert "_rad_parts" not in w.__dict__
    ST.advance(w, int(60.0 / TICK_S), approx=True, sched=w.slow, max_fine_ticks=3000)
    assert "_rad_parts" not in w.__dict__
