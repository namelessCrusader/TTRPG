"""w19/books (E46, reply 19 Q3): the MVP-1 door is a stout door with a bar mounted OUTSIDE, built from the engine's own parts
(lab/mindL/mvp1_room.door_kwargs: stud jamb, latch, the 38 x 89 mm pine bar in two cleated brackets), in a tiny world with the
room's door geometry. A body inside cannot reach the bar through the wall (mechlaw._reach_clear), `open` and `kick_in` stay
on the menu, and the door survives a bare kick of the strongest room body (about 150 J) and 40 of them in a row: no break of
the leaf, the bar, the keeper or the jamb. The margins are printed (run with -s) and asserted.
"""
import numpy as np
import pytest

from lab.mindL import mvp1_room as R
from src.voxel import bodysheet as BS, mechanisms as mech
from src.voxel import exertion as EX
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, STONE
from src.voxel.policy import TablePolicy
from src.voxel.scenes import _person

NX, NY, NZ = 48, 22 + 18 + 4, 46
Y0 = 22


class _Stay(TablePolicy):
    def pick(self, situation, menu):
        return 0


def _world(fastening="bar", sheet=None, over=None):
    """The room's door in a wall of the room's thickness, nothing else: a body inside, one door, the bar outside."""
    w = BodyWorld(NX, NY, NZ, voxel_cm=5)
    w.fill(0, NX, 0, NY, 0, 1, STONE)
    w.fill(0, NX, Y0, Y0 + 14, 1, NZ, STONE)
    w.fill(R.WALL, NX - R.WALL, Y0 + R.WALL, Y0 + 14 - R.WALL, 1, 1 + 40, AIR)
    xh = NX // 2 - R.DOOR_W // 2
    w.fill(xh - 1, xh + R.DOOR_W + 1, Y0, Y0 + 1, 1, 1 + R.DOOR_H + 1, AIR)
    w.fill(xh, xh + R.DOOR_W, Y0 + 1, Y0 + R.WALL, 1, 1 + R.DOOR_H, AIR)
    mid = w.add_door((xh, Y0), R.DOOR_W, R.DOOR_H, swing=-1, along=(1, 0), corner=(-1, 1), name="the door",
                     **R.door_kwargs(fastening, 0))
    w.policy = _Stay()
    p = _person(w, xh + R.DOOR_W // 2, Y0 + 6, sheet=BS.get_sheet(sheet or "adult male", **(over or {})))
    for _ in range(45):
        w.step()
    return w, mid, p


def _strongest_kick_J():
    """The engine's own kick energy (exertion.strike, a real spread) of the three room bodies; the strongest."""
    best = 0.0
    for _name, sheet, over in ((n, s, o) for n, s, o, _f, _d in R.BODIES):
        w, mid, p = _world(sheet=sheet, over=over)
        m, v = w.kick_energy(p)
        best = max(best, 0.5 * m * v * v)
    return best


def _intact(w, rec, leaf0, frame0, bar0):
    leaf, frame, bar = (w._cells_of(rec["leaf"]), w._cells_of(rec["frame"]), w._cells_of(rec["bar"]["eid"]))
    return (leaf is not None and len(leaf) == leaf0 and frame is not None and len(frame) == frame0
            and bar is not None and len(bar) == bar0 and w.bar_seated(rec) and not w.is_open(rec["mid"]))


def test_the_menu_has_open_and_kick_but_no_lift_for_a_body_inside_and_reach_is_refused():
    w, mid, p = _world()
    rec = w.mechs[mid]
    ops = {(r["verb"], r["op"]) for r in w.mech_affords(p)}
    assert ("operate", "open") in ops and ("kick", "kick") in ops and ("shoulder", "shoulder") in ops
    assert not any(op == "bar" for _v, op in ops)
    assert w.operate(p, mid, "bar")["result"] == "out of reach" and w.bar_seated(rec)
    assert all(c[1] < Y0 for c in rec["bar"]["brackets"])            # the bar is outside the wall
    out = w.operate(p, mid, "open")
    assert out["result"] == "jammed" and out["why"] == "barred"


@pytest.mark.parametrize("E_J", [None, 150.0, 300.0])
def test_the_stout_door_survives_repeated_kicks_of_the_strongest_room_body(E_J):
    strongest = _strongest_kick_J()
    E = strongest if E_J is None else E_J
    w, mid, p = _world()
    rec = w.mechs[mid]
    leaf0, frame0, bar0 = len(w._cells_of(rec["leaf"])), len(w._cells_of(rec["frame"])), len(w._cells_of(rec["bar"]["eid"]))
    m, v = w.kick_energy(p)
    v = (2.0 * E / m) ** 0.5
    worst_F = 0.0
    for i in range(40):
        out = w.blow(mid, m_s=m, v_s=v, actor=p, verb="kicks")
        assert not out["failed"], (i, out["failed"])
        assert out["result"] == "held", (i, out["result"])
        worst_F = max(worst_F, out["F_peak"])
        for _ in range(2):
            w.step()
        assert _intact(w, rec, leaf0, frame0, bar0), i
    D = {l["id"]: float(l.get("D", 0.0)) for l in rec["links"]}
    worst = max(D, key=D.get)
    # the margin: the worst Miner damage after 40 kicks is far from 1.0 (a link fails at D = 1)
    print("\n  kick %.0f J (strongest room body %.1f J) x 40: F_peak %.0f N, worst damage %s D=%.2e, bar.beam D=%.2e, keeper D=%.2e" % (
        E, strongest, worst_F, worst, D[worst], D["bar.beam"], D["latch.keeper"]))
    assert D[worst] < 0.05, (worst, D[worst])
    assert 100.0 < strongest < 200.0                  # "about 150 J": the engine's own spread


@pytest.mark.parametrize("fastening", ["deadbolt", "both"])
def test_the_other_fastenings_stay_selectable(fastening):
    w, mid, p = _world(fastening)
    rec = w.mechs[mid]
    assert rec["locks"] and w._locked_by(rec) == "locked"
    assert bool(rec.get("bar")) == (fastening == "both")
