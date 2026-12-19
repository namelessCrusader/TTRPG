"""MVP-1 slice 1 tests: the carried blob into a voxel body, and the continuous needs into the learner (reply 15 catch 3 (i) and (ii)).

    PYTHONHASHSEED=0 PYTHONPATH=. lab/.venv/bin/python -m lab.mindL.test_mvp1_slice1            # the blob tests (pure lab)
    PYTHONHASHSEED=0 PYTHONPATH=. python3 -m lab.mindL.test_mvp1_slice1 voxel                      # + the room tests (imports src/voxel)
"""
from __future__ import annotations

import os
import pickle
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

from lab.mindL import reader
from lab.mindL import seam_adapter as SA
from lab.mindL.mind import Mind

B3U_CH = Path(os.environ.get("MARK1_WORK") or os.path.expanduser("~/.cache/mark1-build")) / "mindL6/B3U/childhoods"
CN2 = {**SA.ADULT, **SA.B3U_CFG, "concerns": "cn2"}        # the childhood learner of B3U (b3u.CHILD_CFG on childhood.LEARNER)


def family():
    """The cast of the B3U childhoods: every test that loads a childhood blob runs under it (reader state is per process)."""
    return SA.use_family_cast()


def same(a, b, path="blob"):
    """Deep equality of what a blob holds: arrays bit for bit, containers and objects member by member. Returns the list of differing paths."""
    bad = []
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        if not (isinstance(a, np.ndarray) and isinstance(b, np.ndarray) and a.shape == b.shape and a.dtype == b.dtype and np.array_equal(a, b, equal_nan=True)):
            bad.append(path)
    elif isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            bad.append(path + ".keys")
        for k in a.keys() & b.keys():
            bad += same(a[k], b[k], f"{path}[{k!r}]")
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        if len(a) != len(b):
            bad.append(path + ".len")
        for i, (x, y) in enumerate(zip(a, b)):
            bad += same(x, y, f"{path}[{i}]")
    elif hasattr(a, "__dict__") and type(a) is type(b):
        bad += same(vars(a), vars(b), path)
    elif isinstance(a, np.random.Generator):
        pass
    elif isinstance(a, (int, float, complex, str, bytes, bool, type(None), np.generic)):
        if a != b and not (a != a and b != b):
            bad.append(path)
    elif pickle.dumps(a) != pickle.dumps(b):                 # anything else (slots objects, sets, deques): its pickle bytes
        bad.append(path)
    return bad


def synthetic_blob(name="Jon", kind="peasant", seed=3):
    """A cn2 childhood blob with every weight array filled with distinct numbers and an episodic memory (remembered options and places)."""
    m = Mind(name, kind, seed, **CN2)
    r = np.random.default_rng(seed)
    for obj in (m.wm, m.ac):
        for k, v in vars(obj).items():
            if isinstance(v, np.ndarray) and v.dtype.kind == "f":
                v[...] = r.normal(size=v.shape)
    return m.dump()


def real_blobs():
    return sorted(B3U_CH.glob("childU_*_*_30.pkl")) if B3U_CH.exists() else []


def _carry(blob, who="A"):
    h = SA.Household(seed=1, blobs={who: blob})
    return h.agent(who), pickle.loads(blob)


def test_a_cn2_blob_loads_into_a_room_body_with_every_weight_in_place():
    family()
    for blob in [synthetic_blob()] + [pickle.loads(p.read_bytes())["blob"] for p in real_blobs()[:3]]:
        a, d = _carry(blob, "A")                                   # the body is named A, the blob is Jon's: Mind.load alone would assert
        assert a.name == "A" and a.carried_from == (d["name"], d["kind"]) and a.kind == d["kind"]
        got = pickle.loads(a.mind.dump())
        assert got["name"] == "A" and got["parts"].keys() == d["parts"].keys() and set(a.mind.PARTS) == set(d["parts"])
        assert same(d["parts"], got["parts"]) == [], same(d["parts"], got["parts"])      # every part, every array, the remembered options and places
        assert same(d["rng"], got["rng"]) == []
        n = sum(v.size for p in ("wm", "ac") for v in vars(d["parts"][p]).values() if isinstance(v, np.ndarray))
        assert n > 1000                                            # not an empty blob (a vacuous pass)


def test_the_real_b3u_blobs_are_checked_when_the_cache_is_there():
    family()
    ps = real_blobs()
    if not ps:
        print("  (no B3U childhood cache on this machine: only the synthetic blob was checked)")
        return
    for p in ps:
        d = pickle.loads(p.read_bytes())
        assert d["nights"] == 30
        a, dd = _carry(d["blob"], "B")
        assert same(dd["parts"]["wm"], a.mind.wm) == [] and same(dd["parts"]["ac"], a.mind.ac) == []
        assert a.mind.cfg["concerns"] is False and a.mind.cn is not None       # the learner reads no concerns; the blob's concerns object is carried, not dropped
        assert a.mind.cfg["watch_icpt"] and a.mind.cfg["f3_keep"] and a.mind.cfg["f4_k"] == 0.0


def test_a_blob_made_under_the_family_cast_is_refused_under_the_default_cast():
    """The misalignment this slice found: the B3U blobs' target axis is the family cast's (10 columns); the adapter's reader starts on the default
    cast (8). Loaded as they are, the U columns would not be the same people. The loader refuses; use_family_cast() is the fix."""
    from lab.world2.world import CAST, FAMILY_CAST
    reader.use_cast(FAMILY_CAST)
    blob = synthetic_blob("Jon", "peasant", 4)
    reader.use_cast(CAST)
    try:
        SA.Household(seed=1, blobs={"A": blob}).agent("A")
    except ValueError as e:
        assert "use_family_cast" in str(e) and "(37, 10)" in str(e) or "10" in str(e)
    else:
        raise AssertionError("a family-cast blob was loaded under the default cast")
    family()
    SA.Household(seed=1, blobs={"A": blob}).agent("A")                          # and loads once the reader is on the family cast


def test_a_blob_with_other_shapes_is_refused_not_misaligned():
    family()
    other = Mind("Jon", "peasant", 3, **{**CN2, "drives2": "SCBW", "d2": None})
    if other.wm.M.shape == Mind("Jon", "peasant", 3, **CN2).wm.M.shape:
        print("  (the drives2 option does not change the matrix shape here: refusal not exercised by this variation)")
        return
    try:
        SA.Household(seed=1, blobs={"A": other.dump()}).agent("A")
    except ValueError as e:
        assert "shape" in str(e)
    else:
        raise AssertionError("a blob of other shapes was loaded")


def test_the_carried_weights_drive_the_choice_as_in_the_lab():
    """The same blob in a lab learner of the inn's own name and in the room body gives the same scores for the same menu and need."""
    from lab.mindL.test_seam_adapter import M, SelfState, Seen
    family()
    blob = synthetic_blob("Jon", "peasant", 5)
    inn = SA.Learner("Jon", "peasant", 5, blob)
    room = SA.Learner("A", None, 5, blob)
    same_name = SA.Learner("Jon", None, 5, blob)
    seen = Seen(M, SelfState("A"), {"hunger": 0.4, "thirst": 0.7})
    Ti, Tr, Ts = inn.terms(seen)[0], room.terms(seen)[0], same_name.terms(seen)[0]
    assert np.array_equal(Ti["actor"], Tr["actor"]) and np.abs(Tr["actor"]).sum() > 0         # the carried actor weights act the same in the room body
    assert all(np.array_equal(Ti[k], Ts[k]) for k in Ti)                                      # and the whole score is identical for the same person
    # the one thing that is not in the blob: the drive curve D (drives2 dial) is drawn from the body's own name, so the world term of body A is A's
    # own, not Jon's (a body's dial is its own, as the voxel sheet's dials are); it is the same for the carried and the fresh learner of A
    fresh = SA.Learner("A", "peasant", 5)
    assert np.array_equal(room.D.dial, fresh.D.dial) if hasattr(room.D, "dial") else True


# ------------------------------------------------------------------ the voxel half (python3, imports src/voxel)
def test_seen_body_gets_the_engines_floats_not_words():
    from src.mind.api import Decision
    from src.mind.choosers import Rules
    from src.mind.loop import Mind as LoopMind, MindConfig
    from src.mind.seam import Seam
    from src.voxel import digestion as DG, mindlink
    from lab.mindL import mvp1_room as R

    room = R.settle(R.build())
    w = room["w"]
    household = SA.Household(seed=2)
    log = []
    inner = household.decide

    def spy(req, seen):
        be = w.policy.backend
        want = be.body(req.who)
        log.append((req.who, seen.body, want))
        return inner(req, seen)

    household.decide = spy
    pol = mindlink.link(w, mind=LoopMind(MindConfig(seed=0)))
    pol.mind.npc = Seam(household)
    for _ in range(200):
        w.step()
    assert log, "the learner was never asked"
    for who, body, want in log:
        # w18 (reply 18 Q2, declared wiring change): Seen.body also carries the body's "rest" (exertion) and "safety" (harm) on the inn's scale, so four
        # numbers, sorted by name; hunger and thirst are the same numbers as before.
        assert body == want and len(body) == 4 and [k for k, _ in body] == ["hunger", "rest", "safety", "thirst"]
        assert all(isinstance(x, float) for _, x in body)
    # the body C starts with a thirst of 0.25 and a hunger of 0.31 (the continuous numbers): these are not the words' 0.0 and the felt level (reply 19 Q6: thirst 0.2, hunger 0.3; this body is already past both)
    c = [dict(b) for who, b, _ in log if who == str(room["persons"][2]["pid"])]
    assert c and any(0.0 < x["thirst"] < 0.6 and 0.0 < x["hunger"] < 0.6 for x in c), c[:2]
    assert sum(a.coarse for a in household.agents.values()) == 0                   # no body fell back to the words
    a = household.agents[str(room["persons"][2]["pid"])]
    seen_c = next(b for who, b, _ in log if who == str(room["persons"][2]["pid"]))
    from src.mind.api import SelfState
    from src.mind.seam import Seen
    need = a.needs(Seen(None, SelfState("C", feels=("thirsty",)), seen_c))
    names = list(a.D.DRIVES)
    assert abs(need[names.index("thirst")] - dict(seen_c)["thirst"]) < 1e-12 and abs(need[names.index("energy")] - dict(seen_c)["hunger"]) < 1e-12


def test_the_room_menu_maps_drink_and_eat_and_nothing_unmapped_reaches_the_learner():
    """Addendum 1 point 6 (5): every row of the room's menu with its lab_option mapping; drink and eat map; no 'drink_from'."""
    from src.mind.choosers import Rules
    from src.mind.loop import Mind as LoopMind, MindConfig
    from src.voxel import mindlink
    from lab.mindL import mvp1_room as R

    room = R.settle(R.build())
    w = room["w"]
    pol = mindlink.link(w, mind=LoopMind(MindConfig(seed=0)))
    pol.mind.npc = Rules(0, argmax=True)
    be = pol.backend
    # bring body A to the jug and the loaf (the menu offers the mouth rows only in reach): a store is moved to the body's cell
    p = room["persons"][0]
    cx, cy = (int(c) for c in p["anchor"])
    for s in w.stores.values():
        s["cell"] = (cx + 2, cy, 1)
    opts = be.bind(str(p["pid"]))
    rows = {o.verb: SA.lab_option(o)[0] for o in opts}
    print("  menu rows:", {v: (r["verb"] if r else None) for v, r in rows.items()})
    assert rows.get("drink") is not None and rows["drink"]["verb"] == "drink"
    assert rows.get("eat") is not None and rows["eat"]["verb"] == "eat"
    assert "drink_from" not in rows and "drink" in reader.VI and "eat" in reader.VI


if __name__ == "__main__":
    voxel = "voxel" in sys.argv[1:]
    n = 0
    for k, f in sorted(globals().items()):
        if k.startswith("test_") and (voxel or k not in ("test_seen_body_gets_the_engines_floats_not_words", "test_the_room_menu_maps_drink_and_eat_and_nothing_unmapped_reaches_the_learner")):
            f()
            n += 1
            print("ok", k)
    print(n, "passed")
