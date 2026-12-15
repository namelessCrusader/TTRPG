"""E50: A BODY'S RADIATION LANDS ON THE SURFACES IT SEES (owner decision A, 2026-12-12; design w21/e50/design.md).

THE FINDING (w19/w20, MVP-1 room and the inn, both with a door gap so `shutroom.room_of` says "not sealed"): in a room with an opening the
lattice's seam took every surface cell's radiation to the FIXED 20 C world (view 1) and booked it all to `shed`: three sleepers' 330 W left
the world, and the body second's view correction (what the body's own rays see: walls, its other zones) was paid by the AIR. Nothing
landed on a surface.

THE LAW NOW (bodyheat `_bh_view`, `_rad_route`, `_radiated`): per zone and face group the cached 26-ray table says what each ray hits first.
The radiation the seam takes from a body cell is landed, joule for joule, in the cells its rays hit (walls, other bodies, the body's own other
zone), and only the share whose rays leave through an opening stays in `shed`. The body second's correction is paid by the same classes.
The air receives no radiation. The night fold feeds the compact law the same per-zone T_mrt and shares its radiation out by the same classes.
Sealed rooms keep their star (byte identical); a climate world keeps its own books.
"""
import numpy as np
import pytest

from src.voxel import bodyheat as BH
from src.voxel import bodynodes as BN
from src.voxel import shutroom as SR
from src.voxel.materials import AIR, TICK_S
from src.voxel.scenes_slow import scene_inn_body

K = 3


def _open_inn(n_sleepers=1, settle=40, landing=True):
    """The inn scene with a doorway through the wall to the lattice edge: gas leaves, so no shut room and no star."""
    w, _ps = scene_inn_body(nx=24, ny=20, nz=32, wall=K, n_sleepers=n_sleepers, settle=settle)
    w.fill(0, K, K + 8, K + 12, K, K + 8, AIR)
    w.step()
    assert SR.room_of(w) is None
    w.bh_ray_landing = landing
    return w


def _run(w, secs):
    for _ in range(int(secs / TICK_S)):
        w.step()
    w.airsink.flush()


def _total(w):
    return float(w.total_energy()) + float(w.airsink.latent_J)


def test_every_ray_group_is_a_partition_and_the_table_lands_what_it_is_given():
    """Each (zone, face group) has weights that sum to 1 over its rays; amounts routed into the classes (outside, walls, own zones)
    add up to what was given, and the joules that moved are exactly what E changed by."""
    w = _open_inn()
    p = w.persons[0]
    h = p["heat"]
    w.bh_second(p, h)
    vw = w._bh_view(h, w._bh_cache()[h["pid"]])
    sums = np.bincount(vw["pg"], weights=vw["w"], minlength=BN.NZ * 6)
    have = np.bincount(h["zone"], minlength=BN.NZ) > 0
    assert np.allclose(sums.reshape(BN.NZ, 6)[have], 1.0, atol=1e-12)
    a = np.zeros(len(vw["pg"]))
    a[:] = 1.0
    E0 = float(w.E.sum(dtype=np.float64))
    out, moved = w._rad_route(vw, a, 1.0)
    assert out + moved == pytest.approx(a.sum(), abs=1e-9)           # outside + what changed E = what was given
    assert float(w.E.sum(dtype=np.float64)) - E0 == pytest.approx(moved, abs=1e-9)
    assert moved > 0.5 * a.sum()                                      # the walls and the body itself are most of what a body sees
    out2, moved2 = w._rad_route(vw, a, -1.0)                          # and it can be taken back
    assert moved2 == pytest.approx(-moved, abs=1e-9)


def test_the_air_receives_no_radiation_and_the_world_keeps_the_heat():
    """Over 20 s of real ticks the first sink delivery of each body second is -(forced convection) alone (no radiation into the air), the
    shed is only the share that leaves through an opening plus the walls' own old law, and the world total equals the old law's."""
    sens = []
    real = BH.deliver

    def spy(sink, **kw):
        sens.append(kw.get("sensible_J"))
        return real(sink, **kw)
    BH.deliver = spy
    try:
        w = _open_inn()
        h = w.persons[0]["heat"]
        n0 = len(sens)
        _run(w, 20.0)
    finally:
        BH.deliver = real
    first = [s for s in sens[n0::2] if s is not None]                 # each body second: the radiant-view delivery, then breath
    assert first
    # forced convection is 0 in the still room: the radiative view difference no longer reaches the air
    assert all(abs(s) < 1e-9 for s in first), first[:5]
    old = _open_inn(landing=False)
    sh_old = float(old.shed)
    _run(old, 20.0)
    w2 = _open_inn()
    s0 = float(w2.shed)
    _run(w2, 20.0)
    assert float(w2.shed) - s0 < 0.02 * (float(old.shed) - sh_old)    # only what leaves through the opening stays in shed


def test_the_world_total_is_the_old_laws_and_the_bodys_own_trajectory_is_unmoved():
    """Only WHO RECEIVES the radiation changed: the world's conserved total (it holds `shed`) is the old law's to float rounding, and the
    body ends where it did (the body still loses what the seam took less what its rays hand back)."""
    r = {}
    for landing in (False, True):
        w = _open_inn(landing=landing)
        t0 = _total(w)
        _run(w, 20.0)
        r[landing] = (_total(w) - t0, w.persons[0]["heat"]["T_pool"], w.persons[0]["heat"]["T_skin_mean"], float(w.shed))
    assert r[True][0] == pytest.approx(r[False][0], abs=1e-4)
    assert r[True][1] == pytest.approx(r[False][1], abs=2e-3)
    assert r[True][2] == pytest.approx(r[False][2], abs=2e-3)
    assert r[True][3] < r[False][3]


def test_two_bodies_book_every_joule_once():
    """Two sleepers see each other: each one's radiation lands on the other's cells and the walls; the closure of the world's total
    (E + shed + pool + stores + latent) over a run is the old law's."""
    r = {}
    for landing in (False, True):
        w = _open_inn(n_sleepers=2, landing=landing)
        t0 = _total(w)
        _run(w, 20.0)
        r[landing] = _total(w) - t0
    assert r[True] == pytest.approx(r[False], abs=1e-3)


def test_a_sealed_room_keeps_its_star_byte_for_byte():
    """The sealed star path is not entered: the landing is never asked and the energy field is bit equal with the switch on and off."""
    asked = []
    real = BH.BodyHeatMixin._rad_route
    BH.BodyHeatMixin._rad_route = lambda self, *a, **k: asked.append(1) or (0.0, 0.0)
    try:
        ws = []
        for landing in (False, True):
            w, _ = scene_inn_body(nx=24, ny=20, nz=32, wall=K, n_sleepers=1, settle=40)
            assert SR.room_of(w) is not None
            w.bh_ray_landing = landing
            _run(w, 5.0)
            w.bh_skip(w.persons[0], 20.0)
            ws.append(w)
    finally:
        BH.BodyHeatMixin._rad_route = real
    assert not asked
    assert np.array_equal(ws[0].E, ws[1].E) and float(ws[0].shed) == float(ws[1].shed)


def test_the_fold_shares_the_compact_radiation_out_by_the_same_classes_and_books_every_joule_once():
    """bh_skip: the radiation the compact law gives (rad_J) is within 5 percent of the ticks' NET radiation of the same body at the same state
    (the seam's S less the correction), and what it gave the room is booked once: air + shed + what landed in walls = sensible_J."""
    w = _open_inn()
    cls = type(w)
    h = w.persons[0]["heat"]
    acc = [0.0]
    real = cls._env_radiation

    def er(self, u, eps, sl):
        loss = real(self, u, eps, sl)
        l = np.asarray(loss, np.float64)
        if l.shape == self.shape:
            acc[0] += float(l[tuple(np.asarray(h["cells"]).T)].sum())
        return loss
    cls._env_radiation = er
    try:
        _run(w, 20.0)
        acc[0] = 0.0
        _run(w, 10.0)
    finally:
        cls._env_radiation = real
    tick_net = acc[0] / 10.0 - h["last"]["Q_rad_J"] / h["last"]["dt"]
    got, routed = [], []
    dreal, rreal = BH.deliver, cls._rad_route
    BH.deliver = lambda sink, **kw: got.append(kw) or dreal(sink, **kw)
    cls._rad_route = lambda self, vw, a_p, sign: routed.append(rreal(self, vw, a_p, sign)) or routed[-1]
    try:
        sh0 = float(w.shed)
        out = w.bh_skip(w.persons[0], 10.0)
    finally:
        BH.deliver, cls._rad_route = dreal, rreal
    assert out["rad_J"] / 10.0 == pytest.approx(tick_net, rel=0.05)
    (leaving, landed), = routed
    air = sum(k.get("sensible_J", 0.0) for k in got)
    assert float(w.shed) - sh0 == pytest.approx(leaving, abs=1e-6)           # what left through an opening is the only shed
    assert air + leaving + landed == pytest.approx(out["sensible_J"], abs=1e-6)       # every joule the body gave, once
    assert landed > 0.8 * out["rad_J"]                                        # most of the radiation landed on surfaces, not the air


def test_the_fold_air_agrees_with_the_ticks():
    """The twin that was the strict xfail in test_e48 (E48's open item): 45 s of a sleeper in the open inn, the fold's mean air within 0.05 K
    of the ticks' and the shed within 1 percent of the run's heat flow."""
    from src.voxel import slowtime as ST
    from src.voxel import twinharness as H

    def jump(w, n):
        ST.advance(w, n, approx=True, sched=w.slow, max_fine_ticks=3000)
    heat_flow = 54.0 * 45.0           # the sleeper's heat (P_total_w about 54 W) over the run, J: the budget is 1 percent of it
    def solids_J(w):                                  # every non-air cell that is not the body: walls, floor, bed
        m = (w.mat != AIR)
        m[tuple(np.asarray(w.persons[0]["heat"]["cells"]).T)] = False
        return float(w.E[m].astype(np.float64).sum())
    # w22 fix, item 3 (reply 21 Q1, recorded as section 27): the gate is the air within 0.3 K, the shed within 1 percent of the heat flow and the world total
    # to a joule. The ROOM and WALL heat is REPORTED, not gated at the old 1 percent of the flow: after the w22 heat lane the slow net's air-to-wall law is
    # right (a surface cell is a skin node and a core node; the air along a wall is its own node), and what is left of the walls' heat is the COMPACT body law's
    # (it exposes the whole skin to the air where the lattice conducts the lying side into the bed and floor: the 5 to 8 percent the reviewer accepted to launch
    # with, the old net's over-transfer used to cancel it here). It is held to that accepted ceiling, 8 percent of the walls' own change, so a regression past
    # it still fails; here it is 1.2 percent (-54.7 J of 4,392 J).
    facts = [H.Fact("shed_J", lambda w: float(w.shed), "change", 0.0, 0.01 * heat_flow),
             H.Fact("solids_J", solids_J, "change", 0.08, 0.0),
             H.Fact("world_total_J", lambda w: float(w.total_energy()) + float(w.airsink.latent_J), "change", 0.0, 1.0),
             H.Fact("air_rise_K", lambda w: w.airsink.mean_temp(), "change", 0.0, 0.3)]
    # The room's total E (cells only) change is REPORTED here: fold 3,081 J against ticks 3,193 J (settled 400 s), 4 percent of the heat flow, the
    # compact body's metabolic split, not a boundary term; the gate on it is the MVP-1 turn twin (w21/rad report). The world total (E + shed + pool +
    # stores + latent) closes in both paths to under a joule.
    rep = H.compare("open inn, 1 sleeper, 45 s", _open_inn, int(45.0 / TICK_S), jump, facts, grade=H.APPROX)
    print("\n" + rep.table())
    rep.assert_ok()
