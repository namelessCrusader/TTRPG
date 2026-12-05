"""THE MATTER-CHANGE GATE (wave 15 batch 3, lane 3f; audit F3 part 1, owner EA6).

ONE FUNCTION that every law calls when it changes what a cell is made of: its capacity (what it costs to warm
the cell by a degree), its mass or its species. The gate moves the cell's heat WITH the matter and books every
joule and every gram it moves, so that `total_energy()` and `total_mass()` close by construction and no law needs
its own hand-written fix-up (the eight holes of the audit: cold.matter_rule_partial, wet.seep_no_heat,
layers.temp_clip, contact.adj_ignored and the rest).

THE RULE. The lattice stores E, the heat of a cell above the 20 C reference: E = (T - 20) * C, with C the
capacity of what is in the cell. When the matter in a cell changes from C_old to C_new:

  * the matter that STAYS keeps its temperature, so it keeps its share of the heat: E * min(C_new, C_old) / C_old;
  * matter that LEAVES (C_new < C_old) takes its share of the heat with it, to the book `gone["E"]` (the heat
    of that matter is now past the edge of the lattice, the same road the old `_unmake` took for cold matter);
  * matter that ARRIVES (C_new > C_old) comes at `t_in` C (default: the cell's own temperature) and brings
    (t_in - 20) * (C_new - C_old) joules from outside, which is booked as the negative of the above;
  * `extra_J` is energy the transformation itself puts in (the latent heat of a melt or a boil, the heat of a
    reaction): the CALLER books it in its own term (`made`, `boiled_J`, `melted_J`...) and the gate only
    adds it to the cell, so `total_energy()` moves by exactly `extra_J` and by nothing else. The gate never
    invents a number.

At fixed E the old laws let a -5 C stone cell that dissolved become -43,000 C air. With this rule it becomes
-5 C air. The book that closes is the legacy `gone` term (key "E" for joules, a material id for grams, and
("fluid", f) for millilitres): no new ledger term, no new writer in tools/w13_manifest.py.

MASS. With `book_mass` (the default) every signed change of grams of a solid material, and of millilitres of a
fluid, is also booked to `gone`, so `total_mass(m)` and `total_fluid(f)` do not move: the matter went to, or came
from, outside the lattice. A law that CONVERTS matter into other matter of its own books (wood to char and gas)
passes `book_mass=False` and books the products itself (`made`, `recast`); the receipt returns the signed change.

WHAT IT DOES NOT DO. It does not touch things, edges or rubble (`_unmake` keeps that, and will call this gate),
it does not run in a world where a cell in the mask holds a mix (T1's `mixtable` owns those grams), and it keeps
no state on the world (a golden hash sees nothing new).

THE LINT. tests/test_matter_change_lint.py lists every write to E, mass or species outside this module. In
lane 3f it REPORTS (xfail with the offender list); lane 3h routes the offenders through here.

Marks: (u) unverified, (d) design choice.
"""
import numpy as np

from .materials import AIR, AMBIENT
from . import bricks as _BR

GATE_MODULE = "matterchange"            # the one module the lint lets write E and mass


class Receipt:
    """What one gate call moved. `energy_J` is the joules that LEFT the lattice with the matter (negative: came in
    with it), booked to gone["E"]; `extra_J` what the law added from its own books; `mass_g` {material id: signed
    grams, new minus old}; `fluid_ml` {fluid id: signed ml}; `cells` how many cells changed."""
    __slots__ = ("cells", "energy_J", "extra_J", "mass_g", "fluid_ml")

    def __init__(self, cells, energy_J, extra_J, mass_g, fluid_ml):
        self.cells, self.energy_J, self.extra_J = cells, energy_J, extra_J
        self.mass_g, self.fluid_ml = mass_g, fluid_ml

    def __repr__(self):
        return ("Receipt(cells=%d, energy_J=%.6g, extra_J=%.6g, mass_g=%s, fluid_ml=%s)"
                % (self.cells, self.energy_J, self.extra_J, self.mass_g, self.fluid_ml))


def _cast(w, name, value, like):
    """`value` (scalar or array) as the dtype of the world's array `name`, in the shape of the selection."""
    if value is None:
        return like
    return np.broadcast_to(np.asarray(value).astype(getattr(w, name).dtype), like.shape).copy()


def _capacity(w, mat, smass, fl, fvol, scomp=None, fcomp=None):
    """The heat capacity, J/K, of cells holding (mat, smass, fl, fvol): the world's own `_cap_of`, with the mix ids
    of the cells that hold a mix (T1) so a mixed cell is warmed by its own heat capacity."""
    return np.asarray(w._cap_of(mat, smass, fl, fvol, scomp, fcomp), np.float64)


def matter_change(w, mask, *, mat=None, smass=None, fl=None, fvol=None, t_in=None, extra_J=0.0, cause="",
                  book_mass=True, to=None, replace=False):
    """Change the matter in the cells `mask` (a boolean array, or any numpy index) to the given material `mat`,
    solid grams `smass`, fluid `fl` and fluid ml `fvol` (each a scalar or an array of the selection's shape; None
    keeps what is there), moving the heat with the matter and booking it (see the module doc).

    t_in      temperature (C) of matter that arrives; default: the cell's own temperature.
    extra_J   joules the transformation adds to each cell, booked by the caller in its own term.
    cause     the verb of the change ("melts", "burns"), kept for the caller's records and the receipt's reader.
    book_mass book every signed gram and ml to `gone` (default), or leave it to the caller's own books.
    to        a function that takes the joules that left, per cell (an array in the selection's order), and
              puts them where the matter went (a burning cell's leaving gas heats the air beside it). Then the
              gate does not book them to `gone["E"]`: the caller's destination is their book. Default: `gone`.
    replace   the new matter REPLACES the old (a fill, a build): the old matter leaves with all its heat (to `to`
              or `gone["E"]`) and the new enters whole at `t_in`. Default False: an in-place change keeps
              min(c1, c0)/c0 of the heat, and only the capacity gained arrives at `t_in`.
    Returns a Receipt."""
    mat0, sm0 = np.array(w.mat[mask]), np.array(w.smass[mask])
    fl0, fv0 = np.array(w.fl[mask]), np.array(w.fvol[mask])
    sc0 = fc0 = None
    if w.mixes_live:
        sc0, fc0 = np.array(w.scomp[mask]), np.array(w.fcomp[mask])
        # a mix's grams belong to mixtable: the gate changes only the part of a cell that is not a mix
        if ((mat is not None or smass is not None) and (sc0 > 0).any()) \
                or ((fl is not None or fvol is not None) and (fc0 > 0).any()):
            raise ValueError("matter_change: a cell in the mask holds a mix; its grams belong to mixtable")
    mat1, sm1 = _cast(w, "mat", mat, mat0), _cast(w, "smass", smass, sm0)
    fl1, fv1 = _cast(w, "fl", fl, fl0), _cast(w, "fvol", fvol, fv0)
    E0 = np.array(w.E[mask], np.float64)
    if E0.size == 0:
        return Receipt(0, 0.0, 0.0, {}, {})
    c0 = _capacity(w, mat0, sm0, fl0, fv0, sc0, fc0)
    c1 = _capacity(w, mat1, sm1, fl1, fv1, sc0, fc0)        # (a mix stays: only the part that is not a mix changes)
    has = c0 > 0.0                                          # a cell with no capacity holds no heat to share
    c0s = np.where(has, c0, 1.0)
    d_in = np.where(has, E0 / c0s, 0.0) if t_in is None else np.broadcast_to(np.asarray(t_in, np.float64) - AMBIENT, E0.shape)
    extra = np.broadcast_to(np.asarray(extra_J, np.float64), E0.shape)
    if replace:
        E_new = c1 * d_in + extra
    else:
        E_new = np.where(has, E0 * (np.minimum(c1, c0) / c0s), 0.0) + np.maximum(c1 - c0, 0.0) * d_in + extra
    stored = E_new.astype(w.E.dtype)                       # what the lattice can hold: the rounding is booked too
    w.mat[mask], w.smass[mask], w.fl[mask], w.fvol[mask] = mat1, sm1, fl1, fv1
    _BR.touch_index(w, ("matter", "E"), mask)                  # bricks: the cells written (matter and E)
    w.E[mask] = stored
    left = E0 - stored.astype(np.float64) + extra
    carried = float(np.sum(left))
    if to is not None:
        to(left)
    elif carried != 0.0:
        w.gone["E"] = w.gone.get("E", 0.0) + carried
    mass, fluid = {}, {}
    for m in np.unique(np.concatenate([mat0.ravel(), mat1.ravel()])):
        if int(m) == AIR:
            continue
        d = float(sm1[mat1 == m].sum(dtype=np.float64) - sm0[mat0 == m].sum(dtype=np.float64))
        if d != 0.0:
            mass[int(m)] = d
    for f in np.unique(np.concatenate([fl0.ravel(), fl1.ravel()])):
        if int(f) == 0:
            continue
        d = float(fv1[fl1 == f].sum(dtype=np.float64) - fv0[fl0 == f].sum(dtype=np.float64))
        if d != 0.0:
            fluid[int(f)] = d
    if book_mass:
        for m, d in mass.items():
            w.gone[m] = w.gone.get(m, 0.0) - d
        for f, d in fluid.items():
            w.gone[("fluid", f)] = w.gone.get(("fluid", f), 0.0) - d
    return Receipt(int(E0.size), carried, float(extra.sum()), mass, fluid)
