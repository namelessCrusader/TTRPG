"""w17/door: two energy faults the MVP-1 room found (seed 10, carried arm), each built directly in a tiny world.

The room: three bodies walked, struck, kicked and pushed the door, and fled through it. Within three 300 s turns one
body's pool went 36 C -> 47 C -> 55,406 C and an air cell fell below 0 K (heat.py _rise_share sqrt, then bodyair.p_sat).

  1. A PERSON WHO LEFT KEPT A BODY. `_leave` (reaching an exit) takes the flesh and the heat of its voxels off the
     lattice into `gone`, but the body law (BodyWorld._law_life) kept stepping that person on the cells it had left,
     which are air now (0.15 J/K a voxel). Its metabolism heated those cells to hundreds of degrees; every other law
     skips a safe person (slowbody, quiet, physiology, perceive). Fix: a safe person is not stepped; its pool and
     stores stay in the books where they were.
  2. A PUSHED DOOR MADE ENERGY. A pusher's work is deposited as heat when the swing ends (`_book_split`), but only
     written on the person (`_work_J`, which nothing reads): the stores were never debited, so a door pushed open
     made its swing's energy (324 J for an ordinary push) from nowhere. Fix: the pusher pays at the booking
     (note_work at the efficiency of muscle, the work_out credit handed back), and what the stores cannot pay lands
     in `mech_in`, the booked flow from nowhere.

The closure here is the one the books keep: lattice + shed + pool + stores + pending acts + work_out - mech_in,
work_out being the IN-FLIGHT reservoir (spend_J credits it, the landing joules release it). w19 (E47, reply 19
catch 1): this closure used to leave work_out out ("a credit, not a store"), which hid the same double count the kick
had (a paid blow credited work_out twice); it is OUR error and it is in now. Both tests fail on the committed engine
a88c5a5.
"""
import numpy as np
import pytest

from src.voxel import energetics as EN
from src.voxel import scenes
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, STONE
from src.voxel.policy import TablePolicy
from src.voxel.scenes import _person, _Wants


def _closure(w):
    """Every joule the world and its bodies hold, less the booked flow from nowhere."""
    t = w.bh_terms()
    return (super(BodyWorld, w).total_energy() + t["pool_J"] + float(t["stores_J"]) + t["pending_J"]
            + float(t["work_out"]) - w.mech_in)


# ============================================================ 1. a person who left =====
def _room(n=32):
    w = BodyWorld(n, n, 40, voxel_cm=5)
    w.fill(0, n, 0, n, 0, 1, STONE)
    p = _person(w, 12, 12)
    w.policy = _Wants()
    for _ in range(81):                       # the heat record exists and has run its first seconds
        w.step()
    return w, p


def _leave_by_the_door(w, p):
    """What the will law does on reaching an exit (will.py): the flesh is read, the person is safe, `_leave`."""
    comp, sl = w._person_cells(p)
    own = w._claim_cells(p, comp, sl)
    p["safe"] = True
    w._leave(p, own)


def test_a_person_who_left_the_lattice_writes_no_heat_into_the_cells_it_left():
    w, p = _room()
    h = p["heat"]
    _leave_by_the_door(w, p)
    idx = tuple(h["cells"].T)                 # the voxels it had: air now
    assert not (w.smass[idx] > 0).any()
    assert float(np.abs(w.E[idx]).max()) == 0.0
    lo, hi = h["cells"].min(axis=0) - 3, h["cells"].max(axis=0) + 4
    box = tuple(slice(max(int(a), 0), int(b)) for a, b in zip(lo, hi))
    near = float(w.E[box].max())              # the warmest cell anywhere near it, as it leaves (about 1 J)
    pool0, c0 = h["T_pool"], _closure(w)
    for _ in range(400):                      # ten seconds: ten body seconds on the old code
        w.step()
    # the old law metabolised on those air cells (0.15 J/K a voxel): 3.2 J in a cell, 849 J in all, three times the
    # warmest cell near it and a pool 0.2 K colder. Conduction alone cannot make a cell warmer than its surroundings.
    assert float(w.E[idx].max()) <= near, "the body law wrote into cells that are no longer its flesh"
    assert h["T_pool"] == pool0, "a person out of the building is not stepped: its pool is where it left it"
    assert abs(_closure(w) - c0) < 1e-3       # and nothing was made or lost: it stays in the books, frozen


def test_a_person_who_left_still_counts_in_the_books():
    """Frozen is not forgotten: the pool and the stores of the person who left are still the world's joules."""
    w, p = _room()
    t0 = w.bh_terms()
    _leave_by_the_door(w, p)
    t1 = w.bh_terms()
    assert t1["pool_J"] == t0["pool_J"] and float(t1["stores_J"]) == float(t0["stores_J"])
    assert p["alive"] and p["safe"]


# ============================================================ 2. a pushed door =========
NX, NY, NZ, WALL_Y = 50, 40, 50, 25


class _Stay(TablePolicy):
    def pick(self, situation, menu):
        return 0


def _door_room():
    w = BodyWorld(NX, NY, NZ, voxel_cm=5)
    w.fill(0, NX, 0, NY, 0, 1, STONE)
    w.fill(0, NX, WALL_Y, WALL_Y + 1, 1, 45, STONE)
    w.fill(9, 31, WALL_Y, WALL_Y + 1, 1, 45, AIR)
    mid = w.add_door((10, WALL_Y), 20, 40, swing=-1, along=(1, 0), corner=(-1, -1), heavy=False)
    w.policy = _Stay()
    scenes._person(w, 38, 6)
    for _ in range(43):                       # the record exists and one body second has passed
        w.step()
    return w, mid, w.persons[0]


def _push_open_and_wait(w, mid, p):
    rec = w.mechs[mid]
    assert w.operate(p, mid, "open")["result"] == "pushing"
    for i in range(300):
        w.step()
        if rec["swing"] is None and i > 1:
            break
    assert w.is_open(mid)


def test_a_door_pushed_open_is_paid_for_by_the_pusher_and_the_books_close():
    w, mid, p = _door_room()
    assert p.get("heat") is not None
    c0, lat0, wo0, mi0 = _closure(w), super(BodyWorld, w).total_energy(), w.work_out, w.mech_in
    s0 = float(w.bh_terms()["stores_J"])
    _push_open_and_wait(w, mid, p)
    # the mechanical joules the push delivered are the joules that landed as heat. (w19/E47: work_out is the
    # in-flight reservoir, so it is back where it began once they land; it used to be read as a running credit.)
    work = super(BodyWorld, w).total_energy() - lat0
    assert w.work_out == pytest.approx(wo0, abs=1e-6), "landed: the reservoir the bill filled is empty again"
    assert 50.0 < work < 1000.0
    # old code: closure +324.5 J, stores untouched. Now the stores pay work / eta and the muscle keeps the waste heat.
    assert abs(_closure(w) - c0) < 1e-3, _closure(w) - c0
    # old code: stores untouched. Now they pay at least work / eta (the rest of the bill is the muscle's waste heat)
    assert s0 - float(w.bh_terms()["stores_J"]) >= work / EN.ETA * 0.999
    assert w.mech_in == mi0                   # the pusher could pay: nothing came from nowhere


def test_what_the_stores_cannot_pay_of_a_push_is_booked_as_mech_in_never_as_free_heat(monkeypatch):
    """The bill comes back one quarter paid (the stores are nearly empty): the quarter is the person's work, the other
    three quarters are the booked flow from nowhere, and none of it is a silent credit."""
    w, mid, p = _door_room()
    monkeypatch.setattr(w, "note_work", lambda who, tag, J, kind, zone_weights=None: {"scale": 0.25})
    mi0, lat0 = w.mech_in, super(BodyWorld, w).total_energy()
    _push_open_and_wait(w, mid, p)
    work = super(BodyWorld, w).total_energy() - lat0      # the swing's energy that landed as heat in the lattice
    assert work > 10.0
    assert w.mech_in - mi0 == pytest.approx(0.75 * work, rel=1e-4)
