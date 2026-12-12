"""E49 (reply 19 Q4): SORENESS, the felt acute pain of absorbed blows and falls. It rises with every joule absorbed (even below the bruise
threshold, where p["hurt"] waits), fades by one closed-form exponential read exactly at any tick, books no joule, and leaves hurt and burn alone."""
import math

import numpy as np

from src.voxel.materials import BODY, TICK_S
from src.voxel.physiology import SORE_TAU_S, soreness
from src.voxel.scenes import _person
from src.voxel.sim import STONE, World

FACE = 0.05 ** 2


def _body():
    w = World(30, 20, 40, voxel_cm=5)
    w.fill(0, 30, 0, 20, 0, 1, STONE)
    p = _person(w, 12, 10)
    c = w._bone_parts(p, ["right upper arm"])[0]
    return w, p, tuple(int(v) for v in c[np.argmax(c[:, 0])])


def test_a_BLOW_BELOW_THE_BRUISE_is_felt_and_does_not_touch_hurt_or_burn():
    w, p, cell = _body()
    e = 0.5 * BODY["bruise_kJm2"] * 1000.0 * FACE                       # half the bruise threshold of this contact
    w._blow(p, cell, e, FACE)
    assert p["hurt"] == 0.0 and p["burn"] == 0.0
    assert abs(soreness(p, w.tick) - e / BODY["hurt_J"]) < 1e-12


def test_a_BLOW_ABOVE_THE_BRUISE_is_felt_whole_and_hurt_takes_only_the_overage():
    w, p, cell = _body()
    b_hit = BODY["bruise_kJm2"] * 1000.0 * FACE
    w._blow(p, cell, 2.0 * b_hit, FACE)
    assert abs(p["hurt"] - b_hit / BODY["hurt_J"]) < 1e-12
    assert abs(soreness(p, w.tick) - 2.0 * b_hit / BODY["hurt_J"]) < 1e-12


def test_it_FADES_by_the_exact_closed_form_at_any_tick_and_across_a_fold():
    w, p, cell = _body()
    w._blow(p, cell, 25.0, FACE)
    v0, t0 = p["sore"]
    for dt_s in (0.0, 1.0, 3600.0, 86400.0, SORE_TAU_S, 5 * SORE_TAU_S):
        t = t0 + int(round(dt_s / TICK_S))
        assert abs(soreness(p, t) - v0 * math.exp(-(t - t0) * TICK_S / SORE_TAU_S)) < 1e-15
    # a fold moves only the tick: the same value as the real ticks would read, and the stored pair is untouched
    before = list(p["sore"])
    w.tick = t0 + int(round(3600.0 / TICK_S))
    assert p["sore"] == before
    assert abs(soreness(p, w.tick) - v0 * math.exp(-3600.0 / SORE_TAU_S)) < 1e-15
    assert abs(soreness(p, t0 + int(round(SORE_TAU_S / TICK_S))) - v0 / math.e) < 1e-6 * v0


def test_a_SECOND_BLOW_adds_to_what_is_left_and_the_sum_is_capped_at_one():
    w, p, cell = _body()
    w._blow(p, cell, 25.0, FACE)
    w.tick += int(round(86400.0 / TICK_S))
    left = soreness(p, w.tick)
    w._blow(p, cell, 25.0, FACE)
    assert abs(soreness(p, w.tick) - (left + 25.0 / BODY["hurt_J"])) < 1e-12
    for _ in range(200):
        w._blow(p, cell, 25.0, FACE)
    assert soreness(p, w.tick) <= 1.0


def test_it_books_no_joule_and_a_body_never_struck_reads_zero():
    w, p, cell = _body()
    assert soreness(p, w.tick) == 0.0 and "sore" not in p
    e0 = w.total_energy()
    w._sore(p, 40.0)
    assert w.total_energy() == e0


def test_a_LANDING_is_felt_below_the_bruise_too():
    w, p, cell = _body()
    w._injure_landing(p, 100.0, np.zeros((1, 3), np.int64), np.zeros(1, bool), 1, None)
    assert abs(soreness(p, w.tick) - 100.0 / BODY["hurt_J"]) < 1e-12 and p["hurt"] == 0.0


def test_the_safety_channel_reads_the_felt_pain_and_burn_through_the_inns_anchors():
    from src.voxel import mindlink
    f = lambda tick=0, **k: mindlink.body_feels(dict(heat={}, **k), tick)[1]
    assert f(sore=[0.0, 0]) == 0.0
    assert abs(f(sore=[BODY["faint_burn"], 0]) - 0.6) < 1e-12                       # as hurt at the faint line: the same anchors
    assert abs(f(sore=[0.052, 0]) - 0.052 * 3) < 1e-12
    assert abs(f(sore=[0.1, 0], burn=0.1) - 0.6) < 1e-12                            # burn adds, as before
    assert abs(f(hurt=0.1, sore=[0.02, 0], burn=0.0) - 0.3) < 1e-12                 # unhealed hurt is kept when soreness has faded below it
    late = int(round(SORE_TAU_S / TICK_S))
    assert f(tick=late, sore=[0.2, 0]) < f(tick=0, sore=[0.2, 0])                   # it fades with the tick
