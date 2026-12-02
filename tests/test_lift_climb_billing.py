"""F2 (wave 15 follow-up): the POTENTIAL ENERGY of lifting and climbing is billed.

Lifting a load by dh, or a body climbing by dh, costs m g dh of mechanical work.
The actor's stores pay it at the muscle's 22 percent (energetics.ETA), the rest
(m g dh (1/eta - 1)) warms the muscle, and the m g dh waits in work_out as
potential. Lowering gives nothing back to the stores: the potential leaves
work_out as heat. Swing and throw stay with C8a / C7. Level walking is gait's
(MET) and is not billed here.
"""
import numpy as np
import pytest

from src.voxel import bodyheat as BH, digestion as DG, energetics as EN, scenes, scenes_bodyheat as SB
from src.voxel.materials import STONE, GRAVITY
from src.voxel.sim import World


class _W(BH.BodyHeatMixin, World):
    def step(self):
        World.step(self)
        self._law_body_heat()


def _cells(w, p):
    comp, sl = w._person_cells(p)
    return w._claim_cells(p, comp, sl)


def _books(w):
    t = w.bh_terms()
    E = float(np.asarray(w.E, dtype=np.float64).sum())
    return E + w.shed + t["pool_J"] + t["stores_J"] + t["pending_J"] + t["work_out"] - w.mech_in


def _world(kerb=0):
    w = _W(48, 24, 40, voxel_cm=5)
    w.fill(0, 48, 0, 24, 0, 1, STONE)
    if kerb:
        w.fill(20, 48, 0, 24, 1, 1 + kerb, STONE)
    p = scenes._person(w, 8, 12)
    w.step()
    w.body_heat_on(p, segs=p["segs"], sheet=SB.stock_sheet())
    w._law_will = lambda: None
    return w, p


def _walk(w, p, goal, ticks):
    zs = []
    for _ in range(ticks):
        c = _cells(w, p)
        zs.append(int(c[:, 2].min()))
        w._stride(p, c, goal, float(c[:, 0].mean()), float(c[:, 1].mean()))
        w.step()
    return min(zs), max(zs)


def test_a_climb_bills_m_g_dh_to_the_stores_at_22_percent():
    w, p = _world(kerb=3)
    s0 = DG.stores_J(p["heat"]["stores"])
    _, zmax = _walk(w, p, (40, 12), 60)
    st = p["_stairs"]
    assert st["up_m"] >= 0.15 - 1e-9
    wo = w.work_out
    assert wo == pytest.approx(st["mech_J"], rel=1e-6), "the potential waits in work_out"
    assert p["_pe_J"] == pytest.approx(wo, rel=1e-9)
    paid = s0 - DG.stores_J(p["heat"]["stores"])
    book = p["heat"]["work"]
    assert book["met_J"] == pytest.approx(wo / EN.ETA, rel=1e-6), "the stores gave mgh / eta"
    assert paid >= book["met_J"] - 1e-6, "the stores paid at least the climb (rest and gait too)"
    assert w.mech_in == 0.0, "an actor paid, so nowhere-booked mech_in is untouched"


def test_the_books_close_over_a_climb_and_a_descent():
    w, p = _world(kerb=3)
    b0 = _books(w)
    _walk(w, p, (40, 12), 70)                    # up the kerb
    up = w.work_out
    assert up > 0.0
    _walk(w, p, (4, 12), 120)                    # and back down
    assert _books(w) == pytest.approx(b0, abs=1.0), "every joule booked"
    # the potential the body stored comes back as heat, out of work_out, not from mech_in
    assert w.work_out < up
    assert w.mech_in == 0.0


def test_a_descent_with_no_climb_is_still_mech_in():
    w2 = _W(48, 24, 40, voxel_cm=5)
    w2.fill(0, 48, 0, 24, 0, 1, STONE)
    w2.fill(0, 20, 0, 24, 1, 4, STONE)
    p2 = scenes._person(w2, 8, 12, z0=4)
    w2.step()
    w2.body_heat_on(p2, segs=p2["segs"], sheet=SB.stock_sheet())
    w2._law_will = lambda: None
    zmin, _ = _walk(w2, p2, (40, 12), 60)
    assert zmin == 1
    assert w2.mech_in > 0.0 and w2.work_out == 0.0


def test_a_body_with_no_record_is_billed_nothing():
    w = World(48, 24, 40, voxel_cm=5)
    w.fill(0, 48, 0, 24, 0, 1, STONE)
    w.fill(20, 48, 0, 24, 1, 4, STONE)
    p = scenes._person(w, 8, 12)
    w.step()
    w._law_will = lambda: None
    _walk(w, p, (40, 12), 60)
    assert w.work_out == 0.0 and "_pe_J" not in p


def _lifter():
    w = _W(24, 24, 40, voxel_cm=5)
    w.fill(0, 24, 0, 24, 0, 1, STONE)
    p = scenes._person(w, 10, 10)
    w.step()
    w.body_heat_on(p, segs=p["segs"], sheet=SB.stock_sheet())
    return w, p


def test_the_note_work_lift_and_lower_pair_closes_and_pays_only_the_lift():
    """The hand's own bill (what _take_up calls): lift m g dh, lower the same."""
    w, p = _lifter()
    s0 = DG.stores_J(p["heat"]["stores"])
    b0 = _books(w)
    J = 20.0 * GRAVITY * 1.0
    got = w.note_work(p, "lift@0", J, "lift")
    assert got["met_J"] == pytest.approx(J / EN.ETA)
    assert w.work_out == pytest.approx(J)
    assert w.note_work(p, "lower@1", J, "lower") is not None
    assert w.work_out == pytest.approx(0.0, abs=1e-9), "the potential left work_out as heat"
    # the stores never got anything back: both bills drew from them
    assert DG.stores_J(p["heat"]["stores"]) < s0 - J / EN.ETA
    assert _books(w) == pytest.approx(b0, abs=1e-3)


def test_take_up_bills_the_rise_of_what_the_hand_lifts():
    """A block on the floor is brought up to the fist by _take_up: the hand pays
    m g dh through the one road."""
    from src.voxel.materials import WOOD
    w, p = _lifter()
    p["name"] = "him"
    own = _cells(w, p)
    fx, fy, fz = (int(v) for v in w._fist_of(p, "right arm", own))
    assert fz > 1
    w.fill(fx + 2, fx + 3, fy, fy + 1, 1, 2, WOOD)            # one cell on the floor
    p["held"] = {"cell": (fx + 2, fy, 1), "mat": int(WOOD), "label": "wood", "arm": "right arm"}
    w.step()
    wo0, s0 = w.work_out, DG.stores_J(p["heat"]["stores"])
    obj = w._held_cells(p)
    assert obj is not None
    z0 = float(obj[:, 2].mean())
    kg = float(w.smass[tuple(obj.T)].sum()) / 1000.0
    w._take_up(p, _cells(w, p))
    obj = w._held_cells(p)
    dh = (float(obj[:, 2].mean()) - z0) * 0.1 * w.scale
    assert dh > 0.0, "the hand brought it up"
    assert w.work_out - wo0 == pytest.approx(kg * GRAVITY * dh, rel=1e-6)
    assert p["_pe_J"] == pytest.approx(kg * GRAVITY * dh, rel=1e-6)
    assert s0 - DG.stores_J(p["heat"]["stores"]) >= kg * GRAVITY * dh / EN.ETA - 1e-6
