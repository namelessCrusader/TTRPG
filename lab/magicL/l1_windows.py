"""M-Lab 1 window solver for the Bucket A dials of the Level 1 target sheet v1.4 (run 2).

Source of the method: references/mark_1_reply_11.md section 2 and docs/magic-level1-sheet.md
section 7.  Each Bucket A dial is bounded from one side by human-scale usability (the cases
that must work) and from the other side by A2 (warm granite, water and air stay inert) and
G4 (a 1 GJ bolt, lava, deep crust and a star's core open no doorway and start no runaway).
The surviving [min, max] is the window; the geometric middle is the pick; G6 asks that the
window span a factor of 2 to 10.

Rules kept here (owner rules, 2026-12-02):
  * A bound is an explicit inequality in physical units.  The inputs it uses are read through
    Ctx.v(name), so the list of inputs and the weakest provenance of each bound are recorded by
    the code, not typed by hand.  A bound that reads another dial's edge (the joint A2 window)
    takes the status of the edge it reads.
  * Every input has a source or is marked U (unverified).  ASM marks a value the sheet itself
    declared ASSUMED (and every value an owner option supplies).  A bound that needs a decision
    nobody has made is OPEN: it carries the question, may carry a sensitivity table, and never
    enters the window.
  * Directions follow the inequality.  The sheet's table now does too (finding F5 of run 1 is closed).
  * No special case or trope rule: every bound is arithmetic on stated quantities.
  * Nothing is tuned to open a window.  Where an owner item changes a window, the window is shown
    under each option (OPTIONS below); the default is the sheet's own ASSUMED default.

Run 2 changes against run 1 (sheet v1.1): see CHANGES at the end of this docstring block and the
section "Run 1 to run 2" of the report.

Run:  python l1_windows.py [--out PATH]   (writes the report; default lab/results/magicL/M1/report.md)
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

# --------------------------------------------------------------------------------------------
# Constants (CODATA 2018 exact or recommended values)
# --------------------------------------------------------------------------------------------
H_PLANCK = 6.62607015e-34      # J s, exact
K_B = 1.380649e-23             # J/K, exact
E_CHARGE = 1.602176634e-19     # C, exact
C_LIGHT = 299792458.0          # m/s, exact
MU0 = 1.25663706212e-6         # H/m, CODATA 2018
ALPHA_EM = 1.0 / 137.035999084  # CODATA 2018
PHI0 = H_PLANCK / (2.0 * E_CHARGE)  # Wb, flux quantum h/2e, 2.0678e-15

# --------------------------------------------------------------------------------------------
# Inputs.  status: SRC = cited to a repo document or a standard value, ASM = the sheet's own
# ASSUMED (or an owner option), U = unverified (needs a source).  Rank gives the weakest status.
# --------------------------------------------------------------------------------------------
SRC, ASM, U = "SRC", "ASM", "U"
_RANK = {SRC: 0, ASM: 1, U: 2}


@dataclass(frozen=True)
class Inp:
    name: str
    value: float
    unit: str
    status: str
    source: str


INPUTS: Dict[str, Inp] = {}


def _inp(name, value, unit, status, source):
    assert name not in INPUTS, name
    INPUTS[name] = Inp(name, value, unit, status, source)


# grid and cadence (sheet, Grid and section 8)
_inp("dx", 0.05, "m", SRC, "level1 sheet, Grid")
_inp("dt", 0.025, "s", SRC, "level1 sheet, Grid")
_inp("m5_ticks", 40, "ticks", ASM, "level1 sheet section 8: slow cadence 40 ticks, ASSUMED (notes 8)")
# A2: stores (gem class, sizes: owner item O1)
_inp("E_spark_min", 1.0e3, "J", SRC, "reply 11 section 2 ('spark costs kJ-100 kJ'); sheet A2")
_inp("E_spark_max", 1.0e5, "J", SRC, "reply 11 section 2; sheet A2")
_inp("m_gem", 0.1, "kg", ASM, "sheet A2: 1 kJ spark, 0.1 kg gem, ASM (owner item O1)")
_inp("M_ore", 1.0e3, "kg", ASM, "sheet A2: 1e3 kg ore, ASM (owner item O1)")
_inp("E_G4_bolt", 1.0e9, "J", SRC, "reply 11 section 2 ('1 GJ lightning bolt'); sheet A2 and G4")
_inp("G6_factor", 2.0, "1", SRC, "G6: a phenomenon must hold over a factor of 2-10 in its parameters (docs/magic-science.md G6)")
# wood ignition by contact (A2 lower, case 'a contact gem lights wood within seconds')
_inp("t_ignite", 10.0, "s", U, "'within seconds' read as at most 10 s")
_inp("k_rho_c_wood", 1.2e5, "W2 s/(m4 K2)", U, "wood k 0.14 W/m/K x rho 500 kg/m3 x c 1.7 kJ/kg/K (u), thermally thick slab")
_inp("dT_ignite", 330.0, "K", U, "piloted ignition about 350 C from 20 C (u)")
_inp("A_contact", 1.0e-4, "m2", U, "1 cm2 contact patch (u)")
_inp("f_transfer", 0.5, "1", U, "share of the gem's heat that enters the wood face (u)")
# store law (IR5 v1.4) and lava: magnetite is Bucket B (sheet B8, all (u)); gem class is the A2 pick
_inp("B_ext_min", 25e-6, "T", SRC, "sheet B7 (Q1.2): 25-65 microtesla analogue")
_inp("B_ext_max", 65e-6, "T", SRC, "sheet B7 (Q1.2)")
_inp("B_regional", 0.35, "T", ASM, "notes 3: regional energy density 0.05 MJ/m3 (Q13 'moderate', a recommendation) gives sqrt(2 mu0 u) = 0.35 T")
_inp("Bc0_magnetite", 0.056, "T", U, "sheet B8: B_c0 = 0.056 T (u)")
_inp("e1_magnetite", 2.6, "J/kg", U, "sheet B8 / notes 6: K1 = 1.35e4 J/m3 over rho = 5.2e3 (u)")
_inp("Ms_magnetite", 4.8e5, "A/m", U, "sheet B8: m_1 n_c = 4.8e5 A/m (u)")
_inp("rho_magnetite", 5.2e3, "kg/m3", U, "notes 6 (u)")
_inp("Tc_magnetite", 858.0, "K", SRC, "sheet B5: Curie 858 K magnetite")
_inp("rho_gem", 3.0e3, "kg/m3", U, "notes 3: gem-class density (u)")
_inp("Ms_gem", 5.0e5, "A/m", U, "notes 3: M_s like magnetite (u)")
_inp("N_demag", 1.0 / 3.0, "1", ASM, "sheet T5: N_d = 1/3 (ASSUMED)")
_inp("M_lava_mag", 5.0e7, "kg", U, "one small flow: 1e6 m3 x 2.7e3 kg/m3 x 2% magnetite (u); order of magnitude only")
# A3: body (burst time: owner item O3)
_inp("E_burst", 3.0e4, "J", SRC, "Q12 in docs/magic-design.md: thrown-rock scale, about 30 kJ burst")
_inp("P_peak_max", 2.5e3, "W", U, "sheet B2: 1-2.5 kW peak for seconds (u)")
_inp("P_peak_min", 1.0e3, "W", U, "sheet B2")
_inp("Q_body_max", 1.2e6, "J", U, "docs/magic-design.md 2.5: about 1.2 MJ of waste before organ damage (5 K x 245 kJ/K, c 3.5 kJ/kg/K (u)); Q6: 1 MJ warms 70 kg about 4 K")
_inp("E_fireball", 9.0e8, "J", SRC, "case C26: 0.9 GJ effect; docs/magic-design.md Q14")
_inp("m_body", 70.0, "kg", SRC, "Q6 (70 kg body)")
_inp("c_body", 3.5e3, "J/(kg K)", U, "docs/magic-design.md 2.5, (u)")
# A1 / A7: weak link (lightning pump: owner item O5)
_inp("leak_max", 1.0e-3, "1", ASM, "sheet A1: leak <= 1e-3, ASSUMED at the C189 scale")
_inp("k_x_quote", 1.0e-2, "1", ASM, "sheet A1 quotes g_M <= 6.3 at k_x = 1e-2 (the R6.1 value; not a pick)")
_inp("g_M_ref", 1.0, "1", ASM, "reference point g_M = 1 (alpha_M = alpha_EM) for the k_x and ring edges; the sheet picks A7 at g_M = 1")
_inp("theta_compass", math.radians(0.5), "rad", U, "a visible compass twitch of 0.5 degree (u)")
_inp("V_cast", 1.0, "m3", U, "volume over which a strong casting's field energy sits (u)")
# A4, A5 (casting band, hum, light-like: owner item O6; default = option (a))
_inp("f_hum", 100.0, "Hz", ASM, "sheet A4: hum 100 Hz, ASSUMED (O6)")
_inp("f_cast_ref", 1.0e8, "Hz", ASM, "sheet A4: reference casting frequency 100 MHz, ASSUMED (O6, band centre)")
_inp("f_band_top", 1.0e9, "Hz", ASM, "sheet A5: casting band top 1 GHz, ASSUMED (O6)")
_inp("f_band_bot", 1.0e6, "Hz", ASM, "sheet O6(a): band 1 MHz to 1 GHz, ASSUMED")
_inp("beta_ll", 0.99, "1", ASM, "sheet A4: light-like means v_g >= 0.99 c, ASSUMED (O6)")
_inp("f_brain_30", 30.0, "Hz", SRC, "sheet A5, Q2.4: brain 1 and 30 Hz")
_inp("f_brain_100", 100.0, "Hz", U, "sheet A5: 100 Hz (u, Nunez)")
_inp("T_cold_env", 275.0, "K", U, "sheet A5, A10: coldest ordinary environment 275 K (u)")
_inp("v_pack_lo", 10.0, "m/s", U, "case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only)")
_inp("v_pack_hi", 99.0, "m/s", U, "case C187 'tens of m/s' read as 10-99 m/s (O2 knife check only)")
# A6: doorway ring and gate
_inp("R_ring", 0.1, "m", U, "a hand-built ring of 10 cm radius (u)")
_inp("a_wire", 5.0e-3, "m", U, "wire radius 5 mm (u)")
_inp("I_bolt", 3.0e4, "A", U, "sheet notes 6: lightning tens of kA (u)")
_inp("k_x_pick", 1.0e-4, "1", ASM, "sheet A7 pick (owner option O5(b)); used only for the W_bolt reference row")
_inp("ns_gate_frac", 0.5, "1", ASM, "sheet T7 gate (i): n_s >= n_s0/2 all round; the half is ASSUMED")
_inp("T_lightning", 3.0e4, "K", U, "notes 6: lightning channel 3e4 K (u)")
_inp("T_magma", 1.4e3, "K", U, "notes 6: magma 1,400 K (u)")
_inp("T_crust", 275.0, "K", U, "notes 6: deep crust 275 K (u)")
_inp("T_sun_core", 1.5e7, "K", U, "notes 6: sun's core 1.5e7 K (u)")
_inp("T_room", 300.0, "K", SRC, "B6 uses 300 K")
# A9 retention
_inp("n_ret_lo", 40.0, "kT", SRC, "case C151, sheet A9: retention over 40-43 kT")
_inp("n_ret_hi", 43.0, "kT", SRC, "case C151, sheet A9")
# A10
_inp("lambda_cells_max", 1.0, "cells", ASM, "sheet A10: lambda_L <= dx, ASM (R0 T10 asks only for sharp borders)")


# --------------------------------------------------------------------------------------------
# Owner options.  An option supplies input values (status ASM: a world choice) and the sheet's own
# pick for that option, so the solver can check the sheet's hand arithmetic.
# --------------------------------------------------------------------------------------------
def _o(name, value, unit, source):
    return Inp(name, value, unit, ASM, source)


@dataclass(frozen=True)
class Option:
    item: str
    key: str
    label: str
    overrides: Tuple[Inp, ...]
    sheet_picks: Tuple[Tuple[str, float], ...] = ()
    recommended: bool = False


OPTIONS: List[Option] = [
    Option("O1", "a", "0.1 kg gem, 1e3 kg ore (sheet default)",
           (_o("m_gem", 0.1, "kg", "O1(a)"), _o("M_ore", 1.0e3, "kg", "O1(a)")),
           (("A2e", 3.7e4), ("A2r", 7.4), ("A2p", 2.7e5)), True),
    Option("O1", "b", "1 kg gem, 1e3 kg ore",
           (_o("m_gem", 1.0, "kg", "O1(b)"), _o("M_ore", 1.0e3, "kg", "O1(b)")),
           (("A2e", 7.9e3), ("A2r", 16.0), ("A2p", 1.3e5))),
    Option("O1", "c", "chemical-like e_1 = 1e6 J/kg (Q14 option 1), 0.1 kg gem, ore 125 kg (the sheet's own ore cap)",
           (_o("m_gem", 0.1, "kg", "O1(c)"), _o("M_ore", 125.0, "kg", "O1(c): ore deposits under 125 kg (notes 9)"),
            _o("e1_pin", 1.0e6, "J/kg", "O1(c): e_1 = 1e6 J/kg (Q14 option 1)")),
           (("A2e", 1.0e6), ("A2r", 4.0))),
    Option("O3", "a", "burst about 10 s", (_o("t_burst", 10.0, "s", "O3(a)"),)),
    Option("O3", "b", "burst about 30 s", (_o("t_burst", 30.0, "s", "O3(b)"),), (), True),
    Option("O3", "c", "burst about 60 s", (_o("t_burst", 60.0, "s", "O3(c)"),)),
    Option("O5", "a", "bolt pumps under 1 kJ (k_x g_M <= 1e-3)", (_o("E_allow", 1.0e3, "J", "O5(a)"),),
           (("A7", 3.0e-5),)),
    Option("O5", "b", "bolt pumps under 100 kJ (k_x g_M <= 1e-2)", (_o("E_allow", 1.0e5, "J", "O5(b)"),),
           (("A7", 1.0e-4),), True),
    Option("O5", "c", "bolt pumps under 10 MJ (k_x g_M <= 0.1)", (_o("E_allow", 1.0e7, "J", "O5(c)"),),
           (("A7", 3.0e-4),)),
    Option("O6", "a", "band 1 MHz to 1 GHz, hum 100 Hz, light-like 0.99 c",
           (_o("f_hum", 100.0, "Hz", "O6(a)"), _o("f_cast_ref", 1.0e8, "Hz", "O6(a)"),
            _o("f_band_top", 1.0e9, "Hz", "O6(a)"), _o("f_band_bot", 1.0e6, "Hz", "O6(a)"),
            _o("beta_ll", 0.99, "1", "O6(a)")),
           (("A4", 3.7e-4), ("A5", 1.0e11)), True),
    Option("O6", "b", "band 1 kHz to 1 MHz, hum 100 Hz, light-like 0.9 c",
           (_o("f_hum", 100.0, "Hz", "O6(b)"), _o("f_cast_ref", 1.0e5, "Hz", "O6(b)"),
            _o("f_band_top", 1.0e6, "Hz", "O6(b)"), _o("f_band_bot", 1.0e3, "Hz", "O6(b)"),
            _o("beta_ll", 0.9, "1", "O6(b)")),
           (("A4", 0.021), ("A5", 3.4e9))),
    Option("O6", "c", "band 1 to 100 GHz, hum 100 Hz, light-like 0.999 c",
           (_o("f_hum", 100.0, "Hz", "O6(c)"), _o("f_cast_ref", 1.0e10, "Hz", "O6(c)"),
            _o("f_band_top", 1.0e11, "Hz", "O6(c)"), _o("f_band_bot", 1.0e9, "Hz", "O6(c)"),
            _o("beta_ll", 0.999, "1", "O6(c)")),
           (("A4", 2.1e-5), ("A5", 1.1e12))),
]
# dials each owner item changes
ITEM_DIALS = {"O1": ["A2e", "A2r", "A2p"], "O3": ["A3"], "O5": ["A7"], "O6": ["A4", "A5"]}
ITEM_TITLE = {"O1": "gem class and sizes (A2)", "O3": "burst time (A3)", "O5": "lightning pump (A7, A1)",
              "O6": "casting band, hum, light-like speed (A4, A5)"}
# the sheet's picks at its defaults (O1(a), O5(b), O6(a)); values as written in the sheet
SHEET_DEFAULT_PICKS = {"A2e": 3.7e4, "A2r": 7.4, "A2p": 2.7e5, "A4": 3.7e-4, "A5": 1.0e11, "A7": 1.0e-4}


def option_overrides(item: str, key: str) -> Dict[str, Inp]:
    for o in OPTIONS:
        if o.item == item and o.key == key:
            return {i.name: i for i in o.overrides}
    raise KeyError((item, key))


def _merge(*items) -> Dict[str, Inp]:
    out: Dict[str, Inp] = {}
    for it in items:
        out.update(it)
    return out


@dataclass
class Dial:
    id: str
    symbol: str
    unit: str
    sheet_row: str
    log: bool = True


@dataclass
class Bound:
    id: str
    dial: str
    side: str                     # "lower" or "upper" (direction of the inequality on the dial)
    case: str                     # the cases and rules that force it
    kind: str                     # [use], [A2], [G4] as in the sheet, or "derived"
    ineq: str                     # the inequality in words and symbols
    source: str
    fn: Callable[["Ctx"], Optional[float]]
    open_q: Optional[str] = None  # the question that makes the bound OPEN while its inputs are missing
    sens: Optional[Callable[["Ctx"], Tuple[Tuple[str, ...], List[Tuple]]]] = None


DIALS: Dict[str, Dial] = {}
BOUNDS: List[Bound] = []


def _dial(*a, **k):
    d = Dial(*a, **k)
    DIALS[d.id] = d
    return d


def _bound(*a, **k):
    b = Bound(*a, **k)
    BOUNDS.append(b)
    return b


@dataclass
class Evaluated:
    bound: Bound
    value: Optional[float]
    inputs: Tuple[str, ...]
    status: str                   # SRC, ASM, U, or OPEN


class Ctx:
    """Evaluation context.  `overrides` replaces inputs (an owner option) or adds optional ones."""

    def __init__(self, overrides: Optional[Dict[str, Inp]] = None):
        self.ov: Dict[str, Inp] = dict(overrides or {})
        self._used: List[str] = []
        self._cache: Dict[Tuple[str, str], Tuple[Optional[float], Tuple[str, ...]]] = {}

    def inp(self, name: str) -> Inp:
        return self.ov[name] if name in self.ov else INPUTS[name]

    def v(self, name: str) -> float:
        self._used.append(name)
        return self.inp(name).value

    def opt(self, name: str) -> Optional[float]:
        """An input an owner option may supply; None when no option set it (the bound is then OPEN)."""
        if name in self.ov or name in INPUTS:
            return self.v(name)
        return None

    def lo(self, dial: str) -> Optional[float]:
        return self._side(dial, "lower")

    def hi(self, dial: str) -> Optional[float]:
        return self._side(dial, "upper")

    def _side(self, dial, side):
        key = (dial, side)
        if key not in self._cache:
            saved = self._used
            self._used = []
            evs = [e for e in self.evaluate_side(dial, side) if e.value is not None]
            self._used = saved
            if not evs:
                self._cache[key] = (None, ())
            else:
                best = (max if side == "lower" else min)(evs, key=lambda e: e.value)
                self._cache[key] = (best.value, best.inputs)
        val, inputs = self._cache[key]
        self._used.extend(inputs)             # the status of an edge travels with it
        return val

    def evaluate(self, b: Bound) -> Evaluated:
        saved = self._used
        self._used = []
        val = b.fn(self)
        used = tuple(dict.fromkeys(self._used))
        self._used = saved
        if val is None:
            return Evaluated(b, None, used, "OPEN")
        status = max((self.inp(n).status for n in used), key=lambda s: _RANK[s], default=SRC)
        return Evaluated(b, val, used, status)

    def evaluate_side(self, dial: str, side: str) -> List[Evaluated]:
        return [self.evaluate(b) for b in BOUNDS if b.dial == dial and b.side == side]


# --------------------------------------------------------------------------------------------
# Window
# --------------------------------------------------------------------------------------------
@dataclass
class Window:
    dial: str
    lo: Optional[float]
    hi: Optional[float]
    lo_id: Optional[str]
    hi_id: Optional[str]
    ratio: Optional[float]
    geomid: Optional[float]
    verdict: str
    evaluated: List[Evaluated] = field(default_factory=list)


def classify(lo, hi):
    """Verdict on a window.  EMPTY: hi < lo.  KNIFE: ratio below 2 (G6 fails).  NARROW: 2 to 10.
    OK: 10 or more.  ONE-SIDED: one bound missing.  UNBOUNDED: both missing."""
    if lo is None and hi is None:
        return "UNBOUNDED", None, None
    if lo is None or hi is None:
        return "ONE-SIDED", None, None
    if hi < lo:
        return "EMPTY", (hi / lo if lo > 0 else None), None
    ratio = hi / lo if lo > 0 else math.inf
    mid = math.sqrt(lo * hi) if lo > 0 and hi > 0 else None
    g6 = INPUTS["G6_factor"].value
    if ratio < g6:
        return "KNIFE", ratio, mid
    if ratio < 10.0:
        return "NARROW", ratio, mid
    return "OK", ratio, mid


def solve(dial: str, overrides: Optional[Dict[str, Inp]] = None, only_status: Optional[str] = None) -> Window:
    """Solve one dial.  only_status='SRC' keeps only fully sourced bounds (the strict window)."""
    ctx = Ctx(overrides)
    evs = ctx.evaluate_side(dial, "lower") + ctx.evaluate_side(dial, "upper")
    use = [e for e in evs if e.value is not None and (only_status is None or e.status == only_status)]
    lows = [e for e in use if e.bound.side == "lower"]
    highs = [e for e in use if e.bound.side == "upper"]
    lo_e = max(lows, key=lambda e: e.value) if lows else None
    hi_e = min(highs, key=lambda e: e.value) if highs else None
    lo = lo_e.value if lo_e else None
    hi = hi_e.value if hi_e else None
    verdict, ratio, mid = classify(lo, hi)
    return Window(dial, lo, hi, lo_e.bound.id if lo_e else None, hi_e.bound.id if hi_e else None,
                  ratio, mid, verdict, evs)


# --------------------------------------------------------------------------------------------
# Physics helpers (each is arithmetic on stated quantities)
# --------------------------------------------------------------------------------------------
def ring_inductance(R, a):
    """Self-inductance of a thin circular ring, L = mu0 R (ln(8R/a) - 2) (Landau and Lifshitz,
    Electrodynamics of Continuous Media, section 33)."""
    return MU0 * R * (math.log(8.0 * R / a) - 2.0)


def phi0_magic(g_M):
    """Magic flux quantum h/(2 q_M), q_M = g_M e: the SI-analogue unit of the sheet (OQ1)."""
    return PHI0 / g_M


def store_target(B, T, Bc0, Tc):
    """IR5 target s_* = (1 - T/T_c)+^(1/2) tanh(B/B_c(T)), B_c(T) = B_c0 (1 - T/T_c)+ (sheet IR5).
    Signed in B (odd), |s_*| <= 1, linear in weak fields, zero at and above T_c."""
    u = 1.0 - T / Tc
    if u <= 0.0:
        return 0.0
    return math.sqrt(u) * math.tanh(B / (Bc0 * u))


def e_dm_per_kg(Ms, rho, Nd):
    """Local demagnetising energy per kg at s = 1: N_d mu0 M_s^2 / (2 rho) (sheet T5)."""
    return Nd * MU0 * Ms * Ms / (2.0 * rho)


def passive_cap(B, Ms, e1, rho, Nd):
    """Passive-write limit 2u = B m_1 n_c / (e_s rho), e_s = e_1 + e_dm: independent of T (notes 3)."""
    e_s = e1 + e_dm_per_kg(Ms, rho, Nd)
    return B * Ms / (e_s * rho)


def store_scan_max(B, Bc0, Tc, n=4000):
    """Largest |s_*| over temperature at field B (log grid in u = 1 - T/T_c from 1e-14 to 1)."""
    best, at = 0.0, 0.0
    for i in range(n + 1):
        u = 10.0 ** (-14.0 + 14.0 * i / n)
        s = store_target(B, Tc * (1.0 - u), Bc0, Tc)
        if s > best:
            best, at = s, u
    return best, at


def gate_open(T_ring, T_pair, ns_over_ns0, W, W_th, e_surg_paid, frac=0.5):
    """Doorway gate (sheet T7, D5, N26): all three, and no energy-density test.
    (i) T_ring < T_pair and n_s >= frac n_s0 all round; (ii) W >= W_th; (iii) E_surg paid."""
    return bool(T_ring < T_pair and ns_over_ns0 >= frac and W >= W_th and e_surg_paid)


def e_pair(W, W_th, L_ring, g_M=1.0):
    """E_pair = Phi_0M^2 (W^2 - W_th^2) / (2 L_ring), drawable above the threshold (sheet T7)."""
    return phi0_magic(g_M) ** 2 * (W * W - W_th * W_th) / (2.0 * L_ring)


def _delta_of_v(v):
    # delta = 1 - sqrt(1 - beta^2) = beta^2 / (1 + sqrt(1 - beta^2)), stable for beta ~ 1e-7.
    b2 = (v / C_LIGHT) ** 2
    return b2 / (1.0 + math.sqrt(1.0 - b2))


# --------------------------------------------------------------------------------------------
# Dials and bounds
# --------------------------------------------------------------------------------------------
# ---- A1 g_M ---------------------------------------------------------------------------------
_dial("A1", "g_M = q_M/e (alpha_M = alpha_EM g_M^2)", "1",
      "A1: ring-up 0.2-1 s [use]; leak [A2]; pump [G4]; pick none")


def _a1_u1(c):
    # speed leak k_x^2 g_M^4 / (16 pi^2) <= leak_max at the sheet's quoted k_x
    return math.sqrt(4.0 * math.pi * math.sqrt(c.v("leak_max")) / c.v("k_x_quote"))


def _a1_sens(c):
    leak = c.v("leak_max")
    rows = []
    for label, k in (("sheet quote", c.v("k_x_quote")), ("O5(a) pick", 3.0e-5), ("O5(b) pick", 1.0e-4),
                     ("O5(c) pick", 3.0e-4), ("compass floor", 1.13e-6)):
        g_leak = math.sqrt(4.0 * math.pi * math.sqrt(leak) / k)
        row = [label, f"{k:.3g}", f"{g_leak:.3g}"]
        for E in (1.0e3, 1.0e5, 1.0e7):
            row.append(f"{math.sqrt(E / INPUTS['E_G4_bolt'].value) / k:.3g}")
        rows.append(tuple(row))
    return ("k_x", "value", "g_M <= leak edge", "g_M <= pump edge, O5(a)", "O5(b)", "O5(c)"), rows


_bound("A1.U1", "A1", "upper", "C189 scale, D6 (the light leak)", "[A2]",
       "k_x^2 g_M^4 / (16 pi^2) <= leak_max at the sheet's quoted k_x: g_M <= sqrt(4 pi sqrt(leak_max) / k_x)",
       "sheet A1 (6.3), T3; leak threshold ASSUMED (C189 scale)", _a1_u1, sens=_a1_sens)
_bound("A1.U2", "A1", "upper", "C146, G4: no runaway in a lightning bolt (owner item O5)", "[G4]",
       "the pump k_x^2 g_M^2 E_bolt <= E_allow bounds the product eps_x = k_x g_M, so it reaches g_M only through "
       "the k_x pick: g_M <= sqrt(E_allow/E_bolt) / k_x (table)",
       "sheet A1, A7; O5", lambda c: None,
       open_q="O5: what energy may a 1 GJ bolt pump into the magic field?  The bound is on k_x g_M; on g_M alone "
              "it depends on the k_x pick (sensitivity table).", sens=_a1_sens)
_bound("A1.L1", "A1", "lower", "C183, C169 (ring-up 0.2-1 s)", "[use]",
       "ring-up time = stored energy / source power in [0.2, 1] s; R_rad(g_M) needs p_ref and the casting band",
       "sheet A1, P2, IR7", lambda c: None,
       open_q="OQ15: the brain's source normalisation p_ref (Q2.1 gives the order only); the casting band is now "
              "the ASSUMED default of O6 but p_ref is still open.")

# ---- A2 e_1, r = e_cap/e_1: one joint window under e_1 r M_ore <= E_bolt (C146) -----------------
_dial("A2e", "e_1 (J/kg), store energy per kg at s = 1", "J/kg",
      "A2 joint: e_1 >= E_spark/m_gem [use]; e_1 r M_ore <= E_bolt [G4]")
_dial("A2r", "r = e_cap / e_1 (cracking ratio)", "1", "A2 joint: r >= 2 [use, G6]; e_1 r M_ore <= E_bolt [G4]")
_dial("A2p", "e_cap = e_1 r (J/kg), the product", "J/kg", "A2 joint: the product e_1 r (derived coordinate)")

_bound("A2e.L1", "A2e", "lower", "reply 11 section 2 (a spark costs kJ to 100 kJ)", "[use]",
       "a held gem of at most m_gem holds a 1 kJ spark at s = 1: e_1 >= E_spark_min / m_gem",
       "sheet A2 (e_1 >= 1e4 J/kg)", lambda c: c.v("E_spark_min") / c.v("m_gem"))


def _wood(c):
    # Thermally thick slab: t_ig = (pi/4) k rho c dT^2 / q^2  ->  q = dT sqrt(pi k rho c / (4 t)).
    t, krc, dT, A, f = (c.v("t_ignite"), c.v("k_rho_c_wood"), c.v("dT_ignite"),
                        c.v("A_contact"), c.v("f_transfer"))
    q = dT * math.sqrt(math.pi * krc / (4.0 * t))
    E = q * A * t / f
    return E / c.v("m_gem")


_bound("A2e.L2", "A2e", "lower", "reply 11 section 2 (a contact gem lights wood within seconds)", "[use]",
       "heat delivered by contact in t_ignite at the ignition flux q = dT sqrt(pi k rho c / (4 t)): "
       "e_1 m_gem f_transfer >= q A t  (weaker than A2e.L1, shown so the case is not lost)",
       "thermal-slab ignition time (Carslaw and Jaeger; Babrauskas, Ignition Handbook), wood properties (u)", _wood)
_bound("A2e.P1", "A2e", "lower", "owner item O1(c): e_1 pinned to a chemical-like value", "[option]",
       "e_1 >= e1_pin (only when an option pins e_1)", "O1(c), Q14 option 1", lambda c: c.opt("e1_pin"),
       open_q="(inactive unless owner option O1(c) pins e_1)")
_bound("A2e.P2", "A2e", "upper", "owner item O1(c): e_1 pinned to a chemical-like value", "[option]",
       "e_1 <= e1_pin (only when an option pins e_1)", "O1(c), Q14 option 1", lambda c: c.opt("e1_pin"),
       open_q="(inactive unless owner option O1(c) pins e_1)")
_bound("A2e.U1", "A2e", "upper", "C146, G4: no planet-scale bomb from an ore body", "[G4]",
       "the joint product e_1 r M_ore <= E_bolt at the lowest r: e_1 <= E_bolt / (M_ore r_lo)",
       "sheet A2 (e_1 r <= 1e6 J/kg at 1 GJ, 1e3 kg ore); IR6",
       lambda c: (c.v("E_G4_bolt") / (c.v("M_ore") * c.lo("A2r"))) if c.lo("A2r") else None)
_bound("A2r.L1", "A2r", "lower", "G6, sheet T5 (e_cap >= e_1), IR6", "[use, G6]",
       "cracking is not a knife edge at full alignment: s_crack^2 = r >= G6 factor (2)",
       "G6; sheet T5", lambda c: c.v("G6_factor"))
_bound("A2r.U1", "A2r", "upper", "C146, G4: no planet-scale bomb from an ore body", "[G4]",
       "the joint product at the lowest e_1: r <= E_bolt / (M_ore e_1_lo)",
       "sheet A2; IR6",
       lambda c: (c.v("E_G4_bolt") / (c.v("M_ore") * c.lo("A2e"))) if c.lo("A2e") else None)
_bound("A2p.L1", "A2p", "lower", "derived: the corner of the two floors", "derived",
       "e_1 r >= e_1_lo r_lo", "A2e.L1, A2r.L1",
       lambda c: (c.lo("A2e") * c.lo("A2r")) if (c.lo("A2e") and c.lo("A2r")) else None)
_bound("A2p.U1", "A2p", "upper", "C146, G4: the whole store e_cap M_ore stays under one bolt", "[G4]",
       "e_1 r M_ore <= E_bolt: e_cap <= E_bolt / M_ore",
       "sheet A2; C146", lambda c: c.v("E_G4_bolt") / c.v("M_ore"))


# no IR5 bounds: IR5 v1.4 is signed and saturating, |s_*| <= 1 at every T (check_store_law), so the three
# bounds of run 1 that existed only because s_* was unbounded (A2e.U2, A2r.U2, A2r.L2) have no counterpart.

def joint_a2(overrides: Optional[Dict[str, Inp]] = None, sheet_pick: Optional[Tuple[float, float]] = None) -> dict:
    """The joint A2 window as a region.  Constraints e_1 >= e_lo, r >= r_lo, e_1 r <= P.  In log
    coordinates it is a right triangle with legs ln S, S = P / (e_lo r_lo).  Equal margin m on the three
    edges: m^3 = S, the centroid of that triangle (notes 5).  With e_1 pinned (O1(c)) it is a segment."""
    ctx = Ctx(overrides)
    e_lo, r_lo, P = ctx.lo("A2e"), ctx.lo("A2r"), ctx.hi("A2p")
    e_pin = ctx.opt("e1_pin")
    out = {"e_lo": e_lo, "r_lo": r_lo, "P": P, "e_pin": e_pin}
    S = P / (e_lo * r_lo)
    out["S"] = S
    out["nonempty"] = S >= 1.0 if e_pin is None else (e_pin * r_lo <= P and e_pin >= e_lo)
    if e_pin is None:
        out["e_hi"], out["r_hi"] = P / r_lo, P / e_lo
        out["log_area"] = 0.5 * math.log(S) ** 2 if S > 1 else 0.0
        m = S ** (1.0 / 3.0)
        out["m"] = m
        out["pick"] = (m * e_lo, m * r_lo)
        # slices through the pick: the one-dial windows the dial sees when the other sits at its pick
        e_p, r_p = out["pick"]
        out["slice_e"] = (e_lo, P / r_p)
        out["slice_r"] = (r_lo, P / e_p)
    else:
        out["e_hi"] = out["e_lo_eff"] = e_pin
        out["r_hi"] = P / e_pin
        out["log_area"] = 0.0
        if out["nonempty"] and out["r_hi"] > r_lo:
            r_p = math.sqrt(r_lo * out["r_hi"])
        else:
            r_p = None
        out["pick"] = (e_pin, r_p) if r_p else None
        out["m"] = math.sqrt(out["r_hi"] / r_lo) if out["nonempty"] else None
        out["slice_e"] = (e_pin, e_pin)
        out["slice_r"] = (r_lo, out["r_hi"])
    g6 = ctx.v("G6_factor")
    out["g6"] = g6
    out["margin2_edges"] = (g6 * e_lo, g6 * r_lo, P / g6)
    out["margin2_nonempty"] = (g6 * e_lo * g6 * r_lo) <= P / g6
    if out["pick"] and out["pick"][1]:
        e_p, r_p = out["pick"]
        out["margins"] = (e_p / e_lo, r_p / r_lo, P / (e_p * r_p))
    if sheet_pick:
        e_s, r_s = sheet_pick
        out["sheet_pick"] = sheet_pick
        out["sheet_margins"] = (e_s / e_lo, r_s / r_lo, P / (e_s * r_s))
        out["sheet_inside"] = (e_s >= e_lo and r_s >= r_lo and e_s * r_s <= P)
        out["sheet_e_cap"] = e_s * r_s
        out["sheet_energy_J"] = e_s * ctx.v("m_gem")
    return out


def margin_cube(m_gem, M_ore, E_spark=None, E_bolt=None, r_lo=None):
    """m^3 = E_bolt m_gem / (M_ore E_spark r_lo): the equal-margin factor of the joint window."""
    E_spark = INPUTS["E_spark_min"].value if E_spark is None else E_spark
    E_bolt = INPUTS["E_G4_bolt"].value if E_bolt is None else E_bolt
    r_lo = INPUTS["G6_factor"].value if r_lo is None else r_lo
    return E_bolt * m_gem / (M_ore * E_spark * r_lo)


# ---- A3 eta_b -----------------------------------------------------------------------------
_dial("A3", "eta_b (field watts per fuel watt at sigma = 1)", "1",
      "A3: 30 kJ burst [use] (O3) / no fireball from a body [A2]; pick none", log=False)


def _burst_sens(c):
    rows = []
    for t in (10.0, 20.0, 30.0, 60.0):
        row = [f"{t:g} s"]
        for P in (INPUTS["P_peak_min"].value, INPUTS["P_peak_max"].value):
            eta = INPUTS["E_burst"].value / (P * t)
            row.append(f"{eta:.2f}" if eta <= 1 else f"{eta:.2f} (impossible, > 1)")
        rows.append(tuple(row))
    return ("burst length", "eta_min at 1 kW peak", "eta_min at 2.5 kW peak"), rows


_bound("A3.L1", "A3", "lower", "Q12, C26: the body alone delivers a thrown-rock burst", "[use]",
       "eta_b P_peak t_burst >= E_burst (30 kJ of field energy within the burst), P_peak 2.5 kW: "
       "eta_b >= E_burst / (P_peak t_burst)",
       "docs/magic-design.md Q12 and 2.5; sheet B2",
       lambda c: (c.v("E_burst") / (c.v("P_peak_max") * c.opt("t_burst"))) if c.opt("t_burst") else None,
       open_q="O3: how long may a 30 kJ burst take?  Even eta = 1 at 2.5 kW needs 12 s.", sens=_burst_sens)
_bound("A3.U1", "A3", "upper", "C26, Q6: a body alone is not a fireball", "[A2]",
       "field energy a body delivers before its waste reaches the heat cap, eta/(1-eta) Q_body_max, stays below "
       "a fireball: eta <= E_fireball / (E_fireball + Q_body_max)",
       "case C26; docs/magic-design.md 2.5 (waste (1-eta) E/eta goes to the body); Q6",
       lambda c: c.v("E_fireball") / (c.v("E_fireball") + c.v("Q_body_max")))

# ---- A4 air cutoff -------------------------------------------------------------------------
_dial("A4", "x = omega_0,air / omega_cast (default air)", "1",
      "A4: hum stays near field [use] / casting is light-like [use] (O6)")


def _llike_sens(c):
    rows = []
    for f in (0.5, 0.9, 0.99, 0.999):
        rows.append((f"{f:g} c", f"{math.sqrt(1 - f * f):.4g}"))
    return ("lowest group speed called 'light-like'", "x_max = omega_0 / omega_cast"), rows


_bound("A4.L1", "A4", "lower", "C188: a very low-frequency ward hum stays near field in default air", "[use]",
       "omega_hum <= omega_0: x >= f_hum / f_cast_ref", "sheet A4 (1e-6); packets with omega <= omega_0 are evanescent",
       lambda c: c.v("f_hum") / c.v("f_cast_ref"))
_bound("A4.U1", "A4", "upper", "C185, Q4.2: typical casting is light-like in air", "[use]",
       "v_g = c sqrt(1 - x^2) >= beta_ll c: x <= sqrt(1 - beta_ll^2)",
       "sheet A4 (0.14 at 0.99 c); sheet section 2 dispersion", lambda c: math.sqrt(1.0 - c.v("beta_ll") ** 2),
       sens=_llike_sens)

_dial("A4p", "delta = 1 - omega_0/omega of a slow-air pack pulse (O2 knife check, not a sheet dial)", "1",
      "O2: the cutoff route to crawling bolts; the sheet calls it a G6 knife")
_bound("A4p.U1", "A4p", "upper", "C187 (tens of m/s), N27", "[use]",
       "v_g = c sqrt(delta (2 - delta)) <= v_pack_hi: delta <= delta(v_pack_hi) (a larger delta is faster)",
       "sheet section 2 pulse kinematics (n = 1 in air)", lambda c: _delta_of_v(c.v("v_pack_hi")))
_bound("A4p.L1", "A4p", "lower", "C187 (visible, dodgeable but not frozen)", "[use]",
       "v_g >= v_pack_lo: delta >= delta(v_pack_lo)",
       "sheet section 2 pulse kinematics", lambda c: _delta_of_v(c.v("v_pack_lo")))

# ---- A5 f_max -----------------------------------------------------------------------------
_dial("A5", "f_max (Hz), bandwidth of the low-pass on sources", "Hz",
      "A5: brain and casting band pass [use] (O6) / thermal band filtered [A2]")
_bound("A5.L1", "A5", "lower", "Q2.4, B3: the brain's 1 and 30 Hz patterns couple", "[use]",
       "f_max >= 30 Hz", "sheet A5, Q2.4", lambda c: c.v("f_brain_30"))
_bound("A5.L2", "A5", "lower", "Nunez: the brain's 100 Hz band couples", "[use]",
       "f_max >= 100 Hz (u)", "sheet A5 (100 Hz (u, Nunez))", lambda c: c.v("f_brain_100"))
_bound("A5.L3", "A5", "lower", "MS4: engraved-coil and gem-cavity bands pass", "[use]",
       "f_max >= G6 factor x casting band top (the margin 2 is inside the edge, as the sheet writes it)",
       "sheet A5 (2e9 Hz); O6", lambda c: c.v("G6_factor") * c.v("f_band_top"))
_bound("A5.U1", "A5", "upper", "C166, N20, A2: the coldest ordinary environment's thermal band is filtered", "[A2]",
       "f_max <= k_B T_cold / h", "Planck relation (CODATA); sheet A5 (5.7e12 Hz); T_cold (u)",
       lambda c: K_B * c.v("T_cold_env") / H_PLANCK)

# ---- A6 doorway threshold --------------------------------------------------------------------
_dial("A6", "W_th (flux quanta of a doorway ring)", "1",
      "A6: gate (ii) W >= W_th; lower [A2, G4] above W_nat, upper [use] a human ring")


def _w_bolt_ref(c):
    """Run 1's W_bolt, now a reference row only: the flux count a bolt's field gives a 10 cm ring."""
    g, k = c.v("g_M_ref"), c.v("k_x_pick")
    R, I = c.v("R_ring"), c.v("I_bolt")
    B = MU0 * I / (2.0 * math.pi * R)
    return k * g * B * math.pi * R * R / phi0_magic(g)


def _w_nat_sens(c):
    rows = []
    g = c.v("g_M_ref")
    R, I = c.v("R_ring"), c.v("I_bolt")
    B = MU0 * I / (2.0 * math.pi * R)
    for label, k in (("O5(a) pick", 3.0e-5), ("O5(b) pick", 1.0e-4), ("O5(c) pick", 3.0e-4)):
        rows.append((label, f"{k:.3g}", f"{k * g * B * math.pi * R * R / phi0_magic(g):.3g}"))
    return ("k_x", "value", "flux count of a 30 kA bolt through a 10 cm ring (reference only, not an edge)"), rows


_bound("A6.L1", "A6", "lower", "G4, C177: a bolt, lava or crust opens nothing (organisation gate)", "[A2, G4]",
       "W_th > W_nat, the natural winding of an unorganised condensate ring (CR12)",
       "sheet A6, T7, notes 4 (doorway gate); OQ33", lambda c: None,
       open_q="OQ33 / CR12: W_nat, the natural winding of an unorganised ring, is a Bucket C ratio of M-Lab 3b "
              "and is not exported yet.  The flux a bolt gives a ring (table) is a reference, not an edge: "
              "a bolt cannot make the condensate (gate (i)).", sens=_w_nat_sens)


def _w_human(c):
    g, R, a = c.v("g_M_ref"), c.v("R_ring"), c.v("a_wire")
    L = ring_inductance(R, a)
    return math.sqrt(2.0 * L * c.v("E_spark_min")) / phi0_magic(g)


_bound("A6.U1", "A6", "upper", "C175, C176, C177: a human-built ring opens a pair", "[use]",
       "W_th <= W_human = sqrt(2 L_ring E_src) / Phi_0M with E_src = 1 kJ (the smallest usable store, all of it "
       "in ring flux)", "sheet A6 (1.3e13); ring energy Phi^2/(2 L); inductance (Landau and Lifshitz)", _w_human)
_bound("A6.U2", "A6", "upper", "sheet T7 gate (iii): E_surg paid (not listed in the sheet's A6 row)", "[use]",
       "the builder's budget covers the ring at threshold plus the surgery: (W_th Phi_0M)^2/(2 L_ring) + "
       "K_rim L_rim <= E_src, K_rim = W_th x tube tension (CR8)",
       "sheet T7, CR8", lambda c: None,
       open_q="CR8: the tube tension per quantum is a Bucket C ratio of M-Lab 3b.  Gate (iii) makes this a second "
              "upper edge on W_th, tighter than A6.U1 by the surgery cost; the sheet's A6 row lists only A6.U1.")
_bound("A6.U3", "A6", "upper", "sheet T7: charging past I_c = j_c A_wire is heat (not listed in the A6 row)", "[use]",
       "a drawable E_pair above the threshold needs W_max = I_c L_ring / Phi_0M > W_th",
       "sheet T7, B9 (j_c (u), no value)", lambda c: None,
       open_q="B9: j_c and the wire section are not given numbers; W_max is unknown, so this upper edge cannot be "
              "written.")

# ---- A7 k_x -------------------------------------------------------------------------------
_dial("A7", "k_x (eps_x = k_x g_M)", "1",
      "A7: compass twitches [use] / pump [G4] (O5) / leak [A2]")


def _a7_l1(c):
    dB = c.v("B_ext_max") * math.tan(c.v("theta_compass"))
    B_M = math.sqrt(2.0 * MU0 * c.v("E_spark_max") / c.v("V_cast"))
    return dB / (c.v("g_M_ref") * B_M)


def _a7_u1(c):
    E = c.opt("E_allow")
    if E is None:
        return None
    return math.sqrt(E / c.v("E_G4_bolt")) / c.v("g_M_ref")


def _a7_sens(c):
    rows = []
    for E, lab in ((1.0e3, "O5(a) 1 kJ"), (1.0e5, "O5(b) 100 kJ"), (1.0e7, "O5(c) 10 MJ")):
        eps = math.sqrt(E / INPUTS["E_G4_bolt"].value)
        rows.append((lab, f"{eps:.3g}"))
    return ("option", "k_x g_M <= sqrt(E_allow / 1 GJ)"), rows


_bound("A7.L1", "A7", "lower", "C110, C183: a compass twitches near strong casting", "[use]",
       "eps_x B_M >= B_ext_max tan(theta): k_x >= B_ext_max tan(theta) / (g_M B_M), "
       "B_M = sqrt(2 mu0 E_cast / V), E_cast = 100 kJ (the top of the spark range)",
       "sheet A7 (1.1e-6), T3, B7; reply 11 spark range; field energy density B^2/(2 mu0)", _a7_l1)
_bound("A7.U1", "A7", "upper", "C146, G4: no runaway in a lightning bolt (owner item O5)", "[G4]",
       "the pump k_x^2 g_M^2 E_bolt <= E_allow: k_x <= sqrt(E_allow / E_bolt) / g_M",
       "sheet A7, O5", _a7_u1,
       open_q="O5: what energy may a 1 GJ bolt pump into the magic field?  No decision gives E_allow.",
       sens=_a7_sens)
_bound("A7.U2", "A7", "upper", "C189 scale: the light leak stays below 1e-3", "[A2]",
       "k_x^2 g_M^4 / (16 pi^2) <= leak_max: k_x <= 4 pi sqrt(leak_max) / g_M^2",
       "sheet A7 (0.40), A1; leak threshold ASSUMED",
       lambda c: 4.0 * math.pi * math.sqrt(c.v("leak_max")) / c.v("g_M_ref") ** 2)

# ---- A8 g_chi, g_Q -------------------------------------------------------------------------
_dial("A8", "g_chi (J s), g_Q (J/m^3)", "J s",
      "A8: lodestone and meditator above hiss [use] / sleeping bear faint [A2]; pick none")
_bound("A8.L1", "A8", "lower", "C161, C166 (a meditating person couples)", "[use]",
       "g_chi tau_w h_s of a living body >= the hiss floor, h_s = P_s Gamma_e", "sheet T6, A8", lambda c: None,
       open_q="W8: tau_w (the chiral twist of the ambient order), the normalisation of S_ij and the source "
              "normalisation p_ref are not decided (OQ9, OQ15).  The lodestone case enters through T3 as bound "
              "currents (OQ8), not through g_chi.")
_bound("A8.U1", "A8", "upper", "C174, D4 note 3 (sleeping bear a faint background)", "[A2]",
       "g_chi tau_w h_s of a sleeping animal << a working one", "sheet T6, A8", lambda c: None,
       open_q="W8: same missing inputs as A8.L1.")

# ---- A9 K p -------------------------------------------------------------------------------
_dial("A9", "K p (J), chiral stiffness times pitch", "J",
      "A9: retention over 40-43 kT (C151) [use]; lamp leaves no scar (C152); upper OPEN (OQ34)")


def _kp_sens(c):
    rows = []
    kT = K_B * INPUTS["T_room"].value
    for cr in (0.1, 1.0, 10.0):
        rows.append((f"{cr:g}", f"{INPUTS['n_ret_lo'].value * kT / cr:.3g} J",
                     f"{INPUTS['n_ret_hi'].value * kT / cr:.3g} J"))
    return ("barrier over K p (Bucket C, CR1/CR2)", "K p for 40 kT at 300 K", "K p for 43 kT"), rows


_bound("A9.L1", "A9", "lower", "C151 (retention), CR1, CR2", "[use]",
       "retention barrier = c_ret K p >= 40-43 k_B T: K p >= 40 k_B T / c_ret, c_ret from M-Lab 3a",
       "sheet A9", lambda c: None,
       open_q="W9: c_ret is a Bucket C ratio that M-Lab 3a has not exported.  The formula is written; the number "
              "waits for the lab.", sens=_kp_sens)
_bound("A9.L2", "A9", "lower", "C152 (a lamp leaves no scar), CR4", "[use]",
       "the lamp's pulse energy stays below the nucleation threshold C4 K q0^2 times the pulse volume",
       "sheet A9, CR4", lambda c: None,
       open_q="W9: waits for CR4 from M-Lab 3a, and for the lamp's pulse energy and volume.")
_bound("A9.U1", "A9", "upper", "no case bounds K p from above", "[A2]",
       "no inequality: 'knots cm to m' bounds the pitch p, not K p", "sheet A9 (OQ34)", lambda c: None,
       open_q="OQ34: which case says K p is too stiff?  None is carded.")

# ---- A10 T_pair, lambda_L -----------------------------------------------------------------
_dial("A10T", "T_pair (K), condensate pairing temperature", "K",
      "A10: ordinary rooms, ocean and crust inert [A2] / dead zones form where wanted [use]", log=False)
_bound("A10T.U1", "A10T", "upper", "A2, C46, C177: ordinary environments hold no condensate; gate (i) closed", "[A2]",
       "T_pair < T_cold_env (no condensate in the coldest ordinary environment)",
       "sheet A10 (T_cold (u)); sheet T7 gate (i)", lambda c: c.v("T_cold_env"))
_bound("A10T.L1", "A10T", "lower", "R0 T10: dead zones form where wanted", "[use]",
       "T_pair at least the temperature a builder can hold a region at, or the condensate forms by density and "
       "twist (a(T, rho, tau_w)) and not by cold", "sheet T2, A10", lambda c: None,
       open_q="W10: the means of forming a dead zone is not decided, so the lower edge of T_pair cannot be written.")

_dial("A10L", "lambda_L (m), London screening length", "m",
      "A10: borders sharp within a cell [A2, ASM]; lower OPEN (W10b)")
_bound("A10L.U1", "A10L", "upper", "R0 T10: borders sharp at 5 cm", "[A2]",
       "lambda_L <= dx (the border sits within one cell)", "sheet A10, Grid",
       lambda c: c.v("lambda_cells_max") * c.v("dx"))
_bound("A10L.L1", "A10L", "lower", "R0 T10: the quasi-static solve resolves the screening", "[use]",
       "lambda_L >= a resolved fraction of dx", "sheet A10", lambda c: None,
       open_q="W10b: no decision says how many cells per screening length the solve needs.")

# ---- A11 slow rates -----------------------------------------------------------------------
_dial("A11", "tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n", "s",
      "A11: tau >= 1 s (the ASSUMED 40-tick cadence); upper OPEN (W11)")
_bound("A11.L1", "A11", "lower", "sheet section 8: the slow sector steps once per 40 ticks", "[use]",
       "tau_relax >= 40 dt = 1 s", "sheet A11 (ASM: the ASSUMED cadence)",
       lambda c: c.v("m5_ticks") * c.v("dt"))
_bound("A11.L0", "A11", "lower", "a relaxation faster than one tick is not resolved", "derived",
       "tau_relax >= dt (weaker than A11.L1; kept from run 1)", "run 1 / grid", lambda c: c.v("dt"))
_bound("A11.U1", "A11", "upper", "any case that needs a fast border to settle", "[use]",
       "tau_relax <= the settling time a case demands", "sheet A11", lambda c: None,
       open_q="W11: no case gives a settling time for borders, tangles or conduction.")

# ---- A12 f_k ------------------------------------------------------------------------------
_dial("A12", "f_k (fraction of a crack's energy that moves fragments)", "1",
      "A12: a cracked gem is felt [use] (O4) / f_k <= 1, violence cap OPEN [G4]", log=False)


def _fk_sens(c):
    e_cap = joint_a2()["pick"][0] * joint_a2()["pick"][1]
    rows = []
    for f in (0.1, 0.3, 0.5, 1.0):
        rows.append((f"{f:g}", f"{f * e_cap:.3g}", f"{math.sqrt(2.0 * f * e_cap):.0f}"))
    return ("f_k", f"fragment energy per kg at the A2(a) pick e_cap = {e_cap:.3g} J/kg",
            "speed if all the mass moves, sqrt(2 f_k e_cap) m/s (u)"), rows


_bound("A12.L1", "A12", "lower", "C150, Q14: a cracked gem is felt", "[use]",
       "fragment speed sqrt(2 f_k e_cap) above a felt threshold", "sheet A12; owner item O4",
       lambda c: None,
       open_q="O4: how violent is a crack?  'Felt' has no number (options 0.1, 0.3, 0.5 to 1).", sens=_fk_sens)
_bound("A12.U1", "A12", "upper", "f_k is a fraction", "[G4]", "f_k <= 1", "sheet A12, IR6 (L1: the rest is heat >= 0)",
       lambda c: 1.0)
_bound("A12.U2", "A12", "upper", "C150, Q14 'cracks': a violence cap", "[G4]",
       "fragment energy below a violence cap", "sheet A12", lambda c: None,
       open_q="O4: no violence cap is decided.")


# --------------------------------------------------------------------------------------------
# Derived checks and findings (each is arithmetic on the inputs above)
# --------------------------------------------------------------------------------------------
def check_body_numbers():
    """The sheet's own body arithmetic: 1 MJ warms 70 kg about 4 K; eta 0.6 gives 1.8 MJ."""
    dT = 1.0e6 / (INPUTS["m_body"].value * INPUTS["c_body"].value)
    Q = INPUTS["Q_body_max"].value
    return {"dT_1MJ": dT, "field_at_eta_0.6": 0.6 / 0.4 * Q,
            "eta_max": INPUTS["E_fireball"].value / (INPUTS["E_fireball"].value + Q)}


def check_store_law():
    """Sheet IR5 v1.4 and T5: signed, saturating, amplitude near T_c.  Numbers for magnetite (Bucket B) and
    the gem class at the A2 pick, at the planetary and the regional field.  Replaces run 1's F1."""
    I = INPUTS
    Tc, Bc0m = I["Tc_magnetite"].value, I["Bc0_magnetite"].value
    e1g = joint_a2()["pick"][0]
    Bc0g = 2.0 * e1g * I["rho_gem"].value / I["Ms_gem"].value
    mats = {
        "magnetite": dict(e1=I["e1_magnetite"].value, Ms=I["Ms_magnetite"].value, rho=I["rho_magnetite"].value, Bc0=Bc0m),
        "gem class (A2 pick)": dict(e1=e1g, Ms=I["Ms_gem"].value, rho=I["rho_gem"].value, Bc0=Bc0g),
    }
    Nd = I["N_demag"].value
    rows = []
    for name, m in mats.items():
        for lab, B in (("65 microtesla", I["B_ext_max"].value), ("0.35 T regional", I["B_regional"].value)):
            s0 = store_target(B, 0.0, m["Bc0"], Tc)
            smax, at_u = store_scan_max(B, m["Bc0"], Tc)
            cap = passive_cap(B, m["Ms"], m["e1"], m["rho"], Nd)
            s_eff = min(smax, cap)
            rows.append({"material": name, "field": lab, "B": B, "Bc0": m["Bc0"], "e1": m["e1"], "s_T0": s0,
                         "s_max_T": smax, "u_at_max": at_u, "cap": cap, "s_eff": s_eff,
                         "J_per_kg": m["e1"] * s_eff ** 2})
    odd = store_target(-3e-3, 500.0, Bc0m, Tc) + store_target(3e-3, 500.0, Bc0m, Tc)
    worst = max(abs(store_target(B, Tc * (1 - u), Bc0m, Tc))
                for B in (1e-6, 1e-3, 1e-1, 1.0, 1e3) for u in (1e-9, 1e-6, 1e-3, 0.1, 0.5, 1.0))
    lava_unlimited = I["e1_magnetite"].value * I["M_lava_mag"].value          # s = 1 on the whole flow
    lava_limited = next(r["J_per_kg"] for r in rows if r["material"] == "magnetite"
                        and r["field"].startswith("65")) * I["M_lava_mag"].value
    ore_gem = max(r["J_per_kg"] for r in rows if r["material"].startswith("gem")) * I["M_ore"].value
    return {"rows": rows, "odd_residual": odd, "worst_abs_s": worst, "lava_s1_J": lava_unlimited,
            "lava_limited_J": lava_limited, "ore_gem_J": ore_gem, "Bc0_gem": Bc0g,
            "e_dm_magnetite": e_dm_per_kg(I["Ms_magnetite"].value, I["rho_magnetite"].value, Nd),
            "e_dm_gem": e_dm_per_kg(I["Ms_gem"].value, I["rho_gem"].value, Nd)}


G4_ENVIRONMENTS = (("lightning channel", "T_lightning"), ("magma and lava", "T_magma"),
                   ("deep crust and cold ocean", "T_crust"), ("sun's core", "T_sun_core"))


def check_gate():
    """Gate (i) of the doorway across the G4 environments at T_pair at its upper edge (T_pair < T_cold_env).
    The planet's core temperature has no sheet value (u), so it is not tabulated."""
    T_pair = solve("A10T").hi
    rows = []
    for name, key in G4_ENVIRONMENTS:
        T = INPUTS[key].value
        # even a perfectly wound ring (ns at n_s0, W at W_th, surgery paid) fails on gate (i)
        opens = gate_open(T, T_pair, 1.0, 1, 1, True)
        rows.append((name, T, opens))
    return {"T_pair": T_pair, "rows": rows}


def check_a6_numbers():
    """Ring numbers at the reference g_M; the old raw-flux critical field (run 1's F4) as a reference."""
    g = INPUTS["g_M_ref"].value
    R, a = INPUTS["R_ring"].value, INPUTS["a_wire"].value
    L = ring_inductance(R, a)
    Phi_max = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value)
    scan = []
    k = INPUTS["k_x_pick"].value
    for gg in (0.1, 1.0, 10.0):
        wb = k * gg * gg * (MU0 * INPUTS["I_bolt"].value / (2 * math.pi * R)) * math.pi * R * R / PHI0
        wh = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value) * gg / PHI0
        scan.append((gg, wb, wh, wh / wb))
    W_h = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value) / PHI0
    quantum = PHI0 ** 2 * W_h / L
    return {"L": L, "Phi_max": Phi_max, "scan": scan, "W_human": W_h, "quantum_J": quantum,
            "B_flux_gate_only": Phi_max / (k * g * math.pi * R * R)}


def check_a4_tuning():
    """O2 knife check.  The cutoff route to crawling bolts needs delta in [delta(v_lo), delta(v_hi)]."""
    lo = _delta_of_v(INPUTS["v_pack_lo"].value)
    hi = _delta_of_v(INPUTS["v_pack_hi"].value)
    width = hi - lo
    back_lo = C_LIGHT * math.sqrt(lo * (2.0 - lo))
    back_hi = C_LIGHT * math.sqrt(hi * (2.0 - hi))
    ulp = 2.0 ** -53
    rows = []
    for f in (1.0e3, 1.0e6, 1.0e9):
        rows.append((f, 1.0 / (width * 2.0 * math.pi * f)))
    return {"delta_lo": lo, "delta_hi": hi, "width": width, "ulps": width / ulp, "back_hi": back_hi,
            "back_lo": back_lo, "delta_ratio": hi / lo, "pulse_s": rows}


def check_a4_band_edges():
    """Reading of A4 the sheet does not make: light-like must hold at the BOTTOM of the casting band, not only
    at the reference frequency, and the hum must stay near field.  In absolute omega_0: window
    [f_hum, f_band_bot sqrt(1 - beta^2)] (Hz).  Shown per O6 option; not a sheet dial."""
    out = []
    for key in "abc":
        ov = option_overrides("O6", key)
        c = Ctx(ov)
        lo = c.v("f_hum")
        hi = c.v("f_band_bot") * math.sqrt(1.0 - c.v("beta_ll") ** 2)
        v, r, m = classify(lo, hi)
        w_sheet = solve("A4", ov)
        out.append({"key": key, "lo_Hz": lo, "hi_Hz": hi, "ratio": r, "verdict": v, "mid_Hz": m,
                    "sheet_ratio": w_sheet.ratio, "x_ref_mid": (m / c.v("f_cast_ref")) if m else None})
    return out


def check_spark_range():
    """Smallest gem mass for a spark of E_s at the joint window's floors (raw edges, A2r.L1 = 2): from m^3 >= 1,
    m_gem >= M_ore E_s r_lo / E_bolt.  The sheet's A2 uses the 1 kJ end of 'a kJ to 100 kJ'."""
    I = INPUTS
    rows = []
    for E in (1.0e3, 1.0e4, 1.0e5):
        g_raw = I["M_ore"].value * E * I["G6_factor"].value / I["E_G4_bolt"].value
        g_m2 = I["M_ore"].value * E * (I["G6_factor"].value ** 3) / I["E_G4_bolt"].value
        rows.append((E, g_raw, g_m2))
    return rows


def check_other():
    """Side checks quoted in the report."""
    n_max = C_LIGHT / 1.0e4        # N27 style ceiling, v_max = 1e4 m/s (u): dropped by the sheet, shown as a check
    n_ticks = INPUTS["m5_ticks"].value * INPUTS["dt"].value
    return {"n_max": n_max, "cadence_s": n_ticks,
            "explicit_c_limit": INPUTS["dx"].value / (math.sqrt(3.0) * INPUTS["dt"].value)}


# --------------------------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------------------------
def _fmt(x, unit=""):
    if x is None:
        return "none"
    if x == 0:
        return "0"
    if abs(x) >= 1e5 or abs(x) < 1e-3:
        return f"{x:.3g}"
    return f"{x:.4g}"


def _row(cells):
    return "| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |"


def _table(header, rows):
    return "\n".join([_row(header), _row(["---"] * len(header))] + [_row(r) for r in rows])


def _margins(w: Window, pick: Optional[float]):
    if pick is None or w.lo is None or w.hi is None:
        return "-"
    return f"{pick / w.lo:.3g} / {w.hi / pick:.3g}"


def solver_pick(d: str, ov: Optional[Dict[str, Inp]], w: Window) -> Optional[float]:
    """The solver's pick: the geometric middle of the window; for the three A2 coordinates the joint
    equal-margin pick (a one-dial middle of a triangle is not a point inside it with equal margins)."""
    if d in ("A2e", "A2r", "A2p"):
        jo = joint_a2(ov)
        pk = jo["pick"]
        if not pk or not pk[1]:
            return None
        return {"A2e": pk[0], "A2r": pk[1], "A2p": pk[0] * pk[1]}[d]
    return w.geomid


def _option_rows(item):
    rows = []
    for o in OPTIONS:
        if o.item != item:
            continue
        ov = {i.name: i for i in o.overrides}
        picks = dict(o.sheet_picks)
        for d in ITEM_DIALS[item]:
            w = solve(d, ov)
            sp = picks.get(d)
            mid = solver_pick(d, ov, w)
            inside = "-"
            if sp is not None and w.lo is not None and w.hi is not None:
                inside = "yes" if w.lo <= sp <= w.hi else "NO"
            rows.append((f"{item}({o.key})" + (" *" if o.recommended else ""), d, _fmt(w.lo), _fmt(w.hi), _fmt(w.ratio),
                         w.verdict, _fmt(mid), _fmt(sp) if sp is not None else "none",
                         inside, _margins(w, sp if sp is not None else mid)))
    return rows


def build_report() -> str:
    default = {d: solve(d) for d in DIALS}
    strict = {d: solve(d, only_status=SRC) for d in DIALS}
    L: List[str] = []
    a = L.append
    j = joint_a2(sheet_pick=(3.7e4, 7.4))
    sl = check_store_law()
    gate = check_gate()
    a6 = check_a6_numbers()
    a4t = check_a4_tuning()
    a4b = check_a4_band_edges()
    bn = check_body_numbers()
    oth = check_other()
    spark = check_spark_range()

    a("# M-Lab 1 report: Bucket A windows (Level 1 target sheet v1.4, run 2)")
    a("")
    a("Produced by `lab/magicL/l1_windows.py` (tests: `test_l1_windows.py`).  Every window below is arithmetic on the "
      "inputs listed at the end; nothing is fitted and no window is opened by choosing a number.  Method: reply 11 "
      "section 2 and sheet section 7.  Sheet v1.4 is marked 'verification pending'; this run is part of that "
      "verification.")
    a("")
    a("**How to read it.**  A bound is a lower or an upper edge on the dial, an inequality in physical units.  Its "
      "status is the weakest status of the inputs it reads (an edge it reads from another dial counts): SRC (every "
      "input cited), ASM (the sheet declared an input ASSUMED, or an owner option supplied it), U (an input marked "
      "unverified), or OPEN (the bound needs a decision or a lab number; it carries a question and never enters a "
      "window).  The window is [largest lower edge, smallest upper edge].  The pick is the geometric middle.  G6 "
      "verdict: OK is a factor of 10 or more, NARROW 2 to 10, KNIFE under 2, EMPTY means the edges cross, ONE-SIDED "
      "means an edge is OPEN so no pick exists.  The sheet's edge kinds are shown as [use], [A2], [G4].")
    a("")
    a("**Defaults.**  The default run uses the sheet's own ASSUMED defaults: O1(a) sizes, O6(a) band.  O3 and O5 have "
      "no default (OPEN); their windows appear only under an option.  Section 3 shows every owner item under every "
      "option (* marks the sheet's recommendation).")
    a("")

    # ---- headline ----
    a("## 0. Headline")
    a("")
    a(f"- **A2 joint window is non-empty and wide.**  Edges e_1 >= {_fmt(j['e_lo'])} J/kg, r >= {_fmt(j['r_lo'])}, "
      f"e_1 r <= {_fmt(j['P'])} J/kg.  Slack S = {_fmt(j['S'])}; equal margin m = {_fmt(j['m'])} on all three edges.  "
      f"Pick e_1 = {_fmt(j['pick'][0])}, r = {_fmt(j['pick'][1])}, e_cap = {_fmt(j['pick'][0] * j['pick'][1])} J/kg.  "
      f"The sheet's pick (3.7e4, 7.4, e_cap 2.7e5) is inside, with margins "
      f"{j['sheet_margins'][0]:.2f} (e_1 floor), {j['sheet_margins'][1]:.2f} (r floor), {j['sheet_margins'][2]:.2f} "
      f"(product).  Run 1's EMPTY A2 windows were caused by the old IR5; the new law removes them.")
    a(f"- **Store law (IR5 v1.4) holds:** |s_*| <= {sl['worst_abs_s']:.3g} over a sweep of fields and temperatures, odd in B "
      f"(residual {sl['odd_residual']:.1e}), zero at T_c.  Lava stays safe.")
    a("- **Windows by dial (default):** " + "; ".join(
        f"{d} [{_fmt(default[d].lo)}, {_fmt(default[d].hi)}] {default[d].verdict}" for d in DIALS) + ".")
    a("")

    # ---- run 1 to run 2 ----
    a("## 0.1 Run 1 to run 2")
    a("")
    a("Run 1 solved sheet v1.1.  What changed in the solver and why:")
    a("")
    a("1. **IR5 store law.**  v1.1: s_* = B_par / B_c(T), unbounded near T_c, so three bounds (A2e.U2, A2r.U2, A2r.L2) "
      "emptied both A2 windows.  v1.4: signed, saturating, amplitude (1 - T/T_c)^(1/2), |s_*| <= 1.  Those three "
      "bounds are deleted (their cause is gone), and run 1's scenario 'IR5 clamped' is now the only reading.  "
      "Section 6.1 checks the law.")
    a("2. **A2a and A2b are one joint window** under e_1 r M_ore <= E_bolt: the three edges, the region, the equal-margin "
      "pick and the margins are in section 2 (a new dial A2p carries the product).")
    a("3. **Doorway gate is an organisation test** (T_ring < T_pair, n_s >= n_s0/2, W >= W_th, E_surg paid).  "
      "Deleted: A6.L2 (thermal energy n_kT k_B T, weaker than every other edge), A6.L3 (the missing organisation test, "
      "now in the gate).  A6.L1 is now W_nat (CR12) and OPEN; the bolt flux of run 1 is a reference row only.  New OPEN "
      "upper edges A6.U2 (E_surg, CR8) and A6.U3 (W_max, j_c) follow from T7.  A6 is ONE-SIDED, not the "
      "[9.1e9, 1.3e13] window of run 1.")
    a("4. **A1 is g_M, not alpha_M** (alpha_M = alpha_EM g_M^2).  The leak edge is g_M <= 6.3 at the sheet's quoted "
      "k_x = 1e-2 (run 1: alpha_M <= 0.29, the same number); the granite bound is gone from the sheet (run 1 F3 "
      "found it did not bound alpha_M).")
    a("5. **A7 upper edge moved:** run 1 used k_x <= 1e-2 from R6.1; the sheet now assumes neutral carriers, so the "
      "upper edge is the pump (O5, OPEN until an option is chosen) and the leak edge 0.40.  The pick is the middle of "
      "the window under each O5 option.")
    a("6. **Casting band, hum, light-like speed (O6) are ASSUMED defaults**, so A4 and A5 have windows: A4 "
      "[1e-6, 0.14], A5 [2e9, 5.7e12] (run 1: UNBOUNDED and a one-edge window).  A5's lower edge includes the G6 "
      "factor 2 as the sheet writes it.")
    a("7. **Status changes:** the leak threshold, the 40-tick cadence, lambda_L <= one cell and the hum and band are "
      "ASM now (run 1: SRC), so the strict SRC-only table is thinner.")
    a("8. **New dial A12 (f_k)**; new owner windows for O1, O3, O5, O6; the chiral and doorway bounds are otherwise "
      "unchanged.  F5 (direction of the sheet's columns) is closed: the sheet follows the inequality now.")
    a("")

    # ---- windows ----
    a("## 1. Windows")
    a("")
    hdr = ("Dial", "min", "max", "max/min", "pick (middle; A2: joint pick)", "G6 verdict", "binding lower",
           "binding upper", "sheet pick", "sheet pick margins (low / high)")
    rows = []
    for d, w in default.items():
        sp = SHEET_DEFAULT_PICKS.get(d)
        rows.append((f"{d} {DIALS[d].symbol}", _fmt(w.lo), _fmt(w.hi), _fmt(w.ratio), _fmt(solver_pick(d, None, w)), w.verdict,
                     w.lo_id or "-", w.hi_id or "-", _fmt(sp) if sp is not None else "none",
                     _margins(w, sp) if sp is not None else "-"))
    a(_table(hdr, rows))
    a("")
    a("Units: " + "; ".join(f"{d}: {DIALS[d].unit}" for d in DIALS) + ".  A7's sheet pick 1e-4 is the O5(b) pick, "
      "so under the default (E_allow OPEN) its margin is read against the leak edge.")
    a("")
    a("### 1.1 Strict windows (only fully sourced bounds, status SRC)")
    a("")
    rows = []
    for d, w in strict.items():
        rows.append((d, _fmt(w.lo), _fmt(w.hi), _fmt(w.ratio), w.verdict, w.lo_id or "-", w.hi_id or "-"))
    a(_table(("Dial", "min", "max", "max/min", "verdict", "lower from", "upper from"), rows))
    a("")
    a("Only A2r (r >= 2, G6), A5 (brain 30 Hz, Q2.4) and A12 (f_k <= 1) have a fully sourced edge.  Everything else "
      "reads a sheet-ASSUMED or unverified number.")
    a("")
    a("### 1.2 Sheet picks against the solved windows (default and every option the sheet gives a pick for)")
    a("")
    rows = []
    for o in OPTIONS:
        ov = {i.name: i for i in o.overrides}
        for d, sp in o.sheet_picks:
            w = solve(d, ov)
            if w.lo is None or w.hi is None:
                rows.append((f"{o.item}({o.key})", d, _fmt(sp), "-", "-", "-", "cannot tell (an edge is OPEN)"))
                continue
            sv = solver_pick(d, ov, w)
            rows.append((f"{o.item}({o.key})", d, _fmt(sp), _fmt(sv), _fmt(w.lo), _fmt(w.hi),
                         ("yes" if w.lo <= sp <= w.hi else "NO") +
                         f"; solver pick differs by {abs(sp - sv) / sv * 100:.1f} %"))
    a(_table(("Option", "Dial", "sheet pick", "solver pick", "min", "max", "inside?"), rows))
    a("")

    # ---- joint A2 ----
    a("## 2. The joint A2 window (e_1, r, e_1 r M_ore <= E_bolt)")
    a("")
    a("The three edges (all read from the bounds in section 5; margin 1):")
    a("")
    a(_table(("Edge", "Inequality", "Value", "Status"), [
        ("e_1 floor [use]", "e_1 >= E_spark / m_gem", f"{_fmt(j['e_lo'])} J/kg",
         next(e.status for e in default['A2e'].evaluated if e.bound.id == "A2e.L1")),
        ("r floor [use, G6]", "r >= G6 factor", _fmt(j['r_lo']),
         next(e.status for e in default['A2r'].evaluated if e.bound.id == "A2r.L1")),
        ("product ceiling [G4]", "e_1 r <= E_bolt / M_ore", f"{_fmt(j['P'])} J/kg",
         next(e.status for e in default['A2p'].evaluated if e.bound.id == "A2p.U1")),
    ]))
    a("")
    a(f"**Region.**  In log coordinates (ln e_1, ln r) it is a right triangle with corners (e_lo, r_lo) = "
      f"({_fmt(j['e_lo'])}, {_fmt(j['r_lo'])}), (e_lo, P/e_lo) = ({_fmt(j['e_lo'])}, {_fmt(j['r_hi'])}) and "
      f"(P/r_lo, r_lo) = ({_fmt(j['e_hi'])}, {_fmt(j['r_lo'])}).  Projections: e_1 in [{_fmt(j['e_lo'])}, "
      f"{_fmt(j['e_hi'])}] J/kg, r in [{_fmt(j['r_lo'])}, {_fmt(j['r_hi'])}], e_cap in [{_fmt(j['e_lo'] * j['r_lo'])}, "
      f"{_fmt(j['P'])}] J/kg.  Slack S = P/(e_lo r_lo) = {_fmt(j['S'])} (non-empty iff S >= 1); log-area "
      f"(ln S)^2/2 = {_fmt(j['log_area'])}.  The one-dial projections are the corner windows of the table in "
      f"section 1 (A2e, A2r, A2p).")
    a("")
    a(f"**Equal-margin pick.**  Margin m on every edge: m^3 = S, so m = {_fmt(j['m'])} (the centroid of the "
      f"triangle).  e_1 = m e_lo = {_fmt(j['pick'][0])} J/kg, r = m r_lo = {_fmt(j['pick'][1])}, e_cap = "
      f"{_fmt(j['pick'][0] * j['pick'][1])} J/kg.  Margins at this pick: e_1 floor {j['margins'][0]:.3f}, r floor "
      f"{j['margins'][1]:.3f}, product {j['margins'][2]:.3f}.")
    a("")
    a(f"**The sheet's joint pick** e_1 = 3.7e4 J/kg, r = 7.4, e_cap = 2.7e5 J/kg (rounded): inside = "
      f"{j['sheet_inside']}.  Margins {j['sheet_margins'][0]:.3f} on the e_1 floor, {j['sheet_margins'][1]:.3f} on the "
      f"r floor, {j['sheet_margins'][2]:.3f} on the product (the rounding lowers the product margin from "
      f"{_fmt(j['m'])}).  The gem holds e_1 m_gem = {_fmt(j['sheet_energy_J'])} J at s = 1; it cracks at "
      f"{_fmt(j['sheet_e_cap'] * INPUTS['m_gem'].value)} J.  Against the sheet's margin-2 edges (e_1 >= "
      f"{_fmt(j['margin2_edges'][0])}, r >= {_fmt(j['margin2_edges'][1])}, e_1 r <= {_fmt(j['margin2_edges'][2])}) the "
      f"sheet pick has {j['sheet_pick'][0] / j['margin2_edges'][0]:.2f}, {j['sheet_pick'][1] / j['margin2_edges'][1]:.2f} "
      f"and {j['margin2_edges'][2] / j['sheet_e_cap']:.2f}.  The margin-2 region is non-empty: "
      f"{j['margin2_nonempty']}.")
    a("")
    a(f"**G6 slices through the pick.**  With r at its pick, e_1 may range over [{_fmt(j['slice_e'][0])}, "
      f"{_fmt(j['slice_e'][1])}] (factor {_fmt(j['slice_e'][1] / j['slice_e'][0])}); with e_1 at its pick, r may range "
      f"over [{_fmt(j['slice_r'][0])}, {_fmt(j['slice_r'][1])}] (factor {_fmt(j['slice_r'][1] / j['slice_r'][0])}).  "
      f"Both pass G6 (10 or more).")
    a("")
    a("**Owner item O1 (gem class and sizes).**  The window under each option:")
    a("")
    rows = []
    for o in OPTIONS:
        if o.item != "O1":
            continue
        ov = {i.name: i for i in o.overrides}
        sp = dict(o.sheet_picks)
        jo = joint_a2(ov, sheet_pick=(sp["A2e"], sp["A2r"]))
        pick = jo["pick"]
        rows.append((f"O1({o.key})" + (" *" if o.recommended else ""), _fmt(jo["e_lo"]), _fmt(jo["r_lo"]), _fmt(jo["P"]),
                     _fmt(jo["S"]), "yes" if jo["nonempty"] else "EMPTY",
                     f"{_fmt(pick[0])}, {_fmt(pick[1])}" if pick and pick[1] else "none",
                     _fmt(jo["m"]),
                     f"{jo['sheet_margins'][0]:.2f} / {jo['sheet_margins'][1]:.2f} / {jo['sheet_margins'][2]:.2f}"))
    a(_table(("Option", "e_1 floor", "r floor", "e_1 r ceiling", "S", "non-empty", "pick (e_1, r)", "margin m",
              "sheet pick margins (e_1, r, product)"), rows))
    a("")
    jc_default_ore = joint_a2({**option_overrides("O1", "c"), "M_ore": _o("M_ore", 1.0e3, "kg", "O1(c) at the default ore")})
    a(f"Option (c) pins e_1 = 1e6 J/kg.  At the sheet's default 1e3 kg of ore the window is "
      f"{'non-empty' if jc_default_ore['nonempty'] else 'EMPTY'} (r would have to stay under "
      f"{_fmt(jc_default_ore['r_hi'])}, below the floor {_fmt(jc_default_ore['r_lo'])}).  It is non-empty only for "
      f"ore of at most E_bolt/(e_1 r_lo) = {_fmt(INPUTS['E_G4_bolt'].value / (1e6 * 2.0))} kg, and the sheet's 125 kg "
      f"keeps margin 2 on both r and the product.  In the table the (c) row uses 125 kg.  In (c) the r window is "
      f"[2, 8], factor 4: NARROW (G6 margin 2 on each side, no more).  The e_1 row of (c) is KNIFE because the option "
      f"pins e_1 on purpose; it is a choice, not a failure.  In the O1 rows of section 3 the pick column is the "
      f"joint equal-margin pick, not the middle of the one-dial projection.")
    a("")
    a("**Owner sizes: equal-margin factor m = (E_bolt m_gem / (M_ore E_spark r_lo))^(1/3)** for the 1 kJ spark "
      "(m < 1 means EMPTY; G6 margin 2 on every edge needs m >= 2, i.e. m^3 >= 8):")
    a("")
    rows = []
    for mg in (0.01, 0.1, 1.0):
        row = [f"{mg:g} kg"]
        for mo in (1.0e2, 1.0e3, 1.0e4):
            m3 = margin_cube(mg, mo)
            row.append(f"{m3 ** (1.0 / 3.0):.2f}")
        rows.append(tuple(row))
    a(_table(("gem mass", "ore 1e2 kg", "ore 1e3 kg", "ore 1e4 kg"), rows))
    a("")
    a("Heavier gems and smaller ore bodies help; the window is non-empty iff m_gem >= M_ore E_spark r_lo / E_bolt "
      f"({_fmt(INPUTS['M_ore'].value * INPUTS['E_spark_min'].value * 2.0 / INPUTS['E_G4_bolt'].value)} kg at the "
      "defaults).  The spark itself is the other owner number: the sheet uses the 1 kJ end of 'a kJ to 100 kJ'.  "
      "Smallest gem for a spark of E_s at 1e3 kg of ore:")
    a("")
    a(_table(("spark", "gem, raw edges (m = 1)", "gem, G6 margin 2 on every edge (m = 2)"),
             [(f"{E:g} J", f"{g1:.3g} kg", f"{g2:.3g} kg") for E, g1, g2 in spark]))
    a("")

    # ---- owner items ----
    a("## 3. Owner items: windows under each option")
    a("")
    a("Columns: option (* = sheet recommendation), dial, min, max, max/min, verdict, geometric middle, the sheet's own "
      "pick for that option (none when the sheet gives none), whether the sheet's pick is inside, and the margins of "
      "the sheet's pick (or, with none, of the middle) from the lower and the upper edge.")
    a("")
    hdr = ("Option", "Dial", "min", "max", "max/min", "G6 verdict", "pick", "sheet pick", "inside?", "margins")
    for item in ("O1", "O3", "O5", "O6"):
        a(f"**{item}: {ITEM_TITLE[item]}**")
        a("")
        a(_table(hdr, _option_rows(item)))
        a("")
    a("O3 reading: at the 2.5 kW peak, 10 s needs eta_b >= 1.2, above the 0.9987 no-fireball ceiling: EMPTY, as the "
      "sheet says ('impossible without a store').  30 s gives [0.4, 0.9987], factor 2.5 (NARROW, passes G6 by a "
      "little); 60 s gives [0.2, 0.9987], factor 5.  P_peak is (u) (B2), so these are U windows.")
    a("")
    a("O5 reading: the picks 3.3e-5, 1.1e-4 and 3.3e-4 the solver finds match the sheet's 3e-5, 1e-4, 3e-4.  The "
      "pump bounds k_x g_M, not g_M: for A1 it matters only through the k_x pick (table under A1.U2 in section 5).  "
      "If carriers carried ordinary charge (R6.1) k_x would be pinned to 1e-2 to 1e-1 x g_M, which needs (c); the "
      "sheet assumes they do not.")
    a("")
    a("O6 reading: the solver's middles for A4 and A5 match the sheet's hand picks under all three options (section "
      "1.2).  The band edge reading in section 4 (F3) is stricter.")
    a("")

    # ---- findings ----
    a("## 4. Findings for the owner (each is arithmetic on the inputs, not a choice)")
    a("")
    a(f"**F1. The A2 joint window is the strongest result of the run, and it rests on two assumed sizes.**  m = "
      f"{_fmt(j['m'])} on three edges at 0.1 kg and 1e3 kg.  A 100 kJ spark from the same pair is EMPTY (smallest gem "
      f"{_fmt(spark[2][1])} kg at 1e3 kg of ore, raw edges; {_fmt(spark[2][2])} kg with margin 2).  The window "
      f"depends on gem and ore size only through m_gem / M_ore; the sheet's O1 picks one point on that line.")
    a("")
    a(f"**F2. Option O1(c) (chemical-like e_1) cannot coexist with a tonne of ore.**  At 1e3 kg the joint window is "
      f"EMPTY; the ore cap of 125 kg in the sheet is the consequence of margin 2, and the raw ceiling is 500 kg.  The "
      f"sheet states the cap; the solver confirms it.")
    a("")
    a(f"**F3. A4's light-like edge reads the reference frequency, not the band bottom.**  Light-like at 0.99 c must "
      f"hold at the lowest casting frequency, where omega_0/omega is larger.  In absolute omega_0 the window is "
      f"[f_hum, f_band_bot sqrt(1 - beta^2)]:")
    a("")
    a(_table(("Option", "window (Hz)", "factor", "G6 verdict", "middle (Hz)", "sheet's A4 factor"),
             [(f"O6({r['key']})", f"[{_fmt(r['lo_Hz'])}, {_fmt(r['hi_Hz'])}]", _fmt(r["ratio"]), r["verdict"],
               _fmt(r["mid_Hz"]), _fmt(r["sheet_ratio"])) for r in a4b]))
    a("")
    a("O6(b) (kilometre wavelengths) is NARROW on the band-bottom reading, a factor 4.4, where the sheet's own "
      "arithmetic says 440.  O6(a) and O6(c) stay wide.  The sheet's window is correct if 'omega_cast' means the "
      "frequency of the cast in question; it fails for a cast at the low end of the band unless omega_0 is chosen "
      "per frequency.  Decision for the sheet: state which.")
    a("")
    a(f"**F4. The old A6 window [9.1e9, 1.3e13] is gone, honestly.**  Its lower edge was the raw flux of a bolt, which "
      f"the organisation gate (i) makes irrelevant: every G4 environment fails gate (i) at T_pair < "
      f"{_fmt(gate['T_pair'])} K (section 6.2).  The true lower edge W_nat (CR12) is OPEN until M-Lab 3b.  Two upper "
      f"edges the sheet's A6 row does not list follow from T7: surgery (A6.U2, CR8) and the wire's critical current "
      f"(A6.U3, B9).  The human-ring edge {_fmt(a6['W_human'])} is an upper bound that the surgery cost only lowers.")
    a("")
    a(f"**F5. A1's quoted 6.3 is the leak at k_x = 1e-2, which is not a pick under any O5 option.**  At the picks "
      f"3e-5, 1e-4, 3e-4 the leak edge is {math.sqrt(4*math.pi*math.sqrt(1e-3)/3e-5):.3g}, "
      f"{math.sqrt(4*math.pi*math.sqrt(1e-3)/1e-4):.3g}, {math.sqrt(4*math.pi*math.sqrt(1e-3)/3e-4):.3g}; the pump edge "
      f"under the matching option is {1e-3/3e-5:.3g}, {1e-2/1e-4:.3g}, {0.1/3e-4:.3g} (g_M <= sqrt(E_allow/E_bolt)/k_x).  At k_x = 1e-2 the pump would allow only g_M <= 0.1 "
      f"under (a) and 1 under (b): the quote is consistent only with (c).  A1 stays ONE-SIDED either way (its lower "
      f"edge needs p_ref, OQ15).")
    a("")
    a(f"**F6. Quoted ambient-charge numbers are T near 0 values.**  The sheet's s = 1.5e-7 (65 microtesla) and 8e-4 "
      f"(0.35 T) for a gem class are the target at T = 0.  Over temperature the unlimited target peaks near T_c at "
      f"{sl['rows'][2]['s_max_T']:.2g} and {sl['rows'][3]['s_max_T']:.2g}; the passive limiter (independent of T) holds "
      f"s to {sl['rows'][2]['cap']:.2g} and {sl['rows'][3]['cap']:.2g}.  Still harmless: at most "
      f"{_fmt(sl['ore_gem_J'])} J in 1e3 kg of gem-class ore.  The sheet should say 'at T well below T_c' or quote the "
      f"limiter value.")
    a("")
    a(f"**F7. Lava is safe with margin even without the limiter.**  Magnetite at s = 1 over a 5e7 kg flow holds "
      f"{_fmt(sl['lava_s1_J'])} J, {INPUTS['E_G4_bolt'].value / sl['lava_s1_J']:.1f} times under one bolt; with the "
      f"saturating law and the limiter in the planetary field (65 microtesla) it holds {_fmt(sl['lava_limited_J'])} J.  "
      f"(Flow mass is (u); in a 0.35 T region magnetite saturates, s = 1, and the first number applies.)")
    a("")
    a("**F8. Windows that stay OPEN after the sheet's updates:** A1 lower (OQ15), A3 lower and A7 upper until O3 and "
      "O5 are chosen, A6 lower (CR12) and both new upper edges, A8 (W8), A9 (W9, OQ34), A10 T_pair lower (W10) and "
      "lambda_L lower (W10b), A11 upper (W11), A12 lower and the cap (O4).  None is tuned; each names its question.")
    a("")
    a("**F9. O2 knife confirmed.**  The slow-air cutoff pack needs omega_0/omega held to a width of "
      f"{_fmt(a4t['width'])} ({a4t['ulps']:.0f} double-precision units); a spectrum that narrow is a pulse of "
      + "; ".join(f"{t:.3g} s at {f:g} Hz" for f, t in a4t["pulse_s"]) +
      " (49 minutes at 1 GHz).  G6 rules it out, as the sheet says.")
    a("")
    fl = [(d, w) for d, w in default.items() if w.verdict in ("EMPTY", "KNIFE", "NARROW")]
    a("**Automatic flags from the default windows:** " +
      ("; ".join(f"{d} {w.verdict} {_fmt(w.ratio)}" for d, w in fl) if fl else "none (no EMPTY, KNIFE or NARROW window)") + ".")
    a("")

    # ---- bounds ----
    a("## 5. Every bound, with its source")
    a("")
    for d, dd in DIALS.items():
        w = default[d]
        a(f"### {d}  {dd.symbol}")
        a("")
        a(f"Sheet row: {dd.sheet_row}.  Window (default): [{_fmt(w.lo)}, {_fmt(w.hi)}] {dd.unit}; verdict {w.verdict}.")
        a("")
        rows = []
        for e in sorted(w.evaluated, key=lambda e: (e.bound.side, e.bound.id)):
            b = e.bound
            rows.append((b.id, b.side, b.kind, b.ineq, _fmt(e.value) if e.value is not None else "OPEN", e.status, b.case,
                         b.source, ", ".join(e.inputs) if e.inputs else "-"))
        a(_table(("Bound", "Side", "Kind", "Inequality", f"Value ({dd.unit})", "Status", "Case or rule", "Source",
                  "Inputs read"), rows))
        a("")
        for e in w.evaluated:
            if e.bound.open_q and e.status == "OPEN" and not e.bound.open_q.startswith("(inactive"):
                a(f"Open question for {e.bound.id}: {e.bound.open_q}")
                a("")
        done = set()
        for e in w.evaluated:
            if e.bound.sens is not None and id(e.bound.sens) not in done:
                done.add(id(e.bound.sens))
                h, rs = e.bound.sens(Ctx())
                a(f"Sensitivity for {e.bound.id} (a table, not a bound):")
                a("")
                a(_table(h, rs))
                a("")
        if d == "A6":
            a("A6 reference: flux count of a 30 kA bolt and of a 1 kJ human ring against g_M, at the k_x pick 1e-4 "
              "(W_bolt is a reference, not an edge):")
            a("")
            a(_table(("g_M", "W_bolt", "W_human (upper edge)", "ratio"),
                     [(g, _fmt(lo), _fmt(hi), _fmt(r)) for g, lo, hi, r in a6["scan"]]))
            a("")

    # ---- checks ----
    a("## 6. Checks on the sheet's own laws and arithmetic")
    a("")
    a("### 6.1 Store law IR5 v1.4 (signed, saturating, amplitude near T_c)")
    a("")
    a("s_* = (1 - T/T_c)^(1/2) tanh(B/B_c(T)), B_c(T) = B_c0 (1 - T/T_c).  Magnetite uses sheet B8 (all (u)); the gem "
      f"class uses the A2 pick (e_1 = {_fmt(joint_a2()['pick'][0])} J/kg) with rho = 3e3, M_s = 5e5 (u), "
      f"B_c0 = 2 e_1 rho / M_s = {_fmt(sl['Bc0_gem'])} T.  e_dm: magnetite {_fmt(sl['e_dm_magnetite'])} J/kg, gem "
      f"{_fmt(sl['e_dm_gem'])} J/kg.")
    a("")
    a(_table(("Material", "Field", "B_c0 (T)", "s at T = 0", "max over T of s_*", "at 1 - T/T_c", "passive limiter",
              "effective s", "energy (J/kg)"),
             [(r["material"], r["field"], _fmt(r["Bc0"]), _fmt(r["s_T0"]), _fmt(r["s_max_T"]), _fmt(r["u_at_max"]),
               _fmt(r["cap"]), _fmt(r["s_eff"]), _fmt(r["J_per_kg"])) for r in sl["rows"]]))
    a("")
    a(f"Oddness residual {sl['odd_residual']:.1e}; largest |s_*| over the sweep {sl['worst_abs_s']:.4g} (<= 1).  "
      f"Lava, s = 1 on 5e7 kg: {_fmt(sl['lava_s1_J'])} J; at 65 microtesla with law and limiter {_fmt(sl['lava_limited_J'])} J.  Gem-class "
      f"ore, 1e3 kg: {_fmt(sl['ore_gem_J'])} J.")
    a("")
    a("### 6.2 Doorway gate across the G4 environments")
    a("")
    a(_table(("Environment", "T (K)", f"gate opens at T_pair < {_fmt(gate['T_pair'])} K (ring perfect otherwise)"),
             [(n, _fmt(T), "yes" if o else "no (gate (i) fails)") for n, T, o in gate["rows"]]))
    a("")
    a(f"A perfectly wound ring (n_s at n_s0, W at W_th, surgery paid) at 275 K is still shut because T_pair is strictly "
      f"below T_cold.  The planet's core has no sheet temperature (u) and is not tabulated.  Ring numbers: L = "
      f"{_fmt(a6['L'])} H, W_human = {_fmt(a6['W_human'])}, the heat of one rounding quantum at W_human is "
      f"{_fmt(a6['quantum_J'])} J (sheet notes: 1e-10 J).  Raw flux through a 10 cm ring at k_x = 1e-4 matches "
      f"1 kJ at B = {_fmt(a6['B_flux_gate_only'])} T: under a flux-only gate every such environment would open; the "
      f"organisation test is what closes them.")
    a("")
    a("### 6.3 Arithmetic")
    a("")
    a(_table(("Check", "Result", "Source"), [
        ("1 MJ warms a 70 kg body", f"{bn['dT_1MJ']:.2f} K (sheet says about 4 K)", "Q6; c = 3.5 kJ/kg/K (u)"),
        ("field delivered before the 1.2 MJ heat cap at eta = 0.6", f"{bn['field_at_eta_0.6'] / 1e6:.2f} MJ (design note says 1.8 MJ)",
         "docs/magic-design.md 2.5"),
        ("eta ceiling so a body alone is not a 0.9 GJ fireball", f"{bn['eta_max']:.5f}", "C26; A3.U1"),
        ("slow cadence", f"{oth['cadence_s']:.3f} s", "sheet section 8"),
        ("explicit wave limit on the grid", f"{oth['explicit_c_limit']:.3f} m/s (sheet: 1.155)", "N6"),
        ("flux quantum h/2e", f"{PHI0:.4e} Wb", "CODATA"),
    ]))
    a("")
    a("Not solved here: the column-consistency check e_1 rho <= B_c0 m_1 n_c / 2 (it holds with equality for the "
      "default B_c0, notes 5) and Bucket C ratios, which need the labs.")
    a("")

    # ---- open questions ----
    a("## 7. Open questions (bounds that cannot be written without a decision or a lab number)")
    a("")
    seen: Dict[str, List[str]] = {}
    for b in BOUNDS:
        if b.open_q and not b.open_q.startswith("(inactive"):
            seen.setdefault(b.open_q, []).append(b.id)
    for q, ids in seen.items():
        a(f"- {q}  (bounds: {', '.join(ids)})")
    a("- O1, O3, O5, O6, O4: owner choices.  Under each option the windows are in section 3; no option is adopted here.")
    a("")

    # ---- inputs ----
    a("## 8. Inputs and their sources")
    a("")
    a(_table(("Input", "Value", "Unit", "Status", "Source"),
             [(i.name, _fmt(i.value), i.unit, i.status, i.source) for i in INPUTS.values()]))
    a("")
    a("Owner-option inputs (all ASM): " + "; ".join(
        f"O{o.item[1:]}({o.key}): " + ", ".join(f"{i.name} = {_fmt(i.value)}" for i in o.overrides) for o in OPTIONS) + ".")
    a("")
    a("Constants: h, k_B, e, c exact (SI 2019); mu0 and alpha_EM CODATA 2018.  The geometry and material numbers marked U "
      "are the list a library card should replace first.")
    a("")
    a("## 9. Run")
    a("")
    a("`python lab/magicL/l1_windows.py` under the lab lock and the memory cap; pure Python, no random numbers, so the "
      "report is the same on every run.")
    a("")
    return "\n".join(L)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.normpath(os.path.join(here, "..", "results", "magicL", "M1", "report.md"))
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    text = build_report()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {out} ({len(text)} bytes)")
    for d in DIALS:
        w = solve(d)
        print(f"{d:5s} [{_fmt(w.lo)}, {_fmt(w.hi)}] ratio={_fmt(w.ratio)} mid={_fmt(w.geomid)} {w.verdict}")
    j = joint_a2(sheet_pick=(3.7e4, 7.4))
    print(f"A2 joint: S={_fmt(j['S'])} m={_fmt(j['m'])} pick=({_fmt(j['pick'][0])}, {_fmt(j['pick'][1])}) "
          f"sheet margins={tuple(round(x, 3) for x in j['sheet_margins'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
