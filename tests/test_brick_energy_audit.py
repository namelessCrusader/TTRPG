"""Wave 16 slice 4: EVERY WRITER OF E REPORTS ITS OWN CELLS, ON LIVE SCENES.

The energy gates (`_unsettled`, `_heat_busy`) read the brick occupancy of E (`bricks.nz_box`, `bricks.any_E`)
and look again only where a writer reported. This runs the scenes of the matter audit with each law of the
world in a scope (`writer_audit.install_scopes`, family "E"): the cells whose E BITS changed inside a scope must
lie in bricks whose E version the scope moved itself. The lint cannot see every aliased write of E (a tuple
assignment `E, s = self.E[sl], ...` hides one), so the scopes are the laws and the helpers that write, found
by running them, not by reading them.

Also here: the static rule (every function the lint knows writes E, outside the exempt table, reports an E
family), and the bite (a scope finds a writer whose touch is taken out).
"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import ast                                           # noqa: E402

import test_brick_reports as R                       # noqa: E402
import test_matter_change_lint as L                  # noqa: E402
import writer_audit as WA                            # noqa: E402
from test_brick_audit_dynamic import CASES           # noqa: E402

# every method of the world that writes E on a tick, found by the audit and the lint (the laws, plus the helpers
# the laws call from several places)
SCOPES = {"flame", "_land", "_hand_in", "_flame_zone", "_burn_cells", "_top_sink", "_law_rise", "deposit",
          "_heat_cells", "_bh_write", "_star_credit", "_rub", "_book_adj", "_deposit", "_wet_seep", "_wet_mist"}


def _scoped(n):
    return n.startswith("_law_") or n in SCOPES


def _golden(monkeypatch):
    monkeypatch.setenv("PYTHONHASHSEED", os.environ.get("GOLDEN_HASHSEED", "0"))
    import golden

    class _Quiet:
        def __getattr__(self, _):
            return lambda *a, **k: None
    monkeypatch.setattr(golden, "REC", _Quiet())
    return golden


@pytest.mark.parametrize("case", [c for c, _ in CASES])
def test_every_law_reports_the_cells_it_changed_in_E_by_itself(case, monkeypatch):
    golden = _golden(monkeypatch)
    WA.install_scopes(monkeypatch, _scoped, "E")
    golden.CASES[case]()                             # a WriterAuditError is raised from inside
    assert sum(r[0] for r in WA.RESULT.values()) > 0


@pytest.mark.parametrize("case", [c for c, _ in CASES])
def test_every_law_reports_the_cells_it_changed_in_oxygen_by_itself(case, monkeypatch):
    golden = _golden(monkeypatch)
    WA.install_scopes(monkeypatch, _scoped, "gas")
    golden.CASES[case]()
    assert sum(r[0] for r in WA.RESULT.values()) > 0


# (module, function): writes E, and why it needs no touch of its own
EXEMPT = {
    ("sim", "__init__"): "a new world has no brick state: `bricks.state` makes it at version 1 and the first look reads E whole",
    ("physiology", "__init__"): "a person's own E array, not the lattice",
    ("record", "__init__"): "a record's own E array, not the lattice",
    ("record", "add"): "heat put into a record's own array, not the lattice",
    ("records_world", "_records_census"): "writes the census's own E (a record total), not the lattice",
    ("rxn", "__init__"): "a reactor's own scalar E, not the lattice",
    ("rxn", "heat"): "a reactor's own scalar E, not the lattice",
    ("rxn", "evaporate"): "a reactor's own scalar E, not the lattice",
    ("rxn", "freeze_melt"): "a reactor's own scalar E, not the lattice",
    ("outside", "_shift_nb"): "a pure kernel on the array it is handed: its caller (outside_world) reports",
    ("outside", "_relax_nb"): "a pure kernel on the array it is handed: its caller (outside_world) reports",
    ("fluids", "_swap_layers"): "the compiled swap: `_touch_wet_box` reports the box after it",
    ("gasflow", "_gf_place_nb"): "a kernel on the slab it is handed: `_gf_place` reports the slab",
    ("heat", "_rise_k"): "the compiled buoyant rise on the window it is handed: `_law_rise` reports the window right after it",
}
TOUCH_E = {"touch", "touch_cells", "touch_index", "touch_all"}


def _e_writers():
    srcs = L._sources()
    ks = L.kernel_names(srcs)
    got = {}
    for f, src in srcs.items():
        for row in L.scan(src, f, ks):
            if row[3] == "E" and not (f[:-3] in L.SCENE_MODULES or f.startswith("scenes")):
                got.setdefault((f[:-3], row[1]), []).append(row)
    return got


def _reports_E(fn):
    """A touch call in the body that names the E family (or a tuple holding it), or touches everything."""
    for c in ast.walk(fn):
        if isinstance(c, ast.Call):
            f = c.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name in TOUCH_E:
                args = ast.unparse(c)
                if "'E'" in args or '"E"' in args or name == "touch_all" and len(c.args) == 1 or "FAMILIES" in args:
                    return True
    return False


def test_every_writer_of_E_the_lint_knows_reports_an_E_family():
    funcs = R._funcs()
    bad = []
    for key in sorted(_e_writers()):
        if key[0] == L.GATE[:-3] and key[1] != "matter_change" or key in EXEMPT:
            continue
        if not (key in funcs and all(_reports_E(n) for n in funcs[key])):
            bad.append(key)
    assert not bad, "these write E and report no E family to the bricks: %s" % bad


def test_the_exempt_table_is_honest():
    funcs = R._funcs()
    writers = _e_writers()
    for key, why in EXEMPT.items():
        assert len(why) > 20 and key in funcs, key
        assert key in writers, "%s no longer writes E: drop the entry" % (key,)
        assert not all(_reports_E(n) for n in funcs[key]) or key[0] in ("gasflow",), \
            "%s reports E in its own body: drop the entry" % (key,)


def test_the_audit_bites_a_writer_that_forgets(monkeypatch):
    """Take the E touch out of the flame law's writer and the scope must find it."""
    import numpy as np
    from src.voxel import bricks as B
    from src.voxel.sim import World
    from src.voxel.materials import STONE
    w = World(20, 20, 20, voxel_cm=5)
    w.fill(0, 20, 0, 20, 0, 1, STONE)
    B.state(w)
    WA.install_scopes(monkeypatch, {"flame"}, "E")
    from src.voxel import heat as H

    class _Silent:                                   # heat.py reads its bricks module as `_BR`
        def __getattr__(self, name):
            return (lambda *a, **k: None) if name.startswith("touch") else getattr(B, name)
    monkeypatch.setattr(H, "_BR", _Silent())
    with pytest.raises(WA.WriterAuditError):
        w.flame(5, 5, 3, 50.0)
