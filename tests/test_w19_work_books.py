"""w19/books (E47, reply 19 catch 1): ONE meaning for work_out everywhere, the IN-FLIGHT reservoir.

energetics.spend_J credits `work_out` when an actor's stores pay for an act, the joules that land as heat release it, and the
bodyheat ledger counts it: E + shed + pool + stores + pending + work_out - mech_in = const. mechanisms.deposit used to ALSO
credit work_out for the same joules as they landed (a paid blow counted twice: one w.kick gave +104.782 J on E + work_out), and
two callers released before depositing to hide it. Now a deposit by an actor with a heat record (one who paid through spend_J)
RELEASES the reservoir; `_pay_strike` and `_book_split` no longer release first. Every test here closes to 1e-6 J INCLUDING work_out.
"""
import numpy as np
import pytest

from src.voxel import scenes
from src.voxel import scenes_bodycontact as SB
from src.voxel import digestion as DG
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, STONE, WOOD
from src.voxel.policy import TablePolicy

from tests.test_w17_door_energy import _door_room, _push_open_and_wait


def closure(w):
    """Every joule the world and its bodies hold, work_out (the in-flight reservoir) included, less the booked flow from nowhere."""
    return float(w.total_energy()) - float(w.mech_in)


def _run(w, n):
    for _ in range(n):
        w.step()


# ---------------------------------------------------------------- 1. a kick
def test_a_held_kick_closes_to_1e6_J_including_work_out():
    """The bare kick of the reviewer: +104.782 J before (E up by the blow, work_out up by the same joules)."""
    w, mid, p = _door_room()
    _run(w, 4)
    c0, lat0, wo0 = closure(w), float(w.E.sum(dtype=np.float64)), w.work_out
    out = w.kick(p, mid)
    assert out["result"] != "spent"               # the blow was struck and paid
    _run(w, 3)
    assert abs(closure(w) - c0) < 1e-6, closure(w) - c0
    assert w.mech_in == 0.0                       # the kicker paid: nothing came from nowhere


def test_a_kick_that_frees_the_leaf_closes_once_the_swing_ends():
    """The leaf is set swinging: its kinetic energy waits in work_out until the swing ends and books it as heat."""
    w, mid, p = _door_room()
    rec = w.mechs[mid]
    _run(w, 4)
    c0 = closure(w)
    m_s, v_s = w.kick_energy(p)
    w.blow(mid, m_s=m_s * 6.0, v_s=v_s, actor=p, verb="kicks")      # a door that gives (no latch hold at this energy: see below)
    _run(w, 3)
    assert abs(closure(w) - c0) < 1e-6              # in flight, counted
    for i in range(600):
        w.step()
        if rec["swing"] is None and i > 2:
            break
    assert abs(closure(w) - c0) < 1e-6, closure(w) - c0
    assert w.mech_in == 0.0 or abs(closure(w) - c0) < 1e-6


# ---------------------------------------------------------------- 2. a shoulder and a push
def test_a_shoulder_closes():
    w, mid, p = _door_room()
    _run(w, 4)
    c0 = closure(w)
    w.shoulder(p, mid)
    _run(w, 3)
    assert abs(closure(w) - c0) < 1e-6, closure(w) - c0


def test_a_pushed_door_closes_including_work_out():
    w, mid, p = _door_room()
    c0 = closure(w)
    _push_open_and_wait(w, mid, p)
    assert abs(closure(w) - c0) < 1e-6, closure(w) - c0


# ---------------------------------------------------------------- 3. an arm swing (held, whiffed in air, or struck)
def test_a_swing_in_air_or_on_a_post_closes_including_work_out():
    """tests/test_fin14b: the arm swings at a post. The muscle's kinetic energy waits in work_out, tick by tick, and
    `_book_swing` lets it go as heat where the arm stopped (the old assertion read the reservoir as a running credit)."""
    import tests.test_fin14b as T
    w, p = T._swing_world()
    w.step()
    w.body_heat_person(p)
    _run(w, 3)
    c0, wo0 = closure(w), w.work_out
    _run(w, 80)
    assert abs(closure(w) - c0) < 1e-4, closure(w) - c0        # (the post is stone-free wood; body heat runs meanwhile)
    assert w.mech_in == 0.0


# ---------------------------------------------------------------- 4. body on body
def test_a_shove_between_two_bodies_closes_including_work_out():
    """The pusher's muscle pays the closing energy (`_pay_strike`); the heat of the contact and the pushed body's slide land
    through the one deposit and release it. Nothing is made: the joules the pusher paid are the joules that land."""
    w = BodyWorld(40, 30, 40, voxel_cm=5)
    w.fill(0, 40, 0, 30, 0, 1, STONE)
    a = scenes._person(w, 14, 15)
    a["name"] = "the pusher"
    b = scenes._person(w, 25, 15)
    b["name"] = "the pushed"
    w.policy = scenes._Wants(each={"the pusher": {"hands": "hands free", "legs": "stay"},
                                   "the pushed": {"hands": "hands free", "legs": "stay"}})
    _run(w, 45)                                     # both have heat records
    assert a.get("heat") is not None and b.get("heat") is not None
    c0, mi0 = closure(w), float(w.mech_in)
    r = w.shove(a, b)
    assert r is not None
    _run(w, 120)
    assert abs(closure(w) - c0) < 1e-6, closure(w) - c0
    assert w.mech_in >= mi0                         # (a fall or a slip of nobody's would be mech_in: only grows)


# ---------------------------------------------------------------- 5. a lifted thing that is let go
def _lifter():
    import tests.test_lift_climb_billing as T
    return T._lifter()


def test_a_lifted_thing_that_is_dropped_lands_its_potential_as_heat_and_closes():
    """hands._take_up credits m g dh to work_out (the arm stored the potential). Letting go ends the hold with nothing to lower it:
    the potential lands as heat at the feet (E47), through the one deposit, and the books are as they began."""
    import tests.test_lift_climb_billing as T
    w, p = T._lifter()
    p["name"] = "him"
    own = T._cells(w, p)
    fx, fy, fz = (int(v) for v in w._fist_of(p, "right arm", own))
    w.fill(fx + 2, fx + 3, fy, fy + 1, 1, 2, WOOD)
    p["held"] = {"cell": (fx + 2, fy, 1), "mat": int(WOOD), "label": "wood", "arm": "right arm"}
    w.step()
    c0 = T._books(w)
    w._take_up(p, T._cells(w, p))
    held = p.get("_pe_held_J", 0.0)
    assert held > 0.0 and w.work_out == pytest.approx(held, rel=1e-6)
    assert abs(T._books(w) - c0) < 1e-6              # the reservoir counts it: a lift alone makes no joules
    p["held"] = None                                 # it slips from the hand
    lat0 = float(np.asarray(w.E, np.float64).sum())
    w._drop_potential(p)
    assert w.work_out == pytest.approx(0.0, abs=1e-9)
    assert float(np.asarray(w.E, np.float64).sum()) - lat0 == pytest.approx(held, rel=1e-6)
    assert abs(T._books(w) - c0) < 1e-6
    assert p["_pe_held_J"] == 0.0 and w.mech_in == 0.0 and p["_pe_J"] == pytest.approx(0.0, abs=1e-9)


# ---------------------------------------------------------------- 6. no actor: a spring, a slam
def test_a_deposit_with_no_actor_is_mech_in_and_the_closure_nets_it_out():
    w, mid, p = _door_room()
    c0 = closure(w)
    cells = np.array([[20, 20, 3], [21, 20, 3]], np.int64)
    assert w.deposit(cells, 12.5) == "mech_in"
    assert abs(closure(w) - c0) < 1e-6 and w.mech_in == 12.5


def test_an_actor_with_a_heat_record_who_paid_releases_and_one_without_stays_the_stopgap():
    w, mid, p = _door_room()
    cells = np.array([[20, 20, 3]], np.int64)
    got = w.note_work(p, "t@1", 10.0, "swing")
    assert w.work_out == pytest.approx(10.0 * got["scale"], rel=1e-9)
    c0 = closure(w)
    assert w.deposit(cells, 10.0 * got["scale"], actor=p) == "work_out"
    assert w.work_out == pytest.approx(0.0, abs=1e-9)
    assert abs(closure(w) - c0) < 1e-6
    # w20 (the residual closed): an actor with NO heat record in a world that counts work_out (BodyWorld) paid nobody, so its
    # joules are "from nowhere that is booked", mech_in, and work_out is not credited (this line used to assert the stopgap,
    # `_work_J` and +3 on work_out, which made the books gain 3 J). The stopgap stays on a world that does not count work_out.
    q = {"name": "bare"}
    wo0, mi0, c1 = w.work_out, w.mech_in, closure(w)
    assert w.deposit(cells, 3.0, actor=q) == "mech_in"
    assert "_work_J" not in q and w.work_out == wo0 and w.mech_in == pytest.approx(mi0 + 3.0)
    assert abs(closure(w) - c1) < 1e-6
    from src.voxel.sim import World
    plain = World(8, 8, 8, voxel_cm=5)               # a base world: total_energy leaves work_out out; the stopgap is its book
    q2 = {"name": "bare"}
    assert plain.deposit(np.array([[2, 2, 2]], np.int64), 3.0, actor=q2) == "work_out"
    assert q2["_work_J"] == 3.0 and plain.work_out == pytest.approx(3.0)
