"""w16/nethold (reply 17 cut b): the structure of a thermal net is kept PER WORLD under a key, and the net built
from the kept structure is the net a rebuild makes, to the bit.

[F] fact of the wiring: each part of the key is needed (drop it and the test that varies it fails);
[P] the kept net equals the rebuilt one array by array with the temperatures changed in between (the solid|solid
    radiation is the one temperature term of a fixed face, added at each call); the face split is the unsplit law."""
import numpy as np
import pytest

from src.voxel import bricks as BR
from src.voxel import heat as HT
from src.voxel import slownet as SN
from src.voxel.materials import STONE, SIGMA
from src.voxel.scenes_slow import scene_inn_body

K0 = SN.K0


def _room(n=1):
    w, ps = scene_inn_body(nx=24, ny=20, nz=32, wall=3, n_sleepers=n, settle=0)
    for _ in range(40):
        w.step()
    return w, ps


def _hot(w):
    """Warm a block of the room (so the default region is a box with a hot window in it)."""
    _warm(w, (slice(8, 12), slice(8, 12), slice(4, 7)), 4.0)
    return SN.region_for(w, (), 300.0)


def _warm(w, box, dT):
    """dT kelvin onto the AIR cells of the box (a stove or a body in the room is a solid that the Biot check
    would refuse, and the point here is the structure of the net, not the refusals)."""
    air = w.mat[box] == 0
    w.E[box][air] += (w.heat_capacity()[box][air] * dT).astype(w.E.dtype)


def _bodies(w):
    """The cells of the twin's bodies (the net does not touch them, as in a jump)."""
    from src.voxel import slowbody as SB
    return SB.owned_cells(w)


def _arrays(r):
    out = {}
    for k in ("node_of", "T0", "Cn", "kind", "ncell", "alpha", "layer", "cluster_id", "spread_lo", "spread_hi",
              "cell_C", "cell_T", "skip", "skip_node"):
        if hasattr(r, k):
            out[k] = np.asarray(getattr(r, k))
    for k in ("rows", "cols", "g", "Gb", "C", "rad", "q"):
        out["spec." + k] = np.asarray(getattr(r.spec, k))
    d = r.spec.dyn
    if d is not None:
        for k in ("kind", "link", "na", "nb", "c", "side", "L", "ax"):
            out["dyn." + k] = np.asarray(getattr(d, k))
    return out


def _same(r0, r1):
    a0, a1 = _arrays(r0), _arrays(r1)
    assert a0.keys() == a1.keys()
    bad = [k for k in a0 if not (a0[k].shape == a1[k].shape and a0[k].dtype == a1[k].dtype
                                 and np.array_equal(a0[k], a1[k]))]
    assert not bad, bad
    assert r0.clusters == r1.clusters and r0.B == r1.B and r0.refusals == r1.refusals
    assert (r0.spec.dyn is None) == (r1.spec.dyn is None)


# ----------------------------------------------------------- [P] the kept net is the rebuilt net
def test_P_a_net_from_the_kept_structure_is_the_net_of_a_rebuild_with_the_temperatures_changed_between():
    w, _ = _room()
    reg = _hot(w)
    SN._NETC.pop(w, None)
    r0 = SN.thermal_net(w, reg)
    kept = SN._NETC[w]
    rad = sum(len(parts[0][1]) for parts in kept.st.faces)
    assert rad > 0, "the room has solid | solid faces that radiate (else the radiation path is not exercised)"
    _warm(w, (slice(7, 13), slice(7, 13), slice(3, 8)), 6.0)          # the temperatures move, the matter does not
    r1 = SN.thermal_net(w, reg)
    assert SN._NETC[w] is kept, "the structure was served from the record"
    SN._NETC.pop(w, None)
    r2 = SN.thermal_net(w, reg)                                      # the same net, built without a record
    assert SN._NETC[w] is not kept
    _same(r1, r2)
    assert not np.array_equal(r0.T0, r1.T0)                          # and the temperatures were read at the call


def test_P_the_kept_net_serves_the_twins_bodies_cells_as_a_rebuild_does():
    w, _ = _room(n=2)
    reg = _hot(w)
    skip = np.argwhere(w.eid > 0)
    skip = skip[(skip >= [s.start for s in reg]).all(axis=1) & (skip < [s.stop for s in reg]).all(axis=1)]
    assert len(skip) > 0
    r0 = SN.thermal_net(w, reg, skip=skip)
    kept = SN._NETC[w]
    r1 = SN.thermal_net(w, reg, skip=skip)
    assert SN._NETC[w] is kept
    SN._NETC.pop(w, None)
    _same(r1, SN.thermal_net(w, reg, skip=skip))
    r_no = SN.thermal_net(w, reg)                                    # other cells skipped: another record
    assert SN._NETC[w] is not kept and r_no.skip.sum() == 0 and r0.skip.sum() > 0


def test_P_the_split_faces_are_the_unsplit_law_to_the_bit_at_any_temperature():
    """face_arrays(split=True) leaves out the solid | solid radiation and lists it; adding it back at the same
    temperatures gives the unsplit G bit for bit, on faces where a later law (liquid, gas) overrides G too."""
    w, _ = _room()
    _hot(w)
    big = tuple(slice(0, n) for n in w.shape)
    rng = np.random.default_rng(3)
    u = w._surfaces(big)
    for T in (None, 20.0 + 400.0 * rng.random(w.shape)):
        full = SN.face_arrays(w, big, u, T, dyn=True)
        split = SN.face_arrays(w, big, u, T, dyn=True, split=True)
        Tm = full[3]
        assert np.array_equal(full[3], split[3]) and np.array_equal(full[1], split[1])
        n_rad = 0
        for axis, ((ia, ib, G), (ia2, ib2, G0), (pos, vme)) in enumerate(zip(full[0], split[0], split[5])):
            assert np.array_equal(ia, ia2) and np.array_equal(ib, ib2)
            Tf = Tm.reshape(-1)
            tm = 0.5 * (Tf[ia[pos]] + Tf[ib[pos]]) + K0
            A = (0.1 * w.scale) * (0.1 * w.scale)
            G1 = G0.copy()
            G1[pos] = G1[pos] + vme * 4.0 * SIGMA * tm ** 3 * A
            assert np.array_equal(G, G1), axis
            n_rad += len(pos)
        assert n_rad > 0
        for x, y in zip(full[4], split[4]):                          # the dynamic faces carry no temperature
            assert all(np.array_equal(p, q) for p, q in zip(x, y))


# ------------------------------------------------------------ [F] the parts of the key
def _vary(w, part):
    """Change ONE part of the key (and as little else as can be) and return the new net-key arguments."""
    box = SN.region_for(w, (), 300.0)
    args = dict(sl=box, B=None, max_nodes=2000, sk_idx=np.zeros(0, np.int64))
    base = SN._net_key(w, **args)
    if part == "matter_epoch":
        BR.touch(w, "matter", (0, 1, 0, 1, 0, 1))
    elif part == "body_gen":
        BR.touch_body(w)
    elif part == "heat_capacity":
        w._cap = w.heat_capacity().copy()                            # the same numbers, another array
    elif part == "geometry":
        HT._GEO.pop(w, None)                                         # rebuilt: the same numbers, another object
    elif part == "box":
        args["sl"] = tuple(slice(s.start + 1, s.stop - 1) for s in box)
    elif part == "blocking":
        args["B"] = 2
    elif part == "skip":
        args["sk_idx"] = np.array([5, 9], np.int64)
    elif part == "law":
        w.gas_flow = not w.gas_flow
    else:
        raise AssertionError(part)
    return base, SN._net_key(w, **args)


PARTS = [name for name, _ in SN._KEY_PARTS]


@pytest.mark.parametrize("part", PARTS)
def test_F_each_part_of_the_key_changes_the_key(part):
    w, _ = _room()
    _hot(w)
    before, after = _vary(w, part)
    assert before != after
    assert [n for (n, a), (_, b) in zip(before, after) if a != b] == [part], "only that part moved"


@pytest.mark.parametrize("part", PARTS)
def test_F_a_key_that_skips_a_part_fails_the_test_that_varies_it(part, monkeypatch):
    """The mutation: the key without this part cannot tell the two states apart, so test_F_each_part... would
    fail on it (the assertion it makes is the one that breaks here)."""
    w, _ = _room()
    _hot(w)
    monkeypatch.setattr(SN, "_KEY_PARTS", tuple(p for p in SN._KEY_PARTS if p[0] != part))
    before, after = _vary(w, part)
    assert before == after


def test_F_a_stale_structure_is_wrong_where_only_one_part_of_the_key_protects():
    """Box, blocking and the twin's cells are not in the matter arrays: with the part skipped the kept record
    would be served for a net it is not the net of, and it differs from the rebuild. (Matter itself is
    protected by four parts at once: the others stand for each other.)"""
    w, _ = _room(n=2)
    reg = _hot(w)
    skip = np.argwhere(w.eid > 0)
    skip = skip[(skip >= [s.start for s in reg]).all(axis=1) & (skip < [s.stop for s in reg]).all(axis=1)]
    smaller = tuple(slice(s.start + 1, s.stop - 1) for s in reg)

    def with_part_skipped(part, first, second):
        SN._NETC.pop(w, None)
        saved = SN._KEY_PARTS
        SN._KEY_PARTS = tuple(p for p in saved if p[0] != part)
        try:
            SN.thermal_net(w, first[0], B=first[1], skip=first[2])
            stale = SN.thermal_net(w, second[0], B=second[1], skip=second[2])
        finally:
            SN._KEY_PARTS = saved
        SN._NETC.pop(w, None)
        fresh = SN.thermal_net(w, second[0], B=second[1], skip=second[2])
        return stale, fresh

    for part, first, second in (("box", (reg, None, None), (smaller, None, None)),
                                ("blocking", (reg, None, None), (reg, 2, None)),
                                ("skip", (reg, None, None), (reg, None, skip))):
        # the net built for the first call has a shape the second does not have, or other nodes
        try:
            stale, fresh = with_part_skipped(part, first, second)
        except Exception:                                            # a stale shape that cannot even be used
            continue
        a0, a1 = _arrays(stale), _arrays(fresh)
        assert any(a0[k].shape != a1[k].shape or not np.array_equal(a0[k], a1[k]) for k in a0), part
    # and with the whole key kept, the same calls give the rebuilt nets
    for first, second in (((reg, None, None), (smaller, None, None)), ((reg, None, None), (reg, None, skip))):
        SN._NETC.pop(w, None)
        SN.thermal_net(w, first[0], B=first[1], skip=first[2])
        got = SN.thermal_net(w, second[0], B=second[1], skip=second[2])
        SN._NETC.pop(w, None)
        _same(got, SN.thermal_net(w, second[0], B=second[1], skip=second[2]))


def test_F_a_changed_layout_is_a_new_record_and_a_freed_world_leaves_none():
    import gc
    import weakref
    w, _ = _room()
    reg = _hot(w)
    SN.thermal_net(w, reg)
    k0 = SN._NETC[w]
    w.fill(6, 8, 6, 8, 3, 5, STONE)
    SN.thermal_net(w, reg)
    assert SN._NETC[w] is not k0
    ref = weakref.ref(w)
    del w, k0
    gc.collect()
    assert ref() is None, "the record does not keep its world alive"


# --------------------------------------------------------------- the hold is carried (cut c)
def _no_carry(monkeypatch):
    """Restart every chunk at NL_H0_S (what the jump did before): both advances drop `carry`."""
    from src.voxel import slowforms as F
    real_rc, real_star = F.rc_advance_arrays, SN._star_advance
    monkeypatch.setattr(F, "rc_advance_arrays", lambda *a, **k: real_rc(*a, **{**k, "carry": None}))
    monkeypatch.setattr(SN, "_star_advance", lambda *a, **k: real_star(*a, **{**k, "carry": None}))


def _spy_carry(monkeypatch, seen):
    """Record the hold each advance STARTS from (None = NL_H0_S), for both the net's advance and the star's."""
    from src.voxel import slowforms as F
    real_rc, real_star = F.rc_advance_arrays, SN._star_advance

    def rc(*a, **k):
        seen.append(None if k.get("carry") is None else k["carry"].get("hold"))
        return real_rc(*a, **k)

    def star(*a, **k):
        seen.append(None if k.get("carry") is None else k["carry"].get("hold"))
        return real_star(*a, **k)
    monkeypatch.setattr(F, "rc_advance_arrays", rc)
    monkeypatch.setattr(SN, "_star_advance", star)


def test_F_the_hold_is_carried_while_the_key_holds_and_restarts_when_it_changes(monkeypatch):
    w, _ = _room()
    _hot(w)
    seen = []
    _spy_carry(monkeypatch, seen)
    SN._NETC.pop(w, None)
    ok, _ = SN.advance_region(w, 12000, skip=_bodies(w))
    assert ok and seen == [None]                                       # the first chunk starts at NL_H0_S
    first_end = SN._NETC[w].carry["hold"]
    assert first_end is not None and first_end > 40                    # and ends on a step the control grew
    w.tick += 12000
    ok, _ = SN.advance_region(w, 12000, skip=_bodies(w))
    assert ok and seen[1] == first_end, "the next chunk of the same net starts where the last one ended"
    w.fill(6, 8, 6, 8, 3, 5, STONE)                                    # another net: the step control starts over
    w.tick += 12000
    ok, _ = SN.advance_region(w, 12000, skip=_bodies(w))
    assert ok and seen[2] is None


def test_P_TWIN_a_carried_hold_gives_the_temperatures_of_a_restarted_one(monkeypatch):
    """The step control halves any step that moves a conductance by more than NL_REL, so a carried step is as safe
    as the 1 s restart: three consecutive chunks agree with the restarted ones to a tenth of the budgets of the
    body-heat twin (slowtwins.BUDGETS: where the heat went 15 percent of the change, 0.02 K of the air's rise)."""
    from src.voxel.slowtwins import BUDGETS
    B = BUDGETS["body_heat"]

    def run(carry_on):
        w, _ = _room()
        _hot(w)
        reg = SN.region_for(w, (), 300.0)
        if not carry_on:
            _no_carry(monkeypatch)
        E0 = w.E.astype(np.float64).copy()
        for _ in range(3):
            ok, _ = SN.advance_region(w, 12000, region=reg, skip=_bodies(w))
            assert ok
            w.tick += 12000
        monkeypatch.undo()
        return w, E0
    wc, E0 = run(True)
    wr, _ = run(False)
    Ec, Er = wc.E.astype(np.float64), wr.E.astype(np.float64)
    air = wc.mat == 0
    dE_c, dE_r = float((Ec - E0)[air].sum()), float((Er - E0)[air].sum())
    swing = max(abs(dE_c), abs(dE_r), 1.0)
    assert abs(dE_c - dE_r) <= 0.1 * B["air_J"][0] * swing + 0.1 * B["air_J"][1], (dE_c, dE_r)
    dT = float(np.abs((Ec - Er) / wc.heat_capacity()).max())
    assert dT < 0.1 * B["air_rise_K"][1] + 1e-3, dT
    print("\ncarried vs restarted: air dE %.3f vs %.3f J, max |dT| %.2e K" % (dE_c, dE_r, dT))
