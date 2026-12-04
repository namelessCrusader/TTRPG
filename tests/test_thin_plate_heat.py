"""THE HEAT DECLARED-DIFF EVENT (wave 15 batch 3, lane 3d): the thin plate, the convection law, the exact
two-body relaxation, float64 energy and the energy-closed skin face.

Each test says the mutation it must catch. Small worlds, FAST tier (every one under about 20 s).
"""
import math

import numpy as np
import pytest

from src.voxel import bricks as BR, heat as H, shapeclass as SC, scenes_records, skinworld as SW
from src.voxel.materials import AIR, AMBIENT, IRON, STONE, TICK_S
from src.voxel.sim import World


# ── the shape: a plate is not a rod ──────────────────────────────────────────
def test_a_blade_shows_its_broad_face_and_its_thin_edges():
    """A 6 mm x 4 cm blade in 5 cm cells: broad face (z) 0.8 of a cell face, its edge along the width 0.12,
    its end 0.096 (= the fill). MUTATION: the old sqrt(fill) gives 0.31 on every axis and fails all three."""
    w, _ = scenes_records.quench_blade(6.0, water=False)
    g = w._surface_geometry()
    c = (slice(3, 9), 4, 1)                                  # the interior cells of the blade
    assert np.allclose(g.afz[c], 0.8, atol=1e-6)
    assert np.allclose(g.afy[c], 0.12, atol=1e-6)
    assert np.allclose(g.afx[c], 0.096, atol=1e-6)
    assert (g.kcl[c] == SC.SLAB).all()
    assert np.allclose(g.Lc[c], 0.04 * 0.4 / (2 * (0.04 + 0.4)), rtol=1e-5)    # A / P of the whole plate


@pytest.mark.parametrize("mm,old_off", [(2.0, 0.25), (6.0, 0.0), (20.0, 0.0)])
def test_the_exposed_area_of_a_blade_is_its_real_area_whatever_its_thickness(mm, old_off):
    """The open faces of the 8 blade cells (the bottom lies on stone) sum to the real top plus edges. The
    old sqrt(fill) was right only by luck near 6 and 20 mm and 37 percent short at 2 mm.
    MUTATION: the old rule fails the 2 mm case."""
    w, _ = scenes_records.quench_blade(mm, water=False)
    g = w._surface_geometry()
    A, t = 0.05 ** 2, mm / 1000.0
    cells = [(x, 4, 1) for x in range(2, 10)]
    area = sum(float(g.n_out[c]) * float(g.af[c]) * A for c in cells)
    true = 0.04 * 0.4 + 2 * t * 0.4 + 2 * t * 0.04
    assert area == pytest.approx(true, rel=0.07)
    rho = 7.87 * 125.0
    old = sum(float(g.n_out[c]) * math.sqrt(float(w.smass[c]) / rho) * A for c in cells)
    assert abs(old - true) / true >= old_off


def test_the_staircase_correction_is_one_over_the_l1_norm_of_the_normal():
    """A plate tilted 45 degrees exposes 1/1.414 of the area each cell face shows; MUTATION: drop the
    division and the broad share of a diagonal plate is 1.41 times too big."""
    n = np.array([1.0, 0.0, 1.0]) / math.sqrt(2.0)
    t = SC.Table(2)
    t.cls[1], t.thick[1], t.width[1], t.length[1] = SC.SLAB, 0.006, 0.05, 0.05
    t.nrm[1], t.pax[1] = n, 1
    fx, fy, fz, L, cls = SC.cell_shape(t, np.array([1]), np.array([0.12]), 0.05)
    cover = 0.12 * 0.05 / 0.006                               # clipped to 1: a cell-wide plate
    assert min(cover, 1.0) == 1.0
    assert fx[0] == pytest.approx(n[0] / (n[0] + n[2]), rel=1e-6)
    assert fz[0] == pytest.approx(n[2] / (n[0] + n[2]), rel=1e-6)


def test_the_shape_classes_have_the_faces_their_shape_has():
    """A rod shows its cross section on its ends and 0.886 sqrt(fill) on its sides, a powder every face
    whole. MUTATION: swap two classes and these fail."""
    t = SC.Table(4)
    for i, c in ((1, SC.SLAB), (2, SC.ROD), (3, SC.POWDER)):
        t.cls[i], t.thick[i], t.width[i], t.length[i], t.pax[i] = c, 0.01, 0.01, 0.4, 0
        t.nrm[i] = (0, 0, 1)
    fx, fy, fz, L, cls = SC.cell_shape(t, np.array([2]), np.array([0.04]), 0.05)
    assert fx[0] == pytest.approx(0.04) and fy[0] == pytest.approx(0.886226 * 0.2, rel=1e-5)
    assert L[0] == pytest.approx(math.sqrt(4 * 0.04 / math.pi) * 0.05, rel=1e-5)
    fx, fy, fz, L, cls = SC.cell_shape(t, np.array([3]), np.array([0.04]), 0.05)
    assert (fx[0], fy[0], fz[0]) == (1.0, 1.0, 1.0)
    fx, fy, fz, L, cls = SC.cell_shape(t, np.array([0, 5]), np.array([0.5, 0.5]), 0.05)
    assert (cls == SC.NONE).all()                             # an unknown thing keeps the old rule


def test_a_tie_in_the_thin_axis_goes_to_the_vertical_and_a_declared_normal_wins():
    assert SC.tie_axis((8, 1, 1)) == 2 and SC.tie_axis((8, 1, 3)) == 1 and SC.tie_axis((1, 4, 4)) == 0
    w, _ = scenes_records.quench_blade(6.0, water=False)
    eid = int(w.eid[3, 4, 1])
    w.declare_shape(eid, normal=(0, 1, 0))                    # the blade stands on its edge
    g = w._surface_geometry()
    assert g.afy[3, 4, 1] == pytest.approx(0.8, abs=1e-6) and g.afz[3, 4, 1] == pytest.approx(0.12, abs=1e-6)


def test_the_partial_rebuild_of_the_geometry_agrees_with_a_full_one_for_shaped_cells():
    """The kept geometry is mended cell by cell when matter changes; it must equal a fresh build. MUTATION:
    forget to give the shaped fields to the partial path and afx..Lc differ."""
    w, _ = scenes_records.quench_blade(6.0, water=False)
    w._surface_geometry()
    w.smass[5, 4, 1] *= 0.9                                    # a little matter goes: one cell mended
    BR.touch_index(w, "matter", (5, 4, 1))                       # (a raw write says where it wrote: perf-seams slice 3)
    g = w._surface_geometry()
    fresh = H._GEO.pop(w)
    del fresh
    f = w._surface_geometry()
    for name in H._GEO_FIELDS:
        assert np.array_equal(getattr(g, name), getattr(f, name)), name


# ── the convection law ───────────────────────────────────────────────────────
def _h(dT, L=0.1, axis=2, up=True, cls=0, spd=0.0):
    return float(H._hconv(dT, L, axis, up, cls, spd, H.FORCED_C, H.FORCED_M))


def test_natural_convection_matches_the_textbook_forms():
    """Vertical plate 1.42 (dT/L)^0.25 (Holman); hot face up 1.32 (dT/L)^0.25 or the turbulent
    1.52 dT^(1/3), whichever is larger; hot face down 0.59. MUTATION: the old constant 10 fails all."""
    assert _h(50.0, 0.1, axis=0) == pytest.approx(1.42 * (500.0) ** 0.25, rel=1e-9)
    assert _h(50.0, 0.1, axis=2, up=True) == pytest.approx(max(1.32 * 500.0 ** 0.25, 1.52 * 50.0 ** (1 / 3)))
    assert _h(50.0, 0.1, axis=2, up=False) == pytest.approx(0.59 * 500.0 ** 0.25, rel=1e-9)
    assert _h(2.0, 0.05, axis=0) < 5.0 < _h(200.0, 0.05, axis=0)      # not the old constant: it follows dT


def test_a_cold_face_below_warm_air_behaves_like_a_hot_face_above_it():
    """Orientation is about which way the film wants to move: hot-up and cold-down are the free ones."""
    assert _h(-40.0, up=False) == pytest.approx(_h(40.0, up=True))
    assert _h(-40.0, up=True) == pytest.approx(_h(40.0, up=False))
    assert _h(40.0, up=True) > _h(40.0, up=False)


def test_the_blend_is_the_cube_root_of_the_cubes_and_wind_wins_when_it_is_strong():
    hn = _h(30.0, 0.1, axis=0)
    hf = 0.026 / 0.1 * 0.664 * math.sqrt(2.0 * 0.1 / 1.5e-5) * 0.8920
    assert _h(30.0, 0.1, axis=0, spd=2.0) == pytest.approx((hn ** 3 + hf ** 3) ** (1 / 3), rel=1e-9)
    assert _h(30.0, 0.1, axis=0, spd=20.0) > 6 * hn           # a gale beats the buoyant film
    assert _h(30.0, 0.1, axis=0, spd=0.0) == hn               # still air: natural only
    assert _h(30.0, 0.02, cls=SC.ROD, axis=0, spd=3.0) > _h(30.0, 0.02, cls=SC.ROD, axis=0, spd=0.0)


def test_the_fused_and_plain_laws_agree_to_the_bit_on_a_shaped_thing_in_moving_air():
    """Same faces, same arithmetic: the compiled kernel and the numpy twin leave E identical (MUTATION: change
    one of the two film formulas, or the relaxation, and the bits part)."""
    out = []
    for fused in (True, False):
        w, _ = scenes_records.quench_blade(6.0, water=False)
        w.fused = fused
        for _ in range(6):
            w.step()
        out.append(w.E.copy())
    assert np.array_equal(out[0], out[1])


def test_a_thin_blade_cools_in_air_at_the_rate_its_real_faces_give():
    """A 6 mm blade at 300 C hangs in still air (nothing under it, 3 ticks). Lumped: every face loses
    (h + h_rad) A (T - 20), h from the law's own forms for that face (top hot-up, bottom hot-down, edges
    vertical), the area the real top, bottom and edges. The lattice is within 25 percent of it.
    MUTATION: sqrt(fill) on every face and the constant h of 10 leave the band."""
    w, _ = scenes_records.quench_blade(6.0, T0=300.0, water=False)
    w.fill(2, 10, 4, 5, 0, 1, AIR)                            # nothing under the blade
    c = (slice(2, 10), slice(4, 5), slice(1, 2))
    E0 = float(w.E[c].sum())
    n = 3                                                     # 0.075 s: before the unsupported blade falls
    for _ in range(n):
        w.step()
    assert w.mat[c].all()                                     # still where it was
    lost = E0 - float(w.E[c].sum())
    t, wd, ln = 0.006, 0.04, 0.4
    L = wd * ln / (2 * (wd + ln))
    dT = 280.0
    eps = float(w._emiss_table()[IRON])
    rad = eps * 5.670374e-8 * ((300 + 273.15) ** 4 - 293.15 ** 4) / dT
    faces = [(_h(dT, L, 2, True), wd * ln), (_h(dT, L, 2, False), wd * ln),
             (_h(dT, L, 0, True), 2 * t * ln + 2 * t * wd)]
    lumped = sum((h + rad) * a for h, a in faces) * dT * n * TICK_S
    assert 0.75 * lumped < lost < 1.25 * lumped, (lost, lumped)


# ── the exact two-body relaxation ────────────────────────────────────────────
def test_the_relaxation_factor_is_one_minus_exp_over_x():
    for x in (1e-6, 0.01, 0.0999, 0.1, 0.5, 3.0, 40.0):
        got = float(H._relax(np.float32(x)))
        assert got == pytest.approx((1 - math.exp(-x)) / x, rel=2e-6)
    assert float(H._relax(np.float32(0.0))) == 1.0


def _two_light_cells(grams):
    w = World(2, 1, 1, voxel_cm=5)
    w.fill(0, 2, 0, 1, 0, 1, IRON)
    w.smass[:] = grams
    C = w.heat_capacity().astype(np.float64)
    w.E[0, 0, 0] = 100.0 * C[0, 0, 0]
    return w, C


def test_two_light_solids_follow_the_exact_exponential_not_the_first_term_of_it():
    """Two iron cells of 0.756 g (C = 0.49 J/K with their pores) joined by k dx = 2.75 W/K: x = g dt (1/Ca + 1/Cc) = 0.28 in one
    tick. The temperature difference falls by exp(-x) = 0.756, not by the linear 1 - x = 0.72 (the clip
    allows 0.70). MUTATION: the first-term law leaves 0.72, 5 percent off."""
    w, C = _two_light_cells(0.756)
    e0 = w.total_energy()
    d0 = float(w.T_at((0, 0, 0))) - float(w.T_at((1, 0, 0)))
    x = 55.0 * 0.05 * TICK_S * (1.0 / C[0, 0, 0] + 1.0 / C[1, 0, 0])
    assert 0.27 < x < 0.29
    w._law_conduct()
    d1 = float(w.T_at((0, 0, 0))) - float(w.T_at((1, 0, 0)))
    assert d1 / d0 == pytest.approx(math.exp(-x), rel=0.015)
    assert w.total_energy() + w.shed + w.gone.get("E", 0.0) == pytest.approx(e0, rel=1e-9)


def test_a_face_with_x_near_one_never_overshoots_the_temperature_it_is_moving_toward():
    """x = 0.9 in a tick (two near-empty cells, C = 0.15 J/K): the face is held by FACE_CLIP (six faces share a cell), so the hot cell stays hotter
    than the cold one and joules are kept. MUTATION: remove the clip and the sign of d flips."""
    w, C = _two_light_cells(0.001)
    e0 = w.total_energy()
    w._law_conduct()
    ta, tb = float(w.T_at((0, 0, 0))), float(w.T_at((1, 0, 0)))
    assert ta > tb > AMBIENT - 1.0
    assert w.total_energy() + w.shed + w.gone.get("E", 0.0) == pytest.approx(e0, rel=1e-9)


# ── float64 energy ───────────────────────────────────────────────────────────
def test_energy_is_float64_and_the_derived_fields_stay_float32():
    w, _ = scenes_records.quench_blade(6.0)
    assert w.E.dtype == np.float64
    for _ in range(3):
        w.step()
    u = w._surfaces((slice(None),) * 3)
    assert u.T.dtype == np.float32 and u.Ts.dtype == np.float32 and w._skin_field().dtype == np.float32


def test_a_closed_stone_box_keeps_its_joules_to_float64_rounding():
    """Heat spreads in a box with no gas faces open: the sum of E moves by under 1e-9 of itself in 200 ticks
    (the float32 lattice drifted by 1e-6). MUTATION: float32 E fails the bound."""
    w = World(6, 6, 6, voxel_cm=5)
    w.fill(0, 6, 0, 6, 0, 6, STONE)
    w.E[2, 2, 2] = 5.0e4
    e0 = float(w.E.sum(dtype=np.float64))
    for _ in range(200):
        w.step()
    e1 = float(w.E.sum(dtype=np.float64)) + w.shed + w.gone.get("E", 0.0)
    assert abs(e1 - e0) / e0 < 1e-9


# ── the skin face closes its books ───────────────────────────────────────────
def test_heat_into_a_skin_face_leaves_the_gas_it_came_from_and_is_booked():
    """A forearm in 60 C air: the joules the faces took (q_in x area) are the joules the lattice cells lost
    and `gone["E"]` gained. MUTATION: remove the withdrawal and the lattice keeps its joules."""
    from tests.test_skin_faces_wired import _around, _body, _expose
    w, p = _body()
    T = w.T().copy()
    _around(w, ["right forearm"], p, T, 60.0)
    E0 = float(w.E.sum(dtype=np.float64))
    g0 = w.gone.get("E", 0.0)
    _expose(w, p, T, 4.0)
    took = sum(float(f["q_in"]) for f in SW.skin_of(p).values()) * (0.1 * w.scale) ** 2
    lost = E0 - float(w.E.sum(dtype=np.float64))
    booked = w.gone.get("E", 0.0) - g0
    rec = p["body"]
    assert took > 0.5
    assert lost == pytest.approx(booked, rel=1e-9)
    assert lost + rec.get("skin_open_J", 0.0) == pytest.approx(took, rel=1e-6)


# ── forced convection from the gas flow's own speeds ─────────────────────────
def _wind(w, speed):
    """A uniform flow of `speed` m/s along x in the form the gas solver keeps (face speeds on the coarse grid)."""
    cs = w._CS
    nc = [-(-n // cs) for n in w.shape]
    u = [np.zeros(tuple(nc[i] + (1 if i == ax else 0) for i in range(3)), np.float32) for ax in range(3)]
    u[0][...] = speed
    st = w._gf_state()          # the flow's own state (the flow is on in every world), its speeds replaced
    st["u"] = u
    st["tick"] = w.tick


def test_the_gas_speed_a_cell_feels_is_read_from_the_flow_and_is_none_when_still():
    w, _ = scenes_records.quench_blade(6.0, water=False)
    assert w._gas_speed((slice(None),) * 3) is None
    _wind(w, 3.0)
    v = w._gas_speed((slice(None),) * 3)
    assert v.shape == tuple(w.shape) and np.allclose(v, 3.0)
    _wind(w, 0.0)
    assert w._gas_speed((slice(None),) * 3) is None


def test_wind_cools_a_hot_blade_faster_and_both_laws_agree_to_the_bit():
    """The same blade in 4 m/s air loses more heat in 3 ticks than in still air (forced adds to natural), and
    the compiled and numpy laws leave the same E. MUTATION: ignore `gsp` and the two losses are equal."""
    lost, bits = [], []
    for speed in (0.0, 4.0):
        for fused in (True, False):
            w, _ = scenes_records.quench_blade(6.0, T0=300.0, water=False)
            w.fill(2, 10, 4, 5, 0, 1, AIR)
            w.fused = fused
            if speed:
                _wind(w, speed)
            c = (slice(2, 10), slice(4, 5), slice(1, 2))
            e0 = float(w.E[c].sum())
            for _ in range(3):
                if speed:
                    _wind(w, speed)
                w.step()
            if fused:
                lost.append(e0 - float(w.E[c].sum()))
            bits.append(w.E.copy())
    assert lost[1] > 1.3 * lost[0]
    assert np.array_equal(bits[2], bits[3])
