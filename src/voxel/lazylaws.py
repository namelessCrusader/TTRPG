"""LazyLawsMixin: EXACT SPEEDUPS FOR A WORLD WITH ONE WARM THING IN IT (wave 15, S4-3).

A warm body keeps "heat is here" true for ever (E != 0), so every law that
asks it wakes and sweeps the whole lattice: the burn law, the oxygen law, the
pneumatic air law, a dozen derived-field checks. The person's own cells are a
few thousand voxels of 1.6 million; the rest of the world is at rest and
contributes nothing. This mixin answers each of those questions from the cells
that can matter, and gives the SAME bits as the sweep.

THE GATE. `lazy_exact` is False on a plain World: every method here is then
`super()`, and an old scene takes the old path bit for bit. OutsideMixin (cold
and body-heat worlds) turns it on. Flipping it for every world is a declared
step of its own (the default-on flips, wave 15 batch 3).

WHAT IT DOES, each one an exact answer:
  * the matter memo (`fields._matter_moved`): once the kept copy of the matter
    has been compared, the answer stays "no" until a law that can write matter
    has run. The laws are wrapped here (`__init_subclass__`); the ones that
    cannot write matter are listed in MATTER_PURE, every other `_law_*` is
    assumed to write.
  * the summary of the heat (`_hot`): the box round the heat and the skin, the
    temperatures in it, and the three yes-or-no answers the quiet laws need, made
    once and kept until a law that can write E or matter has run.
  * laws left out when a proof says they have nothing to do (PROOFS): crack, boil,
    melt and the wet skin are not run, burn runs its quiet exit, `_law_o2` returns
    early. A law is left out ONLY when the memo is verified (`_lz_verified`), so
    that every ask it would have made is a no-op: `_matter_gen`, `_cap` and `_por`
    are state a golden check compares, and a skipped law must not move an ask.
  * `_warm_cells`, `_cells`, `_law_air`: the coarse push of warm gas worked
    out over the blocks the heat is in; the coarse mean of the porosity kept
    until matter moves; no smoke to carry means no smoke carried.
  * `_burn_cells`, `burning()`, `_law_o2`: the quiet tests read over the box
    round the heat, not over three whole-lattice arrays.

THE AUDIT. With MARK1_AUDIT_LAZY=1 every one of these answers is also made the
long way, by the unchanged code, and a difference raises
`lazyaudit.LazyMismatch` (lazyaudit.py). The golden check, the fuzzer and the
suite are run once with it on.

A WORLD WITH A CLIMATE (perf-seams slice 5) is lazy too. Its cells outside the
box of the unsettled are at THEIR rest, not at 20 C, and `T()` says so
(`OutsideMixin._T_in`). The summary of the heat is made over the same box and
fills the rest of the box's cells with the rest, as `T()` does, so the answers
are the full code's; and a proof that "the cells outside are under every
threshold" is made from the one thing that is true of them: they are at a
rest no warmer than `_rest_max_k()` (the warmest of the outdoor and the enclosed
rest), and every threshold read (the lowest catch, the boil, the lowest melt, 45 C)
is an upper bound, so a rest a degree under the lowest of them proves them all
(`_lz_rest_inert`). A climate that warm keeps the full code, as does a world
with a gas flow (its own law) and a world with mixes (no matter memo).
"""
import functools
import types
import weakref

import numpy as np

from . import heat as H
from . import lazyaudit as audit
from . import lazymemo as memo
from . import bricks as _BR
from .fields import _BURN_FLOOR
from .kernels import _any_in
from .window import box_volume
from .air import _NO_MASK
from .kernels import HAVE_NUMBA, _cells_sum
from .materials import (AIR, AMBIENT, BOIL, boil_shift, FLUID, FREEZE, MELT, OIL, O2_PER_L, SOLID, TSHOCK, _IGN_ARR)

# The lowest temperature at which anything catches (a solid's skin or an oil). A cell at
# ambient is under it: the reason a quiet cell can be left unread by `_burn_asleep`.
_CATCH_MIN = min(float(np.min(_IGN_ARR)), float(FLUID[OIL][3]))
# The "nothing is that hot" shortcuts below compare the hottest cell with a threshold in float64; the per-cell tests
# compare in the temperature's dtype (float32), where a threshold rounds. The two agree when every threshold is
# exact in float32 (they are: whole degrees); with any other table the shortcuts are off and the tests run.
_EXACT32 = all(float(np.float32(v)) == float(v) for v in
               [*np.unique(_IGN_ARR[np.isfinite(_IGN_ARR)]), FLUID[OIL][3], BOIL, 45.0,
                *[sp[3] for sp in SOLID.values() if sp[3] is not None]])
# A cell at ambient (20 C) neither melts nor boils: it is under the lowest melting point and
# under the boiling point. (False for some other table, and the proofs then never fire.)
_AMBIENT_INERT = AMBIENT < min(mt for mt, _f, _l in MELT.values()) and AMBIENT < BOIL
# The lowest of every temperature a quiet proof reads (catch, melt, boil, the warm air of the oxygen
# law, 45 C): a cell at a REST under it by `_REST_MARGIN_K` is under all of them.
_REST_CEIL = min(_CATCH_MIN, _BURN_FLOOR, min(mt for mt, _f, _l in MELT.values()), BOIL, 45.0)
_REST_MARGIN_K = 1.0

# THE LAWS THAT CANNOT WRITE MATTER (mat, smass, fl, fvol, scomp, fcomp). Every other
# `_law_*` is treated as a writer: the memo is off while it runs and ends when it does.
# Conduction and buoyancy move heat; the oxygen law moves oxygen; the pneumatic law
# moves pressure and smoke; the senses read. The audit mode is what checks this list.
# (Not the senses: `_law_perceive` looks round a person by taking the person's own cells
# off the lattice for a moment and putting them back, and the first golden check of this
# lane caught it: four cases moved `_matter_gen`.)
MATTER_PURE = frozenset((
    "_law_conduct", "_law_rise", "_law_outdoors", "_law_o2", "_law_air",
    "_law_radiate", "_law_outdoor", "_law_ground", "_law_climate"))
# THE LAWS THAT DO NOT WRITE E (heat). The rest end the summary of the heat (`_hot`).
# E45 (c): the oxygen law moves oxygen and smoke and nothing else (it reads T, writes `o2` and `smoke`, touches the "gas"
# bricks), so it ends no summary of the heat: the box, the temperatures and the three answers hold E, the skin and the
# matter, none of which it writes. It was in no list, so the summary was thrown away after every oxygen pass and made
# again for the pneumatic law's `_warm_cells_win` (one of about four makes a tick). Audit mode checks the kept summary
# against a fresh one on every ask (`_hot`), so a law that writes E under this name is caught.
E_PURE = frozenset(("_law_o2",))
# w21 speed1 (c): THE ENGINE LAWS THAT WRITE E AND DO NOT REPORT IT TO THE BRICKS (found by the audit: golden case `flee`,
# MARK1_AUDIT_LAZY=1, `_hot_epoch` mismatch). The body-second law of a world with body heat (`BodyWorld._law_life` ->
# `bh_second`) moves a few tenths of a joule between the air cells round a body (63 cells, +-0.3 J) with no `touch`, so the
# bricks' E epoch does not move and a summary kept under the epochs would be one second stale. Such a law is treated as
# a test's own law is (`_wrap`): nothing kept under the epochs lives through it. (The owner of bodyheat.py should have
# the write report; the entry goes when it does. The occupancy box `refresh_occ_E` keeps is as old as the same write.)
UNREPORTED_E = frozenset(("_law_life",))
# A LAW THAT CAN PROVE IT HAS NOTHING TO DO: the method that says so (before it runs), and
# whether the law is then not called at all (SKIP) or called as it is (the proof keeps the memo).
PROOFS = {"_law_crack": "_lz_quiet_crack", "_law_boil": "_lz_quiet_boil",
          "_law_melt": "_lz_quiet_melt", "_law_burn": "_lz_quiet_burn",
          "_law_skin_water": "_lz_quiet_skin"}
SKIP = frozenset(("_law_crack", "_law_boil", "_law_melt", "_law_skin_water"))

_DUMMY_SMOKE = np.zeros((1, 1, 1), np.float32)      # see `_law_air`

_CHAINS = {}


def _plain_chain(cls, name):
    """Is `name` of this class the law of HeatMixin or SupportMixin and nothing else,
    apart from the memo-clearing wrappers of OutsideMixin? A proof of "this law has
    nothing to do" is the proof about THAT law, so a mixin that gives the world another
    `_law_boil` has none."""
    key = (cls, name)
    hit = _CHAINS.get(key)
    if hit is None:
        from .heat import HeatMixin
        from .support import SupportMixin
        from .wetmix import WetMixin
        from .outside_world import OutsideMixin
        owners = []
        for c in cls.__mro__:
            if c is LazyLawsMixin or c is OutsideMixin:
                continue                                     # (the memo wrappers and the gate)
            for d in (c.__dict__.get(name), c.__dict__.get("_lz_own", {}).get(name)):
                if (d is not None and not getattr(d, "_lz_wrapper", False)
                        and not d.__qualname__.startswith("_clears_memo")):
                    owners.append(c)
        hit = _CHAINS[key] = bool(owners) and all(o in (HeatMixin, SupportMixin, WetMixin) for o in owners)
    return hit


def _wrap(name, f):
    """`f`, with the memo told when it runs. A law that can write matter switches the
    matter memo off while it runs and arms it again when it ends; a law that writes E (or
    matter) ends the summary of the heat. A law with a PROOF that it has nothing to do this
    tick is, this tick, neither (and, for SKIP, is not run)."""
    writes = name not in MATTER_PURE
    heats = name not in E_PURE
    proof = PROOFS.get(name)
    # w21 speed1 (c): a law of the engine reports every write of E and matter to the bricks (`_BR.touch*`, the same
    # reports `refresh_occ_E` already trusts), so the summary kept under the epochs (`_hot`) stays good across it when
    # nothing was reported. A law defined anywhere else (a test's own `_law_x` writing `w.E` by hand) is not trusted
    # to report: the kept summary is forgotten when it ends.
    trusted = str(getattr(f, "__module__", "")).startswith(__package__ or "voxel") and name not in UNREPORTED_E

    @functools.wraps(f)
    def law(self, *a, **k):
        st = memo.get(self)
        if st is None or not st.live:
            return f(self, *a, **k)
        if not trusted:                       # (its own writes are not reported: nothing kept under the epochs lives through it)
            _HOTK.pop(self, None)
            _UNTRUSTED[self] = _UNTRUSTED.get(self, 0) + 1
            try:
                return _run(self, st, f, a, k)
            finally:
                _UNTRUSTED[self] -= 1
                _HOTK.pop(self, None)
        return _run(self, st, f, a, k)

    def _run(self, st, f, a, k):
        quiet = False
        if proof is not None and st.wdepth == 0 and self._lz_on() and _plain_chain(type(self), name):
            quiet = getattr(self, proof)()
            if quiet and name in SKIP:
                return None
        w = writes and not quiet
        if w:
            st.wdepth += 1
            st.mm = 0
        try:
            return f(self, *a, **k)
        finally:
            if w:
                st.wdepth -= 1
                if st.wdepth == 0 and st.live:
                    st.mm = 1
            if (w or (heats and not quiet)) and st.live:
                if st.skipbump:
                    st.skipbump = False
                else:
                    st.hot = None
    law._lz_wrapper = True
    return law


_UNTRUSTED = weakref.WeakKeyDictionary()  # world -> how many laws that do not report their writes are open
_HOTK = weakref.WeakKeyDictionary()      # world -> (the epochs the summary was made at, the summary), beside the world like the memo


class _Hot:
    """What the cells that are not at rest say, for the laws that look at them (kept
    until a law that can change them has run; `LazyLawsMixin._hot`)."""
    __slots__ = ("ebox", "box", "T", "burn_asleep", "skin_quiet", "hot45", "tmax")

    def sig(self):
        return (self.ebox, self.box, self.burn_asleep, self.skin_quiet, self.hot45,
                None if self.T is None else self.T)


class LazyLawsMixin:
    lazy_exact = True           # the gate: ON for every world (batch 3c, W15-Q8); False is the old path

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        # every `_law_*` this class resolves is wrapped on the class itself, so a law
        # defined in a mixin, in a subclass or in a test is told to the memo
        # from the OUTSIDE (a nested law is counted by `wdepth`)
        for name in dir(cls):
            if not name.startswith("_law_"):
                continue
            f = getattr(cls, name, None)
            if (isinstance(f, types.FunctionType) and not (name in MATTER_PURE and name in E_PURE)
                    and not getattr(f, "_lz_wrapper", False)):
                if cls.__dict__.get(name) is f:              # its own: kept, for `_plain_chain`
                    cls._lz_own = dict(cls.__dict__.get("_lz_own", {}), **{name: f})
                setattr(cls, name, _wrap(name, f))

    # ------------------------------------------------------------ the tick
    def _tick_start(self):
        super()._tick_start()
        st = memo.state(self)
        st.live, st.mm, st.wdepth, st.hot, st.skipbump = False, 0, 0, None, False

    def _after_raster(self):
        """The particles have landed on the lattice: from here the matter is
        written only by the laws that follow, and the memo may start."""
        super()._after_raster()
        if self.lazy_exact and self._windows_on():
            st = memo.state(self)
            st.live, st.mm, st.wdepth, st.hot, st.skipbump = True, 1, 0, None, False

    def _tick_end(self):
        st = memo.get(self)
        if st is not None:
            st.live, st.mm, st.wdepth, st.hot, st.skipbump = False, 0, 0, None, False
        super()._tick_end()

    # ------------------------------------------------------------ helpers
    def _lz_on(self):
        """Is the windowed answer allowed here? A lazy world, laws worked from
        windows, and a rest (the climate's, if it has one) under every threshold the proofs read."""
        return self.lazy_exact and self._windows_on() and self._lz_rest_inert()

    def _lz_rest_inert(self):
        """Are the cells outside the box of the unsettled too cool to catch, melt, boil or warm the
        air? With no climate they are at 20 C. With one they are at the rest of their class
        (`_rest_max_k`, K above 20 C), and the thresholds are all upper bounds."""
        if getattr(self, "climate", None) is None:
            return True
        return AMBIENT + self._rest_max_k() + _REST_MARGIN_K < _REST_CEIL

    def _lz_verified(self):
        """May a law be left out because a proof says it has nothing to do? Only when every
        ask that law would have made is a no-op: the matter has been compared since the last
        law that could change it (`mm == 2`) and the heat capacity is built, so the
        asks (the laws left out ask for the heat capacity and nothing else: never for the
        porosity) would neither find moved matter nor build a field. Anything else runs the law,
        asking where it always asked. (`_matter_gen` and the kept fields are state a golden
        check compares: a law that is skipped must not move an ask.)"""
        st = memo.get(self)
        return (st is not None and st.live and st.mm == 2 and not self.mixes_live
                and self._cap is not None)

    def _lz_hot_box(self):
        """The box round the cells with E != 0 (`_unsettled(0)`), or None."""
        return self._hot().ebox

    # ------------------------------------------------------------ the summary of the heat
    def _hot(self):
        """What the cells that are not at rest say, for the laws that look at them:
        their box, their temperatures, and the three yes-or-no answers the quiet laws
        need. Made once and kept (in a tick, in a lazy world) until a law that can
        write E or matter has ended."""
        st = memo.state(self)
        h = st.hot if st.wdepth == 0 else None           # (inside a law that can write: made afresh, never kept)
        if h is not None:
            if audit.enabled():
                audit.check("hot", True, lambda: self._same_hot(h, self._hot_make()))
            return h
        # w21 speed1 (c): KEPT UNDER THE EPOCHS. What the summary reads (E, the skin, the matter, the heat capacity
        # that follows the matter) is written only by laws that report their writes to the bricks, so a summary made
        # at the epochs now is the summary now, inside a writer law too (the person's cells lifted by `_lift` are
        # reported when they leave and again when they are put back, so an ask in between has its own key). Made
        # again, and the audit compares the two, whenever any epoch has moved, a different array stands in a
        # field, or the tick is another.
        key = self._hot_key(st)
        if key is not None:
            kept = _HOTK.get(self)
            if kept is not None and kept[0] == key:
                h = kept[1]
                if audit.enabled():
                    audit.check("hot_epoch", True, lambda: self._same_hot(h, self._hot_make()))
                if st.live and st.wdepth == 0:
                    st.hot = h
                return h
        h = self._hot_make()
        if st.live and st.wdepth == 0:
            st.hot = h
        if key is not None and self._hot_key(st) == key:        # (the make itself reported nothing)
            _HOTK[self] = (key, h)
        return h

    def _hot_key(self, st):
        """The epochs `_hot` can be kept under, or None where it is not kept: no tick open past the particles, a climate
        (its rest moves with the clock), or no bricks yet."""
        if not st.live or getattr(self, "climate", None) is not None or _UNTRUSTED.get(self):
            return None
        b = _BR.state(self)
        skin = getattr(self, "skin", None)
        return (int(self.tick), id(b), b.epoch["E"], b.epoch["matter"], b.body_gen,
                _BR._Who(self.E), _BR._Who(self.mat), _BR._Who(self.smass), _BR._Who(self.fl), _BR._Who(self.fvol),
                None if skin is None else _BR._Who(skin))

    @staticmethod
    def _same_hot(a, b):
        s, t = a.sig(), b.sig()
        return (s[:5] == t[:5] and ((s[5] is None) == (t[5] is None))
                and (s[5] is None or s[5].tobytes() == t[5].tobytes()))

    def _hot_make(self):
        """The summary, worked out over the box round the heat and round the skin: a
        cell outside it has E == 0 and no skin, so it is at ambient exactly (20 C), which is
        under every threshold the quiet laws ask about."""
        cap = self.heat_capacity()                       # (what `T()` asks first: it notices moved matter)
        skin = getattr(self, "skin", None)               # (not made here: `_skin_field` makes it where the burn law does)
        if skin is not None and skin.shape != self.shape:
            skin = None
        h = _Hot()
        h.ebox = self._unsettled(0)[0]
        there = self._nz_window(skin, 0) if skin is not None else None
        box = h.ebox
        if there is not None:
            box = there if box is None else tuple(
                slice(min(a.start, c.start), max(a.stop, c.stop)) for a, c in zip(box, there))
        h.box = box
        h.T = None
        h.burn_asleep, h.skin_quiet, h.hot45 = True, True, False
        h.tmax = None            # the hottest T of the box when the box holds no skin at all (else None): E45 (d)
        if box is not None:
            T = self._T_of(self.E[box], cap[box])        # the same rounding as World.T() (EA6: E is float64)
            if (getattr(self, "climate", None) is not None
                    and not (h.ebox is not None and box_volume(h.ebox) * 2 > self.E.size)):
                # `T()` of a climate world: the E of a cell inside the box of the unsettled, its REST
                # elsewhere (a cell inside the tolerance is at rest, whatever its E says). (Where that box
                # is most of the world `T()` is E / capacity everywhere, which is what T is here.)
                inside = h.ebox
                if inside is None:
                    T = (AMBIENT + self._rest_box(box)).astype(T.dtype)
                else:
                    rel = tuple(slice(i.start - b.start, i.stop - b.start) for i, b in zip(inside, box))
                    t2 = (AMBIENT + self._rest_box(box)).astype(T.dtype)
                    t2[rel] = T[rel]
                    T = t2
            h.T = T
            sk = skin[box] if skin is not None else 0.0     # (no skin field yet: no skin)
            # E45 (c): with no skin in the box (a room that is only warm: the skin is the film of a burning or a boiling
            # thing) `T + |sk|` and `T + sk` are `T` itself (x + 0.0 == x for every float, a NaN stays a NaN), so
            # the three passes that made them, and their maxima, are one maximum of `T`. A skin anywhere in the box:
            # the passes as they were.
            noskin = skin is None or not sk.any()
            hi = T if noskin else T + np.abs(sk)
            mat = self.mat[box]
            # A cell that catches is at or above the lowest catching point (`_CATCH_MIN`), so when the
            # hottest cell is under it nothing catches, and the per-cell tests are not needed; the same
            # for the boil and 45 C questions below. (A NaN makes the comparison False: the full tests run.)
            tmax = float(T.max()) if noskin else None
            h.tmax = tmax
            if _EXACT32 and float(hi.max() if tmax is None else tmax) < _CATCH_MIN:
                h.burn_asleep = True
            else:
                warm = (hi >= _IGN_ARR[mat]) & (self.smass[box] > 0)
                oil = (self.fl[box] == OIL) & (self.fvol[box] > 0) & (hi >= FLUID[OIL][3])
                h.burn_asleep = not (warm.any() or oil.any())
            tsk = T if noskin else T + sk
            h.skin_quiet = True if _EXACT32 and float(tsk.max() if tmax is None else tmax) <= BOIL else not (tsk > BOIL).any()
            h.hot45 = False if _EXACT32 and float(T.max() if tmax is None else tmax) <= 45.0 else bool(((T > 45.0) & (mat == AIR)).any())
        return h

    # ------------------------------------------------------------ proofs of "nothing to do"
    def _lz_quiet_crack(self):
        """`_law_crack` starts with `np.isin(mat, TSHOCK).any()`: no brittle material
        anywhere, nothing to do. (The law's own test, asked here instead of there.)"""
        return self._lz_verified() and not np.isin(self.mat, list(TSHOCK)).any()

    def _lz_quiet_boil(self):
        """`_law_boil` can only act on a water cell hotter than the boiling point
        (the pressure only raises it): no cell is, so it acts on nothing. Not with mixes
        (a mixed liquid boils at its own point) and not where another law of this name
        stands in front (`_plain_chain`)."""
        if not self._lz_verified() or not _AMBIENT_INERT:
            return False
        h = self._hot()
        quiet = h.T is None or not (h.T > BOIL).any()
        return audit.proves("quiet_boil", quiet, self._boil_idle_full)

    def _boil_idle_full(self):
        """The long way: would `_law_boil` change a cell? (Its own tests.)"""
        from .materials import WATER
        wet = (self.fl == WATER) & (self.fvol > 0)
        if not wet.any():
            return True
        T = self.T()
        boil_at = BOIL + (boil_shift(self._upcell(self.pcell), self.gas_flow) if self.pcell is not None else 0.0)
        return not ((self.fl == WATER) & (self.fvol > 0) & (T > boil_at)).any()

    def _lz_quiet_melt(self):
        """`_law_melt` acts on a meltable solid above its melting point, or on a molten
        pool (a freezable fluid) below its setting point. Cells at ambient are under every
        melting point, so the first is read over the box round the heat; the second is
        the law's own question, asked of the fluid ids (`fl`): none anywhere. Not with mixes."""
        if not self._lz_verified() or not _AMBIENT_INERT:
            return False
        h = self._hot()
        T = h.T
        quiet = (not _any_in(np.ascontiguousarray(self.fl).reshape(-1), H._FREEZABLE_ARR)
                 and (T is None or not any((T > mt).any() for mt, _f, _l in MELT.values())))
        return audit.proves("quiet_melt", quiet, self._melt_idle_full)

    def _melt_idle_full(self):
        """The long way: would `_law_melt` change a cell? (Its own conditions, over the lattice.)"""
        from .materials import NOFLUID
        T = self.T()
        for m, (mt, fl_id, lat) in MELT.items():
            if (((self.mat == m) & (self.smass > 0) & (T > mt)
                 & ((self.fl == NOFLUID) | (self.fl == fl_id)))).any():
                return False
        for fl_id, (mt, m, lat) in FREEZE.items():
            if ((self.fl == fl_id) & (self.fvol > 0) & (T < mt - 2.0)
                    & ((self.mat == AIR) | (self.mat == m))).any():
                return False
        return True

    def _lz_quiet_burn(self):
        """`_law_burn` writes no matter when no skin is past the boil (`_law_skin_water`)
        and nothing can catch (`_burn_cells`)."""
        if _CATCH_MIN <= AMBIENT or not self._lz_verified():
            return False
        h = self._hot()
        return h.skin_quiet and h.burn_asleep

    # ------------------------------------------------------------ where it burns
    def _lz_burning(self):
        """`burning()` read from the summary of the heat: the box round the heat and the
        skin, and the temperatures in it, which the quiet laws have just made (the cells
        outside it burn nothing, as the law's own comment says). None where the old code
        must run: a world with no skin field yet, a box that is most of the world, and, in a climate
        world, a skin outside the box of the unsettled (the full code reads a cell there at 20 C)."""
        s = getattr(self, "skin", None)
        if (not self._lz_on() or s is None or s.shape != self.shape or _BURN_FLOOR <= AMBIENT):
            return None
        h = self._hot()
        climate = getattr(self, "climate", None) is not None
        # E45 (d): a world with no climate answers from the summary at any box size. Outside the box E == 0, so T is
        # AMBIENT there exactly and it is under every threshold (`_BURN_FLOOR > AMBIENT`); inside it `h.T` is the T()
        # of the cells. Only a climate world, where T() is E / capacity everywhere once the box is most of the world,
        # still takes the full code (its rest is not 20 C). A room warmed 20-37 C has a box that is most of the world
        # and nothing that burns: `_burning_scan` read six masks over it 1.8 times a tick for nothing.
        if climate and h.ebox is not None and box_volume(h.ebox) * 2 > self.E.size:
            return None
        if climate and h.box != h.ebox:
            return None
        out = np.zeros(self.shape, bool)
        box = h.box
        if box is not None and _EXACT32 and h.tmax is not None and h.tmax < _BURN_FLOOR:
            # no skin in the box (`T + s` is `T`) and its hottest cell is under every burning threshold: nothing
            # burns, and the temperature plus the skin was not worth a pass over a box that is most of the room
            return audit.check("burning", out, self._burning_scan)
        if box is not None:
            T = h.T + s[box]
            # (every threshold below is at or above `_BURN_FLOOR` and the oil's: a box whose hottest cell is
            # under both has nothing that burns, and `out` stays all False, which is what the tests would give)
            if not (_EXACT32 and float(T.max()) < _BURN_FLOOR):
                fl, mat, sm = self.fl[box], self.mat[box], self.smass[box]
                here = (fl == OIL) & (self.fvol[box] > 0) & (T >= FLUID[OIL][3])
                for m, spec in SOLID.items():
                    if spec[3] is not None:
                        here |= (mat == m) & (sm > 0) & (T >= spec[3])
                out[box] = here
        return audit.check("burning", out, self._burning_scan)

    # ------------------------------------------------------------ burning
    def _lz_quiet_skin(self):
        """`_law_skin_water` holds a wet skin at the boil: with no skin past the boil there
        is nothing to hold (the law's own test, `Ts > BOIL`, asked over the box round the
        heat and the skin; an unwet cell is stricter still)."""
        if not self._lz_verified() or not _AMBIENT_INERT:
            return False
        quiet = self._hot().skin_quiet
        return audit.proves("skin_water", quiet, self._skin_water_idle_full)

    def _skin_water_idle_full(self):
        """The long way: would `_law_skin_water` change a cell?"""
        from .materials import WATER
        wet = (self.fl == WATER) & (self.fvol > 0) & (self.mat != AIR) & (self.smass > 0)
        if not wet.any():
            return True
        geo = self._surface_geometry()
        skin = self._skin_field()
        at = np.nonzero(wet & geo.has & (skin > 0))
        if not len(at[0]):
            return True
        Ts = AMBIENT + self.E[at] / geo.C[at] + skin[at]
        return not (Ts > BOIL).any()

    def _burn_cells(self):
        if self._lz_on() and _CATCH_MIN > AMBIENT and self._hot().burn_asleep:
            self._skin_field()                           # (the law makes it on its first line)
            audit.check("burn_asleep", True, self._burn_asleep_full)
            # the quiet exit of the law, line for line
            self._hrr = (self.tick, 0.0)
            H._FIRES[self] = (self.tick, None)
            self._blasts = []
            return
        return super()._burn_cells()

    def _burn_asleep_full(self):
        """The test `_burn_cells` starts with, over the whole lattice."""
        T0 = self.T()
        hi = T0 + np.abs(self._skin_field())
        warm = (hi >= _IGN_ARR[self.mat]) & (self.smass > 0)
        return not (warm.any()
                    or ((self.fl == OIL) & (self.fvol > 0) & (hi >= FLUID[OIL][3])).any())

    # ------------------------------------------------------------ oxygen
    def _law_o2(self):
        if self._lz_on() and self.skip_quiet:
            self.heat_capacity()                         # T() asks it,
            self.porosity()                              # and the law asks this before its gate
            if self._o2_asleep_win():
                return                                   # (it changed nothing)
        return super()._law_o2()

    def _o2_asleep_win(self):
        """`_o2_asleep(T)` with T read over the box round the heat only: a cell
        outside it is at ambient exactly, and 20 C is not above 45."""
        fresh = np.float32(O2_PER_L * self.vox_l)
        o2 = self.o2
        if o2.min() != fresh or o2.max() != fresh:
            asleep = False
        elif self.smoke.any():
            asleep = False
        else:
            asleep = not self._hot().hot45
        return audit.check("o2_asleep", asleep, lambda: self._o2_asleep(self.T()))

    # ------------------------------------------------------------ the pneumatic law
    def _warm_cells(self):
        got = self._warm_cells_win()
        return super()._warm_cells() if got is None else got

    def _warm_cells_win(self):
        """The coarse warmth over the box round the heat, or None where the full law must run. (A climate
        world's own `_warm_cells`, which stands in front of this class in the MRO, asks it too.)"""
        if not self._lz_on() or not self._cells_fast(self.E):
            return None
        cs = self._CS
        cap = self.heat_capacity()
        cshape = tuple((s + cs - 1) // cs for s in self.shape)
        out = np.zeros(cshape, np.float32)
        box = self._hot().ebox
        if box is not None and getattr(self, "climate", None) is not None and box_volume(box) * 2 > self.E.size:
            return None                                  # (`T()` is E / capacity all over: the full law)
        if box is not None:
            lo = [(b.start // cs) * cs for b in box]
            sub = tuple(slice(l, min(-(-b.stop // cs) * cs, n))
                        for l, b, n in zip(lo, box, self.shape))
            if getattr(self, "climate", None) is None:
                T = self._T_of(self.E[sub], cap[sub])          # as World.T() (EA6: E is float64)
                gas = self.mat[sub] == AIR
                warm = np.where(gas, np.clip(T - AMBIENT, 0.0, 500.0), 0.0).astype(np.float32)
            else:
                # a climate world: warmth is read against the cell's own rest, and a cell outside the box of
                # the unsettled is AT it (0.0 exactly), so only the box is worked out and the rest of `sub` is 0
                T = self._T_of(self.E[box], cap[box])
                gas = self.mat[box] == AIR
                wb = np.where(gas, np.clip(T - (AMBIENT + self._rest_box(box)), 0.0, 500.0), 0.0).astype(np.float32)
                warm = np.zeros(tuple(s_.stop - s_.start for s_ in sub), np.float32)
                warm[tuple(slice(b.start - s_.start, b.stop - s_.start) for b, s_ in zip(box, sub))] = wb
            c = _cells_sum(warm, _NO_MASK, False, False, cs, True)
            out[tuple(slice(l // cs, l // cs + n) for l, n in zip(lo, c.shape))] = c
        return audit.check("warm_cells", out, lambda: self._warm_cells_full())

    def _warm_cells_full(self):
        """The definition (`AirMixin._warm_cells`, or `OutsideMixin._warm_cells` in a climate world), over
        the whole lattice."""
        gas = self.mat == AIR
        if getattr(self, "climate", None) is not None:
            return self._cells(np.where(gas, np.clip(self.T() - (AMBIENT + self._rest_cell()), 0.0, 500.0),
                                        0.0).astype(np.float32))
        return self._cells(np.where(gas, np.clip(self.T() - AMBIENT, 0.0, 500.0), 0.0).astype(np.float32))

    def _cells(self, arr, how="mean"):
        if self.lazy_exact:
            if how == "mean" and arr is self._por and arr is not None:
                # the porosity array is handed out as one object until matter moves, and
                # read only; its coarse mean changes only with it
                st = memo.state(self)
                hit = st.cpor
                if hit is not None and hit[0] is arr:
                    return audit.check("cells_por", hit[1], lambda: super(LazyLawsMixin, self)._cells(arr, how))
                out = super()._cells(arr, how)
                st.cpor = (arr, out)
                return out
            if how == "sum" and arr is self.p_add and not arr.view(np.uint8).any():
                # nothing was injected: the block sums are +0.0 and so is this
                zero = np.zeros(tuple((s + self._CS - 1) // self._CS for s in arr.shape), arr.dtype)
                return audit.check("cells_padd", zero, lambda: super(LazyLawsMixin, self)._cells(arr, how))
        return super()._cells(arr, how)

    def _law_air(self):
        """The pneumatic law, with no smoke to carry left uncarried. The wind
        carries SMOKE only, and carrying a field that is zero in every bit
        changes no bit of it, but the fused kernel sweeps the whole lattice three
        times to learn that (about 14 ms at 1.6 M). So when the smoke array is all
        zero the law is handed a one-cell stand-in for it: the kernel then
        has no face to work on, and the real array is put back. (The clean form is
        a test in air.py; see the S4-3b report, needs_other_files.)"""
        sm = self.smoke
        if (self._lz_on() and not self.gas_flow and self.fused and HAVE_NUMBA
                and sm is not None and sm.dtype == np.float32 and self.pcell is not None
                and self.vcell[0].dtype == np.float32 and self.porosity().dtype == np.float32
                and not sm.view(np.uint8).any()):
            if audit.enabled():
                return self._law_air_audited(sm)
            self.smoke = _DUMMY_SMOKE
            try:
                return super()._law_air()
            finally:
                self.smoke = sm
        return super()._law_air()

    def _law_air_audited(self, sm):
        """Audit: the lazy law and the full one from the same start; every
        array the law writes must come out the same."""
        names = ("pcell", "vcell", "p_add")

        def keep():
            return (None if self.pcell is None else self.pcell.copy(),
                    None if self.vcell is None else [v.copy() for v in self.vcell],
                    self.p_add.copy())

        def put(s):
            self.pcell = None if s[0] is None else s[0].copy()
            self.vcell = None if s[1] is None else [v.copy() for v in s[1]]
            self.p_add[...] = s[2]

        start = keep()
        self.smoke = _DUMMY_SMOKE
        try:
            super()._law_air()
        finally:
            self.smoke = sm
        lazy = keep()
        put(start)
        super()._law_air()
        full = keep()
        audit.check("law_air", (lazy[0], lazy[1], lazy[2], sm), lambda: (full[0], full[1], full[2], sm))
        return None
