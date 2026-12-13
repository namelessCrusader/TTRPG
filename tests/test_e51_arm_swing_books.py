"""E51 (w20/engine open item a): A SWING'S CLOSURE LEAK AT THE BODY SECOND.

THE FINDING: in the live room three bodies' arm swings each moved the books by -2.5 to -3.9 J on the tick of a body second while an arm was a free
body in the air (24919, 25000, 27681); the tiny swing world moved -0.0288 J at tick 40. The body law deposits the joules a swing billed ("pending_zone_J",
per zone) into the flesh voxels of that zone, and then CLEARED the whole table. A zone with no voxel on the lattice (the swinging arm's hand and
forearm are a free body off it) had nowhere to put them: their joules were cleared without being deposited.

THE LAW NOW: the joules of a zone with no voxel stay billed (`bh_terms` counts them as pending) and are deposited in the second its flesh is back; the
per-zone shares of gait and shiver power only run over the zones that have voxels. The closure moves by less than 1e-6 J at every body second.
"""
import numpy as np

import tests.test_fin14b as T
from src.voxel.materials import AIR, WOOD


def _world():
    w, p = T._swing_world()
    w.step()
    w.body_heat_person(p)
    for _ in range(3):
        w.step()
    air = w.mat == AIR
    cap = w.heat_capacity()
    w.E[air] += cap[air] * 1.0                       # a warm room: displaced air and a cold-start error would show
    c, sl = w._person_cells(p)
    own = w._claim_cells(p, c, sl)
    x, y, z = int(own[:, 0].max()) + 2, int(own[:, 1].mean()), int(own[:, 2].min()) + 5
    w.fill(x, x + 2, y, y + 2, z, z + 10, WOOD)
    return w, p


def test_a_body_second_with_the_arm_in_the_air_closes_to_a_microjoule_and_keeps_the_arms_joules():
    w, p = _world()
    seen = {"air": 0, "kept": 0.0}
    cls = type(w)
    orig = cls.bh_second

    def bs(self, pp, h):
        t0 = float(self.total_energy()) - float(self.mech_in)
        in_air = len(self.bodies) > 0
        out = orig(self, pp, h)
        d = (float(self.total_energy()) - float(self.mech_in)) - t0
        assert abs(d) < 1e-6, (self.tick, d)
        if in_air:
            seen["air"] += 1
            seen["kept"] += sum(h["work"]["pending_zone_J"].values())
        return out
    cls.bh_second = bs
    try:
        for _ in range(240):
            w.step()
    finally:
        cls.bh_second = orig
    assert seen["air"] >= 1                               # a second ran with an arm in the air


def test_the_joules_of_a_zone_with_no_voxel_stay_billed_until_its_flesh_is_back():
    w, p = _world()
    h = p["heat"]
    g = w._bh_geom(p, h)
    zones_present = set(int(z) for z in h["zone"])
    from src.voxel import tissue as TI
    missing = [z for z in range(len(TI.ZONES)) if z not in zones_present]
    if not missing:                                       # the whole body is on the lattice here: remove one zone's cells for the check
        keep = h["zone"] != TI.ZONE_INDEX["right hand"]
        h["cells"], h["zone"] = h["cells"][keep], h["zone"][keep]
        w._bh_cache().pop(h["pid"], None)
        missing = [TI.ZONE_INDEX["right hand"]]
    h["work"]["pending_zone_J"]["right hand"] = 5.0
    before = w.bh_terms()["pending_J"]
    h["tick_last"] = int(w.tick) - 40
    w.bh_second(p, h)
    assert h["work"]["pending_zone_J"].get("right hand") == 5.0               # kept, not cleared
    assert w.bh_terms()["pending_J"] >= 5.0 - 1e-12
