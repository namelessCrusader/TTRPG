"""THE SHAPE OF THINGS BELOW A CELL (audit F11, the heat part; owner 2026-11-22, THIN-PLATE AREA FIX).

The lattice stores a thin thing as a cell that is only part full: a 6 mm iron blade in a 5 cm cell is a
cell with fill 0.096. Until now every face of that cell was `sqrt(fill)` of a cell face (a square rod's
surface), whatever the thing was. A plate is not a rod: its two broad faces are nearly as big as the cell
and its edges are thin. So a blade shed heat from 0.31 of a cell face where its real broad face is 0.8 of
one. This module is the one place that knows the real geometry.

WHAT IT DOES. For every partial solid cell whose thing is KNOWN (a thin record on the thing, a SECTION or a
SHEET, or an explicit `declare_shape`) it gives:

  a shape class      SLAB (a plate, a blade, a hide), ROD (a bar, a stick, a rope), POWDER (grains, ash,
                     straw: the matter is spread through the cell, every face is open);
  an area factor     per axis: the share of a cell face that the matter really exposes on a face whose
                     normal is x, y or z. The normal axis of a slab gets its broad face, the others its edges;
  the staircase fix  a tilted surface drawn on a cubic grid has `|nx|+|ny|+|nz|` times its true area (a
                     plane at 45 degrees 1.41 times, a diagonal 1.73 times, which is the 1.27 to 1.7 the
                     audit measured on round things). A face gets 1 / (|nx|+|ny|+|nz|) of it;
  a length           one characteristic length L (m) for natural and forced convection: a plate's A/P, a
                     rod's diameter, a powder's grain. A cell with no known shape keeps L = one cell.

A partial cell whose thing is NOT known keeps the old `sqrt(fill)` on every axis (a bed of coals, a burnt
stick: a rod of its own fill), so only the declared things change by area.

Where the numbers come from. Thickness, width, length: the thin record (record.make_thin) or
`declare_shape`. The normal: `declare_shape(normal=...)`, else the thing's thinnest extent in cells; a tie
(a 1 x 1 cross section) goes to the vertical axis, then y, then x, because a thin thing rests flat under
gravity (d). The length axis: the longest extent. A record is a SLAB when its width is at least SLAB_RATIO
times its thickness (the usual line between a strip and a bar (d)), a ROD when narrower.

Marks: (d) design choice, (u) unverified.
"""
import numpy as np

NONE, SLAB, ROD, POWDER = 0, 1, 2, 3
SLAB_RATIO = 2.0            # width / thickness at or above this is a plate, below it a bar (d)
L_MIN = 1.0e-3              # m: the shortest length convection is asked about (d)
POWDER_GRAIN = 0.1          # a powder's grain as a share of a cell (u)
ROD_LATERAL = 0.8862269     # sqrt(pi) / 2: a round rod's side area per cell face, over sqrt(fill)


def tie_axis(ext):
    """The thinnest axis of a bounding box `ext` (cells per axis); a tie goes to z, then y, then x (d)."""
    e = np.asarray(ext)
    m = e.min()
    for ax in (2, 1, 0):
        if e[ax] == m:
            return ax
    return 2


def classify(thick, width, sheet=False):
    """SLAB or ROD for a thin record of `thick` x `width` m."""
    return SLAB if (sheet or width >= SLAB_RATIO * thick) else ROD


class Table:
    """What is known about the shaped things of a world, indexed by thing id (arrays of length `n`, the
    largest declared id + 1), so a cell reads its thing's row with one gather."""

    def __init__(self, n):
        self.n = n
        self.cls = np.zeros(n, np.uint8)
        self.thick = np.zeros(n, np.float32)          # m
        self.width = np.zeros(n, np.float32)          # m
        self.length = np.zeros(n, np.float32)         # m
        self.nrm = np.zeros((n, 3), np.float32)       # the unit normal of a slab (a rod: its axis)
        self.pax = np.zeros(n, np.int8)               # the length axis, the longest extent

    def key(self):
        return (self.cls.tobytes(), self.thick.tobytes(), self.nrm.tobytes(), self.pax.tobytes())


def _unit(v):
    v = np.asarray(v, float)
    n = float(np.sqrt((v * v).sum()))
    if n == 0.0:
        raise ValueError("a normal of length zero")
    return v / n


def build_table(world):
    """The table for `world`, or None when it has no shaped thing (the common case, which costs nothing).
    Records first (every live SECTION or SHEET hosted on a thing), then the explicit `shape_decl`, which
    overrides a record's numbers where it gives them."""
    recs = getattr(world, "records", None)
    decl = getattr(world, "shape_decl", None) or {}
    rows = {}
    if recs is not None and recs.n:
        from . import record as R
        for cls in R.THIN:
            a = recs.pools[cls].a
            for r in recs.pools[cls].alive_rows():
                if int(a["host_kind"][r]) != R.HOST_THING:
                    continue
                rows[int(a["host_id"][r])] = dict(thick=float(a["thick"][r]), width=float(a["width"][r]),
                                                  length=float(a["seg_len"][r]), sheet=(cls == R.SHEET))
    for eid, d in decl.items():
        row = dict(rows.get(int(eid), {}))
        row.update({k: v for k, v in d.items() if v is not None})
        rows[int(eid)] = row
    if not rows:
        return None
    cells = world._thing_cells()
    t = Table(max(rows) + 1)
    dx = 0.1 * world.scale
    for eid, d in rows.items():
        at = cells.get(int(eid))
        thick = d.get("thick")
        if at is None or not len(at) or not thick or thick <= 0.0:
            continue
        xyz = np.stack(np.unravel_index(np.asarray(at), world.shape), -1)
        ext = xyz.max(axis=0) - xyz.min(axis=0) + 1
        pax = int(np.argmax(ext))
        width = d.get("width") or dx
        cls = d.get("cls") or classify(thick, width, d.get("sheet", False))
        nrm = d.get("normal")
        if nrm is None:
            nrm = np.zeros(3)
            nrm[tie_axis(ext) if cls == SLAB else pax] = 1.0
        t.cls[eid], t.thick[eid], t.width[eid] = cls, thick, width
        t.length[eid] = d.get("length") or float(ext.max() * dx)
        t.nrm[eid] = _unit(nrm)
        t.pax[eid] = pax
    return t if t.cls.any() else None


def cell_shape(tab, eid, fill, dx):
    """The area factors and the length of cells whose thing may be shaped.

    `eid` and `fill` are 1-D arrays over the cells, `dx` the cell edge in m. Returns (fx, fy, fz, L, cls):
    cls is the shape class per cell, NONE where the thing has no known shape (the caller keeps the old
    factor and one cell there)."""
    eid = np.asarray(eid)
    ok = (eid > 0) & (eid < tab.n)
    e = np.where(ok, eid, 0)
    cls = tab.cls[e].astype(np.uint8)                      # row 0 is never filled: NONE
    f = np.clip(np.asarray(fill, np.float64), 1e-9, 1.0)
    fac = [np.zeros(f.shape) for _ in range(3)]
    L = np.full(f.shape, dx, np.float64)
    nrm = np.abs(tab.nrm[e].astype(np.float64))
    l1 = np.maximum(nrm.sum(axis=1), 1.0)
    pax = tab.pax[e]
    sl = cls == SLAB
    if sl.any():
        # a box t x (one cell length) x (the covered width) in the cell, so its mass is the cell's
        t = np.minimum(tab.thick[e].astype(np.float64), dx)
        cover = np.clip(f * dx / np.maximum(t, 1e-9), 0.0, 1.0)      # the footprint's share of a cell face
        for ax in range(3):
            broad = cover * nrm[:, ax] / l1                          # with the staircase share
            edge = np.where(pax == ax, f, np.clip(t / dx, 0.0, 1.0))
            fac[ax][sl] = np.maximum(broad, edge)[sl]
        # a plate's length is its A / P: the broad face's area over its perimeter
        w = np.maximum(np.where(tab.width[e] > 0, tab.width[e], dx), L_MIN)
        n = np.maximum(np.where(tab.length[e] > 0, tab.length[e], dx), L_MIN)
        L[sl] = np.maximum(w * n / (2.0 * (w + n)), L_MIN)[sl]
    rd = cls == ROD
    if rd.any():
        for ax in range(3):                                           # ends: the cross section; sides: pi d dx / 4
            fac[ax][rd] = np.where(pax == ax, f, ROD_LATERAL * np.sqrt(f))[rd]
        L[rd] = np.maximum(np.sqrt(4.0 * f / np.pi) * dx, L_MIN)[rd]
    pw = cls == POWDER
    if pw.any():
        for ax in range(3):
            fac[ax][pw] = 1.0
        L[pw] = max(POWDER_GRAIN * dx, L_MIN)
    return fac[0], fac[1], fac[2], L, cls
