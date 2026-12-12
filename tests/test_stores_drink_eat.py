"""E35, E36, E37 (wave 16): a mouthful from a store in reach reaches the body through the
mind link, the body's own thirst and hunger reach the mind as numbers, and the act books
its grams and joules exactly (src/voxel/stores.py; docs/mvp1-room-spec.md R1-R3).

E37 the one conserved act: vessel.take_top joined to World.drink, and a food stock to
    World.eat; the store loses what the gut gains, the heat the water carries goes to the
    pool, an empty store refuses and moves nothing.
E35 the link offers `drink` (not `drink_from`: the lab learner knows `drink`) and `eat` when a
    store is within reach, and runs them as jobs.
E36 `body(who)` is the continuous 0-1 hunger and thirst of digestion.signals, as numbers.
Tags: [I] identity / conservation, [F] a fact of the wiring."""
import copy
import math

import numpy as np
import pytest

from src.mind.choosers import Rules
from src.mind.loop import Mind, MindConfig
from src.mind.seam import Seen
from src.voxel import digestion as DG, mindlink, stores as ST, vessel as VS
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import STONE
from src.voxel.scenes import _person
from src.voxel.sim import World


def _world(water_ml=2000.0, T=VS.T_REF, jug_at=(14, 12, 1), loaf_g=500.0, deficit_ml=0.0):
    """A body with a jug (and a loaf, if loaf_g) within its arm's reach."""
    w = BodyWorld(32, 32, 40, voxel_cm=5)
    w.fill(0, 32, 0, 32, 0, 1, STONE)
    p = _person(w, 12, 12)
    for _ in range(5):
        w.step()                                    # the heat record is made on the first law step
    sids = {}
    if water_ml is not None:
        v = VS.new_vessel(0.01, 0.3)
        if water_ml > 0:
            VS.add_layer(v, VS.make_layer({"water": water_ml}, T=T))
        sids["jug"] = w.add_store("water", jug_at, "the jug", vessel=v)
    if loaf_g:
        sids["loaf"] = w.add_store("food", (10, 12, 1), "the loaf", food="bread", grams=loaf_g)
    p["heat"]["stores"]["water_ml"] -= deficit_ml
    return w, p, sids


def _water_in_body(st):
    """Water the body holds, tank, gut and small intestine, g."""
    return st["water_ml"] + sum(it["water0"] * it["rem"] for it in st["gut"]) + st["si"]["water"]


# ------------------------------------------------------------------ E37: the act
def test_a_body_with_a_jug_in_reach_drinks_and_the_grams_move_exactly():
    w, p, s = _world(deficit_ml=1500.0)
    st = p["heat"]["stores"]
    g0, in0, jug0 = DG.stores_g(st), _water_in_body(st), w.stores_owned()["g"]
    res, grams = w.store_consume(p, s["jug"])
    assert res == "drank" and grams == ST.DRINK_ML                       # a cup (u), it was there
    assert w.stores_owned()["g"] == pytest.approx(jug0 - grams, abs=1e-9)  # the jug lost it
    assert DG.stores_g(st) == pytest.approx(g0 + grams, abs=1e-9)          # the gut gained it
    assert _water_in_body(st) == pytest.approx(in0 + grams, abs=1e-9)
    assert VS.total_ml(w.stores[s["jug"]]["vessel"]) == pytest.approx(2000.0 - 250.0, abs=1e-9)
    ev = [e for e in w.events.since(0) if e.verb == "drinks"]
    assert [(e.actor, e.result, e.target) for e in ev] == [(p["pid"], "drank", ("store", s["jug"]))]


def test_the_deficit_falls_once_the_gut_has_absorbed_what_was_taken():
    """The drink is in the gut at once; the deficit (the tank) falls as it is absorbed. A twin
    that drank nothing keeps its deficit: the difference is the water, less the extra urine."""
    w, p, s = _world(deficit_ml=1500.0)
    st = p["heat"]["stores"]
    ctl = copy.deepcopy(st)
    d0 = DG.deficit_pct(st)
    ref0 = ctl["water_ref_ml"]
    _, grams = w.store_consume(p, s["jug"])
    metabolic_ml = 0.0
    for _ in range(90):                                                  # 90 minutes of gut and kidneys
        DG.step(st, 60.0, 100.0)
        metabolic_ml += DG.step(ctl, 60.0, 100.0)["h2o_ml"]
    one = grams / (st["mass0_kg"] * 1000.0) * 100.0                      # the cup, percent of body mass
    # E38 (wave 16): the tissue that burns frees its bound water (glycogen 3 g/g, protein 3.7, fat 0.2), so what the
    # tissue left holds when hydrated (`water_ref_ml`) falls and the deficit with it; and the kidney's obligatory urine is
    # now the solute waiting to be excreted (a dry body that has burned little protein passes almost none), so the water
    # the burning makes (metabolic water) is no longer always matched by a flat 500 mL/day. The control may lose that much
    # deficit and no more (before E38 it could lose none).
    freed = (ref0 - ctl["water_ref_ml"]) / (st["mass0_kg"] * 1000.0) * 100.0
    made = metabolic_ml / (st["mass0_kg"] * 1000.0) * 100.0
    assert freed >= 0.0 and made >= 0.0
    assert DG.deficit_pct(ctl) >= d0 - freed - made - 1e-9
    gain = DG.deficit_pct(ctl) - DG.deficit_pct(st)
    assert 0.6 * one < gain <= one + 1e-9                                # less what the kidneys passed
    assert DG.thirst(st) < DG.thirst(ctl) or DG.thirst(ctl) == 1.0


def test_an_empty_jug_refuses_and_nothing_moves():
    w, p, s = _world(water_ml=0.0, loaf_g=0.0)
    st = p["heat"]["stores"]
    before = (copy.deepcopy(st), w.total_energy(), w.stores_owned(), float(p["heat"]["T_pool"]))
    assert w.store_rows(p, w._person_cells_of(p)) == []                  # nothing to offer
    res, grams = w.store_consume(p, s["jug"])                            # asked anyway: it refuses
    assert (res, grams) == ("empty", 0.0)
    assert st == before[0] and w.total_energy() == before[1] and w.stores_owned() == before[2]
    assert p["heat"]["T_pool"] == before[3]
    assert [e.result for e in w.events.since(0) if e.verb == "drinks"] == ["empty"]


def test_a_jug_that_has_less_than_a_cup_gives_what_is_there_and_then_refuses():
    w, p, s = _world(water_ml=100.0, loaf_g=0.0)
    r1 = w.store_consume(p, s["jug"])
    r2 = w.store_consume(p, s["jug"])
    assert r1 == ("drank", pytest.approx(100.0)) and r2 == ("empty", 0.0)
    assert w.stores_owned()["g"] == pytest.approx(0.0, abs=1e-12)


def test_a_jug_out_of_reach_offers_no_row_and_refuses():
    w, p, s = _world(jug_at=(28, 28, 1), loaf_g=0.0)
    assert w.store_rows(p, w._person_cells_of(p)) == []
    assert w.store_consume(p, s["jug"]) == ("far", 0.0)
    assert VS.total_ml(w.stores[s["jug"]]["vessel"]) == 2000.0


def test_a_store_of_oil_is_not_drunk():
    w, p, s = _world(water_ml=None, loaf_g=0.0)
    v = VS.new_vessel(0.01, 0.3)
    VS.add_layer(v, VS.make_layer({"oil": 500.0}, rho=0.92))
    sid = w.add_store("water", (14, 12, 1), "the lamp oil", vessel=v)
    assert w.store_rows(p, w._person_cells_of(p)) == []
    assert w.store_consume(p, sid)[0] == "empty"


@pytest.mark.parametrize("T", [VS.T_REF - 10.0, VS.T_REF, VS.T_REF + 20.0])
def test_the_books_close_through_a_drink_the_heat_goes_to_the_pool(T):
    """total_energy (lattice, shed, pool, body stores, the jug's heat) is the same before and
    after; the pool took exactly the heat the water carried (cold water cools it)."""
    w, p, s = _world(T=T, loaf_g=0.0)
    h = p["heat"]
    E0, pool0, jugJ0 = w.total_energy(), h["C_pool"] * (h["T_pool"] - 20.0), w.stores_owned()["J"]
    _, grams = w.store_consume(p, s["jug"])
    E1, pool1 = w.total_energy(), h["C_pool"] * (h["T_pool"] - 20.0)
    carried = jugJ0 - w.stores_owned()["J"]
    assert carried == pytest.approx(grams * 4.18 * (T - VS.T_REF), rel=1e-9, abs=1e-9)
    assert pool1 - pool0 == pytest.approx(carried, rel=1e-9, abs=1e-6)
    assert E1 == pytest.approx(E0, rel=0, abs=1e-6)


def test_a_loaf_is_eaten_in_helpings_the_grams_and_energy_close_and_an_empty_stock_refuses():
    w, p, s = _world(water_ml=None, loaf_g=120.0)
    st = p["heat"]["stores"]
    g0, E0, J0 = DG.stores_g(st), w.total_energy(), DG.stores_J(st)
    r1 = w.store_consume(p, s["loaf"])
    assert r1 == ("ate", ST.EAT_G)
    assert DG.stores_g(st) == pytest.approx(g0 + ST.EAT_G, abs=1e-9)
    assert w.stores[s["loaf"]]["g"] == pytest.approx(120.0 - ST.EAT_G, abs=1e-12)
    # the food's chemistry enters through the named injection (World.eat's contract), and the books close
    ge = DG.food_ge_kj(DG.food("bread", ST.EAT_G)) * 1000.0
    assert w.bh_injected()["food"] == pytest.approx(ge, rel=1e-12)
    assert DG.stores_J(st) - J0 == pytest.approx(ge, rel=1e-9)
    assert w.total_energy() == pytest.approx(E0, abs=1e-6)
    r2 = w.store_consume(p, s["loaf"])                                   # 70 g left: a helping
    r3 = w.store_consume(p, s["loaf"])                                   # 20 g left: what is there
    r4 = w.store_consume(p, s["loaf"])                                   # none: it refuses
    assert (r2, r3, r4) == (("ate", 50.0), ("ate", pytest.approx(20.0)), ("empty", 0.0))
    assert w.stores[s["loaf"]]["g"] == 0.0
    assert DG.stores_g(st) == pytest.approx(g0 + 120.0, abs=1e-9)         # all of the loaf, nothing more


def test_a_world_with_no_store_has_none_of_it():
    w = World(16, 16, 20, voxel_cm=5)
    assert w.__dict__.get("stores") is None and not hasattr(w, "stores_owned_E")
    b, p, _ = _world(water_ml=None, loaf_g=0.0)
    assert b.stores is None and b.stores_owned() == {"g": 0.0, "J": 0.0}


# ------------------------------------------------------------------ E35: through the mind link
def _linked(**kw):
    w, p, s = _world(**kw)
    w.attention = "onset"
    pol = mindlink.link(w, mind=Mind(MindConfig(seed=0)))
    pol.mind.npc = Rules(0, argmax=True)
    w.policy = pol
    return w, p, s, pol


def test_the_link_offers_drink_and_eat_for_a_store_in_reach_and_never_drink_from():
    w, p, s, pol = _linked(deficit_ml=1500.0)
    opts = pol.backend.bind("0")
    assert [(o.verb, o.text) for o in opts if o.verb in ("drink", "eat", "drink_from")] == [
        ("drink", "drink the jug"), ("eat", "eat the loaf")]
    assert "drink_from" not in pol.backend.cat.runnable("voxel")
    # no store in reach: no row
    w2, p2, s2, pol2 = _linked(jug_at=(28, 28, 1), loaf_g=0.0)
    assert not [o for o in pol2.backend.bind("0") if o.verb in ("drink", "eat")]


def test_a_thirsty_body_drinks_through_the_link_and_what_the_jug_lost_is_in_the_body():
    w, p, s, pol = _linked(deficit_ml=1500.0)
    be = pol.backend
    for _ in range(60):
        w.step()
    jobs = [(e.verb, e.phase) for e in be.job_events]
    assert ("drink", "start") in jobs and ("drink", "done") in jobs
    drank = [e for e in w.events.since(0) if e.verb == "drinks" and e.result == "drank"]
    assert drank and all(e.actor == p["pid"] for e in drank)
    taken = 2000.0 - VS.total_ml(w.stores[s["jug"]]["vessel"])
    assert taken == pytest.approx(250.0 * len(drank), abs=1e-9)
    # what the jug lost is in the body (tank, gut, small intestine): the deficit of 1500 ml plus the
    # taken water, less what the body's own law lost in 6 s (sweat, breath, urine: a few ml)
    assert _water_in_body(p["heat"]["stores"]) == pytest.approx(
        p["heat"]["stores"]["water0_ml"] - 1500.0 + taken, abs=5.0)


def test_an_empty_jug_is_not_offered_through_the_link():
    w, p, s, pol = _linked(water_ml=0.0, loaf_g=0.0)
    assert not [o for o in pol.backend.bind("0") if o.verb in ("drink", "eat")]


# ------------------------------------------------------------------ E36: the body's numbers
def test_the_self_state_hands_thirst_and_hunger_as_numbers_not_words():
    # E42 (library 2026-12-10): thirst saturates near 4.6 percent of the body mass now, not 2.5, so the deficit that makes
    # thirst exactly 1 is 3500 ml (5 percent); 1500 ml (2.1 percent) is a felt thirst of 0.93.
    w, p, s, pol = _linked(deficit_ml=3500.0)
    be = pol.backend
    body = be.body("0")
    # w18 (reply 18 Q2, a declared wiring change): the body also hands the mind its "rest" (exertion) and "safety" (harm) on the inn's
    # scale (mindlink BODY_SIGNALS comment). Hunger and thirst are unchanged; a still, unhurt body reads 0 for both new ones.
    assert [k for k, _ in body] == ["hunger", "rest", "safety", "thirst"]   # sorted by name
    sig = DG.signals(p["heat"]["stores"])
    assert dict(body) == {"hunger": sig["hunger"], "thirst": sig["thirst"], "rest": 0.0, "safety": 0.0}
    assert all(isinstance(x, float) and 0.0 <= x <= 1.0 for _, x in body)
    assert dict(body)["thirst"] == 1.0                                   # 3500 ml is 5 percent of the body
    # Seen reads them through need()
    seen = Seen(None, None, body)
    assert seen.need("thirst") == 1.0 and seen.need("hunger") == pytest.approx(sig["hunger"])
    # the words of the felt state follow the same numbers (the catalog's drive thresholds on the voxel backend: thirst 0.2, hunger 0.3 since reply 19 Q6; this body's hunger is below 0.3)
    st = be.self_state("0")
    assert "thirsty" in st.feels and "thirst" in st.drives and "hungry" not in st.feels


def test_a_body_that_is_fed_and_watered_feels_neither_and_a_plain_person_has_no_numbers():
    w, p, s, pol = _linked(deficit_ml=0.0)
    be = pol.backend
    assert dict(be.body("0"))["thirst"] == 0.0
    assert not {"thirsty", "hungry"} & set(be.self_state("0").feels)
    # a person with no heat record (a plain World) has no numbers and no felt need
    pw = World(32, 32, 40, voxel_cm=5)
    pw.fill(0, 32, 0, 32, 0, 1, STONE)
    q = _person(pw, 12, 12)
    pw.attention = "onset"
    pp = mindlink.link(pw, mind=Mind(MindConfig(seed=0)))
    assert pp.backend.body("0") == () and not {"thirsty", "hungry"} & set(pp.backend.self_state("0").feels)


def test_the_loop_hands_the_body_numbers_to_a_seam_chooser():
    """src/mind/loop.py reads `backend.body(who)` into Seen.body."""
    from src.mind.seam import Seam

    class Typed:
        name = "typed"
        seen = None

        def decide(self, req, seen):
            Typed.seen = seen
            from src.mind.api import Decision
            return Decision(req.id, 0, "typed")

    w, p, s, pol = _linked(deficit_ml=1500.0)
    pol.mind.npc = Seam(Typed())
    for _ in range(40):
        w.step()
    assert Typed.seen is not None
    assert Typed.seen.need("thirst") is not None and 0.0 <= Typed.seen.need("hunger") <= 1.0


def test_a_snapshot_restores_the_stores_with_the_world():
    """The stores are plain data on the world: a restore puts the jug back as it was."""
    w, p, s = _world(deficit_ml=500.0)
    snap = w.snapshot()
    w.store_consume(p, s["jug"])
    w.store_consume(p, s["loaf"])
    assert VS.total_ml(w.stores[s["jug"]]["vessel"]) == 1750.0
    w.restore(snap)
    assert VS.total_ml(w.stores[s["jug"]]["vessel"]) == 2000.0 and w.stores[s["loaf"]]["g"] == 500.0
    assert w.store_consume(w.persons[0], s["jug"])[0] == "drank"
