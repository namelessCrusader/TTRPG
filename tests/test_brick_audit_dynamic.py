"""Perf-seams slice 3 fix: THE BRICKS AGAINST A FULL SCAN, ON LIVE SCENES, AND THE TABLES THAT EXCUSE A WRITER.

`test_brick_reports` reads the source: it sees a writer that never reports, not one that reports on one path and
forgets on another. This runs scenes of the stepcheck set with the lazy audit on (`MARK1_AUDIT_LAZY=1`), where every
answer of `fields._matter_refresh` is also made the whole-lattice way and a difference raises `LazyMismatch`: a
writer that did not report its box, or a reader that trusts a stale brick, fails here in the normal suite.

The second half checks the two tables of `test_brick_reports`: every EXEMPT / REPORTED_BY entry names its reason,
points at functions that exist, and (for REPORTED_BY) the reporter really touches; an entry for a function that
writes matter and neither reports nor is justified fails.
"""
import ast
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import test_brick_reports as R                      # noqa: E402
import test_matter_change_lint as L                 # noqa: E402
from src.voxel import lazyaudit                     # noqa: E402

# (case, why it is here): fluids and burning, a melt and a freeze, acid, a wet world, a world with mixes, a body
CASES = [
    ("pond", "the fluid sweeps (fall, splash, settle)"),
    ("drop_test", "shatter and spill: the matter gate, set_mat, loose pieces"),
    ("torch_pillar", "burn, char, smoke and air: the fire writers"),
    ("forge", "melt, freeze, char"),
    ("acid_bath", "acid eats cells, fumes"),
    ("w13_wet_kettle", "the wet world: boil, vapour, wet mixes"),
    ("w13_brine_pot", "a world with mixes (looked at whole)"),
    ("arrow_trap", "bodies: wounds, loose pieces, a plate"),
    ("jumper", "a body in flight and landing"),
    ("w13_quench", "hot metal into water: freeze, boil, steam"),
    ("w13_sooty_room", "a sooty room: layers, deposits"),
    ("harvest_0", "a harvest world with minds (take, drop, build)"),
]


@pytest.mark.parametrize("case", [c for c, _ in CASES])
def test_the_bricks_agree_with_a_full_scan_on_a_live_scene(case, monkeypatch):
    # tools/golden.py re-execs the whole process unless PYTHONHASHSEED is its seed: that would kill a pytest
    # worker. Only the cases are wanted here (no digest is compared), so the import says the seed is set.
    monkeypatch.setenv("PYTHONHASHSEED", os.environ.get("GOLDEN_HASHSEED", "0"))
    import golden
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")

    class _Quiet:                                      # (the proof cases hand each tick to a recorder)
        def __getattr__(self, _):
            return lambda *a, **k: None
    monkeypatch.setattr(golden, "REC", _Quiet())
    before = lazyaudit.COUNTS.get("matter_bricks", 0)
    golden.CASES[case]()                              # a LazyMismatch is raised from inside
    assert lazyaudit.COUNTS.get("matter_bricks", 0) > before, "the audit never ran: this proves nothing"


# ── the tables that excuse a writer ────────────────────────────────────────────────────────────────────────
def _table_problems(exempt, reported_by):
    funcs = R._funcs()
    writers = R._matter_writers()
    bad = []
    for key, why in exempt.items():
        if not (isinstance(why, str) and len(why) > 20):
            bad.append((key, "EXEMPT needs a reason"))
        if key not in funcs:
            bad.append((key, "EXEMPT names a function that does not exist"))
        elif key in writers and any(R._touches(n) for n in funcs[key]):
            bad.append((key, "EXEMPT but it reports: drop the entry"))
    for key, via in reported_by.items():
        if key not in funcs or key not in writers:
            bad.append((key, "REPORTED_BY names no function that writes matter"))
            continue
        if not via:
            bad.append((key, "REPORTED_BY needs a reporter"))
        for v in via:
            if (key[0], v) not in funcs or not all(R._touches(n) for n in funcs[(key[0], v)]):
                bad.append((key, "reporter %s does not exist or does not touch" % v))
        roots = _roots(funcs, key)
        if not roots:
            bad.append((key, "nothing calls it"))
        for r in roots:
            if not _reports(funcs, r):
                bad.append((key, "its caller %s (a root of the call chain) reports no box" % (r,)))
        callees = {(key[0], nm) for c in _chain(funcs, key) for n in funcs[c] for nm in _called_names(n)}
        if not {(key[0], v) for v in via} <= _chain(funcs, key) | roots | callees:
            bad.append((key, "the named reporters %s are not on its call chain" % (via,)))
    return bad


def test_every_exempt_and_reported_by_entry_is_justified():
    assert _table_problems(R.EXEMPT, R.REPORTED_BY) == []


def _called_names(fn):
    out = set()
    for c in ast.walk(fn):
        if isinstance(c, ast.Call):
            f = c.func
            out.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""))
    return out


def _callers(funcs, key):
    return {k for k, ns in funcs.items() if k[0] == key[0] and k != key and any(key[1] in _called_names(n) for n in ns)}


def _chain(funcs, key):
    """Every function of the module that reaches `key` through calls."""
    seen, todo = set(), [key]
    while todo:
        for c in _callers(funcs, todo.pop()):
            if c not in seen:
                seen.add(c)
                todo.append(c)
    return seen


def _roots(funcs, key):
    """The top of the call chains into `key`: the callers that are not themselves callers of another link."""
    chain = _chain(funcs, key)
    return {c for c in chain if not (_callers(funcs, c) & chain) and not _callers(funcs, c)}


def _reports(funcs, k):
    """Does this function touch the bricks, directly or through one helper of its module that does?"""
    for n in funcs[k]:
        if R._touches(n):
            return True
        for name in _called_names(n):
            if any(R._touches(m) for m in funcs.get((k[0], name), [])):
                return True
    return False


def test_the_table_check_bites():
    """Mutations of the tables, on the real sources: each one must be found."""
    ex, rb = dict(R.EXEMPT), dict(R.REPORTED_BY)
    assert _table_problems({**ex, ("fluids", "_move_fluid"): "short"}, rb), "a reason-less EXEMPT passes"
    assert _table_problems({**ex, ("fluids", "no_such_fn"): "a long enough reason but no such function"}, rb)
    assert _table_problems({**ex, ("matterchange", "matter_change"): "a long enough reason, but it reports"}, rb), \
        "an EXEMPT entry for a function that reports passes"
    assert _table_problems(ex, {**rb, ("fluids", "_move"): ("_swap_layers",)}), "a reporter that does not touch passes"
    assert _table_problems(ex, {**rb, ("fluids", "_move"): ("_no_such",)}), "a reporter that does not exist passes"
    assert _table_problems(ex, {**rb, ("fluids", "_law_flow"): ("_touch_wet_box",)}), \
        "an entry for a function that is no writer passes"
    # a writer that reports on one path only: its name is not in the touch set of the writer's own body
    funcs = R._funcs()
    assert not all(R._touches(n) for n in funcs[("fluids", "_swap_layers")])
