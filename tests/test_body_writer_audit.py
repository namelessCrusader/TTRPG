"""Wave 16 (guards): EVERY WRITER OF AN EID OR OF `moving` CALLS `touch_body` ITSELF, ON LIVE SCENES.

The body claim (`persons._claim_bodies`) is cached on (matter epoch, body generation, who the arrays are, the people).
`bricks.touch_body` is the report of a writer of `eid` or `moving`. The lazy audit (`MARK1_AUDIT_LAZY=1`) compares
the cached claim with the full one at each look, so it misses a writer that forgot its report when some other
report moved the key in the same tick. This is the per-writer check of `tests/test_brick_writer_audit.py` for the
body family (`tests/writer_audit.py`, `install_body`): each writer in a scope that must have bumped the body
generation by its own code whenever it changed an eid or the `moving` mask; nested scopes, a covering touch of a
caller or of a callee that is itself a scope never excuses a writer.

  * the source lint: every function of src that writes `eid` or `moving` is in the table (or is named beyond
    the lint's sight), and calls `touch_body` in its own body;
  * the live scenes: the golden cases and scenes of the matter audit, run under the scopes;
  * coverage: each writer is seen to change an eid or the mask in some case or scene;
  * the mutation check: each writer's own `touch_body` skipped in turn, the first scene that drives it run
    again: the audit raises (the sceptic's three: things.stamp, things._give, fields.fill, and all the others).
"""
import ast
import glob
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import writer_audit as WA                           # noqa: E402
from test_brick_audit_dynamic import CASES          # noqa: E402
from test_brick_writer_audit import SCENES, _golden  # noqa: E402
from src.voxel import bricks as B                   # noqa: E402

# writers the lint cannot see: they write the arrays by NAME (`getattr(self, f)[idx] = v` over CARRIED, which has eid)
BEYOND_THE_LINT = [("voxel.bodies", "_lift"), ("voxel.bodies", "_put")]
_OWN = {"self", "w", "c", "world"}                  # (the world, as the writers call it; mpm.eid, bonds.eid are particles)


def _array_of(n):
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("ravel", "reshape", "view"):
        return _array_of(n.func.value)
    if isinstance(n, ast.Attribute) and n.attr in ("eid", "moving") and isinstance(n.value, ast.Name) \
            and n.value.id in _OWN:
        return n.attr
    return None


def _body_writers():
    """{(module path under src, function): [line]}: every function that assigns into the world's eid or moving
    (also through a local alias of it, `weid = getattr(w, "eid", None)`)."""
    got = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "src", "**", "*.py"), recursive=True)):
        mod = os.path.relpath(f, os.path.join(ROOT, "src"))[:-3].replace(os.sep, ".")
        for fn in ast.walk(ast.parse(open(f).read())):
            if not isinstance(fn, ast.FunctionDef):
                continue
            alias = {}
            for n in ast.walk(fn):
                if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
                    a, v = _array_of(n.value), n.value
                    if a is None and isinstance(v, ast.Call) and getattr(v.func, "id", "") == "getattr" \
                            and len(v.args) >= 2 and isinstance(v.args[1], ast.Constant) \
                            and v.args[1].value in ("eid", "moving"):
                        a = v.args[1].value
                    if a:
                        alias[n.targets[0].id] = a
            for n in ast.walk(fn):
                tg = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AugAssign) else []
                for t in tg:
                    if isinstance(t, ast.Subscript):
                        a = _array_of(t.value) or (alias.get(t.value.id) if isinstance(t.value, ast.Name) else None)
                        if a:
                            got.setdefault((mod, fn.name), []).append(n.lineno)
    return got


def _calls_touch_body(fn):
    for c in ast.walk(fn):
        if isinstance(c, ast.Call):
            f = c.func
            if (f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")) == "touch_body":
                return True
    return False


def _function(mod, name):
    tree = ast.parse(open(os.path.join(ROOT, "src", mod.replace(".", os.sep) + ".py")).read())
    return [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]


def test_the_scopes_are_the_writers_of_eid_and_moving_in_the_source():
    assert set(WA.BODY_WRITERS) == set(_body_writers()) | set(BEYOND_THE_LINT), \
        (sorted(set(_body_writers()) - set(WA.BODY_WRITERS)), sorted(set(WA.BODY_WRITERS) - set(_body_writers())))


def test_every_writer_of_eid_or_moving_calls_touch_body_in_its_own_body():
    bad = [k for k in WA.BODY_WRITERS if not all(_calls_touch_body(n) for n in _function(*k))]
    assert bad == [], "no touch_body in the body of: %s" % bad


@pytest.mark.parametrize("case", [c for c, _ in CASES])
def test_every_body_writer_reports_itself_on_a_live_case(case, monkeypatch):
    golden = _golden(monkeypatch)
    WA.install_body(monkeypatch)
    golden.CASES[case]()                            # a WriterAuditError is raised from inside
    assert sum(r[0] for r in WA.BODY_RESULT.values()) > 0, "no writer ran: this proves nothing"


@pytest.mark.parametrize("scene", sorted(SCENES))
def test_every_body_writer_reports_itself_in_a_scene(scene, monkeypatch):
    monkeypatch.setenv("PYTHONHASHSEED", os.environ.get("GOLDEN_HASHSEED", "0"))
    WA.install_body(monkeypatch)
    SCENES[scene]()
    assert sum(r[0] for r in WA.BODY_RESULT.values()) >= 0


# ── scenes for the body writers the cases and scenes above do not drive ──────────────────────────────────────
BODY_SCENES = {}


def _body_scene(fn):
    BODY_SCENES[fn.__name__[len("_scene_"):]] = fn
    return fn


@_body_scene
def _scene_stamped_fill_and_unmake():
    """`fields.fill` stamps a thing's matter and unstamps it where the fill empties a cell; `things._unmake`
    unstamps what dissolves."""
    from src.voxel.materials import AIR, STONE, WOOD
    from src.voxel.sim import World
    import numpy as np
    w = World(12, 12, 8, voxel_cm=10)
    w.fill(0, 12, 0, 12, 0, 1, STONE)
    e = w.register("crate")
    w._stamping = e
    w.fill(3, 7, 3, 7, 1, 3, WOOD)                   # (stamps)
    w._stamping = 0
    w.fill(3, 5, 3, 7, 1, 3, AIR)                    # (unstamps)
    mask = np.zeros(w.shape, bool)
    mask[5:7, 3:7, 1:3] = True
    w._unmake(mask, "dissolves")


@_body_scene
def _scene_hygiene_unstamps_a_cell_that_became_air():
    """`_law_identity`: a raw write emptied stamped cells; the hygiene pass clears the eids it left behind."""
    from src.voxel.materials import AIR, STONE, WOOD
    from src.voxel.sim import World
    w = World(12, 12, 8, voxel_cm=10)
    w.fill(0, 12, 0, 12, 0, 1, STONE)
    e = w.register("crate")
    w._stamping = e
    w.fill(3, 7, 3, 7, 1, 3, WOOD)
    w._stamping = 0
    w._law_identity()
    w.mat[4:6, 4:6, 1:3] = AIR
    w.smass[4:6, 4:6, 1:3] = 0.0
    B.touch_all(w, "matter")                          # (a raw write says where it wrote)
    w._law_identity()


@_body_scene
def _scene_a_thing_cut_in_two_gives_the_second_piece_an_eid():
    """`things._give` (through the identity pass): the bar is cut through the middle and the half that
    is not the heaviest becomes a thing of its own."""
    from src.voxel.materials import AIR, STONE, WOOD
    from src.voxel.sim import World
    w = World(14, 8, 6, voxel_cm=10)
    w.fill(0, 14, 0, 8, 0, 1, STONE)
    e = w.register("bar")
    w._stamping = e
    w.fill(2, 12, 3, 4, 1, 2, WOOD)
    w._stamping = 0
    w.step()
    w.fill(5, 6, 3, 4, 1, 2, AIR)
    for _ in range(3):
        w.step()


@_body_scene
def _scene_a_stamped_pane_shatters():
    """`support._shatter` of a cell of a thing: the shards carry the eid."""
    from src.voxel.materials import GLASS, STONE
    from src.voxel.sim import World
    w = World(14, 14, 10, voxel_cm=10)
    w.fill(0, 14, 0, 14, 0, 1, STONE)
    e = w.register("bottle")
    w._stamping = e
    w.fill(6, 8, 6, 8, 3, 5, GLASS)
    w._stamping = 0
    w._shatter(6, 6, 3, 1.0)


@_body_scene
def _scene_a_tool_that_is_a_thing_leaves_filings():
    """`edgewear._deposit`: the filings of a struck tool carry the tool's eid."""
    import numpy as np
    import test_edgewear as T
    from src.voxel import edgewear as EW
    from src.voxel.sim import World
    from src.voxel.materials import IRON, STONE
    w = World(20, 10, 20, voxel_cm=5)
    w.fill(0, 20, 0, 10, 0, 1, STONE)
    w.fill(10, 12, 4, 6, 1, 3, STONE)
    e = w.register("axe")
    w._stamping = e
    w.fill(5, 7, 4, 5, 1, 2, IRON, edge=T.AXE)
    w._stamping = 0
    b = w._launch(np.array([[5, 4, 1], [6, 4, 1]]), (0, 0, 0))
    T._hit(w, b, 50.0, 400)


@_body_scene
def _scene_two_promoted_things_rest():
    """`Matter.promote`, `_raster`, `unrasterize`, `_write_back`, `_hand` on stamped blocks."""
    import numpy as np
    from src.voxel.materials import STONE, WOOD
    from src.voxel.sim import World
    w = World(16, 12, 16)
    w.fill(0, 16, 0, 12, 0, 1, STONE)
    w.fill(5, 9, 4, 8, 1, 3, STONE)
    w.eid[5:9, 4:8, 1:3] = 7
    w.fill(6, 8, 5, 7, 8, 10, WOOD)
    w.eid[6:8, 5:7, 8:10] = 9
    B.touch_all(w, "matter")
    mt = w.matter
    mt.promote(np.argwhere(w.eid == 7))
    mt.promote(np.argwhere(w.eid == 9))
    for _ in range(40):
        w.step()
    mt.unrasterize()


@_body_scene
def _scene_a_burning_promoted_block_hands_cells_back():
    """`_write_back` / `_hand`: a promoted block of wood burns and the cells it empties go back to the lattice."""
    import numpy as np
    from src.voxel.materials import STONE, WOOD
    from src.voxel.sim import World
    w = World(20, 12, 16, voxel_cm=5)
    w.fill(0, 20, 0, 12, 0, 1, STONE)
    e = w.register("log")
    w._stamping = e
    w.fill(8, 10, 5, 7, 1, 3, WOOD)
    w._stamping = 0
    w.matter.promote(np.argwhere(w.mat == WOOD))
    for _ in range(15):
        w.step()
    C = w.heat_capacity()
    for p in np.argwhere(w.matter.drawn):
        w.E[tuple(p)] += 700.0 * C[tuple(p)]
    B.touch_all(w, "E")
    for _ in range(60):
        w.step()


@_body_scene
def _scene_a_promoted_iron_slab_melts_through():
    """`_write_back` and `_hand`: a drawn cell melts through, its particles go and the cell is handed to the
    lattice (the mask of the solver's cells and the thing's mark go with it)."""
    import numpy as np
    from src.voxel.materials import IRON, STONE
    from src.voxel.sim import World
    w = World(12, 12, 14, voxel_cm=5)
    w.fill(0, 12, 0, 12, 0, 1, STONE)
    e = w.register("slab")
    w._stamping = e
    w.fill(5, 7, 5, 7, 1, 2, IRON)
    w._stamping = 0
    w.matter.promote(np.argwhere(w.mat == IRON))
    for _ in range(5):
        w.step()
    d = w.matter.drawn.copy()
    w.E[d] = (2200.0 - 20.0) * w.heat_capacity()[d]
    B.touch_all(w, "E")
    for _ in range(30):
        w.step()


@_body_scene
def _scene_a_bonded_plank_is_promoted_and_dropped():
    """`Matter._promote_bonds` (a stamped plank) and the bonds' write-back."""
    import numpy as np
    from src.voxel.materials import STONE, WOOD
    from src.voxel.sim import World
    w = World(30, 12, 30, voxel_cm=5)
    w.fill(0, 30, 0, 12, 0, 1, STONE)
    e = w.register("plank")
    w._stamping = e
    w.fill(5, 21, 4, 8, 6, 7, WOOD)
    w._stamping = 0
    mt = w.matter
    mt._promote_bonds(np.argwhere(w.mat == WOOD), (0.0, 0.0, 0.0), "pane")
    for _ in range(40):
        w.step()


@_body_scene
def _scene_a_bonded_iron_plank_melts_through():
    """`Matter._hand` (the bonds' write-back): the members of a bonded plank that melt through hand their
    cells back to the lattice, taking the solver's mark and the thing's with them."""
    import numpy as np
    from src.voxel.materials import IRON, STONE
    from src.voxel.sim import World
    w = World(30, 12, 30, voxel_cm=5)
    w.fill(0, 30, 0, 12, 0, 1, STONE)
    e = w.register("plank")
    w._stamping = e
    w.fill(5, 21, 4, 8, 6, 7, IRON)
    w._stamping = 0
    mt = w.matter
    mt._promote_bonds(np.argwhere(w.mat == IRON), (0.0, 0.0, 0.0), "pane")
    for _ in range(4):
        w.step()
    d = mt.drawn.copy()
    w.E[d] = (2400.0 - 20.0) * w.heat_capacity()[d]
    B.touch_all(w, "E")
    for _ in range(40):
        w.step()


@pytest.mark.parametrize("scene", sorted(BODY_SCENES))
def test_every_body_writer_reports_itself_in_a_body_scene(scene, monkeypatch):
    monkeypatch.setenv("PYTHONHASHSEED", os.environ.get("GOLDEN_HASHSEED", "0"))
    WA.install_body(monkeypatch)
    BODY_SCENES[scene]()
    assert sum(r[0] for r in WA.BODY_RESULT.values()) > 0, "no writer ran: this proves nothing"


def _runs(golden):
    runs = [("case " + c, (lambda c=c: golden.CASES[c]())) for c, _ in CASES]
    runs += [("scene " + s, SCENES[s]) for s in sorted(SCENES)]
    runs += [("body scene " + s, BODY_SCENES[s]) for s in sorted(BODY_SCENES)]
    return runs


def _label(k):
    return "%s.%s" % (k[0].split(".")[-1], k[1])


def test_every_body_writer_changes_an_eid_or_the_mask_in_some_case_or_scene(monkeypatch):
    """The coverage: a writer that none of the runs makes change an eid or `moving` is not tested by them (a
    removed touch there would pass), so each must be seen to write."""
    golden = _golden(monkeypatch)
    seen = set()
    for _name, run in _runs(golden):
        with monkeypatch.context() as m:
            WA.install_body(m)
            run()
            seen |= {l for l, (_c, ch) in WA.BODY_RESULT.items() if ch}
    quiet = sorted(_label(k) for k in WA.BODY_WRITERS if _label(k) not in seen)
    assert quiet == [], "no case or scene makes these change an eid or moving: %s" % quiet


def _skip_body_touches_of(monkeypatch, fname):
    """Make every `touch_body` called straight from a function named `fname` do nothing (as if its lines were
    commented out). One made by anything else is untouched."""
    for n in ("touch_body",):                  # (every reader calls it as `_BR.touch_body`: the attribute is the seam)
        real = getattr(B, n)

        def mute(*a, _real=real, **k):
            if sys._getframe(1).f_code.co_name == fname:
                return None
            return _real(*a, **k)
        monkeypatch.setattr(B, n, mute)


def test_every_body_writer_is_caught_when_its_own_touch_body_is_skipped(monkeypatch):
    """THE PER-WRITER MUTATION CHECK for the body family (reply 15, the sceptic of slice 6). One pass finds, for
    each writer, the first run in which it changes an eid or the mask; then that run is made again with the
    `touch_body` calls made straight from the writer skipped, and the audit must raise for that writer. The
    sceptic's three (things.stamp, things._give, fields.fill) passed the suite with their touch removed because
    a covering touch elsewhere moved the key in the same tick."""
    golden = _golden(monkeypatch)
    first = {}
    for name, run in _runs(golden):
        with monkeypatch.context() as m:
            WA.install_body(m)
            run()
            for l, (_c, ch) in WA.BODY_RESULT.items():
                if ch and l not in first:
                    first[l] = (name, run)
    missed = []
    for k in WA.BODY_WRITERS:
        label = _label(k)
        name, run = first[label]
        with monkeypatch.context() as m:
            _skip_body_touches_of(m, k[1])
            WA.install_body(m)
            try:
                run()
            except WA.WriterAuditError as e:
                assert label in str(e), (label, str(e))
                continue
            missed.append("%s (in %s)" % (label, name))
    assert missed == [], "a writer's touch_body was skipped and the audit did not see it: %s" % missed


def test_a_covering_touch_does_not_excuse_a_body_writer(monkeypatch):
    """`stamp` without its own touch_body is a finding even when something else bumps the generation in the same
    scope: here a caller bumps it (a scope that is not the writer) before and after the call."""
    from src.voxel.materials import STONE
    from src.voxel.sim import World
    w = World(8, 8, 4, voxel_cm=10)
    w.fill(0, 8, 0, 8, 0, 1, STONE)
    e = w.register("slab")
    _skip_body_touches_of(monkeypatch, "stamp")
    WA.install_body(monkeypatch)
    B.touch_body(w)
    with pytest.raises(WA.WriterAuditError, match="things.stamp"):
        w.stamp(e, w.mat != 0)
    B.touch_body(w)
