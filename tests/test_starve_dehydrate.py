"""E38 (wave 16): the consequences of dehydration and starvation, from the research library's carded answer
(responses/2026-12-06-mark1-dehydration-starvation.md), which REPLACES the reviewer's provisional thresholds
(they made bodies faint where real people were awake).

  * dehydration is on percent of TOTAL BODY WATER: 1 to 5, 0.8 at 10, 0.55 (the faint) at 17, 0 at 25;
  * impairment is CAPACITY (exertion), not fit: aerobic capacity from 2 percent of body mass, by skin
    temperature; starvation takes strength about p and endurance about p^3.5;
  * starvation death at the protein left p_death (per person, about 0.67) or lipid under 1 kg;
  * the digestion fixes: Dulloo's P, a liver glycogen pool, expenditure falls, solute-driven urine,
    tissue water freed as the stores burn, hypoglycaemia on glucose plus ketones.
Tags: test_u_* = a number from the library's answer (cited in digestion.py); untagged = arithmetic.
"""
import copy

import pytest

from src.voxel import digestion as D
from src.voxel import exertion as EX
from src.voxel import tissue as TI
from src.voxel.bodyworld import BodyWorld
from src.voxel.scenes import _person, _Wants
from src.voxel.sim import STONE


def _st(mass=70.0, fat=0.14, **kw):
    return D.new_stores(mass, fat, **kw)


def _dry(st, tbw_pct):
    st["water_ml"] = st["water_ref_ml"] - tbw_pct / 100.0 * st["water0_ml"]
    return st


# ------------------------------------------------------------ dehydration ---
@pytest.mark.parametrize("pct,fit", [(0.0, 1.0), (5.0, 1.0), (10.0, 0.8), (17.0, 0.55), (25.0, 0.0)])
def test_u_fit_water_on_percent_of_total_body_water(pct, fit):
    assert D.fit_water(_dry(_st(), pct)) == pytest.approx(fit, abs=1e-9)


def test_u_the_faint_comes_at_17_percent_of_tbw_not_7_percent_of_body_mass():
    """The reviewer's curve fainted a body at 7.1 percent of body mass; the library's does not until
    17 percent of TBW (10 percent of a man's mass), and death is 25 percent of TBW: 15 percent of mass."""
    st = _dry(_st(), 12.0)
    assert D.deficit_pct(st) == pytest.approx(0.6 * 12.0, rel=1e-6)          # 7.2 percent of mass
    assert D.fit_water(st) > 0.7                                              # awake (faint_o2 is 0.55)
    assert D.deficit_pct(_dry(_st(), 25.0)) == pytest.approx(15.0, rel=1e-6)  # a man, 15 percent of mass


def test_the_frailty_dial_moves_the_death_line_in_without_a_flag():
    st = _dry(_st(), 15.0)
    assert D.fit_water(st) > 0.0
    st["tbw_death_pct"] = 15.0                                                # the frail (library: near 15)
    assert D.fit_water(st) == 0.0


def test_the_water_fit_does_not_touch_strength_and_costs_aerobic_capacity_only_from_2_percent_of_mass():
    st = _st()
    st["water_ml"] -= 0.015 * 70000.0                                         # 1.5 percent of mass
    assert D.aerobic_factor(st, 35.0) == 1.0
    assert D.strength_factor(st) == 1.0


@pytest.mark.parametrize("T,loss", [(30.0, 0.12), (40.0, 0.23)])
def test_u_aerobic_capacity_lost_at_4_percent_dehydration_by_skin_temperature(T, loss):
    st = _st()
    st["water_ml"] -= 0.04 * 70000.0
    assert 1.0 - D.aerobic_factor(st, T) == pytest.approx(loss, abs=0.005)


def test_u_no_aerobic_loss_in_cold_air():
    st = _st()
    st["water_ml"] -= 0.06 * 70000.0
    assert D.aerobic_factor(st, 20.0) == 1.0


# ------------------------------------------------------------- starvation ---
def test_u_fit_starve_is_one_until_p_is_near_the_death_line_then_falls_to_zero():
    st = _st()
    st["p_death"] = 0.67
    for p, expect in ((1.0, 1.0), (0.80, 1.0), (0.70, 1.0), (0.6775, 0.5), (0.67, 0.0), (0.60, 0.0)):
        st["lean_g"] = p * st["lean0_g"]
        assert D.fit_starve(st) == pytest.approx(expect, abs=1e-9), p


def test_u_a_body_dies_when_its_lipid_falls_under_a_kilogram_whatever_the_protein():
    st = _st()
    st["fat_g"] = 1200.0
    assert 0.0 < D.fit_starve(st) < 1.0
    st["fat_g"] = 900.0
    assert D.fit_starve(st) == 0.0


def test_p_death_is_a_deterministic_per_person_dial_around_0_67_clipped():
    a, b = _st(pid=3, name="ann")["p_death"], _st(pid=3, name="ann")["p_death"]
    assert a == b
    ds = [_st(pid=i, name="p")["p_death"] for i in range(200)]
    assert min(ds) >= 0.55 and max(ds) <= 0.80
    assert 0.64 < sum(ds) / len(ds) < 0.70 and len(set(ds)) > 100


@pytest.mark.parametrize("p,grip,harvard", [(0.80, 0.81, 0.52), (0.73, 0.72, 0.28)])
def test_u_strength_about_p_and_endurance_about_p_to_the_3_5(p, grip, harvard):
    st = _st()
    st["lean_g"] = p * st["lean0_g"]
    assert D.strength_factor(st) == pytest.approx(grip, abs=0.03)
    assert D.endurance_factor(st) == pytest.approx(harvard, abs=0.09)


def test_u_hypoglycaemia_is_on_glucose_plus_ketones():
    st = _st()
    for mM, f in ((3.3, 1.0), (3.2, 1.0), (2.8, 0.8), (2.7, 0.7), (1.0, 0.0)):
        st["gluc_g"] = mM / D.GLUC_MM_FED * D.GLUC_TARGET_G
        st["gng_cover"] = 0.0
        st["keto_mM"] = 0.0
        assert D.fit_glucose(st) == pytest.approx(f, abs=1e-9), mM
    st["gluc_g"] = 2.8 / D.GLUC_MM_FED * D.GLUC_TARGET_G              # a faster on ketones at 2.8 mM
    st["keto_mM"] = 4.0
    assert D.fit_glucose(st) == 1.0


# ------------------------------------------------------ the digestion fixes ---
def test_u_dulloo_protein_share_lean_and_obese():
    assert D.dulloo_P(0.14 * 70000.0 * 0.8, 0.19 * 0.86 * 70000.0) == pytest.approx(0.19, abs=0.01)
    assert _st(100.0, 0.40)["p_fast"] == pytest.approx(0.056, abs=0.005)
    assert _st()["p_fast"] > 3 * _st(100.0, 0.40)["p_fast"]


def _fast(st, hours, W=85.0, drink=True):
    for _ in range(int(hours)):
        if drink:
            dd = D.deficit_ml(st)
            if dd > 0:
                D.ingest(st, D.food("water", dd))
            D.void_bladder(st)
        D.step(st, 3600.0, W * (1.0 - D.adapt(st)))
    return st


def test_u_liver_glycogen_is_empty_between_36_and_54_hours_and_muscle_glycogen_is_not_exported():
    st = _st()
    muscle0 = st["glyc_g"] - st["liver_g"]
    assert 100.0 <= st["liver_g"] <= 110.0
    _fast(st, 30)
    assert st["liver_g"] > 5.0
    _fast(st, 24)                                                             # 54 h
    assert st["liver_g"] < 1.0
    _fast(st, 42)                                                             # 3.5 days: muscle unchanged
    assert (st["glyc_g"] - st["liver_g"]) > 0.9 * muscle0


def test_u_protein_loss_on_day_three_is_about_78_g_for_a_lean_man():
    st = _st()
    _fast(st, 48)
    p0 = st["lean_g"]
    _fast(st, 24)
    assert 65.0 <= p0 - st["lean_g"] <= 95.0


def test_expenditure_falls_about_a_quarter_over_the_first_month_of_a_total_fast_and_not_for_a_fed_body():
    st = _st()
    assert D.adapt(st) == 0.0
    _fast(st, 31 * 24)
    assert 0.2 <= D.adapt(st) <= 0.26
    fed = _st()
    D.ingest(fed, D.food("bread", 400.0))
    assert D.adapt(fed) == 0.0


def test_the_obligatory_urine_is_solute_over_u_max_and_a_fast_makes_about_half_a_litre_a_day():
    st = _st()
    _fast(st, 48, drink=False)
    st["water_ml"] = st["water_ref_ml"] - 0.03 * st["water0_ml"]              # a dry body: free urine is off
    st["bladder_ml"] = 0.0
    for _ in range(24):
        D.step(st, 3600.0, 85.0)
    day_ml = st["bladder_ml"]
    assert 150.0 < day_ml < 700.0
    # 100 g of glucose a day spares protein and halves it again
    st2 = _st()
    _fast(st2, 48, drink=False)
    st2["water_ml"] = st2["water_ref_ml"] - 0.03 * st2["water0_ml"]
    st2["bladder_ml"] = 0.0
    for h in range(24):
        if h % 6 == 0:
            D.ingest(st2, {**D.food("water", 1.0), "name": "glucose", "mass_g": 25.0, "carb": 25.0, "liquid": True})
        D.step(st2, 3600.0, 85.0)
    assert st2["bladder_ml"] < 0.8 * day_ml


def test_tissue_water_is_freed_as_the_stores_burn_and_mass_closes():
    st = _st()
    g0 = D.stores_g(st)
    ref0 = st["water_ref_ml"]
    D.step(st, 3600.0, 3000.0)
    D.step(st, 3600.0, 3000.0)
    assert st["water_ref_ml"] < ref0                                          # the tissue left holds less water
    d_ref = ref0 - st["water_ref_ml"]
    burned = (3.0 * (_st()["glyc_g"] - st["glyc_g"]) + 3.7 * (_st()["lean_g"] - st["lean_g"])
              + 0.2 * (_st()["fat_g"] - st["fat_g"]))
    assert d_ref == pytest.approx(burned, rel=1e-6)
    assert D.deficit_ml(st) == 0.0                                            # the freed water is not a "deficit"


def test_a_fed_watered_body_has_every_fit_at_one_and_no_capacity_lost():
    st = _st()
    D.ingest(st, D.food("bread", 300.0))
    D.ingest(st, D.food("water", 500.0))
    for _ in range(6):
        D.step(st, 600.0, 110.0)
    assert D.fits(st) == {"water": 1.0, "starve": 1.0, "glucose": 1.0}
    assert D.adapt(st) < 0.001 and D.strength_factor(st) > 0.999 and D.endurance_factor(st) > 0.99


def test_stores_snapshot_and_determinism_with_the_new_fields():
    a = _fast(_st(), 72)
    b = _fast(_st(), 72)
    assert a == b
    c = copy.deepcopy(a)
    _fast(a, 5)
    _fast(c, 5)
    assert a == c


# ------------------------------------------------------ the whole starvation ---
@pytest.mark.slow
def test_u_a_lean_man_on_water_only_dies_at_day_55_to_65_a_100kg_man_with_40_percent_fat_lasts_150_days():
    def run(mass, fat, W):
        st = _st(mass, fat)
        st["p_death"] = 0.67
        g0 = D.stores_g(st)
        d = 0
        while d < 400 and D.fit_starve(st) > 0.0:
            _fast(st, 24, W)
            d += 1
        return d, 1.0 - (mass + (D.stores_g(st) - g0) / 1000.0) / mass
    d, loss = run(70.0, 0.14, 85.0)
    assert 55 <= d <= 65 and 0.33 <= loss <= 0.45, (d, loss)
    d, loss = run(100.0, 0.40, 105.0)
    assert d > 150, d


# --------------------------------------------------- exertion: the capacity ---
def _starved(p_left):
    st = _st()
    st["lean_g"] = p_left * st["lean0_g"]
    return {"heat": {"stores": st}, "sheet": {"mass_kg": 70.0}}


def test_a_fed_body_and_a_body_with_no_stores_have_the_old_capacity_exactly():
    assert EX.metabolic_capacity({}) == (1.0, 1.0)
    assert EX.metabolic_capacity(_starved(1.0)) == (1.0, 1.0)


def test_starvation_takes_strength_through_exertion_and_grip():
    from src.voxel import grip
    fed, starved = _starved(1.0), _starved(0.73)
    assert EX.strength_of(starved) == pytest.approx(0.73 * EX.strength_of(fed), rel=1e-6)
    assert grip.hand_rested_N(starved, "right") == pytest.approx(0.73 * grip.hand_rested_N(fed, "right"), rel=1e-6)


def test_dehydration_leaves_strength_and_takes_aerobic_capacity_by_skin_temperature():
    p = _starved(1.0)
    p["heat"]["stores"]["water_ml"] -= 0.04 * 70000.0
    p["heat"]["T_skin_mean"] = 40.0
    s, e = EX.metabolic_capacity(p)
    assert s == 1.0 and e == pytest.approx(0.77, abs=0.01)


def test_a_starved_body_has_a_smaller_reserve_so_it_pushes_less_when_tired():
    from src.voxel import fatigue as FT
    tired = {"gam": 0.0, "wp": 0.25}
    assert FT.push_factor(tired) == 1.0
    assert FT.push_factor(tired, 0.28) < 1.0


# ------------------------------------------------ the body law: one route ---
def _room():
    w = BodyWorld(32, 32, 40, voxel_cm=5)
    w.fill(0, 32, 0, 32, 0, 1, STONE)
    p = _person(w, 12, 12)
    w.policy = _Wants()
    return w, p


def _steps(w, n=100):
    for _ in range(n):
        w.step()


def test_the_body_law_faints_a_body_at_17_percent_of_tbw_and_names_thirst_then_it_wakes_when_it_drinks():
    w, p = _room()
    _steps(w, 81)
    st = p["heat"]["stores"]
    assert p["awake"] and p["heat"]["fit"]["water"] == 1.0
    _dry(st, 20.0)
    _steps(w, 100)
    assert not p["awake"] and p["alive"]
    assert any("thirst" in str(e) for e in p["events"]), p["events"]
    st["water_ml"] = st["water_ref_ml"]
    _steps(w, 100)
    assert p["awake"]


def test_the_body_law_kills_at_25_percent_of_tbw_and_the_cause_is_thirst_not_heat():
    w, p = _room()
    _steps(w, 81)
    _dry(p["heat"]["stores"], 26.0)
    _steps(w, 100)
    assert not p["alive"]
    assert p["heat"]["fit"]["water"] == 0.0 and p["heat"]["fit"]["hot"] > 0.0


def test_the_body_law_names_hunger_when_the_protein_is_spent():
    w, p = _room()
    _steps(w, 81)
    st = p["heat"]["stores"]
    st["lean_g"] = 0.6 * st["lean0_g"]
    _steps(w, 100)
    assert not p["alive"]
    assert p["heat"]["fit"]["starve"] == 0.0


# ------------------------------------- the library's acceptance, on the compact body ---
def _rest_without_water(T_air, rh, maxd, diurnal=0.0, dial=None, meals=False):
    """A resting nude man (compact body, the slow-time path) with no water, in shade: days until the body law's
    fit (the cold and hot bands of the core, and the stores' three) reaches 0. `diurnal` K: the stated
    temperature is the daily MAX and the air swings by that much (Adolph's days were desert days)."""
    import math

    import numpy as np

    from src.voxel import bodynodes as BN
    from src.voxel import scenes_bodyheat as SB
    from src.voxel.bodyheat import COLD_BAND, HOT_BAND
    sh = TI.sheet("male", mass_kg=70.0, height_m=1.75, fat_frac=0.14)
    g = BN.geom_from_sheet(sh)
    h = BN.new_heat_record(sh, 1, "std")
    SB.mid_params(h)
    st = h["stores"]
    st["p_death"] = 0.67
    if dial:
        st["tbw_death_pct"] = dial
    nodes = BN.nodes_from_T(g, h, BN.comfort_T(g, h))
    g0 = D.stores_g(st) + nodes["film_g"].sum()

    def env(tt):
        Tn = T_air - 0.5 * diurnal * (1.0 + math.cos(2.0 * math.pi * (((12.0 + tt / 3600.0) % 24.0) - 15.0) / 24.0))
        return {"T_air": Tn, "rh": rh, "v": 0.1, "T_rad": Tn}

    t, day1 = 0.0, None
    while t < maxd * 86400.0:
        if meals and int(t / 3600) % 24 in (8, 13, 19):
            D.ingest(st, D.food("bread", 150.0))
            D.ingest(st, D.food("meat", 100.0))
        BN.advance(h, nodes, g, env, 3600.0, met=1.0, hour=12.0 + t / 3600.0)
        t += 3600.0
        D.void_bladder(st)
        if abs(t - 86400.0) < 1.0:
            day1 = 100.0 * (g0 - (D.stores_g(st) + nodes["film_g"].sum())) / 70000.0
        Tp = h["T_pool"]
        fits = {"cold": float(np.interp(Tp, [c[0] for c in COLD_BAND], [c[1] for c in COLD_BAND])),
                "hot": float(np.interp(Tp, [c[0] for c in HOT_BAND], [c[1] for c in HOT_BAND]))}
        fits.update(D.fits(st))
        k = min(fits, key=fits.get)
        if fits[k] <= 0.0:
            return {"days": t / 86400.0, "cause": k, "bm": D.deficit_pct(st), "tbw": D.deficit_tbw_pct(st), "day1": day1}
    return {"days": None, "day1": day1, "bm": D.deficit_pct(st), "tbw": D.deficit_tbw_pct(st)}


@pytest.mark.slow
def test_u_resting_in_shade_at_20_c_without_water_death_is_in_7_to_10_days_at_15_percent_of_mass_or_20_with_the_cool_dial():
    r = _rest_without_water(20.0, 0.4, 14)
    assert r["cause"] == "water" and 7.0 <= r["days"] <= 10.0, r
    assert 14.0 <= r["bm"] <= 16.5, r                                         # heat-free: the line is 25 percent of TBW
    c = _rest_without_water(20.0, 0.4, 14, dial=33.0)                         # the cool-rest dial: toward 33 percent TBW
    assert 7.0 <= c["days"] <= 11.0 and 19.0 <= c["bm"] <= 21.0, c


@pytest.mark.slow
def test_u_a_fed_man_without_water_loses_about_2_6_percent_of_his_mass_on_the_first_day():
    r = _rest_without_water(20.0, 0.4, 1.01, meals=True)
    assert 2.0 <= r["day1"] <= 3.2, r                                         # Szinnai et al. 2005: 2.6 percent in 24 h


@pytest.mark.slow
@pytest.mark.parametrize("T,days", [(49.0, 2.0), (43.0, 3.0), (38.0, 5.0)])
def test_u_resting_in_shade_without_water_death_days_in_a_hot_desert_day_follow_adolphs_table(T, days):
    """Adolph's 2 / 3 / 5 / 7 days at 49 / 43 / 38 / 32 C (Table 14-D, via a US Navy manual) are for
    DESERT days: the stated temperature is the afternoon max and the air swings 16 K. Within x 0.7..1.35."""
    r = _rest_without_water(T, 0.2 if T > 45 else 0.3, 9, diurnal=16.0)
    assert r["cause"] == "water" and 0.7 * days <= r["days"] <= 1.35 * days, r
    assert 14.0 <= r["bm"] <= 16.5, r                                         # 15 percent of mass in heat
