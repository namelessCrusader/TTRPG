"""w24/e52 (E52 part 2): a skin face starts where damage can start, 44 C, for a gas, a liquid and a solid alike.

The sealed MVP-1 room's air climbs past 38 C near the ceiling from about hour 8 of the day. A gas at 38 C or more used to start a face; it
stayed "still settling" for as long as the air stood there, a body with a warm face is carried by no twin, and its record changes every tick, so
no fixed point could be proved: every turn of the rest of the day stepped 600 to 2,000 ticks with every body still. A face gains omega only
above skinburn.T_DAMAGE and hurts only above skinburn.PAIN_T0 (both 44 C), so an exposure below that changes nothing a face reads out.

Each test says the mutation it must catch.
"""
import numpy as np

from src.voxel import skinburn as SB, skinworld as SW
from src.voxel.materials import TICK_S
from src.voxel.scenes import _person
from src.voxel.sim import STONE, World
from src.voxel import slowtwins as ST
from tests.test_skin_faces_wired import _around, _body, _expose


def test_the_start_line_is_where_damage_starts_for_all_three_kinds():
    """MUTATION: put the gas and liquid line back to 38 C."""
    assert SB.T_DAMAGE == SB.PAIN_T0 == 44.0
    assert SW.T_ACT_HOT == SW.T_ACT_SOLID == SB.T_DAMAGE


def test_a_room_warmer_than_38_C_but_under_44_C_starts_no_face_and_the_body_stays_carried():
    """MUTATION: T_ACT_HOT back to 38.0 (faces start at 40 C and the breath twin refuses while they settle)."""
    w, p = _body()
    p["awake"], p["asleep"] = False, True
    T = w.T().copy()
    _around(w, ["right forearm", "left forearm", "head"], p, T, 40.5)
    _expose(w, p, T, 5.0)
    assert not (p.get("body") or {}).get("skin"), "no face under 44 C: nothing a face reads out can change there"
    assert p["burn"] == 0.0 and not p.get("pain_heat_m2")
    ok, why = ST.TWINS["breath"].applicable(w, p)
    assert ok, why


def test_the_line_itself_starts_a_face_and_just_under_it_does_not():
    """MUTATION: a line moved up (a flame that heats a hand through 44 C starts nothing) or down."""
    for T_air, faces in ((43.9, False), (44.0, True), (46.0, True)):
        w, p = _body()
        T = w.T().copy()
        _around(w, ["right forearm"], p, T, T_air)
        _expose(w, p, T, 1.0)
        assert bool(SW.skin_of(p)) is faces, (T_air, bool(SW.skin_of(p)))
