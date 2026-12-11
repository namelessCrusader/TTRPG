"""E42: pre-absorptive satiety (library card responses/2026-12-10-mark1-satiety-kinetics.md), src/voxel/digestion.py.

Unit level: no World. Where behaviour is needed a TEST DRINKER or EATER with a stated rule acts on the stores (the
rule is the test's, not the engine's: no chooser lives in digestion.py). Tags: [P] physics / acceptance number of the
card, [F] a fact of the wiring or the closed forms. FITTED numbers (u) are named in each docstring.
"""
import copy
import math

import pytest

from src.voxel import digestion as D

M = 70.0
LOSS_ML_MIN = 0.9      # skin and breath water of a day awake in a warm room (u): 24 h leave a deficit of 1.7 percent of the mass


def _fasted_body(hours=24, loss=LOSS_ML_MIN, **kw):
    st = D.new_stores(M, 0.2, fed_kcal=0.0, **kw)
    for _ in range(int(hours * 60)):
        D.step(st, 60.0, 100.0, water_loss_ml=loss)
    return st


def _drink_hour(st, theta=0.03, sip=20.0, every=3, drain=False):
    """THE TEST DRINKER: a sip of `sip` mL every `every` seconds while the felt thirst is above `theta`, for an hour;
    `drain` pumps the stomach's liquid out after each second (Figaro and Mack's drained stomach). Returns the mL drunk, the
    mL drunk in the first 150 s, and a trace of (s, thirst, gut water mL, drunk mL)."""
    tot, first, trace = 0.0, 0.0, []
    for t in range(3600):
        if t % every == 0 and D.thirst(st) > theta:
            D.ingest(st, D.food("water", sip))
            tot += sip
        if drain:
            st["gut"] = [it for it in st["gut"] if not it["liquid"]]
        D.step(st, 1.0, 100.0, water_loss_ml=LOSS_ML_MIN / 60.0)
        if t == 149:
            first = tot
        if t in (0, 60, 150, 299, 599, 899):
            trace.append((t, D.thirst(st), D.gut_water_ml(st), tot))
    return tot, first, trace


@pytest.fixture(scope="module")
def deprived():
    return _fasted_body()


# ------------------------------------------------------------------ thirst: the constants and the shapes
def test_P_the_steady_felt_thirst_at_a_2_9_percent_deficit_is_the_cards_anchor_0_76():
    """S 0.5 -> 4.6 percent and the dry mouth a = 0.3 (relaxed, never swallowed): S(2.9) x 1.3 = 0.761. The card's human
    anchor is VAS 7.6 of 10 at a 2.9 percent deficit (Phillips). Fitted: the 4.6 (u), so that this number is met."""
    st = D.new_stores(M, 0.2)
    st["water_ml"] -= 0.029 * M * 1000.0
    assert D.thirst(st) == pytest.approx(0.76, abs=0.01)
    assert D.thirst(st) == pytest.approx(1.3 * (2.9 - 0.5) / (4.6 - 0.5))


def test_P_one_ml_per_kg_gives_40_percent_of_the_oral_credit_of_15_ml_per_kg():
    a, b = D.new_stores(M, 0.2), D.new_stores(M, 0.2)
    a["sw_ml"], b["sw_ml"] = 1.0 * M, 15.0 * M
    assert D.oral_credit_ml(a) / D.oral_credit_ml(b) == pytest.approx(0.4, rel=1e-9)
    b["sw_ml"] = 40.0 * M                                          # it saturates at 15 mL/kg
    assert D.oral_credit_ml(b) == pytest.approx(D.ORAL_MAX_ML_KG * M)


def test_F_oral_gain_is_a_per_person_dial_that_scales_the_credit_and_the_dry_mouth_reset():
    full = D.new_stores(M, 0.2)
    weak = D.new_stores(M, 0.2, oral_gain=0.5)
    for st in (full, weak):
        st["water_ml"] -= 0.03 * M * 1000.0
        D.ingest(st, D.food("water", 0.5 * M))                     # half a mL/kg
    assert D.oral_credit_ml(weak) == pytest.approx(0.5 * D.oral_credit_ml(full))
    assert weak["dry_cut"] == pytest.approx(0.25) and full["dry_cut"] == pytest.approx(0.5)
    big = D.new_stores(M, 0.2)
    D.ingest(big, D.food("water", 1.0 * M))
    assert big["dry_cut"] == pytest.approx(1.0)                    # a swallow of 1 mL/kg takes the dry mouth to 0


def test_F_a_hypertonic_drink_gives_the_oral_credit_but_no_gut_water_and_thirst_comes_back():
    """Juice (583 mOsm/L, over HYPO_HI) is swallowed (O) but is not W. Thirst falls at once and RISES AGAIN as the credit
    fades (a hypotonic drink of the same size would have been confirmed by the gut)."""
    def run(name):
        st = D.new_stores(M, 0.2)
        st["water_ml"] -= 0.03 * M * 1000.0
        t0 = D.thirst(st)
        D.ingest(st, D.food(name, 500.0))
        low = D.thirst(st)
        ts = []
        for _ in range(40):
            D.step(st, 30.0, 100.0)
            ts.append(D.thirst(st))
        return t0, low, ts, D.gut_water_ml(st)
    t0, low, ts, w = run("juice")
    assert D._hypotonic_fraction(D.food("juice", 500.0)) == 0.0 and D._hypotonic_fraction(D.food("water", 500.0)) == 1.0
    assert low < 0.5 * t0 and w < 1e-9 + 0.0 * ts[0]
    assert ts[-1] > ts[0] + 0.1                                     # not monotone: it rose again within 20 min
    tw0, loww, tsw, ww = run("water")
    assert ww > 0.0                                                 # the water is in the gut and counts as W
    assert tsw[-1] < ts[-1]                                   # and the gut keeps the same volume of water down better than juice does


# ------------------------------------------------------------------ thirst: Rolls' 24 h deprivation (acceptance)
def test_P_after_24_h_without_water_65_percent_of_the_hours_intake_comes_in_2_5_minutes_and_14_ml_per_kg_in_the_hour(deprived):
    """Rolls et al. 1980. The test drinker takes 20 mL every 3 s while thirst is over 0.03 (fitted: the 0.03 and the oral
    ceiling ORAL_MAX 14 mL/kg and tau 7.5 min (u) on this number). Measured: about 14.0 mL/kg, 0.69 of it in 150 s."""
    st = copy.deepcopy(deprived)
    assert 15.0 < D.deficit_ml(st) / M < 20.0                     # 1.7 percent of the body mass
    tot, first, _ = _drink_hour(st)
    assert 12.0 <= tot / M <= 16.0, tot / M
    assert 0.55 <= first / tot <= 0.80, first / tot


def test_P_felt_thirst_loses_half_its_rise_within_5_minutes_while_most_of_the_drink_is_in_the_gut(deprived):
    st = copy.deepcopy(deprived)
    rise = D.thirst(st)
    tot, _, tr = _drink_hour(st)
    at = {t: (th, w, d) for t, th, w, d in tr}
    th5, w5, d5 = at[299]
    assert th5 <= 0.5 * rise, (th5, rise)
    assert w5 > 0.5 * d5, (w5, d5)                                  # most of what was drunk is still in the stomach and the small gut


def test_P_with_the_stomachs_water_removed_the_hours_intake_is_several_times_normal(deprived):
    """Figaro and Mack (humans 1.56 times, monkeys 6.4): the unconfirmed oral credit fades with tau 7.5 min and the
    drinker goes on. Measured here: about 5.8 times (the card asks for several times)."""
    a, _, _ = _drink_hour(copy.deepcopy(deprived))
    b, _, _ = _drink_hour(copy.deepcopy(deprived), drain=True)
    assert b >= 3.0 * a, (a / M, b / M)


# ------------------------------------------------------------------ food
def _nutrient_drink_until_full(rate_ml_min, G_stop=0.5, name="milk"):
    """THE TEST DRINKER of the slow drink test: a mouthful every 30 s at `rate_ml_min`, stopped when the stomach's fullness G
    reaches `G_stop` (the 'completely full' rating, fitted: 0.5, under the discomfort line at 1)."""
    st = D.new_stores(M, 0.2, fed_kcal=0.0)
    for _ in range(12 * 60):
        D.step(st, 60.0, 85.0)
    tot = 0.0
    for t in range(0, 3 * 3600, 5):
        if t % 30 == 0:
            D.ingest(st, D.food(name, rate_ml_min / 2.0))
            tot += rate_ml_min / 2.0
        D.step(st, 5.0, 85.0)
        if D.gastric_fill(st) >= G_stop:
            return tot, t / 60.0
    return tot, None


def test_P_a_15_ml_per_min_nutrient_drink_stops_at_950_to_1000_ml():
    tot, mins = _nutrient_drink_until_full(15.0)
    assert 930.0 <= tot <= 1020.0, tot            # measured 982 mL at 65 min (the card: 1005 mL at 15 mL/min)


def _bread(kcal):
    return D.food("bread", kcal / (D.food_ge_kj(D.food("bread", 100.0)) / D.KJ_PER_KCAL) * 100.0)


def test_P_542_kcal_of_bread_empties_to_half_in_about_130_minutes():
    """Calbet and MacLean / Hunt: the card's measured 132 +- 8 min (its inference with a 2.5-3 kcal/min cap: 116-133). The
    cap 2.75 gives 124."""
    st = D.new_stores(M, 0.2)
    D.ingest(st, _bread(542.0))
    k0 = D.stomach_kcal(st)
    t = 0
    while D.stomach_kcal(st) > 0.5 * k0:
        D.step(st, 60.0, 90.0)
        t += 1
    assert 116 <= t <= 140, t


def test_P_fat_does_not_slow_the_cap_twice():
    """FAT_SLOWS lengthens the curve the cap then clips; once the cap binds (a 700 kcal fatty meal) it changes the half time
    by under 10 percent (Hunt, Calbet: the type of calorie matters little). It is unchanged, 0.6."""
    def t_half(fs):
        D.FAT_SLOWS = fs
        try:
            st = D.new_stores(M, 0.2)
            D.ingest(st, D.food("meat", 700.0 / (D.food_ge_kj(D.food("meat", 100.0)) / D.KJ_PER_KCAL) * 100.0))
            k0 = D.stomach_kcal(st)
            t = 0
            while D.stomach_kcal(st) > 0.5 * k0:
                D.step(st, 60.0, 90.0)
                t += 1
            return t
        finally:
            D.FAT_SLOWS = 0.6
    assert D.FAT_SLOWS == 0.6
    assert abs(t_half(0.6) / t_half(0.0) - 1.0) < 0.10


@pytest.mark.parametrize("share,target", [(0.075, 250), (0.16, 285), (0.33, 320)])
def test_P_a_liquid_meal_of_7_5_16_33_percent_of_the_days_energy_leads_to_the_next_meal_at_250_285_320_min(share, target):
    """Callahan. The daily energy is 2400 kcal (u). The body is at rest (85 W), due a meal (clock not depressed), and the next
    meal is when the felt hunger is back to 0.3. FITTED (u): the meal clock's tau 36 min, 7.8 kcal per unit of depression, its
    hunger 0.5 (three numbers on these three); measured 246 / 284 / 322 on a 2-minute grid."""
    st = D.new_stores(M, 0.2, fed_kcal=0.0)
    kcal = 2400.0 * share
    rec = D.food("milk", 100.0)
    rec = D.food("milk", 100.0 * kcal / (D.food_ge_kj(rec) / D.KJ_PER_KCAL))
    D.ingest(st, rec)
    low = False
    got = None
    for m in range(600):
        D.step(st, 60.0, 85.4, mass_kg=M)
        h = D.hunger(st)
        low = low or h < 0.25
        if low and h >= 0.3:
            got = m + 1
            break
    assert got is not None and abs(got - target) <= 20, (got, target)


def test_P_568_ml_of_water_just_before_a_meal_cuts_the_intake_about_20_to_25_percent():
    """THE TEST EATER: 7.5 g bites of stew every 15 s (a pace of 30 g/min, EAT_G_MIN) after a 12 h fast, ending the meal when the
    felt hunger is down to 0.2 (FITTED: this threshold; the cut is sensitive to the eater's rule: 17.8 percent at 0.15, 17 at
    0.1, 23.3 at 0.2). Measured at 0.2: about 23 percent (the card: about 23, 20-25)."""
    PACE = 30.0
    THETA = 0.2

    def meal(preload):
        st = D.new_stores(M, 0.2, fed_kcal=0.0)
        for _ in range(12 * 60):
            D.step(st, 60.0, 85.0)
        if preload:
            D.ingest(st, D.food("water", preload))
        for _ in range(6):
            D.step(st, 5.0, 85.0)
        kcal = 0.0
        for _ in range(240):
            if D.hunger(st) <= THETA:
                break
            r = D.food("stew", PACE * 15.0 / 60.0)
            D.ingest(st, r)
            kcal += D.food_ge_kj(r) / D.KJ_PER_KCAL
            for _ in range(3):
                D.step(st, 5.0, 85.0)
        return kcal
    base, pre = meal(0.0), meal(568.0)
    cut = 1.0 - pre / base
    assert 0.19 <= cut <= 0.27, (base, pre, cut)


def test_F_gastric_discomfort_is_a_felt_signal_not_a_gate():
    """G above 1 shows in signals() as `discomfort`; nothing in digestion refuses a mouthful."""
    st = D.new_stores(M, 0.2)
    assert D.signals(st)["discomfort"] == 0.0
    for _ in range(6):
        D.ingest(st, D.food("water", 300.0))                        # every mouthful is taken
    D.step(st, 1.0, 85.0)
    sig = D.signals(st)
    assert D.gastric_fill(st) > 1.0 and 0.0 < sig["discomfort"] <= 1.0
    assert D.stomach_ml(st) > 1700.0


def test_F_a_meal_no_longer_zeroes_the_clock_of_the_old_idle_term():
    """The old `ingest` set t_empty_s to 0, so any bite took up to 0.3 off the hunger. Now a bite changes the felt hunger only by
    what the stomach, the mouth and the meal clock say: a 5 g bite of bread moves it by under 0.05."""
    st = D.new_stores(M, 0.2, fed_kcal=0.0)
    for _ in range(12 * 60):
        D.step(st, 60.0, 85.0)
    h0 = D.hunger(st)
    t_empty = st["t_empty_s"]
    D.ingest(st, D.food("bread", 5.0))
    assert st["t_empty_s"] == t_empty
    assert abs(D.hunger(st) - h0) < 0.05


# ------------------------------------------------------------------ step over a long dt equals many short ones
def _scenario():
    st = D.new_stores(M, 0.2, fed_kcal=0.0)
    st["water_ml"] -= 0.02 * M * 1000.0
    D.ingest(st, D.food("water", 400.0))
    D.ingest(st, D.food("bread", 150.0))
    D.ingest(st, D.food("milk", 200.0))
    D.ingest(st, D.food("juice", 150.0))
    return st


@pytest.mark.parametrize("hours", [0.5, 2.0])
def test_F_one_300_s_step_equals_300_steps_of_1_s_for_the_new_states_and_the_signals(hours):
    """The closed forms (the swallow, the dry mouth, the mouth's food term, the meal clock) are exact: 1e-9. The
    states that follow the stomach's own emptying (the accommodation, the duodenal rate, the water in the gut, the volume)
    agree within 1 percent (measured 0.05 to 0.5 percent) and the signals within 0.005 (measured 0.002), 300 s steps against
    1 s steps, over half an hour and two hours; the small gut's absorption takes the inflow of the step as spread over it
    (`_left`), which is what keeps a 4.5-minute half time exact at a 5-minute step."""
    a, b = _scenario(), _scenario()
    n = int(hours * 3600 / 300)
    for _ in range(n):
        D.step(a, 300.0, 100.0)
        for _ in range(300):
            D.step(b, 1.0, 100.0)
    for k in ("sw_ml", "dry_cut"):
        assert a[k] == pytest.approx(b[k], rel=1e-9, abs=1e-12)
    for x, y in zip(a["clk"], b["clk"]):
        assert x == pytest.approx(y, rel=1e-9, abs=1e-12)
    assert set(a["oral_food"]) == set(b["oral_food"])
    for k in a["oral_food"]:
        assert a["oral_food"][k] == pytest.approx(b["oral_food"][k], rel=1e-9)
    for k in ("acc_ml", "duo_kcal_min"):
        assert a[k] == pytest.approx(b[k], rel=0.01, abs=0.05), (k, a[k], b[k])
    assert D.gut_water_ml(a) == pytest.approx(D.gut_water_ml(b), rel=0.01, abs=0.1)
    assert D.stomach_ml(a) == pytest.approx(D.stomach_ml(b), rel=0.01, abs=0.5)
    sa, sb = D.signals(a, M), D.signals(b, M)
    for k in sa:
        assert sa[k] == pytest.approx(sb[k], abs=0.005), (k, sa[k], sb[k])


def test_F_the_nutrient_liquids_fast_start_ends_at_12_minutes_inside_a_long_step():
    """A step that spans the end of the 12-minute window is split there: one 1500 s step and 1500 steps of 1 s leave the same
    stomach within 2 percent of the kcal."""
    def go(dt):
        st = D.new_stores(M, 0.2)
        D.ingest(st, D.food("milk", 700.0))
        for _ in range(int(1500 / dt)):
            D.step(st, dt, 90.0)
        return D.stomach_kcal(st), st["nl_s"]
    k1, n1 = go(1500.0)
    k2, n2 = go(1.0)
    assert n1 == n2 == 0.0
    assert k1 == pytest.approx(k2, rel=0.02)
    assert k1 > 0.0


# ------------------------------------------------------------------ the watchpoints see a non-monotone thirst
def test_F_the_fold_watchpoint_catches_a_thirst_that_rises_back_after_a_drink():
    """slowbody.watch_horizon projects the stores on a copy and tags the first time a need is at its level again; thirst is
    no longer monotone (a hypertonic drink, a fading oral credit), so a body that drank and fell under the level is still
    watched, and the projection finds the rise."""
    from src.voxel import slowbody as SB

    st = D.new_stores(M, 0.2)
    st["water_ml"] -= 0.035 * M * 1000.0
    assert D.thirst(st) > 0.9
    D.ingest(st, D.food("juice", 500.0))
    assert D.thirst(st) < 0.6

    class _Be:
        def watch_levels(self, who=None):
            return {"thirst": 0.6, "hunger": 0.6}

    class _Pol:
        backend = _Be()

    class _W:
        policy = _Pol()

    p = {"asleep": False, "awake": True, "pid": "0",
         "heat": {"stores": st, "sheet": {"mass_kg": M}, "last": {"dt": 1.0, "P_total_w": 85.0}}}
    hz = SB.watch_horizon(_W(), p)
    assert hz and hz[0][1] == "need:thirst"
    assert hz[0][0] * SB.TICK_S < 40.0 * 60.0                        # inside the oral credit's fade, not hours away
