"""Tests of the mindL6 stage B3 fixes (mind options f1-f5, the recorder of b3.py) and that with every new option off the B2 full arm is unchanged. Plain asserts.

    lab/.venv/bin/python -m lab.mindL.test_b3            (the last test re-runs seed 11 for 10 nights, about 15 s)
"""
from __future__ import annotations

import json
import os
import pickle
import types

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

from lab.mindL import reader
from lab.mindL.b3 import Rec
from lab.mindL.drives2 import IT
from lab.mindL.mind import DEFAULT, FIXES, Mind, softmax
from lab.world2.world import ALL6, CAST, SIGNS_FLAGS, World

EFX = {**FIXES, "b_trust": 0.0, "effects": True, "fx_fix": True}
FLAGS = tuple(ALL6) + tuple(SIGNS_FLAGS) + ("drives2",)
C0 = 1 + reader.NK
VD = reader.VI["drink"]


def mind(name="Oren", seed=1, **kw):
    reader.use_cast(CAST)
    m = Mind(name, "merchant", seed, drives2="SCFD", **EFX, **kw)
    m.wm.M[VD][IT, C0 + IT] = -0.8                       # my model: a drink takes thirst down in proportion to the thirst
    return m


def scene(m):
    w = World(seed=3, flags=FLAGS, turns=300)
    p = w.people[m.name]
    need = np.zeros(8)
    need[IT] = 0.9
    return w, p, need


def drink_here(need):
    return {"verb": "drink", "target": None, "obj": "barrel", "f": {"need": float(need[IT])}}


def walk(room):
    return {"verb": "walk to", "target": room, "obj": None, "f": {}}


def remember_drink(m, room, own=0.9, col=IT):
    z = np.zeros(m.zdim)
    z[0] = 1.0
    z[reader.KI["need"]] = own
    m._aff = {room: {("drink", "barrel"): (VD, z, own, col)}}


# ------------------------------------------------------------------------------------------ defaults
def test_every_new_option_is_off_by_default():
    for k in ("f1", "f2", "f3", "f4", "f5"):
        assert DEFAULT[k] is False
    m = mind()
    assert m.tau == DEFAULT["tau"] == 0.01


# ------------------------------------------------------------------------------------------ F1 marginal destination credit
def _dest(m):
    w, p, need = scene(m)
    p.room = "the cellar"
    remember_drink(m, "the kitchen")
    opts = [drink_here(need), walk("the kitchen")]
    menu = m.make_menu(w, p, opts, need)
    return m.terms(w, p, opts, menu, need)["dest"][1], m


def test_f1_the_destination_pays_only_what_it_adds_to_what_is_here():
    off, _ = _dest(mind())
    on, m = _dest(mind(f1=True))
    assert off > 0.1, off                              # the old rule: the kitchen's drink is credited though the same drink is here (Gran's loop)
    assert on == 0.0, on                               # F1: the same relief here cancels it
    assert m._rh > 0.1


def test_f1_a_destination_with_more_relief_than_here_still_pays_the_difference():
    m = mind(f1=True)
    w, p, need = scene(m)
    p.room = "the cellar"
    remember_drink(m, "the kitchen", own=0.9)
    m.wm.M[reader.VI["eat"]][IT, C0 + IT] = -0.2       # here only a weak relief (a meal that eases thirst a little); over there the drink
    weak_here = {"verb": "eat", "target": None, "obj": "bread", "f": {"need": 0.0}}
    opts = [weak_here, walk("the kitchen")]
    menu = m.make_menu(w, p, opts, need)
    T = m.terms(w, p, opts, menu, need)["dest"][1]
    off = mind()
    off.wm.M[reader.VI["eat"]][:] = m.wm.M[reader.VI["eat"]]
    remember_drink(off, "the kitchen", own=0.9)
    menu0 = off.make_menu(w, p, opts, need)
    T0 = off.terms(w, p, opts, menu0, need)["dest"][1]
    assert 0.0 < T < T0 and abs((T0 - T) - m._rh) < 1e-9, (T, T0, m._rh)


def test_f1_with_nothing_here_the_credit_is_the_old_one():
    m, o = mind(f1=True), mind()
    for x in (m, o):
        w, p, need = scene(x)
        p.room = "the cellar"
        remember_drink(x, "the kitchen")
    opts = [walk("the kitchen")]
    a = m.terms(w, p, opts, m.make_menu(w, p, opts, need), need)["dest"]
    b = o.terms(w, p, opts, o.make_menu(w, p, opts, need), need)["dest"]
    assert np.allclose(a, b) and a[0] > 0.1


# ------------------------------------------------------------------------------------------ F2 no memory inflation
def test_f2_a_memory_of_a_small_need_is_not_inflated_beyond_its_live_value():
    need = np.zeros(8)
    need[IT] = 0.9
    got = {}
    for tag, kw in (("off", {}), ("f2", dict(f2=True, b3_bugs=True)), ("live", dict(f2=True, b3_bugs=True))):
        m = mind(**kw)
        m.wm.M[VD][IT, :] = 0.0
        m.wm.M[VD][IT, reader.KI["need"]] = -1.0       # a drink's relief is read off its own need number
        remember_drink(m, "the kitchen", own=0.9 if tag == "live" else 0.2)
        got[tag] = m.relief_at("the kitchen", "merchant", need, raw=need)
    assert got["off"] > got["f2"] > 0.0, got            # remembered at need 0.2, now 0.9: the old rescale up to 4 times, F2 at most the number itself
    m = mind(f2=True, b3_bugs=True)
    m.wm.M[VD][IT, :] = 0.0
    m.wm.M[VD][IT, reader.KI["need"]] = -1.0
    remember_drink(m, "the kitchen", own=0.2)
    inflated = mind()
    inflated.wm.M[VD][IT, :] = 0.0
    inflated.wm.M[VD][IT, reader.KI["need"]] = -1.0
    remember_drink(inflated, "the kitchen", own=0.2)
    assert m.relief_at("the kitchen", "merchant", need, raw=need) < inflated.relief_at("the kitchen", "merchant", need, raw=need)
    # a need that fell since: the rescale still shrinks it (clip below stays at 0)
    low = np.zeros(8)
    low[IT] = 0.3
    assert m.relief_at("the kitchen", "merchant", low, raw=low) <= got["live"]


# ------------------------------------------------------------------------------------------ F3 confidence on remembered options
def test_f3_negative_evidence_zeroes_a_memory_and_it_decays_toward_the_prior():
    m = mind(f3=True, b3_bugs=True)
    w, p, need = scene(m)
    p.room = "the kitchen"
    here = [drink_here(need), walk("the cellar")]
    m.make_menu(w, p, here, need)                                   # seen on offer: confidence 1
    assert m._confidence("the kitchen", ("drink", "barrel"), m._now(w)) == 1.0
    m.make_menu(w, p, [walk("the cellar")], need)                  # in the room, not on offer: 0
    k = ("drink", "barrel")
    assert m._confidence("the kitchen", k, m._now(w)) == 0.0
    assert m.relief_at("the kitchen", "merchant", need, raw=need) == 0.0
    c1 = m._confidence("the kitchen", k, m._now(w) + 2.0)           # two nights on (the half-life): half-way to the prior p0 = 0.05, from 0
    assert abs(c1 - 0.025) < 1e-12, c1
    m._nights += 2
    m._now_t = m._now(w)                                             # (make_menu sets the clock in a live choice)
    r2 = m.relief_at("the kitchen", "merchant", need, raw=need)
    assert 0.0 < r2 < 0.05 * 1.0, r2                                 # a little hope returns (weight 0.025)
    assert m._confidence("the kitchen", k, m._now(w) + 200.0) > 0.0499
    # confirmed memories decay too, toward p0, not to 0: after 2 nights 0.05 + 0.95 / 2
    m._conf["the kitchen"][k] = (1.0, m._now(w))
    assert abs(m._confidence("the kitchen", k, m._now(w) + 2.0) - 0.525) < 1e-12


def test_f3_a_room_i_am_not_in_gives_no_negative_evidence():
    m = mind(f3=True)
    w, p, need = scene(m)
    remember_drink(m, "the kitchen")
    p.room = "the cellar"
    m.make_menu(w, p, [walk("the kitchen")], need)
    assert m._confidence("the kitchen", ("drink", "barrel"), m._now(w)) == 1.0
    full = m.relief_at("the kitchen", "merchant", need, raw=need)
    assert full > 0.1
    m._conf["the kitchen"] = {("drink", "barrel"): (0.5, m._now(w))}
    assert abs(m.relief_at("the kitchen", "merchant", need, raw=need) - 0.5 * full) < 1e-9


# ------------------------------------------------------------------------------------------ F4 tau a per-person dial
def test_f4_tau_is_a_per_person_dial_in_the_range_seeded_by_seed_and_name():  # the dial itself (B3 form: pick uses it unscaled under b3_bugs)
    taus = {n: mind(name=n, f4=True).tau for n in ("Jon", "Mara", "Pip", "Gran", "Tom", "Sir Ada", "Oren")}
    assert all(0.08 <= t <= 0.12 for t in taus.values()), taus
    assert len(set(taus.values())) == 7                              # a dial: persons differ
    assert mind(name="Jon", f4=True).tau == taus["Jon"]              # and a person keeps its own
    assert mind(name="Jon", seed=2, f4=True).tau != taus["Jon"]
    m = mind(f4=True, b3_bugs=True)
    w, p, need = scene(m)
    opts = [drink_here(need), walk("the kitchen")]
    menu = m.make_menu(w, p, opts, need)
    a, pi = m.pick(w, p, opts, menu, need, None)
    assert np.allclose(pi, softmax(sum(m.last["terms"].values()) / m.tau))


# ------------------------------------------------------------------------------------------ B3R: the three corrections
def _drink_model(m):
    m.wm.M[VD][IT, :] = 0.0
    m.wm.M[VD][IT, reader.KI["need"]] = -1.0           # a drink's relief is read off its own need number


def test_b3r_f2_a_food_remembered_when_mildly_hungry_is_valued_at_the_need_now():
    now = np.zeros(8)
    now[IT] = 0.9
    got = {}
    for tag, kw in (("b3", dict(f2=True, b3_bugs=True)), ("fix", dict(f2=True)), ("live", dict(f2=True))):
        m = mind(**kw)
        _drink_model(m)
        remember_drink(m, "the kitchen", own=0.9 if tag == "live" else 0.2)    # remembered at need 0.2 (mildly), now 0.9
        got[tag] = m.relief_at("the kitchen", "merchant", now, raw=now)
    assert got["fix"] > got["b3"] > 0.0, got            # the clip at 1 undervalued it (0.2 x min(4.5, 1) = 0.2); the fix reads it at 0.9
    assert abs(got["fix"] - got["live"]) < 1e-12, got   # exactly the live-need value: Z = raw[col], whatever the need was then
    low = np.zeros(8)
    low[IT] = 0.3
    m = mind(f2=True)
    _drink_model(m)
    remember_drink(m, "the kitchen", own=0.9)
    assert m.relief_at("the kitchen", "merchant", low, raw=low) < got["live"]  # a need that fell: valued lower, no cap above or below
    m2 = mind(f2=True)
    _drink_model(m2)
    remember_drink(m2, "the kitchen", own=0.2, col=None)       # no column: left as stored (0.2), not read at the need now
    assert abs(m2.relief_at("the kitchen", "merchant", now, raw=now) - got["b3"]) < 1e-9


def test_b3r_f3_absent_for_satiety_or_a_cook_out_keeps_confidence_a_missing_fixture_zeroes_it():
    k_eat, k_well = ("eat", "the pot of stew"), ("drink", "the well")
    eat = {"verb": "eat", "target": None, "obj": "the pot of stew", "f": {"need": 0.9}}
    well = {"verb": "drink", "target": None, "obj": "the well", "f": {"need": 0.9}}
    m = mind(f3=True)
    w, p, need = scene(m)
    w.things["the pot of stew"] = {"at": "Marta", "props": {"food"}, "value": 0, "owner": "Marta", "hidden": False}
    assert w.things["the well"]["props"] >= {"fixed"} and w.things["the well"]["at"] == "the yard"
    p.room = "the yard"
    m.make_menu(w, p, [eat, well, walk("the cellar")], need)          # both seen on offer: confidence 1
    now = m._now(w)
    assert m._confidence("the yard", k_eat, now) == 1.0 and m._confidence("the yard", k_well, now) == 1.0
    m.make_menu(w, p, [walk("the cellar")], need)                      # neither on offer now; the well is still in the yard, the pot is with a person
    now = m._now(w)
    assert m._confidence("the yard", k_eat, now) == 1.0               # satiety gate / cook stepped out: no negative evidence
    assert m._confidence("the yard", k_well, now) == 1.0              # its fixture is still here: keeps it too
    w.things["the well"]["at"] = "the cellar"                          # the fixture is gone from the room
    m.make_menu(w, p, [walk("the cellar")], need)
    assert m._confidence("the yard", k_well, m._now(w)) == 0.0         # a missing fixture zeroes it
    assert m._confidence("the yard", k_eat, m._now(w)) == 1.0
    # b3 behaviour (replay only): absent for ANY reason zeroes
    b = mind(f3=True, b3_bugs=True)
    w2, p2, need2 = scene(b)
    w2.things["the pot of stew"] = {"at": "Marta", "props": {"food"}, "value": 0, "owner": "Marta", "hidden": False}
    p2.room = "the yard"
    b.make_menu(w2, p2, [eat, well, walk("the cellar")], need2)
    b.make_menu(w2, p2, [walk("the cellar")], need2)
    assert b._confidence("the yard", k_eat, b._now(w2)) == 0.0


def test_b3r_f4_tau_eff_falls_as_the_drive_rises_and_is_the_dial_at_zero():
    m = mind(f4=True)
    w, p, need = scene(m)
    opts = [drink_here(need), walk("the kitchen")]
    seen = []
    for lvl in (0.0, 0.5, 0.7, 0.9):
        nd = np.zeros(8)
        nd[IT] = lvl
        D = float(m.D.D(p.kind, nd))
        menu = m.make_menu(w, p, opts, nd)
        m.pick(w, p, opts, menu, nd, None)
        assert abs(m.tau_eff - m.tau / (1.0 + 3.0 * D)) < 1e-12, (lvl, D, m.tau_eff)
        seen.append((D, m.tau_eff))
    assert seen[0][0] == 0.0 and seen[0][1] == m.tau and all(a[1] > b[1] for a, b in zip(seen, seen[1:])), seen
    off = mind(f4=True, b3_bugs=True)
    nd = np.zeros(8)
    nd[IT] = 0.9
    off.pick(w, p, opts, off.make_menu(w, p, opts, nd), nd, None)
    assert off.tau_eff == off.tau


# ------------------------------------------------------------------------------------------ F5 habituation
def test_f5_choosing_an_act_habituates_its_hedonic_terms_and_it_recovers():
    m = mind(f5=True)
    w, p, need = scene(m)
    opts = [{"verb": "praise", "target": "Tom", "obj": None, "f": {}}, drink_here(need)]
    menu = m.make_menu(w, p, opts, need)
    m.val.v[reader.cue(opts[0])] = 1.0
    T0 = m.terms(w, p, opts, menu, need)
    assert T0["valence"][0] == 0.5
    m.step = types.SimpleNamespace()
    m.after_pick(w, p, opts, menu, 0)                                # the praise is chosen
    key = reader.key(opts[0])
    assert abs(m._hab[key][0] - 0.8) < 1e-12
    T1 = m.terms(w, p, opts, menu, need)
    assert abs(T1["valence"][0] - 0.5 * 0.8) < 1e-12                 # its valence is cut by h
    assert T1["world"][0] == T0["world"][0] and abs(T1["habit"][0] - 0.05 * m.habit.strength(p.room, key)) < 1e-12     # the world term and habit are not scaled
    assert T1["valence"][1] == T0["valence"][1]                      # another act is not
    m.after_pick(w, p, opts, menu, 0)
    assert abs(m._hab[key][0] - 0.64) < 1e-12                        # again: 0.8 x 0.8
    m._nights += 1                                                   # a night on: 1 - (1 - 0.64) / e
    h = 1.0 - 0.36 * np.exp(-1.0)
    assert abs(m._h(key, m._now(w)) - h) < 1e-12 and 0.64 < h < 1.0
    m._nights += 40
    assert m._h(key, m._now(w)) > 0.999999                          # recovered
    off = mind()
    off.step = types.SimpleNamespace()
    off.after_pick(w, p, opts, off.make_menu(w, p, opts, need), 0)
    assert off._hab == {}                                            # off: nothing kept


# ------------------------------------------------------------------------------------------ the recorder
def test_recorder_counts_a_reversal_only_when_relief_was_on_offer_in_the_room_left():
    m = mind()
    w, p, need = scene(m)
    rec = Rec(1)
    m.step = types.SimpleNamespace(need=m.D.needs(w, p))
    p.thirst = 0.9
    m.step.need = m.D.needs(w, p)
    p.room = "the cellar"
    menu = m.make_menu(w, p, [walk("the kitchen")], m.step.need)
    rec._walk(m, w, p, [walk("the kitchen")], menu, 0)               # A -> B
    p.room = "the kitchen"
    on = [{"verb": "drink", "target": None, "obj": "barrel", "f": {"need": 0.9}}, walk("the cellar")]
    rec._walk(m, w, p, on, m.make_menu(w, p, on, m.step.need), 1)    # B -> A with a drink on offer in B
    assert rec.L[w.night]["Oren"] == [2, 1, 1], rec.L
    p.room = "the cellar"
    rec._walk(m, w, p, [walk("the kitchen")], menu, 0)               # A -> B (last was B -> A: not a reversal of... A -> B reverses B -> A)
    assert rec.L[w.night]["Oren"][0] == 3 and rec.L[w.night]["Oren"][1] == 2 and rec.L[w.night]["Oren"][2] == 1   # a reversal, but nothing relieving on offer in A
    rec2 = Rec(1)
    p.room = "the cellar"
    rec2._walk(m, w, p, [walk("the kitchen")], menu, 0)
    p.room = "the kitchen"
    nothing = [{"verb": "sleep", "target": None, "obj": None, "f": {"need": 0.0}}, walk("the cellar")]
    rec2._walk(m, w, p, nothing, m.make_menu(w, p, nothing, m.step.need), 1)
    assert rec2.L[w.night]["Oren"] == [2, 1, 0]


def test_recorder_counts_serves_to_a_person_who_is_down_and_the_turns_laid_up():
    rec = Rec(1)
    rec._down = {0: frozenset(), 5: frozenset({"Pip"}), 200: frozenset()}
    w = types.SimpleNamespace(log=[
        dict(done=True, action="serve", target="Pip", actor="Jon", t=7),      # Pip is down: counts
        dict(done=True, action="serve", target="Pip", actor="Pip", t=7),      # a self serve: not
        dict(done=True, action="serve", target="Tom", actor="Jon", t=7),      # Tom is up: not
        dict(done=True, action="serve", target="Pip", actor="Jon", t=250),    # Pip is up again: not
        dict(done=False, action="serve", target="Pip", actor="Jon", t=8),     # not done: not
        dict(done=True, action="tend", target="Pip", actor="Jon", t=8)])      # another act: not
    rec._scan(w, 0)
    assert rec.served[0] == {"Pip": 1}
    assert rec.laid[0] == {"Pip": 195}                                        # turns 5..199



# ------------------------------------------------------------------------------------------ B3S: f3_keep and f3_neg
def test_b3s_options_are_off_by_default():
    assert DEFAULT["f3_keep"] is False and DEFAULT["f3_neg"] is False


def test_b3s_f3_keep_an_uncontradicted_fixture_entry_keeps_confidence_one_over_many_nights_a_contradicted_one_decays():
    well = {"verb": "drink", "target": None, "obj": "the well", "f": {"need": 0.9}}
    eat = {"verb": "eat", "target": None, "obj": "the pot of stew", "f": {"need": 0.9}}
    k_well, k_eat = ("drink", "the well"), ("eat", "the pot of stew")
    for keep in (False, True):
        m = mind(f3=True, f3_keep=keep)
        w, p, need = scene(m)
        w.things["the pot of stew"] = {"at": "the yard", "props": {"food"}, "value": 0, "owner": None, "hidden": False}
        p.room = "the yard"
        m.make_menu(w, p, [well, eat, walk("the cellar")], need)
        now = m._now(w)
        for nights in (2.0, 10.0, 50.0):
            cw, ce = m._confidence("the yard", k_well, now + nights), m._confidence("the yard", k_eat, now + nights)
            if keep:
                assert cw == 1.0, cw                                 # fixture-backed, never contradicted: no decay
            else:
                assert cw < 0.6 and abs(cw - (0.05 + 0.95 * 0.5 ** (nights / 2.0))) < 1e-12
            assert ce < 0.6                                          # a loose object names no fixture: decays as before
    m = mind(f3=True, f3_keep=True)
    w, p, need = scene(m)
    p.room = "the yard"
    m.make_menu(w, p, [well, walk("the cellar")], need)
    w.things["the well"]["at"] = "the cellar"                         # the fixture is gone: contradicted
    m.make_menu(w, p, [walk("the cellar")], need)
    now = m._now(w)
    assert m._confidence("the yard", k_well, now) == 0.0
    assert abs(m._confidence("the yard", k_well, now + 2.0) - 0.025) < 1e-12      # decays from 0 toward p0
    w.things["the well"]["at"] = "the yard"                            # seen on offer again: reset to 1 and uncontradicted
    m.make_menu(w, p, [well, walk("the cellar")], need)
    assert m._confidence("the yard", k_well, m._now(w) + 30.0) == 1.0


def test_b3s_f3_neg_a_buy_whose_cook_left_gets_negative_evidence_an_eat_suppressed_only_by_satiety_does_not():
    buy = {"verb": "offer", "target": "Marta", "obj": "the pot of stew", "f": {"need": 0.9}}
    eat = {"verb": "eat", "target": None, "obj": "the pot of stew", "f": {"need": 0.9}}
    k_buy, k_eat = ("offer", "Marta"), ("eat", "the pot of stew")
    from lab.mindL.reader import key
    k_buy, k_eat = key(buy), key(eat)
    m = mind(f3=True, f3_neg=True)
    w, p, need = scene(m)
    w.things["the pot of stew"] = {"at": "Marta", "props": {"food"}, "value": 0, "owner": "Marta", "hidden": False}
    w.people["Marta"].room = "the yard"
    p.room = "the yard"
    m.make_menu(w, p, [buy, eat, walk("the cellar")], need)
    assert len(m._aff["the yard"][k_buy]) == 7
    m.make_menu(w, p, [walk("the cellar")], need)                      # both off the offer, cook still here (satiety gate): kept
    assert m._confidence("the yard", k_buy, m._now(w)) == 1.0 and m._confidence("the yard", k_eat, m._now(w)) == 1.0
    w.people["Marta"].room = "the cellar"                              # the cook has left the room
    m.make_menu(w, p, [walk("the cellar")], need)
    assert m._confidence("the yard", k_buy, m._now(w)) == 0.0          # the buy's target person is absent
    assert m._confidence("the yard", k_eat, m._now(w)) == 0.0          # the pot goes with the cook
    # with f3_neg off the same scene gives neither (B3R behaviour: no fixture named)
    b = mind(f3=True)
    w2, p2, need2 = scene(b)
    w2.things["the pot of stew"] = {"at": "Marta", "props": {"food"}, "value": 0, "owner": "Marta", "hidden": False}
    w2.people["Marta"].room = "the yard"
    p2.room = "the yard"
    b.make_menu(w2, p2, [buy, eat, walk("the cellar")], need2)
    w2.people["Marta"].room = "the cellar"
    b.make_menu(w2, p2, [walk("the cellar")], need2)
    assert b._confidence("the yard", k_buy, b._now(w2)) == 1.0
    # a loose object that is absent (taken away) gives negative evidence; a topic object (tell) does not
    c = mind(f3=True, f3_neg=True)
    w3, p3, need3 = scene(c)
    w3.things["bread"] = {"at": "the yard", "props": {"food"}, "value": 1, "owner": None, "hidden": False}
    take = {"verb": "take", "target": None, "obj": "bread", "f": {}}
    p3.room = "the yard"
    c.make_menu(w3, p3, [take, walk("the cellar")], need3)
    w3.things["bread"]["at"] = None
    c.make_menu(w3, p3, [walk("the cellar")], need3)
    assert c._confidence("the yard", key(take), c._now(w3)) == 0.0


# ------------------------------------------------------------------------------------------ the unchanged check
def test_with_every_new_option_off_the_b2_full_arm_is_unchanged():
    """Seed 11, 10 nights of the B2 full arm re-run from its childhoods: deaths, reserves and drinks equal the stored B2 nights exactly."""
    from lab.mindL import b2 as B2
    from lab.mindL import childhood as C
    from lab.mindL import household as H
    stored = B2.SCR / "b2_full_11.json"
    if not stored.exists():
        print("  (stored B2 night file missing: skipped)")
        return
    pre = {p: pickle.loads((B2.CH / f"childF_11_{p.replace(' ', '_')}_30.pkl").read_bytes())["blob"] for p in B2.PEOPLE}
    r = H.run_full(11, 10, arm="off", lethal=True, res=True, drinks=True, flows=True, extra=C.ADULT, wflags=("body2",), preload=pre)
    st = json.loads(stored.read_text())
    assert r["res"] == st["res"][:10], "reserves differ"
    assert r["drinks"] == st["drinks"][:10], "drinks differ"
    assert r["deaths"] == {k: v for k, v in st["deaths"].items() if v["night"] < 10}, "deaths differ"


def _replay_b3(arm, tag, stem, n):
    from lab.mindL import b3 as B3
    from lab.mindL import childhood as C
    from lab.mindL import household as H
    stored = B3.SCR / f"b3_{stem}_11.json"
    if not stored.exists():
        print("  (stored B3 night file missing: skipped)")
        return
    pre = {p: pickle.loads((B3.CH / f"child{tag}_11_{p.replace(' ', '_')}_30.pkl").read_bytes())["blob"] for p in B3.PEOPLE}
    r = H.run_full(11, 10, arm=arm, lethal=True, res=True, drinks=True, flows=True, extra={**C.ADULT, **B3.FIX}, wflags=("body2",), preload=pre, pol_hook=B3._age_fix)
    st = json.loads(stored.read_text())
    assert r["res"][:n] == st["res"][:n], "reserves differ"
    assert r["drinks"][:n] == st["drinks"][:n], "drinks differ"
    assert r["deaths"] == {k: v for k, v in st["deaths"].items() if v["night"] < 10} or n < 10, "deaths differ"


def test_with_the_three_fixes_off_the_b3_fixed_nocn_arm_is_unchanged():
    """B3R unchanged check (exact): seed 11, 10 nights of B3's fixed_nocn (b3_bugs on = the buggy F2/F3/F4) from its B3 childhoods equal the stored nights, under any hash seed."""
    _replay_b3("off", "Y", "fixed_nocn", 10)


def test_with_the_three_fixes_off_the_b3_fixed_arm_matches_while_concerns_order_allows():
    """B3's fixed arm (cn2): the concern learner iterates a SET (concerns2.learn, cues), so the stored run is reproducible only for the first nights and only for a
    given PYTHONHASHSEED (nights 0-3 match under every hash seed tried; the stored run's own seed is unknown). The check is the first 4 nights."""
    _replay_b3("cn2", "X", "fixed", 4)


def test_with_the_b3s_options_off_the_b3r_fixed2_arm_is_unchanged():
    """B3S unchanged check (exact): seed 11, 10 nights of fixed2 from the B3R Z childhoods equal the stored B3R nights (deaths, reserves, drinks) with f3_keep and f3_neg off."""
    from lab.mindL import b3r as R
    stored = R.SCR / "b3r_fixed2_11.json"
    if not stored.exists():
        print("  (stored B3R night file missing: skipped)")
        return
    r = R.adult("fixed2", 11, 10, R.CH)
    st = json.loads(stored.read_text())
    assert r["res"] == st["res"][:10], "reserves differ"
    assert r["drinks"] == st["drinks"][:10], "drinks differ"
    assert r["deaths"] == {k: v for k, v in st["deaths"].items() if v["night"] < 10}, "deaths differ"


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            n += 1
            print("ok", k, flush=True)
    print(n, "passed")
