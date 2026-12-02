"""M-Lab 1 window solver for the Bucket A dials of the Level 1 target sheet.

Source of the method: references/mark_1_reply_11.md section 2 and docs/magic-level1-sheet.md
section 4.  Each Bucket A dial is bounded from one side by human-scale usability (the cases
that must work) and from the other side by A2 (warm granite, water and air stay inert) and
G4 (a 1 GJ bolt, lava, deep crust and a star's core open no doorway and start no runaway).
The surviving [min, max] is the window; the geometric middle is the pick; G6 asks that the
window span a factor of 2 to 10.

Rules kept here (owner rules, 2026-12-02):
  * A bound is an explicit inequality in physical units.  The inputs it uses are read through
    Ctx.v(name), so the list of inputs and the weakest provenance of each bound are recorded by
    the code, not typed by hand.
  * Every input has a source or is marked U (unverified).  ASM marks a value the sheet itself
    declared ASSUMED.  A bound that needs a decision nobody has made is OPEN: it carries the
    question and (where useful) a sensitivity table, and it does not enter the window.
  * Directions follow the inequality, not the column of the sheet's table.  For a threshold dial
    (A4 air cutoff, A6 surgery gate) the "usability" case is an UPPER bound and the "inertness"
    case a LOWER bound; the sheet's table has them the other way round (finding F5).
  * No special case or trope rule: every bound is arithmetic on stated quantities.

Run:  python l1_windows.py [--out PATH]   (writes the report; default lab/results/magicL/M1/report.md)
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field
from decimal import Decimal, getcontext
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
# ASSUMED, U = unverified (needs a source).  Rank decides the weakest provenance of a bound.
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


# grid and cadence (sheet, Grid and 5.1)
_inp("dx", 0.05, "m", SRC, "level1 sheet, Grid")
_inp("dt", 0.025, "s", SRC, "level1 sheet, Grid")
_inp("m5_ticks", 40, "ticks", SRC, "level1 sheet 5.1 (slow cadence 40 ticks)")
# A2: stores
_inp("E_spark_min", 1.0e3, "J", SRC, "reply 11 section 2 ('spark costs kJ-100 kJ'); sheet A2 row")
_inp("E_spark_max", 1.0e5, "J", SRC, "reply 11 section 2; sheet A2 row")
_inp("m_gem", 0.1, "kg", ASM, "sheet A2 row: 'held gem of at most 0.1 kg (ASSUMED size)'")
_inp("M_ore", 1.0e3, "kg", ASM, "sheet A2 row: 'ASSUMED 1e3 kg of ore'")
_inp("E_G4_bolt", 1.0e9, "J", SRC, "reply 11 section 2 ('1 GJ lightning bolt'); sheet 4 G4 list; used as the energy a store may release")
_inp("M_lava_mag", 5.0e7, "kg", U, "one small flow: 1e6 m3 x 2.7e3 kg/m3 x 2% magnetite (u); order of magnitude only")
_inp("B_ext_min", 25e-6, "T", SRC, "sheet B7 (Q1.2): 25-65 microtesla analogue")
_inp("B_ext_max", 65e-6, "T", SRC, "sheet B7 (Q1.2)")
_inp("Bc_over_Bext_min", 1.0, "1", U, "assumes the softest writable ore has B_c equal to the weakest planetary field (a lodestone with a larger B_c is not charged there)")
_inp("G6_factor", 2.0, "1", SRC, "G6: a phenomenon must hold over a factor of 2-10 in its parameters (docs/magic-science.md G6)")
_inp("Bc0_magnetite", 1.0e-2, "T", U, "magnetite coercivity order 10 mT (u)")
_inp("Tc_magnetite", 858.0, "K", SRC, "sheet B5: Curie 858 K magnetite")
# wood ignition by contact (A2 lower, case 'a contact gem lights wood within seconds')
_inp("t_ignite", 10.0, "s", U, "'within seconds' read as at most 10 s")
_inp("k_rho_c_wood", 1.2e5, "W2 s/(m4 K2)", U, "wood k 0.14 W/m/K x rho 500 kg/m3 x c 1.7 kJ/kg/K (u), thermally thick slab")
_inp("dT_ignite", 330.0, "K", U, "piloted ignition about 350 C from 20 C (u)")
_inp("A_contact", 1.0e-4, "m2", U, "1 cm2 contact patch (u)")
_inp("f_transfer", 0.5, "1", U, "share of the gem's heat that enters the wood face (u)")
# A3: body
_inp("E_burst", 3.0e4, "J", SRC, "Q12 in docs/magic-design.md: thrown-rock scale, about 30 kJ burst")
_inp("P_peak_max", 2.5e3, "W", U, "sheet B2: 1-2.5 kW peak for seconds (u)")
_inp("P_peak_min", 1.0e3, "W", U, "sheet B2")
_inp("Q_body_max", 1.2e6, "J", U, "docs/magic-design.md 2.5: about 1.2 MJ of waste before organ damage (5 K x 245 kJ/K, c 3.5 kJ/kg/K (u)); Q6: 1 MJ warms 70 kg about 4 K")
_inp("E_fireball", 9.0e8, "J", SRC, "case C26: 0.9 GJ effect; docs/magic-design.md Q14")
_inp("m_body", 70.0, "kg", SRC, "Q6 (70 kg body)")
_inp("c_body", 3.5e3, "J/(kg K)", U, "docs/magic-design.md 2.5, (u)")
# A1 / A7: weak link
_inp("k_x_max", 1.0e-2, "1", SRC, "library note R6 (docs/magic-science.md, 2026-11-27): compulsory about 1e-2 x g_M when carriers are electrically charged")
_inp("leak_max", 1.0e-3, "1", SRC, "case C189 (speed split below about 1e-3); sheet A7 upper bound")
_inp("g_M_ref", 1.0, "1", ASM, "reference point g_M = 1 (alpha_M = alpha_EM); the sheet gives no value for A1, so a scan is reported")
_inp("d_grain_lo", 1.0e-3, "m", U, "granite grain 1-5 mm (u)")
_inp("d_grain_hi", 5.0e-3, "m", U, "granite grain 1-5 mm (u)")
_inp("theta_compass", math.radians(0.5), "rad", U, "a visible compass twitch of 0.5 degree (u)")
_inp("V_cast", 1.0, "m3", U, "volume over which a strong casting's field energy sits (u)")
# A4, A5
_inp("v_pack_lo", 10.0, "m/s", U, "case C187 'tens of m/s' read as 10-99 m/s")
_inp("v_pack_hi", 99.0, "m/s", U, "case C187 'tens of m/s' read as 10-99 m/s")
_inp("f_brain_max", 100.0, "Hz", SRC, "sheet A5 row and Q2.4: brain 0.5-100 Hz")
_inp("T_cold_env", 275.0, "K", U, "deep ocean crust and water about 2 C (u)")
# A6: ring
_inp("R_ring", 0.1, "m", U, "a hand-built ring of 10 cm radius (u)")
_inp("a_wire", 5.0e-3, "m", U, "wire radius 5 mm (u)")
_inp("I_bolt", 3.0e4, "A", U, "sheet 4: lightning tens of kA (u)")
_inp("n_kT", 40.0, "1", U, "by analogy with B5 (E_b0/kT about 40 for ten years); the sheet gives no n_kT (OQ19)")
_inp("T_room", 300.0, "K", SRC, "B6 uses 300 K")
# A9 retention
_inp("n_ret_lo", 40.0, "kT", SRC, "case C151, sheet A9 row: retention over 40-43 kT")
_inp("n_ret_hi", 43.0, "kT", SRC, "case C151, sheet A9 row")
# A11 slow cadence
_inp("tau_m5", 1.0, "s", SRC, "sheet 5.1: 40 ticks of 25 ms = 1 s")


@dataclass
class Dial:
    id: str
    symbol: str
    unit: str
    sheet_row: str
    provisional: Optional[float] = None
    provisional_note: str = ""
    log: bool = True


@dataclass
class Bound:
    id: str
    dial: str
    side: str                     # "lower" or "upper" (direction of the inequality on the dial)
    case: str                     # the cases and rules that force it
    ineq: str                     # the inequality in words and symbols
    source: str
    fn: Callable[["Ctx"], Optional[float]]
    tag: Optional[str] = None     # scenario tag; a scenario may switch a tagged bound off
    open_q: Optional[str] = None  # set when the bound needs a decision nobody has made
    sens: Optional[Callable[[], Tuple[Tuple[str, ...], List[Tuple]]]] = None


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
    """Evaluation context.  `excluded` is the set of switched-off tags (a scenario)."""

    def __init__(self, excluded=frozenset()):
        self.excluded = frozenset(excluded)
        self._used: List[str] = []
        self._cache: Dict[Tuple[str, str], Optional[float]] = {}

    def v(self, name: str) -> float:
        self._used.append(name)
        return INPUTS[name].value

    def lo(self, dial: str) -> Optional[float]:
        return self._side(dial, "lower")

    def hi(self, dial: str) -> Optional[float]:
        return self._side(dial, "upper")

    def _side(self, dial, side):
        key = (dial, side)
        if key not in self._cache:
            saved = self._used
            self._used = []
            vals = [e.value for e in self.evaluate_side(dial, side) if e.value is not None]
            self._used = saved
            if not vals:
                r = None
            else:
                r = max(vals) if side == "lower" else min(vals)
            self._cache[key] = r
        return self._cache[key]

    def evaluate(self, b: Bound) -> Evaluated:
        saved = self._used
        self._used = []
        val = b.fn(self)
        used = tuple(dict.fromkeys(self._used))
        self._used = saved
        if val is None or b.open_q is not None:
            status = "OPEN"
            val = None
        else:
            status = max((INPUTS[n].status for n in used), key=lambda s: _RANK[s], default=SRC)
        return Evaluated(b, val, used, status)

    def evaluate_side(self, dial: str, side: str) -> List[Evaluated]:
        return [self.evaluate(b) for b in BOUNDS
                if b.dial == dial and b.side == side and b.tag not in self.excluded]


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


def solve(dial: str, excluded=frozenset(), only_status: Optional[str] = None) -> Window:
    """Solve one dial.  only_status='SRC' keeps only fully sourced bounds (the strict window)."""
    ctx = Ctx(excluded)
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
# Dials and bounds
# --------------------------------------------------------------------------------------------
# ---- A1 alpha_M ----------------------------------------------------------------------------
_dial("A1", "alpha_M (q_M = sqrt(alpha_M/alpha_EM) e)", "1",
      "A1: ring-up 0.2-1 s, C169 draw measurable / granite leftover below hiss, no runaway in lightning",
      None, "(u), solver")


def _a1_u1(c):
    # speed leak eps_x^2 g_M^2 / (16 pi^2) = k_x^2 g_M^4 / (16 pi^2) <= leak_max, g_M^2 = alpha_M/alpha_EM
    k, L = c.v("k_x_max"), c.v("leak_max")
    return ALPHA_EM * 4.0 * math.pi * math.sqrt(L) / k


_bound("A1.U1", "A1", "upper", "C189 (speed split below 1e-3), D6 correction, A7",
       "k_x^2 (alpha_M/alpha_EM)^2 / (16 pi^2) <= leak_max, with k_x at its R6 value: "
       "alpha_M <= alpha_EM 4 pi sqrt(leak_max) / k_x_max",
       "sheet T3 and A7 row; C189; library note R6", _a1_u1)


def _granite_sens():
    rows = []
    for d in (INPUTS["d_grain_lo"].value, 2e-3, INPUTS["d_grain_hi"].value):
        n = (INPUTS["dx"].value / d) ** 3
        rows.append((f"{d*1e3:.0f} mm", f"{n:.3g}", f"{1/math.sqrt(n)*100:.2f} %"))
    return ("grain size d_g", "grains per voxel N = (dx/d_g)^3", "leftover f/sqrt(N) (f = 1)"), rows


_bound("A1.U2", "A1", "upper", "A2, C46, C166, N33: granite leftover stays below the hiss",
       "leftover signal < hiss.  Under the sheet's own pairing (hiss spectral density 4 k_B T Gamma_M with "
       "Gamma_M the dissipative conductance, both scaling as q_M^2) the ratio does not depend on alpha_M",
       "sheet 1.3 (hiss, 'not a term'), IR10, N33; C46 says about 1%", lambda c: None,
       open_q="W1: the granite-below-hiss test does not bound alpha_M (it bounds f/sqrt(N), a material number). "
              "What does bound alpha_M from above besides the C189 speed leak?",
       sens=_granite_sens)


def _bolt_sens():
    rows = []
    kx = INPUTS["k_x_max"].value
    for g in (0.1, 1.0, 3.0, 10.0):
        rows.append((f"{g:g}", f"{ALPHA_EM*g*g:.3g}", f"{kx*kx*g*g*INPUTS['E_G4_bolt'].value:.3g} J"))
    return ("g_M", "alpha_M", "bolt energy reaching the magic field, eps_x^2 x 1 GJ (one pass, no gain)"), rows


_bound("A1.U3", "A1", "upper", "C146, G4: no runaway in a lightning bolt",
       "the energy a 1 GJ bolt pumps into the magic field (eps_x^2 E_bolt, times any loop gain) stays below "
       "what counts as a runaway",
       "G4; C29; sheet T3", lambda c: None,
       open_q="W2: what energy (or gain) counts as a runaway for a bolt?  No decision gives the number.",
       sens=_bolt_sens)

_bound("A1.L1", "A1", "lower", "C183, D6 (ring-up 0.2-1 s), C169 (draw measurable)",
       "ring-up time = stored energy / source power in [0.2, 1] s, with the source power = eta_b x body "
       "power; alpha_M enters through the radiation resistance of IR7",
       "sheet 1.2 (pulse launch), P2, IR7", lambda c: None,
       open_q="W3: the brain's field power as a function of alpha_M needs the casting band (OQ5) and the "
              "source normalisation p_ref (OQ15).  Neither is decided.  Also W13: alpha_M and eta_b (A3) both "
              "claim to set how strongly a body drives the field; the sheet gives no relation between them.")

# ---- A2 e_1 and ratio ----------------------------------------------------------------------
_dial("A2e", "e_1 (J/kg), store energy per kg at s = 1", "J/kg",
      "A2: gem lights wood, spark of a kJ / no planet-scale bomb from charged ore", 1.0e5,
      "e_1 1e5 J/kg (u)")
_dial("A2r", "e_cap / e_1 (cracking ratio)", "1",
      "A2: ratio e_cap/e_1 > 1", 2.0, "ratio 2 (u)")

_bound("A2e.L1", "A2e", "lower", "reply 11 section 2 (a spark costs kJ to 100 kJ); sheet A2 row",
       "a held gem of at most m_gem holds a 1 kJ spark at s = 1: e_1 >= E_spark_min / m_gem",
       "sheet A2 row (e_1 >= 1e4 J/kg)", lambda c: c.v("E_spark_min") / c.v("m_gem"))


def _wood(c):
    # Thermally thick slab: t_ig = (pi/4) k rho c dT^2 / q^2  ->  q = dT sqrt(pi k rho c / (4 t)).
    t, krc, dT, A, f = (c.v("t_ignite"), c.v("k_rho_c_wood"), c.v("dT_ignite"),
                        c.v("A_contact"), c.v("f_transfer"))
    q = dT * math.sqrt(math.pi * krc / (4.0 * t))
    E = q * A * t / f
    return E / c.v("m_gem")


_bound("A2e.L2", "A2e", "lower", "reply 11 section 2 (a contact gem lights wood within seconds)",
       "heat delivered by contact in t_ignite at the ignition flux q = dT sqrt(pi k rho c / (4 t)): "
       "e_1 m_gem f_transfer >= q A t  (weaker than A2e.L1, shown so the case is not lost)",
       "thermal-slab ignition time (Carslaw and Jaeger; Babrauskas, Ignition Handbook), wood properties (u)",
       _wood)

_bound("A2e.U1", "A2e", "upper", "G4, C146: no planet-scale bomb from an ore body charged by B_ext",
       "the whole store released at cracking, e_cap M_ore = r e_1 M_ore, stays below one bolt's energy: "
       "e_1 <= E_G4_bolt / (M_ore r_min), with r_min the lower edge of the ratio window",
       "sheet A2 row (e_1 <= 1e6 J/kg at ratio 1); IR6",
       lambda c: (c.v("E_G4_bolt") / (c.v("M_ore") * c.lo("A2r"))) if c.lo("A2r") else None)

_bound("A2e.U2", "A2e", "upper", "G4, C146 (lava), IR5 as written",
       "IR5's writing target s_* = B_par/B_c(T) is unbounded as T goes to T_c, so every magnetite-bearing "
       "rock that cools through its Curie point in B_ext can pass s_crack and crack: "
       "e_1 <= E_G4_bolt / (M_lava_mag r_min).  Applies only while s_* is unclamped.",
       "sheet 1.4 IR5, IR6, G4", lambda c: (c.v("E_G4_bolt") / (c.v("M_lava_mag") * c.lo("A2r")))
       if c.lo("A2r") else None, tag="ir5_unclamped")

_bound("A2r.L1", "A2r", "lower", "G6, sheet 1.3 T5 (e_cap >= e_1), IR6",
       "cracking is not a knife edge at full alignment: s_crack^2 = r >= G6 factor (2)",
       "G6; sheet T5", lambda c: c.v("G6_factor"))

_bound("A2r.L2", "A2r", "lower", "G4, C28, B7: a store charged anywhere in the planetary field must not crack",
       "the softest writable ore (B_c = B_ext_min) in the strongest region reaches s = B_ext_max/B_c; "
       "its energy is s^2 e_1, so r >= (B_ext_max / (Bc_over_Bext_min B_ext_min))^2",
       "sheet B7, IR5 (s_* = B_par/B_c), T5", lambda c: (c.v("B_ext_max") / (c.v("Bc_over_Bext_min") * c.v("B_ext_min"))) ** 2,
       tag="ir5_unclamped")


def _r_hi(c):
    lo = c.lo("A2e")
    return c.v("E_G4_bolt") / (c.v("M_ore") * lo) if lo else None


_bound("A2r.U1", "A2r", "upper", "G4, C146 (ore), spark case (e_1 at its lower edge)",
       "e_cap = r e_1 <= E_G4_bolt / M_ore with e_1 at its lower edge: r <= E_G4_bolt / (M_ore e_1_min)",
       "sheet A2 row; IR6", _r_hi)
_bound("A2r.U2", "A2r", "upper", "G4, C146 (lava), IR5 as written",
       "r <= E_G4_bolt / (M_lava_mag e_1_min).  Applies only while s_* is unclamped.",
       "sheet IR5, IR6, G4",
       lambda c: (c.v("E_G4_bolt") / (c.v("M_lava_mag") * c.lo("A2e"))) if c.lo("A2e") else None,
       tag="ir5_unclamped")

# ---- A3 eta_b -----------------------------------------------------------------------------
_dial("A3", "eta_b (field watts per fuel watt at sigma = 1)", "1",
      "A3: thrown-rock burst about 30 kJ, C26 / sustained 300 W, peak 1-2.5 kW, 1 MJ warms 70 kg 4 K", None,
      "(u); the design note 2.5 uses 0.6", log=False)


def _burst_sens():
    rows = []
    for t in (10.0, 20.0, 30.0, 60.0):
        row = [f"{t:g} s"]
        for P in (INPUTS["P_peak_min"].value, INPUTS["P_peak_max"].value):
            eta = INPUTS["E_burst"].value / (P * t)
            row.append(f"{eta:.2f}" if eta <= 1 else f"{eta:.2f} (impossible, > 1)")
        rows.append(tuple(row))
    return ("burst length", "eta_min at 1 kW peak", "eta_min at 2.5 kW peak"), rows


_bound("A3.L1", "A3", "lower", "Q12, C26: the body alone delivers a thrown-rock burst",
       "eta_b P_peak t_burst >= E_burst (30 kJ of field energy within the burst), P_peak 1-2.5 kW",
       "docs/magic-design.md Q12 and 2.5; sheet B2", lambda c: None,
       open_q="W4: how long is a burst?  The 30 kJ figure is energy; the peak power only holds 'for seconds'.  "
              "Below about 12 s even eta = 1 at 2.5 kW cannot deliver 30 kJ.",
       sens=_burst_sens)

_bound("A3.U1", "A3", "upper", "C26, Q6: a body alone is not a fireball",
       "field energy a body delivers before its waste reaches the heat cap, eta/(1-eta) Q_body_max, stays below "
       "a fireball E_fireball: eta <= E_fireball / (E_fireball + Q_body_max)",
       "case C26; docs/magic-design.md 2.5 (conversion waste (1-eta) E/eta goes to the body); Q6",
       lambda c: c.v("E_fireball") / (c.v("E_fireball") + c.v("Q_body_max")))

# ---- A4 air cutoff -------------------------------------------------------------------------
_dial("A4", "x = omega_0,air / omega_cast (default air)", "1",
      "A4: casting bands pass in default air (C185) / slow-air pack crawls at tens of m/s (C187)", None, "(u)")


def _llike_sens():
    rows = []
    for f in (0.5, 0.9, 0.99, 0.999):
        rows.append((f"{f:g} c", f"{math.sqrt(1 - f*f):.4f}"))
    return ("lowest group speed called 'light-like'", "x_max = omega_0 / omega_cast"), rows


_bound("A4.U1", "A4", "upper", "C185, Q4.2 (typical casting is light-like in air)",
       "group speed v_g = c sqrt(1 - x^2) >= v_light-like: x <= sqrt(1 - (v_light-like/c)^2)",
       "sheet 1.2 pulse kinematics", lambda c: None,
       open_q="W5a: 'light-like' has no number.  W5b: the casting band is not fixed (OQ5), so x has no "
              "absolute scale.", sens=_llike_sens)
_bound("A4.L1", "A4", "lower", "C188: a very low-frequency ward hum stays near field in default air",
       "omega_hum <= omega_0, i.e. x >= omega_hum / omega_cast",
       "sheet 1.2 (packets with omega <= omega_0 are evanescent)", lambda c: None,
       open_q="W5c: the frequency of a 'very low-frequency ward hum' is not given.")

_dial("A4p", "delta = 1 - omega_0/omega of a slow-air pack pulse", "1",
      "A4 slow-air pack: pulses crawl at tens of m/s (C187) without Cherenkov (N27)", None,
      "(u)")


def _delta_of_v(v):
    # delta = 1 - sqrt(1 - beta^2) = beta^2 / (1 + sqrt(1 - beta^2)), stable for beta ~ 1e-7.
    b2 = (v / C_LIGHT) ** 2
    return b2 / (1.0 + math.sqrt(1.0 - b2))


_bound("A4p.U1", "A4p", "upper", "C187 (tens of m/s), N27",
       "v_g = c sqrt(delta (2 - delta)) <= v_pack_hi: delta <= delta(v_pack_hi) (a larger delta is faster)",
       "sheet 1.2 pulse kinematics (n = 1 in air)", lambda c: _delta_of_v(c.v("v_pack_hi")))
_bound("A4p.L1", "A4p", "lower", "C187 (visible, dodgeable but not frozen)",
       "v_g >= v_pack_lo: delta >= delta(v_pack_lo)",
       "sheet 1.2 pulse kinematics", lambda c: _delta_of_v(c.v("v_pack_lo")))

# ---- A5 f_max -----------------------------------------------------------------------------
_dial("A5", "f_max (Hz), bandwidth of the low-pass on sources", "Hz",
      "A5: coil and gem-cavity bands pass, brain 0.5-100 Hz / sunlit rock's fast incoherent heat filtered", 1.0e13,
      "near 1e13 Hz is D4's thermal ceiling")
_bound("A5.L1", "A5", "lower", "Q2.4, B3: the brain's 0.5-100 Hz patterns couple",
       "f_max >= f_brain_max = 100 Hz", "sheet A5 row, B3, Q2.4", lambda c: c.v("f_brain_max"))
_bound("A5.L2", "A5", "lower", "MS4: engraved-coil and gem-cavity bands pass",
       "f_max >= the highest casting band",
       "sheet A5 row", lambda c: None,
       open_q="W5b: the casting band is not fixed by any decision (OQ5).")
_bound("A5.U1", "A5", "upper", "C166, N20, A2: sunlit rock's fast incoherent heat is filtered",
       "f_max <= k_B T_cold / h, below the thermal-motion band of the coldest environment that must stay inert",
       "Planck relation (CODATA); D4's 'about 1e13 Hz'; T_cold (u)",
       lambda c: K_B * c.v("T_cold_env") / H_PLANCK)

# ---- A6 surgery gate ----------------------------------------------------------------------


def ring_inductance(R, a):
    """Self-inductance of a thin circular ring, L = mu0 R (ln(8R/a) - 2) (Landau and Lifshitz,
    Electrodynamics of Continuous Media, section 33)."""
    return MU0 * R * (math.log(8.0 * R / a) - 2.0)


def phi0_magic(g_M):
    """Magic flux quantum h/(2 q_M), q_M = g_M e: the SI-analogue unit of the sheet (OQ1)."""
    return PHI0 / g_M


_dial("A6", "W_th (flux quanta of a doorway ring)", "1",
      "A6: a human-built flux-threaded ring opens a pair (C175, C176) / lightning, magma, crust, sun's core open "
      "nothing (C177, G4, N26)", None, "(u); the definition W over thermal is ASSUMED (OQ19)")


def _w_nat(c):
    g, k = c.v("g_M_ref"), c.v("k_x_max")
    R, d, I = c.v("R_ring"), c.v("R_ring"), c.v("I_bolt")
    B = MU0 * I / (2.0 * math.pi * d)
    phi = k * g * B * math.pi * R * R          # eps_x = k_x g_M converts the bolt's B to a magic field
    return phi / phi0_magic(g)


_bound("A6.L1", "A6", "lower", "G4, C146, C177: a bolt next to a ring must not open it",
       "W_th > W_bolt = eps_x B_bolt pi R^2 / Phi_0M, B_bolt = mu0 I/(2 pi R), eps_x = k_x g_M, "
       "Phi_0M = h/(2 g_M e)",
       "sheet 1.3 T3/T7, A6; Biot-Savart; flux quantum (CODATA)", _w_nat)


def _w_stab(c):
    g, R, a = c.v("g_M_ref"), c.v("R_ring"), c.v("a_wire")
    L = ring_inductance(R, a)
    return math.sqrt(2.0 * L * c.v("n_kT") * K_B * c.v("T_room")) / phi0_magic(g)


_bound("A6.L2", "A6", "lower", "sheet T7 and OQ19: E_ring >= n_kT k_B T",
       "(W Phi_0M)^2 / (2 L_ring) >= n_kT k_B T: W_th >= sqrt(2 L n_kT k_B T) / Phi_0M",
       "sheet A6 row (ASSUMED definition, OQ19); ring inductance (Landau and Lifshitz)", _w_stab)


def _w_human(c):
    g, R, a = c.v("g_M_ref"), c.v("R_ring"), c.v("a_wire")
    L = ring_inductance(R, a)
    return math.sqrt(2.0 * L * c.v("E_spark_min")) / phi0_magic(g)


_bound("A6.U1", "A6", "upper", "C175, C176: a human-built ring opens a pair",
       "W_th <= W_human = sqrt(2 L_ring E_src) / Phi_0M with E_src = 1 kJ (the smallest usable store, "
       "all of it put into ring flux: an upper limit on what a human can do)",
       "sheet A6, A2; ring energy Phi^2/(2L)", _w_human)

_bound("A6.L3", "A6", "lower", "C177, G4: lava, deep crust and the sun's core open nothing; 'the gate is organisation, "
       "not raw energy'", "W_th must exceed the flux count of any ordinary loop in those environments, or a "
       "test of organisation (a condensate ring, T < T_pair) must be part of the gate",
       "sheet A6 row and T7; D5", lambda c: None,
       open_q="W6: the sheet's gate (W >= W_th and E_ring >= n_kT k_B T) has no organisation test.  See F4: any "
              "environment with B x area beyond a few hundred tesla times 0.03 m^2 passes the flux test.")

# ---- A7 k_x -------------------------------------------------------------------------------
_dial("A7", "k_x (eps_x = k_x g_M)", "1",
      "A7: lightning raises local field, compass twitches near strong casting / ordinary wiring does not cast, "
      "speed leak below 1e-3", None, "k_x in [0, 1e-2] (R6)")


def _a7_l1(c):
    dB = c.v("B_ext_max") * math.tan(c.v("theta_compass"))
    B_M = math.sqrt(2.0 * MU0 * c.v("E_spark_max") / c.v("V_cast"))
    return dB / (c.v("g_M_ref") * B_M)


_bound("A7.L1", "A7", "lower", "C30: a compass twitches near strong casting",
       "eps_x B_M >= B_ext_max tan(theta): k_x >= B_ext_max tan(theta) / (g_M B_M), "
       "B_M = sqrt(2 mu0 E_cast / V), E_cast = 100 kJ (the top of the spark range)",
       "sheet T3, B7; reply 11 spark range; field energy density B^2/(2 mu0)", _a7_l1)
_bound("A7.U1", "A7", "upper", "R6: kinetic mixing compulsory at about 1e-2 x g_M for charged carriers",
       "k_x <= k_x_max", "library note R6 (docs/magic-science.md 2026-11-27); sheet A7 row", lambda c: c.v("k_x_max"))
_bound("A7.U2", "A7", "upper", "C189: speed split below 1e-3",
       "k_x^2 g_M^4 / (16 pi^2) <= leak_max: k_x <= 4 pi sqrt(leak_max) / g_M^2",
       "case C189; sheet A7 row", lambda c: 4.0 * math.pi * math.sqrt(c.v("leak_max")) / c.v("g_M_ref") ** 2)
_bound("A7.U3", "A7", "upper", "A2: ordinary wiring does not cast",
       "magic field made by a household wire (eps_x B_wire) stays below the hiss floor of a sensor",
       "A2; C109", lambda c: None,
       open_q="W1b: no sensor noise floor or 'casting' threshold is defined, so the bound cannot be written.")

# ---- A8 g_chi, g_Q -------------------------------------------------------------------------
_dial("A8", "g_chi (J s), g_Q (J/m^3)", "J s",
      "A8: a lodestone couples, a plain bar does not (C161) / a sleeping bear a faint background (C174)")
_bound("A8.L1", "A8", "lower", "C161, C166 (a meditating person couples)",
       "g_chi tau_w h_s of a living body >= the hiss floor, h_s = P_s Gamma_e",
       "sheet T6", lambda c: None,
       open_q="W8: tau_w (the chiral twist of the ambient order), the normalisation of S_ij and the source "
              "normalisation p_ref are not decided (OQ9, OQ15).  Note: the lodestone case enters through the weak "
              "link T3 as bound currents (OQ8), not through g_chi.")
_bound("A8.U1", "A8", "upper", "C174, D4 note 3 (sleeping bear a faint background)",
       "g_chi tau_w h_s of a sleeping animal << a working", "sheet T6", lambda c: None,
       open_q="W8: same missing inputs as A8.L1.")

# ---- A9 K p -------------------------------------------------------------------------------
_dial("A9", "K p (J), chiral stiffness times pitch", "J",
      "A9: retention over 40-43 kT for decades (C151); knots cm to m / a lamp leaves no scar (C152)")


def _kp_sens():
    rows = []
    kT = K_B * INPUTS["T_room"].value
    for cr in (0.1, 1.0, 10.0):
        rows.append((f"{cr:g}", f"{INPUTS['n_ret_lo'].value*kT/cr:.3g} J",
                     f"{INPUTS['n_ret_hi'].value*kT/cr:.3g} J"))
    return ("barrier over K p (Bucket C1/C2)", "K p for 40 kT at 300 K", "K p for 43 kT"), rows


_bound("A9.L1", "A9", "lower", "C151 (retention), C2",
       "retention barrier = c_ret K p >= 40-43 k_B T: K p >= 40 k_B T / c_ret, with c_ret from M-Lab 3a (C1, C2)",
       "sheet A9 row, section 4 Bucket C", lambda c: None,
       open_q="W9: c_ret (the retention barrier over K p) is a Bucket C ratio that M-Lab 3a has not yet "
              "exported.  The formula is written; the number waits for the lab.", sens=_kp_sens)
_bound("A9.L2", "A9", "lower", "C152 (a lamp leaves no scar), C4",
       "the lamp's pulse energy stays below the nucleation threshold C4 K q0^2 times the pulse volume",
       "sheet A9 row, Bucket C4", lambda c: None,
       open_q="W9: waits for C4 from M-Lab 3a, and for the lamp's pulse energy and volume.")

_bound("A9.U1", "A9", "upper", "sheet A9 row (knots cm to m)",
       "no case in the sheet bounds K p from above; 'knots cm to m' bounds the pitch p, and a scar-free lamp "
       "(A9.L2) is also a lower edge", "sheet A9 row", lambda c: None,
       open_q="W9b: a bound from above on K p needs a case (for example a stiffness at which a spell cannot flex "
              "space, C152 reversed); none is carded.")

# ---- A10 T_pair, lambda_L -----------------------------------------------------------------
_dial("A10T", "T_pair (K), condensate pairing temperature", "K",
      "A10: dead zones form where wanted / ordinary rooms and ocean inert (A2, C46)", log=False)
_bound("A10T.U1", "A10T", "upper", "A2, C46: ordinary rooms and ocean stay inert",
       "T_pair < T_cold_env (no condensate in the coldest ordinary environment)",
       "sheet A10 row (T_cold_env (u))", lambda c: c.v("T_cold_env"))
_bound("A10T.L1", "A10T", "lower", "R0 T10: dead zones form where wanted",
       "T_pair >= the temperature a builder can hold a region at, or the condensate is formed by density and "
       "twist (a(T, rho, tau_w)) and not by cold",
       "sheet T2", lambda c: None,
       open_q="W10: the sheet does not say by what means a dead zone is formed, so the lower edge of T_pair "
              "cannot be written.")

_dial("A10L", "lambda_L (m), London screening length", "m",
      "A10: borders sharp at 5 cm (R0 T10)")
_bound("A10L.U1", "A10L", "upper", "R0 T10: borders sharp at 5 cm",
       "lambda_L <= dx (the border sits within one cell)", "sheet A10 row, Grid", lambda c: c.v("dx"))
_bound("A10L.L1", "A10L", "lower", "R0 T10, sheet 1.2: the quasi-static solve resolves the screening",
       "lambda_L >= a resolved fraction of dx", "sheet 1.2", lambda c: None,
       open_q="W10b: no decision says how many cells per screening length the solve needs.")

# ---- A11 slow rates -----------------------------------------------------------------------
_dial("A11", "tau_relax = 1/Gamma (s) of Gamma_psi, gamma_1, sigma_n", "s",
      "A11: slower than dt per implicit step allowed / not faster than the M5 cadence needs (1 s)")
_bound("A11.L1", "A11", "lower", "sheet 1.2 and 5.1: the slow sector steps once per M5 cadence",
       "tau_relax >= 40 dt = 1 s (a faster relaxation is not resolved by the slow sector)",
       "sheet A11 row, 5.1", lambda c: c.v("tau_m5"))
_bound("A11.L0", "A11", "lower", "sheet A11 row ('relaxation not faster than the grid resolves')",
       "tau_relax >= dt", "sheet A11 row", lambda c: c.v("dt"))
_bound("A11.U1", "A11", "upper", "any case that needs a fast border to settle",
       "tau_relax <= the settling time a case demands",
       "sheet A11 row ('unless a case demands it')", lambda c: None,
       open_q="W11: no case gives a settling time for borders, tangles or conduction.")

# --------------------------------------------------------------------------------------------
# Derived checks and findings (each is arithmetic on the inputs above)
# --------------------------------------------------------------------------------------------
SCENARIOS = {
    "as written": frozenset(),
    "IR5 clamped": frozenset({"ir5_unclamped"}),
}


def check_body_numbers():
    """The sheet's own body arithmetic: 1 MJ warms 70 kg about 4 K; eta 0.6 gives 1.8 MJ."""
    dT = 1.0e6 / (INPUTS["m_body"].value * INPUTS["c_body"].value)
    Q = INPUTS["Q_body_max"].value
    return {"dT_1MJ": dT, "field_at_eta_0.6": 0.6 / 0.4 * Q,
            "eta_max": INPUTS["E_fireball"].value / (INPUTS["E_fireball"].value + Q)}


def check_ir5_unbounded():
    """F1.  IR5 target s_* = B_par/B_c(T), B_c(T) = B_c0 (1 - T/T_c).  s_* passes s_crack = sqrt(r) when
    1 - T/T_c < B_ext / (B_c0 s_crack).  Returns the distance below T_c in kelvin for each r."""
    out = []
    Bx = INPUTS["B_ext_max"].value
    Bc0 = INPUTS["Bc0_magnetite"].value
    Tc = INPUTS["Tc_magnetite"].value
    for r in (2.0, 6.76, 100.0):
        s_crack = math.sqrt(r)
        delta = Bx / (Bc0 * s_crack)
        out.append({"r": r, "s_crack": s_crack, "delta": delta, "dT_K": delta * Tc})
    return out


def check_a4_tuning():
    """F2.  The slow-air pack needs delta in [delta(v_hi), delta(v_lo)].  Relative width of the omega_0 window,
    the doubles it needs, and the pulse length a spectrum that narrow implies (tau >= 1/delta_omega)."""
    lo = _delta_of_v(INPUTS["v_pack_lo"].value)
    hi = _delta_of_v(INPUTS["v_pack_hi"].value)
    width = hi - lo
    getcontext().prec = 60
    # exact check that the edges give the speeds back: v = c sqrt(delta (2 - delta))
    back_lo = C_LIGHT * math.sqrt(lo * (2.0 - lo))
    back_hi = C_LIGHT * math.sqrt(hi * (2.0 - hi))
    ulp = 2.0 ** -53
    rows = []
    for f in (1.0e3, 1.0e6, 1.0e9):
        omega = 2.0 * math.pi * f
        rows.append((f, 1.0 / (width * omega)))
    return {"delta_lo": lo, "delta_hi": hi, "width": width, "ulps": width / ulp, "back_hi": back_hi,
            "back_lo": back_lo, "delta_ratio": hi / lo, "pulse_s": rows}


def check_a6_numbers():
    """F4 numbers for the doorway ring at the reference g_M."""
    g = INPUTS["g_M_ref"].value
    R, a = INPUTS["R_ring"].value, INPUTS["a_wire"].value
    L = ring_inductance(R, a)
    Phi_max = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value)
    k = INPUTS["k_x_max"].value
    B_crit = Phi_max / (k * g * math.pi * R * R)
    scan = []
    for gg in (0.1, 1.0, 10.0):
        lo = k * gg * gg * (MU0 * INPUTS["I_bolt"].value / (2 * math.pi * R)) * math.pi * R * R / PHI0
        hi = math.sqrt(2.0 * L * INPUTS["E_spark_min"].value) * gg / PHI0
        scan.append((gg, lo, hi, hi / lo))
    return {"L": L, "Phi_max": Phi_max, "B_crit": B_crit, "scan": scan}


def check_other():
    """Side checks quoted in the report."""
    n_max = C_LIGHT / 1.0e4        # N27: n < c / v_max, v_max = 1e4 m/s (u), sheet 1.2
    n_ticks = INPUTS["m5_ticks"].value * INPUTS["dt"].value
    gem_100kJ = INPUTS["E_spark_max"].value / (INPUTS["E_G4_bolt"].value / INPUTS["M_ore"].value)
    return {"n_max": n_max, "cadence_s": n_ticks, "gem_mass_100kJ_at_ecap_max": gem_100kJ,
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
        s = f"{x:.3g}"
    else:
        s = f"{x:.4g}"
    return s


def _row(cells):
    return "| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |"


def _table(header, rows):
    return "\n".join([_row(header), _row(["---"] * len(header))] + [_row(r) for r in rows])


def flags_for(windows: Dict[str, Dict[str, Window]]):
    """Structural flags from the windows themselves: every EMPTY or KNIFE window, and every NARROW one."""
    out = []
    for dial, per in windows.items():
        for scen, w in per.items():
            if w.verdict in ("EMPTY", "KNIFE", "NARROW"):
                out.append((w.verdict, dial, scen, w))
    return out


def build_report() -> str:
    windows: Dict[str, Dict[str, Window]] = {}
    strict: Dict[str, Window] = {}
    for d in DIALS:
        windows[d] = {name: solve(d, ex) for name, ex in SCENARIOS.items()}
        strict[d] = solve(d, only_status=SRC)
    L: List[str] = []
    a = L.append
    a("# M-Lab 1 report: Bucket A windows (Level 1 target sheet v1.1)")
    a("")
    a("Produced by `lab/magicL/l1_windows.py` (tests: `test_l1_windows.py`).  Every window below is arithmetic on the "
      "inputs listed at the end; nothing is fitted.  Method: reply 11 section 2 and sheet section 4.")
    a("")
    a("**How to read it.**  A bound is a lower or an upper edge on the dial, written as an inequality in physical "
      "units.  Its status is the weakest status of the inputs it reads: SRC (every input cited), ASM (an input the "
      "sheet itself declared ASSUMED), U (an input marked unverified, needs a source), or OPEN (the bound needs a "
      "decision nobody has made; it carries a question and does not enter the window).  The window is "
      "[largest lower edge, smallest upper edge].  The pick is the geometric middle.  G6 verdict: OK means the "
      "window spans a factor of 10 or more, NARROW 2 to 10, KNIFE under 2, EMPTY means the edges cross "
      "(a structural conflict).  ONE-SIDED means one edge is OPEN, so no pick can be made.")
    a("")
    a("**Scenarios.**  'as written' takes the sheet's IR5 exactly as it is.  'IR5 clamped' switches off the bounds that "
      "exist only because IR5's writing target is unbounded near the Curie point (finding F1).  The clamp is not "
      "adopted here; it is shown so the owner can see what the decision is worth (W7).")
    a("")
    # summary
    a("## 1. Windows")
    a("")
    hdr = ("Dial", "Scenario", "min", "max", "max/min", "geometric middle", "G6 verdict", "binding lower", "binding upper",
           "sheet provisional")
    rows = []
    for d, per in windows.items():
        for scen, w in per.items():
            if scen != "as written" and (per["as written"].lo == w.lo and per["as written"].hi == w.hi):
                continue
            dd = DIALS[d]
            prov = _fmt(dd.provisional) if dd.provisional is not None else dd.provisional_note or "none"
            rows.append((f"{d} {dd.symbol}", scen, _fmt(w.lo), _fmt(w.hi), _fmt(w.ratio), _fmt(w.geomid), w.verdict,
                         w.lo_id or "-", w.hi_id or "-", prov))
    a(_table(hdr, rows))
    a("")
    a("Units: " + "; ".join(f"{d}: {DIALS[d].unit}" for d in DIALS) + ".")
    a("")
    a("### 1.1 Strict windows (only fully sourced bounds, status SRC)")
    a("")
    rows = []
    for d, w in strict.items():
        rows.append((d, _fmt(w.lo), _fmt(w.hi), _fmt(w.ratio), w.verdict, w.lo_id or "-", w.hi_id or "-"))
    a(_table(("Dial", "min", "max", "max/min", "verdict", "lower from", "upper from"), rows))
    a("")
    a("### 1.2 Does the sheet's provisional value sit inside its window?")
    a("")
    rows = []
    for d, dd in DIALS.items():
        if dd.provisional is None:
            continue
        for scen, w in windows[d].items():
            if w.lo is None or w.hi is None:
                inside = "cannot tell (an edge is OPEN)"
            elif w.verdict == "EMPTY":
                inside = "no window"
            else:
                inside = "yes" if w.lo <= dd.provisional <= w.hi else "NO"
            rows.append((d, scen, _fmt(dd.provisional), _fmt(w.lo), _fmt(w.hi), inside))
    a(_table(("Dial", "Scenario", "provisional", "min", "max", "inside?"), rows))
    a("")
    # flags
    a("## 2. Flags: structural conflicts in the Level 1 functional")
    a("")
    fl = flags_for(windows)
    t4 = check_a4_tuning()
    lo4, hi4 = 1.0 - t4["delta_hi"], 1.0 - t4["delta_lo"]
    v4, r4, m4 = classify(lo4, hi4)
    fl.append((v4, "A4p (in omega_0/omega)", "as written",
               Window("A4p", lo4, hi4, "A4p.U1", "A4p.L1", r4, m4, v4)))
    a("**From the windows (automatic).**")
    a("")
    if fl:
        rows = []
        for v, d, s, w in fl:
            if d.startswith("A4p ("):
                rows.append((v, d, s, f"[1 - {t4['delta_hi']:.3g}, 1 - {t4['delta_lo']:.3g}]",
                             f"1 + {t4['width']:.3g}", "A4p.U1", "A4p.L1"))
            else:
                rows.append((v, d, s, f"[{_fmt(w.lo)}, {_fmt(w.hi)}]", _fmt(w.ratio), w.lo_id or "-", w.hi_id or "-"))
        a(_table(("Verdict", "Dial", "Scenario", "window", "max/min", "lower from", "upper from"), rows))
    else:
        a("none")
    a("")
    one_sided = [(d, windows[d]["as written"]) for d in DIALS if windows[d]["as written"].verdict in
                 ("ONE-SIDED", "UNBOUNDED")]
    a("**Dials with an OPEN edge (no pick possible yet):** " +
      ", ".join(f"{d} ({w.verdict})" for d, w in one_sided) + ".")
    a("")
    ir5 = check_ir5_unbounded()
    a4 = check_a4_tuning()
    a6 = check_a6_numbers()
    bn = check_body_numbers()
    oth = check_other()
    a("**From derived checks.**")
    a("")
    a("**F1. IR5's writing target is unbounded near the Curie point, so no value of e_1 or of the ratio makes lava safe.**  "
      "IR5 sets s_* = B_par / B_c(T) with B_c(T) = B_c0 (1 - T/T_c) (sheet 1.4).  As T approaches T_c from below, B_c "
      "goes to 0 and s_* goes to infinity, and the exact update reaches it at once (E_b = 0 once |B_par| >= B_c).  "
      "Cracking is at s_crack = sqrt(r).  So any rock holding a carrier material that cools through its Curie point in "
      "B_ext reaches s_crack at a finite distance below T_c.  With B_ext = 65 microtesla and B_c0 = 10 mT (u) for "
      "magnetite (T_c = 858 K): " +
      "; ".join(f"r = {x['r']:g}: s_crack {x['s_crack']:.2f}, crossed {x['dT_K']:.1f} K below T_c" for x in ir5) +
      ".  A volcano's cooling flow then releases e_cap per kilogram of its magnetite, which is why A2e.U2 and A2r.U2 "
      "empty the A2 windows in the 'as written' scenario (a 5e7 kg flow, a 1 GJ ceiling, e_cap at most 20 J/kg against "
      "a spark that needs 1e4 J/kg).  G4 names lava; this is the sheet's own formula, not a dial setting.  The fix is "
      "in E, M or a coupling (a bound on s_*, a floor on B_c, or a cap on the field-driven target), not in a dial: "
      "owner decision W7.")
    a("")
    a("**F2. The slow-air pack has no G6 window in omega_0.**  With n = 1 in air (sheet 1.2), v_g = c sqrt(1 - "
      "(omega_0/omega)^2).  'Tens of m/s' (10-99 m/s, C187) needs delta = 1 - omega_0/omega between " +
      f"{_fmt(a4['delta_lo'])} and {_fmt(a4['delta_hi'])}: the window spans a factor of {a4['delta_ratio']:.0f} in delta "
      f"(so it passes G6 in that variable), but omega_0 itself has a relative width of {_fmt(a4['width'])}, which is "
      f"{a4['ulps']:.0f} double-precision units, so the dial must be held to about 13 digits.  A pulse whose spectrum is "
      "that narrow is long: tau >= 1/(width omega) is " +
      "; ".join(f"{f:g} Hz: {t:.3g} s" for f, t in a4["pulse_s"]) +
      ".  Real pulses are far broader, so their parts below omega_0 are evanescent and the rest is fast: a bolt does not "
      "crawl as one packet.  Cherenkov is not the constraint (phase speed is at least c for n = 1).  To get a slow, "
      "dodgeable bolt the sheet needs a different mechanism, which is a decision (D6 offers massive self-bound packets "
      "as the other route; the cutoff route as written is not robust).")
    a("")
    a("**F3. A1's granite-below-hiss bound does not bound alpha_M.**  The sheet pairs the hiss with the dissipative "
      "conductance Gamma_M (sheet 1.3, N33), and both leftover signal power and hiss power scale as q_M^2, so their "
      "ratio is independent of alpha_M to first order.  What that test bounds is f/sqrt(N), a material number: "
      "1/sqrt((dx/d_g)^3) is 0.28% to 3.2% for d_g = 1-5 mm, which matches C46's 'about 1%'.  The only upper edge on "
      f"alpha_M left is the C189 speed leak: alpha_M <= {_fmt(solve('A1').hi)} at k_x = 1e-2.  The lower edge needs the "
      "ring-up chain (W3).  Reported as ONE-SIDED, not guessed.")
    a("")
    a("**F4. A6's gate has no organisation test, so a flux-and-energy gate cannot satisfy G4 for strong fields.**  At the "
      f"reference g_M = 1 and a 10 cm ring (L = {_fmt(a6['L'])} H), putting 1 kJ into the ring gives at most "
      f"{_fmt(a6['Phi_max'])} Wb.  Any environment whose field through a 10 cm loop reaches B = {_fmt(a6['B_crit'])} T, "
      "seen through the weak link at k_x = 1e-2, threads as much flux as that human ring.  Lightning at the ring "
      "(30 kA, 10 cm) is far below it, so the lightning bound is satisfiable; a star's core field (estimates reach "
      "orders above that (u)) is not.  C177 says 'the gate is organisation, not raw energy', and the sheet's definition "
      "has no organisation term (T < T_pair, a condensate ring).  The flux-quantum count scales as g_M^2 for the "
      "environment and g_M for the human ring (scan in section 3, A6), so the window also closes for large g_M.  "
      "Decision W6.")
    a("")
    a("**F5. The sheet's Lower/Upper columns are by purpose, not by direction.**  For A4 ('casting bands pass' is an upper "
      "edge on the cutoff) and A6 ('a human ring opens' is an upper edge on the threshold, 'lightning opens nothing' a "
      "lower edge) the columns are reversed relative to the inequality.  For A9 both listed cases are lower edges on K p.  "
      "This solver assigns direction by the inequality.  Suggested fix: relabel the table columns 'must allow' and "
      "'must not allow'.")
    a("")
    a("**F6. Two sheet provisionals are outside their windows.**  A5 near 1e13 Hz is above k_B T/h = "
      f"{_fmt(K_B*INPUTS['T_cold_env'].value/H_PLANCK)} Hz at 275 K (section 1.2).  The ratio 2 sits on the G6 floor "
      "(A2r.L1) and below the B7 overshoot edge in the 'as written' scenario (A2r.L2: 6.76).")
    a("")
    a("**F7. A2 bounds depend on two sizes the sheet assumed (and the case does not give).**  If a 100 kJ spark has to come from "
      f"the same 0.1 kg gem, the gem must hold e_cap = 1e6 J/kg, which is exactly the A2e.U1 ceiling at one ton of ore: "
      f"zero margin (needed gem mass at the ceiling: {_fmt(oth['gem_mass_100kJ_at_ecap_max'])} kg).  The ore mass at which "
      "the clamped window closes is E_bolt / (r_min e_1_min) = "
      f"{_fmt(INPUTS['E_G4_bolt'].value/(2.0*INPUTS['E_spark_min'].value/INPUTS['m_gem'].value))} kg (r_min = 2).  "
      "Both sizes are decisions (W12).")
    a("")
    a("**F8. A1 (alpha_M) and A3 (eta_b) overlap.**  Both are described as how strongly a body drives the field "
      "(sheet 1.3 and P2: alpha_M enters through q_M and the radiation resistance, eta_b is 'field watts per fuel watt').  "
      "The sheet gives no relation, so the two windows cannot be solved independently (W13).")
    a("")
    a("**F9. A7 is partly pinned by a library note.**  R6 says the mixing is absent (0) or compulsory at about 1e-2 x g_M.  "
      "A free window on k_x is then an interval between two allowed worlds, not a continuum; the window below is "
      "what the cases tolerate, the note says only 0 or about 1e-2 occur.")
    a("")
    # per-dial bound tables
    a("## 3. Every bound, with its source")
    a("")
    for d, dd in DIALS.items():
        w = windows[d]["as written"]
        a(f"### {d}  {dd.symbol}")
        a("")
        a(f"Sheet row: {dd.sheet_row}.  Window as written: [{_fmt(w.lo)}, {_fmt(w.hi)}] {dd.unit}; "
          f"verdict {w.verdict}.")
        a("")
        rows = []
        for e in sorted(w.evaluated, key=lambda e: (e.bound.side, e.bound.id)):
            b = e.bound
            rows.append((b.id, b.side, b.ineq, _fmt(e.value) if e.value is not None else "OPEN",
                         e.status, b.case + (f"  [tag {b.tag}]" if b.tag else ""), b.source,
                         ", ".join(e.inputs) if e.inputs else "-"))
        a(_table(("Bound", "Side", "Inequality", f"Value ({dd.unit})", "Status", "Case or rule", "Source", "Inputs read"), rows))
        a("")
        for e in w.evaluated:
            if e.bound.sens is not None:
                h, rs = e.bound.sens()
                a(f"Sensitivity for {e.bound.id} (a table, not a bound):")
                a("")
                a(_table(h, rs))
                a("")
        if d == "A6":
            a("A6 window against g_M (reference g_M = 1 above), bolt flux in quanta and human-ring flux in quanta:")
            a("")
            a(_table(("g_M", "W_bolt (lower edge)", "W_human (upper edge)", "ratio"),
                     [(g, _fmt(lo), _fmt(hi), _fmt(r)) for g, lo, hi, r in a6["scan"]]))
            a("")
    # extra checks
    a("## 4. Checks on the sheet's own arithmetic")
    a("")
    a(_table(("Check", "Result", "Source"), [
        ("1 MJ warms a 70 kg body", f"{bn['dT_1MJ']:.2f} K (sheet says about 4 K)", "Q6; c = 3.5 kJ/kg/K (u)"),
        ("field delivered before the 1.2 MJ heat cap at eta = 0.6", f"{bn['field_at_eta_0.6']/1e6:.2f} MJ (design note says 1.8 MJ)",
         "docs/magic-design.md 2.5"),
        ("eta ceiling so a body alone is not a 0.9 GJ fireball", f"{bn['eta_max']:.5f}", "C26; A3.U1"),
        ("M5 cadence", f"{oth['cadence_s']:.3f} s", "sheet 5.1"),
        ("explicit wave limit on the grid", f"{oth['explicit_c_limit']:.3f} m/s (sheet: 1.155)", "N6"),
        ("index ceiling n < c / v_max (v_max = 1e4 m/s (u))", f"{oth['n_max']:.3g} (sheet: 3e4)", "N27, sheet 1.2"),
        ("flux quantum h/2e", f"{PHI0:.4e} Wb", "CODATA"),
    ]))
    a("")
    a("Not solved here: the column-consistency check e_1 rho (s' + s) <= B_c m_1 n_c for every material (sheet section 4).  "
      "It needs the matrec magic columns, which do not exist yet (slice M4).")
    a("")
    # open questions
    a("## 5. Open questions for the owner (bounds that cannot be written without a decision)")
    a("")
    seen = {}
    for b in BOUNDS:
        if b.open_q:
            seen.setdefault(b.open_q, []).append(b.id)
    extra = [
        ("W7: should writing from B_ext be allowed to give s_* above 1, and without limit near T_c (F1)?  Options: clamp "
         "s_* <= 1 for passive writing (over-charge only by active driving), floor B_c(T), or keep and accept that "
         "cooling lava cracks.", ["F1"]),
        ("W12: must a 100 kJ spark come from a gem of at most 0.1 kg, and how much ore may one deposit hold?  "
         "The gem and ore sizes are the sheet's ASSUMED numbers (F7).", ["A2e", "A2r"]),
        ("W13: how do alpha_M (A1) and eta_b (A3) divide the job of coupling a body to the field (F8)?", ["A1", "A3"]),
        ("W5d: A4 default-air x and A5 f_max both wait for the casting band (OQ5).", ["A4", "A5"]),
    ]
    for q, ids in list(seen.items()) + extra:
        a(f"- {q}  (bounds: {', '.join(ids)})")
    a("")
    # inputs
    a("## 6. Inputs and their sources")
    a("")
    a(_table(("Input", "Value", "Unit", "Status", "Source"),
             [(i.name, _fmt(i.value), i.unit, i.status, i.source) for i in INPUTS.values()]))
    a("")
    a("Constants: h, k_B, e, c exact (SI 2019); mu0 and alpha_EM CODATA 2018.  The geometry and material numbers marked U "
      "are the list a library card should replace first; the bounds that read them are marked U in section 3.")
    a("")
    a("## 7. Run")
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
        for name, ex in SCENARIOS.items():
            w = solve(d, ex)
            print(f"{d:5s} {name:12s} [{_fmt(w.lo)}, {_fmt(w.hi)}] ratio={_fmt(w.ratio)} mid={_fmt(w.geomid)} {w.verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
