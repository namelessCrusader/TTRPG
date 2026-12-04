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
    __slots__ = ("shape", "grid", "ver", "epoch", "occ_ver", "occ_has", "occ_lo", "occ_hi")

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


def touch(w, fam, box):
    """Bump the version of every brick the box overlaps. O(bricks in box)."""
    b = state(w)
    s = _slices(b, box)
    if s is not None:
        b.ver[fam][s] += np.uint32(1)
        b.epoch[fam] += 1


def touch_cells(w, fam, flat_idx):
    """Bump the bricks of the cells at these flat (C-order) indices, once each."""
    idx = np.asarray(flat_idx, np.int64).ravel()
    if idx.size == 0:
        return
    b = state(w)
    x, y, z = np.unravel_index(idx, b.shape)
    g = b.grid
    key = np.unique(((x // BRICK) * g[1] + (y // BRICK)) * g[2] + (z // BRICK))
    b.ver[fam].reshape(-1)[key] += np.uint32(1)
    b.epoch[fam] += 1


def touch_all(w, fam=None):
    """Bump every brick (a family, or all): __init__, snapshot restore, a rebind of an array."""
    b = state(w)
    for f in (FAMILIES if fam is None else (fam,)):
        b.ver[f] += np.uint32(1)
        b.epoch[f] += 1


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


def refresh_occ_E(w, rest=0.0):
    """Recompute the occupancy of the bricks whose E version moved since it was last
    computed, from the real E array (exact by construction). `rest` is the settled E
    (scalar, or an array shaped like E). Returns the number of bricks recomputed."""
    b = state(w)
    todo = np.argwhere(b.occ_ver != b.ver["E"])
    E = w.E
    for bx, by, bz in todo:
        lo = (bx * BRICK, by * BRICK, bz * BRICK)
        sl = tuple(slice(lo[a], min(lo[a] + BRICK, b.shape[a])) for a in range(3))
        r = rest[sl] if isinstance(rest, np.ndarray) and rest.ndim == 3 else rest
        nz = np.argwhere(E[sl] != r)
        i = (bx, by, bz)
        if len(nz):
            b.occ_has[i] = True
            b.occ_lo[i] = nz.min(0) + lo
            b.occ_hi[i] = nz.max(0) + lo
        else:
            b.occ_has[i] = False
            b.occ_lo[i] = 0
            b.occ_hi[i] = -1
        b.occ_ver[i] = b.ver["E"][i]
    return len(todo)


def any_E(w, rest=0.0):
    """True if any cell of E differs from rest."""
    refresh_occ_E(w, rest)
    return bool(state(w).occ_has.any())


def nz_box(w, pad=0, rest=0.0):
    """The exact box of non-rest E cells grown by `pad`, as three slices (the shape
    `_nz_window` returns), or None if every cell is at rest."""
    refresh_occ_E(w, rest)
    b = state(w)
    if not b.occ_has.any():
        return None
    lo = b.occ_lo[b.occ_has].min(0)
    hi = b.occ_hi[b.occ_has].max(0)
    return tuple(slice(max(int(lo[a]) - pad, 0), min(int(hi[a]) + 1 + pad, w.shape[a]))
                 for a in range(3))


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
            b.ver[fam][flags] += np.uint32(1)
            b.epoch[fam] += 1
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
