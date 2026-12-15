"""w21 speed1: the exact speedups of the act's tail and the quiet turn, each shown to give the number the full code gives.

(a) the horizon memo (quiet._twin_horizon): kept for exactly the inputs the key names, never for another;
    `slowbody.watch_horizon` reads no name the key does not hold (a tripwire for the next edit);
(b) the kept looks (senses._look_slot) and rays (perceive.rays): a world run with them and a world run with them off
    hold the same beliefs after every tick, a cell edited by hand (no report to anyone) is seen at once;
(c) the summary of the heat kept under the epochs (lazylaws._hot): equal to one made fresh at every ask (the audit),
    and forgotten at once when a law that is not the engine's writes E by hand;
(d) the digest's table of excluded paths (quiet._excluded) answers as the rows do.
"""
import numpy as np
import pytest

from src.voxel import lazyaudit, perceive, quiet as Q, senses, slowtwins as TW
from src.voxel.scenes import _person
from src.voxel.sim import STONE, World


# ───────────────────────────────────────────────────────────── (a) the horizon memo
class _StubWorld:
    pass


class _StubTwin:
    name = "stub"

    def __init__(self):
        self.asked = 0

    def horizon(self, w, p, ctx):
        self.asked += 1
        return [(ctx["v"] * 10, "x")]


def test_a_the_horizon_is_kept_for_its_key_and_asked_again_for_another(monkeypatch):
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)     # (the audit asks the twin on every hit: this test counts the asks)
    w, tw = _StubWorld(), _StubTwin()
    p = {"pid": 7}
    ctx = {"v": 1}
    monkeypatch.setitem(TW.HORIZON_KEYS, "stub", lambda w_, p_, c_: repr(c_["v"]).encode())
    assert Q._twin_horizon(w, p, "stub", tw, ctx) == [(10, "x")]
    assert Q._twin_horizon(w, p, "stub", tw, ctx) == [(10, "x")]
    assert tw.asked == 1                                       # the second ask was kept
    ctx2 = {"v": 2}
    assert Q._twin_horizon(w, p, "stub", tw, ctx2) == [(20, "x")]
    assert tw.asked == 2                                       # another key: asked
    assert Q._twin_horizon(w, {"pid": 8}, "stub", tw, ctx2) == [(20, "x")]
    assert tw.asked == 3                                       # another body: its own slot
    got = Q._twin_horizon(w, p, "stub", tw, ctx2)
    got.append("scribble")
    assert Q._twin_horizon(w, p, "stub", tw, ctx2) == [(20, "x")]      # a caller's edit of the list does not reach the memo


def test_a_a_twin_with_no_key_or_a_none_key_is_asked_every_time(monkeypatch):
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)
    w, tw = _StubWorld(), _StubTwin()
    ctx = {"v": 1}
    for _ in range(3):
        Q._twin_horizon(w, {"pid": 1}, "stub", tw, ctx)
    assert tw.asked == 3
    monkeypatch.setitem(TW.HORIZON_KEYS, "stub", lambda *a: None)
    for _ in range(3):
        Q._twin_horizon(w, {"pid": 1}, "stub", tw, ctx)
    assert tw.asked == 6


def test_a_the_audit_catches_a_key_that_is_too_coarse(monkeypatch):
    """A key that forgets an input answers from the memo when it must not: with the audit on that raises."""
    w, tw = _StubWorld(), _StubTwin()
    p = {"pid": 1}
    monkeypatch.setitem(TW.HORIZON_KEYS, "stub", lambda *a: b"same for every v")
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    Q._twin_horizon(w, p, "stub", tw, {"v": 1})
    with pytest.raises(lazyaudit.LazyMismatch):
        Q._twin_horizon(w, p, "stub", tw, {"v": 2})


def test_a_the_body_key_holds_every_name_the_projection_reads():
    """`watch_horizon` (and `need_levels`, which it asks) read these keys off the body and these names and no others.
    A new input there is a new term `slowtwins._body_heat_horizon_key` must hold, or a memo hit would answer for the old
    one: this fails until the key is extended (then add the name here)."""
    from src.voxel import slowbody
    wh, nl = slowbody.watch_horizon.__code__, slowbody.need_levels.__code__
    strs = lambda c: {k for k in c.co_consts if isinstance(k, str) and len(k) < 40}
    assert strs(wh) == {"heat", "stores", "sheet", "mass_kg", "last", "dt", "P_total_w", "p_total_w", "sweat_g",
                        "latent_J", "breath_lat_J", "fit", "watch_rate", "water_g_s", "P_w"}
    # w22 fix (open point 4): the projection reads the rate record both body laws write (`watch_rate`: water and burn per second) before `last`; the key holds
    # `h.get("watch_rate")` (slowtwins._body_heat_horizon_key), so a new rate is a new key. (A name added with its reason, never removed.)
    # w22 mind2 (N30 (c)): WATCH_FINE_S, the finer step the projection takes inside the step that first sees a crossing, is a CONSTANT of the law (like
    # WATCH_STEP_S), not an input off the body: the key needs nothing new, the same stores and rates still decide the answer.
    assert set(wh.co_names) == {"DG", "FIT_WATCH", "TICK_S", "WATCH_FINE_S", "WATCH_LOOK_S", "WATCH_MARGIN", "WATCH_STEP_S", "copy",
                                "deepcopy", "fits", "float", "get", "int", "items", "max", "min", "need_levels", "next",
                                "signals", "step", "values"}
    assert strs(nl) == {"asleep", "awake", "policy", "backend", "watch_levels", "heat", "stores", "sheet", "mass_kg", "pid"}
    assert set(nl.co_names) == {"DG", "get", "getattr", "items", "signals"}


# ───────────────────────────────────────────────────────────── (d) the excluded table
def test_d_the_excluded_table_answers_as_the_rows_do(monkeypatch):
    paths = ["tick", "persons[3].heat", "persons[0].blood_o2", "persons[0].hp", "matter.x", "minds[1].bel", "shed",
             "persons[12].gaze_i", "nothing.at.all"]
    want = {p: any(ex.matches(p) for ex in Q.EXCLUDE) for p in paths}
    for _ in range(2):
        for p in paths:
            assert Q._excluded(p) is want[p]
            assert Q._excluded(p, extra=(p,)) is True
    assert Q._excluded("nothing.at.all", extra=("nothing.at.all",))
    rows = (Q.Exclude("only.this", "set", "t"),)
    monkeypatch.setattr(Q, "EXCLUDE", rows)                    # a test that replaces the table is answered by the new one
    assert Q._excluded("only.this") and not Q._excluded("tick")


# ───────────────────────────────────────────── (b) the kept looks and rays equal the full ones
def _room():
    w = World(60, 40, 14, voxel_cm=5)
    w.fill(0, 60, 0, 40, 0, 1, STONE)
    w.fill(25, 26, 0, 40, 1, 14, STONE)
    w.mat[25, 14:20, 1:9] = 0                                  # a doorway in the partition
    w.smass[25, 14:20, 1:9] = 0.0
    w.exits = []
    a = _person(w, 12, 10)
    a["name"] = "a"
    b = _person(w, 40, 24)
    b["name"] = "b"
    from src.voxel import scenes
    w.policy = scenes._Wants()                                 # (bodies that stand where they are: a still room is the case)
    return w, (a, b)


def _maps(w):
    out = []
    for p in w.persons:
        out.append((p["known"].tobytes(), p["free"].tobytes() if p.get("free") is not None else b"",
                    p["danger"].tobytes() if p.get("danger") is not None else b""))
    return out


def test_b_the_kept_looks_and_rays_give_the_beliefs_the_full_ones_give(monkeypatch):
    runs = []
    for kept in (False, True):
        monkeypatch.setattr(senses, "LOOK_ON", kept)
        monkeypatch.setattr(perceive, "RAYS_ON", kept)
        w, _ps = _room()
        trace = []
        for t in range(90):
            if t == 30:                                        # a wall put up by hand, nobody told
                w.mat[18:22, 6:12, 1:6] = STONE
                w.smass[18:22, 6:12, 1:6] = float(w.smass[25, 0, 1])
            if t == 60:                                        # and taken down again, by hand
                w.mat[18:22, 6:12, 1:6] = 0
                w.smass[18:22, 6:12, 1:6] = 0.0
            if t in (30, 60) and lazyaudit.enabled():          # (the audit of the bricks insists a write is reported: then it is
                from src.voxel import bricks as BR             #  told, and the kept looks still compare the cells themselves)
                BR.touch_all(w, ("matter", "E"))
            w.step()
            if t % 7 == 0:
                trace.append(_maps(w))
        runs.append(trace)
        if kept:
            assert senses.LOOK_COUNTS["hit"] > 0 and perceive.RAYS_COUNTS["hit"] > 0, \
                "the memos never answered: the test shows nothing"
    assert runs[0] == runs[1]


def test_b_rays_kept_equal_rays_full_on_random_questions_and_a_cell_edited_by_hand():
    w, (a, b) = _room()
    for _ in range(3):
        w.step()
    rng = np.random.default_rng(5)
    A = rng.uniform([2, 2, 2], [58, 38, 10], (24, 3)).astype(np.float32)
    B = rng.uniform([2, 2, 2], [58, 38, 10], (24, 3)).astype(np.float32)
    skip = [(0, 1)] * 24
    for rnd in range(3):
        for sk in (None, skip):
            full = w._rays_full(A, B, sk, None)[0]
            first = w.rays(A, B, skip=sk)
            again = w.rays(A, B, skip=sk)
            assert (full == first).all() and (full == again).all()
        if rnd == 0:
            w.mat[10:40, 20, 1:12] = STONE                     # a wall by hand across the room
            w.smass[10:40, 20, 1:12] = float(w.smass[25, 0, 1])
        if rnd == 1:
            w.smoke[:, :, :] = 0.5                             # and smoke everywhere (sight dims through it)
    assert perceive.RAYS_COUNTS["hit"] > 0


# ───────────────────────────────────────── (c) the heat summary kept under the epochs
def _lazy_room(cls=None):
    from src.voxel import scenes
    from src.voxel.bodyworld import BodyWorld
    cls = cls or BodyWorld
    nx, ny, nz = 44, 36, 24
    w = cls(nx, ny, nz, voxel_cm=5)
    w.body_heat = True                                          # (the body-second law runs: it writes E round a body, see UNREPORTED_E)
    w.fill(0, nx, 0, ny, 0, 1, STONE)
    w.fill(4, nx - 4, 4, ny - 4, 0, nz - 4, STONE)
    w.mat[5:nx - 5, 5:ny - 5, 1:nz - 5] = 0
    w.smass[5:nx - 5, 5:ny - 5, 1:nz - 5] = 0.0
    scenes._person(w, 10, 10)
    scenes._person(w, 18, 10)
    w.policy = scenes._Wants()
    return w


def test_c_the_kept_summary_is_the_summary_made_fresh_at_every_ask(monkeypatch):
    """With the audit on every reuse of a kept summary is compared with one made fresh, and a difference raises. A world with two
    bodies is stepped, the second tick onward asks the summary several times a tick."""
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    w = _lazy_room()
    before = lazyaudit.COUNTS.get("hot_epoch", 0)
    for _ in range(100):                                        # (a body second is a few dozen ticks: it runs more than once)
        w.step()
    assert lazyaudit.COUNTS.get("hot_epoch", 0) > before, "no kept summary was ever reused and audited"


def test_c_a_law_of_a_test_that_writes_E_by_hand_is_answered_with_a_summary_made_fresh_inside_it():
    """A law that is not the engine's is not trusted to report its writes: nothing kept under the epochs is used while it runs
    or after it, whatever it did. (The test's law reports as a test does, `touch_index`; an unreported E write is not seen
    by the occupancy the summary is made over either, and that is older than this.)"""
    from src.voxel import bricks as BR, lazylaws
    from src.voxel.bodyworld import BodyWorld

    class Hand(BodyWorld):
        seen = []

        def _law_identity(self):                        # (a law of this test, not of the engine)
            before = self._hot()
            self.E[30, 20, 5] += 7000.0
            BR.touch_index(self, "E", (30, 20, 5))
            after = self._hot()
            fresh = self._hot_make()
            sig = lambda h: (h.ebox, h.box, h.burn_asleep, h.skin_quiet, h.hot45, None if h.T is None else h.T.tobytes())
            Hand.seen.append((sig(after) == sig(fresh), after.ebox, lazylaws._UNTRUSTED.get(self)))
            return super()._law_identity()

    w = _lazy_room(Hand)
    for _ in range(3):
        w.step()
    live = [r for r in Hand.seen if r[1] is not None]
    assert live, "the law never ran inside a live tick"
    assert all(ok for ok, _b, _u in live)
    assert all(u == 1 for _ok, _b, u in live)           # (it was counted as a law that does not report)
    assert not lazylaws._UNTRUSTED.get(w)               # and the count is closed again


def test_c_a_summary_asked_while_a_persons_cells_are_lifted_is_that_states_own(monkeypatch):
    """The w18 worry: perception asks the summary while a person's cells are off the lattice. `_lift` and `_put` each report
    to the bricks, so the summary made between them has its own key, and the one after `_put` is made again: each is the
    summary a fresh make gives (the audit compares them on every reuse, and the signatures are compared here)."""
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    w = _lazy_room()
    for _ in range(6):
        w.step()
    p = w.persons[0]
    idx = tuple(np.argwhere(w.eid == w._eid_of(p)).T)
    assert len(idx[0]) > 0
    from src.voxel import lazymemo as memo
    w._tick_start()
    w._after_raster()
    st = memo.state(w)
    st.wdepth, st.mm = st.wdepth + 1, 0                        # (inside a law that writes matter, as `_law_will` is, which lifts and puts)
    try:
        sig = lambda h: (h.ebox, h.box, h.burn_asleep, h.skin_quiet, h.hot45, None if h.T is None else h.T.tobytes())
        h1 = w._hot()
        assert sig(h1) == sig(w._hot_make())
        lifted = w._lift(idx)
        h2 = w._hot()
        assert sig(h2) == sig(w._hot_make())
        assert sig(h2) != sig(h1), "lifting a warm body must change the summary, or the test lifts nothing"
        w._put(idx, lifted)
        h3 = w._hot()
        assert sig(h3) == sig(w._hot_make())
        assert sig(h3) == sig(h1)
        assert w._hot() is not None
    finally:
        st.wdepth -= 1
        st.mm = 1
        w._tick_end()


def test_a_the_real_body_horizon_kept_equals_the_projection_and_follows_every_input(monkeypatch):
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    w = _lazy_room()
    for _ in range(45):
        w.step()
    p = w.persons[0]
    assert p.get("heat") is not None, "the body has no heat record yet"
    name, tw, ctx = "body_heat", TW.TWINS["body_heat"], {"active": True}      # (the twin as `enter` hands it to an active body)
    hits0 = Q.HZ_COUNTS["hit"]
    first = Q._twin_horizon(w, p, name, tw, ctx)
    second = Q._twin_horizon(w, p, name, tw, ctx)          # (the audit recomputes it and compares)
    assert first == second == list(tw.horizon(w, p, ctx))
    assert Q.HZ_COUNTS["hit"] == hits0 + 1
    st = p["heat"]["stores"]
    for k, d in (("water_ml", -300.0), ("glyc_g", -20.0)):    # an input moves: the answer is made again, and is the fresh one
        st[k] += d
        assert Q._twin_horizon(w, p, name, tw, ctx) == list(tw.horizon(w, p, ctx))
    last = p["heat"].get("last") or {}
    if "P_total_w" in last:
        last["P_total_w"] = float(last["P_total_w"]) * 1.5
        assert Q._twin_horizon(w, p, name, tw, ctx) == list(tw.horizon(w, p, ctx))
