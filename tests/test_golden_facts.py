"""Wave 15 batch 3, lane 3f (audit F2, owner EA6): THE FACT GOLDENS and THE CONVERGENCE HARNESS.

tools/golden.py `facts` records, per golden case, the physical facts that must hold when bits change (ignition time,
flame height, peak and core temperature, mass and energy closure, death or survival, time to an event), each with a
tolerance set from the spread measured when the tick is halved (tools/converge.py). These tests hold the machinery:
the mutation each one catches is named in the test. The recorded numbers are tools/golden_facts.json (base26).
"""
import importlib.util
import json
import os

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(os.path.dirname(HERE), "tools")


def _load(name, monkeypatch):
    """tools/golden.py and tools/converge.py re-exec themselves under PYTHONHASHSEED=0; a test must not be replaced,
    so the variable is set first (the facts do not depend on the hash seed)."""
    monkeypatch.setenv("PYTHONHASHSEED", "0")
    spec = importlib.util.spec_from_file_location("t_" + name, os.path.join(TOOLS, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def golden(monkeypatch):
    return _load("golden", monkeypatch)


@pytest.fixture
def converge(monkeypatch):
    return _load("converge", monkeypatch)


# ── the tolerance rule ───────────────────────────────────────────────────────────────────────────────────────
def test_a_tolerance_is_the_largest_of_the_floor_the_share_and_one_and_a_half_times_the_spread(golden):
    # MUTATION: a tolerance that ignores the measured spread would reject a change inside the numerical noise
    assert golden.fact_tolerance("t_ignite_s", 10.0) == pytest.approx(0.5)             # 5 percent of 10 s
    assert golden.fact_tolerance("t_ignite_s", 1.0) == pytest.approx(0.10)             # the 4-tick floor
    assert golden.fact_tolerance("t_ignite_s", 10.0, spread=2.0) == pytest.approx(3.0)  # 1.5 x the measured spread
    assert golden.fact_tolerance("alive_end", 1) == 0.0                                # a survival is exact
    assert golden.fact_tolerance("peak_T_C", 100.0) == pytest.approx(3.0)


def test_every_fact_kind_has_a_floor(golden):
    for f in ("peak_T_C", "t_ignite_s", "flame_h_m", "burn_max", "persons", "mass_drift_rel", "ev_first.opens",
              "t_half_cool_s", "energy_drift_rel"):
        assert golden.fact_kind(f) in golden.FACT_FLOORS


# ── the facts of a small case: stable, physical, recorded ────────────────────────────────────────────────────
def test_the_facts_of_a_case_are_the_same_run_after_run_and_say_what_happened(golden):
    a = golden.facts_case("door_flee")
    b = golden.facts_case("door_flee")
    assert a == b
    assert a["persons"] == 1 and a["alive_end"] == 1
    assert a["ev_first.opens"] > 0 and a["ev_first.arrives"] > a["ev_first.opens"], \
        "the person opens the door and then gets out"
    assert a["mass_drift_rel"] < 1e-9


def test_the_energy_drift_fact_is_the_drift_left_after_the_energy_put_in_is_taken_off(golden):
    # R3: energy_drift_rel is the books' closure error relative to the energy injected, not to sum |E|.
    # The brine pot has 120 J a tick written straight into one cell for 300 ticks (36 kJ); the books close
    # to about 4e-4 J of it. MUTATION: a drift that forgets the driver's injection reads 3.6 here.
    f = golden.facts_case("w13_brine_pot")
    assert f["energy_drift_rel"] < 1e-3


def test_the_jammed_door_case_has_a_kick_and_no_open_done(golden):
    f = golden.facts_case("door_jam_learn")
    assert "ev_first.kicks" in f and "ev_first.opens" not in f


def test_the_check_mode_holds_on_its_own_record_and_catches_a_moved_fact(golden, tmp_path, capsys):
    path = str(tmp_path / "facts.json")
    assert golden._facts_main(["record", path, "--only", "door_menu"]) == 0
    assert golden._facts_main(["check", path, "--only", "door_menu"]) == 0
    rec = json.load(open(path))
    rec["door_menu"]["ev_first.opens"]["value"] += 5.0          # MUTATION: the world now opens a door five seconds later
    json.dump(rec, open(path, "w"))
    assert golden._facts_main(["check", path, "--only", "door_menu"]) == 1
    assert "FACTS MOVED" in capsys.readouterr().out


def test_an_event_that_vanishes_is_a_moved_fact(golden, tmp_path):
    path = str(tmp_path / "facts.json")
    golden._facts_main(["record", path, "--only", "door_menu"])
    rec = json.load(open(path))
    rec["door_menu"]["ev_first.shouts_fire"] = {"value": 1.0, "tol": 0.1, "spread": None}   # a fact the run does not have
    json.dump(rec, open(path, "w"))
    assert golden._facts_main(["check", path, "--only", "door_menu"]) == 1


def test_the_run_scale_doubles_the_ticks_of_a_proof_case_and_one_is_the_golden(golden):
    n1 = golden.facts_case("door_menu")["ev_first.opens"]
    golden.RUN_SCALE = 2.0
    try:
        got = golden.facts_case("door_menu")
    finally:
        golden.RUN_SCALE = 1.0
    assert got["ev_first.opens"] == pytest.approx(n1)           # the same open, at the same tick: the first 150 ticks are the same world
    assert getattr(golden.ALL["door_menu"], "scalable", False)
    assert not getattr(golden.ALL["flee"], "scalable", False), "a bespoke loop does not follow the scale"


def test_the_three_door_cases_are_in_the_golden(golden):
    for k in ("door_menu", "door_jam_learn", "door_flee"):
        assert k in golden.CASES


# ── the convergence harness ──────────────────────────────────────────────────────────────────────────────────
def test_movement_reports_absolute_relative_and_an_event_in_only_one_run(converge):
    assert converge.movement(10.0, 11.0) == (1.0, 0.1, "")
    assert converge.movement(None, None) == (0.0, 0.0, "")
    m, rel, note = converge.movement(1.0, None)
    assert m == float("inf") and "only one run" in note


def test_compare_runs_pairs_the_facts_of_two_runs(converge):
    base = {"__meta__": {}, "c": {"facts": {"t": 1.0, "n": 2}}}
    other = {"c": {"facts": {"t": 1.5, "n": 2}}}
    got = converge.compare_runs(base, other)
    assert got["c"]["t"][2] == pytest.approx(0.5) and got["c"]["n"][2] == 0.0


def test_the_tick_is_one_constant_set_everywhere_by_set_tick(converge):
    from src.voxel import materials, climate, slowforms, bodyheat
    old = materials.TICK_S
    try:
        converge.set_tick(0.0125)
        assert (materials.TICK_S, climate.TICK_S, slowforms.TICK_S, bodyheat.TICK_S_DEFAULT) == (0.0125,) * 4
    finally:
        converge.set_tick(old)
    assert converge.tick_s() == old


def test_vox_m_is_the_voxel_edge(converge):
    class W:
        scale = 0.5
    assert converge.vox_m(W()) == pytest.approx(0.05)


def test_the_dx_scenes_refine_the_cell_and_keep_the_metres(converge):
    w1, _ = converge._dx_block(1)
    w2, _ = converge._dx_block(2)
    assert w2.scale == pytest.approx(w1.scale / 2)
    assert w2.shape[0] == 2 * w1.shape[0]


# ── the hidden copies of the tick and of the cell ────────────────────────────────────────────────────────────
KNOWN_TICK_COPIES = {"materials.py", "climate.py", "slowforms.py", "bodyheat.py"}


def test_no_new_copy_of_the_tick_appears(converge):
    """MUTATION: a new `TICK_S = 0.025` in any file. Three known copies stay until the owners of those files read
    materials.TICK_S (needs_other_files of lane 3f)."""
    got = {fn for fn, _ln, _t in converge.hidden()["tick_assign"]}
    assert got <= KNOWN_TICK_COPIES, got - KNOWN_TICK_COPIES


@pytest.mark.xfail(strict=False, reason="lane 3f REPORTS the hidden copies; the files belong to other lanes: climate.py, "
                                        "slowforms.py, bodyheat.py read materials.TICK_S (needs_other_files)")
def test_the_tick_is_written_once(converge):
    got = sorted({fn for fn, _ln, _t in converge.hidden()["tick_assign"]})
    assert got == ["materials.py"], got


@pytest.mark.xfail(strict=False, reason="lane 3f REPORTS: the voxel edge is written 0.1 * self.scale in about a hundred "
                                        "places; one World.vox_m is the fix (needs_other_files)")
def test_the_voxel_edge_is_written_once(converge):
    got = converge.hidden()["cell_edge"]
    assert not got, "%d copies of 0.1 * scale in %d files" % (len(got), len({g[0] for g in got}))
