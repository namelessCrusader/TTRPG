"""w20/engine item 3: a still body that holds a still thing is on an idle wait the fold may carry (it blocked the fold for the
whole 600 s turn: slowtwins.idle_wait refused ANY hold). With the grip law off a hold adds nothing to what the tick laws
write on a wait, except the pain withdrawal when the thing hurts the hand; so a hold is carried exactly when the thing is
still (its own cell, not in flight, no arm in the air), the grip law's untwinned fatigue clock is off, and it does not hurt.
[F] wiring, [P] the fold against the ticks (state of the body bit for bit, matter bit for bit, the twin's bar on the heat)."""
import numpy as np
import pytest

from src.voxel import quiet as Q, slowtime as ST, slowtwins as TW
from src.voxel.materials import WOOD
from tests.test_e41_awake_wait_fold import _awake_room, _same


def _holding(settle=60, after=80):
    """The awake inn room of the E41 tests, its body holding a 2x2x2 block of wood the way a take does (`_take_up`)."""
    w, p = _awake_room(settle=settle)
    c, sl = w._person_cells(p)
    own = w._claim_cells(p, c, sl)
    x, y, z = int(own[:, 0].max()) + 2, int(own[:, 1].mean()), int(own[:, 2].min())
    w.fill(x, x + 2, y, y + 2, z, z + 2, WOOD)
    p["held"] = {"cell": (x, y, z), "mat": WOOD, "label": "wood", "arm": w._hand(p, own, toward=(x, y, z), free=True)}
    w._take_up(p, own)
    for _ in range(after):
        w.step()
    assert p.get("held"), "the grip must have survived the settle"
    return w, p


def test_F_a_still_body_holding_a_still_thing_is_on_an_idle_wait():
    w, p = _holding()
    assert TW.idle_wait(w, p) == (True, "")
    assert Q.cheap_blockers(w, 1) == []


@pytest.mark.parametrize("what", ["grip_law", "hot", "in_flight", "other_thing", "drag", "arm_in_air"])
def test_F_every_condition_of_the_hold_rule_breaks_it(what):
    w, p = _holding()
    assert Q.cheap_blockers(w, 1) == []
    x, y, z = p["held"]["cell"]
    if what == "grip_law":
        w.grip_law = True
    elif what == "hot":
        cap = float(w.heat_capacity()[x, y, z])
        w.E[x, y, z] += 70.0 * cap                               # 90 C wood: the hand would withdraw
    elif what == "in_flight":
        w.moving[x, y, z] = True
    elif what == "other_thing":
        p["held"] = dict(p["held"], eid=int(p["held"]["eid"]) + 7)
    elif what == "drag":
        p["dragging"] = "somebody"
    elif what == "arm_in_air":
        w.bodies.append({"owner": p["name"], "mats": np.zeros(1, np.int64)})
    assert not TW.idle_wait(w, p)[0], what
    assert Q.cheap_blockers(w, 1), what


def test_P_the_fold_across_a_held_wait_is_the_ticked_wait_for_the_body_and_the_matter():
    """3,600 ticks (90 s) folded against ticked: the person's whole state (bar the keys the twins carry to a bar of
    their own), the held grip, the matter and the identities are equal to the bit; the body's core agrees to the
    sleeping fold's bar (0.15 C, slowtwins.BUDGETS)."""
    n = 3600
    a, pa = _holding()
    b, pb = _holding()
    rep = ST.advance(b, n, approx=True, sched=b.slow, max_fine_ticks=n)
    assert rep.tier_used == "reduced" and rep.jumped > 0.3 * n, rep
    for _ in range(n):
        a.step()
    assert a.tick == b.tick
    skip = {"heat", "blood_o2", "met", "skin", "_claim_tick", "cohb", "smoke", "job", "_own", "_claim_mask",
            "free", "known", "danger", "fz", "segs"}
    bad = [k for k in pa if k not in skip and not _same(pa[k], pb.get(k))]
    assert not bad, bad
    assert pa["held"] == pb["held"] and pb["held"]["cell"] == pa["held"]["cell"]
    for k in ("mat", "eid", "smass"):
        assert np.array_equal(getattr(a, k), getattr(b, k)), k
    B = TW.BUDGETS["body_heat"]["core_C"]
    assert abs(pa["heat"]["T_pool"] - pb["heat"]["T_pool"]) <= B[1] + B[0] * abs(pa["heat"]["T_pool"])
