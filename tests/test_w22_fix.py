"""w22 fix, N30 / open point 4: the fold's thirst forecast ran at the wrong rate. `slowbody.watch_horizon` projected the stores at the water and burn of
`h["last"]`, which only the TICKS write: after a fold (`bh_skip` leaves it alone) it was the last ticked second's, so the projection's thirst could run slow or
fast by a factor and a fold could pass a crossing. Both laws now write `h["watch_rate"]` (the water through sweat, the skin's diffusion and the breath, and the
demand asked of the stores, per second, as each law booked it) and the projection reads that.

    PYTHONHASHSEED=0 PYTHONPATH=. python3 -m pytest tests/test_w22_fix.py
"""
import copy

import pytest

from src.voxel import digestion as DG, scenes_bodyheat as SB, slowbody as SBD

LEVEL = 0.2


class _Be:
    def watch_levels(self, who=None):
        return {"thirst": LEVEL}


class _Pol:
    backend = _Be()


class _W:
    policy = _Pol()


def _rested():
    """A resting body in a still room, the compact law run 1 h so its transients are gone, then thirsty to 0.185."""
    w, p = SB.person_world(T_air=24.0)
    p["awake"] = True
    SB.run(w, 20)
    for _ in range(12):
        w.bh_skip(p, 300.0, met=1.0)
    st, m = p["heat"]["stores"], p["heat"]["sheet"]["mass_kg"]
    while DG.signals(st, m)["thirst"] < 0.185:
        st["water_ml"] -= 1.0
    return w, p


def _true_crossing_s(w, p, step=30.0, cap=40000.0):
    st, m = p["heat"]["stores"], p["heat"]["sheet"]["mass_kg"]
    t = 0.0
    while DG.signals(st, m)["thirst"] < LEVEL and t < cap:
        w.bh_skip(p, step, met=1.0)
        t += step
    return t


def test_both_laws_write_the_rate_they_took():
    w, p = SB.person_world(T_air=24.0)
    h = p["heat"]
    SB.run(w, 5)
    a = dict(h["watch_rate"])                       # the ticks'
    assert a["water_g_s"] > 0.0 and a["P_w"] > 0.0
    out = w.bh_skip(p, 300.0, met=1.0)
    b = h["watch_rate"]                             # the skip's: what the law booked in the step, per second
    assert b["water_g_s"] == pytest.approx((out["sweat_g"] + out["diffuse_g"] + out["breath_water_g"]) / 300.0, rel=1e-12)
    assert b["P_w"] == pytest.approx((out["metabolic_J"] + out["unmet_J"]) / 300.0, rel=1e-12)
    assert b["water_g_s"] == pytest.approx(a["water_g_s"], rel=0.25) and b["P_w"] == pytest.approx(a["P_w"], rel=0.25)   # the same body, the same order


def test_the_forecast_crossing_is_the_bodys_within_five_percent_and_never_late():
    """The forecast stop is WATCH_MARGIN of the way to the last fine step before the crossing, so stop / margin is the crossing the projection saw. The body's
    own crossing is the compact law played to it. Tolerance: 5 percent (the projection is one constant rate over a rate the body law keeps relaxing)."""
    w, p = _rested()
    (k, tag), = SBD.watch_horizon(_W(), p)
    assert tag == "need:thirst"
    seen = k * SBD.TICK_S / SBD.WATCH_MARGIN
    true = _true_crossing_s(w, p)
    assert 0.0 < true < 40000.0
    assert k * SBD.TICK_S < true, (k * SBD.TICK_S, true)        # never late
    assert seen == pytest.approx(true, rel=0.05), (seen, true)


def test_a_stale_last_second_no_longer_moves_the_forecast():
    """A body that ran hard in its last ticked second and has been folded since: `last` holds the burst, the rate record holds the fold. The forecast must read
    the fold (it was 1.4 to 2.4 times off)."""
    w, p = _rested()
    clean = SBD.watch_horizon(_W(), p)
    h = p["heat"]
    h["last"] = dict(h.get("last") or {}, P_total_w=400.0, sweat_g=0.5, latent_J=800.0, breath_lat_J=50.0, dt=1.0)
    assert SBD.watch_horizon(_W(), p) == clean
    del h["watch_rate"]                              # a body no law has stepped yet: the old estimate (from `last`) is all there is
    assert SBD.watch_horizon(_W(), p) != clean
