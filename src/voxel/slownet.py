"""TIER 1: THE THERMAL NETWORK OF A REGION (wave 13, T5, spec 4.10).

With a living person in the room (a 80 W heat source) or an outside that is not
the 20 C reference, the lattice is never bit-still, so a night cannot be a
tier-0 skip. `thermal_net(w, region)` coarse-grains the lattice's own heat law
into an rc_net spec (slowforms.NetSpec), `slowforms.rc_advance_arrays` advances
it in closed form, and `write_back` puts the result into E with the energy
EXACT. Exact in HOW MUCH (relative to the lumped model), approximate in WHERE;
the bound against the tick law is a test, and the jump REFUSES where it cannot
be trusted.

NODES: (material kind, block of B cells per axis, connected component, and for
solids the layer index of the distance to the nearest different material,
capped at 4 so a 15 cm wall keeps its through-thickness gradient; for gas the
distance to the nearest surface, capped at GAS_LAYERS, so the air along a wall is its own
thin node and the film meets the boundary layer, not the room's bulk). A cell the lattice
gives a SKIN (`_surfaces`: Cs, Gsb) is two nodes, its core and its skin, joined by the
lattice's own Gsb; the faces the lattice gives to a skin end on it (w22 heat). C_A is the
sum of the cells' capacities; G_AB the parallel sum of the heat law's own FACE
conductances (solid|solid harmonic k plus radiation across gaps, solid|liquid
h; the AIR faces below), so no new tuned number. Every face that looks onto gas
radiates to the universe at the boundary temperature: a RADIATIVE link
`a (T^4 - Tb^4)`, re-linearised per step. The skin split of `_surfaces` is a node pair
(w22: SKIN_T makes the skin hold a semi-infinite wall's uptake, minutes not seconds, and a net that
left it out put a wall cell's whole capacity under the film); the write-back sets the skin offset.

THE AIR depends on temperature in the lattice itself, and so does its link here
(slowforms.NetDyn, read at the node temperatures of each step, the links of
the step taken at its mean by a fixed point): gas|gas still air plus the eddies
of still air plus TWIN_CONVECTION (the room's convection, which the twin does not simulate: an
effective conductivity that grows with the air's warmth, the estimate below; the lattice has no such
term, the gas flow carries it), surface|gas TWIN_FILM (the constant film of the twin, below) plus the radiation of hot gas (EPS_GAS), and the BUOYANT RISE
of the gas flow (hot gas hands its excess up at v = sqrt(g dx dT / T), which is the
speed of the flow's buoyancy over one cell) as a one-way link, live while the
lower node is the hotter. The net is solved implicitly, so the link needs no cap. An earlier version read
the eddies once at the start temperatures with a hand-set plume factor and was
60 % low on the room's air; the plume crosses a room in seconds, so the box
also grows to hold the whole closed air space it opens into (gas_reach) and a
jump that would still lose heat into the air of the ring is refused (escape).

WRITE-BACK keeps the sub-node shape and is exact in energy: every cell of node A
gets E_cell += c_cell dT_A, so the sum of dE_cell is C_A dT_A. After the write,
a cell within SETTLE (0.01 K) of its boundary value, in a node heading there,
is SNAPPED to the boundary value and the residue booked into `shed`, so tier 0
can resume (a proportional removal never reaches E == 0).

REFUSALS, checked before the jump:
  (a) a threshold row (ignition, boil, melt, freeze, oil flash) inside any
      cell's trajectory [start, steady] widened by the node's own spread;
  (b) the Biot number of a solid cluster with the RADIATIVE h at its current
      temperature, h L/k with L = V/A. Over BIOT_MAX it is refused unless the
      cluster resolves 3 or more layers (then the layer nodes carry the
      gradient). Only clusters that are thermally active (more than
      BIOT_ACTIVE_K away from the boundary, averaged over the cluster's open surface
      and not the worst cell of it) are asked;
  (c) any hosted process with needs_history whose box overlaps the region;
  (d) V2: the room's O2 against the twins' fluxes (v2_o2_ok);
  (e) ESCAPE: heat leaving the box into the air of the ring round it is more
      than ESCAPE_MAX of the air's heat budget (the ring is a sink at the
      boundary value, so a plume that reached it would be lost).
"""
import math
import weakref

import numpy as np
from . import bricks as _BR

from . import shutroom as SR
from . import slowforms as F
from .heat import FILM, RISE_MAX, NAT_VERT, NAT_VERT_T, NAT_UP, NAT_UP_T, NAT_DOWN
from .materials import (AIR, AIR_C, AMBIENT, BOIL, EPS_GAS, FLUID, FREEZE, GRAVITY,
                        H_CONV, MELT, NOFLUID, OIL, SIGMA, SOLID, TICK_S, WATER,
                        _ALPHA, _EMISS_ARR, _FEMISS_ARR, _FK_ARR, _FLK_ARR,
                        _IGN_ARR, _KSOLID_ARR, NMAT)


# THE TWIN'S CONVECTION (an estimate, wave 15 3e). The lattice has no eddy conductivity any more (the gas flow
# carries hot air); the twin, which jumps a room through minutes without ticking the flow, keeps ONE effective
# conductivity that grows with the air's warmth, W/m/K per K above 20 C, for the room-scale mixing it cannot see.
# The value is the old eddy law's (1000 AIR_C / 7500 = 0.16) and it holds the twin to the ticks of the flow within
# 5 percent (one cell a node) and 15 percent (blocks of two) on the constant-source room (tests/test_slownet.py,
# measured 3e); (u) as a source value: nothing here is a measurement of air.
TWIN_CONVECTION = 0.16

# THE TWIN'S SURFACE FILM (repair 3r). The lattice's surface film is the natural-convection law of audit F12
# (heat._hconv: h = 1.42 (dT / L)^(1/4) on a vertical face, Holman), and the twin reads it at the node temperatures
# (slowforms.NetDyn: the faces carry their length and axis). TWIN_FILM is the constant film of a net that carries no
# length (and the film the step control of the nonlinear piece reads: a film that moved with every degree made the
# control halve its step and the jump 30 times slower, so the control keeps this constant and only the solve moves with
# the film). 1.42 (3 K / 0.05 m)^(1/4) = 4.0 W/m2K, the law at the difference the twin's rooms live at (u).
TWIN_FILM = 4.0
# The film's 1/4 power has an infinite slope at dT = 0 and G = 0 there, which a relinearised implicit step cannot use:
# dT is floored at NAT_DT_FLOOR kelvin for the film only. The flux h dT is then at most 1.42 (0.1/0.05)^(1/4) x 0.1 =
# 0.17 W/m2 where the law would give less. (u: 0.02, 0.1 and 0.5 K give 14, 15 and 19 percent on the plume test.)
NAT_DT_FLOOR = 0.1

K0 = 273.15
SETTLE_K = 0.01                 # the 'settle' row: a cell this close to its boundary is snapped
BIOT_MAX = 0.1                  # above this a lump is not a lump
BIOT_ACTIVE_K = 1.0             # a cluster this close to its steady state is not asked
V2_O2_MAX = 0.05                # a jump may use at most 5 % of a room's volume in O2 (1.2 % is fine, 12 % is not)
O2_PER_L_AIR = 0.2095           # litres of O2 per litre of fresh air
LAYERS = 4
# The boundary layers of the air along a surface (`_layers_gas`): the layers 0 .. GAS_LAYERS-2 are one cell of gas each, the
# rest of a block is the room's bulk. A block of B cells lumped at a wall gives the film the bulk's temperature; measured on
# a closed box 2 K warm against the ticks (100 s, blocks of 4): 4 layers +8.0 percent of the heat the air gives the walls,
# 6 layers +4.9, 8 layers +4.6 (a net of single cells +2.6): 6 is the knee (u, measured in w22/heat/box.py).
GAS_LAYERS = 6
WIND_DECAY_S = 60.0            # a jump at least this long forgets the warm-air wind


class NetResult:
    """The coarse-grained region. Plain data (numpy arrays), not stored in w."""
    __slots__ = ("box", "spec", "node_of", "T0", "Cn", "kind", "spread_lo", "spread_hi", "cell_Cs", "cell_Cb", "cell_Ts",
                 "cell_Tc", "skin_of", "clu_wt",
                 "ncell", "B", "refusals", "cell_C", "cell_T", "layer", "clusters",
                 "owned_cells", "tb", "cluster_id", "alpha", "dx", "skip", "skip_node", "rad_star",
                 "star_why")

    def __init__(self):
        self.refusals = []
        self.rad_star = None            # (n,) W/K^4 of the radiative links of the shut room's star, or None
        self.star_why = ""              # why a sealed room is NOT run as a star ("" = it is, or there is none)


def _neighbours_any(mask):
    """cells that have a True 6-neighbour (not themselves)."""
    n = np.zeros(mask.shape, bool)
    n[1:] |= mask[:-1]
    n[:-1] |= mask[1:]
    n[:, 1:] |= mask[:, :-1]
    n[:, :-1] |= mask[:, 1:]
    n[:, :, 1:] |= mask[:, :, :-1]
    n[:, :, :-1] |= mask[:, :, 1:]
    return n


def _components(kind, blk):
    return _components_raw(kind, blk)


def _components_raw(kind, blk):
    """Connected components of equal `kind` (and equal `blk` when given), by
    min-label propagation, numpy only. Returns an int array of labels."""
    shape = kind.shape
    lab = np.arange(kind.size, dtype=np.int64).reshape(shape)
    pairs = []
    for axis in range(3):
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[axis], b[axis] = slice(None, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        same = kind[a] == kind[b]
        if blk is not None:
            same &= blk[a] == blk[b]
        pairs.append((a, b, same))
    for _ in range(kind.size + 1):
        changed = False
        for a, b, same in pairs:
            la, lb = lab[a], lab[b]
            lo = np.minimum(la, lb)
            m = same & ((la != lo) | (lb != lo))
            if m.any():
                changed = True
                np.minimum(la, np.where(same, lo, la), out=la)
                np.minimum(lb, np.where(same, lo, lb), out=lb)
        if not changed:
            break
    return lab


def _layers(mat, solid, slot="layers"):
    return _layers_raw(mat, solid)


def _layers_raw(mat, solid):
    """Layer index of each solid cell: 0 where it touches a different material
    (or the edge of the box), k where it is k steps in, LAYERS-1 and deeper = core."""
    pad = np.pad(mat, 1, constant_values=255)
    own = mat
    diff = np.zeros(mat.shape, bool)
    for axis in range(3):
        for sgn in (-1, 1):
            sl = [slice(1, -1)] * 3
            sl[axis] = slice(0, -2) if sgn < 0 else slice(2, None)
            diff |= pad[tuple(sl)] != own
    layer = np.full(mat.shape, LAYERS - 1, np.int8)
    cur = solid & diff
    layer[cur] = 0
    done = cur.copy()
    for k in range(1, LAYERS - 1):
        nxt = solid & ~done & _neighbours_any(cur)
        layer[nxt] = k
        done |= nxt
        cur = nxt
    layer[~solid] = 0
    return layer


def _layers_gas(gas):
    """Layer index of each gas cell: 0 where it touches a surface (a solid or a liquid cell, or the edge of the box), k where it
    is k steps off the surface through gas, GAS_LAYERS-1 and deeper = the room's bulk. The film of a surface acts on the layer of
    air next to it, and the bulk reaches it through the gas | gas links (still air plus the twin's eddies): one block of
    several cells at a wall gave the film the bulk's temperature and took 2 to 3 times the heat the lattice's boundary layer
    passes (w22 heat, measured on the MVP-1 room)."""
    pad = np.pad(gas, 1, constant_values=False)
    diff = np.zeros(gas.shape, bool)
    for axis in range(3):
        for sgn in (-1, 1):
            sl = [slice(1, -1)] * 3
            sl[axis] = slice(0, -2) if sgn < 0 else slice(2, None)
            diff |= ~pad[tuple(sl)]
    nl = GAS_LAYERS
    layer = np.full(gas.shape, nl - 1, np.int8)
    cur = gas & diff
    layer[cur] = 0
    done = cur.copy()
    for k in range(1, nl - 1):
        nxt = gas & ~done & _neighbours_any(cur)
        layer[nxt] = k
        done |= nxt
        cur = nxt
    layer[~gas] = 0
    return layer


DEFAULT_HORIZON_S = 12 * 3600.0      # a night and a bit: how far heat can walk, for the pad
PAD_MAX = 8                          # cells


def diffusion_pad(w, horizon_s):
    """Cells of margin so heat cannot walk out of the box in `horizon_s`:
    1 + two diffusion lengths of the most diffusive solid, capped. What does
    leave is carried by the boundary links to the ring (at the boundary value)."""
    from .materials import SOLID
    alpha = max(SOLID[m][2] / (SOLID[m][0] * SOLID[m][1] * 1000.0)
                for m in SOLID if m != AIR and SOLID[m][0] > 100.0)
    dx = 0.1 * w.scale
    return int(min(PAD_MAX, 1 + math.ceil(2.0 * math.sqrt(alpha * horizon_s) / dx)))


GAS_CELLS_MAX = 250000               # the most air cells of an enclosure a net will take whole
ESCAPE_MAX = 0.05                    # heat leaving into the air of the ring may be this share of the air's heat budget


def gas_reach(w, box, cap=None):
    """The bounding box (three slices) of every air cell connected to the air
    inside `box` (flood fill through air), or None when that air is more than
    `cap` cells (the room is not closed in any useful sense). Heat in air does
    not stop at a diffusion length: a plume crosses a room in seconds."""
    cap = GAS_CELLS_MAX if cap is None else cap
    free = w.mat == AIR
    reach = np.zeros(w.shape, bool)
    reach[box] = free[box]
    count = int(reach[box].sum())
    if count == 0:
        return None
    lo = np.array([s.start or 0 for s in box])
    hi = np.array([s.stop if s.stop is not None else n for s, n in zip(box, w.shape)])
    while True:
        wl, wh = np.maximum(lo - 1, 0), np.minimum(hi + 1, w.shape)
        win = tuple(slice(int(a), int(b)) for a, b in zip(wl, wh))
        r, f = reach[win], free[win]
        new = _neighbours_any(r) & f & ~r
        if not new.any():
            break
        reach[win] = r | new
        count += int(new.sum())
        if count > cap:
            return None
        pos = np.argwhere(new) + wl
        lo = np.minimum(lo, pos.min(axis=0))
        hi = np.maximum(hi, pos.max(axis=0) + 1)
    return tuple(slice(int(a), int(b)) for a, b in zip(lo, hi))


def grow_to_enclosure(w, box, pad):
    """`box` grown by `pad`, and then to hold the whole air space it opens into
    (when that is a closed room of at most GAS_CELLS_MAX cells), and the pad
    again round that."""
    first = _grown(box, w.shape, pad)
    reach = gas_reach(w, first)
    if reach is None:
        return first
    lo = [min(a.start, b.start) for a, b in zip(first, reach)]
    hi = [max(a.stop, b.stop) for a, b in zip(first, reach)]
    return _grown(tuple(slice(a, b) for a, b in zip(lo, hi)), w.shape, pad)


def default_region(w, pad=None, horizon_s=DEFAULT_HORIZON_S):
    """The hot window grown by `pad` cells (default: the diffusion pad for
    `horizon_s`) and to the closed air space it touches: every cell with E != 0
    and a margin the heat will not leave."""
    if not bool(w.E.any()):
        return None
    return grow_to_enclosure(w, w._window(w.E != 0, 0),
                             diffusion_pad(w, horizon_s) if pad is None else pad)


def _grown(sl, shape, k=1):
    return tuple(slice(max((s.start or 0) - k, 0), min((s.stop if s.stop is not None else n) + k, n))
                 for s, n in zip(sl, shape))


def face_arrays(w, sl, u=None, T=None, dyn=False, split=False):
    """The heat law's own face conductances (W/K) inside the box `sl`, linearised
    at the temperatures T (default: the world's), for the three axes. Returns
    [(ia, ib, G)] with flat indices into the box. Also the radiation-to-world
    coefficient a_i (W/K^4) of every cell and the surface bundle `u`.

    With dyn=True the faces that depend on temperature (gas | gas and surface |
    gas, and the buoyant rise of hot air) are NOT in the G of the list (it holds
    only the fixed part, zero there) and come back as a fifth value: a list of
    (ia, ib, kind, c, side) with the kinds of slowforms.NetDyn.

    With split=True (the net's kept build) the solid | solid RADIATION, the one term of a fixed face that reads the
    temperature, is left out of G and returned instead, as a sixth value: per axis (flat positions into that axis's
    face list, `void * emissivity` of each), so that G(position) + vme * 4 SIGMA tm^3 A (tm the faces' mean
    temperature in K, A the face area) is the G of split=False to the bit. Only the faces that radiate are listed."""
    u = w._surfaces(sl) if u is None else u
    T = (AMBIENT + w.E[sl] / u.C).astype(np.float64) if T is None else T
    solid, wet, gas = u.solid, u.wet, u.gas
    mat, fl, af, void = u.mat, u.fl, u.af.astype(np.float64), u.void.astype(np.float64)
    dx = 0.1 * w.scale
    A = dx * dx
    k_sol = _KSOLID_ARR[mat].astype(np.float64)
    k_liq = _FLK_ARR[fl].astype(np.float64)
    # the twin keeps its convection conductivity unless the gate is off AND the momentum is on (the old rule)
    eddy = (TWIN_CONVECTION if (w.gas_flow or not w.gas_momentum) else 0.0) * np.maximum(T - AMBIENT, 0.0)
    k = np.where(solid, k_sol, k_liq)
    k = np.where(gas, float(_KSOLID_ARR[AIR]) + eddy, k)
    h_liq = _FK_ARR[fl].astype(np.float64)
    eps = _EMISS_ARR[mat].astype(np.float64)
    out, dynf, rads = [], [], []
    shape = T.shape
    idx = np.arange(T.size, dtype=np.int64).reshape(shape)
    c_air = AIR_C * w.vox_l
    for axis in range(3):
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[axis], b[axis] = slice(None, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        sa, sb, ga, gb, wa, wb = solid[a], solid[b], gas[a], gas[b], wet[a], wet[b]
        ka, kb = k[a], k[b]
        G = 2.0 * ka * kb / np.maximum(ka + kb, 1e-12) * dx
        ss = sa & sb
        Ta, Tb_ = T[a], T[b]
        vme = None
        if ss.any():
            if split:
                vme = np.maximum(void[a], void[b]) * np.minimum(eps[a], eps[b])
            else:
                tm = 0.5 * (Ta + Tb_) + K0
                rad = (np.maximum(void[a], void[b]) * np.minimum(eps[a], eps[b])
                       * 4.0 * SIGMA * tm ** 3 * A)
                G = np.where(ss, G + rad, G)
        sw = (sa & wb) | (wa & sb)
        if sw.any():
            G = np.where(sw, np.where(wa, h_liq[a], h_liq[b]) * A * af[a] * af[b], G)
        sg = ((sa | wa) & gb) | (ga & (sb | wb))
        if sg.any():
            tka, tkc = Ta + K0, Tb_ + K0
            gas_hot = np.where(ga, Ta > Tb_, Tb_ > Ta)
            rad = np.where(gas_hot, EPS_GAS * SIGMA * (tka * tka + tkc * tkc) * (tka + tkc), 0.0)
            G = np.where(sg, (H_CONV + rad) * A * af[a] * af[b], G)
        if dyn:
            gg = ga & gb & ~sg
            # the surface film's length: the solid (or wet) cell's own convection length, m (shapeclass); with the axis
            # of the face it tells the film a vertical face from a horizontal one (F12, `heat._hconv`)
            Lsurf = np.where(ga, u.Lc[b], u.Lc[a]).astype(np.float64)
            for mask, kind, cc, side in ((gg, 0, np.full(G.shape, dx), np.zeros(G.shape, bool)),
                                         (sg, 1, A * af[a] * af[b], ga)):
                if mask.any():
                    dynf.append((idx[a][mask], idx[b][mask], kind, cc[mask], side[mask],
                                 Lsurf[mask], np.full(int(mask.sum()), axis, np.int8)))
            G = np.where(gg | sg, 0.0, G)
            gone = gg | sg
            if axis == 2:
                both_air = (mat[a] == AIR) & (mat[b] == AIR)
                if both_air.any():
                    n_ = int(both_air.sum())
                    dynf.append((idx[a][both_air], idx[b][both_air], 2, np.full(n_, c_air),
                                 np.ones(n_, bool), np.zeros(n_), np.full(n_, 2, np.int8)))
        out.append((idx[a].ravel(), idx[b].ravel(), G.ravel()))
        if split:
            # a later law overrides G where the face is liquid or gas (the radiation then never was in it)
            live = ss & ~sw & ~sg if vme is None else ss & ~sw & ~sg & (vme > 0.0)
            if dyn:
                live &= ~gone
            pos = np.flatnonzero(live.ravel()) if vme is not None else np.zeros(0, np.int64)
            rads.append((pos, vme.ravel()[pos] if vme is not None else np.zeros(0)))
    e = np.where(solid, eps, _FEMISS_ARR[fl].astype(np.float64))
    rad_from = (solid | wet) & (u.n_gas > 0)
    a_i = np.where(rad_from, e * SIGMA * A * af * u.n_gas, 0.0)
    if dyn:
        return (out, a_i, u, T, dynf, rads) if split else (out, a_i, u, T, dynf)
    return (out, a_i, u, T, rads) if split else (out, a_i, u, T)


def _threshold_rows(mat_present, fl_present, has_fuel, has_water):
    """The temperatures (C) at which something other than temperature changes."""
    rows = []
    for m in mat_present:
        m = int(m)
        if m < NMAT and np.isfinite(_IGN_ARR[m]) and has_fuel.get(m, False):
            rows.append((float(_IGN_ARR[m]), f"ignition of mat {m}"))
        if m in MELT:
            rows.append((float(MELT[m][0]), f"melting of mat {m}"))
    for f in fl_present:
        f = int(f)
        if f == WATER and has_water:
            rows.append((float(BOIL), "water boils"))
        if f == OIL:
            rows.append((float(FLUID[OIL][3]), "oil flash"))
        if f in FREEZE:
            rows.append((float(FREEZE[f][0]), "freezing of molten metal"))
    return rows


def _DYN_CONSTS(dx, flow=True, momentum=False):
    """The constants of the temperature-dependent faces (slowforms.NetDyn.k):
    the heat law's own numbers, none new."""
    return dict(dx=dx, k_air=float(_KSOLID_ARR[AIR]), eddy=(TWIN_CONVECTION if (flow or not momentum) else 0.0), t0=AMBIENT,
                h_conv=TWIN_FILM, eps_gas=EPS_GAS, sigma=SIGMA, grav=GRAVITY, tick_s=TICK_S,
                rise_max=None if flow else RISE_MAX,
                nat=(NAT_VERT, NAT_VERT_T, NAT_UP, NAT_UP_T, NAT_DOWN), nat_floor=NAT_DT_FLOOR)


# THE STRUCTURE OF A NET IS KEPT PER WORLD (w16/nethold, reply 17 cut b). The components, the layers, the node
# numbering, the faces between nodes and their conductances, the dynamic faces and the solid clusters are functions of
# the MATTER of the region (and of which cells are a twin's bodies), not of its temperatures: a room that is only
# warming has the same structure at every fold. What was kept before was the last result of each step with a COPY
# of its inputs, compared array by array on every call (about 9.6 MB copied and compared per net). Now one record
# per world is kept, and it is known by a KEY made of what the structure is a function of, in the identity pattern of
# bricks.claim_key: the matter epoch, the body generation, who the geometry and the heat capacity are (weak
# references, shape and dtype, never an address: an address is handed to a new array once the old one is freed), the
# region box and how it is blocked, the cells of the twin's bodies, and the constants of the law. A change in any
# part is a different key, and the net is built again (tests/test_slownet_kept.py drops each part in turn and shows
# that the stale record would be served). The only temperature term of a fixed face, the radiation between two solid
# cells, is added at each call (face_arrays split=True), so a net from the kept record is the net of a rebuild to the
# bit (tests/test_slownet_kept.py).
_NETC = weakref.WeakKeyDictionary()          # world -> _Kept


class _Ref:
    """An object known by a weak reference: equal when both are alive and the very same object."""
    __slots__ = ("ref",)
    __hash__ = None

    def __init__(self, o):
        self.ref = weakref.ref(o)

    def __eq__(self, o):
        r = self.ref()
        return isinstance(o, _Ref) and r is not None and r is o.ref()


class _Kept:
    __slots__ = ("key", "st", "carry")

    def __init__(self, key, st):
        self.key, self.st = key, st
        self.carry = {}              # what a jump hands to the next one while the key holds (the step `hold`)


# The parts of the key, in order: (name, function of the context). A test removes one to show it is needed.
_KEY_PARTS = (
    ("matter_epoch", lambda c: c["bricks"].epoch["matter"]),
    ("body_gen", lambda c: c["bricks"].body_gen),
    ("heat_capacity", lambda c: _BR._Who(c["C"])),
    ("geometry", lambda c: _Ref(c["geo"])),
    ("box", lambda c: tuple((s.start, s.stop) for s in c["sl"])),
    ("blocking", lambda c: (c["B"], c["max_nodes"])),
    ("skip", lambda c: c["sk_idx"].tobytes()),
    ("law", lambda c: (bool(c["w"].gas_flow), bool(c["w"].gas_momentum), float(c["w"].scale), float(c["w"].vox_l))),
)


def _net_key(w, sl, B, max_nodes, sk_idx):
    geo = w._surface_geometry()
    ctx = {"w": w, "bricks": _BR.state(w), "C": w.heat_capacity(), "geo": geo, "sl": sl, "B": B,
           "max_nodes": max_nodes, "sk_idx": sk_idx}
    return tuple((name, fn(ctx)) for name, fn in _KEY_PARTS)


def _skip_cells(sl, shape, skip):
    """(sorted unique flat indices into the box of the skipped cells that lie in it, the boolean mask)."""
    sk_reg = np.zeros(shape, bool)
    if skip is not None and len(skip):
        sc = np.asarray(skip, np.int64).reshape(-1, 3) - np.array([s.start or 0 for s in sl])
        ok = ((sc >= 0) & (sc < np.array(shape))).all(axis=1)
        sk_reg[tuple(sc[ok].T)] = True
    return np.flatnonzero(sk_reg.ravel()), sk_reg


def _ro(a):
    a.flags.writeable = False
    return a


class _Struct:
    """What a net is a function of matter alone (see above). Arrays shared with a NetResult are read-only."""
    __slots__ = ("kind", "sk_reg", "B", "lay", "node_of", "n", "Cn", "ncell", "skip_node", "kn", "alpha", "order",
                 "starts", "C", "inside", "big", "a_i", "faces", "uk_r", "uk_c", "d_link", "nfix", "inv_fix",
                 "dyn_arrays", "has_e_node", "clu", "rad_base", "ring_cells", "wflat", "Cs", "Cb", "skin_of", "skin_G",
                 "rad_node", "s_cells", "s_order", "s_starts", "n_core")


def _build_struct(w, sl, big, u, B, max_nodes, sk_reg):
    st = _Struct()
    C = u.C.astype(np.float64)
    mat, fl = u.mat, u.fl
    solid, wet = u.solid, u.wet
    shape = mat.shape
    kind = np.where(solid, mat.astype(np.int64), np.where(wet, 100 + fl.astype(np.int64), 0))
    kind = np.where(sk_reg, 500, kind) if sk_reg.any() else kind
    ncell = mat.size
    if B is None:
        B = max(1, int(math.ceil((ncell / max_nodes) ** (1.0 / 3.0))))
    ix, iy, iz = np.indices(shape)
    nby, nbz = -(-shape[1] // B), -(-shape[2] // B)
    blk = ((ix // B) * nby + (iy // B)) * nbz + (iz // B)
    lab = _components(kind, blk) if B > 1 else np.arange(ncell, dtype=np.int64).reshape(shape)
    lay = _layers(mat, solid) if B > 1 else np.zeros(shape, np.int8)
    if B > 1:
        lay = np.where(u.gas, _layers_gas(u.gas), lay)
    # THE SKIN IS A NODE OF THE NET (w22 heat). The lattice keeps a thin skin on every surface cell (`_surfaces`: Cs, its
    # path to the core Gsb; SKIN_T is the semi-infinite wall's uptake in the two numbers), and a surface meets the gas with
    # its skin: the film warms the skin, the skin hands heat to the core. A net that gives the cell one node puts the whole
    # cell's capacity under the film and overshoots the wall's uptake (the 300 s fold of the MVP-1 room took 17 percent too
    # much into its walls). So a cell with a skin has TWO nodes here, the core (C - Cs) and the skin (Cs), joined by the
    # lattice's Gsb; the faces that the lattice law gives to a cell's skin (`ua`: a solid beside a non-solid, a liquid
    # beside gas) end on the skin node; the radiation to the universe leaves the skin.
    f64 = np.float64
    Cs_c = np.where(u.has & ~sk_reg, u.Cs.astype(f64), 0.0)
    has_s = Cs_c > 0.0
    Cb_c = C - Cs_c
    key = np.stack([kind.ravel(), blk.ravel(), lab.ravel(), lay.ravel().astype(np.int64)], axis=1)
    hs_flat = np.flatnonzero(has_s.ravel())
    key2 = np.concatenate([np.concatenate([key, np.zeros((ncell, 1), np.int64)], axis=1),
                           np.concatenate([key[hs_flat], np.ones((len(hs_flat), 1), np.int64)], axis=1)])
    inv2 = np.unique(key2, axis=0, return_inverse=True)[1].ravel().astype(np.int64)
    node_of = inv2[:ncell]
    skin_of = np.full(ncell, -1, np.int64)
    skin_of[hs_flat] = inv2[ncell:]
    n = int(inv2.max()) + 1
    Cn = np.bincount(node_of, Cb_c.ravel(), n) + np.bincount(skin_of[hs_flat], Cs_c.ravel()[hs_flat], n)
    st.kind, st.sk_reg, st.B, st.lay, st.node_of, st.n, st.Cn, st.C = kind, sk_reg, B, lay, node_of, n, Cn, C
    st.Cs, st.Cb, st.skin_of = Cs_c, Cb_c, skin_of
    st.ncell = np.bincount(node_of, minlength=n) + np.bincount(skin_of[hs_flat], minlength=n)
    st.skip_node = np.zeros(n, bool)
    st.skip_node[node_of[sk_reg.ravel()]] = True
    kn = np.zeros(n, np.int64)
    kn[node_of] = kind.ravel()
    kn[skin_of[hs_flat]] = 1000 + kind.ravel()[hs_flat]
    st.kn = kn
    st.rad_node = np.where(skin_of >= 0, skin_of, node_of)
    st.s_cells = hs_flat
    st.s_order = np.argsort(skin_of[hs_flat], kind="stable")
    st.s_starts = np.r_[0, np.flatnonzero(np.diff(skin_of[hs_flat][st.s_order])) + 1] if len(hs_flat) else np.zeros(0, np.int64)
    st.order = np.argsort(node_of, kind="stable")
    st.starts = np.r_[0, np.flatnonzero(np.diff(node_of[st.order])) + 1]
    # The diffusivity of each material id, as long as the padded tables (a cell's id indexes it). The ids the OLD
    # dict knows (NMAT of them) keep the dict's own python-float formula, bit for bit; the dict has no key past
    # them (ICE is id 12 and lives in the arrays only), so the rest comes from the padded _ALPHA (a copy).
    a_sol = np.array(_ALPHA)
    a_sol[:NMAT] = [SOLID[m][2] / (SOLID[m][0] * SOLID[m][1] * 1000.0) if SOLID[m][0] > 0 else 0.0
                    for m in range(NMAT)]
    a_cell = np.where(solid, a_sol[mat], np.where(wet, 1.4e-7, 2.2e-5))   # gas: still air
    st.alpha = (np.bincount(node_of, (a_cell * Cb_c).ravel(), n)
                + np.bincount(skin_of[hs_flat], (a_cell * Cs_c).ravel()[hs_flat], n)) / Cn
    # ---- the faces of the box and the ring round it
    ub = w._surfaces(big)
    Tb_ = (AMBIENT + w.E[big] / ub.C).astype(np.float64)
    inside = tuple(slice((s.start or 0) - (b.start or 0), (s.start or 0) - (b.start or 0) + (s.stop - (s.start or 0)))
                   for s, b in zip(sl, big))
    nb_all = np.full(Tb_.shape, -1, np.int64)
    nb_all[inside] = node_of.reshape(shape)
    faces, a_big, _, _, dynf, rads = face_arrays(w, big, ub, Tb_, dyn=True, split=True)
    st.a_i = np.where(sk_reg, 0.0, a_big[inside])
    nb_flat = nb_all.ravel()
    skin_all = np.full(Tb_.shape, -1, np.int64)
    skin_all[inside] = skin_of.reshape(shape)
    skin_flat = skin_all.ravel()
    sol_f, wet_f, gas_f = ub.solid.ravel(), ub.wet.ravel(), ub.gas.ravel()

    def ends(ia, ib):
        """The node at each end of a face: the lattice meets a non-solid neighbour (a liquid beside gas) with the SKIN of a
        cell (`ua` and `uc` of `heat._law_conduct`), every other face is between cores."""
        na, nb = nb_flat[ia], nb_flat[ib]
        ua = (sol_f[ia] & ~sol_f[ib]) | (wet_f[ia] & gas_f[ib])
        uc = (sol_f[ib] & ~sol_f[ia]) | (wet_f[ib] & gas_f[ia])
        sa_, sb_ = skin_flat[ia], skin_flat[ib]
        return np.where(ua & (sa_ >= 0), sa_, na), np.where(uc & (sb_ >= 0), sb_, nb)
    sk_big = np.zeros(Tb_.shape, bool)
    sk_big[inside] = sk_reg
    sk_flat = sk_big.ravel()
    # world flat index of every cell of the big box (the temperature of a radiating face is read there)
    gx, gy, gz = np.meshgrid(*(np.arange(s.start or 0, s.stop) for s in big), indexing="ij")
    wflat = np.ravel_multi_index((gx.ravel(), gy.ravel(), gz.ravel()), w.shape)
    f_lo, f_hi = [], []
    per_axis = []                                      # (G[m], (pos, vme, cellA, cellB), G[edge_a], .., G[edge_b], ..)
    for (ia, ib, G), (rpos, rvme) in zip(faces, rads):
        na, nb = ends(ia, ib)
        live = ~(sk_flat[ia] | sk_flat[ib])
        m = (na != nb) & (na >= 0) & (nb >= 0) & live
        f_lo.append(np.minimum(na[m], nb[m]))
        f_hi.append(np.maximum(na[m], nb[m]))
        edge_a, edge_b = (na >= 0) & (nb < 0) & live, (nb >= 0) & (na < 0) & live
        parts = []
        for sel, nodes in ((m, None), (edge_a, na), (edge_b, nb)):
            keep = sel[rpos]                           # the radiating faces that this selection takes
            rank = np.cumsum(sel) - 1                  # position of a face inside G[sel]
            rp = rpos[keep]
            parts.append((G[sel], rank[rp], rvme[keep], wflat[ia[rp]], wflat[ib[rp]],
                          None if nodes is None else nodes[sel]))
        per_axis.append(parts)
    st.faces = per_axis
    # the skin | core link of every skinned cell: the lattice's own Gsb (W/K), carried as one more fixed face group
    st.skin_G = u.Gsb.astype(np.float64).ravel()[hs_flat]
    f_lo.append(np.minimum(skin_of[hs_flat], node_of[hs_flat]))
    f_hi.append(np.maximum(skin_of[hs_flat], node_of[hs_flat]))
    d_lo, d_hi, d_kind, d_c, d_side, d_L, d_ax = [], [], [], [], [], [], []       # internal dynamic faces
    e_node, e_kind, e_c, e_side, e_L, e_ax = [], [], [], [], [], []               # dynamic faces onto the boundary
    for ia, ib, kd, cc, side, Lf, axf in dynf:
        na, nb = ends(ia, ib)
        live = ~(sk_flat[ia] | sk_flat[ib])
        m = (na != nb) & (na >= 0) & (nb >= 0) & live
        swap = na[m] > nb[m]                           # `side` is about the first cell
        d_lo.append(np.minimum(na[m], nb[m]))
        d_hi.append(np.maximum(na[m], nb[m]))
        d_kind.append(np.full(int(m.sum()), kd, np.int8))
        d_c.append(cc[m])
        d_side.append(np.where(swap, ~side[m], side[m]))
        d_L.append(Lf[m])
        d_ax.append(axf[m])
        for sel, node, sd in (((na >= 0) & (nb < 0) & live, na, side),
                              ((nb >= 0) & (na < 0) & live, nb, ~side)):
            if sel.any():
                e_node.append(node[sel])
                e_kind.append(np.full(int(sel.sum()), kd, np.int8))
                e_c.append(cc[sel])
                e_side.append(sd[sel])
                e_L.append(Lf[sel])
                e_ax.append(axf[sel])
    cat = lambda xs, dt: np.concatenate(xs) if xs else np.zeros(0, dt)      # noqa: E731
    lo_all = cat(f_lo + d_lo, np.int64)
    hi_all = cat(f_hi + d_hi, np.int64)
    if len(lo_all):
        uk, inv = np.unique(lo_all * n + hi_all, return_inverse=True)
        inv = inv.ravel()
        st.nfix = sum(len(x) for x in f_lo)
        st.inv_fix = inv[:st.nfix]
        st.uk_r, st.uk_c = uk // n, uk % n
        st.d_link = inv[st.nfix:]
    else:
        st.nfix = 0
        st.inv_fix = np.zeros(0, np.int64)
        st.uk_r = st.uk_c = np.zeros(0, np.int64)
        st.d_link = np.zeros(0, np.int64)
    en = cat(e_node, np.int64)
    st.has_e_node = bool(e_node)
    st.dyn_arrays = (np.concatenate([cat(d_kind, np.int8), cat(e_kind, np.int8)]),
                     np.concatenate([st.d_link, np.full(len(en), -1, np.int64)]),
                     np.concatenate([cat(d_lo, np.int64), en]),
                     np.concatenate([cat(d_hi, np.int64), np.full(len(en), -1, np.int64)]),
                     np.concatenate([cat(d_c, float), cat(e_c, float)]),
                     np.concatenate([cat(d_side, bool), cat(e_side, bool)]),
                     np.concatenate([cat(d_L, float), cat(e_L, float)]),
                     np.concatenate([cat(d_ax, np.int8), cat(e_ax, np.int8)]))
    st.rad_base = np.bincount(st.rad_node, st.a_i.ravel(), n)
    st.clu = _clusters_struct(w, u, sk_reg)
    st.wflat = None
    for a in (st.kind, st.lay, st.node_of, st.order, st.starts, st.C, st.inv_fix, st.uk_r, st.uk_c, st.d_link,
              st.a_i, st.rad_base, st.ncell, st.alpha, st.kn, st.skip_node, st.Cn, st.skin_of, st.rad_node, st.skin_G, st.s_cells,
              st.s_order, st.s_starts, *st.dyn_arrays):
        _ro(a)
    return st


def _kept_struct(w, sl, big, u, B, max_nodes, skip):
    """The _Struct of this region for this world: the kept one when its key is the key of now, else a new one."""
    sk_idx, sk_reg = _skip_cells(sl, u.mat.shape, skip)
    key = _net_key(w, sl, B, max_nodes, sk_idx)
    k = _NETC.get(w)
    if k is not None and k.key == key:
        return k, False
    k = _Kept(key, _build_struct(w, sl, big, u, B, max_nodes, sk_reg))
    _NETC[w] = k
    return k, True


def _face_g(w, st, big):
    """The fixed conductances of the net, from the kept faces and the temperatures of now: (g per link,
    gb per node). The radiation of solid | solid faces is the one term that reads the temperature."""
    n = st.n
    E = w.E.reshape(-1)
    Cw = w.heat_capacity().reshape(-1)
    dx = 0.1 * w.scale
    A = dx * dx
    fixed, gb = [], np.zeros(n)
    for parts in st.faces:
        gs = []
        for G, rank, vme, ca, cb, nodes in parts:
            if len(rank):
                Ta = (AMBIENT + E[ca] / Cw[ca]).astype(np.float64)
                Tb_ = (AMBIENT + E[cb] / Cw[cb]).astype(np.float64)
                tm = 0.5 * (Ta + Tb_) + K0
                G = G.copy()
                G[rank] = G[rank] + vme * 4.0 * SIGMA * tm ** 3 * A
            gs.append(G)
        fixed.append(gs[0])
        gb += np.bincount(parts[1][5], gs[1], n) + np.bincount(parts[2][5], gs[2], n)
    fixed.append(st.skin_G)
    return fixed, gb


def _clusters_struct(w, u, sk_reg):
    """The matter half of `_solid_clusters` (the temperatures are read at each call), or None when no solid."""
    solid = u.solid & ~sk_reg
    if not solid.any():
        return None
    mat = u.mat
    kind = np.where(solid, mat.astype(np.int64), -1)
    lab = _components(kind, None)
    dx = 0.1 * w.scale
    lab_s = lab[solid]
    uniq, inv = np.unique(lab_s, return_inverse=True)
    inv = inv.ravel()
    nclu = len(uniq)
    cnt = np.bincount(inv, minlength=nclu)
    area = np.bincount(inv, (u.n_out[solid] * u.af[solid]).astype(np.float64), nclu) * dx * dx
    lay = _layers(mat, solid, "layers_clusters")
    lmax = np.zeros(nclu, np.int64)
    np.maximum.at(lmax, inv, lay[solid].astype(np.int64))
    kk = np.zeros(nclu)
    kk[inv] = _KSOLID_ARR[mat[solid]]
    eps = np.zeros(nclu)
    eps[inv] = _EMISS_ARR[mat[solid]]
    first = np.zeros((nclu, 3), np.int64)
    pos = np.argwhere(solid)
    first[inv[::-1]] = pos[::-1]
    cid = np.full(solid.shape, -1, np.int64)
    cid[solid] = inv
    return dict(solid=solid, inv=inv, nclu=nclu, cnt=cnt, area=area, lmax=lmax, kk=kk, eps=eps, first=first, cid=cid,
                dx=dx, wt=(u.n_out * u.af).astype(np.float64))


def thermal_net(w, region=None, B=None, max_nodes=2000, sources=(), tb=AMBIENT,
                horizon_s=DEFAULT_HORIZON_S, skip=None, star="auto"):
    """Coarse-grain the lattice heat law of the box `region` (default: the hot
    window grown by the diffusion pad of `horizon_s`) into a NetResult, or
    return one whose `refusals` says why not. `sources`: [(cell (x, y, z) or an
    (N, 3) array of cells, watts)] in world cells (a twin's heat). The faces
    between the box and the ring of cells around it become links to the
    boundary at `tb`; the ring must be at the boundary value (E == 0).

    `skip` (wave 13, C10): an (N, 3) array of world cells that the net must NOT
    touch, the flesh of the bodies a body-heat twin carries. Each skipped cell
    is its own node (kind 500) with no link, no radiation and no source: it
    holds its energy exactly, and the air next to it sees an insulated wall
    (the twin gives the room the body's heat as a source instead).

    `star` (wave 15, S4-1): "auto" asks `shutroom.room_of(w)`, the DETECTED sealed room of a world that has the
    law (`w.shut_room_star`). The radiative links of the faces that look into that room are then NOT links to
    the boundary but members of the room's radiant star (`res.rad_star`, advanced by `_star_advance`); None
    leaves every radiative link to the boundary, as before. A sealed room that does not lie wholly inside the
    region, or whose region has gas faces onto the boundary, is not a star here and `res.star_why` says why.

    The structure (nodes, faces, dynamic faces, clusters) comes from the world's kept record when its key is the
    key of now (`_net_key`), and is built again when it is not; the temperatures are read at every call."""
    res = NetResult()
    if region is None:
        region = default_region(w, horizon_s=horizon_s)
    if region is None:
        region = (slice(0, w.shape[0]), slice(0, w.shape[1]), slice(0, w.shape[2]))
    sl = region
    res.box, res.tb = sl, tb
    u = w._surfaces(sl)
    big = _grown(sl, w.shape)
    kept, _built = _kept_struct(w, sl, big, u, B, max_nodes, skip)
    st = kept.st
    C = st.C
    T = AMBIENT + w.E[sl].astype(np.float64) / C
    shape = u.mat.shape
    sk_reg = st.sk_reg
    res.skip = sk_reg.copy()
    res.B = st.B
    node_of = st.node_of
    n = st.n
    res.node_of = node_of.reshape(shape).copy()
    # the skin and the core of a cell, as the lattice holds them: Ts = T + s, Tb = T - s Cs / Cb (`_surfaces`)
    Cs, Cb = st.Cs, st.Cb
    hs = st.s_cells
    s_off = np.asarray(w._skin_field()[sl], np.float64)
    Tsk = np.where(Cs > 0.0, T + s_off, T)
    Tco = np.where(Cs > 0.0, T - s_off * Cs / np.where(Cb > 0.0, Cb, 1.0), T)
    En = np.bincount(node_of, (Cb * (Tco - AMBIENT)).ravel(), n) + np.bincount(
        st.skin_of[hs], (Cs * (Tsk - AMBIENT)).ravel()[hs], n)
    Cn = st.Cn.copy()
    T0 = AMBIENT + En / Cn
    res.Cn, res.T0, res.ncell = Cn, T0, st.ncell.copy()
    res.skip_node = st.skip_node.copy()
    res.kind = st.kn.copy()
    Ts = Tco.ravel()[st.order]
    lo_ = np.full(n, np.inf)
    hi_ = np.full(n, -np.inf)
    nodes_c = node_of[st.order][st.starts]
    lo_[nodes_c] = np.minimum.reduceat(Ts, st.starts)
    hi_[nodes_c] = np.maximum.reduceat(Ts, st.starts)
    if len(hs):
        Tss_ = Tsk.ravel()[hs][st.s_order]
        nodes_s = st.skin_of[hs][st.s_order][st.s_starts]
        lo_[nodes_s] = np.minimum.reduceat(Tss_, st.s_starts)
        hi_[nodes_s] = np.maximum.reduceat(Tss_, st.s_starts)
    res.spread_lo, res.spread_hi = lo_, hi_
    res.cell_C, res.cell_T, res.layer = C.copy(), T, st.lay.copy()
    res.cell_Cs, res.cell_Cb, res.cell_Ts, res.cell_Tc, res.skin_of = Cs, Cb, Tsk, Tco, st.skin_of.reshape(shape)
    res.dx = 0.1 * w.scale
    res.alpha = st.alpha.copy()
    inside = tuple(slice((s.start or 0) - (b.start or 0), (s.start or 0) - (b.start or 0) + (s.stop - (s.start or 0)))
                   for s, b in zip(sl, big))
    ring = w.E[big].copy()
    ring[inside] = 0.0
    if bool(np.any(ring != 0.0)):
        res.refusals.append(("open", tuple(int(v) for v in np.argwhere(ring != 0.0)[0]),
                             "the ring round the region is not at the boundary value"))
    fixed, gb = _face_g(w, st, big)
    g = np.bincount(st.inv_fix, np.concatenate(fixed) if fixed else np.zeros(0), len(st.uk_r))
    dk, dl, dna, dnb, dc, dsd, dL, dax = st.dyn_arrays
    dyn = F.NetDyn(dk, dl, dna, dnb, dc, dsd, _DYN_CONSTS(res.dx, bool(w.gas_flow), bool(w.gas_momentum)),
                   L=dL, ax=dax)
    a_i = st.a_i
    a_star = None
    room = SR.room_of(w) if star == "auto" else star
    if room is not None:
        if not room.contained_in(sl):
            res.star_why = "the shut room is not wholly inside the region"
        elif st.has_e_node:
            res.star_why = "the region has gas faces onto its boundary"
        else:
            f_in = np.minimum(room.n_in[sl], u.n_gas) / np.maximum(u.n_gas, 1)
            a_star = a_i * f_in
            a_i = a_i - a_star
    rad = st.rad_base.copy() if a_star is None else np.bincount(st.rad_node, a_i.ravel(), n)
    if a_star is not None:
        res.rad_star = np.bincount(st.rad_node, a_star.ravel(), n)
    q = np.zeros(n)
    for cell, watts in sources:
        cells = np.asarray(cell, np.int64).reshape(-1, 3)
        for cc in cells:
            c3 = tuple(int(cc[i]) - (sl[i].start or 0) for i in range(3))
            if not all(0 <= c3[i] < shape[i] for i in range(3)):
                res.refusals.append(("sources", tuple(int(v) for v in cc),
                                     "a source outside the region"))
                continue
            q[res.node_of[c3]] += watts / len(cells)
    res.spec = F.NetSpec(Cn, st.uk_r, st.uk_c, g, gb, q=q, rad=rad, dyn=dyn if len(dyn.kind) else None)
    res.clusters = _solid_clusters(w, res, u, T, st)
    return res


def _solid_clusters(w, res, u, T, st):
    """[(cells, V, A, k, T mean, layers, place)] for each connected solid
    cluster, for the Biot check. Skipped cells (a twin's bodies) are no cluster. The matter half is the kept
    record's; the mean temperature is read now."""
    c = st.clu
    if c is None:
        return []
    solid, inv, nclu, cnt = c["solid"], c["inv"], c["nclu"], c["cnt"]
    Tm = np.bincount(inv, T[solid], nclu) / cnt
    res.cluster_id = c["cid"].copy()
    res.clu_wt = c["wt"]
    dx = c["dx"]
    return [(int(cnt[i]), cnt[i] * dx ** 3, c["area"][i], c["kk"][i], c["eps"][i], Tm[i],
             int(c["lmax"][i]) + 1, tuple(int(v) + (res.box[j].start or 0)
                                          for j, v in enumerate(c["first"][i])))
            for i in range(nclu)]


def steady(res, tb=None):
    """The steady state of the net (large-dt limit), regularised so an isolated
    component with no sink is tolerated (its steady state is then the boundary
    value, which only makes the refusal check conservative)."""
    spec = res.spec
    tb = res.tb if tb is None else tb
    n = spec.n
    eps = 1e-6
    reg = F.NetSpec(spec.C, spec.rows, spec.cols, spec.g, np.full(n, eps), q=spec.q,
                    rad=spec.rad, dyn=spec.dyn)
    return F.rc_steady(reg, tb)


def gas_escape_power(res, T):
    """W leaving the box into the AIR of the ring round it (the faces onto the
    boundary that are gas | gas or buoyant rise) at node temperatures T. Heat
    into the ring's walls or ground is the boundary doing its job; heat into the
    ring's air is a plume leaving the box."""
    d = res.spec.dyn
    if d is None:
        return 0.0
    T = np.asarray(T, float)
    G = F.dyn_face_g(d, T, res.tb)
    sel = (d.nb < 0) & (d.kind != 1)
    return float(np.sum(G[sel] * (T[d.na[sel]] - res.tb)))


def _nodes_of(res, sel):
    """The nodes (core and skin) of the cells of the mask `sel`."""
    sk = res.skin_of[sel]
    return np.unique(np.concatenate([res.node_of[sel], sk[sk >= 0]]))


def refusals(w, res, sched=None, o2_used_g=None, T1=None, trajectory=True, t_s=None):
    """[(code, place, reason)] for every reason this region cannot be jumped.
    The trajectory checks (a thresholds, b Biot) read the node temperatures the
    jump will reach, `T1`, when given (a relaxation is monotone, so T0 .. T1
    bounds every cell); without it they read the steady state, which is
    conservative. `trajectory=False` leaves them out (the detector's pre-check,
    which has no duration to ask about). With `T1` and the jump's `t_s` seconds,
    (e) ESCAPE: the heat that left the box into the air of the ring round it,
    over that plus what the box's own air gained, may be at most ESCAPE_MAX. The ring is held at
    the boundary value, so a plume that reaches it would be lost; the box is
    grown to the whole closed room to make that rare."""
    out = list(res.refusals)
    spec = res.spec
    if spec.n > F.EIGEN_MAX * 100:
        out.append(("size", None, "too many nodes"))
    # (c) a hosted process that needs its history
    if sched is not None:
        for proc, form in sched.history_hosts():
            bx = sched.box_of(proc)
            if bx is not None and _overlap(bx, res.box):
                out.append(("history", bx, f"process {proc.id} ({proc.kind}) needs its history"))
    # (d) V2
    if o2_used_g is not None:
        ok, why = v2_o2_ok(w, res.box, o2_used_g)
        if not ok:
            out.append(("v2", None, why))
    if not trajectory:
        return out
    # (a) thresholds inside a trajectory
    if T1 is not None:
        Tss = np.asarray(T1, float)
    else:
        try:
            Tss = steady(res)
        except np.linalg.LinAlgError:
            Tss = np.full(spec.n, np.inf)
    if T1 is not None and t_s:
        p0, p1 = gas_escape_power(res, res.T0), gas_escape_power(res, Tss)
        e_esc = 0.5 * (abs(p0) + abs(p1)) * t_s
        gas = res.kind == 0
        budget = e_esc + float(np.dot(res.Cn[gas], np.abs(Tss - res.T0)[gas]))
        if budget > 1.0 and e_esc > ESCAPE_MAX * budget:
            out.append(("escape", None, f"{e_esc:.0f} J of the {budget:.0f} J the box's air gains leave it "
                                        f"into the air of the ring round it (limit {100 * ESCAPE_MAX:.0f} %)"))
    u_mat = w.mat[res.box]
    u_fl = w.fl[res.box]
    sm = w.smass[res.box]
    fv = w.fvol[res.box]
    node_of = res.node_of
    dT = Tss - res.T0
    lo = res.spread_lo + np.minimum(dT, 0.0)
    hi = res.spread_hi + np.maximum(dT, 0.0)
    for m in np.unique(u_mat):
        m = int(m)
        if m == AIR:
            continue
        fuel = {m: bool((sm[u_mat == m] > 0).any())}
        rows = _threshold_rows([m], [], fuel, False)
        for T_row, why in rows:
            nodes = _nodes_of(res, u_mat == m)
            nodes = nodes[~res.skip_node[nodes]]
            bad = nodes[(lo[nodes] < T_row) & (hi[nodes] > T_row)]
            if len(bad):
                cell = np.argwhere(((node_of == bad[0]) | (res.skin_of == bad[0])) & (u_mat == m))[0]
                out.append(("threshold", tuple(int(v) + (res.box[j].start or 0)
                                               for j, v in enumerate(cell)),
                            f"{why} at {T_row:g} C lies inside the trajectory"))
    wet_f = np.unique(u_fl[(fv > FILM * w.cap) & (u_mat == AIR)])
    for f in wet_f:
        rows = _threshold_rows([], [f], {}, True)
        for T_row, why in rows:
            sel = (u_fl == f) & (fv > FILM * w.cap)
            nodes = _nodes_of(res, sel)
            nodes = nodes[~res.skip_node[nodes]]
            bad = nodes[(lo[nodes] < T_row) & (hi[nodes] > T_row)]
            if len(bad):
                cell = np.argwhere(sel & ((node_of == bad[0]) | (res.skin_of == bad[0])))[0]
                out.append(("threshold", tuple(int(v) + (res.box[j].start or 0)
                                               for j, v in enumerate(cell)),
                            f"{why} at {T_row:g} C lies inside the trajectory"))
    # (b) Biot, with the radiative h at the cluster's CURRENT temperature
    nclu = len(res.clusters)
    shift = np.zeros(max(nclu, 1))
    if nclu:
        # THE ACTIVITY OF A CLUSTER is read over its SURFACE (w22 heat): the lump error of a cluster is a share of the heat
        # that crosses its surface, so the deviation is averaged by the open area of each cell. The largest deviation of any
        # one cell asked a whole room's walls (37,000 cells) to be 'active' because one ray of a body's radiation landed 3 K
        # on 78 of them, and the whole fold was refused (nothing moved from the air to the walls for a turn).
        sel = res.cluster_id >= 0
        wt = res.clu_wt[sel]
        dev = (np.abs(dT[node_of[sel]]) + np.abs(res.cell_T[sel] - res.tb)) * wt
        shift = np.bincount(res.cluster_id[sel], dev, nclu) / np.maximum(np.bincount(res.cluster_id[sel], wt, nclu), 1e-300)
    for ci, (cnt, V, A, k, eps, Tm, layers, place) in enumerate(res.clusters):
        if A <= 0.0:
            continue
        if shift[ci] <= BIOT_ACTIVE_K:
            continue                     # not thermally active: no lump error to fear
        h = H_CONV + 4.0 * eps * SIGMA * (Tm + K0) ** 3
        Bi = h * (V / A) / k
        if Bi > BIOT_MAX and layers < 3:
            out.append(("biot", place, f"Biot {Bi:.2f} with h = {h:.0f} W/m2K "
                                       f"and only {layers} layer(s) resolved"))
    return out


def _overlap(bx, sl):
    return all(bx[i] < (sl[i].stop if sl[i].stop is not None else 1 << 30)
               and bx[i + 3] > (sl[i].start or 0) for i in range(3))


def v2_o2_ok(w, box, o2_used_g):
    """V2 headroom: the grams of O2 the twins will use against the room's. 4
    sleepers use about 480 L in 8 h, 1.2 % of a 40 m3 room's volume: allowed.
    Ten times that is not."""
    vol_l = float(np.count_nonzero(w.mat[box] == AIR)) * w.vox_l
    used_l = o2_used_g / 1.429
    frac = used_l / max(vol_l, 1e-9)
    if frac > V2_O2_MAX:
        return False, f"O2 use is {100 * frac:.1f} % of the room's volume (limit {100 * V2_O2_MAX:.0f} %)"
    return True, ""


def o2_use_litres(persons_kg, hours, vo2_ml_kg_min=3.5):
    """Litres of O2 breathed by sleepers at 1 MET (3.5 ml/(kg min))."""
    return float(sum(persons_kg)) * vo2_ml_kg_min * 60.0 * hours / 1000.0


def collect_sources(w, plan, n=0):
    """([(cells, watts)], o2_grams) from the twins of the persons a jump will
    advance: each person's heat is spread over the flesh cells of its body."""
    sources, o2 = [], 0.0
    for p, twins in plan:
        for _name, tw, ctx in twins:
            pw = tw.power_w(w, p, ctx)
            if pw:
                flesh, sl = w._person_cells(p)
                if flesh is not None and flesh.any():
                    cells = np.argwhere(flesh) + np.array(
                        [sl[0].start or 0, sl[1].start or 0, sl[2].start or 0])
                    sources.append((cells, pw))
            o2 += tw.o2_use_g(w, p, ctx, n)
    return sources, o2


def region_for(w, sources=(), horizon_s=DEFAULT_HORIZON_S):
    """The box a jump owns: the hot window and the cells of every source, grown
    by the diffusion pad and to the closed air space they touch. None when there is nothing thermal at all."""
    pad = diffusion_pad(w, horizon_s)
    lo = np.full(3, 1 << 30)
    hi = np.full(3, -1)
    if bool(w.E.any()):
        win = w._window(w.E != 0, 0)
        lo = np.minimum(lo, [s.start for s in win])
        hi = np.maximum(hi, [s.stop - 1 for s in win])
    for cells, _watts in sources:
        c = np.asarray(cells, np.int64).reshape(-1, 3)
        lo = np.minimum(lo, c.min(axis=0))
        hi = np.maximum(hi, c.max(axis=0))
    if hi[0] < 0:
        return None
    box = tuple(slice(int(lo[i]), int(hi[i]) + 1) for i in range(3))
    return grow_to_enclosure(w, box, pad)


def check(w, sched=None, sources=(), horizon_s=DEFAULT_HORIZON_S, skip=None):
    """For quiet(tier=1): ((box,), [Blocker]). A net must be buildable and
    pass its refusals; the hot window it owns is then not a blocker."""
    from .quiet import Blocker
    region = region_for(w, sources, horizon_s)
    if region is None:
        return (), []
    res = thermal_net(w, region, sources=sources, horizon_s=horizon_s, skip=skip)
    ref = refusals(w, res, sched, trajectory=False)
    return (region,), [Blocker("thermal", place, why) for _c, place, why in ref]


def write_back(w, res, T1, sched=None, snap=True, tb=None, t_s=0.0):
    """Put the net's node temperatures into E, energy exact. The sub-node shape
    (a cell's offset from its node's mean) is kept for t_s = 0 and decays with
    the node's own internal time (B dx)^2/(pi^2 alpha) for a jump of t_s seconds:
    sum C (T_cell - T_node) is zero by construction, so the energy is exact for
    any decay, and a lump of a hot block and cold air does not stay lopsided. Returns a dict:
    expected (sum C dT), actual (sum of the change in E, float64), rounding,
    snapped (J removed by snapping, booked into shed), cells snapped."""
    sl = res.box
    tb = res.tb if tb is None else tb
    dT = np.asarray(T1, float) - res.T0
    dT[res.skip_node] = 0.0                      # a twin's bodies keep their energy to the bit
    node_of = res.node_of
    C = res.cell_C
    Cs, Cb = res.cell_Cs, res.cell_Cb
    sk_of = res.skin_of
    has = sk_of >= 0
    skn = np.where(has, sk_of, 0)
    E = w.E[sl]
    e_old = E.astype(np.float64)
    if t_s > 0.0:
        tau = (res.B * res.dx) ** 2 / (np.pi ** 2 * np.maximum(res.alpha, 1e-12))
        keep = np.where(res.B > 1, np.exp(-t_s / tau), 1.0)
        shape_c = res.cell_Tc - res.T0[node_of]
        shape_s = np.where(has, res.cell_Ts - res.T0[skn], 0.0)
        dTc = dT[node_of] + (keep[node_of] - 1.0) * shape_c
        dTs = np.where(has, dT[skn] + (keep[skn] - 1.0) * shape_s, 0.0)
    else:
        dTc = dT[node_of]
        dTs = np.where(has, dT[skn], 0.0)
    e_new = e_old + Cb * dTc + Cs * dTs
    expected = float(np.dot(res.Cn, dT))
    snapped, nsnap = 0.0, 0
    if snap:
        Tc = AMBIENT + e_new / C
        eb = C * (tb - AMBIENT)
        try:
            Tss = steady(res, tb)
        except np.linalg.LinAlgError:
            Tss = np.full(len(dT), np.inf)
        heading = np.abs(Tss - tb)[node_of] < SETTLE_K
        cooling = ((Tc >= tb) & (dT[node_of] <= 0.0)) | ((Tc < tb) & (dT[node_of] >= 0.0))
        dust = np.abs(Tc - tb) < 0.1 * SETTLE_K           # rounding dust either side of the boundary
        m = ((np.abs(Tc - tb) < SETTLE_K) & cooling | dust) & heading & ~res.skip
        if m.any():
            snapped = float((e_new[m] - eb[m]).sum())
            e_new[m] = eb[m]
            nsnap = int(m.sum())
    before = float(e_old.sum())
    w.E[sl] = np.where(res.skip, e_old, e_new).astype(w.E.dtype)
    _BR.touch_index(w, "E", sl)
    after = float(w.E[sl].astype(np.float64).sum())
    actual = after - before
    sk = getattr(w, "skin", None)
    if sk is not None and sk.shape == w.shape:
        # the skin offset the net ends with, s = (Ts - Tb) Cb / C (`_surfaces`); a snapped cell is at the boundary value
        # whole, and a twin's bodies keep their skin offsets
        s_new = np.where(has, (res.cell_Ts + dTs - res.cell_Tc - dTc) * Cb / C, 0.0)
        if nsnap:
            s_new = np.where(m, 0.0, s_new)
        sk[sl] = np.where(res.skip, sk[sl], s_new)
    rounding = actual - (expected - snapped)
    w.shed += snapped
    if sched is not None:
        sched.residual[("E",)] = sched.residual.get(("E",), 0.0) - rounding
    return {"expected": expected, "actual": actual, "rounding": rounding,
            "snapped": snapped, "cells_snapped": nsnap}


def star_tmr(rad_star, T):
    """T_mr in C of the shut room's radiant node at node temperatures T (C): the T^4 mean of its members, the
    weights the radiative links rad_star (W/K^4)."""
    W = float(rad_star.sum())
    if W <= 0.0:
        return None
    tk = np.asarray(T, float) + K0
    return float(np.dot(rad_star, tk ** 4) / W) ** 0.25 - K0


def _star_advance(res, t0, t1, carry=None):
    """The net of a shut room from tick t0 to t1: the heat law's own steps (spec.at, _nl_piece's implicit
    steps, the step halved when a conductance moves more than NL_REL) with the room's star added. In each
    Picard pass the node T_mr is read from the MID-STEP temperatures and the secant of the star's links is
    taken against it, so the star's net radiation over the step is the zero-sum form to the Picard tolerance
    (1e-6 K): the star neither makes nor loses a joule, and it needs no time step of its own (it is implicit
    like every other link). The links to the boundary at tb (conduction to the ring, the faces onto the world,
    if any) are the net's own. Returns (T1, fluxes, T_mr at the end in C); the fluxes are the ones
    rc_advance_arrays gives. `carry`: as in rc_advance_arrays, the step control carried from the last chunk of the
    same net."""
    spec, rs, tb = res.spec, res.rad_star, res.tb
    T = np.asarray(res.T0, float).copy()
    E0 = spec.stored(T)
    use_eigen = spec.n <= F.EIGEN_MAX
    src_J = float(spec.q.sum()) * (t1 - t0) * TICK_S
    ta = t0
    hold = max(F.NL_MIN_TICKS, int(round(F.NL_H0_S / TICK_S))) if carry is None or carry.get("hold") is None \
        else carry["hold"]
    while ta < t1:
        step_t = int(min(t1 - ta, hold))
        while True:
            h = step_t * TICK_S
            Tend = T
            for _ in range(F.NL_PICARD):
                Tm = 0.5 * (T + Tend)
                bs = star_tmr(rs, Tm)
                sp = spec.at(Tm, tb)
                g_gh = F._rad_secant(spec.rad, Tm, tb)
                g_st = F._rad_secant(rs, Tm, bs)
                f = sp.Gb * tb + spec.q + g_gh * tb + g_st * bs
                Tn = F._step_with_extra(sp, T, f, f, h, g_gh + g_st, use_eigen)
                moved = float(np.max(np.abs(Tn - Tend)))
                Tend = Tn
                if moved < 1e-6:
                    break
            g0 = F._nodal_g(spec.at(T, tb)) + F._rad_secant(spec.rad, T, tb) + F._rad_secant(rs, T, star_tmr(rs, T))
            g1 = (F._nodal_g(spec.at(Tend, tb)) + F._rad_secant(spec.rad, Tend, tb)
                  + F._rad_secant(rs, Tend, star_tmr(rs, Tend)))
            r = float(np.max(np.abs(g1 - g0) / np.maximum(0.5 * (g0 + g1), 1e-300)))
            if r > F.NL_REL and step_t > F.NL_MIN_TICKS:
                step_t = max(F.NL_MIN_TICKS, step_t // 2)
                continue
            break
        T = Tend
        cut_short = step_t < hold and ta + step_t == t1 and r <= F.NL_REL
        ta += step_t
        if cut_short:
            continue
        if r < F.NL_REL / 6.0:
            hold = hold * 2
        elif r > F.NL_REL:
            hold = max(F.NL_MIN_TICKS, step_t)
        else:
            hold = step_t
    if carry is not None:
        carry["hold"] = hold
    E1 = spec.stored(T)
    return (T, {("E", "boundary", "sink"): src_J - (E1 - E0), ("E", "source", "twin"): -src_J},
            star_tmr(rs, T))


def advance_region(w, n, sched=None, sources=(), region=None, drives=None, o2_used_g=None,
                   max_nodes=2000, skip=None):
    """The whole tier-1 jump of the thermal region over n ticks from w.tick:
    build the net, check the refusals, advance it, write back, book the
    boundary flux into shed. Returns (ok, info). Does NOT move w.tick."""
    if region is None:
        region = region_for(w, sources, n * TICK_S)
    if region is None:
        return True, {"nodes": 0, "boundary_J": 0.0, "source_J": 0.0, "expected": 0.0,
                      "actual": 0.0, "rounding": 0.0, "snapped": 0.0, "cells_snapped": 0, "B": 0}
    res = thermal_net(w, region, sources=sources, max_nodes=max_nodes,
                      horizon_s=n * TICK_S, skip=skip)
    ref = refusals(w, res, sched, o2_used_g, trajectory=False)
    if ref:
        return False, {"refusals": ref}
    drv = dict(drives or {})
    drv.setdefault("Tb", F.ConstDrive(res.tb))
    kept = _NETC.get(w)
    carry = kept.carry if kept is not None else None
    if res.rad_star is not None and not (drives or {}):
        T1, fl, tmr1 = _star_advance(res, w.tick, w.tick + n, carry=carry)
    else:
        # the nonlinear piece's step is carried from one chunk to the next while the net is the same net (the same
        # key): a restart at NL_H0_S spends its first steps doubling back to where the last chunk ended
        T1, fl, tmr1 = *F.rc_advance_arrays(res.spec, res.T0, drv, w.tick, w.tick + n, carry=carry), None
    ref = refusals(w, res, sched, T1=T1, t_s=n * TICK_S)
    if ref:
        return False, {"refusals": ref}
    # The snap (a cell within SETTLE_K of the boundary joins it) needs the steady state of the whole net, a
    # nonlinear solve that was 0.6 s of a 1.8 s chunk. With a heat source in the net nothing is heading for the
    # boundary value, so there is nothing to snap: skip it (exact: no joule is moved; the books are unchanged).
    stats = write_back(w, res, T1, sched, t_s=n * TICK_S, snap=not bool(np.any(res.spec.q)))
    if n * TICK_S >= WIND_DECAY_S:
        # warm-air wind and pressure are functions of E and decay in seconds: after
        # a jump this long what they held is gone (THERMAL_DRIVEN, recomputed by
        # the first ticks). p_add is the one-tick injection.
        w.p_add[res.box] = 0.0
        if w.pcell is not None:
            w.pcell[...] = 0.0
            for v in w.vcell:
                v[...] = 0.0
    out = fl[("E", "boundary", "sink")]
    w.shed += out
    if sched is not None:
        sched.sinks[("E", "source", "twin")] = sched.sinks.get(("E", "source", "twin"), 0.0) \
            + fl[("E", "source", "twin")]
    stats.update({"boundary_J": out, "nodes": res.spec.n, "B": res.B,
                  "source_J": -fl[("E", "source", "twin")], "star": res.rad_star is not None,
                  "star_tmr_C": tmr1, "star_why": res.star_why})
    return True, stats
