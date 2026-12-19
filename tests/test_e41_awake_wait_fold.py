"""Wave 16 E41 (reply 16, answer 1 (a) and (b), catch 2): the world is folded across a body's wait.

  (a) slowtime.advance folds when every live body is asleep OR awake on an idle wait (no walk or act job,
      nothing pending), up to the next decision boundary or watchpoint, and hands back to exact ticks.
  (b) a wait is long (mindlink.WAIT_GRAIN_S, 300 s); news or a need that is felt ends it at once.
  catch 2: re-entry into a quiet fold costs one digest, not a period of stepping (quiet proof).

TWIN VERIFICATION: a folded awake wait leaves every body as the ticked wait does, to the bar the sleeping fold is
held to (slowtwins.BUDGETS["body_heat"], checked by the one twin harness), the bookkeeping the tick laws write
(gaze, trail, decision stamp) exactly, and the stores to a tight relative bound.

[F] fact of the wiring, [P] physics / tolerance of the twin."""
import numpy as np
import pytest

from src.mind.choosers import Rules
from src.mind.loop import Mind, MindConfig
from src.voxel import digestion as DG
from src.voxel import mindlink, quiet as Q
from src.voxel import slowbody as SB
from src.voxel import slowtime as ST
from src.voxel import slowtwins as TW
from src.voxel import twinharness as H
from src.voxel.materials import AIR, TICK_S
from src.voxel.scenes_slow import scene_inn_body

PERIOD = Q.period()


def _awake_room(settle=120, link=True, n=1, dims=(24, 20, 32)):
    """The slow-time inn room of tests/test_c10_tier1.py with `n` bodies that are AWAKE and a mind linked to them
    (the Rules chooser: 0 model calls), after `settle` ticks: each one's first job is a wait."""
    w, ps = scene_inn_body(nx=dims[0], ny=dims[1], nz=dims[2], wall=3, n_sleepers=n, settle=0)
    p = ps[0]
    for q in ps:
        q["asleep"] = False
    w.attention = "onset"
    if link:
        pol = mindlink.link(w, mind=Mind(MindConfig(seed=0)))
        pol.mind.npc = Rules(0, argmax=True)
        w.policy = pol
    for _ in range(settle):
        w.step()
    return w, p


def _wait_ends(p):
    job = p["job"]
    return job.state["steps"][job.state["i"]]["ends"]


# ---------------------------------------------------------------- (b) the grain
def test_F_the_waiting_grain_is_one_named_constant_of_300_seconds():
    assert mindlink.WAIT_GRAIN_S == 300.0
    assert mindlink.WAIT_GRAIN_TICKS == int(round(300.0 / TICK_S))
    w, p = _awake_room(settle=80)
    job = p["job"]
    assert job.option.verb == "wait" and job.status == "running"
    assert job.option.duration == mindlink.WAIT_GRAIN_TICKS
    # (wave 16, reply 17 cut a: a quiet wait ends on the next tick of the shared grid, so the bodies wake together)
    assert _wait_ends(p) == (job.started // mindlink.WAIT_GRAIN_TICKS + 1) * mindlink.WAIT_GRAIN_TICKS
    assert 0 < _wait_ends(p) - job.started <= mindlink.WAIT_GRAIN_TICKS


def test_F_the_wake_grid_is_a_whole_number_of_probe_periods():
    assert mindlink.WAIT_GRAIN_TICKS % PERIOD == 0


def test_F_quiet_waits_of_a_room_end_on_one_tick_whatever_the_phase_they_began_in():
    w, p = _awake_room(settle=80, n=3, dims=(24, 40, 32))
    ends = {_wait_ends(q) for q in w.persons if q.get("job") is not None}
    assert ends == {mindlink.WAIT_GRAIN_TICKS}, ends
    ST.advance(w, mindlink.WAIT_GRAIN_TICKS - w.tick + 3, approx=True, sched=w.slow,
               max_fine_ticks=mindlink.WAIT_GRAIN_TICKS)
    ends = {_wait_ends(q) for q in w.persons if q.get("job") is not None and q["job"].status == "running"}
    assert ends == {2 * mindlink.WAIT_GRAIN_TICKS}, ends


def test_F_the_grain_is_about_one_turn_of_the_inn_the_weights_were_learned_in():
    """lab/world2: 300 turns a day, so a turn is 288 s (world.py: "a turn is 4.8 minutes")."""
    inn_turn_s = 86400.0 / 300.0
    assert abs(mindlink.WAIT_GRAIN_S - inn_turn_s) / inn_turn_s < 0.05


def test_F_a_wait_beside_a_body_that_is_not_waiting_keeps_the_catalog_second():
    """The grain is for a QUIET room (every other awake body waits too). With another awake body about that is
    doing something (a walker, an attacker), a wait is the catalog's 40 ticks, as it always was (the duel's
    defender asks again)."""
    from types import SimpleNamespace
    from src.voxel.scenes import _person
    w, p = _awake_room()
    be = w.policy.backend
    q = _person(w, 20, 14, z0=3)
    q["asleep"] = False
    waits = lambda: [o for o in be.bind("0") if o.verb == "wait"]
    q["job"] = SimpleNamespace(status="running", option=SimpleNamespace(verb="walk_to"))
    assert not be._quiet_room(p) and waits()[0].duration == 40
    q["job"] = SimpleNamespace(status="running", option=SimpleNamespace(verb="wait"))
    assert be._quiet_room(p) and waits()[0].duration == mindlink.WAIT_GRAIN_TICKS
    q["asleep"] = True                                       # asleep: not doing anything either
    q["job"] = None
    assert be._quiet_room(p)
    q["awake"], q["asleep"] = True, False
    q["alive"] = False                                       # dead: the same
    assert be._quiet_room(p)


def test_F_a_need_that_is_felt_ends_a_wait_at_once():
    w, p = _awake_room(settle=80)
    be = w.policy.backend
    assert p["job"].status == "running" and p["job"].state["needs"] == ()
    st = p["heat"]["stores"]
    st["water_ml"] -= 0.03 * p["heat"]["sheet"]["mass_kg"] * 1000.0   # 3 percent of the mass: thirst 0.79 > 0.6 (E42: S saturates near 4.6 percent, not 2.5, so 2 percent is 0.48)
    assert DG.signals(st, p["heat"]["sheet"]["mass_kg"])["thirst"] >= be._above("thirst")
    for _ in range(25):
        w.step()
    ev = [e for e in be.job_events if e.phase == "stopped"]
    assert ev and ev[0].reason == "interrupt:need", be.job_events[-4:]


def test_F_a_need_felt_when_the_wait_began_does_not_end_it():
    w, p = _awake_room(settle=0)
    st = p["heat"]["stores"] if p.get("heat") else None
    for _ in range(40):
        w.step()
        if p.get("heat") is not None:
            break
    p["heat"]["stores"]["water_ml"] -= 0.03 * p["heat"]["sheet"]["mass_kg"] * 1000.0     # E42: 3 percent is thirst 0.79 (2 percent is 0.48, under the 0.6)
    p["job"] = None                                        # decide afresh, thirsty
    for _ in range(30):
        w.step()
    be = w.policy.backend
    job = p["job"]
    assert job is not None and job.state["needs"] == ("thirst",)
    assert not [e for e in be.job_events if e.reason == "interrupt:need"]


# ---------------------------------------------------------------- (a) the rule
def test_F_an_awake_body_on_an_idle_wait_is_carried_by_the_fold_like_a_sleeper():
    w, p = _awake_room()
    assert TW.idle_wait(w, p) == (True, "")
    assert Q.cheap_blockers(w, 1) == []
    names = [n for n, _t, c in TW.person_twins(w, p)[0]]
    assert names == ["attend", "body_heat", "breath"][:0] or set(names) == {"attend", "body_heat", "breath"}


def test_F_an_awake_body_that_is_not_waiting_is_still_never_quiet():
    w, p = _awake_room(link=False)                          # no mind: no job
    assert TW.idle_wait(w, p)[0] is False
    assert any(b.reason == "awake person" for b in Q.cheap_blockers(w, 1))


@pytest.mark.parametrize("what", ["goal", "limb", "trail", "react", "reflex", "chose", "emergency", "moved"])
def test_F_every_condition_of_the_rule_breaks_it(what):
    w, p = _awake_room()
    assert Q.cheap_blockers(w, 1) == []
    step = p["job"].state["steps"][0]
    if what == "goal":
        p["goal"] = (3, 3)
    elif what == "limb":
        step["limb"] = "legs"
    elif what == "trail":
        t = p["_trail"]
        p["_trail"] = t[:-1] + ((t[-1][0], t[-1][1] + 1.0, t[-1][2]),)
    elif what == "react":
        p["_react"] = {"x": 1}
    elif what == "reflex":
        p["_reflex"] = {"flinch": w.tick + 40}
    elif what == "chose":
        p["_chose"] = {"go": w.tick + 40}
    elif what == "emergency":
        p["emergency"] = True
    elif what == "moved":
        e = p["_eye"]
        p["_met_at"] = (e[0] + 0.5, e[1])
    assert Q.cheap_blockers(w, 1), what


def test_F_a_second_awake_body_that_is_walking_keeps_every_body_ticking():
    w, p = _awake_room()
    from src.voxel.scenes import _person
    q = _person(w, 20, 14, z0=3)
    q["asleep"] = False
    w.step()
    assert any(b.reason == "awake person" for b in Q.cheap_blockers(w, 1))


def test_F_a_fire_in_the_room_keeps_the_fold_off():
    from src.voxel.materials import WOOD
    w, p = _awake_room()
    assert Q.cheap_blockers(w, 1) == []
    w.fill(14, 17, 14, 17, 3, 6, WOOD)
    w.ignite(15, 15, 3, 800.0, 5.0)
    for _ in range(3):
        w.step()
    got = Q.cheap_blockers(w, 1)
    assert any(b.gate in ("heat", "matter", "smoke") for b in got), got


# ----------------------------------------------------------- the fold itself
def _fold(w, n):
    rep = ST.advance(w, n, approx=True, sched=w.slow, max_fine_ticks=n)
    assert rep.tier_used == "reduced" and rep.jumped > 0.3 * n, rep
    return rep


def test_P_a_fold_never_crosses_a_decision_boundary():
    w, p = _awake_room()
    end = _wait_ends(p)
    start = w.tick
    n = (end - start) + 400
    rep = ST.advance(w, n, approx=True, sched=w.slow, max_fine_ticks=2000)
    assert rep.jumped > 0.3 * (end - start)
    # w24 (E52): a held proof now also jumps the short tail after the decision (slowtime.REUSE_HOP_MIN), inside
    # the wait the mind started at `end`; such a jump is held to THAT wait's boundary, with the same margin
    end2 = _wait_ends(p)
    assert end2 > end
    for before, k, _owned in rep.jumps:
        lim = end if before < end else end2
        assert before + k <= lim - 2, (before, k, lim)         # the margin of two ticks the jump always keeps
    # and the mind was asked at the end of the wait, by the ticks
    assert [e for e in w.policy.backend.job_events if e.phase == "start"][1].t >= end


def test_P_the_bookkeeping_of_an_awake_wait_is_the_ticked_bookkeeping_to_the_bit():
    """gaze, trail and decision stamp after a fold + the ticks the driver always ends on, against ticking."""
    n = 3600
    a, pa = _awake_room()
    b, pb = _awake_room()
    _fold(b, n)
    for _ in range(n):
        a.step()
    assert a.tick == b.tick
    for k in ("gaze_i", "_trail", "_decided"):
        assert pa[k] == pb[k], (k, pa[k], pb[k])
    assert pa["gaze"][0] == pytest.approx(pb["gaze"][0], abs=0) and pa["gaze"][1] == pytest.approx(pb["gaze"][1], abs=0)
    assert pa["job"].state["checked"] == pb["job"].state["checked"]
    assert pa["job"].id == pb["job"].id


def _same(x, y):
    """Equal, arrays by value, containers by their members."""
    if isinstance(x, np.ndarray) or isinstance(y, np.ndarray):
        return np.array_equal(x, y)
    if isinstance(x, dict) and isinstance(y, dict):
        return x.keys() == y.keys() and all(_same(x[k], y[k]) for k in x)
    if isinstance(x, (list, tuple)) and isinstance(y, (list, tuple)):
        return len(x) == len(y) and all(_same(a, b) for a, b in zip(x, y))
    return x == y


def test_P_TWIN_two_awake_bodies_that_see_each_other_are_the_ticked_ones_to_the_bit():
    """Two bodies in one room look at each other as the gaze sweeps: each holds a belief of the other stamped at
    the tick it last looked, moved to the end of its dict, and `_watch`. A folded wait ends in the same STATE as
    the ticked one, key by key, stamps and order included (the replay of the perceiving laws,
    slowtwins.replay_attention), 3,200 ticks."""
    n = 3200
    a, _ = _awake_room(n=2)
    b, _ = _awake_room(n=2)
    assert all(TW.idle_wait(b, p)[0] for p in b.persons)
    rep = _fold(b, n)
    for _ in range(n):
        a.step()
    assert a.tick == b.tick
    skip = {"heat", "blood_o2", "met", "skin", "_claim_tick", "cohb", "smoke", "job", "_own", "_claim_mask",
            "free", "known", "danger", "fz", "segs"}
    for pa, pb in zip(a.persons, b.persons):
        bad = [k for k in pa if k not in skip and not _same(pa[k], pb.get(k))]
        assert not bad, (pa["name"], bad)
        assert pa["job"].id == pb["job"].id and pa["job"].state["checked"] == pb["job"].state["checked"]
    for i, (ma, mb) in enumerate(zip(a.minds, b.minds)):
        for sk in ma.__slots__:
            x, y = getattr(ma, sk), getattr(mb, sk)
            same = list(x.items()) == list(y.items()) if sk == "bel" else repr(x) == repr(y)
            assert same, (i, sk, x, y)
    # and the bodies saw each other at all (the test is not vacuous)
    assert any(k[0] == "at" and k[1] in (0, 1) for m in b.minds for k in m.bel)


def _facts():
    B = TW.BUDGETS["body_heat"]

    def air_j(w):
        return float(w.E[(w.mat == AIR)].astype(np.float64).sum())

    def wall_j(w):
        return float(w.E[(w.mat != AIR) & ~w._star_bodies()].astype(np.float64).sum())

    def st(w, k):
        return float(w.persons[0]["heat"]["stores"][k])

    def sk(w):
        from src.voxel import bodynodes as BN
        p = w.persons[0]
        return BN.mean_skin(w.bh_to_nodes(p), w._bh_geom(p, p["heat"]))
    return [H.Fact("air_J", air_j, "change", *B["air_J"]),
            H.Fact("wall_J", wall_j, "change", *B["wall_J"]),
            H.Fact("shed_J", lambda w: float(w.shed), "change", *B["shed_J"]),
            H.Fact("air_rise_K", lambda w: w.airsink.mean_temp(), "change", *B["air_rise_K"]),
            H.Fact("core_C", lambda w: w.persons[0]["heat"]["T_pool"], "level", *B["core_C"]),
            H.Fact("skin_C", sk, "level", *B["skin_C"]),
            # the stores: the body's water and fuel, grams and millilitres (the sleeping fold agrees to 0.01 g)
            H.Fact("water_ml", lambda w: st(w, "water_ml"), "change", 0.02, 0.5),
            H.Fact("glyc_g", lambda w: st(w, "glyc_g"), "change", 0.02, 0.05),
            H.Fact("fat_g", lambda w: st(w, "fat_g"), "change", 0.02, 0.05),
            H.Fact("hunger", lambda w: DG.hunger(w.persons[0]["heat"]["stores"]), "level", 0.0, 0.003),
            H.Fact("thirst", lambda w: DG.thirst(w.persons[0]["heat"]["stores"]), "level", 0.0, 0.003),
            # the breath twin's keys, which the awake wait now reaches. Its target is read once at the jump's start,
            # and the room's air changes under it (the body's own breath): the SLEEPING fold of the same room drifts
            # by 3.0e-4 in blood_o2 over the same 90 s (measured with the same harness); the bar is 1e-3, against a
            # faint line of 0.55
            H.Fact("blood_o2", lambda w: w.persons[0]["blood_o2"], "level", 0.0, 1e-3),
            H.Fact("met", lambda w: w.persons[0]["met"], "level", 0.0, 1e-6)]


def _books(w):
    w.airsink.flush()
    return w.total_energy() + w.airsink.latent_J


def test_P_TWIN_a_folded_awake_wait_leaves_the_body_as_the_ticked_wait_does():
    """The bar of the sleeping fold (slowtwins.BUDGETS body_heat: core 0.15 C, skin 0.4 C, where the heat went 15
    percent, the air's rise 25 percent), plus the stores, the books closed to a joule, and the same state."""
    n = 3600

    def build():
        return _awake_room()[0]

    def jump(w, k):
        _fold(w, k)
    rep = H.compare("awake wait, 1 body, 90 s", build, n, jump, _facts(), grade=H.APPROX, books=_books, books_tol=1.0)
    print("\n" + rep.table())
    rep.assert_ok()
    assert rep.speedup > 1.5


# -------------------------------------------------------- the watchpoints
def _first_cross(w, test, limit):
    """Ticks (w.step) until test(w) first holds, on a copy of the experiment (the caller builds a twin world)."""
    for k in range(limit):
        if test(w):
            return k
        w.step()
    return None


GAP_THIRST = 0.0004   # thirst short of its level; E42: the felt thirst climbs 0.32 per percent of the mass now (it was 0.5), so this body's thirst rises about 0.00006 per 1500 ticks (the old 0.0006 over 0.0001 scaled by 0.63)
GAP_FIT_ML = 0.4      # water over the faint watch line
D_ON, D_FULL = DG.THIRST_ON_PCT, DG.THIRST_FULL_PCT


def _thirst_near_the_level(w, p, gap=GAP_THIRST):
    """Set the stores so that thirst is `gap` short of the level the catalog feels it at."""
    h = p["heat"]
    st, mass = h["stores"], h["sheet"]["mass_kg"]
    lv = w.policy.backend._above("thirst")
    # E42: felt thirst of a body that has not swallowed is S(x) x 1.3, S(x) = (x - 0.5) / 4.1, x the deficit in percent of the mass
    span = (D_FULL - D_ON) / 1.3
    d_ml = (lv * span + D_ON) / 100.0 * mass * 1000.0
    st["water_ml"] = st.get("water_ref_ml", st["water0_ml"]) - d_ml + gap * span / 100.0 * mass * 1000.0
    return lv


def _setup(kind, w, p):
    be = w.policy.backend
    st = p["heat"]["stores"]
    if kind == "thirst":
        _thirst_near_the_level(w, p)
    elif kind == "hunger":
        st["t_empty_s"] = 3600.0                      # (E42: no longer read by hunger; the fed body's meal clock is what recovers, and its hunger rises the same way, measured)
        lv = DG.hunger(st) + 0.012
        be.watch_levels = lambda who=None, lv=lv: {"hunger": lv, "thirst": 5.0}
        be._above = lambda name, lv=lv: lv if name == "hunger" else 5.0
    else:
        lo, hi = 0.0, 0.3 * st["water0_ml"]            # a dehydration whose fit is just above FIT_WATCH
        for _ in range(60):
            mid = (lo + hi) / 2
            st["water_ml"] = st.get("water_ref_ml", st["water0_ml"]) - mid
            lo, hi = (mid, hi) if min(DG.fits(st).values()) > SB.FIT_WATCH else (lo, mid)
        st["water_ml"] += GAP_FIT_ML


def _crossed(kind, w, name=None):
    h = w.persons[0]["heat"]
    if kind == "fit":
        return min(DG.fits(h["stores"]).values()) < SB.FIT_WATCH
    be = w.policy.backend
    return DG.signals(h["stores"], h["sheet"]["mass_kg"])[kind] >= be.watch_levels()[kind]


@pytest.mark.parametrize("kind", ["thirst", "hunger", "fit"])
def test_P_every_watchpoint_ends_the_fold_before_it_is_crossed(kind):
    """A need about to be felt, or a fit about to fall to the faint, ends the fold before the crossing (the
    projection on a copy of the stores, stopped short by WATCH_MARGIN); the ticks then play it."""
    w, p = _awake_room()
    _setup(kind, w, p)
    hz = SB.watch_horizon(w, p)
    assert hz, f"no watch horizon for {kind}"
    k, tag = hz[0]
    assert tag == ("fit" if kind == "fit" else "need:" + kind), tag
    ref, pr = _awake_room()
    _setup(kind, ref, pr)
    kk = _first_cross(ref, lambda ww: _crossed(kind, ww), 16000)
    assert kk is not None and k < kk, (kind, k, kk)
    assert k > 0.2 * kk, (kind, k, kk)                  # a margin, not a refusal to fold at all


@pytest.mark.parametrize("kind", ["thirst", "hunger"])
def test_P_the_fold_stops_at_a_need_and_the_mind_is_asked_at_once(kind):
    """In a real advance: the fold stops short of the crossing, the ticks play it, and the wait ends with the
    need ('interrupt:need') at the tick it is felt, not at the end of its 300 s."""
    w, p = _awake_room()
    _setup(kind, w, p)
    end = _wait_ends(p)
    rep = ST.advance(w, 11500, approx=True, sched=w.slow, max_fine_ticks=11500)
    assert rep.jumped > 0
    be = w.policy.backend
    ev = [e for e in be.job_events if e.phase == "stopped"]
    assert ev and ev[0].reason == "interrupt:need", be.job_events
    assert ev[0].t < end                                  # the wait was cut, not run out
    assert _crossed(kind, w)
    for before, n, _o in rep.jumps:
        if before < ev[0].t:                               # (a fold after it is the next wait's)
            assert before + n <= ev[0].t, (before, n, ev[0].t)   # no fold crossed the tick the need was felt


# ------------------------------------------------- catch 2: the probe overhead
def test_F_re_entry_into_a_quiet_fold_does_not_step_a_period_again():
    """The first fold proves the state is a fixed point by stepping one PERIOD; a second fold from the state the
    proof ended on is accepted on the digest, with no stepping. (Reply 16 catch 2.)"""
    w, p = _awake_room()
    s = w.slow
    q1 = Q.quiet(w, 1, probe_=True, sched=s)
    assert q1.ok and s.proof is not None and s.proof_hits == 0
    t0 = w.tick
    q2 = Q.quiet(w, 1, probe_=True, sched=s)
    assert q2.ok and s.proof_hits == 1 and w.tick == t0           # not one tick stepped
    assert q2.rates == q1.rates


def test_F_a_changed_world_gets_the_probe_again():
    """One cell of stone put in the room is a difference the digest sees outside the net's region: no proof."""
    from src.voxel.materials import STONE
    w, p = _awake_room()
    s = w.slow
    assert Q.quiet(w, 1, probe_=True, sched=s).ok
    hits = s.proof_hits
    w.fill(6, 8, 6, 8, 3, 5, STONE)
    t0 = w.tick
    Q.quiet(w, 1, probe_=True, sched=s)
    assert s.proof_hits == hits and w.tick >= t0 + PERIOD


def test_F_a_proof_is_not_kept_across_a_copy_of_the_world():
    import copy
    w, p = _awake_room()
    s = w.slow
    assert Q.quiet(w, 1, probe_=True, sched=s).ok and s.proof is not None
    assert copy.deepcopy(s).proof is None


def test_F_the_proof_is_dropped_when_the_probe_fails():
    w, p = _awake_room(link=False)
    s = w.slow
    p["asleep"] = True                                                # a sleeper: foldable
    for _ in range(3):
        w.step()
    assert Q.quiet(w, 1, probe_=True, sched=s).ok and s.proof is not None
    w.E[10, 10, 10] += 1.0e5
    p["awake"], p["asleep"] = True, False
    assert not Q.quiet(w, 1, probe_=True, sched=s).ok


def test_F_a_second_question_on_the_same_world_does_not_build_the_thermal_net_again():
    """The driver asks `quiet` twice in a row (cheap, then with the probe). The second takes the first's plan and
    regions (`pre`): the net's check, which builds the thermal net (about a second in a room), runs once, not
    twice. (slownet.check reads `thermal_net`, so that is the name counted.)"""
    from src.voxel import slownet
    w, p = _awake_room()
    calls = []
    real = slownet.thermal_net
    slownet.thermal_net = lambda *a, **k: (calls.append(1), real(*a, **k))[1]
    try:
        q1 = Q.quiet(w, 1, sched=w.slow)
        assert q1.ok and len(calls) == 1
        q2 = Q.quiet(w, 1, probe_=True, sched=w.slow, pre=q1)
        assert q2.ok and len(calls) == 1
        Q.quiet(w, 1, probe_=True, sched=w.slow)                  # without it, it is asked again
        assert len(calls) == 2
    finally:
        slownet.thermal_net = real


# ------------------------------------------- w16/folds: the short replay and the kept net structure
def _walk(a, path, out, seen):
    """Every leaf of an object graph as {path: value} (arrays by bytes), dict and list ORDER kept in the path set."""
    import types
    if isinstance(a, np.ndarray):
        out[path] = (a.shape, str(a.dtype), a.tobytes())
    elif isinstance(a, (int, float, str, bytes, bool, type(None), complex, np.generic)):
        out[path] = repr(a)
    elif isinstance(a, (types.FunctionType, types.MethodType, types.BuiltinFunctionType, type, types.ModuleType)):
        pass
    elif id(a) in seen:
        pass
    else:
        seen.add(id(a))
        if isinstance(a, dict):
            out[path + "#keys"] = repr([k if isinstance(k, (int, str, tuple, float)) else type(k).__name__ for k in a])
            for k, v in a.items():
                _walk(v, path + "[%r]" % (k if isinstance(k, (int, str, tuple, float)) else type(k).__name__,), out, seen)
        elif isinstance(a, (list, tuple)):
            out[path + "#len"] = len(a)
            for i, v in enumerate(a):
                _walk(v, path + "[%d]" % i, out, seen)
        elif isinstance(a, (set, frozenset)):
            out[path] = repr(sorted(map(repr, a)))
        else:
            if hasattr(a, "__dict__"):
                _walk(a.__dict__, path + ".", out, seen)
            for s in getattr(type(a), "__slots__", ()) or ():
                if hasattr(a, s):
                    _walk(getattr(a, s), path + "." + s, out, seen)
    return out


@pytest.mark.parametrize("n,bodies", [(3200, 2), (2500, 2), (3333, 1)])
def test_P_the_short_replay_leaves_the_whole_world_as_the_full_replay_does(n, bodies, monkeypatch):
    """The short replay (slowtwins.replay_attention) runs only the ticks that can stamp something: the end state is the
    full replay's (every tick of the last two sweeps), the WHOLE world walked, stamps, dict orders, the mind's clocks and
    its log of decisions included. `SHORT_REPLAY` False is the full replay."""
    a, _ = _awake_room(n=bodies)
    b, _ = _awake_room(n=bodies)
    monkeypatch.setattr(TW, "SHORT_REPLAY", False)
    _fold(a, n)
    monkeypatch.setattr(TW, "SHORT_REPLAY", True)
    _fold(b, n)
    A, B = _walk(a, "w", {}, set()), _walk(b, "w", {}, set())
    bad = [k for k in sorted(set(A) | set(B)) if A.get(k) != B.get(k)]
    assert not bad, bad[:10]
    assert a.tick == b.tick and a.events.next_id == b.events.next_id


def test_F_the_short_replay_runs_a_fraction_of_the_ticks_and_falls_back_when_it_cannot_tell():
    import numpy as _np
    w, p = _awake_room(n=2)
    _fold(w, 3200)
    persons = TW.attend_persons([(q, [(nm, tw, tw.enter(w, q)) for nm, tw in [("attend", TW.TWINS["attend"])]])
                                 for q in w.persons])
    assert len(persons) == 2
    ticks = TW._short_ticks(w, 3200, persons)
    assert ticks is not None and len(ticks) < TW.replay_ticks() // 3, (len(ticks), TW.replay_ticks())
    persons[0]["danger"] = _np.zeros(w.shape[:2], _np.float32)
    assert TW._short_ticks(w, 3200, persons) is not None            # a map with nothing in it is no reason
    persons[0]["danger"][3, 3] = 0.5                               # a remembered fire decays a factor per look
    assert TW._short_ticks(w, 3200, persons) is None
    persons[0]["danger"][3, 3] = 0.0
    persons[0]["look"] = (1.0, 0.0, w.tick - 1)                    # a chosen look holds the gaze
    assert TW._short_ticks(w, 3200, persons) is None


def test_P_the_kept_net_structure_is_the_net_a_rebuild_makes():
    """slownet keeps, per world, the structure of the last net (components, layers, node numbering, faces, dynamic
    faces, clusters) under a key of what it is a function of, and serves it only under an equal key: a net built from
    the kept structure is the net built without it, array by array. (w16/nethold: the record moved from a module-level
    copy-and-compare of the inputs to this per-world record; tests/test_slownet_kept.py has the key's parts.)"""
    from src.voxel import slownet as SN
    w, p = _awake_room(n=2)
    _fold(w, 1600)
    reg = SN.region_for(w, (), 300.0)
    SN._NETC.pop(w, None)
    r0 = SN.thermal_net(w, reg)                                     # empty: computed
    kept0 = SN._NETC[w]
    r1 = SN.thermal_net(w, reg)                                     # kept
    assert SN._NETC[w] is kept0
    for k in ("node_of", "T0", "Cn", "kind", "ncell", "alpha", "layer", "cluster_id"):
        assert np.array_equal(getattr(r0, k), getattr(r1, k)), k
    for k in ("rows", "cols", "g", "Gb", "C", "rad", "q"):
        assert np.array_equal(getattr(r0.spec, k), getattr(r1.spec, k)), k
    assert r0.clusters == r1.clusters
    w.fill(6, 8, 6, 8, 3, 5, __import__("src.voxel.materials", fromlist=["STONE"]).STONE)   # another layout: not kept
    r2 = SN.thermal_net(w, reg)
    assert SN._NETC[w] is not kept0
    SN._NETC.pop(w, None)
    r3 = SN.thermal_net(w, reg)
    assert np.array_equal(r2.node_of, r3.node_of) and r2.clusters == r3.clusters


def test_F_the_eyes_must_have_swept_since_a_body_moved_before_an_idle_room_is_carried():
    """w16/nethold, Q6: the first quiet probe after a meal failed once on `minds[i].bel changed over one period`
    and passed on the retry. The belief that changed is the belief of a body that WALKED (where it is), refreshed at
    the next pass of the other body's gaze: real perception, so the probe was right. The fault was asking before
    the sweep: an idle awake body is not carried until one gaze sweep has gone by since a body last moved."""
    w, p = _awake_room(n=2)
    assert TW.eyes_settled(w) == (True, "") and Q.cheap_blockers(w, 1) == []
    w.emit("steps", actor=p["pid"])                                    # a body moved this tick
    ok, why = TW.eyes_settled(w)
    assert not ok and "moved" in why
    bl = Q.cheap_blockers(w, 1)
    assert bl and all(b.gate == "persons" and "eyes" in b.reason for b in bl)
    for _ in range(100):
        w.step()
    assert Q.cheap_blockers(w, 1), "half a sweep is not a sweep"
    for _ in range(TW.eyes_span_ticks() - 99):
        w.step()
    assert TW.eyes_settled(w) == (True, "") and Q.cheap_blockers(w, 1) == []
    for verb in ("decides", "says"):                                   # what is not a movement does not hold the fold
        w.emit(verb, actor=p["pid"])
        assert TW.eyes_settled(w) == (True, "")
    assert TW.eyes_span_ticks() == 8 * 25 + 4                          # 8 gaze steps of scan_every ticks, then a look


def test_F_a_route_left_behind_by_a_walk_that_ended_is_not_walking():
    """w16/folds: after a walk to a store the body holds its last route (`_path`) with no goal. Only the legs read it,
    under a goal, so the body is on an idle wait and the fold goes on (the room stayed on ticks for the whole 300 s wait
    that followed a meal); a GOAL is still walking."""
    w, p = _awake_room()
    p["_path"] = [(5, 5)]
    assert TW.idle_wait(w, p) == (True, "")
    assert Q.cheap_blockers(w, 1) == []
    p["goal"] = (3, 3)
    assert TW.idle_wait(w, p) == (False, "walking")


def test_P_a_left_behind_route_is_what_ticking_leaves_after_a_fold():
    n = 3200
    a, pa = _awake_room()
    b, pb = _awake_room()
    pa["_path"], pb["_path"] = [(5, 5)], [(5, 5)]
    _fold(b, n)
    for _ in range(n):
        a.step()
    assert pa["_path"] == pb["_path"] == [(5, 5)] and pa.get("goal") is None and pb.get("goal") is None
    for k in ("gaze_i", "_trail", "_decided", "_met_at", "_eye"):
        assert pa[k] == pb[k], k
