"""THE BODY LAW: a mixin that makes a body in the lattice a heat engine
(wave 13, T7 sections 2, 3.1-3.10).

Once a body second (every `bh_period` ticks; 40 = 1.000 s, staggered by pid)
each person with a heat record gets, on top of the lattice's own conduction:

  * Pennes bioheat in every flesh voxel, the central blood pool solved with
    the voxels in closed form (tissue.pennes_step), counter-current exchange,
    muscle hyperemia, perfusion as a function of tissue state;
  * ONE source of power (energetics): tissue q(T) + gait + shiver + acts, paid
    from float64 stores (digestion) that also hold the O2 and CO2 books;
  * the skin: sweat evaporation (signed, so condensation works), forced
    convection beyond the face law, the mean radiant temperature per zone from
    a ray cast, dermal perfusion with the vessel reflex;
  * breath through the AirSink (heat, vapour, O2, CO2);
  * thermoregulation (sweat, vessels, shiver) as 1 Hz controllers.

HOST CONTRACT. The mixin sits beside the lattice and asks it for:
  E (ndarray, ANY float dtype), heat_capacity() (J/K per voxel), _skin_field()
  (K above the cell mean), scale (voxel metres / 0.1), tick, shed, gone,
  persons. Optional: tick_s (default materials.TICK_S), bh_period, bh_env(p)
  -> {"T_air","rh","v","T_rad"}, bh_T_rad(unit_dir) -> C (radiant temperature
  of the world past the lattice edge), bh_set_hooks(pid, cells, zone_idx,
  tables) -> installs the face-law tables BH1 (core-to-skin conductance), BH2
  (convection law, emissivity, area factor) and BH3 (series clothing
  resistance) keyed by zone, airsink (an AirSink).
  Phase A: tested on a throwaway World subclass (zone map is a SIDE ARRAY, no
  carried field) and on the slab fixture in scenes_bodyheat.py. The real
  lattice hooks are phase B (BH1-BH3 in heat.py).

LEDGER (3.10). With the sign convention `shed -= J` for an injection:

    E_sum + shed + pool_J + stores_J + work_out  =  constant

except for the named injections (`bh_injected`: the warm-up). `bh_terms()`
lists every term. The sweat, breath and radiation leave through the sink;
heat the room gives the body (forced convection, mean radiant temperature)
enters as a negative sink heat.

Marks: (u) unverified; (d) design choice.
"""
import math

import numpy as np

from . import bodyair as BA
from . import bodynodes as BN
from . import digestion as DG
from . import energetics as EN
from . import thermoreg as TR
from . import shutroom as SR
from . import tissue as TI
from .airsink import OpenWorldSink, deliver
from .heat import _mix_pick
from .materials import AIR, TICK_S, _FEMISS_ARR
from . import bricks as _BR

try:                                     # clothes are optional: a nude body needs none
    from . import clothing as CL
except ImportError:                      # pragma: no cover
    CL = None

TICK_S_DEFAULT = 0.025
BODY_PERIOD = 40                          # ticks per body second at 0.025 s
T_INF = 20.0                              # the lattice radiates to a fixed 20 C
SIGMA = BA.SIGMA
FACES = BN._FACES

# core-temperature bands -> the share of consciousness left (3.11, u)
COLD_BAND = ((24.0, 0.0), (28.0, 0.05), (30.0, 0.3), (32.0, 0.8), (35.0, 1.0))
HOT_BAND = ((39.0, 1.0), (40.0, 0.9), (41.5, 0.4), (43.0, 0.0))

_RAY_DIRS = np.array([(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1)
                      if (a, b, c) != (0, 0, 0)], dtype=np.float64)
_RAY_DIRS /= np.linalg.norm(_RAY_DIRS, axis=1)[:, None]
_RAY_GROUPS = [(_RAY_DIRS @ np.asarray(n)) > 1e-9 for n in BN._FACES]     # the rays of each of the 6 outward-normal groups
_RAY_STEP = 0.5                           # voxels per ray step
RAY_REFRESH_S = 120.0                     # where the rays end is looked at again this often, sim seconds


# ============================================================ zone maps =====
def zones_from_segs(segs):
    """(cells (N,3), zone_idx (N,)) from a person's segs {bone: (n,3) cells}:
    the zone of each voxel by its bone, the hand and the foot being the distal
    part of the forearm and shin bones by distance along the bone axis from
    the proximal (upper) end, measured in the REST pose (tissue.zone_of)."""
    cells, zones = [], []
    for bone in sorted(segs):
        c = np.asarray(segs[bone], dtype=np.int64)
        if len(c) == 0:
            continue
        zmin, zmax = c[:, 2].min(), c[:, 2].max()
        for row in c:
            along = (zmax - row[2]) / float(zmax - zmin + 1)
            z = TI.zone_of(bone, along)
            if z is None:
                continue
            cells.append(row)
            zones.append(TI.ZONE_INDEX[z])
    return np.array(cells, dtype=np.int64), np.array(zones, dtype=np.int64)


def zones_by_height(cells):
    """Fallback for a body with no segs: by height fraction of the flesh voxel
    list (head top 13 percent, torso, legs, arms by distance from the centre
    line; d). Hand and foot are not told apart."""
    cells = np.asarray(cells, dtype=np.int64)
    z = cells[:, 2]
    lo, hi = z.min(), z.max() + 1
    f = (z - lo) / float(hi - lo)
    cx = cells[:, 0].mean()
    side = np.where(cells[:, 0] < cx, "left", "right")
    out = np.zeros(len(cells), dtype=np.int64)
    for i in range(len(cells)):
        if f[i] >= 0.87:
            out[i] = TI.ZONE_INDEX["head"]
        elif f[i] >= 0.45:
            arm = abs(cells[i, 0] - cx) > 1.6
            if not arm:
                out[i] = TI.ZONE_INDEX["torso"]
            else:
                kind = "upper arm" if f[i] >= 0.65 else "forearm"
                out[i] = TI.ZONE_INDEX[f"{side[i]} {kind}"]
        else:
            kind = "thigh" if f[i] >= 0.23 else "shin"
            out[i] = TI.ZONE_INDEX[f"{side[i]} {kind}"]
    return cells, out


# ================================================================ sinks =====

# THE BODY'S EXERTION (w18 mind lane, reply 18 Q2; T10 names fatigue as future, this is its smallest felt part). One state per body record,
# h["exert_Ms"], in MET-seconds: the leaky integral of the work above rest,
#     dX/dt = x - X / tau,   x = (MET - 1) + (shiver + billed acts) / (1.22 W/kg x mass)   [MET above the ISO rest of 1 MET]
# with x constant over a step of dt seconds the closed form is EXACT for any dt:  X1 = X0 e^(-dt/tau) + x tau (1 - e^(-dt/tau)).
# So the tick path (bh_second, any dt), the night skip (bh_skip, dt = the whole fold) and a slow-time fold all give the same X for the same
# power history, and a skipped hour is not a different body. It writes no joule: it is a reading of power the law already books.
# tau = 15 min (u; w22 N30, reply 20 Q1, was 8 h in w18). The felt recovery of a body (library card 2026-12-11-mark1-drink-meal-onset S5.2: no measured
# time for felt fatigue to return to baseline; 30 min is NOT enough, Micklewright 2017; a fast drop over minutes and a slow tail), read as one exponential:
# at tau 15 min, 30 min leaves 13 percent (not baseline), and a steady walk (3.3 MET, x = 2.3) settles at x tau = 2,070 MET-s, which mindlink.REST_PER_METS
# reads as about 0.3 (a "light" 9-10 on the 6-20 scale) while a steady 8.5 MET reads near the ceiling. 8 h made every hour of walking look like a day's
# labour. The mind reads it through mindlink (the scale to the felt effort is fixed THERE, not here).
EXERT_TAU_S = 900.0


class _WorldSink(OpenWorldSink):
    """The open-world sink bound to the host: heat goes to host.shed, grams and
    litres to host.gone. The tick path and the skip path call the same one."""

    def __init__(self, host, t_c, rh):
        super().__init__(gone=host.gone, t_c=t_c, rh=rh)
        self.host = host

    def add(self, vapour_g=0.0, heat_J=0.0, o2_l=0.0, co2_l=0.0, where=None):
        if vapour_g:
            self.gone["vapour"] = self.gone.get("vapour", 0.0) + vapour_g
        if o2_l:
            self.gone["o2_l"] = self.gone.get("o2_l", 0.0) + o2_l
        if co2_l:
            self.gone["co2_l"] = self.gone.get("co2_l", 0.0) + co2_l
        self.host.shed += heat_J


# ================================================================= mixin ====
class BodyHeatMixin:
    work_out = 0.0                        # joules of mechanical work given to the world
    _rad_parts = None                     # the climate seam's per-call parts (outside_world): a CLASS default, so a world that never
                                          # keeps parts has no such key in its state, and the first night fold does not add one
                                          # (a key added mid-run broke the build-time quiet proof: a 601-tick probe, 29 s, at every start)
    shut_room_star = True                 # a SEALED room (detected, shutroom.py) radiates through its own node;
                                          # False gives the old law (every surface to the fixed 20 C world)

    # ------------------------------------------------- the shut room (S4-1) --
    def _env_radiation(self, u, eps, sl):
        """The seam of heat._law_conduct: what the surfaces of the window radiate TO. In a detected sealed room
        (a region sink whose box has no gas leaving it) the faces that look into the room exchange through the
        room's radiant node and nothing leaves the world (shutroom.star_loss); everywhere else it is the law of
        the class below (the open world's fixed 20 C, or the cold world's own star)."""
        room = SR.room_of(self)
        if room is None:
            loss = super()._env_radiation(u, eps, sl)
            if self._bh_ray_landing():
                self._bh_cache()["pend"] = (loss, sl)          # `_radiated` (right after, same tick) lands it on the surfaces the bodies see
            return loss
        rad_from = (u.solid | u.wet) & (u.n_gas > 0)
        sel = np.flatnonzero(rad_from)              # the surfaces only: a few thousand cells of a quarter million
        loss = np.zeros(rad_from.shape, self.E.dtype)
        if sel.size == 0:
            return loss
        fc = self._mix_window(sl)[1]
        fl = u.fl.ravel()[sel]
        e = np.where(u.solid.ravel()[sel], eps.ravel()[sel],
                     _mix_pick(self.mixes, "eps", _FEMISS_ARR[fl], None if fc is None else fc.ravel()[sel]))
        g = lambda a: a.ravel()[sel]                # noqa: E731
        dx = 0.1 * self.scale
        ls, tmr, _ = SR.star_loss(g(u.Ts), e, g(u.af), g(room.n_in[sl]), g(u.n_gas), dx * dx, TICK_S,
                                  g(u.Csur), g(self._star_bodies(sl)))
        loss.ravel()[sel] = ls
        if tmr is not None:
            self._bh_cache()["star_tmr"] = (int(self.tick), tmr)
        return loss

    def _star_bodies(self, sl=None):
        """Bool mask of the cells of every body with a heat record (they are not members of the room's pool), in
        the window `sl` or in the whole world."""
        if sl is None:
            sl = tuple(slice(0, n) for n in self.shape)
        off = np.array([s.start or 0 for s in sl])
        shape = np.array([s.stop - (s.start or 0) for s in sl])
        m = np.zeros(tuple(shape), bool)
        for p in self.persons:
            h = p.get("heat")
            if h is None or p.get("safe"):      # a person who left is no body on the lattice: its cells are air (w17/door)
                continue
            c = np.asarray(h["cells"], np.int64) - off
            c = c[((c >= 0) & (c < shape)).all(axis=1)]
            m[tuple(c.T)] = True
        return m

    def _star_ref(self, room, fresh=False):
        """T_mr of the shut room in C: the value the last tick law computed (no older than a body second), else
        a scan of the room. `fresh` always scans (the night jump, once per chunk and tick)."""
        c = self._bh_cache()
        got = c.get("star_tmr")
        if not fresh and got is not None and int(self.tick) - got[0] <= self._bh_period():
            return got[1]
        scan = c.get("star_scan")
        if scan is not None and scan[0] == int(self.tick) and scan[1] == getattr(self, "_matter_gen", None):
            return scan[2]
        t = SR.full_tmr(self, room, self._star_bodies())
        t = T_INF if t is None else t
        c["star_scan"] = (int(self.tick), getattr(self, "_matter_gen", None), t)
        return t

    def _star_credit(self, h, ent, J):
        """Put J joules (negative = take) into the wall cells this body's rays hit, shared by ray count, so the
        radiant exchange of a body in a shut room is booked on the walls it is with. False when no ray hit a wall
        (the caller then leaves the heat to the air as before)."""
        kind, val, _ = self._bh_rays(h, ent)
        hit = val[kind == 2]
        if len(hit) == 0:
            return False
        idx, cnt = np.unique(hit, return_counts=True)
        np.add.at(self.E, np.unravel_index(idx, self.shape), J * cnt / cnt.sum())
        _BR.touch_index(self, "E", np.unravel_index(idx, self.shape))
        return True

    # ---------------------------------------- E50: the radiation lands on what each body sees ------
    # In a room that is not sealed (a door gap, a window) there is no star, and the lattice's radiation seam takes every
    # surface cell's radiation to the FIXED 20 C world (view 1). A body's radiation lands, instead, on the surfaces its own
    # rays hit (the cached ray table `_bh_rays`): per ray the exchange is eps sigma (Ts^4 - T4_ray) / N of its face group;
    # the share whose ray leaves the lattice through an opening is the only part that leaves the world (`shed`); the rest
    # lands, joule for joule, in the cells that ray hit (a wall, another body, the body's own other zone). The air never
    # receives radiation. One table (`_bh_view`) and one router (`_rad_route`) serve the tick seam (`_radiated`), the body
    # second's view correction (`bh_second`) and the night fold (`bh_skip`). Sealed rooms keep their star; a climate world
    # keeps its own books (E50 design, owner decision A, 2026-12-12).
    bh_ray_landing = True                 # False: the old law (the seam to the fixed world, the air pays the view difference)

    def _bh_ray_landing(self):
        """True when the E50 landing is the law: switched on, bodies with heat, no climate."""
        if not self.bh_ray_landing or not hasattr(self, "_surfaces"):       # a host with no lattice (a slab world) has no radiation seam
            return False
        clim = getattr(self, "_clim", None)
        if clim is not None and clim() is not None:
            return False
        return any(q.get("heat") is not None and not q.get("safe") for q in self.persons)

    def _bh_view(self, h, ent):
        """The landing table of a body, cached against the ray table and the cell list (so it is rebuilt when the rays are
        recast every 2 sim minutes or the body moved): per (zone, face group) the rays that belong to it and the class each
        ray lands in (0 outside, 1 another zone of this body, 2 a solid cell), plus where the classes land."""
        rc = self._bh_rays(h, ent)
        got = ent.get("view")
        if got is not None and got[0] is rc and got[1] is h["cells"]:
            return got[2]
        kind, val, _dirs = rc
        nr = len(_RAY_DIRS)
        cells = np.asarray(h["cells"], np.int64)
        zone = np.asarray(h["zone"], np.int64)
        n_open, _pi, _pj, od = BN.cell_layout(cells, zone)
        sf = od.sum(axis=1) > 0
        have = np.bincount(zone, minlength=BN.NZ) > 0
        pg, pr = [], []
        for z in range(BN.NZ):
            if not have[z]:
                continue
            for k in range(6):
                r = z * nr + np.nonzero(_RAY_GROUPS[k])[0]
                pg.append(np.full(len(r), z * 6 + k, np.int64))
                pr.append(r)
        pg, pr = np.concatenate(pg), np.concatenate(pr)
        nk = np.array([g.sum() for g in _RAY_GROUPS], dtype=np.float64)
        w = 1.0 / nk[pg % 6]
        kp, vp = kind[pr], val[pr]
        wmask = kp == 2
        wcell, pdw = np.unique(vp[wmask], return_inverse=True)
        flat = np.ravel_multi_index(cells.T, self.shape)
        spread = np.zeros((BN.NZ, len(cells)))                      # where a ray that hits zone y lands: its open faces
        for y in range(BN.NZ):
            m = zone == y
            if m.any():
                wt = np.where(m, n_open, 0).astype(np.float64)
                spread[y] = wt / wt.sum() if wt.sum() > 0 else m / m.sum()
        vw = {"pg": pg, "pr": pr, "w": w, "kp": kp, "m0": kp == 0, "m1": kp == 1, "m2": wmask,
              "pdw": pdw, "wix": tuple(np.unravel_index(wcell, self.shape)) if len(wcell) else None, "nw": len(wcell),
              "yv": vp[kp == 1], "spread": spread, "cix": tuple(cells.T),
              "sc": cells[sf], "sz": zone[sf], "sW": od[sf] / od[sf].sum(axis=1)[:, None]}
        ent["view"] = (rc, h["cells"], vw)
        return vw

    def _rad_route(self, vw, a_p, sign):
        """Move the joules `a_p` (per ray-and-group pair, positive = what the body radiates along that ray) into the
        cells the rays hit: E += sign * a on walls and on the body's own cells. A hit cell that is no standing solid NOW (a door
        leaf swung off it, a thing in flight: the rays are only recast every 2 sim minutes) takes nothing, and its share counts as
        leaving, like a ray that goes out an opening; so no joule is put where the books do not count it. Returns
        (leaving, moved): `leaving` the joules not placed in a cell, `moved` the float64 sum of the E actually changed (so the
        caller books exactly what moved, float rounding included)."""
        E = self.E
        leaving = float(a_p[vw["m0"]].sum())
        moved = 0.0
        if vw["nw"]:
            wj = np.bincount(vw["pdw"], weights=a_p[vw["m2"]], minlength=vw["nw"])
            ix = vw["wix"]
            ok = (self.mat[ix] != AIR) & ~self.moving[ix]
            if not ok.all():
                leaving += float(wj[~ok].sum())
                ix = tuple(a[ok] for a in ix)
                wj = wj[ok]
            if len(wj):
                before = np.asarray(E[ix], np.float64)
                E[ix] += (sign * wj).astype(E.dtype, copy=False)
                moved += float((np.asarray(E[ix], np.float64) - before).sum())
                _BR.touch_index(self, "E", ix)
        if vw["m1"].any():
            zy = np.bincount(vw["yv"], weights=a_p[vw["m1"]], minlength=BN.NZ)
            oj = zy @ vw["spread"]
            ix = vw["cix"]
            ok = ~self.moving[ix]
            if not ok.all():
                leaving += float(oj[~ok].sum())
                ix = tuple(a[ok] for a in ix)
                oj = oj[ok]
            before = np.asarray(E[ix], np.float64)
            E[ix] += (sign * oj).astype(E.dtype, copy=False)
            moved += float((np.asarray(E[ix], np.float64) - before).sum())
            _BR.touch_index(self, "E", ix)
        return leaving, moved

    def _radiated(self, gone):
        """After the tick's radiation is taken (heat._law_conduct): the share of each body's surface-cell radiation whose
        rays hit a solid lands in those cells, and only the share that leaves the lattice stays in `shed`."""
        rt = self.__dict__.get("_bh_runtime")        # never made here: a world with no body has no runtime (test_w13_mixins)
        pend = rt.pop("pend", None) if rt is not None else None
        if pend is not None and self._bh_ray_landing():
            loss, sl = pend
            off = np.array([s.start or 0 for s in sl], np.int64)
            shp = np.array(loss.shape, np.int64)
            cache = self._bh_cache()
            for p in self.persons:
                h = p.get("heat")
                if h is None or p.get("safe"):
                    continue
                ent = cache.get(h["pid"])
                if ent is None:
                    continue
                vw = self._bh_view(h, ent)
                key = (tuple(off), tuple(shp))                  # a still body in the same window: the gather is cached with the view
                got = vw.get("gather")
                if got is None or got[0] != key:
                    rel = vw["sc"] - off
                    ok = ((rel >= 0) & (rel < shp)).all(axis=1)
                    got = vw["gather"] = (key, ok, tuple(rel[ok].T), vw["sz"][ok][:, None] * 6 + np.arange(6), vw["sW"][ok])
                _k, ok, relt, gidx, W = got
                if not ok.any():
                    continue
                S = np.asarray(loss[relt], np.float64)
                if not S.any():
                    continue
                a_g = np.bincount(gidx.ravel(), weights=(S[:, None] * W).ravel(), minlength=BN.NZ * 6)
                _out, moved = self._rad_route(vw, a_g[vw["pg"]] * vw["w"], 1.0)
                self.shed -= moved
        super()._radiated(gone)

    # ---------------------------------------------------------------- setup -
    def _bh_cache(self):
        c = self.__dict__.get("_bh_runtime")
        if c is None:
            c = self.__dict__["_bh_runtime"] = {}
        return c

    def _bh_period(self):
        return int(getattr(self, "bh_period", BODY_PERIOD))

    def _bh_tick_s(self):
        return float(getattr(self, "tick_s", TICK_S_DEFAULT))

    def _bh_dx(self):
        return 0.1 * float(getattr(self, "scale", 0.5))

    def _airsink(self):
        s = getattr(self, "airsink", None)
        if s is not None:
            return s
        env = self._bh_env(None)
        return _WorldSink(self, env["T_air"], env["rh"])

    def _bh_env(self, p):
        f = getattr(self, "bh_env", None)
        d = {"T_air": 20.0, "rh": 0.5, "v": 0.0, "T_rad": 20.0}
        if f is not None:
            d.update(f(p))
        return d

    def bh_injected(self):
        """Named injections so far: {"body_warmup": J, ...} (the ledger test reads this)."""
        return self.__dict__.setdefault("_bh_inject", {})

    def body_heat_on(self, p, cells=None, zone_idx=None, sheet=None, warm=True, clothes=None,
                     segs=None, T_core=36.9):
        """Give a person a heat record. LAZY: nothing in add_person calls it.

        `cells` (N,3) are the body's voxels and `zone_idx` their zones (a SIDE
        ARRAY in phase A, kept in the record); from `p["segs"]` when not
        given, else by height. `warm` heats the flesh from the lattice's cold
        20 C to a comfortable state and books the joules as the named
        injection "body_warmup"."""
        if cells is None:
            segs = segs if segs is not None else p.get("segs")
            if segs is not None:
                cells, zone_idx = zones_from_segs(segs)
                if "origin" in p:
                    origin = np.asarray(p["origin"], dtype=np.int64)
                else:                              # scenes._person keeps segs as offsets from the body's corner
                    origin = self._bh_flesh_cells(p).min(axis=0)
                cells = cells + origin
            else:
                cells, zone_idx = zones_by_height(self._bh_flesh_cells(p))
        if zone_idx is None:
            cells, zone_idx = zones_by_height(cells)
        cells = np.asarray(cells, dtype=np.int64)
        idx = tuple(cells.T)
        C = np.asarray(self.heat_capacity(), dtype=np.float64)[idx]
        if sheet is None:
            mass = float(C.sum() / BN.RHOC_FLESH * 1000.0)       # kg: flesh volume x 1000 kg/m3
            sheet = TI.sheet("male", mass_kg=mass, height_m=float(
                (cells[:, 2].max() - cells[:, 2].min() + 1) * self._bh_dx()))
        h = BN.new_heat_record(sheet, p.get("pid", 0), p.get("name", "p"), T_pool=T_core)
        h["cells"] = cells
        h["zone"] = np.asarray(zone_idx, dtype=np.int64)
        h["clothes"] = list(clothes or [])
        h["tick_last"] = int(self.tick) - self._bh_period()
        h["set_skin_mean"] = float(np.mean(list(TR.SET_SKIN.values())))
        h["events"] = []
        h["a_z"] = []
        p["heat"] = h
        g = self._bh_geom(p, h, force=True)
        if warm:
            self._bh_warm(p, h, g, T_core)
        self._bh_hooks(p, h, g)
        return h

    def _bh_flesh_cells(self, p):                 # pragma: no cover - World only
        mask, sl = self._person_cells(p)
        c = np.argwhere(mask)
        off = np.array([s.start or 0 for s in sl])
        return c + off

    def _bh_geom(self, p, h, force=False):
        """The geometry of the body now (areas, a_z, capacities, links), cached
        outside the state against the cell list and the lattice capacity."""
        cache = self._bh_cache()
        key = (h["pid"], h["cells"].tobytes() if len(h["cells"]) < 20000 else id(h["cells"]))
        idx = tuple(h["cells"].T)
        C = np.asarray(self.heat_capacity(), dtype=np.float64)[idx]
        ent = cache.get(h["pid"])
        if ent is None or force or ent["key"] != key or not np.array_equal(ent["C"], C):
            sheet = BN.sheet_of(h)
            g = BN.build_geom(h["cells"], h["zone"], sheet, dx=self._bh_dx(), c_vox=C)
            ent = cache[h["pid"]] = {"key": key, "C": C, "geom": g,
                                     "zp": TI.zone_params(sheet),
                                     "zgrid": None, "rayc": None}
            h["a_z"] = [float(x) for x in g["a_z"]]
            h["under"] = [bool(x) for x in g["under"]]
        return ent["geom"]

    def _bh_warm(self, p, h, g, T_core):
        """Heat the flesh to a comfortable resting state: a named injection."""
        idx = tuple(h["cells"].T)
        nodes = BN.nodes_from_T(g, h, BN.comfort_T(g, h, T_core))
        E_v, s_v = BN.from_nodes(g, h, nodes)
        E0 = float(np.asarray(self.E[idx], dtype=np.float64).sum())
        self._bh_write(idx, E_v, s_v)
        gained = float(np.asarray(self.E[idx], dtype=np.float64).sum()) - E0
        h["T_pool"] = float(T_core)
        inj = self.bh_injected()
        inj["body_warmup"] = inj.get("body_warmup", 0.0) + gained + h["C_pool"] * (T_core - BN.AMBIENT)
        self.shed -= gained + h["C_pool"] * (T_core - BN.AMBIENT)

    def _bh_write(self, idx, E_v, s_v):
        dt = self.E.dtype
        self.E[idx] = BN.exact_round(E_v, dt).astype(dt, copy=False)
        _BR.touch_index(self, "E", idx)
        sk = self._skin_field()
        sk[idx] = BN.exact_round(s_v, sk.dtype).astype(sk.dtype, copy=False)

    def _bh_hooks(self, p, h, g):
        """Hand the face-law tables to the host (BH1-BH3), if it takes them."""
        f = getattr(self, "bh_set_hooks", None)
        if f is None:
            return
        n = BN.NZ
        R_cl, f_cl = self._bh_clothing(h, 0.0)
        tables = {"gsb": g["a_z"] / np.maximum(g["R_sc"], 1e-9),         # BH1: W/(m2 lattice K)
                  "az": g["a_z"].copy(),                                  # BH2: area factor
                  "emiss": np.full(n, BA.EMISS_SKIN * BN.RAD_VIEW),       # BH2: 0.98 (x the lattice view calibration, 1.0 until C6 measures R1)
                  "conv_nat": np.full(n, 2.38 * BN.HC_FLESH),             # BH2: the ISO law (x the lattice calibration, 1.0 until C6)
                  "R_cl": R_cl, "f_cl": f_cl}                             # BH3
        f(h["pid"], h["cells"], h["zone"], tables)

    def _bh_clothing(self, h, v):
        n = BN.NZ
        R = np.zeros(n)
        f = np.ones(n)
        if CL is not None and h["clothes"]:
            for z, zn in enumerate(TI.ZONES):
                R[z] = CL.ensemble_resistance(h["clothes"], zn, v)
                f[z] = float(BA.f_cl_iso(R[z]))
        return R, f

    # --------------------------------------------------------- the law ------
    def _law_body_heat(self):
        period = self._bh_period()
        for p in self.persons:
            h = p.get("heat")
            if h is None or p.get("safe"):      # a person out of the building has no flesh on the lattice (w17/door)
                continue
            if (self.tick + p.get("pid", 0)) % period:
                continue
            self.bh_second(p, h)

    def bh_second(self, p, h):
        """One body step of `ticks since last` x tick_s seconds, any length
        (the pool is solved implicitly, so a skipped minute is stable)."""
        dt = (self.tick - h["tick_last"]) * self._bh_tick_s()
        h["tick_last"] = int(self.tick)
        if dt <= 0.0:
            return
        g = self._bh_geom(p, h)
        ent = self._bh_cache()[h["pid"]]
        zp = ent["zp"]
        sheet = BN.sheet_of(h)
        mass = sheet.mass_kg
        prm, st = h["prm"], h["stores"]
        idx = tuple(h["cells"].T)
        v = g["vox"]
        C, Cs, Cb, sh, zi, Av, Vv = v["C_v"], v["Cs_v"], v["Cb_v"], v["shell"], v["zone"], v["A_v"], v["V_v"]
        n = len(C)
        E = np.asarray(self.E[idx], dtype=np.float64)
        s = np.where(sh, np.asarray(self._skin_field()[idx], dtype=np.float64), 0.0)
        Tm = BN.AMBIENT + E / C
        Ts = np.where(sh, Tm + s, Tm)
        Tb = np.where(sh, Tm - s * Cs / np.where(sh, Cb, 1.0), Tm)
        Tp = h["T_pool"]
        env = self._bh_env(p)
        a_z = g["a_z"]
        # ---- zone skin means (area-weighted) and the controllers ----
        w_sk = np.where(sh, Av * a_z[zi], 0.0)
        zsk = np.zeros(BN.NZ)
        zarea = np.zeros(BN.NZ)
        np.add.at(zsk, zi, w_sk * Ts)
        np.add.at(zarea, zi, w_sk)
        zsk = np.where(zarea > 0, zsk / np.where(zarea > 0, zarea, 1.0), Tb[0])
        sk_T = {TI.ZONES[z]: float(zsk[z]) for z in range(BN.NZ)}
        a_true = {TI.ZONES[z]: float(g["A_true"][z]) for z in range(BN.NZ)}
        hour = 12.0 + self.tick * self._bh_tick_s() / 3600.0
        set_core = TR.set_points(prm, hour, h["asleep"], h["set_offset"])
        dehyd = DG.deficit_pct(st, mass)
        sig = TR.signals(Tp + TR.DT_BRAIN, sk_T, set_core, h["set_skin"], a_true, dehyd)
        if h["alive"]:
            _, ctl = TR.controllers(sig, prm, h["ctl"], dt, mass, Tp, 1.0)
            self._bh_events(p, h, ctl, mass)
        else:
            ctl = TR.Outputs({z: 0.0 for z in TI.ZONES}, {z: 1.0 for z in TI.ZONES}, 0.0)
        # ---- power: one source ----
        qz = np.array([zp[z].q_m for z in TI.ZONES])
        q_v = TI.metab_power(qz[zi], Vv, Tb, sheet.bmr_scale)
        if not h["alive"]:
            q_v = q_v * 0.0
        else:
            ad = DG.adapt(st)                         # a long fast cuts the basal heat (E38; 0 for a body not losing tissue)
            if ad > 0.0:
                q_v = q_v * (1.0 - ad)
        P_tissue = float(q_v.sum())
        mb = EN.met_b_of(P_tissue, mass) if P_tissue > 0 else 0.9
        met = h["met"]
        floor = EN.rest_floor_w(P_tissue, mass, sheet.height_m, not h["asleep"])
        P_gait = EN.p_gait(met, mb, mass, floor) if h["alive"] else 0.0
        P_shiv = ctl.shiver_w
        zw = {TI.ZONES[z]: float(C[(zi == z)].sum()) for z in range(BN.NZ) if (zi == z).any()}   # a zone with no voxel now (an arm swung off the lattice) takes no share
        work_v = np.zeros(n)                          # gait + shiver + continuous effort, W per voxel
        for power, row in ((P_gait, "gait"), (P_shiv, "shiver")):
            if power <= 0.0:
                continue
            for zn, wt in EN.heat_share(EN.USE[row], zw).items():
                z = TI.ZONE_INDEX[zn]
                m = zi == z
                if m.any():
                    work_v[m] += power * wt * C[m] / C[m].sum()
        # discrete acts: the joules billed since the last second, deposited exactly
        pend = h["work"]["pending_zone_J"]
        act_v = np.zeros(n)
        act_J = 0.0
        for zn, J in list(pend.items()):
            z = TI.ZONE_INDEX[zn]
            m = zi == z
            if m.any():
                act_v[m] += J / dt * C[m] / C[m].sum()
                act_J += J
                del pend[zn]
            # else: a zone with no voxel on the lattice now (its arm is a free body in the air, mid-swing) has nowhere to put the
            # joules: they stay billed (bh_terms counts them as pending) until its flesh is back, never dropped (E51: -0.03 J a swing)
        P_act_w = act_J / dt
        if h["alive"]:
            self.bh_exert(h, dt, max(met - 1.0, 0.0) + (P_shiv + P_act_w) / (EN.MET_W_PER_KG * mass))
        P_demand = P_tissue + P_gait + P_shiv
        if h["alive"]:
            dg = DG.step(st, dt, P_demand, mass_kg=mass)
        else:
            dg = {"capacity": 1.0, "o2_L": 0.0, "co2_L": 0.0, "unmet_J": 0.0, "tef_J": 0.0}
        cap = dg["capacity"]
        P_total = P_demand + P_act_w
        h["p_total_w"] = P_total
        h["P_tissue_w"] = P_tissue
        # ---- the bulk nodes ----
        Q = (q_v + work_v) * cap + act_v
        tef_w = dg["tef_J"] / dt
        if tef_w > 0.0:
            m = zi == TI.ZONE_INDEX["torso"]
            Q[m] += tef_w * C[m] / C[m].sum()
        w_core = np.array([zp[z].w_b_core for z in TI.ZONES])
        dens = (work_v * cap + act_v) / np.maximum(Vv, 1e-12)        # W/m3 of work heat
        vess_z = np.array([ctl.vessel[z] for z in TI.ZONES])
        w0v = w_core[zi]
        wb = w0v * np.where(sh, BN.shell_flow_factor(vess_z[zi]), 1.0) + (EN.hyperemia_w(w0v, dens) - w0v)
        circ = h["circ"]
        g_b = TI.perfusion_g(wb, Vv, TI.perfusion_factor(Tb, 0.0, circ))
        eps_z = np.array([zp[z].eps_cc for z in TI.ZONES])
        eps_b = eps_z[zi]
        # ---- the skin nodes (surface voxels) ----
        surf = np.nonzero(sh)[0]
        Qs = np.zeros(len(surf))
        # sweat, evaporation and condensation by zone, then shared out by area
        R_cl, f_cl = self._bh_clothing(h, env["v"])
        h["R_cl"] = R_cl.tolist()
        film = np.array(h["film_g"], dtype=np.float64)
        new_film = film.copy()
        lat_J = vap_g = diffuse_g = drip_g = 0.0
        sweat_made = 0.0
        sweat_zone = {z: ctl.sweat_g_s[z] * dt for z in TI.ZONES}
        e_z = []
        for z in range(BN.NZ):
            e = {"T_air": env["T_air"], "rh": env["rh"], "v": env["v"], "T_rad": env["T_rad"],
                 "R_cl": float(R_cl[z]), "f_cl": float(f_cl[z]), "T_mrt": None, "h_fixed": None}
            e_z.append(e)
            if g["A_true"][z] <= 0 or zarea[z] <= 0:
                continue
            Tz = sk_T[TI.ZONES[z]]
            hnat = float(BA.h_c_nat(Tz - env["T_air"])) * BN.HC_FLESH
            hc = max(hnat, float(BA.h_c_forced(env["v"]))) if R_cl[z] <= 0 else hnat
            ev = BN.evap_zone(Tz, e, g["A_true"][z], hc, sweat_zone[TI.ZONES[z]], film[z], dt)
            new_film[z] = ev["film_g"]
            drip_g += ev["drip_g"]
            vap_g += ev["evap_g"] + ev["diffuse_g"]
            diffuse_g += ev["diffuse_g"]
            sweat_made += sweat_zone[TI.ZONES[z]]
            lat_J += ev["latent_w"] * dt
            msk = np.nonzero(sh[surf] * (zi[surf] == z))[0]
            if len(msk):
                wts = Av[surf][msk]
                Qs[msk] -= ev["latent_w"] * wts / wts.sum()
        # forced convection beyond the face law (bare zones) and the radiant correction
        gain_J = 0.0
        self._bh_fself(h, g, ent)
        t4ray = self._bh_ray_T4(h, ent, zsk, env)
        Tmrt4 = self._bh_group_mean(t4ray)
        Ts_s = Ts[surf]
        zs = zi[surf]
        As = Av[surf] * a_z[zs]
        bare = R_cl[zs] <= 0.0
        hf = float(BA.h_c_forced(env["v"]))
        hn = BA.h_c_nat(Ts_s - env["T_air"]) * BN.HC_FLESH
        Q_forced = np.where(bare, As * np.maximum(hf - hn, 0.0) * (env["T_air"] - Ts_s), 0.0)
        Qs += Q_forced
        q_rad = np.zeros(len(surf))
        od = v["open_dir"][surf]
        af = np.sqrt(np.clip(C[surf] / (BN.RHOC_FLESH * self._bh_dx() ** 3), 1e-6, 1.0))
        face_a = self._bh_dx() ** 2 * af
        # per face: T^4 of what that face sees (6 normal groups per zone)
        t4 = Tmrt4[zs]                                       # (m, 6) in K^4
        room = SR.room_of(self)
        ref_c = T_INF if room is None else self._star_ref(room)      # what the lattice radiates to (C)
        gain4 = ((t4 - (ref_c + 273.15) ** 4) * od).sum(axis=1) * face_a * a_z[zs]
        h_r = BA.h_r(Ts_s, ref_c, BA.EMISS_SKIN * BN.RAD_VIEW, 1.0)
        # bare: the lattice radiates eps sigma (Ts^4 - Tinf^4); add eps sigma (Tmrt^4 - Tinf^4)
        q_rad = np.where(bare, BA.EMISS_SKIN * BN.RAD_VIEW * SIGMA * gain4, 0.0)
        # clothed: the series conductance carries the radiative share h_r/h of the linearised flux
        if (~bare).any():
            Tm_eff = (np.where(od.sum(axis=1) > 0, (t4 * od).sum(axis=1) / np.maximum(od.sum(axis=1), 1), 0.0)) ** 0.25 - 273.15
            hc_s = hn
            hh = hc_s + h_r
            ser = As * (h_r / np.maximum(hh, 1e-9)) / (R_cl[zs] + 1.0 / (f_cl[zs] * np.maximum(hh, 1e-9)))
            q_rad = np.where(bare, q_rad, ser * (Tm_eff - ref_c) * (od.sum(axis=1) > 0))
        Qs += q_rad
        gain_J += float(Q_forced.sum() + q_rad.sum()) * dt
        # in a shut room the radiative exchange is with the WALLS the rays hit, not the air
        rad_walls = 0.0
        landing = False
        if room is not None:
            rad_walls = float(q_rad.sum()) * dt
            if not self._star_credit(h, ent, -rad_walls):
                rad_walls = 0.0
        elif self._bh_ray_landing():
            # E50: no star, so each ray's exchange is paid by the class that ray hits (a wall, another body, this body's other zone, or
            # the world past an opening); the air pays nothing for radiation. The cells it is taken from are written after `_bh_write`.
            landing = True
            vw = self._bh_view(h, ent)
            odn = od / np.maximum(od.sum(axis=1), 1)[:, None]
            gi = (zs[:, None] * 6 + np.arange(6)).ravel()
            c_zk = np.bincount(gi, weights=np.where(bare[:, None], od * (face_a * a_z[zs])[:, None], 0.0).ravel(),
                               minlength=BN.NZ * 6) * (BA.EMISS_SKIN * BN.RAD_VIEW * SIGMA)
            q_zk = np.bincount(gi, weights=(np.where(bare, 0.0, q_rad)[:, None] * odn).ravel(), minlength=BN.NZ * 6)
            ref4 = (ref_c + 273.15) ** 4
            x_p = (c_zk[vw["pg"]] * (t4ray[vw["pr"]] - ref4) + q_zk[vw["pg"]]) * vw["w"] * dt
            rad_walls = float(q_rad.sum()) * dt
        # dermal perfusion with the vessel reflex
        w_skin = np.array([zp[z].w_b_skin for z in TI.ZONES])
        vess = np.array([h["ctl"]["vessel"][z] for z in TI.ZONES])
        g_s = TI.perfusion_g(w_skin[zs], As * TI.SKIN_M,
                             TI.perfusion_factor(Ts_s, 0.0, circ) * vess[zs])
        eps_s = eps_z[zs]
        # ---- breath (a pool sink) ----
        V_E = BN.RMV_L_MIN * P_total / (EN.MET_W_PER_KG * mass)
        br = BA.breath_loss(V_E, env["T_air"], env["rh"], T_core=Tp) if h["alive"] else \
            {"sens_w": 0.0, "lat_w": 0.0, "water_g_s": 0.0}
        Q_o = br["sens_w"] + br["lat_w"]
        # ---- Pennes, bulk + skin nodes, the pool closed form ----
        T_all = np.concatenate([Tb, Ts_s])
        C_all = np.concatenate([np.where(sh, Cb, C), Cs[surf]])
        g_all = np.concatenate([g_b, g_s])
        Q_all = np.concatenate([Q, Qs])
        eps_all = np.concatenate([eps_b, eps_s])
        Tn, Tp1, B = TI.pennes_step(T_all, C_all, g_all, Q_all, dt, Tp, h["C_pool"], Q_o, eps_all)
        dEb = C_all[:n] * (Tn[:n] - Tb)
        dEs = C_all[n:] * (Tn[n:] - Ts_s)
        dE = dEb.copy()
        dE[surf] += dEs
        E1 = E + dE
        Tm1 = BN.AMBIENT + E1 / C
        s1 = np.zeros(n)
        s1[surf] = Tn[n:] - Tm1[surf]
        self._bh_write(idx, E1, s1)
        if landing:
            x_out, x_moved = self._rad_route(vw, x_p, -1.0)       # what the body gained along each ray, paid by the ray's class
            self.shed -= rad_walls + x_moved                       # the world past an opening paid x_out; x_moved is NEGATIVE (cells lost it)
        h["T_pool"] = float(Tp1)
        h["film_g"] = new_film.tolist()
        # ---- what the room is given, through the one sink ----
        sink = self._airsink()
        ins_g = br["water_g_s"] * dt
        st["water_ml"] -= sweat_made + diffuse_g + ins_g
        h["watch_rate"] = {"water_g_s": (sweat_made + diffuse_g + ins_g) / dt, "P_w": P_total}     # what this law took and burned per second: the fold's forecast reads it (slowbody.watch_horizon)
        deliver(sink, vapour_g=vap_g, latent_J=lat_J, sensible_J=-(gain_J - rad_walls),
                o2_l=0.0, co2_l=0.0, where=None)
        book = h["work"]                    # the gas of the acts billed since the last second
        act_o2, act_co2 = book.pop("o2_L", 0.0), book.pop("co2_L", 0.0)
        deliver(sink, vapour_g=ins_g, latent_J=br["lat_w"] * dt, sensible_J=br["sens_w"] * dt,
                o2_l=-(dg["o2_L"] + act_o2), co2_l=dg["co2_L"] + act_co2, where=None)
        h["drip_g"] = h.get("drip_g", 0.0) + drip_g
        # ---- readouts the rest of the sim reads ----
        a_sum = float(g["A_true"].sum())
        h["T_skin_mean"] = float((zsk * g["A_true"]).sum() / a_sum)
        h["set_core"] = set_core
        h["dehyd_pct"] = DG.deficit_pct(st, mass)
        h["hunger"] = DG.hunger(st)
        h["thirst"] = DG.thirst(st, mass)
        if h["clothes"]:                                   # wind and wetness change the garment's resistance
            self._bh_hooks(p, h, g)
        h["unmet_J"] = h.get("unmet_J", 0.0) + dg["unmet_J"]
        h["fit"] = {"cold": float(np.interp(Tp1, [c[0] for c in COLD_BAND], [c[1] for c in COLD_BAND])),
                    "hot": float(np.interp(Tp1, [c[0] for c in HOT_BAND], [c[1] for c in HOT_BAND]))}
        h["fit"].update(DG.fits(st))                       # E38: thirst, hunger, low blood sugar (the one route to the faint)
        h["last"] = {"sweat_g": sweat_made, "latent_J": lat_J, "breath_sens_J": br["sens_w"] * dt,
                     "breath_lat_J": br["lat_w"] * dt, "gain_J": gain_J, "tef_J": dg["tef_J"],
                     "o2_L": dg["o2_L"], "co2_L": dg["co2_L"], "dt": dt, "P_total_w": P_total,
                     "capacity": cap, "Q_forced_J": float(Q_forced.sum() * dt),
                     "Q_rad_J": float(q_rad.sum() * dt)}
        return h["last"]

    def _bh_events(self, p, h, ctl, mass):
        for verb, edge in TR.events(h["prm"], ctl, mass, h["flags"]):
            h["events"].append((int(self.tick), verb, edge))
            if len(h["events"]) > 64:
                del h["events"][0]
            f = getattr(self, "bh_emit", None)
            if f is not None:
                f(p, verb, edge)

    # ---------------------------------------- mean radiant temperature -------
    def _bh_zgrid(self, h, ent):
        zg = ent["zgrid"]
        if zg is None:
            zg = np.full(self.shape, -1, dtype=np.int8)
            zg[tuple(h["cells"].T)] = h["zone"]
            ent["zgrid"] = zg
        return zg

    def _bh_rays(self, h, ent):
        """What each of the 26 rays of each zone hits first, found once per
        shape of the body (cached outside the state): kind 0 = leaves the
        lattice, 1 = another zone of this body (value = zone), 2 = some other
        solid (value = flat cell index). A ray skips its OWN zone."""
        # the walls may have changed (a door opened): look again every two sim minutes
        if ent["rayc"] is not None and (self.tick - ent.get("rayc_tick", 0)) * self._bh_tick_s() < RAY_REFRESH_S:
            return ent["rayc"]
        ent["zgrid"] = None
        zg = self._bh_zgrid(h, ent)
        shape = np.array(self.shape)
        cent = np.zeros((BN.NZ, 3))
        have = np.zeros(BN.NZ, dtype=bool)
        for z in range(BN.NZ):
            m = h["zone"] == z
            if m.any():
                cent[z] = h["cells"][m].mean(axis=0) + 0.5
                have[z] = True
        nr = len(_RAY_DIRS)
        pos = np.repeat(cent, nr, axis=0)
        dirs = np.tile(_RAY_DIRS, (BN.NZ, 1))
        zown = np.repeat(np.arange(BN.NZ), nr)
        kind = np.zeros(BN.NZ * nr, dtype=np.int8)
        val = np.zeros(BN.NZ * nr, dtype=np.int64)
        alive = np.repeat(have, nr)
        mat = self.mat
        steps = int(np.ceil(np.linalg.norm(shape) / _RAY_STEP)) + 2
        for _ in range(steps):
            if not alive.any():
                break
            pos[alive] += dirs[alive] * _RAY_STEP
            cell = np.floor(pos).astype(np.int64)
            out = ((cell < 0) | (cell >= shape)).any(axis=1) & alive
            alive &= ~out                                  # kind 0 stays: the world past the edge
            ins = np.nonzero(alive)[0]
            if len(ins) == 0:
                break
            c = cell[ins]
            solid = mat[c[:, 0], c[:, 1], c[:, 2]] != 0
            for k_, k in enumerate(ins):
                if not solid[k_]:
                    continue
                zc = int(zg[tuple(c[k_])])
                if zc == zown[k]:
                    continue
                if zc >= 0:
                    kind[k], val[k] = 1, zc
                else:
                    kind[k], val[k] = 2, int(np.ravel_multi_index(tuple(c[k_]), self.shape))
                alive[k] = False
        ent["rayc"] = (kind, val, dirs)
        ent["rayc_tick"] = int(self.tick)
        return ent["rayc"]

    def _bh_fself(self, h, g, ent):
        """The view factors the compact model takes from the lattice: for each
        zone, the share of what its open faces see that is the body itself
        (rays that hit another zone), weighted by open-face area. Stored in
        the geometry (and so in the compact model's inputs)."""
        if ent.get("fself_done"):
            return
        kind, val, dirs = self._bh_rays(h, ent)
        nr = len(_RAY_DIRS)
        hit = (kind == 1).reshape(BN.NZ, nr).astype(float)
        v = g["vox"]
        af = np.sqrt(np.clip(v["C_v"] / (BN.RHOC_FLESH * self._bh_dx() ** 3), 1e-6, 1.0))
        for z in range(BN.NZ):
            m = v["zone"] == z
            if not m.any():
                continue
            fa = (v["open_dir"][m] * af[m][:, None]).sum(axis=0)          # open face area per normal
            tot = fa.sum()
            if tot <= 0:
                continue
            f = 0.0
            for k, nrm in enumerate(FACES):
                sel = (_RAY_DIRS @ nrm) > 1e-9
                f += fa[k] * hit[z, sel].mean()
            g["f_self"][z] = f / tot
        ent["fself_done"] = True

    def _bh_ray_T4(self, h, ent, zsk, env):
        """T^4 (K^4) at the END of each cached ray (NZ*26 of them): the world past the lattice edge for a ray that
        leaves, the zone's skin temperature `zsk` (C, per zone) for a ray that hits another zone of this body, the cell's
        own temperature for any other solid. The ONE reading the tick correction (`_bh_mrt`) and the night fold use."""
        kind, val, dirs = self._bh_rays(h, ent)
        T = np.empty(len(kind))
        e = kind == 0
        if e.any():
            T[e] = [self._bh_T_rad(dirs[k], env) for k in np.nonzero(e)[0]]
        z1 = kind == 1
        T[z1] = zsk[val[z1]]
        c2 = kind == 2
        if c2.any():
            Cap = np.asarray(self.heat_capacity(), dtype=np.float64).reshape(-1)
            Ef = np.asarray(self.E, dtype=np.float64).reshape(-1)
            T[c2] = BN.AMBIENT + Ef[val[c2]] / Cap[val[c2]]
        return (T + 273.15) ** 4

    @staticmethod
    def _bh_group_mean(t4ray):
        """(NZ, 6) mean of the per-ray T^4 over each outward-normal group's rays."""
        t4 = np.asarray(t4ray).reshape(BN.NZ, len(_RAY_DIRS))
        out6 = np.zeros((BN.NZ, 6))
        for k in range(6):
            out6[:, k] = t4[:, _RAY_GROUPS[k]].mean(axis=1)
        return out6

    def _bh_mrt(self, p, h, g, ent, zsk, env):
        """T^4 (K^4) that each of the 6 outward-normal groups of each zone sees:
        26 rays from each zone's centroid, each ray skips its own zone, then
        hits the first solid (a body zone at its skin temperature, any other
        solid at its own) or leaves the lattice and sees the world. Where the
        rays go is cached against the body's shape; only the temperatures at
        their ends are read each second."""
        nr = len(_RAY_DIRS)
        t4 = self._bh_ray_T4(h, ent, zsk, env).reshape(BN.NZ, nr)
        out6 = np.zeros((BN.NZ, 6))
        for k, nrm in enumerate(FACES):
            sel = (_RAY_DIRS @ nrm) > 1e-9
            out6[:, k] = t4[:, sel].mean(axis=1)
        return out6

    def _bh_T_rad(self, d, env):
        f = getattr(self, "bh_T_rad", None)
        return f(d) if f is not None else env["T_rad"]

    # ------------------------------------------------------- the hand-over --
    def bh_to_nodes(self, p):
        h = p["heat"]
        g = self._bh_geom(p, h)
        idx = tuple(h["cells"].T)
        return BN.to_nodes(g, h, np.asarray(self.E[idx], dtype=np.float64),
                           np.asarray(self._skin_field()[idx], dtype=np.float64))

    def bh_from_nodes(self, p, nodes):
        h = p["heat"]
        g = self._bh_geom(p, h)
        idx = tuple(h["cells"].T)
        E_v, s_v = BN.from_nodes(g, h, nodes)
        self._bh_write(idx, E_v, s_v)
        h["T_pool"] = float(BN.temps(nodes)[BN.POOL])
        h["film_g"] = nodes["film_g"].tolist()

    def bh_exert(self, h, dt, x_met):
        """Advance the body's exertion integral (MET-seconds) by `dt` seconds of a constant work `x_met` MET above rest: the closed form, exact for any dt."""
        a = math.exp(-dt / EXERT_TAU_S)
        h["exert_Ms"] = h.get("exert_Ms", 0.0) * a + x_met * EXERT_TAU_S * (1.0 - a)

    def _bh_lattice_rad(self, h):
        """Joules ONE tick of the lattice's radiation seam (`_env_radiation`, the law of the ticks) takes from this body's
        cells at their state now (float64). The seam is asked on the body's box, and only the body's own cells are summed
        (the wall or floor in the box belongs to the net)."""
        c = np.asarray(h["cells"], np.int64)
        lo, hi = c.min(axis=0), c.max(axis=0) + 1
        sl = tuple(slice(max(int(lo[i]) - 1, 0), min(int(hi[i]) + 1, self.shape[i])) for i in range(3))
        u = self._surfaces(sl)
        sc, _fc = self._mix_window(sl)
        eps = self._eps_over(_mix_pick(self.mixes, "eps", self._emiss_table()[u.mat], sc), sl)
        loss = self._env_radiation(u, eps, sl)
        if self.__dict__.get("_rad_parts") is not None:
            self._rad_parts = None                  # the climate seam's per-call parts belong to the tick law's own call
        rt = self.__dict__.get("_bh_runtime")
        if rt is not None:
            rt.pop("pend", None)                     # and the E50 landing waits for the tick law's own `_radiated`
        off = np.array([s.start for s in sl])
        cc = c - off
        return float(loss[tuple(cc.T)].sum(dtype=np.float64))

    def _bh_face_area(self, g):
        """(NZ*6,) the open face area of each (zone, normal group) in lattice units of the body: sum over the zone's cells of
        open-face x face area x the zone's area factor. The weight the correction (bh_second) and the fold share."""
        v = g["vox"]
        af = np.sqrt(np.clip(v["C_v"] / (BN.RHOC_FLESH * self._bh_dx() ** 3), 1e-6, 1.0))
        face_a = self._bh_dx() ** 2 * af
        zi = v["zone"]
        gi = (zi[:, None] * 6 + np.arange(6)).ravel()
        return np.bincount(gi, weights=(v["open_dir"] * (face_a * g["a_z"][zi])[:, None]).ravel(), minlength=BN.NZ * 6)

    def bh_skip(self, p, dt, env=None, met=None):
        """The night skip: voxels -> nodes -> advance(dt) -> voxels, with the
        same sink as the ticks."""
        h = p["heat"]
        g = self._bh_geom(p, h)
        ent = self._bh_cache()[h["pid"]]
        self._bh_fself(h, g, ent)
        nodes = self.bh_to_nodes(p)
        e = self._bh_env(p) if env is None else env
        R_cl, f_cl = self._bh_clothing(h, e.get("v", 0.0))
        e = dict(e)
        room = SR.room_of(self)
        if room is not None:                       # the radiant node of the shut room (shutroom.py)
            e["T_rad"] = self._star_ref(room, fresh=True)
        e["zones"] = {TI.ZONES[z]: {"R_cl": float(R_cl[z]), "f_cl": float(f_cl[z])} for z in range(BN.NZ)}
        lattice = room is None and hasattr(self, "_surfaces")       # a host with no lattice (a slab world) has no radiation seam
        land = lattice and self._bh_ray_landing()
        if land:
            # E50: the compact law sees what the ticks' correction sees, zone by zone: each face group's rays end on a wall, another
            # zone of this body (at its skin temperature now) or the world past an opening; the area-weighted T^4 is the zone's T_mrt.
            vw = self._bh_view(h, ent)
            sk0, _ = BN.zone_means(nodes)
            t4ray = self._bh_ray_T4(h, ent, sk0, e)
            a_zk = self._bh_face_area(g)
            t4zk = self._bh_group_mean(t4ray).reshape(-1)
            a_z6, t_z6 = a_zk.reshape(BN.NZ, 6), (a_zk * t4zk).reshape(BN.NZ, 6)
            for z in range(BN.NZ):
                if a_z6[z].sum() > 0:
                    e["zones"][TI.ZONES[z]]["T_mrt"] = float((t_z6[z].sum() / a_z6[z].sum()) ** 0.25 - 273.15)
        elif lattice:
            L0 = self._bh_lattice_rad(h)               # a climate world keeps the E48 law (its radiation is booked by cause)
        out = BN.advance(h, nodes, g, e, dt, met=h["met"] if met is None else met)
        self.bh_from_nodes(p, nodes)
        h["watch_rate"] = {"water_g_s": (out["sweat_g"] + out["diffuse_g"] + out["breath_water_g"]) / dt,       # the same two numbers the ticks write: what this law took
                           "P_w": (out["metabolic_J"] + out["unmet_J"]) / dt}                                    # and burned (the demand it asked of the stores), per second
        if h["alive"]:
            self.bh_exert(h, dt, max((h["met"] if met is None else met) - 1.0, 0.0))
        h["drip_g"] = h.get("drip_g", 0.0) + out["drip_g"]      # the same book the ticks write
        rad_walls = 0.0
        if room is not None and self._star_credit(h, ent, out["rad_J"]):
            rad_walls = out["rad_J"]               # what the body radiated went to the walls it sees
        rad_shed = 0.0
        landed = 0.0
        if land:
            # The compact law's net radiation `rad_J` is shared out by the per-ray flux (Ts^4 - T4_ray) at the zone's mean skin
            # over the step: the share whose rays leave through an opening is `shed`, the share whose rays hit a solid lands in
            # that solid, the share between this body's own zones stays in the sensible heat (it nets to nothing but the
            # reciprocity residual). Every joule the body gave is booked once.
            sk1, _ = BN.zone_means(nodes)
            ts4 = 0.5 * ((sk0 + 273.15) ** 4 + (sk1 + 273.15) ** 4)
            c_zk = a_zk * (BA.EMISS_SKIN * BN.RAD_VIEW * SIGMA)
            f_p = c_zk[vw["pg"]] * vw["w"] * (ts4[vw["pg"] // 6] - t4ray[vw["pr"]])
            F = float(f_p.sum())
            if abs(F) > 1e-9 * max(float(np.abs(f_p).sum()), 1e-300):
                a_p = np.where(vw["m1"], 0.0, f_p) * (out["rad_J"] / F)
                rad_shed, landed = self._rad_route(vw, a_p, 1.0)
        elif lattice:
            # THE OPEN-WORLD RADIATION OF A CLIMATE WORLD (E48): the lattice radiates the body's cells to the fixed world and that
            # heat LEAVES (`shed`): the seam is asked at the cells' state before and after the step, times the ticks of the step.
            rad_shed = 0.5 * (L0 + self._bh_lattice_rad(h)) * (dt / TICK_S)
        sink = self._airsink()
        if land:
            deliver(sink, vapour_g=out["vapour_g"], latent_J=out["latent_J"], o2_l=-out["o2_l"], co2_l=out["co2_l"])
            deliver(sink, sensible_J=out["sensible_J"] - rad_shed - landed)
            self.shed += rad_shed
        elif rad_shed:
            deliver(sink, vapour_g=out["vapour_g"], latent_J=out["latent_J"], o2_l=-out["o2_l"], co2_l=out["co2_l"])
            deliver(sink, sensible_J=out["sensible_J"] - rad_shed)
            self.shed += rad_shed
            ob = getattr(self, "outside_booked", None)
            if ob is not None:                     # a climate world books its radiation by cause: this is the `rad` part
                ob["rad"] += rad_shed
        else:
            deliver(sink, vapour_g=out["vapour_g"], latent_J=out["latent_J"],
                    sensible_J=out["sensible_J"] - rad_walls, o2_l=-out["o2_l"], co2_l=out["co2_l"])
        h["tick_last"] = int(self.tick)
        return out

    # ------------------------------------------------ acts, food, readouts ---
    def note_work(self, p, tag, J, kind, zone_weights=None):
        """Bill an act once (energetics.spend_J): the actor's stores pay, work_out is credited."""
        h = p["heat"]
        if zone_weights is None:
            g = self._bh_geom(p, h)
            zone_weights = {TI.ZONES[z]: float(g["C_shell"][z] + g["C_core"][z]) for z in range(BN.NZ)
                            if g["n_vox"][z] > 0}
        now = self.tick * self._bh_tick_s()
        self.work_out = float(self.work_out)
        return EN.spend_J(h, self, tag, J, kind, now, zone_weights, mass_kg=h["sheet"]["mass_kg"])

    def release_work(self, J):
        """Work an act put into the world leaves work_out (energetics.release_J);
        the caller deposits the same joules in E."""
        self.work_out = float(self.work_out)
        return EN.release_J(self, J)

    def p_total(self, p):
        return p["heat"].get("p_total_w", 0.0)

    def eat(self, p, food_rec):
        """Put food in the stomach. Its chemical energy enters the books as the
        named injection "food" (the food thing leaves the world through its own
        ledger); returns the mass eaten, grams."""
        J = DG.food_ge_kj(food_rec) * 1000.0
        inj = self.bh_injected()
        inj["food"] = inj.get("food", 0.0) + J
        self.shed -= J
        return DG.ingest(p["heat"]["stores"], food_rec)

    def drink(self, p, ml, name="water"):
        return self.eat(p, DG.food(name, ml))

    def bh_void(self, p):
        """Pass water and faeces: the matter leaves the body (the pour topic
        places it) carrying its chemical energy, which the books show as the
        named injection "excreta" going negative. Returns (urine_ml, urea_g,
        faeces_g)."""
        st = p["heat"]["stores"]
        ml, urea, ju = DG.void_bladder(st)
        gf, jf = DG.void_colon(st)
        inj = self.bh_injected()
        inj["excreta"] = inj.get("excreta", 0.0) - (ju + jf)
        self.shed += ju + jf
        return ml, urea, gf

    def body_temps(self, p):
        """Readouts, C: core (pool), hypothalamus, tympanic (head core), mean
        skin, and every zone's skin and core."""
        h = p["heat"]
        g = self._bh_geom(p, h)
        idx = tuple(h["cells"].T)
        v = g["vox"]
        E = np.asarray(self.E[idx], dtype=np.float64)
        s = np.where(v["shell"], np.asarray(self._skin_field()[idx], dtype=np.float64), 0.0)
        Tm = BN.AMBIENT + E / v["C_v"]
        Ts = np.where(v["shell"], Tm + s, Tm)
        Tb = np.where(v["shell"], Tm - s * v["Cs_v"] / np.where(v["shell"], v["Cb_v"], 1.0), Tm)
        zi = v["zone"]
        skin, core = {}, {}
        for z, zn in enumerate(TI.ZONES):
            m = (zi == z) & v["shell"]
            wt = v["A_v"][m]
            skin[zn] = float((Ts[m] * wt).sum() / wt.sum()) if m.any() else float("nan")
            mc = zi == z
            core[zn] = float((Tb[mc] * v["C_v"][mc]).sum() / v["C_v"][mc].sum()) if mc.any() else float("nan")
        a = g["A_true"]
        ms = float(sum(skin[zn] * a[z] for z, zn in enumerate(TI.ZONES) if not math.isnan(skin[zn])) / a.sum())
        return {"core": h["T_pool"], "hypothalamus": h["T_pool"] + TR.DT_BRAIN, "tympanic": core["head"],
                "skin_mean": ms, "skin": skin, "zone_core": core}

    def body_heat_death(self, p):
        """Death: the pool's energy goes into the torso and head voxels (kept);
        circ = 0 so nothing is perfused, no flag says so."""
        h = p["heat"]
        g = self._bh_geom(p, h)
        idx = tuple(h["cells"].T)
        J = h["C_pool"] * (h["T_pool"] - BN.AMBIENT)
        v = g["vox"]
        E = np.asarray(self.E[idx], dtype=np.float64)
        m = np.isin(v["zone"], [TI.ZONE_INDEX["torso"], TI.ZONE_INDEX["head"]])
        E = E.copy()
        E[m] += J * v["C_v"][m] / v["C_v"][m].sum()
        s = np.where(v["shell"], np.asarray(self._skin_field()[idx], dtype=np.float64), 0.0)
        self._bh_write(idx, E, s)
        h["T_pool"] = BN.AMBIENT
        h["circ"] = 0.0
        h["alive"] = False
        p["alive"] = False

    def bh_terms(self):
        """Every body term of the energy and mass books, in one dict."""
        pool = stores = pend = 0.0
        m_stores = unplaced = 0.0
        for p in self.persons:
            h = p.get("heat")
            if h is None:
                continue
            pool += h["C_pool"] * (h["T_pool"] - BN.AMBIENT)
            stores += DG.stores_J(h["stores"])
            # sweat that ran off the skin and urine that overflowed the bladder are
            # still matter of this body's books until the pour topic places them
            lost = h.get("drip_g", 0.0) + h["stores"]["leak_ml"]
            unplaced += lost
            m_stores += DG.stores_g(h["stores"]) + float(np.sum(h["film_g"])) + lost
            pend += float(sum(h["work"]["pending_zone_J"].values()))
        return {"pool_J": pool, "stores_J": stores, "pending_J": pend, "work_out": float(self.work_out),
                "injected": dict(self.bh_injected()), "stores_g": m_stores,
                "unplaced_g": unplaced}
