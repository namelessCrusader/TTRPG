"""w18 mind lane tests (reply 18 Q2 and Q5): the body channels "safety" and "rest", the exertion state, the trimmed barred room, and the runner's LEFT
reading on a real room. Imports src/voxel, so it runs under python3:

    PYTHONHASHSEED=0 PYTHONPATH=. python3 -m lab.mindL.test_mvp1_channels
"""
from __future__ import annotations

import math
import os

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

from lab.mindL import mvp1_room as R
from src.voxel import mindlink
from src.voxel.materials import BODY, TICK_S

_ROOM = {}


def room():
    """One settled room per process (building is the cost)."""
    if "r" not in _ROOM:
        _ROOM["r"] = R.settle(R.build())
    return _ROOM["r"]


# ------------------------------------------------------------------ the exertion state (bodyheat.bh_exert)
def test_exertion_is_the_leaky_integral_in_closed_form_exact_for_any_dt():
    w = room()["w"]
    from src.voxel.bodyheat import EXERT_TAU_S as tau_s
    x = 3.0
    h1, h2, h3 = {}, {}, {}
    w.bh_exert(h1, 7200.0, x)                                    # one step of two hours
    for _ in range(7200):
        w.bh_exert(h2, 1.0, x)                                   # 7200 steps of a second
    for dt in (1000.0, 2200.0, 4000.0):                          # three uneven steps
        w.bh_exert(h3, dt, x)
    want = x * tau_s * (1.0 - math.exp(-7200.0 / tau_s))
    for h in (h1, h2, h3):
        assert abs(h["exert_Ms"] - want) < 1e-9 * want, (h, want)
    # then no work: it leaks by exp(-dt/tau), in one step or many
    a, b = dict(h1), dict(h1)
    w.bh_exert(a, 5 * 3600.0, 0.0)
    for _ in range(5):
        w.bh_exert(b, 3600.0, 0.0)
    assert abs(a["exert_Ms"] - b["exert_Ms"]) < 1e-9 * a["exert_Ms"] and abs(a["exert_Ms"] - want * math.exp(-5 * 3600.0 / tau_s)) < 1e-9 * want


def test_a_body_that_works_gets_tired_and_a_still_one_does_not_and_the_books_are_not_touched():
    r = room()
    w, p = r["w"], r["persons"][0]
    h = p["heat"]
    assert abs(float(h.get("exert_Ms", 0.0))) < 1e-6                  # settled at rest: x = max(met - 1, 0) = 0
    E0 = w.total_energy()
    h["exert_Ms"] = 0.0
    w.bh_exert(h, 576.0, mindlink.FLEE_MET - 1.0)                    # 576 s of running
    rest, safety = mindlink.body_feels(p, w.tick)
    assert abs(rest - mindlink.INN_FLEE_REST) < 0.02 * mindlink.INN_FLEE_REST and safety == 0.0     # +0.02 (less the 576 s of leak, 1 percent)
    assert w.total_energy() == E0                                    # a reading of power the law already books: it writes no joule
    h["exert_Ms"] = 0.0


# ------------------------------------------------------------------ the mapping to the inn's scale
def test_the_mapping_constants_are_the_inns_and_fixed_before_any_room_outcome():
    from src.voxel import energetics as EN
    assert mindlink.INN_FLEE_REST == 0.02 and mindlink.INN_FLEE_S == 576.0                     # lab/world2 EXERT["flee to"] x DUR["flee to"] turns of 288 s
    assert abs(mindlink.REST_PER_METS * (mindlink.FLEE_MET - 1.0) * mindlink.INN_FLEE_S - 0.02) < 1e-15
    assert abs(mindlink.FLEE_MET - EN.met_of_speed(EN.RUN_MPS * (1 + 1e-9))) < 1e-12 and 8.5 < mindlink.FLEE_MET < 8.6
    # sustained running saturates at 1 after tau, as 50 flights do in the inn
    from src.voxel.bodyheat import EXERT_TAU_S
    assert abs(mindlink.REST_PER_METS * (mindlink.FLEE_MET - 1.0) * EXERT_TAU_S - 50 * 0.02) < 0.01 * 1.0
    assert mindlink.HARM_KNOTS == ((0.0, 0.0), (BODY["faint_burn"], 0.6), (BODY["death_burn"], 1.0))


def test_safety_is_the_combined_tissue_damage_through_the_two_events_both_worlds_have():
    f = lambda **k: mindlink.body_feels(dict(heat={}, **k), 0)[1]
    assert f(hurt=0.0, burn=0.0) == 0.0
    assert abs(f(hurt=BODY["faint_burn"], burn=0.0) - 0.6) < 1e-12                  # knocked down (inn hp 4 -> safety 0.6) = the engine's faint line
    assert abs(f(hurt=0.0, burn=BODY["faint_burn"]) - 0.6) < 1e-12                  # a burn reads the same (one combined damage)
    assert abs(f(hurt=BODY["faint_burn"] / 2, burn=BODY["faint_burn"] / 2) - 0.6) < 1e-12
    assert abs(f(hurt=BODY["death_burn"], burn=0.0) - 1.0) < 1e-12 and f(hurt=1.0, burn=1.0) == 1.0
    xs = [i / 100 for i in range(0, 101)]
    ys = [f(hurt=x, burn=0.0) for x in xs]
    assert all(b >= a for a, b in zip(ys, ys[1:])) and all(0.0 <= y <= 1.0 for y in ys)
    assert abs(f(hurt=0.05) - 0.15) < 1e-12                                          # a light bruise: 3 x the harm up to the faint line


def test_body_hands_four_numbers_and_the_catalog_needs_and_fold_watchpoints_stay_hunger_and_thirst():
    r = room()
    from src.mind.loop import Mind, MindConfig
    if "pol" not in _ROOM:
        _ROOM["pol"] = mindlink.link(r["w"], mind=Mind(MindConfig(seed=0)))
    be = _ROOM["pol"].backend
    p = r["persons"][0]
    b = be.body(str(p["pid"]))
    assert [k for k, _ in b] == ["hunger", "rest", "safety", "thirst"] and all(isinstance(x, float) and 0.0 <= x <= 1.0 for _, x in b)
    assert mindlink.BODY_SIGNALS == ("hunger", "thirst") and set(be.watch_levels()) == {"hunger", "thirst"}
    p["hurt"] = 0.1
    try:
        d = dict(be.body(str(p["pid"])))
        assert abs(d["safety"] - 0.3) < 1e-12
        # the words the rules arm reads (the self state) are not moved by it: only hunger and thirst feel
        assert set(be._felt_needs(p)) <= {"hunger", "thirst"}
    finally:
        p["hurt"] = 0.0


# ------------------------------------------------------------------ the trimmed barred room
def test_the_room_is_trimmed_with_the_jug_and_the_bread_two_metres_apart():
    r = room()
    assert (R.IN_X, R.IN_Y, R.IN_Z, R.WALL) == (64, 64, 44, 2) and R.VOXEL_CM == 5
    assert (R.IN_X * 5, R.IN_Y * 5, R.IN_Z * 5) == (320, 320, 220)                       # 3.2 x 3.2 x 2.2 m
    w = r["w"]
    assert (R.NX, R.NY, R.NZ) == (68, 90, 47) and R.NX * R.NY * R.NZ == 287640            # the reviewer's trim was 68 x 80 x 47 = 255,680 with a 12-cell strip; the
    #                                                                                         outward leaf needs 18 cells of clear air, so the strip is 22 (287,640 against 460,032)
    assert tuple(w.mat.shape) == (R.NX, R.NY, R.NZ)
    jug, bread = w.stores[r["sids"]["water"]]["cell"], w.stores[r["sids"]["food"]]["cell"]
    d_m = math.hypot(jug[0] - bread[0], jug[1] - bread[1]) * R.VOXEL_CM / 100.0
    assert d_m >= 2.0, d_m
    # every body stands inside the room, on its floor
    y_in0, y_in1 = R.OUT_Y + R.WALL, R.NY - R.WALL
    for p in r["persons"]:
        cx, cy = (int(c) for c in p["anchor"])
        assert R.WALL < cx < R.NX - R.WALL and y_in0 < cy < y_in1


def test_the_door_is_on_the_south_wall_swings_out_and_is_fastened_from_outside_with_no_key_inside_and_open_jams():
    r = room()
    w = r["w"]
    rec = w.mechs[r["door"]]
    assert R.FASTENING == "bar" and r["meta"]["fastening"] == "bar"      # w19/E46: the engine's own bar, outside; the deadbolt stays selectable
    assert rec["swing_n"][1] == -1.0 and rec["swing_n"][0] == 0.0                         # the leaf opens OUTWARD, south
    assert w.exits and w.exits[0][1] == R.OUT_Y - R.EXIT_BEYOND                           # w20: the exit is a place OUTSIDE, beyond the leaf's whole swing (not the leaf)
    assert rec.get("bar") and w.bar_seated(rec) and not rec["locks"]                      # the bar is seated, in brackets OUTSIDE the wall
    assert all(c[1] < R.OUT_Y for c in rec["bar"]["brackets"])
    assert not any("key" in t or "tool" in t for t in w.things.values())                  # no key and no pick exists anywhere in the world
    assert not any("key" in (p.get("held") or {}) for p in r["persons"]) and not any(p.get("held") for p in r["persons"])
    # `open` from inside: the engine's own word, the bolt stays thrown, nobody is gated
    p = r["persons"][0]
    out = w.operate(p, r["door"], "open")
    print("  open ->", out["result"], out.get("why"))
    assert out["result"] == "jammed" and out["why"] == "barred", out
    assert w.bar_seated(rec)
    w.operate(p, r["door"], "release")
    # the menu still offers open and kick_in, and nothing that undoes the fastening (no use_key, no unbar_door)
    from src.mind.loop import Mind, MindConfig
    if "pol" not in _ROOM:
        _ROOM["pol"] = mindlink.link(w, mind=Mind(MindConfig(seed=0)))
    w.attention = "onset"
    verbs = set()
    for q in r["persons"]:
        verbs |= {o.verb for o in _ROOM["pol"].backend.bind(str(q["pid"]))}
    assert {"open", "kick_in"} <= verbs and not ({"use_key", "unbar_door", "bar_door", "pick_lock"} & verbs), verbs


def test_E46_the_physical_bar_cannot_be_lifted_from_inside_through_the_wall():
    """TURNED OVER (w19): this was the tripwire test_KNOWN_ENGINE_LIMIT, which said it would fail on purpose when the engine closed the reach hole.
    E46 (reply 19 Q3) landed: mechlaw reach is a clear-of-solid line, so a bar on the outside of the 10 cm wall is out of reach of a body inside.
    The room's default fastening is now the stout outside bar (w19 books lane, mvp1_room.door_kwargs)."""
    r = R.settle(R.build(fastening="bar"))
    w = r["w"]
    rec = w.mechs[r["door"]]
    assert rec["swing_n"][1] == -1.0 and w.bar_seated(rec) and all(c[1] < R.OUT_Y for c in rec["bar"]["brackets"])      # the bar IS outside the wall
    assert not any(row["op"] == "bar" for q in r["persons"] for row in w.mech_affords(q))   # and the menu offers no lift to anyone inside
    out = w.operate(r["persons"][1], r["door"], "bar")                                    # body B, inside, at the door
    assert out["result"] == "out of reach" and w.bar_seated(rec)                          # the stone is in the way: it stays seated
    _ROOM.pop("pol", None)


# ------------------------------------------------------------------ LEFT on a real room
def test_the_probe_records_the_exit_and_the_learner_drops_the_open_step_and_a_left_body_is_not_read_by_others():
    import numpy as np
    from lab.mindL import mvp1_run as RUN, seam_adapter as SA
    from src.mind.api import SelfState
    from src.mind.seam import Seen
    r = room()
    probe = RUN.Probe(r, 3)
    a, b, c = r["persons"]
    assert all(row is not None for row in [probe.numbers(p) for p in r["persons"]])
    n = probe.numbers(a)
    assert len(n) == len(RUN.Probe.TURN_COLS) and n[-1] == 0 and n[-3] == 0.0 and n[-2] == 0.0
    a["safe"] = True
    try:
        probe.turn_end()
        who = str(a["pid"])
        assert probe.left[who] == r["w"].tick and probe.turns[-1][1][0][-1] == 1 and str(b["pid"]) not in probe.left
        t0 = probe.left[who]
        probe.turn_end()
        assert probe.left[who] == t0                                               # the first exit tick is kept
        probe.arrived[str(b["pid"])] = 123
        b["safe"] = True
        probe.turn_end()
        assert probe.left[str(b["pid"])] == 123                                    # the exact tick of the 'arrives' event when it was read
        now, acts = probe.observer(str(c["pid"]))
        assert who not in now and str(b["pid"]) not in now                         # nobody reads a body that is out
    finally:
        a["safe"] = b["safe"] = False
    # the learner: the step open at the exit is dropped, never learned from
    h = SA.Household(seed=1, learn=True, clock=lambda: 0)
    ag = h.agent("A")
    from lab.mindL.test_seam_adapter import menu, opt
    M = menu(opt("drink", "drink"), opt("wait", "wait"))
    T, p, need = ag.probs(Seen(M, SelfState("A"), (("hunger", 0.1), ("thirst", 0.5))))
    ag.open_step(p, 0, need, 0.0)
    d = h.drop("A")
    assert d["kind"] == "drop" and ag.step is None and ag.learned == 0 and h.drop("A") is None


def test_the_observer_reads_the_others_hurt_as_the_safety_number():
    from lab.mindL import mvp1_run as RUN
    r = room()
    probe = RUN.Probe(r, 3)
    a, b, c = r["persons"]
    b["hurt"] = 0.2
    try:
        vals = [probe.observer(str(a["pid"]))[0][str(b["pid"])]["hurt"] for _ in range(3)]
    finally:
        b["hurt"] = 0.0
    assert all(0.0 <= v <= 1.0 for v in vals) and sum(vals) / 3 > 0.3                 # 0.6 + noise sd 0.12, clipped


if __name__ == "__main__":
    n = 0
    for k, f in sorted(globals().items()):
        if k.startswith("test_"):
            f()
            n += 1
            print("ok", k)
    print(n, "passed")
