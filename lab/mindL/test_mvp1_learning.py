"""MVP-1 slice 5 tests: learning ON in the adapter (the B3U update rules for what the adapter reads), built by hand, no world, no model.

    PYTHONHASHSEED=0 PYTHONPATH=. lab/.venv/bin/python -m lab.mindL.test_mvp1_learning
"""
from __future__ import annotations

import inspect
import os

import numpy as np

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

from lab.mindL import reader
from lab.mindL import seam_adapter as SA
from lab.mindL.drives2 import IE, IT, watch_weight
from lab.mindL.test_seam_adapter import menu, opt, req
from src.mind.api import SelfState
from src.mind.seam import Seam, Seen

M3 = menu(opt("drink", "drink from the jug"), opt("wait", "wait"), opt("pick_lock", "pick the lock"))


def body(th, hu=0.1):
    return (("hunger", hu), ("thirst", th))


def play(h, n, th=0.7, seed_tick=0, relief=0.5, rise=0.04, who="A"):
    """Drive a household for n decisions in a toy world: a drink takes `relief` off the thirst, anything else lets it rise by `rise`.
    Returns the thirst trace and the picks."""
    tick, trace, picks = [seed_tick], [], []
    h.clock = lambda: tick[0]
    s = Seam(h)
    for i in range(n):
        seen = Seen(M3, SelfState(who), body(th))
        r = req(M3, f"r{i}", who)
        s.see(r.id, seen)
        s.submit(r)
        d = s.poll(r.id)
        o = M3.options[d.pick]
        picks.append(o.verb)
        th = max(0.0, th - relief) if o.verb == "drink" else min(1.0, th + rise)
        trace.append(th)
        tick[0] += 12000                                       # 300 s
    return trace, picks


def test_reward_is_the_drop_of_the_drive_and_never_written_per_act():
    a = SA.Learner("A")
    need0 = np.zeros(a.D.ND)
    need0[IT] = 0.8
    need1 = need0.copy()
    need1[IT] = 0.3
    rewards = []
    for verb_i in (0, 1):                                      # two different acts, the same change of need: the same reward
        a2 = SA.Learner("A")
        seen = Seen(M3, SelfState("A"), body(0.8))
        T, p, need = a2.probs(seen)
        a2.open_step(p, verb_i, need, 0.0)
        rewards.append(a2.close_step(need1, 288.0)["r"])
    assert abs(rewards[0] - rewards[1]) < 1e-15 and rewards[0] > 0
    assert abs(rewards[0] - (a.D.D("peasant", need0) - a.D.D("peasant", need1))) < 1e-12
    # the code path takes need vectors and the time, nothing about the act's worth
    assert list(inspect.signature(SA.Learner.close_step).parameters) == ["self", "need1", "t1", "terminal"]
    src = inspect.getsource(SA.Learner.close_step)
    assert "reward(" in src and "verb" not in src.replace("verbs", "")


def test_the_update_is_the_b3u_rule_by_hand():
    a = SA.Learner("A")
    seen = Seen(M3, SelfState("A"), body(0.8))
    T, p, need = a.probs(seen)
    rows, menu_, pos, _ = a.encode(seen)
    a.open_step(p, 0, need, 0.0)                               # picks drink
    M0, W0, U0, c0 = a.mind.wm.M.copy(), a.mind.ac.W.copy(), a.mind.ac.U.copy(), a.mind.ac.c.copy()
    need1 = need.copy()
    need1[IT] = 0.3
    z, v = menu_.Z[0], menu_.v[0]
    d = a.close_step(need1, 288.0)
    # world model: delta rule, lr 0.2, no prior (n0 = 0)
    err = need1 - need - M0[v] @ z
    want = M0[v] + 0.2 * np.outer(err, z) / (z @ z)
    assert np.allclose(a.mind.wm.M[v], want, atol=1e-15) and (np.delete(a.mind.wm.M, v, axis=0) == np.delete(M0, v, axis=0)).all()
    # critic and actor: TD(0), dt = 1 turn
    s0, s1 = a.state_vec(need), a.state_vec(need1)
    r = a.D.D("peasant", need) - a.D.D("peasant", need1)
    delta = r + 0.98 ** 1 * (c0 @ s1) - c0 @ s0
    assert abs(d["delta"] - delta) < 1e-12 and d["dt"] == 1 and not d["terminal"]
    assert np.allclose(a.mind.ac.c, c0 + 0.1 * delta * s0 / (s0 @ s0), atol=1e-15)
    lr = 0.01 * delta
    pi = np.asarray(p)[pos]
    W = W0.copy()
    np.add.at(W, menu_.v, -lr * pi[:, None] * menu_.Z)
    W[menu_.v[0]] += lr * menu_.Z[0]
    assert np.allclose(a.mind.ac.W, W, atol=1e-14)
    U = U0.copy()
    np.add.at(U, (menu_.v, menu_.t), -lr * pi)
    U[menu_.v[0], menu_.t[0]] += lr
    assert np.allclose(a.mind.ac.U, U, atol=1e-14)


def test_learning_raises_the_drink_weight_for_thirst_and_the_fresh_mind_learns_to_drink():
    h = SA.Household(seed=3, learn=True, clock=lambda: 0)
    play(h, 3)                                                 # make the agent
    ag = h.agent("A")
    vi, ti = reader.VI["drink"], ag.D.DRIVES.index("thirst")
    col = 1 + reader.NK + ti
    seen = Seen(M3, SelfState("A"), body(0.7))
    rows, mn, pos, need = ag.encode(seen)
    pred0, w0 = float(ag.mind.wm.predict(mn)[0, ti]), float(ag.mind.ac.W[vi, col])
    trace, picks = play(h, 400)
    rows, mn, pos, need = ag.encode(seen)
    pred1, w1 = float(ag.mind.wm.predict(mn)[0, ti]), float(ag.mind.ac.W[vi, col])
    assert pred1 < pred0 - 0.1, (pred0, pred1)                 # a drink is predicted to lower thirst (the model learned it)
    assert w1 > w0 + 1e-4, (w0, w1)                            # and the actor's weight of "drink" on the thirst column rose from its start
    assert ag.mind.wm.cnt[vi] > 5 and ag.learned > 300
    # the weights moved in the fresh body and the choice follows: late picks drink when thirsty
    late = picks[-100:]
    assert late.count("drink") >= 10 and sum(1 for t in trace[-100:] if t > 0.6) < 60, (late.count("drink"), trace[-20:])
    assert h.model_calls == 0
    assert all(x["kind"] in ("pick", "learn") for x in h.log) and any(x["kind"] == "learn" for x in h.log)


def test_carried_weights_change_too_and_unmapped_picks_do_not_write_the_model():
    h0 = SA.Household(seed=1, learn=True, clock=lambda: 0)
    ag = h0.agent("A")
    ag.mind.wm.M[reader.VI["drink"], ag.D.DRIVES.index("thirst"), 0] = -0.3
    blob = h0.save()
    h = SA.Household(seed=1, blobs=blob, learn=True, clock=lambda: 0)
    play(h, 1)
    before = h.agent("A").mind.wm.M.copy(), h.agent("A").mind.ac.W.copy()
    play(h, 60)
    ag = h.agent("A")
    assert not np.array_equal(ag.mind.wm.M, before[0]) and not np.array_equal(ag.mind.ac.W, before[1])
    # an unmapped pick (pick_lock has no row): critic only
    a = SA.Learner("B")
    seen = Seen(M3, SelfState("B"), body(0.5))
    T, p, need = a.probs(seen)
    a.open_step(p, 2, need, 0.0)
    M0 = a.mind.wm.M.copy()
    d = a.close_step(need, 288.0)
    assert d["mapped"] is False and np.array_equal(a.mind.wm.M, M0)


def test_the_step_closes_at_the_next_decision_before_it_scores_and_a_death_is_terminal():
    h = SA.Household(seed=2, learn=True, clock=lambda: 0)
    play(h, 4)
    kinds = [x["kind"] for x in h.log]
    assert kinds[:2] == ["pick", "learn"] and kinds == ["pick"] + ["learn", "pick"] * 3, kinds       # learn, then pick, from the second decision on
    n = len(h.log)
    d = h.finish("A", body(0.9))
    assert d["terminal"] and d["kind"] == "learn" and len(h.log) == n + 1 and h.agent("A").step is None
    assert h.finish("A") is None                               # nothing open
    # terminal: delta = r - V(s) (no next value)
    a = SA.Learner("C")
    seen = Seen(M3, SelfState("C"), body(0.8))
    T, p, need = a.probs(seen)
    a.open_step(p, 1, need, 0.0)
    a.mind.ac.c[:] = 1.0
    st = a.step
    V = float(a.mind.ac.c @ st["s"])
    d = a.close_step(need, 288.0, terminal=True)
    assert d["terminal"] and abs(d["delta"] - (d["r"] - V)) < 1e-12


def test_dt_is_inn_turns_and_at_least_one():
    a = SA.Learner("A")
    seen = Seen(M3, SelfState("A"), body(0.8))
    T, p, need = a.probs(seen)
    a.open_step(p, 1, need, 0.0)
    assert a.close_step(need, 10.0)["dt"] == 1
    a.open_step(p, 1, need, 0.0)
    assert a.close_step(need, 288.0 * 7)["dt"] == 7


def test_watch_icpt_writes_the_intercept_only_at_the_adult_watch_weight():
    a = SA.Learner("A")
    vi = reader.VI["drink"]
    s0, s1 = {"hunger": 0.2, "thirst": 0.8}, {"hunger": 0.2, "thirst": 0.4}
    M0 = a.mind.wm.M.copy()
    assert a.watch("drink", s0, s1) and a.mind.watched == 1
    M = a.mind.wm.M
    wt = watch_weight(SA.ADULT_AGE)
    assert abs(wt - 0.22) < 1e-12
    assert abs(M[vi, IT, 0] - 0.2 * wt * (-0.4)) < 1e-12 and abs(M[vi, IE, 0]) < 1e-15            # lr 0.2 x weight x the watched change; hunger did not change
    assert (M[vi][:, 1:] == M0[vi][:, 1:]).all()               # watch_icpt: no weight on the (noisy) reading, the intercept only
    assert (np.delete(M, vi, axis=0) == np.delete(M0, vi, axis=0)).all()
    assert a.mind.cfg["watch_icpt"]
    assert not a.watch("pick lock", s0, s1)                    # a verb the reader has no row for teaches nothing


def test_observe_others_needs_exactly_one_act_and_a_recent_reading():
    a = SA.Learner("A")
    s0, s1 = {"hunger": 0.2, "thirst": 0.8}, {"hunger": 0.2, "thirst": 0.3}
    a.observe_others({"B": s0}, {}, 0.0)                       # first reading: nothing to compare
    assert a.watched_n == 0
    a.observe_others({"B": s1}, {"B": ["drink", "drink"]}, 300.0)          # two acts in the interval: not a clean credit
    assert a.watched_n == 0
    a.observe_others({"B": s0}, {"B": ["drink"]}, 600.0)
    assert a.watched_n == 1
    a.observe_others({"B": s1}, {"B": ["drink"]}, 600.0 + 288.0 * 41)      # the last reading is older than 40 turns
    assert a.watched_n == 1
    a.observe_others({"B": s1}, {"B": ["drink"]}, 600.0 + 288.0 * 41 + 300)   # fresh again
    assert a.watched_n == 2


def test_reading_repeats_and_is_noisy_but_clipped():
    st = {"hunger": 0.5, "thirst": 0.99}
    r1, r2 = SA.reading(1, 100, "A", "B", st), SA.reading(1, 100, "A", "B", st)
    assert r1 == r2 and all(0.0 <= v <= 1.0 for v in r1.values()) and r1 != SA.reading(1, 101, "A", "B", st)


def test_day_end_replay_runs_and_clears_the_days_steps():
    h = SA.Household(seed=4, learn=True, clock=lambda: 0)
    play(h, 30)
    ag = h.agent("A")
    assert len(ag.mind.ep.tonight) >= 10
    W0 = ag.mind.ac.W.copy()
    h.night_end()
    assert ag.mind.ep.tonight == [] and not np.array_equal(ag.mind.ac.W, W0)


def test_learning_off_changes_nothing_and_logs_no_learn():
    h = SA.Household(seed=5)
    s = Seam(h)
    seen = Seen(M3, SelfState("A"), body(0.9))
    for i in range(5):
        r = req(M3, f"r{i}")
        s.see(r.id, seen)
        s.submit(r)
        s.poll(r.id)
    ag = h.agent("A")
    assert all(x["kind"] == "pick" for x in h.log) and not ag.mind.wm.M.any() and not ag.mind.ac.W.any() and ag.step is None


def test_the_b3u_option_set_is_unchanged_by_learning():
    from lab.mindL import b3u
    a = SA.Learner("A")
    assert {k: b3u.CFG[k] for k in SA.B3U_CFG} == SA.B3U_CFG and a.mind.cfg["watch_icpt"] and a.mind.cfg["f4_k"] == 0.0 and not a.mind.cfg["traces"] and not a.mind.cfg["rw"]


# ------------------------------------------------------------------ w18 (reply 18 Q2): one learnable scalar per unmapped verb
M4 = menu(opt("drink", "drink from the jug"), opt("wait", "wait"), opt("kick_in", "kick the door in"), opt("shout_fire", "shout fire"),
          opt("kick_in", "kick the door in again"))


class Tick:
    """A picklable clock (a lambda cannot be pickled)."""

    def __init__(self):
        self.t = 0

    def __call__(self):
        return self.t


def test_unmapped_verbs_start_at_zero_one_scalar_each_and_score_in_the_actor_term():
    a = SA.Learner("A")
    seen = Seen(M4, SelfState("A"), body(0.5))
    T, p, need = a.probs(seen)
    assert a.uw == {} and T["actor"][2] == T["actor"][3] == T["actor"][4] == 0.0       # starts at 0
    a.uw["kick_in"], a.uw["shout_fire"] = 0.7, -0.4                                   # two different verbs, two different scalars
    T, p, need = a.probs(seen)
    assert T["actor"][2] == 0.7 and T["actor"][4] == 0.7 and T["actor"][3] == -0.4     # both kick_in options read the verb's one scalar
    assert T["world"][2] == T["world"][3] == 0.0                                       # no row, so no world-model term
    assert abs(sum(p) - 1.0) < 1e-12 and p[2] > p[1] > p[3]                            # it is in pi (the softmax over the whole menu)


def test_an_unmapped_scalar_moves_under_a_negative_delta_by_the_td_actor_rule():
    a = SA.Learner("A")
    seen = Seen(M4, SelfState("A"), body(0.5))
    T, p, need = a.probs(seen)
    a.open_step(p, 2, need, 0.0)                                                      # picks the first kick_in
    st = a.step
    need1 = need.copy()
    need1[a.D.DRIVES.index("safety")] = 0.6                                           # it got hurt: the drive rose, so the reward is negative
    d = a.close_step(need1, 288.0)
    assert d["delta"] < 0 and d["mapped"] is False
    lr = a.mind.ac.lr_a * d["delta"]
    pk, ps = float(p[2]) + float(p[4]), float(p[3])
    assert abs(a.uw["kick_in"] - lr * (1.0 - pk)) < 1e-15 and abs(a.uw["shout_fire"] - lr * (0.0 - ps)) < 1e-15
    assert a.uw["kick_in"] < 0 < a.uw["shout_fire"]                                  # the picked verb falls, the other unmapped verb rises (it lost probability mass)
    T2, p2, _ = a.probs(seen)
    assert T2["actor"][2] < 0.0 and p2[2] < p[2]                                      # and the pick is less likely next time
    # a negative delta a hundred times drives the scalar down and the verb nearly out of the menu
    for _ in range(300):
        T, p, need = a.probs(seen)
        a.open_step(p, 2, need, 0.0)
        a.close_step(need1, 288.0)
    T, p, _ = a.probs(seen)
    assert a.uw["kick_in"] < -0.05 and p[2] < 0.1


def test_a_pick_of_a_mapped_option_leaves_the_mapped_rule_as_it_was_and_moves_only_the_unmapped_by_minus_lr_delta_pi():
    a, b = SA.Learner("A"), SA.Learner("A")
    seen = Seen(M4, SelfState("A"), body(0.7))
    outs = []
    for x in (a, b):
        T, p, need = x.probs(seen)
        x.open_step(p, 0, need, 0.0)
        need1 = need.copy()
        need1[IT] = 0.2
        x.close_step(need1, 288.0)
        outs.append((p, need, need1))
    p, need, need1 = outs[0]
    # the mapped tables are what ActorCritic.actor_update alone writes (the rule of before)
    ref = SA.Learner("A")
    T, p0, need0 = ref.probs(seen)
    rows, menu_, pos, _ = ref.encode(seen)
    ref.open_step(p0, 0, need0, 0.0)
    st = ref.step
    s1 = ref.state_vec(need1)
    delta = ref.mind.ac.delta(ref.D.reward(st["E"], float(ref.D.D(ref.kind, need1))), st["s"], s1, 1, False)
    ref.mind.ac.actor_update(st["menu"], st["a"], st["pi"], delta)
    ref.step = None
    ac = a.mind.ac
    # `a` also moved the critic first, which does not touch W and U
    assert np.array_equal(ac.W, ref.mind.ac.W) and np.array_equal(ac.U, ref.mind.ac.U)
    lr = ac.lr_a * delta
    assert abs(a.uw["kick_in"] - lr * (0.0 - (float(p[2]) + float(p[4])))) < 1e-15 and abs(a.uw["shout_fire"] - lr * (0.0 - float(p[3]))) < 1e-15
    assert a.uw == b.uw


def test_a_menu_with_no_unmapped_option_keeps_a_uw_empty_and_replay_is_mind_replay_to_the_bit():
    M2 = menu(opt("drink", "drink from the jug"), opt("wait", "wait"))
    h = SA.Household(seed=6, learn=True, clock=lambda: 0)
    tick, th = [0], 0.7
    h.clock = lambda: tick[0]
    s = Seam(h)
    for i in range(40):
        seen = Seen(M2, SelfState("A"), body(th))
        r = req(M2, f"r{i}", "A")
        s.see(r.id, seen)
        s.submit(r)
        th = max(0.0, th - 0.4) if M2.options[s.poll(r.id).pick].verb == "drink" else min(1.0, th + 0.05)
        tick[0] += 12000
    ag = h.agent("A")
    assert ag.uw == {} and len(ag.mind.ep.tonight) >= 10
    import copy
    twin = copy.deepcopy(ag.mind)
    twin.ep.tonight = [t[:10] for t in twin.ep.tonight]                              # Mind.replay's own step form
    twin.replay()
    ag.replay()
    for k in ("W", "U", "c"):
        assert np.array_equal(getattr(ag.mind.ac, k), getattr(twin.ac, k)), k


def test_the_unmapped_scalars_are_replayed_and_kept_in_the_day_record():
    h = SA.Household(seed=7, learn=True, clock=Tick())
    s = Seam(h)
    for i in range(60):
        th = 0.2 + 0.07 * ((i * 7) % 10)                                                  # the need moves, so the reward is not 0
        seen = Seen(M4, SelfState("A"), body(th))
        r = req(M4, f"r{i}", "A")
        s.see(r.id, seen)
        s.submit(r)
        s.poll(r.id)
        h.clock.t += 12000
    ag = h.agent("A")
    assert set(ag.uw) >= {"kick_in", "shout_fire"} and any(v != 0.0 for v in ag.uw.values())
    before = dict(ag.uw)
    h.night_end()
    assert ag.uw != before and ag.mind.ep.tonight == []                                  # the night's replay moved the scalars too
    from lab.mindL import mvp1_run as RUN
    import types
    run = RUN.Run(7, "carried", 288)
    run.household, run.probe = h, types.SimpleNamespace(names={"A": "A"})
    w = run.weights()["A"]
    assert w["unmapped_w"] == {k: float(v) for k, v in sorted(ag.uw.items())} and w["unmapped"]["kick_in"] > 0


def test_resume_is_bit_identical_with_the_scalars_in_the_checkpoint():
    import pickle

    def run(h, lo, hi):
        s = Seam(h)
        for i in range(lo, hi):
            seen = Seen(M4, SelfState("A"), body(0.3 + 0.01 * (i % 40)))
            r = req(M4, f"r{i}", "A")
            s.see(r.id, seen)
            s.submit(r)
            s.poll(r.id)
            h.clock.t += 12000
    h1 = SA.Household(seed=8, learn=True, clock=Tick())
    run(h1, 0, 30)
    h2 = pickle.loads(pickle.dumps(h1))
    run(h1, 30, 60)
    run(h2, 30, 60)
    a1, a2 = h1.agent("A"), h2.agent("A")
    assert a1.uw == a2.uw and a1.uw and np.array_equal(a1.mind.ac.W, a2.mind.ac.W) and np.array_equal(a1.mind.ac.U, a2.mind.ac.U)
    assert h1.log == h2.log                                                          # every pick and every learning step, bit for bit


def test_the_safety_and_rest_channels_land_in_the_b3u_drive_channels_and_the_reward_is_unchanged():
    a = SA.Learner("A")
    seen = Seen(M3, SelfState("A"), (("hunger", 0.1), ("rest", 0.35), ("safety", 0.6), ("thirst", 0.2)))
    need = a.needs(seen)
    names = list(a.D.DRIVES)
    assert need[names.index("safety")] == 0.6 and need[names.index("rest")] == 0.35 and need[names.index("thirst")] == 0.2 and need[names.index("energy")] == 0.1
    assert a.coarse == 0
    need1 = need.copy()
    need1[names.index("safety")] = 0.1
    assert abs(a.D.reward(float(a.D.D("peasant", need)), float(a.D.D("peasant", need1))) - (a.D.D("peasant", need) - a.D.D("peasant", need1))) < 1e-15
    assert a.D.D("peasant", need) > a.D.D("peasant", need1) >= 0.0                     # getting safe is a relief, as in the inn


if __name__ == "__main__":
    n = 0
    for k, f in sorted(globals().items()):
        if k.startswith("test_"):
            f()
            n += 1
            print("ok", k)
    print(n, "passed")
