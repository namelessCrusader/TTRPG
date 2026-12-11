"""THE LAZY LAWS (wave 15, S4-3): exact speedups for a world with a warm body in it,
and the audit mode that checks each one against the full answer.

Small worlds only (a few hundred thousand voxels would be slow here): the cost
is measured by tools in the lane's report, the EXACTNESS is what is tested.
"""
import numpy as np
import pytest

from src.voxel import lazyaudit, scenes
from src.voxel import outside as O
from src.voxel.bodyworld import BodyWorld
from src.voxel.coldworld import ColdWorld
from src.voxel import bricks as _BR
from src.voxel.lazykernels import all_settled, any_nz, nz_box, same4
from src.voxel.materials import IRON
from src.voxel.sim import AIR, STONE, WOOD, World


def _room(lazy=True, cls=BodyWorld, shape=(44, 36, 24), people=1, fire=False):
    nx, ny, nz = shape
    w = cls(nx, ny, nz, voxel_cm=5)
    w.lazy_exact = lazy
    w.fill(0, nx, 0, ny, 0, 1, STONE)
    w.fill(4, nx - 4, 4, ny - 4, 0, nz - 4, STONE)
    w.mat[5:nx - 5, 5:ny - 5, 1:nz - 5] = AIR
    w.smass[5:nx - 5, 5:ny - 5, 1:nz - 5] = 0.0
    for i in range(people):
        scenes._person(w, 10 + 8 * i, 10)
    if fire:
        w.fill(24, 28, 20, 24, 1, 4, WOOD)
        w.E[24:28, 20:24, 1:4] = (600.0 - 20.0) * w.heat_capacity()[24:28, 20:24, 1:4]
        _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    w.policy = scenes._Wants()
    return w


def _state(w):
    out = {k: getattr(w, k).copy() for k in ("E", "mat", "smass", "fl", "fvol", "o2", "smoke", "p_add")}
    out["pcell"] = None if w.pcell is None else w.pcell.copy()
    out["vcell"] = None if w.vcell is None else [v.copy() for v in w.vcell]
    return out


def _differs(a, b):
    for k in a:
        x, y = a[k], b[k]
        if isinstance(x, list):
            if not all(p.tobytes() == q.tobytes() for p, q in zip(x, y)):
                return k
        elif x is None or y is None:
            if x is not y:
                return k
        elif x.tobytes() != y.tobytes():
            return k
    return None


def _step(w):
    w.step()
    for p in w.persons:
        p["events"].clear()


# ------------------------------------------------------------------ the kernels
@pytest.mark.parametrize("dtype", (np.float32, np.float64))
def test_nz_box_is_the_window_of_not_equal_zero(dtype):
    rng = np.random.default_rng(3)
    w = BodyWorld(20, 16, 12, voxel_cm=5)
    for trial in range(60):
        a = np.zeros((20, 16, 12), dtype)
        for _ in range(rng.integers(0, 5)):
            a[tuple(rng.integers(0, s) for s in a.shape)] = rng.choice([1.5, -2.0, np.nan, np.inf])
        a[rng.integers(0, 20), rng.integers(0, 16), rng.integers(0, 12)] = -0.0   # not a non-zero
        for pad in (0, 1, 3):
            assert w._nz_window(a, pad) == w._window(a != 0, pad)


def test_all_settled_agrees_with_the_box_kernel():
    rng = np.random.default_rng(5)
    for trial in range(30):
        shp = (9, 7, 6)
        C = rng.uniform(1.0, 500.0, shp).astype(np.float32)
        cls = rng.integers(0, 4, shp).astype(np.uint8)
        rest, eout = np.float32(rng.choice([0.0, -25.0, 10.0])), np.float32(rng.choice([0.0, -30.0]))
        tgt = np.where((cls & 1) != 0, eout, rest).astype(np.float32)
        E = (tgt * C).astype(np.float32)
        if trial % 2:                                          # one cell off its rest, by more or less than 5 mK
            idx = tuple(rng.integers(0, s) for s in shp)
            E[idx] += np.float32(rng.choice([0.001, 0.02]) * C[idx])
        lo, hi, nun = O._box_nb(E, C, cls, rest, eout, np.float32(O.SETTLE_K), np.zeros((1, 1, 1), bool), False)
        assert bool(all_settled(E, C, cls, rest, eout, np.float32(O.SETTLE_K))) == (nun == 0)


@pytest.mark.parametrize("dtype", (np.float32, np.float64, np.uint8, bool))
def test_any_nz_is_any(dtype):
    rng = np.random.default_rng(11)
    for n in (1, 7, 4096, 4097, 20000):
        a = np.zeros(n, dtype)
        assert bool(any_nz(a)) == bool(a.any())
        a[int(rng.integers(0, n))] = 1
        assert bool(any_nz(a)) == bool(a.any())
    if dtype in (np.float32, np.float64):
        z = np.zeros(9000, dtype)
        z[8999] = np.nan
        assert bool(any_nz(z)) and bool(z.any())
        z[8999] = -0.0
        assert not any_nz(z) and not z.any()


def test_same4_is_four_array_equals():
    rng = np.random.default_rng(9)
    for trial in range(40):
        n = int(rng.integers(1, 20000))
        a = [rng.integers(0, 5, n).astype(np.uint8), rng.normal(size=n).astype(np.float32),
             rng.integers(0, 5, n).astype(np.uint8), rng.normal(size=n).astype(np.float32)]
        b = [x.copy() for x in a]
        if trial % 3 == 1:
            j = int(rng.integers(0, 4))
            b[j][int(rng.integers(0, n))] += 1
        if trial % 3 == 2:
            a[1][int(rng.integers(0, n))] = np.nan
            b[1] = a[1].copy()                                    # NaN is not equal to itself, as in numpy
        want = all(np.array_equal(x, y) for x, y in zip(a, b))
        assert bool(same4(a[0], b[0], a[1], b[1], a[2], b[2], a[3], b[3])) == want


# ------------------------------------------------------------------ bit for bit, audited
def test_a_lazy_body_world_is_the_full_world_bit_for_bit_and_every_answer_is_audited(monkeypatch):
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    lazyaudit.COUNTS.clear()
    lazy, full = _room(True, fire=True), _room(False, fire=True)
    for i in range(30):
        _step(lazy)
        _step(full)
        assert _differs(_state(lazy), _state(full)) is None, "tick %d" % i
        assert lazy._matter_gen == full._matter_gen and lazy.shed == full.shed
    # the audit really ran, on every kind of answer (a guard that never fires proves nothing)
    for name in ("unsettled", "matter_moved", "o2_asleep"):   # (warm_cells went with the pneumatic law, wave 15 F1)
        assert lazyaudit.COUNTS.get(name, 0) > 0, name


def test_burning_is_the_same_cell_for_cell_in_a_lazy_world():
    lazy, full = _room(True, fire=True), _room(False, fire=True)
    for _ in range(8):
        _step(lazy)
        _step(full)
        assert lazy.burning().tobytes() == full.burning().tobytes()
    assert lazy.burning().any()


def test_a_lazy_quiet_body_world_with_two_people_is_the_full_world(monkeypatch):
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    lazyaudit.COUNTS.clear()
    lazy, full = _room(True, people=2), _room(False, people=2)
    for i in range(40):
        _step(lazy)
        _step(full)
        assert _differs(_state(lazy), _state(full)) is None, "tick %d" % i
        # the count of times matter was found moved is state a golden check compares: no ask may move
        assert lazy._matter_gen == full._matter_gen and (lazy._cap is None) == (full._cap is None)
        assert (lazy._por is None) == (full._por is None) and hasattr(lazy, "skin") == hasattr(full, "skin")
    for name in ("o2_asleep", "burn_asleep",      # (cells_por, cells_padd, law_air, warm_cells went with the pneumatic law, wave 15 F1)
                 "quiet_boil", "quiet_melt", "skin_water", "hot", "busy", "matter_bricks", "burning"):
        assert lazyaudit.COUNTS.get(name, 0) > 0, name


def test_a_world_with_the_gate_off_takes_the_old_path(monkeypatch):
    """Since batch 3c (W15-Q8) the exact speedups are ON for every world; False is the old path."""
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    lazyaudit.COUNTS.clear()
    assert World.lazy_exact is True
    w = World(20, 16, 12, voxel_cm=5)
    w.lazy_exact = False
    w.fill(0, 20, 0, 16, 0, 1, STONE)
    w.E[10, 8, 3] = 500.0
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    for _ in range(5):
        w.step()
    assert lazyaudit.COUNTS == {}


# ------------------------------------------------------------------ the guards fire
def test_MUTATION_a_forgotten_matter_writer_is_caught_by_the_audit(monkeypatch):
    """A law that is listed as unable to write matter, and does: the memo goes
    stale and the audit raises on the next ask. (The failure the audit is for.)"""
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")

    class Liar(BodyWorld):
        def _law_o2(self):                          # `_law_o2` is on the pure list
            self.heat_capacity()                    # (a scan: the memo is now verified)
            self.smass[8, 8, 1] += 1.0              # ...and then it writes matter
            super()._law_o2()

    w = Liar(44, 36, 24, voxel_cm=5)
    w.fill(0, 44, 0, 36, 0, 1, STONE)
    w.E[20, 20, 5] = 50.0                           # something warm, so the laws run
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    w.lazy_exact = True
    with pytest.raises(lazyaudit.LazyMismatch):
        for _ in range(6):
            w.step()


def test_MUTATION_a_box_that_is_one_cell_short_is_caught(monkeypatch):
    # the box of the non-zero cells now comes from the bricks (`bricks.nz_box`, perf-seams slice 4), and
    # `fields._unsettled` reads it through its `_BR` name: a box one cell short is what the audit must find
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    from src.voxel import bricks as _B
    w = _room(True)
    real = _B.nz_box

    def short(w_, pad=0, rest=0.0):
        box = real(w_, pad, rest)
        return None if box is None else tuple(slice(s.start + 1, s.stop) for s in box)

    class _Short:                                   # the reader's view of the bricks, with the one box short
        def __getattr__(self, name):
            return short if name == "nz_box" else getattr(_B, name)

    monkeypatch.setattr("src.voxel.fields._BR", _Short())
    with pytest.raises(lazyaudit.LazyMismatch):
        for _ in range(3):
            _step(w)


def test_MUTATION_a_summary_of_the_heat_that_says_quiet_over_a_melting_bar_is_caught(monkeypatch):
    """The proofs read one summary of the heat. A summary that forgets the bar melts it
    (the law is skipped) and the audit says so."""
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    w = _room(True, people=0)
    w.fill(20, 23, 20, 23, 1, 4, IRON)
    w.E[20:23, 20:23, 1:4] = (1700.0 - 20.0) * w.heat_capacity()[20:23, 20:23, 1:4]
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    real = type(w)._hot_make

    def blind(self):
        h = real(self)
        h.T = None
        h.burn_asleep = h.skin_quiet = True
        return h

    monkeypatch.setattr(type(w), "_hot_make", blind)
    with pytest.raises(lazyaudit.LazyMismatch):
        for _ in range(4):
            _step(w)


def test_a_world_with_another_law_of_the_same_name_gets_no_proof_for_it():
    """A proof is about the law of heat.py; a mixin that stands in front of it with
    its own `_law_crack` is always called."""
    calls = []

    class W(BodyWorld):
        def _law_crack(self):
            calls.append(self.tick)
            return super()._law_crack()

    w = W(30, 24, 16, voxel_cm=5)
    w.fill(0, 30, 0, 24, 0, 1, STONE)
    w.E[10, 10, 3] = 30.0
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    for _ in range(4):
        w.step()
    assert len(calls) == 4


def test_the_audit_is_off_by_default(monkeypatch):
    monkeypatch.delenv("MARK1_AUDIT_LAZY", raising=False)
    assert not lazyaudit.enabled()
    assert lazyaudit.check("x", 1, lambda: 2) == 1          # a wrong lazy answer passes, unchecked


# ------------------------------------------------------------------ the memo itself
def test_the_matter_memo_answers_no_inside_a_tick_and_never_between_ticks(monkeypatch):
    w = _room(True)
    _step(w)
    # between ticks: every ask is a real look, so a write is seen at once
    w.heat_capacity()
    w.smass[8, 8, 1] += 1.0
    _BR.touch_all(w, "matter")                        # (a raw write says where it wrote: perf-seams slice 3)
    gen = w._matter_gen
    w.heat_capacity()
    assert w._matter_gen == gen + 1
    # inside a tick the memo stands until a matter-writing law has run
    scans = []
    real = type(w)._matter_refresh
    monkeypatch.setattr(type(w), "_matter_refresh", lambda self: scans.append(1) or real(self))
    _step(w)
    n = len(scans)
    assert 0 < n < 12          # (it was 12 scans a tick before the memo; the count is the saving)


# (test_the_porosity_mean_is_rebuilt_when_matter_moves went with the memo of `_cells(porosity)`: the pneumatic law
# that read it is deleted, wave 15 F1)


# ------------------------------------------------------------------ cold
def _cold_room(lazy, climate):
    w = ColdWorld(40, 30, 20, voxel_cm=5)
    w.lazy_exact = lazy
    w.fill(0, 40, 0, 30, 0, 1, STONE)
    w.fill(10, 30, 8, 22, 1, 10, STONE)
    w.fill(12, 28, 10, 20, 1, 10, AIR)
    w.fill(10, 30, 8, 22, 10, 12, WOOD)
    w.set_climate(climate, soak=True)
    return w


def test_cold_quiet_scan_is_the_full_scan_and_sees_an_outside_write_on_the_next_tick(monkeypatch):
    from src.voxel import climate as K
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    lazyaudit.COUNTS.clear()
    clim = K.Climate.reference(t_c=-5.0)
    lazy, full = _cold_room(True, clim), _cold_room(False, clim)
    for i in range(12):
        lazy.step()
        full.step()
        assert lazy.E.tobytes() == full.E.tobytes(), "tick %d" % i
    assert lazyaudit.COUNTS.get("cold_settled", 0) > 0
    # a write from OUTSIDE the laws, between two ticks, on one cell: seen on the very next tick
    for w in (lazy, full):
        w.E[20, 15, 5] += np.float32(1e-3) * w.heat_capacity()[20, 15, 5] * 50
        _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    box = None
    lazy._tick_start()
    try:
        box = lazy._unsettled(0)[0]
    finally:
        lazy._tick_end()
    assert box is not None and box[0].start <= 20 < box[0].stop
    lazy.step()
    full.step()
    assert lazy.E.tobytes() == full.E.tobytes()


def test_MUTATION_a_quiet_scan_that_misses_a_cell_is_caught_by_the_audit(monkeypatch):
    """The quiet answer of a climate world is read from the bricks (perf-seams slice 5): a gate that
    never sees a brick must be caught by the audit against the full scan. (Slice 5 moved the mutation from
    `all_settled`, which the gate no longer calls, to the occupancy it calls now; the property is the same.)"""
    from src.voxel import climate as K
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    w = _cold_room(True, K.Climate.reference(t_c=-5.0))
    w.step()
    w.E[20, 15, 5] += np.float32(1e-3) * w.heat_capacity()[20, 15, 5] * 50      # one cell off its rest
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    from src.voxel import outside_world as OW

    class _Blind:                      # the bricks module as outside_world reads it, with an occupancy that sees nothing
        def __getattr__(self, name):
            return getattr(_BR, name)

        @staticmethod
        def occupied(*a, **k):
            return np.zeros((0, 3), np.int64)
    monkeypatch.setattr(OW, "_BR", _Blind())                                     # (the module that READS it)
    with pytest.raises(lazyaudit.LazyMismatch):
        w.step()


# ------------------------------------------------------------------ a climate (perf-seams slice 5)
def _climate_room(lazy, climate, people=0, fire=False, shape=(48, 36, 24)):
    nx, ny, nz = shape
    w = BodyWorld(nx, ny, nz, voxel_cm=5)
    w.lazy_exact = lazy
    w.fill(0, nx, 0, ny, 0, 1, STONE)
    w.fill(6, nx - 6, 6, ny - 6, 1, 12, STONE)                  # a hut with a wood roof and an open door
    w.fill(8, nx - 8, 8, ny - 8, 1, 12, AIR)
    w.fill(6, nx - 6, 6, ny - 6, 12, 14, WOOD)
    w.fill(nx // 2 - 3, nx // 2 + 3, 6, 8, 1, 9, AIR)
    for i in range(people):
        scenes._person(w, 12 + 6 * i, 14)
    if fire:
        w.fill(24, 28, 16, 20, 1, 4, WOOD)
    w.set_climate(climate, soak=True)                           # soak LAST
    if fire:
        w.E[24:28, 16:20, 1:4] += (600.0 - 20.0) * w.heat_capacity()[24:28, 16:20, 1:4]
        _BR.touch_all(w, "E")
    w.policy = scenes._Wants()
    return w


@pytest.mark.parametrize("kind", ("quiet", "day", "body", "fire"))
def test_a_climate_world_is_lazy_and_the_full_world_bit_for_bit_for_200_ticks_with_the_audit_on(monkeypatch, kind):
    """THE CLIMATE TWIN: a world with a rest temperature field (a cold quiet day; a day cycle that drives it; a warm
    body in it; a fire in it) runs 200 ticks with the lazy laws and with the full code, the audit on. The lazy
    world must really be lazy (the audited answers are counted), and every array must agree to the bit."""
    from src.voxel import climate as K
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    if kind != "day":        # (a settled cold day: nothing drives it; the warm things are the only ones off their rest)
        c = K.Climate.reference(t_c=-5.0)
    else:                    # (a day cycle drives every exposed face)
        c = K.Climate(lat_deg=45.0, day_s=600.0, a_day_k=6.0, cloud=0.2, start_hour=0.0, rest_c=8.0, t_ann_c=8.0)
    lazyaudit.COUNTS.clear()
    lazy = _climate_room(True, c, people=1 if kind == "body" else 0, fire=kind == "fire")
    full = _climate_room(False, c, people=1 if kind == "body" else 0, fire=kind == "fire")
    assert lazy._lz_on() and not full._lz_on()
    for i in range(200):
        lazy.step()
        full.step()
        if i % 10 == 9 or i < 3:
            assert _differs(_state(lazy), _state(full)) is None, "%s tick %d" % (kind, i)
    assert _differs(_state(lazy), _state(full)) is None
    assert lazy.E.tobytes() == full.E.tobytes()
    # the lazy answers were really given, and checked against the long way
    got = lazyaudit.COUNTS
    if kind == "quiet":      # (a quiet world runs no heat law at all: the gate in front of them is shut)
        assert got.get("cold_settled", 0) > 0, dict(got)
    else:
        assert got.get("o2_asleep", 0) > 0, dict(got)
    if kind != "day":
        assert got.get("cold_settled", 0) + got.get("cold_unsettled", 0) > 0, dict(got)


def test_a_climate_too_warm_for_the_proofs_keeps_the_full_code():
    from src.voxel import climate as K
    hot = _climate_room(True, K.Climate.reference(t_c=44.0))
    assert not hot._lz_on()
    mild = _climate_room(True, K.Climate.reference(t_c=30.0))
    assert mild._lz_on()


def test_the_view_of_the_temperature_in_a_climate_world_is_the_whole_field_cell_for_cell():
    from src.voxel import climate as K
    w = _climate_room(True, K.Climate.reference(t_c=-5.0), people=1, fire=True)
    for _ in range(10):
        w.step()
    w._tick_start()
    try:
        view = w._life_T()
        whole = w.T()
        assert type(view).__name__ == "_TViewRest"
        rng = np.random.default_rng(1)
        idx = tuple(rng.integers(0, n, 400) for n in w.shape)
        assert np.asarray(view[idx]).tobytes() == whole[idx].tobytes()
        assert np.asarray(view[10:30, 8:20, 1:6]).tobytes() == whole[10:30, 8:20, 1:6].tobytes()
        assert view[24, 16, 2] == whole[24, 16, 2]
    finally:
        w._tick_end()


def test_the_coarse_warmth_of_a_climate_world_is_the_full_one_and_is_audited(monkeypatch):
    """`_warm_cells` of a climate world reads a gas against its own rest; the lazy form works out the box
    of the unsettled and is zero (exactly) outside it. The audit holds it to the definition."""
    from src.voxel import climate as K
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    lazyaudit.COUNTS.clear()
    lazy = _climate_room(True, K.Climate.reference(t_c=-5.0), people=1, fire=True)
    full = _climate_room(False, K.Climate.reference(t_c=-5.0), people=1, fire=True)
    for _ in range(5):
        lazy.step()
        full.step()
    n = lazyaudit.COUNTS.get("warm_cells", 0)
    assert n > 0                             # (the steps asked, the lazy answer was given and held to the definition)
    got = lazy._warm_cells()
    assert lazyaudit.COUNTS.get("warm_cells", 0) == n + 1
    assert got.tobytes() == full._warm_cells().tobytes()
    assert float(got.max()) > 0.0           # (the fire is warming the air: this is not the empty case)


# ------------------------------------------------------------------ E45 (c), (d)
def _warm_world(lazy=True, spot=None):
    """A room warmed all over by 17 K (the box of the unsettled is most of the world), no fire; `spot` (a temperature) heats
    one wood cell as hot as that."""
    w = _room(lazy, people=0)
    cap = w.heat_capacity()
    w.E[...] = np.where(w.mat == AIR, 17.0 * cap, 0.0)
    if spot is not None:
        w.fill(20, 22, 20, 22, 1, 2, WOOD)
        cap = w.heat_capacity()
        w.E[20:22, 20:22, 1:2] = (spot - 20.0) * cap[20:22, 20:22, 1:2]
    _BR.touch_all(w, "E")
    return w


@pytest.mark.parametrize("spot", [None, 120.0, 400.0])
def test_E45d_burning_in_a_room_warm_all_over_is_the_full_answer(monkeypatch, spot):
    """E45 (d): the summary answers `burning()` at any box size in a world with no climate (it bailed out when the box
    was most of the world and ran the six masks over all of it, twice a tick, for a room with nothing hot). The answer is
    the same cell for cell, with the audit on, with nothing hot, a warm cell under the burning point and a burning one."""
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    lazyaudit.COUNTS.clear()
    lazy, full = _warm_world(True, spot), _warm_world(False, spot)
    assert lazy._hot().ebox is not None
    from src.voxel.window import box_volume
    assert box_volume(lazy._hot().ebox) * 2 > lazy.E.size, "the box must be most of the world for this test to mean anything"
    for _ in range(4):
        _step(lazy)
        _step(full)
        assert lazy.burning().tobytes() == full.burning().tobytes()
    assert lazyaudit.COUNTS.get("burning", 0) > 0


@pytest.mark.parametrize("fire", [False, True])
def test_E45c_the_oxygen_law_leaves_the_summary_of_the_heat_standing_and_the_world_is_the_full_world(monkeypatch, fire):
    """E45 (c): `_law_o2` writes oxygen and smoke, not E, the skin or the matter (it is named in `E_PURE`), so the summary
    of the heat made before it is the one after it. With the audit on, the kept summary is compared with a fresh one at
    every ask, and the lazy world is the full world bit for bit, with an uneven oxygen field (the law really runs) and, in
    one case, a fire (it eats oxygen in the burn law and the summary must change then)."""
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    lazyaudit.COUNTS.clear()
    from src.voxel import lazylaws as LL
    assert "_law_o2" in LL.E_PURE
    lazy, full = _room(True, fire=fire), _room(False, fire=fire)
    for w in (lazy, full):
        w.step()                                   # (the oxygen field is made by the first step)
        w.o2[8:12, 8:12, 2:5] *= 0.9
    assert not getattr(type(lazy)._law_o2, "_lz_wrapper", False)
    for i in range(12):
        _step(lazy)
        _step(full)
        assert _differs(_state(lazy), _state(full)) is None, "tick %d" % i
    if not fire:                       # (a burning world makes the summary afresh each time: no kept one to audit)
        assert lazyaudit.COUNTS.get("hot", 0) > 0
