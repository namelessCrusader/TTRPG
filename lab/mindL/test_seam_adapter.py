"""Tests of the seam adapter (lab/mindL/seam_adapter.py): built by hand, no world, no model.

    PYTHONHASHSEED=0 PYTHONPATH=. lab/.venv/bin/python -m lab.mindL.test_seam_adapter
"""
from __future__ import annotations

import os
import sys

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

from lab.mindL import reader
from lab.mindL import seam_adapter as SA
from src.mind.api import DecisionRequest, Menu, Option, Ref, SelfState
from src.mind.seam import Seam, Seen


def opt(verb, text, target=None, **f):
    roles = {} if target is None else {"target": target}
    return Option(verb, roles, text, "g", 3, features=f)


def menu(*os_):
    n = len(os_)
    return Menu(tuple(os_), (), tuple(os_), (), (0.0,) * n, (0.0,) * n, (0.0,) * n)


def req(m, rid="r1", who="Ann"):
    return DecisionRequest(rid, who, "idle", "s", "q", tuple(o.text for o in m.options), tuple(o.group for o in m.options), m.prior, m.prior_avg, m.habit)


WELL, TOM, ROOM = Ref("thing", "w", "the well"), Ref("person", "t", "Zed"), Ref("place", "r", "the cellar")
M = menu(opt("drink", "drink from the well", WELL, need=0.9, bogus=3.0), opt("wait", "wait"), opt("walk_to", "go to the cellar", ROOM),
         opt("pick_lock", "pick the lock"), opt("praise", "praise Zed", TOM, like=0.5))


def test_option_mapping():
    r, dropped = SA.lab_option(M.options[0])
    assert r["verb"] == "drink" and r["target"] == "none" and r["f"] == {"need": 0.9} and dropped == ("bogus",), (r, dropped)
    assert SA.lab_option(M.options[2])[0]["verb"] == "walk to" and SA.lab_option(M.options[2])[0]["target"] == "room"
    assert SA.lab_option(M.options[3])[0] is None                        # pick_lock: the reader has no row
    assert SA.lab_option(M.options[4])[0]["target"] == "none"            # Zed is not in the reader's cast (Tom is: lab.world2 CAST)


def test_encode_numbers():
    a = SA.Learner("Ann")
    seen = Seen(M, SelfState("Ann"), {"hunger": 0.2, "thirst": 0.7, "felt_thirst": 0.5})
    rows, mn, pos, need = a.encode(seen)
    assert pos == [0, 1, 2, 4] and len(rows) == 4 and a.unmapped == {"pick_lock": 1} and a.unknown == {"bogus": 1}
    D = a.D.DRIVES
    assert need[D.index("energy")] == 0.2 and abs(need[D.index("thirst")] - (0.7 + a.D.felt_gain * 0.5)) < 1e-12
    assert mn.v[0] == reader.VI["drink"] and mn.Z[0, 0] == 1.0 and mn.Z[0, reader.KI["need"]] == 0.9
    assert (mn.Z[:, 1 + reader.NK:1 + reader.NK + a.D.ND] == need).all()
    assert mn.Z.shape[1] == a.mind.zdim


def test_coarse_needs_from_words():
    a = SA.Learner("Ann")
    need = a.needs(Seen(M, SelfState("Ann", feels=("thirsty", "hurt"))))
    D = a.D.DRIVES
    # reply 19 Q6 (declared wiring change): a word stands for the level the catalog says it at on the voxel backend (thirst 0.2, hunger 0.3), not the
    # old 0.6 of both; the number is read from the catalog, so the test follows the catalog.
    assert need[D.index("thirst")] == SA.felt_level("thirsty") == 0.2 and need.sum() == 0.2 and a.coarse == 1
    assert SA.felt_level("hungry") == 0.3


def test_constants_are_b3u():
    from lab.mindL import b3u
    assert {k: b3u.CFG[k] for k in SA.B3U_CFG} == SA.B3U_CFG
    assert all(b3u.CFG[k] == SA.B3U_CFG[k] for k in b3u.CFG if k in SA.B3U_CFG) and set(b3u.CFG) == set(SA.B3U_CFG)
    a = SA.Learner("Ann")
    c = a.mind.cfg
    assert c["watch_icpt"] and c["f3_keep"] and c["f3_neg"] and c["f4_k"] == 0.0 and not c["rw"]


def test_score_is_the_drop_of_the_drive_by_the_world_model():
    a = SA.Learner("Ann")
    vi, ti = reader.VI["drink"], a.D.DRIVES.index("thirst")
    a.mind.wm.M[vi, ti, 0] = -0.5                         # a carried belief: a drink lowers thirst by 0.5
    seen = Seen(M, SelfState("Ann"), {"thirst": 0.8})
    T, pos, need = a.terms(seen)
    want = a.D.D("peasant", need) - a.D.D("peasant", need - np.eye(a.D.ND)[ti] * 0.5)
    assert abs(T["world"][0] - want) < 1e-12 and want > 0 and T["world"][1] == 0.0 and T["world"][3] == 0.0 and (T["actor"] == 0).all()
    T2, p, _ = a.probs(seen)
    assert int(np.argmax(p)) == 0 and abs(p.sum() - 1) < 1e-12


def test_choice_through_the_seam_zero_model_calls_and_typed_log():
    a = SA.Household(seed=5)
    a.agent("Ann").mind.wm.M[reader.VI["drink"], a.agent("Ann").D.DRIVES.index("thirst"), 0] = -0.6
    s = Seam(a)
    seen = Seen(M, SelfState("Ann"), {"thirst": 0.9})
    picks = []
    for i in range(30):
        r = req(M, f"r{i}")
        s.see(r.id, seen)
        s.submit(r)
        d = s.poll(r.id)
        assert d.request == r.id and 0 <= d.pick < 5 and abs(sum(d.probs) - 1) < 1e-9
        picks.append(d.pick)
    assert picks.count(0) >= 25                            # thirsty and drink is the predicted relief
    assert len(a.log) == 30 and all(x["kind"] == "pick" and x["who"] == "Ann" and x["key"] for x in a.log)
    assert a.model_calls == 0 and not any(m in sys.modules for m in ("torch", "transformers", "llama_cpp", "openai", "anthropic"))
    # the same request id gives the same draw in a new household (a draw does not depend on the requests before it)
    b = SA.Household(seed=5)
    b.agent("Ann").mind.wm.M[:] = a.agent("Ann").mind.wm.M
    r = req(M, "r7")
    assert b.decide(r, seen).pick == picks[7]


def test_carried_blob_round_trip():
    a = SA.Household(seed=1)
    ag = a.agent("Ann")
    ag.mind.wm.M[reader.VI["drink"], ag.D.DRIVES.index("thirst"), 0] = -0.3
    b = SA.Household(seed=1, blobs=a.save())
    assert (b.agent("Ann").mind.wm.M == ag.mind.wm.M).all()


if __name__ == "__main__":
    n = 0
    for k, f in sorted(globals().items()):
        if k.startswith("test_"):
            f()
            n += 1
            print("ok", k)
    print(n, "passed")
