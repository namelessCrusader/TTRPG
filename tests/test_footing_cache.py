"""Perf-seams slice 6: THE BODY CLAIM IS KEPT WHILE NOTHING IT READS HAS MOVED.

`_claim_bodies` (the flesh with each person's eid, which `_law_footing` and a dozen laws a tick ask for) cost
about 5 ms of an idle tick: three passes over the whole lattice. It is now keyed on (the matter epoch of the
bricks, the body generation of the eid and `moving` writers, the identity of the three arrays, who is in the air,
and each person). Equal key, the claim of the last full pass is handed back (the same objects, read only).

What must hold: the answer is the one the full claim gives, always. So here: (1) the cache really hits on an idle
world; (2) a world with the cache and a world that remakes the claim every tick agree, bit for bit, through
standing, walking, a floor burnt out from under a person and a stamped eid; (3) audit mode (every hit also makes
the full claim) is silent on all of it; (4) MUTATIONS: a key that never moves, and a writer that skips its bump,
both make a stale claim, and the audit (and a plain read) catch it.
"""
import numpy as np
import pytest

from src.voxel import bricks as B
from src.voxel import lazyaudit as LA
from src.voxel import persons as P
from src.voxel import things as TH
from src.voxel.materials import AIR, FLESH, STONE
from src.voxel.scenes import _person, _Wants
from src.voxel.sim import World


def _room(n=36, nz=22):
    w = World(n, n, nz, voxel_cm=5)
    w.fill(0, n, 0, n, 0, 1, STONE)
    w.fill(0, n, 0, 2, 1, nz - 4, STONE)
    w.fill(0, n, n - 2, n, 1, nz - 4, STONE)
    w.fill(0, 2, 0, n, 1, nz - 4, STONE)
    w.fill(n - 2, n, 0, n, 1, nz - 4, STONE)
    w.policy = _Wants()
    return w


def _state(w):
    return (w.mat.tobytes(), w.eid.tobytes(), w.E.tobytes(),
            tuple((q["name"], tuple(sorted(map(tuple, (q.get("_own") or ()))))) for q in w.persons),
            tuple(q["_claim_tick"] for q in w.persons))


def _claims(w):
    return [(q["_claim_mask"].tobytes() if q.get("_claim_mask") is not None else None,
             tuple(sorted(map(tuple, q["_own"])))) for q in w.persons]


def _no_cache(monkeypatch):
    """The definition: the claim remade from the lattice every call."""
    orig = P.PersonsMixin._claim_bodies

    def always(self):
        _b = P._BR.state(self)
        _b.claim = None
        orig(self)
    monkeypatch.setattr(P.PersonsMixin, "_claim_bodies", always)


def _run(scene, ticks, cache, monkeypatch):
    if not cache:
        _no_cache(monkeypatch)
    w = scene()
    for _ in range(ticks):
        w.step()
    return w


def _stand():
    w = _room()
    _person(w, 18, 18)
    return w


def _walk():
    w = _room()
    _person(w, 10, 10)
    w.policy = _Wants(go=None)
    return w


def _two():
    w = _room()
    _person(w, 12, 18)
    _person(w, 16, 18)
    return w


@pytest.mark.parametrize("scene", [_stand, _walk, _two])
def test_cached_claim_is_the_full_claim_tick_by_tick(scene, monkeypatch):
    """Two worlds, one with the cache and one that remakes the claim at every call, agree bit for bit at every tick."""
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)   # (the audit makes a full claim on every hit: not counted)
    a = scene()
    n0 = {"full": 0}
    orig = P.PersonsMixin._claim_full

    def count(self, aloft):
        n0["full"] += 1
        return orig(self, aloft)
    monkeypatch.setattr(P.PersonsMixin, "_claim_full", count)
    snaps = []
    for _ in range(40):
        a.step()
        snaps.append((_state(a), _claims(a)))
    full_cached = n0["full"]
    monkeypatch.undo()
    _no_cache(monkeypatch)
    b = scene()
    for i in range(40):
        b.step()
        assert (_state(b), _claims(b)) == snaps[i], "tick %d differs" % i
    assert full_cached < 40, "the cache never hit: this proves nothing"


def test_an_idle_person_is_claimed_once(monkeypatch):
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)
    w = _stand()
    n = []
    orig = P.PersonsMixin._claim_full
    monkeypatch.setattr(P.PersonsMixin, "_claim_full", lambda s, a: n.append(1) or orig(s, a))
    for _ in range(30):
        w.step()
    assert len(n) <= 3, len(n)


def test_audit_is_silent_through_standing_walking_and_a_floor_burnt_away(monkeypatch):
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    LA.COUNTS.clear()
    w = _two()
    for _ in range(25):
        w.step()
    # the floor goes from under one of them
    q = w.persons[0]
    cells = np.argwhere(w.mat == FLESH)
    x, y = int(cells[:, 0].min()), int(cells[:, 1].min())
    w.fill(x - 3, x + 8, y - 3, y + 8, 0, 1, AIR)
    for _ in range(25):
        w.step()
    assert LA.COUNTS.get("claim_bodies", 0) > 0, "the audit never ran a claim"


def test_a_person_stepping_off_changes_the_claim():
    w = _stand()
    for _ in range(5):
        w.step()
    q = w.persons[0]
    before = frozenset(q["_own"])
    w.persons[0]["_claim_tick"] = None
    # the body is carried one cell by a writer that reports (a plain world step by hand)
    cells = np.argwhere(w.mat == FLESH)
    lo = cells.min(axis=0)
    w.mat[tuple(cells.T)], w.eid[tuple(cells.T)] = AIR, 0
    new = cells + np.array([3, 0, 0])
    w.mat[tuple(new.T)] = FLESH
    w.eid[tuple(new.T)] = q["eid"]
    B.touch_all(w, "matter")
    w._claim_bodies()
    assert q["_own"] == frozenset(tuple(int(v) for v in c) for c in new)
    assert q["_own"] != before


def test_MUTATION_a_key_that_never_moves_gives_a_stale_claim_and_the_audit_sees_it(monkeypatch):
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)   # (off first: the stale claim is read plain, then audited)
    monkeypatch.setattr(P._BR, "claim_key", lambda w_: (0, 0, 0, 0, 0))   # (read by persons: patched there)
    w = _two()
    for _ in range(4):
        w.step()
    w._claim_bodies()                     # cached under the key that never moves
    cells = np.argwhere(w.mat == FLESH)
    w.mat[tuple(cells.T)] = AIR           # every body vanishes; nobody reports it (and the key would not say)
    w.eid[tuple(cells.T)] = 0
    w.tick += 1
    w._claim_bodies()
    assert all(q["_own"] for q in w.persons), "the stale claim is what the mutation makes"
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    w.tick += 1
    with pytest.raises(LA.LazyMismatch):
        w._claim_bodies()


def _loose_cell_world():
    w = _stand()
    for _ in range(4):
        w.step()
    w._claim_bodies()                             # the claim is cached
    q = w.persons[0]
    w.mat[5, 5, 1] = FLESH                        # a loose cell of flesh, unowned
    w.smass[5, 5, 1] = 1.0
    B.touch_all(w, "matter")                      # (a raw scene write is reported, as scenes do)
    w.tick += 1
    return w, q


def test_the_stamp_of_an_eid_is_seen_by_the_claim():
    w, q = _loose_cell_world()
    w.stamp(q["eid"], np.array([[5, 5, 1]]))      # the real writer of eids, with its bump
    w._claim_bodies()
    assert (5, 5, 1) in q["_own"]


def test_MUTATION_a_writer_that_skips_the_bump_gives_a_stale_claim(monkeypatch):
    """With the bump of `stamp` skipped the claim stays the one without the cell (and the audit calls it so):
    the test above would not pass without the bump."""
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)
    w, q = _loose_cell_world()
    w._claim_bodies()                             # cached, the cell unowned
    assert (5, 5, 1) not in q["_own"]
    monkeypatch.setattr(TH._BR, "touch_body", lambda w_: None)
    w.stamp(q["eid"], np.array([[5, 5, 1]]))
    w.tick += 1
    w._claim_bodies()
    assert (5, 5, 1) not in q["_own"], "no bump, no new claim: the bump is what the key needs"
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    w.tick += 1
    with pytest.raises(LA.LazyMismatch):
        w._claim_bodies()
