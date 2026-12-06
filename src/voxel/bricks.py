"""BRICKS (perf-seams design section 2, slice 2): version counters and an occupancy
bitmap over 16 x 16 x 16 cell bricks. NO READER USES THIS YET, so every golden is
untouched; later slices make writers call `touch` and readers look only where the
versions moved.

Rule for every later reader: bricks decide WHERE to look, never HOW to sum. A box a
writer reports may be bigger than what it changed (that costs recompute, never
correctness); a box that is too small is the only way to break exactness.

The state lives in a weak dictionary beside the world (like `lazymemo`), so it is no
part of what golden compares or a snapshot saves; a restored world starts with fresh
counters, and its readers must treat "no Bricks yet" as "everything dirty".

Families: "matter" (mat, smass, fl, fvol, scomp, fcomp), "E" (E, skin), "gas"
(o2, smoke, pressure stores). A box is (x0, x1, y0, y1, z0, z1), half open, in cells.
"""
import weakref

import numpy as np

from .kernels import njit

BRICK = 16
FAMILIES = ("matter", "E", "gas")

_BR = weakref.WeakKeyDictionary()


def _nb(n):
    return (n + BRICK - 1) // BRICK


class Bricks:
    __slots__ = ("shape", "grid", "ver", "epoch", "occ_ver", "occ_has", "occ_lo", "occ_hi",
                 "occ_src", "occ_rest", "occ_epoch", "occ_box",
                 "fv_ver", "fv_has", "fv_src", "fv_epoch", "o2_ver", "o2_lo", "o2_hi", "o2_nan", "o2_src",
                 "o2_epoch", "o2_all", "body_gen", "claim")

    def __init__(self, shape):
        self.shape = tuple(int(s) for s in shape)
        self.grid = tuple(_nb(s) for s in self.shape)
        # versions start at 1: a reader's "last seen" of 0 means "never looked", always dirty
        self.ver = {f: np.ones(self.grid, np.uint32) for f in FAMILIES}
        # one counter per family, bumped by every touch: "has anything been reported since I last
        # looked" is then one integer compare, not a pass over the brick grid
        self.epoch = {f: 1 for f in FAMILIES}
        # occupancy of E: the version of ver["E"] it was computed at (0 = never), whether the
        # brick holds a non-rest cell, and the lo / hi corner (cells, inclusive) of those cells
        self.occ_ver = np.zeros(self.grid, np.uint32)
        self.occ_has = np.zeros(self.grid, bool)
        self.occ_lo = np.zeros(self.grid + (3,), np.int32)
        self.occ_hi = np.full(self.grid + (3,), -1, np.int32)
        self.occ_src = None          # (weakref, shape, dtype) of the E the occupancy was computed from
        self.occ_rest = None         # what `rest` was then: ('s', bytes) for a scalar, ('a', copy) for an array
        self.occ_epoch = 0           # the E epoch it was last brought up to (0 = never)
        self.occ_box = None          # the merged box of the occupied bricks, kept until the next refresh
        # fluid volume: whether each brick holds a non-zero fvol, at the matter version it was read at
        self.fv_ver = np.zeros(self.grid, np.uint32)
        self.fv_has = np.zeros(self.grid, bool)
        self.fv_src = None
        self.fv_epoch = 0
        # oxygen: each brick's min and max (a NaN is flagged, not folded), at the gas version it was read at
        self.o2_ver = np.zeros(self.grid, np.uint32)
        self.o2_lo = np.zeros(self.grid, np.float32)
        self.o2_hi = np.zeros(self.grid, np.float32)
        self.o2_nan = np.zeros(self.grid, bool)
        self.o2_src = None
        self.o2_epoch = 0
        self.o2_all = None           # (lo, hi) of the whole array, kept until the next refresh
        # the body claim (perf-seams slice 6): `body_gen` moves when a writer stamps an eid or moves the particle
        # solver's `moving` mask (what `mat` alone does not say); `claim` is (key, payload) of the last claim
        self.body_gen = 0
        self.claim = None

    @property
    def n(self):
        return int(np.prod(self.grid))


def get(w):
    """The Bricks of a world, or None if it never had any."""
    return _BR.get(w)


def state(w):
    b = _BR.get(w)
    if b is None or b.shape != tuple(w.shape):
        b = _BR[w] = Bricks(w.shape)
    return b


def _slices(b, box):
    """Brick index ranges the half-open cell box overlaps, or None if it is empty."""
    r = []
    for ax in range(3):
        lo = max(int(box[2 * ax]), 0)
        hi = min(int(box[2 * ax + 1]), b.shape[ax])
        if hi <= lo:
            return None
        r.append(slice(lo // BRICK, (hi - 1) // BRICK + 1))
    return tuple(r)


def _fams(fam):
    return (fam,) if isinstance(fam, str) else fam


def touch(w, fam, box):
    """Bump the version of every brick the box overlaps. O(bricks in box). `fam` is a family or a
    tuple of families (a writer that moves heat WITH matter reports both)."""
    b = state(w)
    s = _slices(b, box)
    if s is not None:
        for f in _fams(fam):
            b.ver[f][s] += np.uint32(1)
            b.epoch[f] += 1


def touch_cells(w, fam, flat_idx):
    """Bump the bricks of the cells at these flat (C-order) indices, once each."""
    idx = np.asarray(flat_idx, np.int64).ravel()
    if idx.size == 0:
        return
    b = state(w)
    x, y, z = np.unravel_index(idx, b.shape)
    g = b.grid
    key = np.unique(((x // BRICK) * g[1] + (y // BRICK)) * g[2] + (z // BRICK))
    for f in _fams(fam):
        b.ver[f].reshape(-1)[key] += np.uint32(1)
        b.epoch[f] += 1


def touch_all(w, fam=None):
    """Bump every brick (a family, or all): __init__, snapshot restore, a rebind of an array."""
    b = state(w)
    fams = FAMILIES if fam is None else _fams(fam)
    for f in fams:
        b.ver[f] += np.uint32(1)
        b.epoch[f] += 1
    if "matter" in fams:
        b.body_gen += 1          # a raw scene write may have stamped an eid or set `moving` too


def touch_body(w):
    """An eid was stamped or unstamped, or the `moving` mask changed, somewhere: the body claim
    (`persons._claim_bodies`) reads both and the matter families do not carry them."""
    state(w).body_gen += 1


class _Who:
    """Who an array is, comparable by `==` (a bare weakref compares its referents, and two arrays do not
    compare to a bool): the same live array of the same shape and dtype. A dead one equals nothing."""
    __slots__ = ("ref", "shape", "dtype")
    __hash__ = None

    def __init__(self, a):
        self.ref, self.shape, self.dtype = weakref.ref(a), a.shape, a.dtype.str

    def __eq__(self, o):
        r = self.ref()
        return isinstance(o, _Who) and r is not None and r is o.ref() \
            and self.shape == o.shape and self.dtype == o.dtype


def claim_key(w):
    """What a body claim is a function of, besides the people: (matter epoch, body generation, who the
    three arrays it reads are). Equal keys and equal people: the same claim. The arrays are known by a weak
    reference with shape and dtype, never by `id` (an address is handed to a new array once the old one is
    freed: reply 15, catch 1; the same hazard `_ident` closes for the occupancy)."""
    b = state(w)
    return (b.epoch["matter"], b.body_gen, _Who(w.mat), _Who(w.eid), _Who(w.moving))


def box_version(w, fam, box):
    """The largest version among the bricks the box overlaps (0 for an empty box)."""
    b = state(w)
    s = _slices(b, box)
    return 0 if s is None else int(b.ver[fam][s].max())


def dirty(w, fam, seen):
    """Bool grid: bricks whose version differs from `seen` (an array kept by the reader;
    None means the reader never looked, so everything is dirty)."""
    v = state(w).ver[fam]
    return np.ones(v.shape, bool) if seen is None else v != seen


@njit(cache=True)
def _occ_nb(E, rest, bidx, has, lo, hi):
    """For each listed brick of E: whether it holds a cell that is not `rest`, and the lo / hi corner (cells,
    inclusive) of those cells. `!=` is the numpy one (a NaN is not at rest). One pass over just those bricks."""
    nx, ny, nz = E.shape
    for n in range(bidx.shape[0]):
        x0 = bidx[n, 0] * 16
        y0 = bidx[n, 1] * 16
        z0 = bidx[n, 2] * 16
        h = False
        lx = ly = lz = 1 << 30
        hx = hy = hz = -1
        for x in range(x0, min(x0 + 16, nx)):
            for y in range(y0, min(y0 + 16, ny)):
                for z in range(z0, min(z0 + 16, nz)):
                    if E[x, y, z] != rest:
                        h = True
                        if x < lx:
                            lx = x
                        if x > hx:
                            hx = x
                        if y < ly:
                            ly = y
                        if y > hy:
                            hy = y
                        if z < lz:
                            lz = z
                        if z > hz:
                            hz = z
        has[n] = h
        if h:
            lo[n, 0] = lx
            lo[n, 1] = ly
            lo[n, 2] = lz
            hi[n, 0] = hx
            hi[n, 1] = hy
            hi[n, 2] = hz
        else:
            lo[n, :] = 0
            hi[n, :] = -1


@njit(cache=True)
def _occ_arr_nb(E, rest, bidx, has, lo, hi):
    """`_occ_nb` for a rest that is an array shaped like E (a world with a climate: every cell has its own
    rest). The same `!=` (numpy's: a NaN is not at rest), one pass over just the listed bricks."""
    nx, ny, nz = E.shape
    for n in range(bidx.shape[0]):
        x0 = bidx[n, 0] * 16
        y0 = bidx[n, 1] * 16
        z0 = bidx[n, 2] * 16
        h = False
        lx = ly = lz = 1 << 30
        hx = hy = hz = -1
        for x in range(x0, min(x0 + 16, nx)):
            for y in range(y0, min(y0 + 16, ny)):
                for z in range(z0, min(z0 + 16, nz)):
                    if E[x, y, z] != rest[x, y, z]:
                        h = True
                        if x < lx:
                            lx = x
                        if x > hx:
                            hx = x
                        if y < ly:
                            ly = y
                        if y > hy:
                            hy = y
                        if z < lz:
                            lz = z
                        if z > hz:
                            hz = z
        has[n] = h
        if h:
            lo[n, 0] = lx
            lo[n, 1] = ly
            lo[n, 2] = lz
            hi[n, 0] = hx
            hi[n, 1] = hy
            hi[n, 2] = hz
        else:
            lo[n, :] = 0
            hi[n, :] = -1


def _ident(a):
    """Who an array is: a weak reference (an address alone can be handed to a new array once the old one
    is freed, the allocator hazard fixed in outside_world._env_refresh), its shape and its dtype."""
    return (weakref.ref(a), a.shape, a.dtype.str)


def _same_ident(src, a):
    return src is not None and src[0]() is a and src[1] == a.shape and src[2] == a.dtype.str


def _rest_key(rest):
    if isinstance(rest, np.ndarray) and rest.ndim == 3:
        if not rest.flags.writeable:                       # a rest nobody can write to is who it is, not what it holds:
            return ("r", _ident(rest))                     # (the climate's rest energy, made once and kept)
        return ("a", rest.copy())
    return ("s", np.float64(rest).tobytes())


def _same_rest(old, rest):
    if old is None:
        return False
    if isinstance(rest, np.ndarray) and rest.ndim == 3:
        if not rest.flags.writeable:
            return old[0] == "r" and _same_ident(old[1], rest)
        return old[0] == "a" and old[1].shape == rest.shape and bool(np.array_equal(old[1], rest, equal_nan=True))
    return old == ("s", np.float64(rest).tobytes())


def refresh_occ_E(w, rest=0.0):
    """Recompute the occupancy of the bricks whose E version moved since it was last
    computed, from the real E array (exact by construction). `rest` is the settled E
    (scalar, or an array shaped like E). Returns the number of bricks recomputed.

    A rebound E (another buffer, shape or dtype) makes every brick stale: the occupancy
    remembers which array it was computed from."""
    b = state(w)
    E = w.E
    if not _same_ident(b.occ_src, E) or not _same_rest(b.occ_rest, rest):
        b.occ_src = _ident(E)
        b.occ_rest = _rest_key(rest)
        b.occ_ver[...] = 0
        b.occ_epoch = 0
    if b.occ_epoch == b.epoch["E"]:
        return 0
    todo = np.argwhere(b.occ_ver != b.ver["E"])
    if len(todo):
        if isinstance(rest, np.ndarray) and rest.ndim == 3 and rest.shape == E.shape:   # a per-cell rest: its own kernel
            bidx = np.ascontiguousarray(todo, np.int64)
            has = np.zeros(len(bidx), bool)
            lo = np.zeros((len(bidx), 3), np.int32)
            hi = np.zeros((len(bidx), 3), np.int32)
            _occ_arr_nb(E, rest, bidx, has, lo, hi)
            t = (bidx[:, 0], bidx[:, 1], bidx[:, 2])
            b.occ_has[t] = has
            b.occ_lo[t] = lo
            b.occ_hi[t] = hi
        elif isinstance(rest, np.ndarray) and rest.ndim == 3:     # (a rest of another shape: the plain path)
            for bx, by, bz in todo:
                lo = (bx * BRICK, by * BRICK, bz * BRICK)
                sl = tuple(slice(lo[a], min(lo[a] + BRICK, b.shape[a])) for a in range(3))
                nz = np.argwhere(E[sl] != rest[sl])
                i = (bx, by, bz)
                if len(nz):
                    b.occ_has[i] = True
                    b.occ_lo[i] = nz.min(0) + lo
                    b.occ_hi[i] = nz.max(0) + lo
                else:
                    b.occ_has[i] = False
                    b.occ_lo[i] = 0
                    b.occ_hi[i] = -1
        else:
            bidx = np.ascontiguousarray(todo, np.int64)
            has = np.zeros(len(bidx), bool)
            lo = np.zeros((len(bidx), 3), np.int32)
            hi = np.zeros((len(bidx), 3), np.int32)
            _occ_nb(E, E.dtype.type(rest), bidx, has, lo, hi)
            t = (bidx[:, 0], bidx[:, 1], bidx[:, 2])
            b.occ_has[t] = has
            b.occ_lo[t] = lo
            b.occ_hi[t] = hi
        t = (todo[:, 0], todo[:, 1], todo[:, 2])
        b.occ_ver[t] = b.ver["E"][t]
        b.occ_box = None
    b.occ_epoch = b.epoch["E"]
    return len(todo)


def occupied(w, rest=0.0):
    """The bricks (an n x 3 int array of brick indices) that hold a cell of E that is not `rest`."""
    refresh_occ_E(w, rest)
    return np.argwhere(state(w).occ_has)


def any_E(w, rest=0.0):
    """True if any cell of E differs from rest."""
    refresh_occ_E(w, rest)
    return bool(state(w).occ_has.any())


def nz_box(w, pad=0, rest=0.0):
    """The exact box of non-rest E cells grown by `pad`, as three slices (the shape
    `_nz_window` returns), or None if every cell is at rest."""
    refresh_occ_E(w, rest)
    b = state(w)
    if b.occ_box is None:
        if b.occ_has.any():
            b.occ_box = (b.occ_lo[b.occ_has].min(0), b.occ_hi[b.occ_has].max(0))
        else:
            b.occ_box = ()
    if not b.occ_box:
        return None
    lo, hi = b.occ_box
    return tuple(slice(max(int(lo[a]) - pad, 0), min(int(hi[a]) + 1 + pad, w.shape[a]))
                 for a in range(3))


@njit(cache=True)
def _any_nb(a, bidx, has):
    """has[n] = whether the listed brick of `a` holds a non-zero cell (a NaN counts, as in numpy)."""
    nx, ny, nz = a.shape
    for n in range(bidx.shape[0]):
        x0 = bidx[n, 0] * 16
        y0 = bidx[n, 1] * 16
        z0 = bidx[n, 2] * 16
        h = False
        for x in range(x0, min(x0 + 16, nx)):
            for y in range(y0, min(y0 + 16, ny)):
                for z in range(z0, min(z0 + 16, nz)):
                    if a[x, y, z] != 0:
                        h = True
                        break
                if h:
                    break
            if h:
                break
        has[n] = h


def any_fvol(w):
    """`w.fvol.any()`, from the bricks: the fluid volume of a brick is read again only when a writer
    reported matter there since the last look (every writer of fvol reports the matter family)."""
    b = state(w)
    a = w.fvol
    if not _same_ident(b.fv_src, a):
        b.fv_src = _ident(a)
        b.fv_ver[...] = 0
        b.fv_epoch = 0
    if b.fv_epoch != b.epoch["matter"]:
        todo = np.argwhere(b.fv_ver != b.ver["matter"])
        if len(todo):
            bidx = np.ascontiguousarray(todo, np.int64)
            has = np.zeros(len(bidx), bool)
            _any_nb(a, bidx, has)
            t = (todo[:, 0], todo[:, 1], todo[:, 2])
            b.fv_has[t] = has
            b.fv_ver[t] = b.ver["matter"][t]
        b.fv_epoch = b.epoch["matter"]
    return bool(b.fv_has.any())


@njit(cache=True)
def _range_nb(a, bidx, lo, hi, nan):
    nx, ny, nz = a.shape
    for n in range(bidx.shape[0]):
        x0 = bidx[n, 0] * 16
        y0 = bidx[n, 1] * 16
        z0 = bidx[n, 2] * 16
        first = True
        isn = False
        l = a[x0, y0, z0]
        h = l
        for x in range(x0, min(x0 + 16, nx)):
            for y in range(y0, min(y0 + 16, ny)):
                for z in range(z0, min(z0 + 16, nz)):
                    v = a[x, y, z]
                    if v != v:
                        isn = True
                    else:
                        if first:
                            l = v
                            h = v
                            first = False
                        else:
                            if v < l:
                                l = v
                            if v > h:
                                h = v
        lo[n] = l
        hi[n] = h
        nan[n] = isn


def o2_range(w):
    """(min, max) of `w.o2`, from the bricks: a brick is read again only when a writer reported the gas
    family there. min and max do not depend on the order, so the bricks give the bits numpy gives; a NaN
    anywhere makes both NaN, as numpy's `min` and `max` do."""
    b = state(w)
    a = w.o2
    if not _same_ident(b.o2_src, a):
        b.o2_src = _ident(a)
        b.o2_ver[...] = 0
        b.o2_epoch = 0
    if b.o2_epoch != b.epoch["gas"]:
        todo = np.argwhere(b.o2_ver != b.ver["gas"])
        if len(todo):
            bidx = np.ascontiguousarray(todo, np.int64)
            lo = np.zeros(len(bidx), a.dtype)
            hi = np.zeros(len(bidx), a.dtype)
            nan = np.zeros(len(bidx), bool)
            _range_nb(a, bidx, lo, hi, nan)
            t = (todo[:, 0], todo[:, 1], todo[:, 2])
            b.o2_lo[t] = lo
            b.o2_hi[t] = hi
            b.o2_nan[t] = nan
            b.o2_ver[t] = b.ver["gas"][t]
        b.o2_epoch = b.epoch["gas"]
        b.o2_all = None
    if b.o2_all is None:
        if b.o2_nan.any():
            b.o2_all = (np.float32("nan"), np.float32("nan"))
        else:
            b.o2_all = (b.o2_lo.min(), b.o2_hi.max())
    return b.o2_all


# ── reporting by the shape of an index (slice 3: the matter gate and the writers) ────────────────────────────
@njit(cache=True)
def _mask_bricks(mask, flags):
    """flags[bx, by, bz] = True for every brick that holds a True cell of `mask`."""
    nx, ny, nz = mask.shape
    for x in range(nx):
        for y in range(ny):
            for z in range(nz):
                if mask[x, y, z]:
                    flags[x >> 4, y >> 4, z >> 4] = True


def touch_index(w, fam, idx):
    """Report the cells a numpy index selects: a tuple of slices or ints (a box), a tuple of integer arrays
    (cells), a boolean array of the lattice's shape (a mask). Any other kind of index reports the whole
    world: bigger than needed is only slower, never wrong."""
    shape = tuple(w.shape)
    if isinstance(idx, np.ndarray) and idx.dtype == np.bool_ and idx.shape == shape:
        b = state(w)
        flags = np.zeros(b.grid, bool)
        _mask_bricks(np.ascontiguousarray(idx), flags)
        if flags.any():
            for f in _fams(fam):
                b.ver[f][flags] += np.uint32(1)
                b.epoch[f] += 1
        return
    if isinstance(idx, tuple) and len(idx) == 3:
        if any(isinstance(i, slice) for i in idx):
            box = []                         # a box: each axis its slice, or the span of its ints / indices
            for ax, i in enumerate(idx):
                if isinstance(i, slice):
                    r = range(*i.indices(shape[ax]))
                    if not len(r):
                        return
                    box += [min(r[0], r[-1]), max(r[0], r[-1]) + 1]
                elif isinstance(i, (int, np.integer)):
                    j = int(i) % shape[ax]
                    box += [j, j + 1]
                else:
                    i = np.asarray(i)
                    if i.dtype.kind not in "iu":
                        break
                    if not i.size:
                        return
                    i = i.astype(np.int64) % shape[ax]
                    box += [int(i.min()), int(i.max()) + 1]
            else:
                touch(w, fam, box)
                return
        elif all(isinstance(i, (int, np.integer)) or (isinstance(i, np.ndarray) and i.dtype.kind in "iu")
                 for i in idx):
            if all(isinstance(i, (int, np.integer)) for i in idx):
                touch(w, fam, [v for ax, i in enumerate(idx) for v in (int(i) % shape[ax], int(i) % shape[ax] + 1)])
                return
            a, c, d = np.broadcast_arrays(*(np.asarray(i, np.int64) % shape[k] for k, i in enumerate(idx)))
            touch_cells(w, fam, (a.ravel() * shape[1] + c.ravel()) * shape[2] + d.ravel())
            return
    touch_all(w, fam)


# ── what a brick holds, as one number (slice 3: "did the matter really change?") ────────────────────────────
# A writer may report a box bigger than what it changed, so a brick whose version moved may hold the very
# cells it held. `_matter_moved` must say False then, as the whole-lattice compare it replaces did (a golden
# holds `_matter_gen`). So each brick keeps a hash of its matter from the last look. The hash is FNV-style
# over the raw 64-bit words of every cell in the fixed order x, y, z: each step is a bijection, so a change
# of ONE cell always changes the hash, and two different bricks collide with a chance of 2**-64. Equal
# values hash equal only if their BITS are equal (s3fix: a cell's matter is changed when its bits change; a
# -0.0 written over 0.0 is a change, a NaN rewritten with the same NaN bits is not, and the audit's full
# compare, which is this hash of every brick, agrees with the brick path by construction).
_PRIME = np.uint64(1099511628211)
_SEED = np.uint64(14695981039346656037)


@njit(cache=True)
def _hash_bricks(a, ai, bidx, h):
    """Fold the cells of each listed brick of `a` into h[n]. `ai` is `a`'s memory read as integers."""
    nx, ny, nz = a.shape
    for n in range(bidx.shape[0]):
        x0 = bidx[n, 0] * 16
        y0 = bidx[n, 1] * 16
        z0 = bidx[n, 2] * 16
        hh = h[n]
        for x in range(x0, min(x0 + 16, nx)):
            for y in range(y0, min(y0 + 16, ny)):
                for z in range(z0, min(z0 + 16, nz)):
                    hh = (hh ^ np.uint64(np.int64(ai[x, y, z]))) * _PRIME
        h[n] = hh


def _as_int(a):
    """The array's own bytes as integers of the same width (a view: no copy)."""
    if a.dtype.kind in "iub":
        return a
    return a.view({2: np.int16, 4: np.int32, 8: np.int64}[a.dtype.itemsize])




def hash_bricks(arrays, bidx):
    """uint64 hash per listed brick ((n, 3) integer brick coordinates) over the given arrays, in order."""
    bidx = np.ascontiguousarray(bidx, np.int64)
    h = np.full(len(bidx), _SEED, np.uint64)
    if len(bidx):
        for a in arrays:
            a = np.ascontiguousarray(a)
            _hash_bricks(a, _as_int(a), bidx, h)
    return h
