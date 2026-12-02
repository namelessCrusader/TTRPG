"""FICK TRANSPORT IN SOLIDS (wave 15, S1 slice 2): a dissolved species spreading through the
pore water of a solid, cell to cell, by its own gradient.

transport.py moves pore WATER by a potential, and a solute only rides that flux. Nothing
spread a solute through STILL pore water: a salt gradient in a ham or a tannin gradient in a
hide never evened out. This is that law, one kernel, no craft word:

    flux from cell i to cell j  =  G_ij (c_i - c_j)            [g/s]
    G_ij = D_face A / dx  =  D_face dx   [m3/s]  x 1e6  [ml/s]
    D_face = harmonic(D_i, D_j)
    c = grams of the species DISSOLVED in the cell's fluid lump / ml of that fluid (pore water)

(Fick's first law, Crank, The Mathematics of Diffusion 2nd ed. 1975 (k).) Face based and in
flux form: what leaves one cell enters the next, so the total is conserved exactly (float64
inside the kernel, committed through the pending store of reactions.py).

WHERE IT RUNS. A face is open when both cells hold pore liquid (fvol > 0) and at least one
is a solid (a porous solid); a free liquid beside a porous solid is the surface case. Two
free liquid cells are NOT a face here (the fluid laws own them). Only the DISSOLVED form
moves; BOUND, CRYSTAL and GRAIN stay (so a wash takes the dissolved tannin out of a hide and
leaves what is bound). Water itself keeps its own laws.

D_eff. Free-water D25 with an Arrhenius law (transport.arrhenius), times the host's
measured tortuosity row (an APPARENT diffusivity of the tissue, so the flux per pore-water gradient is
D_app x theta, theta = pore water share of the cell) when matterdata.TORTUOSITY has one (tannin in hide, NaCl in hide or
meat), else Millington-Quirk theta^(10/3)/phi^2 of the cell (transport.host_D's rule). The host
of a cell is its dominant solid species through HOST_OF (data). A free liquid cell has D_free.

THE STEP IS EXPLICIT with substeps under dt_sub = 0.5 min(V_i / sum G_i) (3-D stability and
the maximum principle; the substep count is capped and a pass that hits the cap says so in
`fk.short_s`). It runs inside the ONE box step of reactions.ChemClockMixin (half before the
rows, half after: Strang), never on a clock of its own.

BOUNDARY: a BATH. `fick_hold(cell)` keeps a free-liquid cell at the concentration it has
(a large bath of liquor): the grams it supplies are booked in `fk.bath_g` per species, never
hidden. This is the only boundary condition.

Sources: Crank 1975 (k); Siau, Transport Processes in Wood, Springer 1984 (k) for the
wood case (slice 3); the D rows are matterdata.py's (u), tannin's free-water D25 5e-10 m2/s
and its 18 kJ/mol are (u) kept here until matterdata.py takes them (needs_other_files).
"""
import math

import numpy as np

from . import species as SP
from . import transport as TR
from .materials import TICK_S
from .matterdata import D25, E_D, TORTUOSITY
from .gasstore import gas_volume
from .reactions import (CAP_TICKS, EVERY, N_ULP, ChemClockMixin, LumpView)
from .species_seed import DISSOLVED

# species name -> the key of D25 / E_D / TORTUOSITY (matterdata's own names)
D_KEY = {"tannin": "tannin", "sodium_chloride": "NaCl", "sucrose": "sucrose",
         "ethanol": "ethanol"}
D25_X = dict(D25)
D25_X.setdefault("tannin", 5e-10)         # (u): the row of matterdata.TORTUOSITY is 3e-11/5e-10
E_D_X = dict(E_D)
E_D_X.setdefault("tannin", 18000.0)       # (u) small-solute activation; a tannin is bigger
# dominant solid species -> the host key of TORTUOSITY (data, not code)
HOST_OF = {"collagen": "hide"}
MAX_SUB = 50000
EVERY_S = EVERY * TICK_S           # the box re-runs every second while a gas is moving
# Diffusivity of a gas in air at 20 C, m2/s, and its temperature law (T/293.15)^1.75 (Fuller,
# Schettler, Giddings 1966, k). CO2 in air 1.6e-5 (CRC Handbook, 0.16 cm2/s (k)).
D_AIR = {"CO2": 1.6e-5}
D_AIR_T_EXP = 1.75


def diffuse(m, cap, ia, ib, G, dt, hold_j=None, hold_m=None):
    """THE ONE FLUX KERNEL (Fick's first law on faces), shared by the pore-water solutes, the
    pore-gas species and the wood bound water, so there is ONE law and ONE stability rule.

    m (n, K) grams of K quantities in n nodes; cap (n,) what the concentration is per: c = m / cap
    (pore ml of water, pore ml of air, or grams of dry wood for a moisture content); the face
    list ia, ib (nf,) with G (nf, K) = conductance in cap-units per second times c-units, so
    the flux from ia to ib is G (c_ia - c_ib) grams per second. Explicit substeps of
    0.5 min(cap / sum G) (3-D stability and the maximum principle); a cap of MAX_SUB substeps
    that is hit is reported as the seconds left unrun. hold_j (nh,) with hold_m (nh, K): nodes
    kept at fixed grams (a bath); what they supplied is returned.
    Returns (m_new, bath (nh, K) or None, nsub, short_s, dt_sub)."""
    n, K = m.shape
    m = m.copy()
    Gsum = np.zeros(n)
    Gm = G.max(axis=1)
    np.add.at(Gsum, ia, Gm)
    np.add.at(Gsum, ib, Gm)
    with np.errstate(divide="ignore", invalid="ignore"):
        tmax = np.where(Gsum > 0, cap / np.where(Gsum > 0, Gsum, 1.0), np.inf)
    if hold_j is not None and len(hold_j):
        tmax[hold_j] = np.inf                         # a bath is not stepped, so it does not limit
    dt_sub = 0.5 * float(tmax.min())
    nsub = int(math.ceil(dt / dt_sub)) if np.isfinite(dt_sub) else 1
    short = 0.0
    if nsub > MAX_SUB:
        short = dt - MAX_SUB * dt_sub
        nsub = MAX_SUB
    h = min(dt, nsub * dt_sub) / nsub
    capn = np.maximum(np.asarray(cap, np.float64), 1e-300)[:, None]
    bath = None
    hold = hold_j is not None and len(hold_j) > 0
    if hold:
        bath = np.zeros((len(hold_j), K))
        m[hold_j] = hold_m
    for _ in range(nsub):
        c = m / capn
        f = G * (c[ia] - c[ib])
        for k in range(K):
            m[:, k] -= np.bincount(ia, weights=f[:, k], minlength=n) * h
            m[:, k] += np.bincount(ib, weights=f[:, k], minlength=n) * h
        if hold:
            bath += hold_m - m[hold_j]
            m[hold_j] = hold_m
    return m, bath, nsub, short, dt_sub


class FickState:
    def __init__(self, species, gases=(), wood=False):
        self.species = list(species)                 # species names (dissolved, in pore water)
        self.ids = [SP.BY_NAME[s] for s in self.species]
        self.gases = list(gases)                     # gas names diffusing in the pore AIR of solids
        self.wood = bool(wood)                       # wood bound water between wood cells
        self.gas_bath_g = {g: 0.0 for g in self.gases}   # grams a HELD open-air cell gave the pores
        self.gas_fixed = {}                          # (gas, flat cell) -> held excess grams
        self.fixed = {}                              # flat cell -> {species id: grams}
        self.bath_g = {s: 0.0 for s in self.species}  # grams the baths supplied (+) or took (-)
        self.short_s = 0.0
        self.runs = 0
        self.substeps = 0


class FickSolidsMixin(ChemClockMixin):
    """The Fick kernel. Off (fk None) the world is the old world."""

    def set_fick(self, species=("tannin",), gases=(), wood=False):
        """Turn the kernel on. `species`: names in the species registry that have a
        diffusivity (dissolved, in pore water). `gases`: gas names that spread through the pore
        AIR of porous solids (CO2 into plaster). `wood`: bound water moves between wood cells
        (needs set_wood(pools=True)). Returns the FickState."""
        for s in species:
            if D_KEY.get(s) not in D25_X:
                raise ValueError("no diffusivity for %r" % s)
        for g in gases:
            if g not in D_AIR:
                raise ValueError("no gas diffusivity for %r" % g)
        self.ensure_mixes()
        self.fk = FickState(species, gases, wood)
        self._chem_books()
        c = self._chem_clock()
        c.last, c.due = self.tick, self.tick + 40
        return self.fk

    def fick_hold_gas(self, cell, name="CO2"):
        """Keep the OPEN gas cell `cell` at its present excess of gas `name` (an air mass that
        flow refills): what it supplies to the pores is booked in fk.gas_bath_g, never hidden.
        Without a hold the open air is an ordinary gas cell: its store is debited."""
        fk = self.fk
        f = int(np.ravel_multi_index(cell, self.shape))
        st = self.chem_store()
        fk.gas_fixed[(name, f)] = float(st.excess(name)[tuple(cell)])

    def fick_off(self):
        self.fk = None
        self.fk_default = False          # an explicit off stays off (instance attribute)

    def fick_hold(self, cell):
        """Keep the free-liquid cell `cell` at its present concentration (a bath)."""
        fk = self.fk
        f = int(np.ravel_multi_index(cell, self.shape))
        v = LumpView(self, np.array([f]), gas=False)
        fk.fixed[f] = {sp: float(v.stored("F", sp, DISSOLVED)[0]) for sp in fk.ids}

    def fick_mass_g(self, species):
        """Grams of a dissolved species in every fluid lump, plus its pending store, plus its
        quant and f32 ledgers: the number that is exactly conserved (a bath's supply is
        `fk.bath_g`)."""
        sp = SP.BY_NAME[species]
        v = LumpView(self, np.flatnonzero(self.fvol.reshape(-1) > 0), gas=False)
        tot = float(v.stored("F", sp, DISSOLVED).sum() + np.sum(v.pending(("F", sp, DISSOLVED))))
        if self.mixes is not None:           # the rounding of the quantiser and of float32
            tot += self.mixes.ledger("quant").get(sp, 0.0) + self.mixes.ledger("f32").get(sp, 0.0)
        return tot

    def _fick_pass(self, dt):
        """Diffuse for dt seconds, every enabled field through the ONE kernel, in one fixed
        order (pore-water solutes, pore gas, wood bound water). Returns the seconds the box
        may sleep (0 = nothing moved)."""
        fk = self.fk
        waits = []
        if fk.species:
            waits.append(self._pore_water_pass(dt))
        if fk.gases:
            waits.append(self._pore_gas_pass(dt))
        if fk.wood and hasattr(self, "_wood_face_pass"):
            waits.append(self._wood_face_pass(dt))
        waits = [x for x in waits if x and x > 0]
        return min(waits) if waits else 0.0

    def _pore_water_pass(self, dt):
        """Dissolved species in the pore water of the solids (and the baths beside them)."""
        fk = self.fk
        wetf = self.fvol.reshape(-1) > 0
        if not wetf.any() or dt <= 0.0:
            return 0.0
        shape = self.shape
        wet = wetf.reshape(shape)
        solid = self.mat != 0
        P = wet & solid
        if not P.any():
            return 0.0
        near = P.copy()
        for ax in range(3):
            a = [slice(None)] * 3
            b = [slice(None)] * 3
            a[ax], b[ax] = slice(0, -1), slice(1, None)
            a, b = tuple(a), tuple(b)
            near[a] |= P[b]
            near[b] |= P[a]
        part = (P | (wet & ~solid & near))
        idx = np.flatnonzero(part.reshape(-1))
        n = len(idx)
        view = LumpView(self, idx, gas=False)
        K = len(fk.ids)
        m = np.stack([view.grams(("F", sp, DISSOLVED)) for sp in fk.ids], axis=1)   # (n, K)
        if not np.any(m != 0.0):
            return 0.0
        pos = np.full(self.shape, -1, np.int64).reshape(-1)
        pos[idx] = np.arange(n)
        pos = pos.reshape(shape)
        Pi = P.reshape(-1)[idx]
        ia, ib = [], []
        for ax in range(3):
            a = [slice(None)] * 3
            b = [slice(None)] * 3
            a[ax], b[ax] = slice(0, -1), slice(1, None)
            a, b = tuple(a), tuple(b)
            both = (pos[a] >= 0) & (pos[b] >= 0)
            pa, pb = pos[a][both], pos[b][both]
            ok = Pi[pa] | Pi[pb]                      # two free liquids: not a face here
            ia.append(pa[ok])
            ib.append(pb[ok])
        ia, ib = np.concatenate(ia), np.concatenate(ib)
        if len(ia) == 0:
            return 0.0
        V = self.fvol.reshape(-1)[idx].astype(np.float64)            # pore ml
        T = view.T()
        # D per cell and species
        mx = self.mixes
        dom = mx.dominant(view.sid)
        host = np.array([HOST_OF.get(SP.SPECIES[int(d)].name, "") if d > 0 else ""
                         for d in dom])
        theta = np.clip(V / self.cap, 1e-6, 1.0)
        phi = np.maximum(np.asarray(self._por_of(self.mat.reshape(-1)[idx],
                                                 self.smass.reshape(-1)[idx],
                                                 self.fvol.reshape(-1)[idx],
                                                 None if not self.mixes_live
                                                 else self.scomp.reshape(-1)[idx]), np.float64),
                         theta)
        D = np.zeros((n, K))
        for k, s in enumerate(fk.species):
            key = D_KEY[s]
            Dw = TR.arrhenius(D25_X[key], E_D_X[key], T, 25.0)
            tau = theta ** (10.0 / 3.0) / np.maximum(phi, 1e-12) ** 2        # Millington-Quirk
            for h in np.unique(host):
                t = TORTUOSITY.get((key, h)) if h else None
                if t is not None:
                    tau = np.where(host == h, t * theta, tau)       # a measured D is APPARENT:
                    # flux = D_app theta grad(c pore), so tissue content theta c obeys D_app
            tau = np.where(Pi, tau, 1.0)                                    # free liquor: D_free
            D[:, k] = Dw * tau
        G = TR.harmonic(D[ia], D[ib]) * view.dx * 1e6                      # ml/s, (nf, K)
        fixed = [(int(np.searchsorted(idx, f)), d) for f, d in fk.fixed.items()
                 if len(idx) and np.searchsorted(idx, f) < n and idx[np.searchsorted(idx, f)] == f]
        hj = np.array([j for j, _d in fixed], np.int64)
        hm = np.array([[d[sp] for sp in fk.ids] for _j, d in fixed]).reshape(len(fixed), K)
        m0 = m.copy()
        m, bath, nsub, short, _dts = diffuse(m, V, ia, ib, G, dt, hj, hm)
        if bath is not None:
            for k in range(K):                        # a bath keeps its concentration, booked
                fk.bath_g[fk.species[k]] += float(bath[:, k].sum())
        fk.runs += 1
        fk.substeps += nsub
        fk.short_s += short
        dm = m - m0
        for k, sp in enumerate(fk.ids):
            view.add(("F", sp, DISSOLVED), dm[:, k])
        view.commit()
        flux = np.abs(dm).max(axis=1) / dt if n else np.zeros(0)
        j = int(np.argmax(flux)) if n else 0
        if n and flux[j] > 0.0:
            need = float(view._thr("F", np.array([max(view.fm[j], 1e-6)]))[0])
            ticks = int(TR.bite_clock(np.array([flux[j] * TICK_S]), need / N_ULP, CAP_TICKS)[0])
            return ticks * TICK_S
        return 0.0

    def _pore_gas_pass(self, dt):
        """A gas spreading through the pore AIR of porous solids, and between them and the open
        gas beside them. Concentration is grams per ml of pore air; D = D_air(T) x Millington-
        Quirk theta_air^(10/3) / phi^2; the open gas cell is a node at its own concentration
        (held, or debited through the pending store `gpend`)."""
        fk, cb = self.fk, self._chem_books()
        if not fk.gas_fixed:                          # an idle world pays two scans, not a gather
            st0 = self.chem_store()
            if not any(
                    (cb.pore.get(g) is not None and cb.pore[g].any())
                    or (cb.gpend.get(g) is not None and cb.gpend[g].any())
                    or st0.excess(g).any() for g in fk.gases):
                return 0.0
        matf, smf, fvf = self.mat.reshape(-1), self.smass.reshape(-1), self.fvol.reshape(-1)
        sol = np.flatnonzero((matf != 0) & (smf > 0))
        if len(sol) == 0 or dt <= 0.0:
            return 0.0
        phi, Vair = LumpView(self, sol, gas=False).pore_air()
        ok = Vair > 1e-3 * self.cap
        if not ok.any():
            return 0.0
        pidx, phi, Vair = sol[ok], phi[ok], Vair[ok]
        n = len(pidx)
        nx, ny, nz = self.shape
        pos = np.full(nx * ny * nz, -1, np.int64)
        pos[pidx] = np.arange(n)
        px, py, pz = np.unravel_index(pidx, self.shape)
        # faces pore-pore (each once) and pore-gas (every open gas neighbour)
        ia, ib, gi, gc = [], [], [], []
        for a, b, c in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)):
            X, Y, Z = px + a, py + b, pz + c
            ins = (X >= 0) & (X < nx) & (Y >= 0) & (Y < ny) & (Z >= 0) & (Z < nz)
            f = np.where(ins, (np.clip(X, 0, nx - 1) * ny + np.clip(Y, 0, ny - 1)) * nz
                         + np.clip(Z, 0, nz - 1), 0)
            if a + b + c > 0:                        # the +x, +y, +z faces count pore-pore once
                both = ins & (pos[f] >= 0)
                ia.append(np.flatnonzero(both))
                ib.append(pos[f][both])
            g = ins & (matf[f] == 0) & (fvf[f] < 0.9 * self.cap)
            gi.append(np.flatnonzero(g))
            gc.append(f[g])
        ia = np.concatenate(ia) if ia else np.zeros(0, np.int64)
        ib = np.concatenate(ib) if ib else np.zeros(0, np.int64)
        gi, gc = np.concatenate(gi), np.concatenate(gc)
        gcell = np.unique(gc)
        h = len(gcell)
        gnode = n + np.searchsorted(gcell, gc)
        ia = np.concatenate([ia, gi])
        ib = np.concatenate([ib, gnode])
        if len(ia) == 0:
            return 0.0
        view = LumpView(self, pidx, gas=False)
        T = view.T()
        theta = Vair / self.cap
        tau = theta ** (10.0 / 3.0) / np.maximum(np.maximum(phi, theta), 1e-12) ** 2
        D0 = (np.asarray(T, np.float64) + 273.15) / 293.15
        D0 = D0 ** D_AIR_T_EXP
        Dp = D0 * tau                                # relative to D_air, per pore cell
        npp = len(ia) - len(gi)
        Dface = np.empty(len(ia))
        Dface[:npp] = TR.harmonic(Dp[ia[:npp]], Dp[ib[:npp]])
        Dface[npp:] = TR.harmonic(Dp[gi], D0[gi])    # the open air side is free air
        st = self.chem_store()
        K = len(fk.gases)
        m = np.zeros((n + h, K))
        hold_m = np.zeros((h, K))
        Gv = np.zeros((len(ia), K))
        gvol_ml = np.asarray(gas_volume(self.vox_l, fvf[gcell].astype(np.float64)), np.float64) * 1e6
        for k, g in enumerate(fk.gases):
            a = cb.pore.get(g)
            m[:n, k] = 0.0 if a is None else a.reshape(-1)[pidx]
            ex = st.excess(g).reshape(-1)[gcell].astype(np.float64)
            gp = cb.gpend.get(g)
            hold_m[:, k] = ex + (0.0 if gp is None else gp.reshape(-1)[gcell])
            for j, f in enumerate(gcell):
                fx = fk.gas_fixed.get((g, int(f)))
                if fx is not None:
                    hold_m[j, k] = fx
            Gv[:, k] = Dface * D_AIR[g] * view.dx * 1e6
        m[n:] = hold_m
        cap = np.concatenate([Vair, gvol_ml])
        if not np.any(m != 0.0):
            return 0.0
        m0 = m[:n].copy()
        m, bath, nsub, short, _dts = diffuse(m, cap, ia, ib, Gv, dt, np.arange(n, n + h), hold_m)
        fk.runs += 1
        fk.substeps += nsub
        fk.short_s += short
        for k, g in enumerate(fk.gases):
            arr = cb.pore.setdefault(g, np.zeros(self.shape))
            arr.reshape(-1)[pidx] = m[:n, k]
            sup = bath[:, k]                          # grams the open gas nodes gave
            held = np.array([(g, int(f)) in fk.gas_fixed for f in gcell], bool)
            fk.gas_bath_g[g] += float(sup[held].sum())
            if (~held).any():                         # the store pays what it gave, through gpend
                gp = cb.gpend.setdefault(g, np.zeros(self.shape)).reshape(-1)
                gp[gcell[~held]] -= sup[~held]
                self._gpend_commit(g, gcell[~held])
        dm = np.abs(m[:n] - m0).max()
        return EVERY_S if dm > 1e-13 else 0.0

    def _gpend_commit(self, name, cells):
        """Debit the open-gas store by what the pores took, when the bite is 16 float32 ulp of
        the cell (the rest stays in `gpend`, counted in the mass check)."""
        cb, st = self._chem_books(), self.chem_store()
        gp = cb.gpend[name].reshape(-1)
        ex = st.excess(name)
        exf = ex.reshape(-1)
        cur = exf[cells].astype(np.float64)
        thr = np.maximum(N_ULP * np.spacing(np.asarray(np.abs(cur) + 1e-9, np.float32)).astype(np.float64),
                         1e-12)
        go = np.abs(gp[cells]) >= thr
        if not go.any():
            return
        cs = cells[go]
        Vs = np.asarray(gas_volume(self.vox_l, self.fvol.reshape(-1)[cs].astype(np.float64)), np.float64)
        for v in np.unique(Vs):
            sel = Vs == v
            c = cs[sel]
            before = exf[c].astype(np.float64)
            st.add(name, np.unravel_index(c, self.shape), gp[c], float(v))
            gp[c] -= exf[c].astype(np.float64) - before
