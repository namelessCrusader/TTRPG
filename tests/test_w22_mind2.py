"""w22 mind2, N30 (c): the fold's approach to a need crossing. The projection of slowbody.watch_horizon took 60 s steps, so a crossing it first saw inside its first
step gave a horizon of 1 tick and the tick laws played up to 60 s (2,400 ticks, 20-100 s of wall) of a wait; it now repeats the step that sees the crossing in 1 s steps.
Built by hand from the stores; no room.

    PYTHONHASHSEED=0 PYTHONPATH=. python3 -m pytest tests/test_w22_mind2.py
"""
import copy

from src.voxel import digestion as D, slowbody as SB

M, P = 70.0, 85.0


class _Be:
    def watch_levels(self, who=None):
        return {"thirst": 0.6, "hunger": 0.3}


class _Pol:
    backend = _Be()


class _W:
    policy = _Pol()


def fasting(gap):
    """A resting body whose hunger is `gap` under the felt level 0.3 (a 60 s step at a time)."""
    st = D.new_stores(M, 0.2)
    while D.hunger(st) < 0.3 - gap:
        D.step(st, 60.0, P, mass_kg=M)
    return st


def body(st):
    return {"asleep": False, "awake": True, "pid": "0", "heat": {"stores": st, "sheet": {"mass_kg": M}, "last": {"dt": 1.0, "P_total_w": P}}}


def true_crossing_s(st):
    s, t = copy.deepcopy(st), 0
    while D.signals(s, M)["hunger"] < 0.3 and t < 7200:
        D.step(s, 1.0, P, mass_kg=M)
        t += 1
    return t


def test_a_crossing_inside_the_first_step_is_no_longer_one_tick():
    st = fasting(0.003)
    t = true_crossing_s(st)
    assert 5 < t < 60, t                                           # the crossing is inside the projection's first 60 s step
    (k, tag), = SB.watch_horizon(_W(), body(st))
    assert tag == "need:hunger"
    assert k > 1                                                   # was 1 tick: the tick laws played the whole tail
    assert k * SB.TICK_S <= t                                      # never late
    assert k * SB.TICK_S >= SB.WATCH_MARGIN * (t - 2 * SB.WATCH_FINE_S) - 1e-9      # within the margin of the last fine step before the crossing


def test_the_horizon_is_never_shorter_than_the_old_one_and_never_after_the_crossing():
    for gap in (0.003, 0.01, 0.03):
        st = fasting(gap)
        t = true_crossing_s(st)
        (k, _), = SB.watch_horizon(_W(), body(st))
        old = SB.WATCH_MARGIN * max(0.0, t - SB.WATCH_STEP_S) / SB.TICK_S         # what the 60 s steps gave, at most
        assert k >= int(old) - 1 and k * SB.TICK_S <= t, (gap, k, old, t)


def test_the_fold_runs_up_to_the_crossing_in_a_few_jumps_and_leaves_a_short_tail():
    """Fold to each horizon (the state advanced by the law, 1 s at a time, to the stop), ask again, until the answer is 1 tick: the ticks left to play are
    a couple of seconds, not the 2,400 of a 60 s step, and the jumps are few."""
    st = fasting(0.003)
    t_true = true_crossing_s(st)
    jumps, played = 0, 0.0
    while True:
        (k, _), = SB.watch_horizon(_W(), body(st))
        if k <= 2:
            break
        n = k * SB.TICK_S                                          # the jump: the law over exactly the ticks of the horizon
        D.step(st, n, P, mass_kg=M)
        played += n
        jumps += 1
        assert jumps < 40
    tail = t_true - played
    assert jumps <= 8 and tail < 5.0, (jumps, tail)


# ------------------------------------------------------------------ w22 dest, item 3 (reply 22): the forecast right after a fold, a hair under the felt level
def test_a_body_at_thirst_0195_right_after_a_fold_is_stopped_strictly_before_0_20():
    """The reply 22 regression: a resting body (the compact law's skip, `bh_skip`) whose thirst is 0.195 after a fold. The forecast reads the rate the FOLD booked
    (`h["watch_rate"]`, not the last ticked second's) and stops the next fold strictly before the 0.20 crossing: after folding exactly the stop, thirst is still
    under 0.20, and the body's own crossing is later than the stop."""
    from src.voxel import scenes_bodyheat as SBH

    class _B2:
        def watch_levels(self, who=None):
            return {"thirst": 0.2}

    class _W2:
        class policy:
            backend = _B2()

    w, p = SBH.person_world(T_air=24.0)
    p["awake"] = True
    SBH.run(w, 20)
    for _ in range(12):
        w.bh_skip(p, 300.0, met=1.0)
    st, m = p["heat"]["stores"], p["heat"]["sheet"]["mass_kg"]
    while D.signals(st, m)["thirst"] < 0.1945:
        st["water_ml"] -= 0.05
    w.bh_skip(p, 30.0, met=1.0)                                     # the fold just before the question
    t0 = D.signals(st, m)["thirst"]
    assert 0.19 < t0 < 0.1999, t0
    (k, tag), = SB.watch_horizon(_W2(), p)
    assert tag == "need:thirst" and k >= 1
    w.bh_skip(p, k * SB.TICK_S, met=1.0)                            # the fold runs exactly to the stop
    assert D.signals(st, m)["thirst"] < 0.20, (t0, k, D.signals(st, m)["thirst"])
    t = 0.0
    while D.signals(st, m)["thirst"] < 0.20 and t < 600.0:
        w.bh_skip(p, 1.0, met=1.0)
        t += 1.0
    assert 0.0 < t < 600.0                                           # and the crossing is still ahead of the stop, within a few minutes at this rate
