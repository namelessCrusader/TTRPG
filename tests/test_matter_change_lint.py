"""Wave 15 batch 3, lane 3f (audit F3 part 1): THE MATTER-CHANGE LINT.

Every write to E (the heat of a cell), to mass (smass, fvol) or to species (mat, fl) belongs inside the one gate,
src/voxel/matterchange.py, so that the books close by construction. This test walks every module of src/voxel
with ast and LISTS each write outside the gate:

  * `x.E[...] = / += / -=` and the same on smass, fvol, mat, fl (the owner's "E or mass": species is part of
    what a cell is, so mat and fl count);
  * the same through a local view (`E = self.E[sl]` ... `E[lo] -= q`: a numpy view writes the world);
  * `np.add.at / np.subtract.at / np.copyto / np.putmask / np.put` on one, and `out=` onto one;
  * `E += x` on a view in place, and a rebind of the attribute itself (`self.E = ...`, on self, w or world);
  * a call of a numba kernel (an `@njit` function in the tree that writes that parameter) handed one of them;
  * inside a kernel, a write to a parameter named E, smass, fvol, mat or fl.

Scene builders (modules named scenes*, demo, harvest) set up a starting state: they are listed apart and are not
laws. Lane 3f built the scan and reported 188 writes in 72 functions. Lane 3h (the energy-hole sweep) routed the
laws that change what a cell is made of through the gate (burn, char, melt, freeze, boil, unmake, fill, pour,
set_mat, set_wood, acid) and named every other writer in ALLOWED with a kind and a reason; the full test is now
STRICT: a new write outside the gate that is not in ALLOWED fails it, and the OWN list may only shrink.

Run `python3 tests/test_matter_change_lint.py` to print the list. (d) design choices are marked (d).
"""
import ast
import collections
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
VOX = os.path.join(os.path.dirname(HERE), "src", "voxel")

GATE = "matterchange.py"
WATCH = {"E": "energy", "smass": "mass", "fvol": "fluid", "mat": "species", "fl": "species"}
SCENE_MODULES = ("scenes", "demo", "harvest")          # (d) a scene builds a start; it is not a law
# THE ALLOWED LIST (lane 3h). A function that writes E, mass or species outside the gate is named here with a KIND
# and a reason, or it is an offender. The kinds:
#   FLUX     moves matter, or the heat of matter, from one place to another and adds what it takes out: the
#            sum over the lattice (and the bodies and records it hands to) is exact by construction, so the
#            gate's job (moving heat WITH matter and booking what leaves) is done by the form of the update;
#   SOURCE   puts in or takes out joules or grams that it books in a named ledger term or in the books of
#            the thing that pays (shed, gone, outside_booked, work_out, stores, the vapour store, records);
#   STATE    builds, rebinds or restores state, or writes an array that is not the world's (a reactor's own E);
#   OWN      changes what a cell is made of and closes its own books, and is NOT routed through the gate yet:
#            the open list of this sweep. It may only shrink (test_the_own_list_only_shrinks).
KINDS = ("FLUX", "SOURCE", "STATE", "OWN")
OWN_MAX = 6                                            # the number of OWN entries at the end of lane 3h

ALLOWED = {
    # ── FLUX ────────────────────────────────────────────────────────────────────────────────────────────
    ("fluids", "_move"): ("FLUX", "a liquid step: fvol, fl and the heat move from cell to cell together"),
    ("fluids", "_swap_layers"): ("FLUX", "two layers of liquid trade places with their heat (a swap)"),
    ("fluids", "_sweep"): ("FLUX", "the compiled liquid sweep: the same _move"),
    ("fluids", "_sweep_stop"): ("FLUX", "the compiled liquid sweep: the same _move"),
    ("fluids", "_head"): ("FLUX", "the compiled pressure-head move: the same _move"),
    ("fluids", "_move_fluid"): ("FLUX", "a pour from cell to cell: volume and heat leave one and join the other"),
    ("fluids", "_move_mixed"): ("FLUX", "the same for a mixed liquid (the exact blend, its rounding booked in f32)"),
    ("fluids", "_fly_drops"): ("FLUX", "a drop in flight takes its heat with it and lands where it lands"),
    ("fluids", "_deposit_drop"): ("FLUX", "a drop lands: its volume and heat join the cell"),
    ("fluids", "_law_stir"): ("FLUX", "stirring is a flux of heat between a cell and the one it mixes with"),
    ("fluids", "_splash"): ("FLUX", "a splash moves volume from one cell to the cells beside it"),
    ("gasflow", "_gf_place_nb"): ("FLUX", "the gas flow's own face fluxes of heat: signed, so the sum is exact"),
    ("gasflow", "_gf_flux_nb"): ("FLUX", "the gas flow's species flux (fl) between faces"),
    ("gasflow", "_law_gasflow"): ("FLUX", "the gas flow: buoyancy and mixing exchange heat between cells"),
    ("gasflow", "_gf_heat"): ("FLUX", "the gas flow's heat carried by the flow: signed face fluxes"),
    ("gasflow", "_gf_carry"): ("FLUX", "heat carried across a face with the gas that crosses it"),
    ("heat", "_conduct_apply"): ("FLUX", "conduction, convection and radiation between touching cells (the flux form; the write that moved out of _law_conduct)"),
    ("heat", "_rise_k"): ("FLUX", "the buoyant rise, compiled: each pair of air cells hands a signed share up (minus below, plus above), the NumPy `_law_rise_np` to the bit"),
    ("heat", "_land"): ("FLUX", "a thrown or fallen thing lands: its heat goes to the cell it joins"),
    ("heat", "_flame_zone"): ("FLUX", "the flame's heat is handed between cells: a budget drawn down by what it gives"),
    ("matlaws", "spall_pass"): ("FLUX", "a flake leaves a cell with its heat and lands on the next cell with it"),
    ("support", "_shatter"): ("FLUX", "the shards carry the mass and the heat of the piece, in the same shares"),
    ("edgewear", "_deposit"): ("FLUX", "a filing leaves a body with its heat and lands in a cell with it"),
    ("woodwater", "_law_wood_pools"): ("FLUX", "water moves between the wood's two pools and the heat goes with it"),
    # ── SOURCE ──────────────────────────────────────────────────────────────────────────────────────────
    ("airsink_world", "_heat"): ("SOURCE", "the sink room's heat, booked in shed and the sink's own books"),
    ("bodyheat", "_star_credit"): ("SOURCE", "heat a body gives to the cells around it, paid from its pool"),
    ("bodyheat", "_bh_write"): ("SOURCE", "the body heat's write-back to the lattice: pool and shed are the books"),
    ("bodyheat", "_rad_route"): ("SOURCE", "E50: body radiation the tick seam already took lands in the cells its rays hit; _radiated gives shed back exactly the joules landed (shed -= moved)"),
    ("contact", "_book_adj"): ("SOURCE", "the layer pool's heat adjustments (layer_enthalpy): host E + stored_J is the identity"),
    ("hands", "_rub"): ("SOURCE", "drag work, billed to the body's stores and credited to work_out"),
    ("heat", "_top_sink"): ("SOURCE", "the open top takes the plume's excess: booked in shed"),
    ("heat", "_burn_solid_apply"): ("SOURCE", "combustion of a solid: the fuel's chemical heat is released into the skin and the gas of the flame, the radiated share is shed (the write that moved out of _burn_cells)"),
    ("heat", "_burn_oil"): ("SOURCE", "combustion of an oil pool: the same release (moved out of _burn_cells)"),
    ("heat", "_burn_gas_heat"): ("SOURCE", "the flame's heat is handed to the dry gas beside the burning face (moved out of _burn_cells)"),
    ("heat", "_law_skin_water"): ("SOURCE", "the skin-water law evaporates and wets through the vapour books"),
    ("ledgers", "_heat_cells"): ("SOURCE", "the one deposit of an act's joules (mech_in or work_out)"),
    ("outside", "_shift_nb"): ("SOURCE", "the climate's shift of the lattice reference: outside_booked['shift']"),
    ("outside", "_relax_nb"): ("SOURCE", "the climate's relaxation of the edge cells: outside_booked"),
    ("outside_world", "_top_sink"): ("SOURCE", "the outside air takes the plume's excess: outside_booked['top']"),
    ("outside_world", "_rest_post"): ("SOURCE", "the T8 matter rule: the rest part moves with the capacity, ref_shift is its book"),
    ("outside_world", "_law_ground"): ("SOURCE", "the ground under the world: outside_booked['ground']"),
    ("outside_world", "soak"): ("SOURCE", "set_climate(soak=True): the lattice is brought to the weather, the difference is booked"),
    ("records_world", "_records_census"): ("SOURCE", "a record's heat read in and out of its cells: records_owned"),
    ("record", "add"): ("SOURCE", "heat put into a record: records_owned"),
    ("room", "torch"): ("SOURCE", "a torch is a heat source of a scene"),
    ("slownet", "write_back"): ("SOURCE", "a slow-time skip writes its result back; slow_residual is the book"),
    ("sim", "step"): ("SOURCE", "the tick's heat source hook and the lid on E (the books are shed and gone)"),
    ("wetmix", "_deposit"): ("SOURCE", "steam placed in the vapour store with its latent heat (L0 * store is in total_energy)"),
    ("wetmix", "_apply_face"): ("SOURCE", "evaporation and condensation at a face: the vapour store closes it"),
    ("wetmix", "_surface_sinks"): ("SOURCE", "condensation of vapour on cold faces: the vapour store closes it"),
    ("wetmix", "_wet_seep"): ("SOURCE", "vapour seeps and its heat goes with it: a signed flux, the sum of E is exact"),
    ("wetmix", "_wet_mist"): ("SOURCE", "saturation adjustment between vapour and mist: the store closes it"),
    ("wetmix", "_law_boil"): ("SOURCE", "boiling with the steam kept: psychro.boil_step books the heat, _deposit the vapour"),
    ("wetmix", "_ice_level"): ("SOURCE", "ice in the wet world: its latent heat is L_CONV20 * ice_grams in total_energy"),
    ("fluids", "_law_acid"): ("SOURCE", "the acid's heat of reaction goes into the liquid; the solid it eats goes through matter_change"),
    ("heatmix", "boil_mixed"): ("SOURCE", "mixed boil: boiled_J, dissolved_J and the vapour store are its books"),
    ("heatmix", "_melt_group"): ("SOURCE", "mixed melt and freeze: melted_J and frozen_J are its books"),
    # ── STATE ───────────────────────────────────────────────────────────────────────────────────────────
    ("sim", "__init__"): ("STATE", "builds the arrays"),
    ("physiology", "__init__"): ("STATE", "a person's own E array"),
    ("record", "__init__"): ("STATE", "a record's own E array"),
    ("rxn", "__init__"): ("STATE", "a reactor's own scalar E, not the lattice"),
    ("rxn", "heat"): ("STATE", "a reactor's own scalar E, not the lattice"),
    ("rxn", "evaporate"): ("STATE", "a reactor's own scalar E, not the lattice"),
    ("rxn", "freeze_melt"): ("STATE", "a reactor's own scalar E, not the lattice"),
    ("things", "_unmake_at_rest"): ("STATE", "the climate world's way of emptying a cell: _rest_post books ref_shift and gone"),
    # ── OWN: closes its own books, not routed through the gate yet (the open list) ──────────────────────
    ("fields", "set_solid"): ("OWN", "writes mat as the view of a mix row; recast books the grams"),
    ("fields", "set_fluid"): ("OWN", "writes fl as the view of a mix row"),
    ("fields", "_fluid_commit"): ("OWN", "the mixed liquid commit: f32 and squeeze book the rounding"),
    ("heatmix", "_store_fvol"): ("OWN", "mixed liquid volume from grams: f32 books the rounding"),
    ("heatmix", "_clear_fluid"): ("OWN", "the mixed boil clears the liquid slot after booking its grams"),
    ("reactions", "_edit_lump"): ("OWN", "the reaction runner's edit of a lump: made books the water and the latent heat"),
}
NP_WRITERS = ("np.add.at", "np.subtract.at", "np.copyto", "np.putmask", "np.put", "numpy.copyto")


def _is_scene(fname):
    return fname.startswith(SCENE_MODULES)


def _view_root(node, alias):
    """The watched array a view expression points at ('E', 'smass', ...), or None."""
    while True:
        if isinstance(node, ast.Subscript):
            node = node.value
        elif isinstance(node, ast.Attribute):
            return node.attr if node.attr in WATCH else None
        elif isinstance(node, ast.Name):
            return alias.get(node.id)
        else:
            return None


def _flat_targets(n):
    out = []
    todo = list(n.targets) if isinstance(n, ast.Assign) else [n.target]
    while todo:
        t = todo.pop()
        if isinstance(t, (ast.Tuple, ast.List)):
            todo.extend(t.elts)
        else:
            out.append(t)
    return out


def kernel_names(sources):
    """{name: set of parameter positions it WRITES} for every @njit function in the given {file: source}: a
    kernel that only reads an array handed to it is not an offender. A write is `p[...] = / +=` on a parameter,
    or passing the parameter on to another kernel at a position that one writes (two passes)."""
    kern = {}
    fns = []
    for src in sources.values():
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.FunctionDef):
                for d in n.decorator_list:
                    base = d.func if isinstance(d, ast.Call) else d
                    if getattr(base, "id", None) == "njit" or getattr(base, "attr", None) == "njit":
                        fns.append(n)
    for n in fns:
        kern.setdefault(n.name, set())
    for _ in range(2):
        for n in fns:
            params = [a.arg for a in n.args.args]
            for m in ast.walk(n):
                if isinstance(m, (ast.Assign, ast.AugAssign)):
                    for t in _flat_targets(m):
                        base = t
                        while isinstance(base, ast.Subscript):
                            base = base.value
                        if isinstance(t, ast.Subscript) and isinstance(base, ast.Name) and base.id in params:
                            kern[n.name].add(params.index(base.id))
                elif isinstance(m, ast.Call):
                    last = ast.unparse(m.func).rsplit(".", 1)[-1]
                    for i, a in enumerate(m.args):
                        if last in kern and i in kern[last] and isinstance(a, ast.Name) and a.id in params:
                            kern[n.name].add(params.index(a.id))
    return kern


def scan(src, fname, kernels=None):
    """[(file, function, line, array, op)] of every write to a watched array in `src`."""
    out = []
    kernels = kernels or {}
    tree = ast.parse(src)
    for fn in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        alias = {}
        if fn.name in kernels:                    # inside a kernel: its WATCH-named parameters are the arrays
            alias.update({a.arg: a.arg for a in fn.args.args if a.arg in WATCH})
        for n in ast.walk(fn):
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
                    and not isinstance(n.value, ast.Call):
                r = _view_root(n.value, alias)
                if r:
                    alias[n.targets[0].id] = r
        for n in ast.walk(fn):
            if isinstance(n, (ast.Assign, ast.AugAssign)):
                for t in _flat_targets(n):
                    if isinstance(t, ast.Subscript):
                        r = _view_root(t, alias)
                        if r:
                            out.append((fname, fn.name, n.lineno, r, "aug" if isinstance(n, ast.AugAssign) else "set"))
                    elif isinstance(t, ast.Name) and isinstance(n, ast.AugAssign) and t.id in alias:
                        out.append((fname, fn.name, n.lineno, alias[t.id], "aug"))        # `E += x` writes the view in place
                    elif isinstance(t, ast.Attribute) and t.attr in WATCH \
                            and isinstance(t.value, ast.Name) and t.value.id in ("self", "w", "world"):
                        out.append((fname, fn.name, n.lineno, t.attr, "aug" if isinstance(n, ast.AugAssign) else "rebind"))
            elif isinstance(n, ast.Call):
                name = ast.unparse(n.func)
                if name in NP_WRITERS and n.args:
                    r = _view_root(n.args[0], alias)
                    if r:
                        out.append((fname, fn.name, n.lineno, r, name))
                for kw in n.keywords:
                    if kw.arg == "out":
                        r = _view_root(kw.value, alias)
                        if r:
                            out.append((fname, fn.name, n.lineno, r, "out="))
                last = name.rsplit(".", 1)[-1]
                if last in kernels:
                    for i, a in enumerate(n.args):
                        r = _view_root(a, alias) if i in kernels[last] else None
                        if r:
                            out.append((fname, fn.name, n.lineno, r, "kernel " + last))
                            break
    # a rebind of the SAME attribute in a world's __init__ or restore is state, not a change of matter: kept (listed)
    return out


def _sources():
    return {f: open(os.path.join(VOX, f), encoding="utf-8").read()
            for f in sorted(os.listdir(VOX)) if f.endswith(".py")}


def offenders():
    """(laws, scenes): the writes outside the gate, laws and scene builders apart."""
    srcs = _sources()
    ks = kernel_names(srcs)
    laws, scenes = [], []
    for f, src in srcs.items():
        if f == GATE:
            continue
        for row in scan(src, f, ks):
            if (f[:-3], row[1]) in ALLOWED:
                continue
            (scenes if _is_scene(f) else laws).append(row)
    return laws, scenes


def report(rows):
    by = collections.defaultdict(list)
    for f, fn, ln, arr, op in rows:
        by[f].append(f"{fn}:{ln} {arr} {op}")
    return "\n".join(f"  {f} ({len(v)}): " + "; ".join(v[:12]) + (" ..." if len(v) > 12 else "")
                     for f, v in sorted(by.items()))


# ── the lint itself must work: each mutation it has to catch ────────────────────────────────────────────────
def test_the_scan_catches_a_direct_write_an_aliased_write_and_a_numpy_writer():
    src = '''
class W:
    def burn(self, m):
        self.smass[m] = 0.0                 # a direct set
    def cool(self, sl):
        E = self.E[sl]                      # a view
        E[1] -= 5.0
    def warm(self, sl):
        E = self.E[sl]
        E += 1.0                            # in place on the whole view
    def poke(self, i):
        np.add.at(self.E, i, 1.0)
        np.copyto(self.fvol, 0)
        np.multiply(self.E, 2, out=self.E)
    def swap(self):
        self.mat = self.mat.copy()
'''
    got = {(fn, arr, op) for _f, fn, _l, arr, op in scan(src, "x.py")}
    assert ("burn", "smass", "set") in got
    assert ("cool", "E", "aug") in got and ("warm", "E", "aug") in got
    assert ("poke", "E", "np.add.at") in got and ("poke", "fvol", "np.copyto") in got and ("poke", "E", "out=") in got
    assert ("swap", "mat", "rebind") in got


def test_the_scan_leaves_reads_and_copies_alone():
    src = '''
class W:
    def look(self, sl):
        t = self.E[sl] / 2.0
        u.mat = 1
        c = self.E.copy()
        c[0] = 1.0
        n = int((self.mat == 3).sum())
        e = self.E[sl].astype(float)
        e[0] += 1.0
        return t, n
'''
    assert scan(src, "x.py") == []


def test_the_scan_catches_a_numba_kernel_and_a_write_inside_one():
    src = '''
from numba import njit
@njit
def _apply(E, flux, n):
    for i in range(n):
        E[i] += flux[i]
class W:
    def go(self, flux):
        _apply(self.E, flux, 3)
    def look(self):
        return _peek(self.E)
'''
    got = {(fn, op) for _f, fn, _l, _a, op in scan(src, "x.py", kernel_names({"x.py": src}))}
    assert ("_apply", "aug") in got and ("go", "kernel _apply") in got
    assert not any(fn == "look" for fn, _op in got)


def test_the_gate_module_is_the_one_place_that_writes_and_the_scan_sees_it():
    rows = scan(_sources()[GATE], GATE)
    assert {r[3] for r in rows} >= {"E", "smass", "mat"}, "the gate writes E, mass and species: the scan must see it"
    laws, scenes = offenders()
    assert not any(r[0] == GATE for r in laws + scenes), "the gate is not an offender"


def test_every_allowed_entry_has_a_kind_and_a_reason_and_names_a_function_that_exists():
    srcs = _sources()
    funcs = {(f[:-3], n.name) for f, src in srcs.items() for n in ast.walk(ast.parse(src))
             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    for key, (kind, why) in ALLOWED.items():
        assert kind in KINDS and len(why) > 10, key
        assert key in funcs, "%s is listed but no such function exists: the entry is stale" % (key,)


def test_every_allowed_entry_still_writes_something_so_the_list_does_not_rot():
    srcs = _sources()
    ks = kernel_names(srcs)
    writers = {(f[:-3], r[1]) for f, src in srcs.items() if f != GATE for r in scan(src, f, ks)}
    stale = sorted(k for k in ALLOWED if k not in writers)
    assert not stale, "these entries no longer write E, mass or species outside the gate; delete them: %s" % stale


def test_the_own_list_only_shrinks():
    own = sorted(k for k, (kind, _w) in ALLOWED.items() if kind == "OWN")
    assert len(own) <= OWN_MAX, "OWN grew to %d: route the new writer through matter_change or name its books" % len(own)


# ── the report: every law that writes E or mass outside the gate ─────────────────────────────────────────────
def test_no_law_writes_E_or_mass_outside_the_gate_or_the_allowed_list():
    laws, scenes = offenders()
    n = len({(r[0], r[1]) for r in laws})
    assert not laws, ("\n%d writes in %d functions of %d modules write E, mass or species outside the gate and are "
                      "not in ALLOWED:\n%s\n(scene builders, listed apart: %d writes in %d modules)"
                      % (len(laws), n, len({r[0] for r in laws}), report(laws), len(scenes),
                         len({r[0] for r in scenes})))


if __name__ == "__main__":
    L, S = offenders()
    print("LAWS: %d writes, %d functions, %d modules" % (len(L), len({(r[0], r[1]) for r in L}), len({r[0] for r in L})))
    print(report(L))
    print("\nSCENE BUILDERS: %d writes, %d modules" % (len(S), len({r[0] for r in S})))
    print(report(S))
    sys.exit(0)
