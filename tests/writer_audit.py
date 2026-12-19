"""PER-WRITER AUDIT OF THE BRICK REPORTS (wave 16, wcheck; closes the gap of slice 3).

`MARK1_AUDIT_LAZY=1` compares the bricks with a full scan at each look. That cannot tell WHICH writer forgot to
report when another report covers its cells (the settling sweep reports one box round every wet cell, and that
box masks a `_move_fluid` that reports nothing). This audit asks each writer by itself.

How: every matter writer (and the hosts of the compiled kernels that report afterwards) is wrapped in a SCOPE.
A scope keeps a copy of the four matter arrays (mat, smass, fl, fvol) and the matter versions of the bricks.
When it ends, the cells whose BITS changed inside it are found, and the bricks of those cells must each have
had their matter version bumped inside it, by the scope's own code (or a helper it called). Scopes nest: when a
writer calls another writer, the parent is closed up to that moment, the child is checked on its own, and the
parent goes on from the arrays the child left, so a cell is charged to the one scope that wrote it and a touch
is credited to the one scope that made it. A covering touch made by a caller, or by a callee that is itself a
scope, therefore never excuses a writer. A BARRIER scope absorbs changes and touches without checking (the
soak law is called from the sweep host and calls writers of its own, each with its scope).

Use: `install(monkeypatch)` before running a scene, `RESULT` says what each scope saw.
"""
import sys

import numpy as np

from src.voxel import bricks as B

# (module, function): matter writers that report their own box (tests/test_brick_reports.py lists them all)
# plus the hosts of the compiled kernels, which report after the kernel returns (REPORTED_BY there)
WRITERS = [
    ("edgewear", "_deposit"), ("fields", "_fluid_commit"), ("fields", "set_fluid"), ("fields", "set_solid"),
    ("fluids", "_deposit_drop"), ("fluids", "_fly_drops"), ("fluids", "_move_fluid"), ("fluids", "_move_mixed"),
    ("fluids", "_splash"), ("heat", "_burn_oil"), ("heat", "_burn_solid_apply"), ("heat", "_law_skin_water"), ("heatmix", "_clear_fluid"),
    ("heatmix", "_store_fvol"), ("matlaws", "spall_pass"), ("matterchange", "matter_change"),
    ("reactions", "_edit_lump"), ("support", "_shatter"), ("things", "_unmake_at_rest"),
    ("wetmix", "_apply_face"), ("wetmix", "_ice_level"), ("wetmix", "_law_boil"), ("wetmix", "_surface_sinks"),
    ("woodwater", "_law_wood_pools"),
]
# writers the lint cannot see (they write the arrays by NAME, `getattr(self, f)[idx] = v`, over the carried fields);
# found by the whole-scan audit, scoped here too
BEYOND_THE_LINT = [("bodies", "_lift"), ("bodies", "_put")]
# the compiled writers (_move, _swap_layers, _sweep, _sweep_stop, _head) cannot be wrapped from Python (they
# run inside compiled code); the Python functions that call them and then report are scopes instead
HOSTS = [("fluids", "_flow_compiled"), ("fluids", "_sweep_mixed"), ("fluids", "_law_head")]
BARRIERS = [("fluids", "_law_soak")]


class WriterAuditError(AssertionError):
    """A scope changed matter in bricks it did not report itself."""


RESULT = {}          # "module.function" -> [calls, calls that changed matter]
_STACK = {}          # id(world) -> [scope, ...]


def _bits(a):
    a = np.ascontiguousarray(a)
    return a if a.dtype.kind in "iub" else a.view({2: np.int16, 4: np.int32, 8: np.int64}[a.dtype.itemsize])


_ARR = {"matter": lambda w: w._matter_arrays(), "E": lambda w: (w.E,),
        "gas": lambda w: tuple(a for a in (w.o2,) if a is not None)}
FAMILY = "matter"      # the brick family the scopes check; "E" for the energy audit (`install(..., family="E")`)
ARRAYS = lambda w: w._matter_arrays()


def _snap(w):
    return tuple(a.copy() for a in ARRAYS(w)), B.state(w).ver[FAMILY].copy()


class _Scope:
    __slots__ = ("name", "w", "barrier", "base", "ver", "changed", "reported")

    def __init__(self, name, w, barrier, snap):
        self.name, self.w, self.barrier = name, w, barrier
        self.base, self.ver = snap
        g = B.state(w).grid
        self.changed = np.zeros(g, bool)
        self.reported = np.zeros(g, bool)

    def fold(self, snap):
        """Charge this scope with what changed and what was reported since its last baseline."""
        arrs, ver = snap
        mask = None
        for a, b in zip(arrs, self.base):
            d = _bits(a) != _bits(b)
            mask = d if mask is None else (mask | d)
        flags = np.zeros(self.changed.shape, bool)
        if mask.any():
            B._mask_bricks(np.ascontiguousarray(mask), flags)
        self.changed |= flags
        self.reported |= ver != self.ver
        self.base, self.ver = arrs, ver


def _world(args):
    for a in args[:2]:
        if hasattr(a, "_matter_arrays") and hasattr(a, "shape"):
            return a
        w = getattr(a, "w", None)                  # a view of a world (reactions.LumpView)
        if hasattr(w, "_matter_arrays") and hasattr(w, "shape"):
            return w
    return None


def _wrap(fn, label, barrier):
    def scoped(*args, **kw):
        w = _world(args)
        if w is None or not hasattr(w, "fvol"):
            return fn(*args, **kw)
        st = _STACK.setdefault(id(w), [])
        cur = _snap(w)
        if st:
            st[-1].fold(cur)                         # the parent is closed up to here
        sc = _Scope(label, w, barrier, cur)
        st.append(sc)
        ok = False
        try:
            r = fn(*args, **kw)
            ok = True
        finally:
            st.pop()
            if not ok:
                if st:
                    st[-1].base, st[-1].ver = _snap(w)
        end = _snap(w)
        sc.fold(end)
        if st:
            st[-1].base, st[-1].ver = end            # the parent goes on from what the child left
        row = RESULT.setdefault(label, [0, 0])
        row[0] += 1
        if sc.changed.any():
            row[1] += 1
        if not barrier:
            lost = sc.changed & ~sc.reported
            if lost.any():
                cells = np.argwhere(lost)[:6].tolist()
                raise WriterAuditError(
                    "%s changed %s in %d brick(s) it did not report itself (first bricks %s): a covering "
                    "touch elsewhere would hide this from the whole-scan audit" % (label, FAMILY, int(lost.sum()), cells))
        return r
    scoped.__wrapped__ = fn
    scoped.__name__ = getattr(fn, "__name__", label)
    return scoped


def _targets(table):
    """(owner, attribute, function, label) for every module-level function or class method named."""
    import importlib
    out = []
    for mod, name in table:
        m = importlib.import_module("src.voxel." + mod)
        found = False
        if callable(getattr(m, name, None)) and getattr(getattr(m, name), "__module__", None) == m.__name__ \
                and not isinstance(getattr(m, name), type):
            out.append((m, name, getattr(m, name), "%s.%s" % (mod, name)))
            found = True
        for v in list(vars(m).values()):
            if isinstance(v, type) and v.__module__ == m.__name__ and name in v.__dict__:
                f = v.__dict__[name]
                if callable(f):
                    out.append((v, name, f, "%s.%s" % (mod, name)))
                    found = True
        # the lazy laws (lazylaws.py) put their own wrapper on the World class, which calls the original it
        # captured, not the attribute of the mixin: the scope goes round that wrapper too
        from src.voxel.sim import World
        if name in World.__dict__ and callable(World.__dict__[name]) \
                and all(o is not World for o, a, f, l in out if a == name):
            out.append((World, name, World.__dict__[name], "%s.%s" % (mod, name)))
        if not found:
            raise LookupError("no function %s in module %s" % (name, mod))
    return out


def install(monkeypatch, writers=None, family="matter"):
    """Wrap every writer, host and barrier. Module-level functions are replaced wherever a module
    holds a reference (`from .x import f`); methods are replaced on their class."""
    RESULT.clear()
    _STACK.clear()
    monkeypatch.setattr(sys.modules[__name__], "FAMILY", family)
    monkeypatch.setattr(sys.modules[__name__], "ARRAYS",
                        _ARR[family])
    wanted = WRITERS + BEYOND_THE_LINT + HOSTS if writers is None else writers
    mods = [m for k, m in list(sys.modules.items()) if k.startswith("src.") and m is not None]
    for table, barrier in ((wanted, False), (BARRIERS, True)):
        for owner, attr, fn, label in _targets(table):
            new = _wrap(fn, label, barrier)
            if isinstance(owner, type):
                monkeypatch.setattr(owner, attr, new)
            else:
                for m in mods:
                    for k, v in list(vars(m).items()):
                        if v is fn:
                            monkeypatch.setattr(m, k, new)


def install_scopes(monkeypatch, names, family):
    """Wrap each named method of the World's classes (every class in its MRO that defines it) in a scope of
    `family`; `names` may be a predicate on the method name. Used by the energy audit, whose writers are the
    laws and their helpers (the lint cannot see every aliased write)."""
    from src.voxel.sim import World
    RESULT.clear()
    _STACK.clear()
    monkeypatch.setattr(sys.modules[__name__], "FAMILY", family)
    monkeypatch.setattr(sys.modules[__name__], "ARRAYS",
                        _ARR[family])
    pred = names if callable(names) else (lambda n: n in names)
    seen = set()
    for cls in World.__mro__:
        for n, f in list(cls.__dict__.items()):
            if callable(f) and not isinstance(f, (type, staticmethod, classmethod)) and pred(n) and (cls, n) not in seen:
                seen.add((cls, n))
                monkeypatch.setattr(cls, n, _wrap(f, "%s.%s" % (cls.__name__, n), False))


# ── the BODY family (wave 16, guards): every writer of `eid` or `moving` bumps the body generation itself ─────
# The body claim (`persons._claim_bodies`) is cached on (matter epoch, body generation, arrays, people). A writer
# of an eid or of the `moving` mask that does not call `bricks.touch_body` serves a stale claim whenever the
# matter epoch did not move with it. The scope is the one of the matter audit (nested, a callee that is a scope
# takes its own writes and its own touches, a covering touch of a caller or callee never excuses a writer),
# over the two arrays and the generation counter instead of the four matter arrays and the brick versions.
BODY_WRITERS = [
    ("voxel.bodies", "_lift"), ("voxel.bodies", "_put"),
    ("voxel.edgewear", "_deposit"), ("voxel.fields", "fill"), ("voxel.support", "_shatter"),
    ("voxel.things", "stamp"), ("voxel.things", "_unmake"), ("voxel.things", "_law_identity"),
    ("voxel.things", "_give"),
    ("mpm.matter", "promote"), ("mpm.matter", "_promote_bonds"), ("mpm.matter", "unrasterize"),
    ("mpm.matter", "_write_back"), ("mpm.matter", "_hand"), ("mpm.matter", "_raster"),
]
BODY_RESULT = {}       # "module.function" -> [calls, calls that changed an eid or moving]
_BSTACK = {}


class _BodyScope:
    __slots__ = ("name", "w", "base", "gen", "changed", "touched")

    def __init__(self, name, w, snap):
        self.name, self.w = name, w
        self.base, self.gen = snap
        self.changed = self.touched = False

    def fold(self, snap):
        arrs, gen = snap
        if any(not np.array_equal(_bits(a), _bits(b)) for a, b in zip(arrs, self.base)):
            self.changed = True
        if gen != self.gen:
            self.touched = True
        self.base, self.gen = arrs, gen


def _bsnap(w):
    return (w.eid.copy(), w.moving.copy()), B.state(w).body_gen


def _bwrap(fn, label):
    def scoped(*args, **kw):
        w = _world(args)
        if w is None or not hasattr(w, "eid"):
            return fn(*args, **kw)
        st = _BSTACK.setdefault(id(w), [])
        cur = _bsnap(w)
        if st:
            st[-1].fold(cur)
        sc = _BodyScope(label, w, cur)
        st.append(sc)
        ok = False
        try:
            r = fn(*args, **kw)
            ok = True
        finally:
            st.pop()
            if not ok and st:
                st[-1].base, st[-1].gen = _bsnap(w)
        end = _bsnap(w)
        sc.fold(end)
        if st:
            st[-1].base, st[-1].gen = end
        row = BODY_RESULT.setdefault(label, [0, 0])
        row[0] += 1
        row[1] += bool(sc.changed)
        if sc.changed and not sc.touched:
            raise WriterAuditError("%s changed an eid or the moving mask and did not call touch_body itself: a "
                                   "covering touch elsewhere would hide this from the whole-scan audit" % label)
        return r
    scoped.__wrapped__ = fn
    scoped.__name__ = getattr(fn, "__name__", label)
    return scoped


def install_body(monkeypatch, writers=None):
    """Wrap every body writer in a scope (methods, on each class of its module that defines them)."""
    import importlib
    BODY_RESULT.clear()
    _BSTACK.clear()
    from src.voxel.sim import World
    for mod, name in (BODY_WRITERS if writers is None else writers):
        m = importlib.import_module("src." + mod)
        label = "%s.%s" % (mod.split(".")[-1], name)
        found = False
        fn = getattr(m, name, None)
        if callable(fn) and getattr(fn, "__module__", None) == m.__name__ and not isinstance(fn, type):
            new = _bwrap(fn, label)                   # (a module-level function: replaced wherever it is held)
            for mm in [x for k, x in list(sys.modules.items()) if k.startswith("src.") and x is not None]:
                for k, v in list(vars(mm).items()):
                    if v is fn:
                        monkeypatch.setattr(mm, k, new)
            found = True
        for v in list(vars(m).values()):
            if isinstance(v, type) and v.__module__ == m.__name__ and name in v.__dict__ \
                    and callable(v.__dict__[name]):
                monkeypatch.setattr(v, name, _bwrap(v.__dict__[name], label))
                found = True
        if name in World.__dict__ and callable(World.__dict__[name]):     # (the lazy laws' wrapper on World)
            monkeypatch.setattr(World, name, _bwrap(World.__dict__[name], label))
        if not found:
            raise LookupError("no method %s in module %s" % (name, mod))
