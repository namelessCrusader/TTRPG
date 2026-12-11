"""Wave 16 he40: reply 16 catch 1 (hunger reads BLOOD glucose, not the raw tank), E40 (the mind link
offers a walk to a store it knows, as it offers one to a door or a person), and catch 3 (a body that
knows the world knows the room's door and stores at start; a room carved out of stone with `fill(AIR)`
is walkable).

[F] fact of the wiring, [P] physics / reply 16."""
import pytest

from src.mind.choosers import Rules
from src.mind.loop import Mind, MindConfig
from src.voxel import bodysheet as BS, digestion as DG, mindlink, vessel as VS
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, STONE, WOOD
from src.voxel.scenes import _person
from src.voxel.sim import World


# ---------------------------------------------------------------- catch 1: hunger reads the blood
def _fast(demand_W, hours):
    st = DG.new_stores(70.0, 0.2)
    got = {}
    for m in range(int(hours * 60) + 1):
        if m % 60 == 0:
            got[m // 60] = DG.hunger(st)
        DG.step(st, 60.0, demand_W)
    return st, got


@pytest.mark.parametrize("demand_W", [100.0, 70.0])      # awake at rest, asleep
def test_P_a_fed_resting_body_stays_under_hunger_03_for_five_to_six_hours(demand_W):
    """The tank of circulating glucose empties in about 85 minutes at rest (the liver pays 0.05 g/min
    against about 0.11 g/min of carbohydrate demand) while the blood is held by the liver and
    gluconeogenesis; hunger read the tank, so every fed body was 'hungry' (the 0.25 glucose term) by
    the second hour. It reads plasma glucose now."""
    st, got = _fast(demand_W, 6.0)
    assert st["gluc_g"] < 1.0                                  # the tank IS empty (the cause)
    assert DG.plasma_glucose_mM(st) >= DG.GLUC_MM_GNG - 1e-9   # the blood is not
    for h in (1, 2, 3, 4, 5, 6):
        assert got[h] < 0.3, (h, got[h])


def test_P_a_fasting_body_still_rises_to_hungry():
    st, got = _fast(100.0, 30.0)
    assert got[6] < got[12] < got[24]
    assert got[24] > 0.6 and got[12] > 0.3


def test_F_hunger_is_a_function_of_the_plasma_number_not_the_tank():
    st = DG.new_stores(70.0, 0.2)
    h0 = DG.hunger(st)
    st["gluc_g"] = 0.0                                         # the tank only
    assert DG.hunger(st) == pytest.approx(0.25 * (DG.GLUC_MM_FED - DG.GLUC_MM_GNG) / DG.GLUC_MM_FED, abs=1e-9)
    st["gng_cover"] = 0.0                                      # and now the blood falls too (the stores did not pay)
    assert DG.hunger(st) > h0 + 0.2


# ---------------------------------------------------------------- the MVP-1 room, built again
IN_X, IN_Y, IN_Z, WALL, OUT_Y = 80, 80, 50, 3, 12
NX, NY, NZ = IN_X + 2 * WALL, OUT_Y + IN_Y + 2 * WALL, 1 + IN_Z + WALL
DOOR_W, DOOR_H = 18, 40


def _room(n_bodies=1, deficit_pct=0.0, water_ml=12000.0):
    """Stone floor, walls and roof carved out with fill(AIR), a wood door in the south wall, a 12 L jug
    against the north wall, a stock of bread on the east side (lab/mindL/mvp1_room.py, spec section 2)."""
    w = BodyWorld(NX, NY, NZ, voxel_cm=5)
    y0 = OUT_Y
    w.fill(0, NX, y0, NY, 0, 1, STONE)
    w.fill(0, NX, 0, y0, 0, 1, STONE)
    w.fill(0, NX, y0, NY, 1, 1 + IN_Z, STONE)
    w.fill(0, NX, y0, NY, 1 + IN_Z, NZ, STONE)
    w.fill(WALL, NX - WALL, y0 + WALL, NY - WALL, 1, 1 + IN_Z, AIR)
    xh = NX // 2 - DOOR_W // 2
    w.fill(xh - 1, xh + DOOR_W + 1, y0, y0 + 1, 1, 1 + DOOR_H + 1, AIR)
    w.fill(xh, xh + DOOR_W, y0 + 1, y0 + WALL, 1, 1 + DOOR_H, AIR)
    w.add_door((xh, y0), DOOR_W, DOOR_H, swing=+1, along=(1, 0), corner=(-1, 1), name="the door")
    w.exits = [(xh + DOOR_W // 2, y0)]
    jug = VS.new_vessel(0.07, 0.45)
    VS.add_layer(jug, VS.make_layer({"water": water_ml}, T=VS.T_REF))
    x_mid = NX // 2
    sid_w = w.add_store("water", (x_mid, NY - WALL - 2, 1), "the water jug", vessel=jug)
    sid_f = w.add_store("food", (NX - WALL - 3, (y0 + NY - WALL + WALL) // 2, 1), "the bread", food="bread", grams=4000.0)
    p = _person(w, x_mid - 14, y0 + WALL + 14, sheet=BS.get_sheet("adult male"))
    for _ in range(40):
        w.step()
        if p.get("heat") is not None:
            break
    if deficit_pct:
        p["heat"]["stores"]["water_ml"] -= deficit_pct / 100.0 * p["heat"]["stores"]["mass0_kg"] * 1000.0
    w.attention = "onset"
    pol = mindlink.link(w, mind=Mind(MindConfig(seed=0)))
    pol.mind.npc = Rules(0, argmax=True)
    w.policy = pol
    return w, p, pol, dict(jug=sid_w, bread=sid_f)


def test_F_a_room_carved_with_fill_AIR_is_walkable():
    """fill(AIR) put the air's own mass in smass, and the walkable test read that as a packed cell: no
    body could stand anywhere in a carved room (the MVP-1 room: 554 cells of 8,428 fit)."""
    w, p, pol, _ = _room()
    assert float(w.smass[40, 60, 1:36].max()) == 0.0
    cells = pol.backend._cells(p)
    fit, _ = w._fit_grid(cells, p)
    assert fit[40:50, 40:70].all()                              # the middle of the room


def test_F_a_body_that_knows_the_world_knows_the_door_and_the_stores_at_start():
    w, p, pol, sids = _room()
    be = pol.backend
    assert any(b.kind == "way_out" and b.value == "known" for b in be.beliefs("0"))
    for s in w.stores.values():
        assert p["known"][s["cell"][0], s["cell"][1]]
    verbs = [(o.verb, o.text) for o in be.bind("0")]
    assert ("walk_to", "walk to the door to the south-east") in verbs or \
        any(v == "walk_to" and "door" in t for v, t in verbs)


def test_F_a_body_two_to_three_metres_from_the_jug_is_offered_a_walk_to_it_and_no_drink_yet():
    w, p, pol, sids = _room(deficit_pct=3.0)
    be = pol.backend
    opts = be.bind("0")
    walks = [o for o in opts if o.verb == "walk_to"]
    names = sorted(o.role("place").name for o in walks)
    assert "the water jug" in names and "the bread" in names
    assert not [o for o in opts if o.verb in ("drink", "eat")]
    jug = next(o for o in walks if o.role("place").name == "the water jug")
    assert jug.duration > 1
    # its score is the need the store serves: thirst, and hunger is not above its threshold. E42 (library 2026-12-10): thirst
    # saturates near 4.6 percent now, not 2.5, so a 2 percent deficit (thirst 0.48) is under the catalog's 0.6 and the body is
    # not thirsty; the scene's deficit is 3 percent (thirst 0.79, the card's human anchor is 0.76 at 2.9)
    prior, _, _ = be.rule_scores("0", opts)
    sc = {o.text: s for o, s in zip(opts, prior)}
    assert sc["walk to the water jug"] == pytest.approx(DG.thirst(p["heat"]["stores"]), abs=1e-9)
    assert sc["walk to the bread"] < 0 or sc["walk to the bread"] <= sc["wait"]


def test_F_a_thirsty_body_walks_to_the_jug_and_is_then_offered_and_takes_a_drink():
    w, p, pol, sids = _room(deficit_pct=3.0)
    be = pol.backend
    assert not [o for o in be.bind("0") if o.verb == "drink"]
    jug0 = VS.total_ml(w.stores[sids["jug"]]["vessel"])
    for _ in range(900):
        w.step()
        if any(e.verb == "drinks" and e.result == "drank" for e in w.events.since(0)):
            break
    jobs = [(e.verb, e.phase) for e in be.job_events]
    assert ("walk_to", "start") in jobs and ("walk_to", "done") in jobs, jobs
    assert jobs.index(("walk_to", "done")) < jobs.index(("drink", "start"))
    assert ("drink", "done") in jobs or any(e.verb == "drinks" and e.result == "drank" for e in w.events.since(0))
    assert VS.total_ml(w.stores[sids["jug"]]["vessel"]) < jug0
    # it stood within the arm of the jug when it drank, which is where the walk took it
    drank = [e for e in w.events.since(0) if e.verb == "drinks" and e.result == "drank"]
    assert drank and all(e.actor == p["pid"] for e in drank)


def test_F_a_store_with_nothing_to_take_is_not_walked_to_and_one_in_reach_is_drunk_not_walked_to():
    w, p, pol, sids = _room(water_ml=0.0)
    be = pol.backend
    assert "the water jug" not in [o.role("place").name for o in be.bind("0") if o.verb == "walk_to"]
    w2, p2, pol2, s2 = _room()
    jx, jy, jz = w2.stores[s2["jug"]]["cell"]
    w2.stores[s2["jug"]]["cell"] = (p2["anchor"][0] + 5, p2["anchor"][1], jz)           # an arm away
    o2 = pol2.backend.bind("0")
    assert any(o.verb == "drink" for o in o2)
    assert "the water jug" not in [o.role("place").name for o in o2 if o.verb == "walk_to"]
