"""Wave 16 (wcheck): EACH MATTER WRITER REPORTS ITS OWN CELLS, ON LIVE SCENES.

`test_brick_audit_dynamic` compares the bricks with a full scan at each look, so a writer that forgets its touch is
hidden when a covering touch elsewhere reports the same cells (the sceptic commented out both touches of
`fluids._move_fluid` and it still passed: the sweep's box touch covers the cells). This runs the same scenes with
`tests/writer_audit.py`: each writer in a scope that must have bumped the brick versions of every cell it changed
BY ITSELF, whoever else reports them later.

Also here: the audit bites (runtime mutations of the real writers: skipping the touches of one writer is found),
and the table of scopes is the table of the lint (a writer added to the lint but not here fails).
"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import test_brick_reports as R                      # noqa: E402
import writer_audit as WA                           # noqa: E402
from test_brick_audit_dynamic import CASES          # noqa: E402
from src.voxel import bricks as B                   # noqa: E402
from src.voxel import bricks as _BR


def _golden(monkeypatch):
    # tools/golden.py re-execs the process unless PYTHONHASHSEED is its seed (that would kill a pytest-xdist
    # worker and hang the suite): only the cases are wanted here, so the import says the seed is set
    monkeypatch.setenv("PYTHONHASHSEED", os.environ.get("GOLDEN_HASHSEED", "0"))
    import golden

    class _Quiet:                                   # (the proof cases hand each tick to a recorder)
        def __getattr__(self, _):
            return lambda *a, **k: None
    monkeypatch.setattr(golden, "REC", _Quiet())
    return golden


@pytest.mark.parametrize("case", [c for c, _ in CASES])
def test_every_writer_reports_its_own_cells_on_a_live_scene(case, monkeypatch):
    golden = _golden(monkeypatch)
    WA.install(monkeypatch)
    golden.CASES[case]()                            # a WriterAuditError is raised from inside
    assert sum(r[0] for r in WA.RESULT.values()) > 0, "no writer ran: this proves nothing"


def test_the_scopes_are_the_writers_of_the_lint():
    """A writer that reports in its own body (test_brick_reports) has a scope here; the compiled writers
    are covered by the hosts that report after them."""
    own = {k for k in R._matter_writers()
           if k[0] != "matterchange" or k[1] == "matter_change"}
    own = {k for k in own if k not in R.EXEMPT and k not in R.REPORTED_BY}
    assert set(WA.WRITERS) == own, (sorted(own - set(WA.WRITERS)), sorted(set(WA.WRITERS) - own))
    funcs = R._funcs()
    for key in WA.HOSTS:
        assert key in funcs, key
    # every reporter named for a compiled writer is a host, or is called by one
    for key, via in R.REPORTED_BY.items():
        for v in via:
            assert (key[0], v) in WA.HOSTS or v == "_touch_wet_box", (key, v)


# ── scenes for the writers the twelve stepcheck cases do not drive ───────────────────────────────────────────
# Each scene is a small world (or an existing test that builds one and has no fixture) run with the audit on.
def _scene_skin_water():
    """A doused wood face above the boil: the skin law boils the water it holds (and wets nothing else)."""
    from src.voxel.materials import STONE, WATER, WOOD
    from src.voxel.sim import World
    w = World(8, 8, 5, voxel_cm=5)
    w.fill(0, 8, 0, 8, 0, 1, STONE)
    w.fill(3, 5, 3, 5, 1, 3, WOOD)
    w.fl[3:5, 3:5, 1:3] = WATER
    w.fvol[3:5, 3:5, 1:3] = 5.0
    w._skin_field()[3:5, 3:5, 1:3] = 300.0
    for _ in range(6):                               # (the last passes dry the cells out: the second write)
        w._law_skin_water()


def _scene_wood_pools():
    """Free water in pine goes bound (and back out as vapour): `_law_wood_pools`."""
    import test_wood_pools as T
    w = T._block(free=0.5)
    T._days(w, 3)


def _scene_pure_drops_in_a_world_with_mixes():
    """A pure splash lands in pure cells while a mix is live elsewhere: `_deposit_drop`'s pure branch."""
    from src.voxel.materials import STONE, WATER
    from src.voxel.sim import World
    from test_w13_composition import BRINE
    w = World(13, 11, 8, voxel_cm=10)
    w.fill(0, 13, 0, 11, 0, 1, STONE)
    w.pour(2, 5, 1, None, 300.0, mix=w.ensure_mixes().parse(BRINE))
    w.pour(9, 5, 1, WATER, 800.0)
    w._splash(9, 5, 1)
    assert w.mixes_live and w.drops
    for _ in range(40):
        w.step()


# A writer that reports a PAIR of cells (a source and a destination, a break and its shard) is only told apart from
# its half-report where the two lie in different bricks (16 cells): these scenes put the pair across a brick border.
def _scene_pairs_across_a_brick_border():
    import numpy as np
    from src.voxel import matlaws
    from src.voxel.materials import AIR, GLASS, STONE, WATER
    from src.voxel.scenes_wet import WetWorld
    from src.voxel.sim import World
    from test_w13_composition import BRINE
    # a mixed liquid flowing from x = 15 into x = 16 (`_move_mixed`: source and destination)
    w = World(24, 8, 6, voxel_cm=10)
    w.fill(0, 24, 0, 8, 0, 1, STONE)
    w.pour(15, 4, 1, None, 900.0, mix=w.ensure_mixes().parse(BRINE))
    w.pour(8, 4, 1, WATER, 300.0)
    for _ in range(30):
        w.step()
    # a hot stone face at x = 16 sheds a flake to the free cell at x = 15 (`spall_pass`)
    w = World(30, 10, 10, voxel_cm=5)
    w.mat_laws = frozenset(("spall",))
    w.fill(0, 30, 0, 10, 0, 1, STONE)
    w.fill(16, 22, 3, 7, 1, 6, STONE)
    w.E[:] = 0.0
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    C = w.heat_capacity()
    w.E[16:17, 3:7, 1:6] = (700.0 - 20.0) * C[16:17, 3:7, 1:6]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    w.tick = matlaws.SPALL_EVERY
    assert matlaws.spall_pass(w) > 0
    # a cell of glass at z = 16 holding water, shut in on its four sides, drops its shard to z = 15 (`_shatter`:
    # the shard's brick and the spill's brick differ)
    w = World(16, 16, 20, voxel_cm=10)
    w.fill(0, 16, 0, 16, 0, 1, STONE)
    w.fill(7, 10, 7, 10, 16, 17, STONE)
    w.fill(8, 9, 8, 9, 16, 17, GLASS)
    w.fill(8, 9, 8, 9, 1, 16, STONE)
    w.mat[8, 8, 15] = AIR
    w.smass[8, 8, 15] = 0.0
    w.fl[8, 8, 16], w.fvol[8, 8, 16] = WATER, 5.0
    w._shatter(8, 8, 16, 1.0)
    # ice at z = 15 swells and the surplus water goes up to z = 16 (`_ice_level`: the cells and the push)
    w = WetWorld(12, 12, 24, voxel_cm=10)
    w.fill(0, 12, 0, 12, 0, 15, STONE)
    w.fill(2, 10, 2, 10, 15, 19, STONE)
    w.fill(3, 9, 3, 9, 15, 19, AIR)
    for x in (3, 4):
        for y in (3, 4):
            w.pour(x, y, 15, WATER, w.cap)
    w.enable_wet(rh=0.5)
    w.wet.edges = False
    C = w.heat_capacity()
    w.E[3:5, 3:5, 15] = (-200.0 - 20.0) * C[3:5, 3:5, 15]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    for _ in range(3):
        w._wet_ice(1.0)


def _scene_burning_oil_pan():
    """Oil burns off a pan (`_burn_cells`: the oil branch, the cells it eats and the cells it empties), with a
    trace of oil in another brick, away from the fire, that the same pass empties (the `out` mask)."""
    import test_realism_fire as F
    from src.voxel.materials import AIR, AMBIENT, OIL, STONE
    from src.voxel.sim import World
    w = World(40, 16, 14, voxel_cm=5)               # (the pan of test_realism_fire, in a wider world)
    w.fill(0, 40, 0, 16, 0, 1, STONE)
    w.fill(4, 12, 4, 12, 1, 2, STONE)
    w.mat[5:11, 5:11, 1] = AIR
    w.smass[5:11, 5:11, 1] = 0.0
    cells = [(x, y, 1) for x in range(5, 11) for y in range(5, 11)]
    for c in cells:
        w.pour(*c, OIL, 1500.0 / len(cells))
    C = w.heat_capacity()
    for c in cells:
        w.E[c] = (270.0 - AMBIENT) * C[c]
        _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    for _ in range(3):
        w.step()
    w.fl[30, 8, 1], w.fvol[30, 8, 1] = OIL, 0.005
    B.touch_index(w, "matter", (30, 8, 1))             # (a raw write says where it wrote)
    w._burn_cells()
    for _ in range(int(F.S)):
        w.step()


def _scene_skin_trace_of_water():
    """A trace of water in an air cell in another brick: the skin law's second write (`dry`)."""
    from src.voxel.materials import STONE, WATER, WOOD
    from src.voxel.sim import World
    w = World(24, 8, 5, voxel_cm=5)
    w.fill(0, 24, 0, 8, 0, 1, STONE)
    w.fill(3, 5, 3, 5, 1, 3, WOOD)
    w.fl[3:5, 3:5, 1:3] = WATER
    w.fvol[3:5, 3:5, 1:3] = 5.0
    w._skin_field()[3:5, 3:5, 1:3] = 300.0
    w.fl[20, 4, 1], w.fvol[20, 4, 1] = WATER, 0.005
    B.touch_index(w, "matter", (20, 4, 1))             # (a raw write says where it wrote)
    w._law_skin_water()


def _call(mod, name, *args):
    def run():
        import importlib
        getattr(importlib.import_module(mod), name)(*args)
    return run


SCENES = {
    "skin_water": _scene_skin_water,
    "wood_pools": _scene_wood_pools,
    "pure_drops_with_mixes": _scene_pure_drops_in_a_world_with_mixes,
    "pairs_across_a_brick_border": _scene_pairs_across_a_brick_border,
    "burning_oil_pan": _scene_burning_oil_pan,
    "skin_trace_of_water": _scene_skin_trace_of_water,
    "ice_expels_up": _call("test_wet_on", "test_ice_cell_promotes_and_expansion_is_expelled_up"),
    "filings": _call("test_edgewear", "test_filings_leave_the_tool_as_rubble_and_the_mass_adds_up"),
    "slaking": _call("test_reaction_runner", "test_slaking_closes_mass_and_energy_on_the_lattice", 50.0, 30.0),
    "spall": _call("test_matlaws", "test_a_hot_exposed_face_spalls_and_a_buried_one_does_not", False),
    "cold_acid": _call("test_cold_on", "test_acid_dissolving_a_cold_stone_cell_does_not_leave_it_at_minus_forty_thousand"),
    "boiled_dry_pot": _call("test_c2_mixtures_on", "test_a_pot_boiled_dry_keeps_its_salt_and_every_gram_and_joule_is_booked"),
    "freezing": _call("test_wet_on", "test_water_at_minus_five_freezes_to_the_pin_and_the_enthalpy_closes"),
    "mixed_drops": _call("test_w13_composition", "test_drops_carry_the_mix_in_a_tenth_entry_and_land_with_it"),
}


@pytest.mark.parametrize("scene", sorted(SCENES))
def test_every_writer_reports_its_own_cells_in_a_scene(scene, monkeypatch):
    monkeypatch.setenv("PYTHONHASHSEED", os.environ.get("GOLDEN_HASHSEED", "0"))
    WA.install(monkeypatch)
    SCENES[scene]()
    assert sum(r[1] for r in WA.RESULT.values()) > 0, "no writer changed matter: this proves nothing"


def test_every_writer_changes_matter_in_some_case_or_scene(monkeypatch):
    """The coverage of the two lists above: a writer that none of them makes change matter is not tested by
    them (a removed touch there would pass), so each must be seen to write."""
    golden = _golden(monkeypatch)
    WA.install(monkeypatch)
    for case, _ in CASES:
        golden.CASES[case]()
    for scene in sorted(SCENES):
        SCENES[scene]()
    quiet = sorted("%s.%s" % k for k in WA.WRITERS + WA.BEYOND_THE_LINT + WA.HOSTS if not WA.RESULT.get("%s.%s" % k, [0, 0])[1])
    assert quiet == [], "no case or scene makes these change matter: %s" % quiet


# ── the audit bites: skip the touches of one writer at run time, the real writers, the real scenes ───────────
def _skip_touches_of(monkeypatch, fname):
    """Make every touch called straight from a function named `fname` do nothing (as if its lines were
    commented out). A touch made by anything else is untouched."""
    for n in ("touch", "touch_cells", "touch_index", "touch_all"):
        real = getattr(B, n)

        def mute(*a, _real=real, **k):
            if sys._getframe(1).f_code.co_name == fname:
                return None
            return _real(*a, **k)
        monkeypatch.setattr(B, n, mute)


def test_the_audit_sees_a_writer_whose_touch_a_covering_box_would_hide(monkeypatch):
    """The sceptic's mutation: `_move_fluid` without its two touches; the sweep's box touch covers the cells, so
    the whole-scan audit passes (`test_brick_audit_dynamic`), and this one fails."""
    golden = _golden(monkeypatch)
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    _skip_touches_of(monkeypatch, "_move_fluid")
    WA.install(monkeypatch)
    with pytest.raises(WA.WriterAuditError, match="_move_fluid"):
        golden.CASES["pond"]()


def test_the_audit_sees_a_host_whose_report_after_the_kernel_is_missing(monkeypatch):
    golden = _golden(monkeypatch)
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)     # (the scopes are judged without the whole scan beside them)
    _skip_touches_of(monkeypatch, "_touch_wet_box")
    WA.install(monkeypatch)
    with pytest.raises(WA.WriterAuditError, match="_flow_compiled"):
        golden.CASES["pond"]()


def test_the_audit_is_quiet_when_a_writer_reports_a_box_bigger_than_its_cells(monkeypatch):
    """A report may be bigger than the change (slower, never wrong): not a finding."""
    golden = _golden(monkeypatch)
    for n in ("touch", "touch_cells", "touch_index"):
        monkeypatch.setattr(B, n, lambda w, fam, *a, **k: B.touch_all(w, fam))
    WA.install(monkeypatch)
    golden.CASES["pond"]()
    assert sum(r[0] for r in WA.RESULT.values()) > 0


def test_every_writer_is_caught_when_its_own_touches_are_skipped_in_the_first_scene_that_drives_it(monkeypatch):
    """THE PER-WRITER MUTATION CHECK, fast (reply 14, section 2). For each scope of the table: one pass over the
    cases and scenes finds the first one in which it changes matter; then, in one process (nothing re-imported,
    the numba caches warm), the touches made straight from that writer are skipped (as if commented out) and
    that one scene is run again: the audit must raise for that writer. A writer whose touch could be removed
    unseen is a finding. About a minute in all instead of 67 runs of the suite."""
    golden = _golden(monkeypatch)
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)
    runs = [("case " + c, (lambda c=c: golden.CASES[c]())) for c, _ in CASES]
    runs += [("scene " + s, SCENES[s]) for s in sorted(SCENES)]
    first = {}                                       # scope label -> the run that makes it change matter
    for name, run in runs:
        with monkeypatch.context() as m:
            WA.install(m)
            run()
            for label, (calls, changed) in WA.RESULT.items():
                if changed and label not in first:
                    first[label] = (name, run)
    scopes = ["%s.%s" % k for k in WA.WRITERS + WA.BEYOND_THE_LINT + WA.HOSTS]
    assert [s for s in scopes if s not in first] == []
    missed = []
    for label in scopes:
        mod, fname = label.split(".")
        name, run = first[label]
        with monkeypatch.context() as m:
            _skip_touches_of(m, fname)
            if (mod, fname) in WA.HOSTS:
                _skip_touches_of(m, "_touch_wet_box")   # (the host reports through its helper)
            WA.install(m)
            try:
                run()
            except WA.WriterAuditError:
                continue
            missed.append("%s (in %s)" % (label, name))
    assert missed == [], "a writer's touches were skipped and the audit did not see it: %s" % missed
