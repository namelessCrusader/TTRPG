"""DIGESTION AND THE BODY'S STORES (wave 13, T7 section 3.9).

Pure functions on plain dicts: no World, no numpy. A person's `stores` is a
dict of floats and lists (so it deep-copies for a snapshot), all float64,
in GRAMS and JOULES. This file knows food, the gut, the fuel tanks, the
kidneys; the heat law (bodyheat.py) calls `step` once a body second and
deposits the heat it returns.

THE ENERGY BOOK (the one rule the user cares about: nothing appears)
  Every food has a GROSS energy (GE_KJ per gram of carbohydrate, protein,
  fat, alcohol, fibre). Digestibility d is the fraction of the GROSS energy
  (and of the mass of that macro) that crosses the gut wall; the rest is
  faeces and carries its chemical energy with it. Absorbed matter goes to a
  store at its gross energy. When protein is burned some chemical energy
  leaves as urine (urea and the rest). So, for a whole meal once it has
  been absorbed and burned:

        GE_in  =  ME  +  faeces_J  +  urine_J         (ME = heat yield)

  THERMIC EFFECT OF FOOD is taken ONCE, at absorption: a share TEF of every
  absorbed gram is burned at once (heat to the caller, O2 used, CO2 made)
  and the rest goes to the store. So stores receive (1 - TEF) x ME and the
  TEF share is heat. It is never also an extra demand on the stores.

  Mass closes the same way: grams burned + O2 breathed in = CO2 breathed
  out + metabolic water + urea. CO2 is found BY THAT CLOSURE, and the
  respiratory quotient falls out of it (carbohydrate 1.00, fat 0.70,
  protein 0.85, alcohol 0.67).

Marks: (u) number from memory of the literature, to be sourced.

E38 (wave 16, the library's carded answer, responses/2026-12-06-mark1-dehydration-
starvation.md): the CONSEQUENCES of dehydration and starvation are laws on the
stores here (`fit_water`, `fit_starve`, `fit_glucose`, `strength_factor`,
`endurance_factor`), read by the body law (the one route to the faint is `fit`,
through `_law_life`) and by exertion (capacity, not fit, until near the end).
"""
import math
import zlib
from statistics import NormalDist

KJ_PER_KCAL = 4.184
# O2 and CO2 grams per litre (0 C, 1 atm; the unit physiology.py thinks in).
O2_G_L, CO2_G_L = 1.429, 1.977

# --- gross energy of each macro, kJ per gram (Atwater general factors) ----
GE_KJ = {"carb": 4.1 * KJ_PER_KCAL, "protein": 5.65 * KJ_PER_KCAL,
         "fat": 9.4 * KJ_PER_KCAL, "alcohol": 7.1 * KJ_PER_KCAL,
         "fibre": 4.1 * KJ_PER_KCAL}
MACROS = ("carb", "protein", "fat", "alcohol", "fibre")

# Urinary chemical energy per gram of PROTEIN burned (urea, ammonia, ...).
# Atwater: 5.65 x 0.92 - 1.25 = 3.95 kcal/g metabolisable. (u)
URINE_KJ_PER_G_PROTEIN = 5.7
# Urea mass per gram of protein burned (N 16%, urea 2.14 g per g N).
UREA_G_PER_G_PROTEIN = 0.16 * 2.14

# --- fuels: what each gram of a store becomes when burned ------------------
# kJ of HEAT per gram, kJ per litre of O2 (Zuntz/Lusk), metabolic water g/g.
# CO2 is found by mass closure, not tabled. (u: 0.556 is starch units; the
# spec's 0.60 is glucose; 1.07 fat; 0.41 protein.)
FUEL = {
    "carb": {"kj_g": GE_KJ["carb"], "kj_l": 21.1, "h2o": 0.556, "urea": 0.0},
    "fat": {"kj_g": GE_KJ["fat"], "kj_l": 19.6, "h2o": 1.07, "urea": 0.0},
    "protein": {"kj_g": GE_KJ["protein"] - URINE_KJ_PER_G_PROTEIN,
                "kj_l": 19.3, "h2o": 0.41, "urea": UREA_G_PER_G_PROTEIN},
    # ethanol: C2H5OH + 3 O2 -> 2 CO2 + 3 H2O, so O2 is exact (96/46 g/g)
    "alcohol": {"kj_g": GE_KJ["alcohol"], "kj_l": GE_KJ["alcohol"] * O2_G_L / (96.0 / 46.0),
                "h2o": 54.0 / 46.0, "urea": 0.0},
}
FUEL["fibre"] = FUEL["carb"]

# Thermic effect, per macro as a fraction of the absorbed energy (Westerterp
# 2004: carb 5-10%, protein 20-30%, fat 0-3%, alcohol 10-30%); a mixed meal
# comes to 8-10%. (u)
TEF = {"carb": 0.075, "protein": 0.25, "fat": 0.03, "alcohol": 0.20, "fibre": 0.075}
# Turning surplus carbohydrate into fat (lipogenesis) costs 23% (u).
DNL_COST = 0.23

# --- digestibility (fraction of GROSS energy and mass absorbed) ------------
# (raw, cooked); fibre is fermented to short-chain acids, about 2 kcal/g. (u)
DIGEST = {"carb": (0.60, 0.95), "protein": (0.80, 0.92), "fat": (0.95, 0.95),
          "alcohol": (1.0, 1.0), "fibre": (0.49, 0.49)}
# --- absorption half times from the small gut, minutes (u) -----------------
ABS_T_HALF_MIN = {"carb": 45.0, "protein": 90.0, "fat": 150.0, "alcohol": 20.0,
                  "fibre": 600.0}
WATER_T_HALF_MIN = 12.0

# --- the stomach -----------------------------------------------------------
# Solids: a lag, then a power exponential, remaining = 2^-(((t-lag)/th)^k).
SOLID_LAG_MIN, SOLID_TH_MIN, SOLID_K = 20.0, 70.0, 1.6
FAT_SLOWS = 0.6          # th x (1 + FAT_SLOWS x fat share of the energy) (u)
# Liquids: first order, th 10-20 min, slower the more calories they carry.
LIQ_TH_MIN, LIQ_KCAL_ML_SLOWS = 15.0, 0.4
# Hunt's delivery cap into the duodenum (u). The spec's 2.5 kcal/min would
# put a 700 kcal meal at 140 min and a glass of milk (190 kcal) at 40 min, both
# outside the spec's own windows (80-130 and 10-20 min), so the cap is set
# where a normal meal or glass never meets it (7 kcal/min) and a 3000 kcal feast does.
HUNT_KCAL_MIN = 7.0

# --- the tanks ---------------------------------------------------------------
LIPID_FRAC_ADIPOSE = 0.80     # "15 kg fat" is adipose TISSUE, 80% lipid (u 0.7-0.9)
GLYC_G_PER_KG = 6.5           # whole-body glycogen capacity (u 6-7)
GLUC_TARGET_G = 5.0
LIVER_OUT_G_MIN = 0.05        # liver glycogen -> glucose, g/min: the hepatic output of a body that is not absorbing
                              # a meal, 72 g/day, which empties 105 g in about 36-54 h with the fed hours (Rothman 1991)
FAT_OX_MAX_G_MIN = 0.5        # fat oxidation cap, about 300 W (u)
ETOH_OX_MAX_G_H = 8.0         # alcohol clearance (u)
PROT_OX_MAX_G_MIN = 0.25      # the most protein the body will burn (gluconeogenesis), about 75 W (u)
PMAX_W_PER_KG = 14.0          # about 11 MET, the crossover reference (u)
PROTEIN_SHARE_FED = 0.10
# E38: the protein share of a FAST is Dulloo's P (the share of the energy that comes from
# protein), P = 1 / (1 + 25.4 FM / FFM), FM the adipose tissue and FFM the fat-free mass NOW
# (Dulloo and Jacquet 1999, doi:10.1017/s0007114599001580): about 0.19 at 14 percent fat, 0.06 at
# 40 percent, from the composition the body began with (FAT0 and FFM0). It replaces the flat 0.06 (the OBESE value) that kept a
# lean body's protein for 46 days (library 2026-12-06, decision 5).
DULLOO_K = 25.4
LEAN_PROTEIN_FRAC = 0.19      # protein of the lean tissue (the stores' lean_g is protein only)
TBW_FRAC = {"male": 0.60, "female": 0.50}
BLADDER_COMFORT_ML, BLADDER_MAX_ML = 600.0, 700.0
FREE_URINE_ML_DAY = 1000.0    # on top, when hydrated

# --- E38: the glycogen pools, the kidney's solute clock, the freed tissue water -----------------
# LIVER glycogen, 100-110 g in a 70 kg man, feeds blood glucose and is empty by 36-54 h of fasting
# (Rothman et al. 1991, doi:10.1126/science.1948033, 13C NMR); MUSCLE glycogen is not exported and is
# unchanged after 3.5 days of fasting (same source), so it is spent only where the muscle works.
# `glyc_g` stays the TOTAL glycogen (liver + muscle); `liver_g` is the liver part of it.
MUSCLE_REST_INTEN = 0.10      # below this share of the peak power (about 1.2 MET) the muscle is not drawing on its own glycogen (u)
OBLIG_GLUC_G_DAY = 110.0      # glucose the brain and the blood cells must have, g/day (Cahill 1998; Owen 1969; u)
LIVER_G_PER_KG_LEAN = 1.75    # 105 g at 60 kg of lean body (u: organ scaling)
# What burns from the tanks takes its bound water with it: grams of tissue water freed per gram of
# glycogen 3.0, lean protein 3.7, fat 0.2 (library decision 5; the muscle water and glycogen study
# doi:10.1007/s00421-015-3175-z and composition data). The stores' `water_ref_ml` is the water the
# tissue that is LEFT holds when hydrated; `water0_ml` stays what the body began with.
BOUND_WATER_G_PER_G = {"glyc": 3.0, "protein": 3.7, "fat": 0.2}
# THE KIDNEY IS A SOLUTE CLOCK: the obligatory urine is the solute to excrete over the most
# concentrated urine the kidney makes, U_max 1400 mOsm/kg in the young (library: Hervey and McCance
# 1954 doi:10.1079/pns19540013; Gamble via Berryman). Each gram of protein burned costs about 9 mL of
# urine at that concentration (urea, ammonium, the anions that go with them), so 12.6 mOsm per g.
U_MAX_MOSM_KG = 1400.0
URINE_ML_PER_G_PROTEIN = 9.0
MOSM_PER_G_PROTEIN = URINE_ML_PER_G_PROTEIN * U_MAX_MOSM_KG / 1000.0
SOLUTE_TAU_S = 6.0 * 3600.0   # the pool of solute waiting to be excreted empties at this rate (u)
# Salt in food, mOsm per 100 g (Na + Cl; labelled values, (u) for the whole table)
SALT_MOSM_100G = {"bread": 44.0, "meat": 6.0, "raw_meat": 6.0, "stew": 20.0, "milk": 4.0,
                  "rice": 2.0, "raw_flour": 0.0, "apple": 0.0, "juice": 0.0, "ale": 0.0}

# --- E38: the consequences (the library's carded answer, 2026-12-06) -------------------------------
# DEHYDRATION on percent of TOTAL BODY WATER (deficit / water0): fit 1 to about 5 percent, about 0.8
# at 10, 0.55 (the faint line of `faint_o2`) at about 17, 0 (death) at 25 percent TBW, which is 15 percent
# of the body mass of a man (Adolph 1947, Physiology of Man in the Desert: "deficits of 15 to 25 per cent
# are fatal, the former at air temperatures above 85 F, the latter in cooler temperatures"; Leithead and
# Lind 1964; Szinnai et al. 2005 doi:10.1152/ajpregu.00501.2004). Heat is NOT counted twice: it acts through
# HOT_BAND and the sweat-threshold shift (thermoreg), so the death line stays at 25 percent TBW. A
# frail person's line is the stores' `tbw_death_pct` dial (library: TBW 55 percent, death near 15).
# The hyperosmotic cohorts (doi:10.34067/kid.0000702022) are the frail end.
TBW_DEATH_PCT = 25.0
FIT_WATER = ((0.0, 1.0), (5.0, 1.0), (10.0, 0.8), (17.0, 0.55))     # death line appended per person
# STARVATION: protein left p = lean_g / lean0_g. Death at p <= p_death, drawn per person around 0.67
# (SD 0.1, clipped 0.55-0.80; Cahill 1998 doi:10.1093/ajcn/68.1.1; Dulloo; the Minnesota fits, Hargrove
# doi:10.1186/1476-5918-7-16), or when lipid falls under about 1 kg (Leiter and Marliss 1982,
# doi:10.1001/jama.1982.03330180066037). The faint comes only at the end: fit_starve is 1 until p is within
# P_DEATH_BAND of p_death, then falls to 0 (the terminal coma of about 48 h).
P_DEATH_MEAN, P_DEATH_SD, P_DEATH_LO, P_DEATH_HI = 0.67, 0.10, 0.55, 0.80
P_DEATH_BAND = 0.015
LIPID_DEATH_G = 1000.0
LIPID_FIT_SPAN_G = 400.0
# CAPACITY, not fit: strength about p, endurance about p^3.5 (fitted to the Minnesota grip 0.81 and 0.72
# and Harvard score 0.52 and 0.28 at p 0.80 and 0.73).
STRENGTH_EXP, ENDURANCE_EXP = 1.0, 3.5
# Dehydration cuts AEROBIC capacity from 2 percent of body mass, the more the warmer the skin: -12 percent at
# 4 percent and 30 C, -23 percent at 40 C, none in cold air; strength is unchanged (Sawka et al. 2015,
# doi:10.1007/s40279-015-0395-7). Loss per percent of mass beyond 2, by mean skin temperature C.
AEROBIC_FREE_PCT = 2.0
AEROBIC_LOSS_PER_PCT = ((27.0, 0.0), (30.0, 6.0), (40.0, 11.5))
# The brain's fuel: glucose plus ketones, mM (Mitrakou et al. 1991 doi:10.1152/ajpendo.1991.260.1.e67:
# autonomic symptoms at 3.2, neuroglycopenic at 2.8, cognitive dysfunction at 2.7, coma below about 1;
# fasters on ketones were symptom-free at 2.8 and even 1.7, doi:10.1177/19322968261421956).
FIT_GLUCOSE = ((1.0, 0.0), (2.7, 0.7), (2.8, 0.8), (3.2, 1.0))
GLUC_MM_FED = 5.0             # plasma glucose of a fed body (u)
GLUC_MM_GNG = 3.6             # held by gluconeogenesis in a long fast (Owen; u)
KETONE_MM_MAX = 6.0           # a fast of days to weeks (Cahill; u)
KETONE_TAU_S = 24.0 * 3600.0
# Expenditure falls about 25 percent over the first month of a total fast (doi:10.3945/ajcn.115.109173;
# doi:10.1093/ajcn/68.3.599): a share ADAPT_MAX of the basal heat, reached as the tissue lost reaches
# ADAPT_LOSS of the body's tissue (a fit: 23.5 percent of the tissue is what the model has lost by day 31 of a total fast).
ADAPT_MAX, ADAPT_LOSS = 0.25, 0.235

# Foods: grams per 100 g of macro, fibre and water. Edible names are data.
FOOD_ROWS = {
    "water": dict(carb=0, protein=0, fat=0, alcohol=0, fibre=0, water=100, liquid=True, cook=1.0),
    "bread": dict(carb=49, protein=9, fat=3, alcohol=0, fibre=3, water=36, liquid=False, cook=1.0),
    "rice": dict(carb=28, protein=2.7, fat=0.3, alcohol=0, fibre=0.4, water=68, liquid=False, cook=1.0),
    "raw_flour": dict(carb=72.5, protein=11, fat=1.5, alcohol=0, fibre=3, water=12, liquid=False, cook=0.0),
    "meat": dict(carb=0, protein=26, fat=15, alcohol=0, fibre=0, water=58, liquid=False, cook=1.0),
    "raw_meat": dict(carb=0, protein=26, fat=15, alcohol=0, fibre=0, water=58, liquid=False, cook=0.0),
    "apple": dict(carb=11.4, protein=0.3, fat=0.2, alcohol=0, fibre=2.4, water=85.6, liquid=False, cook=1.0),
    "stew": dict(carb=8, protein=7, fat=5, alcohol=0, fibre=1.5, water=78, liquid=False, cook=1.0),
    "milk": dict(carb=4.8, protein=3.4, fat=3.3, alcohol=0, fibre=0, water=88, liquid=True, cook=1.0),
    "juice": dict(carb=10.5, protein=0.5, fat=0.1, alcohol=0, fibre=0.2, water=88.5, liquid=True, cook=1.0),
    "ale": dict(carb=3.5, protein=0.5, fat=0, alcohol=3.9, fibre=0, water=92, liquid=True, cook=1.0),
    "oil": dict(carb=0, protein=0, fat=100, alcohol=0, fibre=0, water=0, liquid=False, cook=1.0),
}


def food(name, mass_g, cook=None):
    """A food record of `mass_g` grams: grams of each macro and of water."""
    r = FOOD_ROWS[name]
    f = mass_g / 100.0
    rec = {"name": name, "mass_g": float(mass_g), "liquid": bool(r["liquid"]),
           "cook": float(r["cook"] if cook is None else cook),
           "water_g": r["water"] * f}
    for m in MACROS:
        rec[m] = r[m] * f
    return rec


def food_ge_kj(rec):
    """Gross energy of a food record, kJ."""
    return sum(rec.get(m, 0.0) * GE_KJ[m] for m in MACROS)


def digestibility(macro, cook):
    raw, cooked = DIGEST[macro]
    return raw + (cooked - raw) * min(max(cook, 0.0), 1.0)


def _p_death(pid, name):
    """This person's own protein-left death line: a hash of pid and name through the normal
    quantile (the draw recipe of thermoreg.draw, no random generator), mean 0.67, SD 0.1, clipped to
    0.55-0.80. A STATE DIAL of the stores (a body's own number), not a flag."""
    u = (zlib.crc32(f"p_death|{pid}|{name}".encode()) & 0xFFFFFFFF) / 2.0 ** 32
    u = min(max(u, 1e-6), 1.0 - 1e-6)
    return min(max(P_DEATH_MEAN + P_DEATH_SD * NormalDist().inv_cdf(u), P_DEATH_LO), P_DEATH_HI)


def new_stores(mass_kg, fat_frac, sex="male", full=1.0, pid=0, name="p"):
    """The tanks of a fed adult. `full` scales glycogen (0 = empty)."""
    lean = mass_kg * (1.0 - fat_frac)
    glyc = GLYC_G_PER_KG * mass_kg * 0.9 * full
    liver_cap = LIVER_G_PER_KG_LEAN * lean
    fat0 = fat_frac * mass_kg * 1000.0 * LIPID_FRAC_ADIPOSE
    lean0 = LEAN_PROTEIN_FRAC * lean * 1000.0
    return {
        "glyc_g": glyc,
        "liver_g": min(liver_cap * full, glyc),   # the liver part of glyc_g (the rest is muscle)
        "liver_cap_g": liver_cap,
        "gluc_g": GLUC_TARGET_G,
        "fat_g": fat0,
        "lean_g": lean0,                          # protein of the lean tissue
        "lean0_g": lean0,                         # what a whole body holds: p = lean_g / lean0_g
        "tissue0_g": fat0 / LIPID_FRAC_ADIPOSE + lean0 / LEAN_PROTEIN_FRAC,
        "p_fast": dulloo_P(fat0, lean0),
        "p_death": _p_death(pid, name),
        "tbw_death_pct": TBW_DEATH_PCT,
        "u_max": U_MAX_MOSM_KG,
        "solute_mosm": 0.0,
        "keto_mM": 0.0, "gng_cover": 1.0,
        "etoh_g": 0.0,
        "water_ml": TBW_FRAC[sex] * mass_kg * 1000.0,
        "water0_ml": TBW_FRAC[sex] * mass_kg * 1000.0,
        "water_ref_ml": TBW_FRAC[sex] * mass_kg * 1000.0,
        "mass0_kg": float(mass_kg),
        "glyc_cap_g": GLYC_G_PER_KG * mass_kg,
        "bladder_ml": 100.0, "urea_g": 0.0, "urine_J": 0.0,
        "colon_g": 0.0, "colon_J": 0.0,
        "gut": [], "si": {"water": 0.0}, "nutr": {},
        "t_empty_s": 0.0, "leak_ml": 0.0,
        "books": {"GE_in": 0.0, "faeces_J": 0.0, "urine_J": 0.0, "tef_J": 0.0,
                  "heat_J": 0.0, "dnl_J": 0.0},
    }


# ---------------------------------------------------------------- the gut --
def ingest(st, rec):
    """Put a food record into the stomach. Returns the mass eaten (g) so the
    food thing can leave the world through its own ledger."""
    ge = food_ge_kj(rec)
    fat_share = rec.get("fat", 0.0) * GE_KJ["fat"] / ge if ge > 0 else 0.0
    liquid = bool(rec.get("liquid", False))
    if liquid:
        kcal_ml = ge / KJ_PER_KCAL / max(rec["mass_g"], 1e-9)
        lag, th, k = 0.0, LIQ_TH_MIN * (1.0 + LIQ_KCAL_ML_SLOWS * kcal_ml) * 60.0, 1.0
    else:
        lag, th, k = (SOLID_LAG_MIN * 60.0,
                      SOLID_TH_MIN * 60.0 * (1.0 + FAT_SLOWS * fat_share), SOLID_K)
    cook = rec.get("cook", 1.0)
    item = {"name": rec.get("name", "food"), "liquid": liquid,
            "m0": {m: float(rec.get(m, 0.0)) for m in MACROS},
            "water0": float(rec.get("water_g", 0.0)),
            "d": {m: digestibility(m, cook) for m in MACROS},
            "lag": lag, "th": th, "k": k, "tau": 0.0, "rem": 1.0}
    st["gut"].append(item)
    # whatever is not macro or water is ash: no energy, and it goes straight
    # to the colon, so the mass we are handed is the mass we hold
    st["colon_g"] += max(rec["mass_g"] - sum(item["m0"].values()) - item["water0"], 0.0)
    st["books"]["GE_in"] += ge * 1000.0
    st["t_empty_s"] = 0.0
    st["solute_mosm"] = st.get("solute_mosm", 0.0) + SALT_MOSM_100G.get(rec.get("name"), 0.0) * rec["mass_g"] / 100.0
    return float(rec["mass_g"])


def _remaining(item, tau):
    if tau <= item["lag"]:
        return 1.0
    return 2.0 ** (-(((tau - item["lag"]) / item["th"]) ** item["k"]))


def stomach_kcal(st):
    """Gross kcal still in the stomach."""
    return sum(sum(it["m0"][m] * GE_KJ[m] for m in MACROS) * it["rem"]
               for it in st["gut"]) / KJ_PER_KCAL


def _energy_of(item):
    return sum(item["m0"][m] * GE_KJ[m] for m in MACROS) * 1000.0     # J


def _empty(st, dt):
    """Advance the stomach by dt. Emptied matter goes to the small gut
    (absorbable share) and the colon (the rest)."""
    items = st["gut"]
    if not items:
        return
    want = sum(_energy_of(it) * (it["rem"] - _remaining(it, it["tau"] + dt))
               for it in items)
    cap = HUNT_KCAL_MIN * KJ_PER_KCAL * 1000.0 / 60.0 * dt            # J this step
    speed = 1.0
    if want > cap > 0.0:                          # the pylorus is the limit
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            got = sum(_energy_of(it) * (it["rem"] - _remaining(it, it["tau"] + mid * dt))
                      for it in items)
            lo, hi = (mid, hi) if got <= cap else (lo, mid)
        speed = lo
    si = st["si"]
    for it in items:
        new = _remaining(it, it["tau"] + speed * dt)
        frac = it["rem"] - new
        it["tau"] += speed * dt
        it["rem"] = new
        for m in MACROS:
            g = it["m0"][m] * frac
            d = it["d"][m]
            si[m] = si.get(m, 0.0) + g * d
            st["colon_g"] += g * (1.0 - d)
            st["colon_J"] += g * (1.0 - d) * GE_KJ[m] * 1000.0
            st["books"]["faeces_J"] += g * (1.0 - d) * GE_KJ[m] * 1000.0
        si["water"] += it["water0"] * frac
    st["gut"] = [it for it in items if it["rem"] > 1e-12]
    for it in items:                                # dust: hand over the last crumb
        if it["rem"] <= 1e-12 and it["rem"] > 0.0:
            for m in MACROS:
                g = it["m0"][m] * it["rem"]
                si[m] = si.get(m, 0.0) + g * it["d"][m]
                st["colon_g"] += g * (1.0 - it["d"][m])
                st["colon_J"] += g * (1.0 - it["d"][m]) * GE_KJ[m] * 1000.0
                st["books"]["faeces_J"] += g * (1.0 - it["d"][m]) * GE_KJ[m] * 1000.0
            si["water"] += it["water0"] * it["rem"]


def _oxidise(st, fuel, grams, out):
    """Burn `grams` of a fuel that has ALREADY left its tank. Adds to `out`
    the heat, O2, CO2 and water, and books the urea and the urine energy."""
    if grams <= 0.0:
        return 0.0
    f = FUEL[fuel]
    heat = grams * f["kj_g"] * 1000.0
    o2_l = heat / 1000.0 / f["kj_l"]
    o2_g = o2_l * O2_G_L
    h2o = grams * f["h2o"]
    urea = grams * f["urea"]
    co2_g = grams + o2_g - h2o - urea
    out["heat_J"] += heat
    out["o2_L"] += o2_l
    out["co2_L"] += co2_g / CO2_G_L
    out["co2_g"] += co2_g
    out["o2_g"] += o2_g
    st["water_ml"] += h2o
    out["h2o_ml"] += h2o
    if urea > 0.0:
        st["solute_mosm"] = st.get("solute_mosm", 0.0) + grams * MOSM_PER_G_PROTEIN
        st["urea_g"] += urea
        uj = grams * URINE_KJ_PER_G_PROTEIN * 1000.0
        st["urine_J"] += uj
        st["books"]["urine_J"] += uj
    return heat


def _absorb(st, dt, out):
    """First-order absorption from the small gut; the TEF share burns at once."""
    si = st["si"]
    for m in MACROS:
        g = si.get(m, 0.0)
        if g <= 0.0:
            continue
        a = g * (1.0 - 2.0 ** (-dt / (ABS_T_HALF_MIN[m] * 60.0)))
        si[m] = g - a
        burn = a * TEF[m]
        fuel = {"carb": "carb", "fibre": "carb", "protein": "protein",
                "fat": "fat", "alcohol": "alcohol"}[m]
        h = _oxidise(st, fuel, burn, out)
        st["books"]["tef_J"] += h
        out["tef_J"] += h
        keep = a - burn
        if m in ("carb", "fibre"):
            _store_carb(st, keep, out)
        elif m == "protein":
            st["lean_g"] += keep
            _bind(st, "protein", keep)
        elif m == "fat":
            st["fat_g"] += keep
            _bind(st, "fat", keep)
        else:
            st["etoh_g"] += keep
    w = si["water"]
    if w > 0.0:
        a = w * (1.0 - 2.0 ** (-dt / (WATER_T_HALF_MIN * 60.0)))
        si["water"] = w - a
        st["water_ml"] += a


def _store_carb(st, g, out):
    """Carbohydrate refills the glucose pool, then glycogen; only the surplus
    becomes fat (at a cost that is heat and a little CO2)."""
    room = max(GLUC_TARGET_G - st["gluc_g"], 0.0)
    take = min(g, room)
    st["gluc_g"] += take
    g -= take
    room = max(st["glyc_cap_g"] - st["glyc_g"], 0.0)
    take = min(g, room)
    st["glyc_g"] += take
    if "liver_g" in st:                                 # the liver refills first (it feeds the blood)
        st["liver_g"] += min(take, max(st["liver_cap_g"] - st["liver_g"], 0.0))
    _bind(st, "glyc", take)
    g -= take
    if g > 0.0:
        e = g * GE_KJ["carb"] * 1000.0
        fat = e * (1.0 - DNL_COST) / (GE_KJ["fat"] * 1000.0)
        heat = e * DNL_COST
        st["fat_g"] += fat
        _bind(st, "fat", fat)
        out["heat_J"] += heat
        out["tef_J"] += heat
        st["books"]["tef_J"] += heat
        st["books"]["dnl_J"] += heat
        # mass that leaves: carbohydrate in, lipid kept; the difference is
        # breathed out as CO2 (and no O2 comes in) -- mass closes.
        out["co2_g"] += g - fat
        out["co2_L"] += (g - fat) / CO2_G_L


def _bind(st, kind, grams):
    """Tissue made or burned moves its water in or out of what the body must hold to be hydrated:
    the reference `water_ref_ml` (no mass moves; the water is in `water_ml` all along)."""
    if "water_ref_ml" in st:
        st["water_ref_ml"] += BOUND_WATER_G_PER_G[kind] * grams


def dulloo_P(fat_g, lean_g):
    """Dulloo's protein share of the energy of a fast, P = 1 / (1 + 25.4 FAT0 / FFM0): a person's own
    number, set by the fat and the fat-free mass the body BEGAN with (see `new_stores`, `p_fast`)."""
    return 1.0 / (1.0 + DULLOO_K * (fat_g / LIPID_FRAC_ADIPOSE) / (max(lean_g, 1.0) / LEAN_PROTEIN_FRAC))


def fuel_split(P_w, mass_kg, glyc_g, gluc_g, fed=True, pmax_w=None, prot_fast=PROTEIN_SHARE_FED):
    """Joule shares of one second of demand: (carb, fat, protein) fractions
    BEFORE the tanks and the fat ceiling are looked at. Carbohydrate rises
    with relative intensity (crossover, Brooks and Mercier 1994, u)."""
    pmax = pmax_w if pmax_w is not None else PMAX_W_PER_KG * mass_kg
    inten = min(max(P_w / pmax, 0.0), 1.5)
    f_c = min(max(0.35 + 0.65 * inten, 0.0), 1.0)
    prot = PROTEIN_SHARE_FED if fed else prot_fast
    return f_c * (1.0 - prot), (1.0 - f_c) * (1.0 - prot), prot


def _burn(st, demand_J, dt, mass_kg, out, pmax_w=None):
    """Pay `demand_J` out of the tanks. Fills out['delivered_J']."""
    if demand_J <= 0.0:
        return
    # the LIVER tops up circulating glucose from its own glycogen (muscle glycogen is not exported)
    need = max(GLUC_TARGET_G - st["gluc_g"], 0.0)
    mv = min(need, st["liver_g"], LIVER_OUT_G_MIN / 60.0 * dt)
    st["gluc_g"] += mv
    st["glyc_g"] -= mv
    st["liver_g"] -= mv
    _bind(st, "glyc", -mv)
    J = demand_J
    # alcohol is cleared first, at its own limit
    e_g = min(st["etoh_g"], ETOH_OX_MAX_G_H / 3600.0 * dt, J / (FUEL["alcohol"]["kj_g"] * 1000.0))
    st["etoh_g"] -= e_g
    J -= _oxidise(st, "alcohol", e_g, out)
    if J < 0.0:
        J = 0.0
    cj = FUEL["carb"]["kj_g"] * 1000.0
    # absorbing a meal (insulin high) the liver gives freely; otherwise only the output rate above
    absorbing = st["si"].get("carb", 0.0) > 1e-9 or any(it["m0"]["carb"] * it["rem"] > 0.0 for it in st["gut"])
    blood_g = st["gluc_g"] + (st["liver_g"] if absorbing else min(st["liver_g"], LIVER_OUT_G_MIN / 60.0 * dt))
    # the protein burned is what the body must MAKE glucose from: Dulloo's P of the energy when the blood
    # sugar has to be made, the fed share (0.10) when the carbohydrate on hand covers the glucose demand
    fc, ff, fp = fuel_split(demand_J / dt, mass_kg, st["glyc_g"], st["gluc_g"], True, pmax_w,
                            st["p_fast"])
    need_g = OBLIG_GLUC_G_DAY / 86400.0 * dt
    cov = min(blood_g / need_g, 1.0)
    fp = st["p_fast"] + (PROTEIN_SHARE_FED - st["p_fast"]) * cov
    # the muscle spends its glycogen where it works, in step with the relative intensity; the
    # rest of the carbohydrate comes from the blood and the liver
    pmax = pmax_w if pmax_w is not None else PMAX_W_PER_KG * mass_kg
    mshare = min(max((demand_J / dt / pmax - MUSCLE_REST_INTEN) / (1.0 - MUSCLE_REST_INTEN), 0.0), 1.0)
    muscle = max(st["glyc_g"] - st["liver_g"], 0.0)
    fj = FUEL["fat"]["kj_g"] * 1000.0
    pj = FUEL["protein"]["kj_g"] * 1000.0
    fat_cap = FAT_OX_MAX_G_MIN / 60.0 * dt * fj
    prot_have = st["lean_g"] * pj
    prot_cap = PROT_OX_MAX_G_MIN / 60.0 * dt * pj
    j_p = min(J * fp, prot_have, prot_cap)           # protein first: it has the lowest ceiling
    rest = J - j_p
    j_c = rest * fc / max(fc + ff, 1e-12)
    j_f = rest - j_c
    g_mus_want = min(j_c / cj * mshare, muscle)          # the muscle's share of the carbohydrate, by intensity
    carb_have = (st["gluc_g"] + g_mus_want + (st["liver_g"] if absorbing else 0.0)) * cj
    # fat above its ceiling goes to carbohydrate; carbohydrate that is not
    # there goes to fat, up to the ceiling; what neither can pay is unmet
    j_f2 = min(j_f, fat_cap, st["fat_g"] * fj)
    j_c += j_f - j_f2
    j_c2 = min(j_c, carb_have)
    short = j_c - j_c2
    room_f = min(fat_cap, st["fat_g"] * fj) - j_f2
    take_f = min(short, max(room_f, 0.0))
    j_f2 += take_f
    short -= take_f
    # protein covers what is left (gluconeogenesis and starvation)
    extra_p = min(short, max(min(prot_have, prot_cap) - j_p, 0.0))
    j_p += extra_p
    short -= extra_p
    delivered = 0.0
    g = j_c2 / cj
    use = min(g, st["gluc_g"])
    st["gluc_g"] -= use
    g_rest = g - use
    g_mus = min(g_rest, g_mus_want)                    # local muscle glycogen first, then the liver's
    g_liv = min(g_rest - g_mus, st["liver_g"] if absorbing else 0.0)
    g_gl = min(g_mus + g_liv, st["glyc_g"])
    g = use + g_gl
    st["glyc_g"] -= g_gl
    st["liver_g"] -= g_liv
    _bind(st, "glyc", -g_gl)
    delivered += _oxidise(st, "carb", g, out)
    gf = j_f2 / fj
    st["fat_g"] -= gf
    _bind(st, "fat", -gf)
    delivered += _oxidise(st, "fat", gf, out)
    gp = j_p / pj
    st["lean_g"] -= gp
    _bind(st, "protein", -gp)
    delivered += _oxidise(st, "protein", gp, out)
    # the blood sugar is kept up by gluconeogenesis as long as the body can pay what is asked of it
    st["gng_cover"] = 1.0 if demand_J <= 0.0 else max(0.0, 1.0 - max(short, 0.0) / demand_J)
    out["delivered_J"] += delivered + (demand_J - J)
    out["unmet_J"] = max(short, 0.0)


def _kidneys(st, dt):
    """Water out of the body into the bladder. The OBLIGATORY urine is the solute waiting to be
    excreted over the most concentrated urine the kidney can make (solute / U_max: protein burned,
    salt eaten); on top, the FREE urine follows how far the body is above the water its tissue holds."""
    w0 = st["water0_ml"]
    ref = st.get("water_ref_ml", w0)
    pool = st.get("solute_mosm", 0.0)
    out_mosm = pool * (1.0 - 2.0 ** (-dt / SOLUTE_TAU_S))
    st["solute_mosm"] = pool - out_mosm
    obl = out_mosm / (st.get("u_max", U_MAX_MOSM_KG) / 1000.0)         # mOsm over mOsm/mL
    s = min(max(1.0 + (st["water_ml"] - ref) / (0.02 * w0), 0.0), 4.0)
    ml = obl + FREE_URINE_ML_DAY * s / 86400.0 * dt
    ml = min(ml, max(st["water_ml"], 0.0))
    st["water_ml"] -= ml
    st["bladder_ml"] += ml
    if st["bladder_ml"] > BLADDER_MAX_ML:           # never grows without bound
        extra = st["bladder_ml"] - BLADDER_MAX_ML
        st["bladder_ml"] = BLADDER_MAX_ML
        st["leak_ml"] += extra


def step(st, dt, demand_W, mass_kg=None, pmax_w=None, water_loss_ml=0.0):
    """One call = `dt` seconds of the whole digestive and metabolic life.

    `demand_W` is P_total of energetics.py. `water_loss_ml` is what the
    heat law's skin and breath took (it is taken here, from the tank).
    Returns a dict: delivered_J (paid to the demand), tef_J (extra heat from
    digestion, to the torso), heat_J (all heat made here), o2_L, co2_L,
    co2_g, o2_g, h2o_ml, unmet_J, capacity (0..1 share of the demand the
    tanks could pay), signals.
    """
    mass_kg = st["mass0_kg"] if mass_kg is None else mass_kg
    out = {"delivered_J": 0.0, "tef_J": 0.0, "heat_J": 0.0, "o2_L": 0.0, "co2_L": 0.0,
           "co2_g": 0.0, "o2_g": 0.0, "h2o_ml": 0.0, "unmet_J": 0.0}
    _empty(st, dt)
    _absorb(st, dt, out)
    _burn(st, max(demand_W, 0.0) * dt, dt, mass_kg, out, pmax_w)
    st["water_ml"] -= water_loss_ml
    _kidneys(st, dt)
    # ketones follow the liver's glycogen going (insulin falls): toward their ceiling with a day's lag
    tgt = KETONE_MM_MAX * (1.0 - min(max(st["liver_g"] / (0.3 * st["liver_cap_g"]), 0.0), 1.0)) \
        if st["liver_cap_g"] > 0.0 else KETONE_MM_MAX
    st["keto_mM"] += (tgt - st["keto_mM"]) * (1.0 - 2.0 ** (-dt / KETONE_TAU_S))
    if not st["gut"] and not any(st["si"].get(m, 0.0) > 1e-9 for m in MACROS):
        st["t_empty_s"] += dt
    books = st["books"]
    books["heat_J"] += out["heat_J"]
    dem = max(demand_W, 0.0) * dt
    out["capacity"] = 1.0 if dem <= 0 else max(0.0, 1.0 - out["unmet_J"] / dem)
    out["signals"] = signals(st, mass_kg)
    return out


# -------------------------------------------------------------- the books --
def stores_J(st):
    """Chemical energy (J) held in the body's tanks, gut, colon and urine:
    the 'stores' term of total_energy."""
    e = (st["glyc_g"] + st["gluc_g"]) * GE_KJ["carb"] + st["fat_g"] * GE_KJ["fat"] \
        + st["lean_g"] * GE_KJ["protein"] + st["etoh_g"] * GE_KJ["alcohol"]
    e *= 1000.0
    for it in st["gut"]:
        e += _energy_of(it) * it["rem"]
    for m in MACROS:
        e += st["si"].get(m, 0.0) * GE_KJ[m] * 1000.0
    return e + st["colon_J"] + st["urine_J"]


def stores_g(st):
    """Mass (g) held in the tanks, gut, water, bladder and colon."""
    g = st["glyc_g"] + st["gluc_g"] + st["fat_g"] + st["lean_g"] + st["etoh_g"] \
        + st["water_ml"] + st["bladder_ml"] + st["urea_g"] + st["colon_g"]
    for it in st["gut"]:
        g += (sum(it["m0"].values()) + it["water0"]) * it["rem"]
    g += sum(st["si"].get(m, 0.0) for m in MACROS) + st["si"]["water"]
    return g


def meal_split(rec):
    """Closed-form energy split of one food (J): GE, faeces, urine (if the
    absorbed protein is all burned), ME, TEF heat. GE = ME + faeces + urine."""
    cook = rec.get("cook", 1.0)
    ge = faeces = urine = tef = 0.0
    for m in MACROS:
        g = rec.get(m, 0.0)
        d = digestibility(m, cook)
        ge += g * GE_KJ[m] * 1000.0
        faeces += g * (1.0 - d) * GE_KJ[m] * 1000.0
        if m == "protein":
            fuel_e = g * d * URINE_KJ_PER_G_PROTEIN * 1000.0
            urine += fuel_e
        tef += g * d * TEF[m] * FUEL[{"fibre": "carb"}.get(m, m)]["kj_g"] * 1000.0
    return {"GE": ge, "faeces": faeces, "urine": urine, "ME": ge - faeces - urine,
            "TEF": tef}


def weir_kj_per_l(rq):
    """Weir (1949) without the protein term, kJ per litre of O2."""
    return 16.318 + 4.602 * rq


# ---------------------------------------------------------------- signals --
def deficit_ml(st):
    """Body water short of what the tissue that is left holds when hydrated, mL."""
    return max(st.get("water_ref_ml", st["water0_ml"]) - st["water_ml"], 0.0)


def deficit_pct(st, mass_kg=None):
    """Body water lost, percent of body mass."""
    mass_kg = st["mass0_kg"] if mass_kg is None else mass_kg
    return deficit_ml(st) / (mass_kg * 1000.0) * 100.0


def deficit_tbw_pct(st):
    """Body water lost, percent of the TOTAL BODY WATER the body began with (the unit of E38)."""
    return deficit_ml(st) / st["water0_ml"] * 100.0


def thirst(st, mass_kg=None):
    return min(max((deficit_pct(st, mass_kg) - 0.5) / 2.0, 0.0), 1.0)


def hunger(st):
    """0..1 from the glycogen share, the circulating glucose and the time
    since the gut was last busy (all numbers (u))."""
    share = st["liver_g"] / max(st["liver_cap_g"], 1e-9) if "liver_g" in st else st["glyc_g"] / max(st["glyc_cap_g"], 1e-9)
    low = min(max((0.8 - share) / 0.7, 0.0), 1.0)           # the LIVER's glycogen is what the blood sugar (and the gut-brain) reads
    # BLOOD glucose, not the raw tank: a resting body's tank empties in about 85 min (the liver pays
    # 0.05 g/min against about 0.11 g/min of resting carbohydrate demand) while the blood is held (reply 16).
    glu = min(max((GLUC_MM_FED - plasma_glucose_mM(st)) / GLUC_MM_FED, 0.0), 1.0)
    idle = min(st["t_empty_s"] / (5.0 * 3600.0), 1.0)
    return min(max(0.55 * low + 0.25 * glu + 0.2 * idle * low + 0.1 * idle, 0.0), 1.0)


def signals(st, mass_kg=None):
    return {"thirst": thirst(st, mass_kg), "hunger": hunger(st),
            "bladder": min(st["bladder_ml"] / BLADDER_COMFORT_ML, 1.5),
            "glyc_share": st["glyc_g"] / max(st["glyc_cap_g"], 1e-9)}


def void_bladder(st):
    """The act of passing water: returns (ml, urea_g, chemical_J) that leave
    the body and become matter on the floor (the pour topic places it)."""
    ml, urea, j = st["bladder_ml"], st["urea_g"], st["urine_J"]
    st["bladder_ml"] = st["urea_g"] = st["urine_J"] = 0.0
    return ml, urea, j


def void_colon(st):
    g, j = st["colon_g"], st["colon_J"]
    st["colon_g"] = st["colon_J"] = 0.0
    return g, j


def rq_of(out):
    return out["co2_L"] / out["o2_L"] if out["o2_L"] > 0 else 0.0


# ------------------------------------------------- E38: the consequences -----
def _interp(x, pts):
    """Piecewise-linear, flat beyond the ends (the numpy-free np.interp)."""
    if x <= pts[0][0]:
        return pts[0][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def fit_water(st):
    """The share of consciousness a dehydrated body keeps, 0..1, from the percent of TOTAL BODY WATER
    lost: 1 to 5, 0.8 at 10, 0.55 at 17, 0 at the person's death line (25 percent). Impairment before
    that is CAPACITY (`endurance_factor`), not this."""
    d = st.get("tbw_death_pct", TBW_DEATH_PCT)
    x = deficit_tbw_pct(st)
    if x >= d:
        return 0.0
    # the frail line comes in earlier: the curve is stretched onto it, so 0.55 sits at 17/25 of the line
    k = TBW_DEATH_PCT / d
    return _interp(x * k, FIT_WATER + ((TBW_DEATH_PCT, 0.0),))


def protein_left(st):
    """p: the protein the body still holds over what a whole body held."""
    return min(max(st["lean_g"] / st["lean0_g"], 0.0), 1.0) if st.get("lean0_g") else 1.0


def fit_starve(st):
    """Starvation's share of consciousness: 1 until the protein left p is within P_DEATH_BAND of this
    person's p_death, then 0 over the last days; also 0 when the lipid is gone (under about 1 kg)."""
    p = protein_left(st)
    f_p = min(max((p - st["p_death"]) / P_DEATH_BAND, 0.0), 1.0) if st.get("lean0_g") else 1.0
    f_l = min(max((st["fat_g"] - LIPID_DEATH_G) / LIPID_FIT_SPAN_G, 0.0), 1.0)
    return min(f_p, f_l)


def plasma_glucose_mM(st):
    """Blood glucose: the tank's own while there is some, else what gluconeogenesis holds as long as it
    can pay (GLUC_MM_GNG x the share of the demand the stores met)."""
    tank = GLUC_MM_FED * min(max(st["gluc_g"] / GLUC_TARGET_G, 0.0), 1.0)
    return max(tank, GLUC_MM_GNG * st.get("gng_cover", 1.0) * (1.0 if st["lean_g"] > 0.0 else 0.0))


def ketones_mM(st):
    return st.get("keto_mM", 0.0)


def fit_glucose(st):
    """Consciousness from the brain's fuel, glucose plus ketones, mM: symptoms at 3.2 / 2.8 / 2.7,
    coma below about 1."""
    return _interp(plasma_glucose_mM(st) + ketones_mM(st), FIT_GLUCOSE)


def fits(st):
    """The three fits of the stores, for the body law's `fit` record."""
    return {"water": float(fit_water(st)), "starve": float(fit_starve(st)), "glucose": float(fit_glucose(st))}


def strength_factor(st):
    """Muscle force left by starvation: about the protein left (grip 0.81 and 0.72 at p 0.80 and 0.73).
    Dehydration leaves strength unchanged."""
    return protein_left(st) ** STRENGTH_EXP


def aerobic_factor(st, T_skin_C=33.0):
    """Aerobic capacity left by dehydration: from 2 percent of body mass, more the warmer the skin
    (-12 percent at 4 percent and 30 C, -23 percent at 40 C, none in cold air)."""
    over = deficit_pct(st) - AEROBIC_FREE_PCT
    if over <= 0.0:
        return 1.0
    k = _interp(T_skin_C, AEROBIC_LOSS_PER_PCT)
    return max(1.0 - k * over / 100.0, 0.1)


def endurance_factor(st, T_skin_C=33.0):
    """Endurance left: starvation's p^3.5 (Harvard 0.52 and 0.28 at p 0.80 and 0.73) times
    dehydration's aerobic loss."""
    return protein_left(st) ** ENDURANCE_EXP * aerobic_factor(st, T_skin_C)


def adapt(st):
    """The share of the basal heat a long fast takes away (about 25 percent over the first month of a
    total fast), by the tissue lost; 0 for a body that is not losing tissue, exactly."""
    t = st["fat_g"] / LIPID_FRAC_ADIPOSE + st["lean_g"] / LEAN_PROTEIN_FRAC
    lost = 1.0 - t / st["tissue0_g"]
    return ADAPT_MAX * min(max(lost / ADAPT_LOSS, 0.0), 1.0)
