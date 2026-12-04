"""Perf-seams slice 3: EVERY WRITER OF MATTER REPORTS WHAT IT TOUCHED TO THE BRICKS.

The matter-change lint (test_matter_change_lint.py) finds every function of src/voxel that writes mat, smass, fl or
fvol (and E). `fields._matter_refresh` looks only at the bricks whose matter version moved, so a writer of those four
arrays that does not report is a stale answer. This test reads each such function with ast and requires a call of
`touch`, `touch_cells`, `touch_index` or `touch_all` (the `bricks` module's names) in its body, or that the function
is named in REPORTED_BY with the function that reports for it, or in EXEMPT with a reason. A writer in ALLOWED that
forgets to report fails here; a writer that is not in ALLOWED fails the old lint.
"""
import ast
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_matter_change_lint as L      # noqa: E402

MATTER = {"smass", "fvol", "mat", "fl"}
TOUCH = {"touch", "touch_cells", "touch_index", "touch_all"}

# (module, function) -> why no touch is needed in this function's own body
EXEMPT = {
    ("gasflow", "_gf_flux_nb"): "`fl` is its OUTPUT flux scratch (a name clash with the fluid array), not the lattice",
    ("sim", "__init__"): "a new world has no brick state yet: `bricks.state` makes it at version 1, and the first "
                         "`_matter_refresh` builds its kept fields whole (`fresh`)",
}
# (module, function) -> the function that calls it and reports the box (checked to exist and to touch)
REPORTED_BY = {
    ("fluids", "_move"): ("_touch_wet_box", "_law_head"),            # the compiled sweeps and the head pass
    ("fluids", "_swap_layers"): ("_touch_wet_box",),
    ("fluids", "_sweep"): ("_touch_wet_box",),
    ("fluids", "_sweep_stop"): ("_touch_wet_box",),
    ("fluids", "_head"): ("_law_head",),
}


def _funcs():
    out = {}
    for f, src in L._sources().items():
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                out.setdefault((f[:-3], n.name), []).append(n)
    return out


def _touches(fn):
    for c in ast.walk(fn):
        if isinstance(c, ast.Call):
            f = c.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name in TOUCH:
                return True
    return False


def _matter_writers():
    srcs = L._sources()
    ks = L.kernel_names(srcs)
    got = {}
    for f, src in srcs.items():
        for row in L.scan(src, f, ks):
            if row[3] in MATTER and not (f[:-3] in L.SCENE_MODULES or f.startswith("scenes")):
                got.setdefault((f[:-3], row[1]), []).append(row)
    return got


def test_every_writer_of_matter_reports_its_box_to_the_bricks():
    funcs = _funcs()
    bad = []
    for key in sorted(_matter_writers()):
        if key[0] == L.GATE[:-3] or key in EXEMPT:
            continue
        via = REPORTED_BY.get(key)
        if via is not None:
            via = [(key[0], v) for v in via]               # (the reporter is in the same module)
            assert all(v in funcs for v in via), "%s: %s does not exist" % (key, via)
            ok = all(any(_touches(n) for n in funcs[v]) for v in via)
        else:
            ok = key in funcs and all(_touches(n) for n in funcs[key])
        if not ok:
            bad.append(key)
    assert not bad, "these write mat, smass, fl or fvol and report no box to the bricks: %s" % bad


def test_the_gate_reports_the_box_it_changed():
    funcs = _funcs()
    assert any(_touches(n) for n in funcs[("matterchange", "matter_change")])
