"""N30 (w22, reply 20 Q1): felt effort at a real scale and the innate least-effort default. Built by hand, no room except where a test says so.
w22 mind2 (reply 21 STOP-SHIP): the default is FORM 2 (concave in the joules, attenuated by the drive, PASS_RULE_MVP1_addendum4_2026-12-13.txt), and the gate
tests at the end run it on the REAL room's menus (the walks to the jug and the bread at 66-356 J) with the bodies' own B3U blobs.

    PYTHONHASHSEED=0 PYTHONPATH=. python3 -m pytest lab/mindL/test_mvp1_effort.py   (the room tests need python3, the engine)
"""
from __future__ import annotations

import math
import os
import pickle

import numpy as np
import pytest

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

from lab.mindL import seam_adapter as SA
from src.mind.api import Menu, Option, Ref, SelfState
from src.mind.seam import Seen
from src.voxel import mindlink
from src.voxel.bodyheat import EXERT_TAU_S

CH = os.path.expanduser("~/.cache/mark1-build/mindL6/B3U/childhoods/childU_10_%s_30.pkl")
STORE, DOOR, SPOT = Ref("thing", "s1", "the water"), Ref("thing", "e9", "the door"), Ref("place", "5,5", "the far wall")


def opt(verb, text, target=None, J=0.0):
    roles = {} if target is None else {"target": target}
    return Option(verb, roles, text, "g", 3, features=(("effort_J", J),) if J is not None else ())


def menu(*os_):
    n = len(os_)
    return Menu(tuple(os_), (), tuple(os_), (), (0.0,) * n, (0.0,) * n, (0.0,) * n)


# what the room offers: a mouthful and a helping (33 J: the arm raised), a walk of 10 m, a flight of 10 m, a blow, a kick on the door, a take, a wait
M = menu(opt("drink", "drink", STORE, 33.0), opt("eat", "eat", STORE, 33.0), opt("walk_to", "walk", SPOT, 900.0), opt("flee_to", "flee", SPOT, 2500.0),
         opt("strike", "strike", Ref("person", "p1", "Mara"), 180.0), opt("kick_in", "kick", DOOR, 520.0), opt("take", "take", Ref("thing", "e3", "a stone"), 110.0),
         opt("wait", "wait"))
WAIT, DRINK, EAT = 7, 0, 1


def sated(body=None):
    return Seen(M, SelfState("Ann"), {"hunger": 0.0, "thirst": 0.0, "rest": 0.0, "safety": 0.0, **(body or {})})


def learners():
    SA.use_family_cast()                     # the cast every carried blob was made under (module state, once, for every learner alike)
    out = [SA.Learner("fresh", seed=1)]
    if os.path.exists(CH % "Jon"):
        out += [SA.Learner("carried", blob=pickle.load(open(CH % n, "rb"))["blob"], seed=1) for n in ("Jon", "Mara", "Pip")]
    return out


def test_rest_scale_fits_the_perceived_exertion_data_and_is_far_above_the_w18_scale():
    (w1, r1), (w2, r2) = mindlink.RPE_AT_MIN10
    for w, r in ((w1, r1), (w2, r2)):
        met = (w / mindlink.EN.ETA) / (mindlink.EN.MET_W_PER_KG * 70.0)
        X = (met - 1.0) * EXERT_TAU_S * (1.0 - math.exp(-600.0 / EXERT_TAU_S))
        want = (r - 6.0) / 14.0
        assert abs(mindlink.REST_PER_METS * X - want) < 0.04, (w, mindlink.REST_PER_METS * X, want)      # within 0.04 of the rating's share of the scale
    assert 20 * 4.6e-6 < mindlink.REST_PER_METS < 40 * 4.6e-6                                       # the reviewer's 20-25x, to a factor 1.6
    assert EXERT_TAU_S == 900.0


def test_a_kick_and_ten_minutes_of_hard_work_read_on_the_felt_scale():
    from src.voxel import energetics as EN
    h = {}
    x = 8.5 - 1.0
    a = math.exp(-600.0 / EXERT_TAU_S)
    h["exert_Ms"] = x * EXERT_TAU_S * (1.0 - a)
    rest, _ = mindlink.body_feels(dict(heat=h), 0)
    assert 0.4 < rest < 0.5                                                                      # reviewer: about 0.4-0.5
    kick = {"exert_Ms": (520.0 / (EN.MET_W_PER_KG * 70.0))}                                       # 520 J above rest, in MET-seconds
    assert mindlink.body_feels(dict(heat=kick), 0)[0] < 0.01
    # a steady walk reads light, a steady 8.5 MET near the ceiling, a still body 0
    walk = {"exert_Ms": (3.3 - 1.0) * EXERT_TAU_S}
    hard = {"exert_Ms": x * EXERT_TAU_S}
    assert 0.2 < mindlink.body_feels(dict(heat=walk), 0)[0] < 0.4 and 0.8 < mindlink.body_feels(dict(heat=hard), 0)[0] <= 1.0
    assert mindlink.body_feels(dict(heat={}), 0)[0] == 0.0


def test_the_effort_feature_is_not_a_reader_column_and_is_not_counted_as_unknown():
    a = SA.Learner("Ann")
    a.encode(sated())
    assert a.unknown == {} and a.unmapped == {"kick_in": 1}      # kick_in has no reader row (the unmapped verb); nothing else is dropped


@pytest.mark.parametrize("who", range(4))
def test_a_sated_learner_waits_more_than_it_does_any_act(who):
    ls = learners()
    if who >= len(ls):
        pytest.skip("no carried blob")
    a = ls[who]
    T, p, need = a.probs(sated())
    assert T["effort"][WAIT] == 0 and (T["effort"][:7] < 0).all()
    if a.name == "fresh":
        assert p[WAIT] > max(p[:WAIT]), p                    # an unlearned body: the default alone makes waiting the likeliest
    else:
        # a carried body has the inn's learned weights: only the default is compared, the same weights with the default off must give a smaller wait
        z = (T["actor"] + T["world"]) / a.tau(need)
        q = np.exp(z - z.max())
        q /= q.sum()
        assert p[WAIT] > q[WAIT], (p[WAIT], q[WAIT])
        assert all(p[WAIT] / p[i] > q[WAIT] / q[i] for i in range(WAIT)), (p, q)      # against every act, wait gains on it
        # and an act that costs a kilojoule or more (a walk, a flight, a kick) is no likelier than a wait unless the learned weights say so by more than the default
        assert all(p[i] < p[WAIT] for i in (2, 3, 4, 5) if T["actor"][i] <= T["actor"][WAIT] + 0.02), p


@pytest.mark.parametrize("who", range(1, 4))
@pytest.mark.parametrize("body,drive,at", [({"thirst": 1.0}, DRINK, 0.8), ({"hunger": 1.0}, EAT, 0.7)])
def test_a_thirsty_or_hungry_carried_learner_still_drinks_and_eats(who, body, drive, at):
    ls = learners()
    if who >= len(ls):
        pytest.skip("no carried blob")
    a = ls[who]
    _T, p0, _ = a.probs(sated())
    _T, p, _ = a.probs(sated(body))
    # the need still moves the pick: far likelier than sated, and a real share of the picks, against the 0.03-0.2 of a sated body
    assert p[drive] > 3 * p0[drive] and p[drive] > 0.2, (p0, p)
    assert p[WAIT] < p0[WAIT]


def test_a_fresh_learner_with_a_belief_that_a_mouthful_helps_drinks_when_the_need_is_great():
    a = learners()[0]
    from lab.mindL import reader
    a.mind.wm.M[reader.VI["drink"], a.D.DRIVES.index("thirst"), 0] = -1.0     # a belief that one drink empties the need (what experience gives it)
    _T, p0, _ = a.probs(sated())
    T, p, _ = a.probs(sated({"thirst": 1.0}))
    assert p[DRINK] > 2 * p0[DRINK] and T["world"][DRINK] > 0, (p0, p, T["world"])


def test_the_default_is_the_same_formula_for_every_option_and_an_unmapped_verb_pays_too():
    a = SA.Learner("Ann", seed=3)
    m = menu(opt("pick_lock", "pick", DOOR, 400.0), opt("wait", "wait"))
    T, p, need = a.probs(Seen(m, SelfState("Ann"), {"hunger": 0.0, "thirst": 0.0}))
    want = -SA.EFFORT_C * math.log1p(400.0 / SA.EFFORT_J0)              # sated: D = 0, the whole cost
    assert abs(T["effort"][0] - want) < 1e-12 and T["effort"][1] == 0.0 and p[1] > p[0]


def test_the_effort_unit_is_the_engines_own_stroke_and_the_form_is_concave_and_eased_by_the_options_own_relief():
    assert abs(SA.EFFORT_J0 - mindlink.STROKE_J) < 1e-3              # not a free number
    assert SA.EFFORT_C == 1.0 and SA.EFFORT_KR == 100.0 and not hasattr(SA, "EFFORT_K")      # w23: reply 23, K_r 100, K_e 0 (no drive easing)
    J = np.array([0.0, 33.443, 66.0, 187.0, 356.0, 1192.0])
    e0, e1 = SA.effort_score(J, 0.0), SA.effort_score(J, 0.03)
    assert e0[0] == 0.0 and (np.diff(e0) < 0).all()                  # dearer is worse, free is free
    assert (np.diff(np.diff(e0) / np.diff(J)) > 0).all()                # concave: the cost per joule falls as the act grows
    assert (e1[1:] > e0[1:]).all() and (e1[1:] < 0).all()            # an act that promises relief feels less of the same cost
    assert abs(SA.effort_score([33.443], 0.0)[0] + SA.EFFORT_C * math.log(2.0)) < 1e-9


@pytest.mark.parametrize("R", [-0.01, -0.05, -50.0])
def test_a_negative_relief_is_clamped_to_zero_so_the_effort_is_finite_nonpositive_and_uneased(R):
    J = np.array([0.0, 33.443, 187.0, 356.0])
    got = SA.effort_score(J, np.full(4, R))
    want = -SA.EFFORT_C * np.log1p(J / 33.443)                       # the un-eased -C ln(1 + J/J0)
    assert np.isfinite(got).all() and (got <= 0).all() and np.allclose(got, want, atol=1e-12)
    assert 1.0 + SA.EFFORT_KR * R < 1.0 or R >= 0                    # (K_r R alone would have eased the cost to a reward or a pole: the clamp is what keeps it sound)


def test_the_effort_term_is_the_options_own_world_plus_dest_relief_in_the_learner():
    a = _believer()
    m = menu(_walk("goal_drink"), _walk(None, "door"), opt("wait", "wait"))          # (no drink in reach: f1 would deduct the relief already here)
    T, _p_, _n = a.terms(Seen(m, SelfState("x"), {"hunger": 0.0, "thirst": 0.8, "rest": 0.0, "safety": 0.0}))
    assert T["dest"][0] > 0
    want = SA.effort_score([187.0, 187.0, 0.0], T["world"] + T["dest"])
    assert np.allclose(T["effort"], want, atol=1e-12)
    assert T["effort"][0] > T["effort"][1]                           # the walk that advertises water is eased, the door is not
    assert T["effort"][1] == -SA.EFFORT_C * math.log1p(187.0 / SA.EFFORT_J0)


# ------------------------------------------------------------------ the engine's estimate, in the room
_ROOM = {}


def room():
    if "r" not in _ROOM:
        from lab.mindL import mvp1_room as R
        _ROOM["r"] = R.settle(R.build(seed=10, n_bodies=3))
    return _ROOM["r"]


def test_the_room_prices_each_option_from_the_engines_own_energetics():
    from src.voxel.mindlink import VoxelBackend
    from src.voxel import energetics as EN, exertion as EX
    r = room()
    w = r["w"]
    be = VoxelBackend(w)
    p = r["persons"][0]
    feats = {}
    for o in be.bind(str(p["pid"])):
        feats[o.verb] = dict(o.features).get("effort_J")
    assert feats["wait"] == 0.0 and all(v is not None and v >= 0.0 for v in feats.values()), feats
    for v in ("drink", "eat"):
        if v in feats:
            assert 0.0 < feats[v] < 100.0                             # a mouthful: the arm raised, 33 J, no more
    if "kick_in" in feats:
        mass = p["heat"]["sheet"]["mass_kg"]
        walk = feats["kick_in"] - EX.strike(p, "kick")["E_J"] / EN.ETA
        assert walk >= -1e-6 and feats["kick_in"] > 400.0             # a kick of about 115 J over 0.22
    if "strike" in feats:
        assert feats["strike"] >= EX.strike(p, "punch")["E_J"] / EN.ETA - 1e-6


# ------------------------------------------------------------------ the GATE on the real room (reply 21 STOP-SHIP): the form must not make the way to water or bread unreachable
SEED = 10
_REAL = {}


def real():
    """{name: (carried learner, fresh learner, Menu of the body's REAL bound options in the settled seed-10 room)} for A, B, C."""
    if "m" not in _REAL:
        from lab.mindL import mvp1_room as R, mvp1_run as M
        from src.voxel.mindlink import VoxelBackend
        r = R.settle(R.build(seed=SEED, n_bodies=3))
        be = VoxelBackend(r["w"])
        SA.use_family_cast()
        blobs = M.load_blobs(SEED)
        out = {}
        for i, p in enumerate(r["persons"]):
            name = "ABC"[i]
            out[name] = (SA.Learner(name, blobs[i][1], SEED, blobs[i][0]), SA.Learner(name + "f", "peasant", SEED), menu(*be.bind(str(p["pid"]))))
        _REAL["m"] = out
    return _REAL["m"]


def _p(a, m, **body):
    _T, p, _ = a.probs(Seen(m, SelfState("x"), {"hunger": 0.0, "thirst": 0.0, "rest": 0.0, "safety": 0.0, **body}))
    return p


def _idx(m, *texts):
    return [i for i, o in enumerate(m.options) if o.text in texts][0]


@pytest.mark.skipif(not os.path.exists(CH % "Jon"), reason="no carried blob")
@pytest.mark.parametrize("who", "ABC")
def test_the_real_room_gate_a_thirsty_or_hungry_body_walks_to_the_water_and_the_bread(who):
    car, fre, m = real()[who]
    wait, jug = _idx(m, "wait"), _idx(m, "walk to the water jug")
    bread = _idx(m, "walk to the bread", "eat the bread")           # C lies within reach of the bread: its option is the mouthful
    J = {o.text: dict(o.features)["effort_J"] for o in m.options}
    assert 60.0 < J["walk to the water jug"] < 400.0                # the real walks of the room, the ones the linear form priced out of reach
    s = _p(car, m)
    assert s[wait] > 0.97, s                                       # a sated body waits most of its picks
    t = _p(car, m, thirst=0.8)
    # w22 dest: with the destination's own term the learner tells the jug from the bread (before, p(bread) at thirst was 0.12-0.18 only because it could not), so the
    # floor of the store it does NOT need is gone: it takes less than the jug (and C's helping, in reach, less than before); the needed store is gated at 0.25 below
    assert t[jug] > 0.25 and t[bread] < t[jug] and t[wait] < 0.30, t   # observed (w23 form) jug 0.71-0.96, wait 0.04-0.28
    fs = _p(fre, m)
    assert fs[wait] > 0.97                                          # (hunger and the fresh walk: the stated limits, strict xfails below)


def test_the_real_room_menu_prices_every_walk_in_the_range_the_form_was_set_on():
    ms = real()
    walks = [dict(o.features)["effort_J"] for a, b, m in ms.values() for o in m.options if o.verb == "walk_to"]
    assert len(walks) >= 5 and 60.0 < min(walks) and max(walks) < 400.0


# ------------------------------------------------------------------ w22 fix, item 1: the jug and the bread are told apart by WHAT THEY HOLD, as the inn tells its rooms apart
def test_a_walk_to_a_place_reads_as_the_inns_walk_to_a_room_and_what_it_holds_is_its_goal():
    SA.use_family_cast()
    place = Ref("place", "s0", "anything at all")
    o = Option("walk_to", {"place": place}, "walk to it", "g", 3, features=(("effort_J", 100.0), ("goal_drink", 1.0)))
    r, dropped = SA.lab_option(o)
    assert r["verb"] == "walk to" and r["target"] == "room" and r["f"] == {"goal_drink": 1.0} and dropped == (), (r, dropped)
    from lab.mindL import reader
    Z = reader.encode([r, SA.lab_option(Option("walk_to", {"place": place}, "walk to it", "g", 3, features=(("effort_J", 100.0), ("goal_food", 1.0))))[0]], np.zeros(len(reader.DRIVES)))
    assert Z.t[0] == Z.t[1] == reader.TI["room"]
    assert Z.Z[0, reader.KI["goal_drink"]] == 1.0 and Z.Z[0, reader.KI["goal_food"]] == 0.0
    assert Z.Z[1, reader.KI["goal_food"]] == 1.0 and Z.Z[1, reader.KI["goal_drink"]] == 0.0


def test_the_real_rooms_stores_carry_their_goal_by_what_they_hold_never_by_name():
    from src.voxel.mindlink import VoxelBackend
    from lab.mindL import mvp1_room as R
    ms = real()
    rows = [(o.text, dict(o.features)) for a, b, m in ms.values() for o in m.options if o.verb == "walk_to" and "door" not in o.text]
    assert rows and all(("goal_drink" in f) != ("goal_food" in f) for _t, f in rows)               # exactly one goal
    assert all(("goal_drink" in f) == ("jug" in t) and ("goal_food" in f) == ("bread" in t) for t, f in rows), rows
    r = room()
    w = r["w"]
    names = {s["sid"]: s["name"] for s in w.stores.values()}
    try:
        for s in w.stores.values():
            s["name"] = "thing %d" % s["sid"]                                                     # the name no longer says what is in it
        be = VoxelBackend(w)
        got = {(s["kind"]) for p in r["persons"] for o in be.bind(str(p["pid"])) if o.verb == "walk_to" and "thing" in o.text
               for s in w.stores.values() if s["name"] in o.text and (("goal_drink" in dict(o.features)) == (s["kind"] == "water")) and (("goal_food" in dict(o.features)) == (s["kind"] == "food"))}
        assert got == {"water", "food"}, got
    finally:
        for s in w.stores.values():
            s["name"] = names[s["sid"]]


@pytest.mark.skipif(not os.path.exists(CH % "Jon"), reason="no carried blob")
def test_the_carried_learners_now_score_the_jug_and_the_bread_differently():
    """Before, both rows were the same (a walk to a thing, target none): equal scores whatever the need. Now the two walks reach the learner as two rows (the same
    target column, a different goal column) and each carried body scores them differently. WHAT the blobs learned about those columns is small and is NOT
    asserted to favour the jug by thirst or the bread by hunger: in the inn's childhoods the walk-to rows' weights on goal_drink / goal_food are 0.001-0.04 (M and W),
    so the gap is about +0.008 in the jug's favour whatever the need (w22/fix/report.md has the table). That is a finding about the blobs, not about the encoding."""
    from lab.mindL import reader
    ms = real()
    vi, gd, gf = reader.VI["walk to"], reader.KI["goal_drink"], reader.KI["goal_food"]
    for who in "ABC":
        car, _fre, m = ms[who]
        jug, bread = _idx(m, "walk to the water jug"), _idx(m, "walk to the bread", "eat the bread")
        if m.options[bread].verb == "walk_to":
            assert car.mind.ac.W[vi, gd] > car.mind.ac.W[vi, gf]           # the learned actor reads the goal columns of a walk
        for body in ({}, {"thirst": 0.8}, {"hunger": 0.8}):
            T, _p_, _n = car.terms(Seen(m, SelfState("x"), {"hunger": 0.0, "thirst": 0.0, "rest": 0.0, "safety": 0.0, **body}))
            s = T["actor"] + T["world"] + T["dest"]      # the learner's whole score of the walk (w22 dest: the destination's relief is in it)
            assert abs(float(s[jug] - s[bread])) > 1e-4, (who, body)       # two walks, two scores (they were bit-identical)


# ------------------------------------------------------------------ w22 dest (reply 22 Q1 (b)): B3U's own destination term, restored in the seam
def _walk(goal=None, name="s7", J=187.0):
    f = (("effort_J", J),) + ((goal, 1.0),) if goal else (("effort_J", J),)
    return Option("walk_to", {"place": Ref("place", name, "anywhere")}, "walk to " + name, "g", 3, features=f)


def _believer():
    """A fresh learner that believes a mouthful of drink empties thirst and a helping empties hunger (what experience gives it)."""
    from lab.mindL import reader
    a = SA.Learner("fresh", seed=1)
    a.mind.wm.M[reader.VI["drink"], a.D.DRIVES.index("thirst"), 0] = -1.0
    a.mind.wm.M[reader.VI["eat"], a.D.DRIVES.index("energy"), 0] = -1.0
    return a


def test_the_serving_verbs_come_from_the_catalogs_serves_never_from_a_name():
    SA.use_family_cast()
    assert SA.serving_verbs("thirst") == ("drink",) and SA.serving_verbs("hunger") == ("eat",)
    assert SA.serving_verbs("safety") and SA.serving_verbs("nothing") == ()


def test_a_walk_that_advertises_a_goal_gets_the_marginal_relief_of_the_learners_own_model():
    a = _believer()
    m = menu(_walk("goal_drink"), _walk("goal_food", "s8"), _walk(None, "door"), opt("wait", "wait"))
    T, p, need = a.probs(Seen(m, SelfState("x"), {"hunger": 0.0, "thirst": 0.8, "rest": 0.0, "safety": 0.0}))
    want = a.mind.cfg["b_dest"] * a.mind.gamma_walk * a.relief_at({"goal_drink": 1.0}, need)
    assert want > 0.05 and abs(T["dest"][0] - want) < 1e-12              # relief_here is 0 (the options here are a wait): the whole of gamma**3 x relief
    assert T["dest"][1] == 0.0 or T["dest"][1] < T["dest"][0]            # the helping is worth less to a thirsty body
    assert T["dest"][2] == 0.0 and T["dest"][3] == 0.0                   # a door advertises nothing; a wait does not move me
    assert T["dest"][0] > 0 and p[0] > p[2]                              # and the walk to the water is the likelier of the two walks


def test_relief_here_is_deducted_f1_marginal_credit():
    a = _believer()
    body = {"hunger": 0.0, "thirst": 0.8, "rest": 0.0, "safety": 0.0}
    far = menu(_walk("goal_drink"), opt("wait", "wait"))
    near = menu(_walk("goal_drink"), opt("drink", "drink", STORE, 33.0), opt("wait", "wait"))   # the water is already in reach
    d_far = a.terms(Seen(far, SelfState("x"), body))[0]["dest"][0]
    d_near = a.terms(Seen(near, SelfState("x"), body))[0]["dest"][0]
    assert d_far > 0 and d_near < d_far and d_near >= 0.0, (d_far, d_near)       # what the walk adds beyond what is on offer here


def test_a_fresh_learner_has_no_destination_relief_and_nothing_is_faked_for_it():
    a = SA.Learner("fresh", seed=1)
    T, _p, _n = a.terms(Seen(menu(_walk("goal_drink"), opt("wait", "wait")), SelfState("x"), {"hunger": 0.0, "thirst": 0.8, "rest": 0.0, "safety": 0.0}))
    assert (T["dest"] == 0.0).all()


def test_the_destination_term_fills_the_menus_last_column_as_mind_make_menu_does():
    a = _believer()
    a.terms(Seen(menu(_walk("goal_drink"), opt("wait", "wait")), SelfState("x"), {"hunger": 0.0, "thirst": 0.8, "rest": 0.0, "safety": 0.0}))
    rows, mn, pos, need = a._enc[0], a._enc[1], a._enc[2], None
    assert mn.Z[0, -1] > 0.0 and mn.Z[1, -1] == 0.0


# the GATE of reply 22, on the REAL room menus with the carried seed-10 blobs and a fresh learner. Floors as the reviewer set them; those the form cannot meet are strict xfails
# with the measured numbers (w22/dest/report.md), so they turn red the day they are met.
def _gate(who, **body):
    car, fre, m = real()[who]
    br = [i for i, o in enumerate(m.options) if o.verb in ("strike", "kick_in", "shout_fire")]
    return _p(car, m, **body), br, m


BRAWL = ("strike", "kick_in", "shout_fire")
NOBLOB = pytest.mark.skipif(not os.path.exists(CH % "Jon"), reason="no carried blob")


@NOBLOB
@pytest.mark.parametrize("who", "ABC")
def test_gate_sated_waits_and_a_thirsty_body_walks_to_the_jug(who):
    p0, _br, m = _gate(who)
    assert p0[_idx(m, "wait")] > 0.97                                # observed 0.995-0.998
    p, _br, m = _gate(who, thirst=0.8)
    assert p[_idx(m, "walk to the water jug")] >= 0.25, p            # observed 0.714-0.960 (w23 form: per-option relief easing, K_r 100)


@NOBLOB
@pytest.mark.parametrize("body", ["thirst", "hunger"])
@pytest.mark.parametrize("who", "ABC")
def test_gate_a_needy_body_does_not_brawl(who, body):
    p, br, _m = _gate(who, **{body: 0.8})
    assert p[br].sum() < 0.05, p[br]                                  # observed at most 0.004 (strike + kick_in + shout_fire)


@NOBLOB
@pytest.mark.parametrize("who", ["A", "B", "C"])
def test_gate_a_hungry_body_eats_or_waits_but_does_not_brawl_and_C_eats(who):
    p, br, m = _gate(who, hunger=0.8)
    bread = _idx(m, "walk to the bread", "eat the bread")
    if who == "C":
        assert p[bread] >= 0.25, p                                    # C is within reach: 0.842
    assert p[br].sum() < 0.05


@NOBLOB
@pytest.mark.xfail(strict=True, reason="STATED LIMIT 1 (packet 14, reply 23): A's carried weights give food almost no relief value, so p(walk to the bread) at hunger 0.8 is 0.002 "
                                       "against 0.25 (B 0.034); A eats slowly. Turns green only if the one-step mind learns food relief")
def test_gate_limit_A_hungry_walk_to_the_bread():
    p, _br, m = _gate("A", hunger=0.8)
    assert p[_idx(m, "walk to the bread", "eat the bread")] >= 0.25, p


@NOBLOB
@pytest.mark.xfail(strict=True, reason="STATED LIMIT 2 (packet 14, reply 23): a fresh learner has no relief signal (its world model is empty), so p(walk to the jug) at thirst 0.8 is "
                                       "0.000 (A, B, C) against the old floor 0.05: fresh learners do not explore walks; carried-versus-fresh is a reading, not a gate")
def test_gate_limit_fresh_walk_to_the_jug():
    for who in "ABC":
        car, fre, m = real()[who]
        assert _p(fre, m, thirst=0.8)[_idx(m, "walk to the water jug")] > 0.05


PROBE_MENUS = os.path.expanduser("~/.cache/mark1-build/w22/fix/menus_opt.pkl")


@NOBLOB
@pytest.mark.skipif(not os.path.exists(PROBE_MENUS), reason="the probe's pickled menus are not here")
def test_the_committed_table_reproduces_the_probes_K_r_100_row_within_001():
    """On the PROBE'S OWN pickled menus (w22/fix/menus_opt.pkl: the walks of 187/272, 66/33, ... J the probe was set on; the live room's menus have since moved, e.g. A's
    jug 64 J, so the live gate is the tests above). w22/probe14/p.py, K_r 100, K_e 0 (w23/form/probe_row.out): jug, wait, brawl at thirst 0.8; bread, wait, brawl at hunger 0.8; sated wait; fresh jug, each for A B C."""
    want = {"jug": (0.834, 0.714, 0.960), "th_wait": (0.163, 0.283, 0.039), "th_brawl": (0.000, 0.001, 0.000),
            "food": (0.002, 0.034, 0.842), "hu_wait": (0.994, 0.965, 0.156), "hu_brawl": (0.004, 0.002, 0.001),
            "sated": (0.998, 0.998, 0.995), "fresh_jug": (0.000, 0.000, 0.000)}
    got = {k: [] for k in want}
    from lab.mindL import mvp1_run as M
    opts = pickle.load(open(PROBE_MENUS, "rb"))
    SA.use_family_cast()
    blobs = M.load_blobs(SEED)
    for i, who in enumerate("ABC"):
        car, fre, m = SA.Learner(who, blobs[i][1], SEED, blobs[i][0]), SA.Learner(who + "f", "peasant", SEED), menu(*opts[who])
        br = [i for i, o in enumerate(m.options) if o.verb in BRAWL]
        w = _idx(m, "wait")
        t, h = _p(car, m, thirst=0.8), _p(car, m, hunger=0.8)
        got["jug"].append(t[_idx(m, "walk to the water jug")]); got["th_wait"].append(t[w]); got["th_brawl"].append(t[br].sum())
        got["food"].append(h[_idx(m, "walk to the bread", "eat the bread")]); got["hu_wait"].append(h[w]); got["hu_brawl"].append(h[br].sum())
        got["sated"].append(_p(car, m)[w]); got["fresh_jug"].append(_p(fre, m, thirst=0.8)[_idx(m, "walk to the water jug")])
    for k in want:
        assert np.allclose(got[k], want[k], atol=0.01), (k, got[k], want[k])
