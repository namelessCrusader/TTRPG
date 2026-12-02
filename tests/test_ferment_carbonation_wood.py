"""Wave 15 batch 3, S1 slice 3: FERMENTATION (one Monod row, the yeast an amount), CARBONATION
through plaster (pore-air Fick), and the WOODWATER HOOK (bound water between wood cells).

Each test names the mutation it must catch (tried by hand when the test was written)."""
import copy
import math

import numpy as np
import pytest

from src.voxel import fick_solids as FS
from src.voxel import rxn
from src.voxel import scenes_reactions as S
from src.voxel import species as SP
from src.voxel import woodwater as ww
from src.voxel.matterdata import DHF, M

RCO2 = M["CO2"] / M["Ca(OH)2"]            # CO2 bound per g of lime
from src.voxel.reactions import ChemClockMixin, LumpView
from src.voxel.species_seed import DISSOLVED, GRAIN

CAT = rxn.catalogue()


# ---------------------------------------------------------------- the ferment enthalpy (Hess)
def test_ferment_enthalpy_is_hess_on_the_aqueous_basis_and_matches_the_measured_heat():
    """Critic check 1. Glucose(s) -> 2 ethanol(l) + 2 CO2(g) is -68.9 kJ/mol (383 J/g) from
    NBS formation enthalpies; in water (a must) it is -100.3 kJ/mol (557 J/g), which is the
    measured -100 to -101 kJ/mol of a yeast culture. The row carries the aqueous value for the
    fermented share, and rxn.check (2 percent) is what decides it.
    MUTATION: use the solid and liquid basis (384 J/g): the row heat is 31 percent low and fails."""
    solid = -(2 * DHF["ethanol"] + 2 * DHF["CO2"] - DHF["glucose"])
    assert solid == pytest.approx(68.92, abs=0.05)
    pure = rxn.ferment_pure_row()
    kjmol = pure.dH * M["glucose_aq"] / 1000.0
    assert kjmol == pytest.approx(100.3, abs=0.1)
    assert abs(kjmol - 101.0) / 101.0 < 0.02                      # measured, yeast culture
    row = CAT["ferment"]
    mass, err = rxn.check(row)
    assert mass < 1e-12 and err is not None and err < 0.02
    y = rxn.FERMENT_Y_XS
    assert row.dH == pytest.approx((1.0 - y) * pure.dH, rel=1e-9)
    assert row.dH > 0.9 * pure.dH * (1 - y)                       # not the 384 of the old row


def test_ferment_yield_is_gay_lussac_and_the_biomass_is_in_the_row():
    row = CAT["ferment"]
    prod = dict(row.products)
    assert prod["yeast"] == pytest.approx(0.10)
    # of the fermented share: 0.5114 g ethanol and 0.4886 g CO2 per g glucose (Gay-Lussac)
    assert prod["ethanol_aq"] / (1 - 0.10) == pytest.approx(0.5114, abs=2e-4)
    assert prod["CO2"] / (1 - 0.10) == pytest.approx(0.4886, abs=2e-4)


# ---------------------------------------------------------------- the ferment on the lattice
def _hold_T(w, c, T=30.0):
    S.set_temp(w, c, T)
    if w.cb.pend_E is not None:
        w.cb.pend_E[...] = 0.0


def _gas_g(w, name):
    return w.chem_gas_g(name)


def _total_g(w):
    return (w.rx_mass_g() + w.rx_pending_g() + w.mixes.ledger_total("quant")
            + w.mixes.ledger_total("f32") + _gas_g(w, "CO2"))


def test_ferment_closes_mass_and_energy_on_the_lattice():
    """Every gram: lumps + pending + ledgers + the CO2 in the air (store + pending + gone) is
    constant; (E + pending E) minus the chemical heat is constant.
    MUTATION: forget the CO2 product, or the heat: fails."""
    w, c = S.ferment_jar(100.0, 2.0)
    g0 = _total_g(w)
    e0 = float(w.E.astype(np.float64).sum())
    for _ in range(30):
        w.chem_run(1800.0, dt=300.0)
    assert w.rx.extents["ferment"] > 8.0
    assert _total_g(w) == pytest.approx(g0, rel=1e-6)
    pe = 0.0 if w.cb.pend_E is None else float(w.cb.pend_E.sum())
    assert float(w.E.astype(np.float64).sum()) + pe - w.cb.chem_J == pytest.approx(e0, rel=1e-4, abs=1.0)
    assert w.cb.chem_J == pytest.approx(w.rx.extents["ferment"] * CAT["ferment"].dH, rel=1e-9)


def _ode(S0, X0, hours, T=30.0, dt=1.0):
    """The same Pirt law, integrated on its own (RK4, 1 s): the independent check of the runner."""
    qs = rxn.FERMENT_QS_MAX
    Ks, Pm, y = rxn.FERMENT_KS, rxn.FERMENT_ETHANOL_MAX, rxn.FERMENT_Y_XS
    Mw = 1000.0                                        # g of water
    Sg, X, P = S0, X0, 0.0
    out = []
    pe = 1.0 - y

    def rate(Sg, X, P):
        c = 1000.0 * Sg / Mw
        e = 1000.0 * P / Mw
        return qs * X * (c / (Ks + c)) * max(1.0 - e / Pm, 0.0)

    t = 0.0
    for h in hours:
        while t < h * 3600.0:
            k1 = rate(Sg, X, P)
            k2 = rate(Sg - 0.5 * dt * k1, X + 0.5 * dt * y * k1, P + 0.5 * dt * k1 * pe * 0.5114)
            k3 = rate(Sg - 0.5 * dt * k2, X + 0.5 * dt * y * k2, P + 0.5 * dt * k2 * pe * 0.5114)
            k4 = rate(Sg - dt * k3, X + dt * y * k3, P + dt * k3 * pe * 0.5114)
            r = (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
            Sg -= dt * r
            X += dt * y * r
            P += dt * r * pe * 0.5114
            t += dt
        out.append((Sg, X, P))
    return out


def test_ferment_follows_its_own_monod_ode_twin():
    """The live runner (20 s box steps, pending store, mix quantiser) against an independent
    integration of the same law, at constant 30 C, glucose 20 g/kg and yeast 0.05 g/kg: glucose
    and yeast agree within 3 percent at 6, 9, 12 hours (the autocatalytic rise). The runner's step is
    explicit, so its error scales with the step: measured 2.4 percent at 60 s, 1.0 at 15 s, tending to 0.
    MUTATION: use dt*k with no min against the sugar, or drop the Monod term: the curve moves."""
    w, c = S.ferment_jar(20.0, 0.05, must_ml=100.0)
    water = w.rx_mass_g(by_species=True)[SP.BY_NAME["water"]]
    s0 = w.rx_mass_g(by_species=True)[SP.BY_NAME["glucose"]]
    x0 = w.rx_mass_g(by_species=True)[SP.BY_NAME["yeast"]]
    ref = _ode(s0 * 1000.0 / water, x0 * 1000.0 / water, (6, 9, 12))
    t = 0.0
    for (h, (S_ref, X_ref, _P)) in zip((6, 9, 12), ref):
        while t < h * 3600.0 - 1e-6:
            _hold_T(w, c)
            w.chem_run(20.0, dt=20.0)             # the live box steps are seconds (the bite clock)
            t += 20.0
        tot = w.rx_mass_g(by_species=True)
        sg = (tot[SP.BY_NAME["glucose"]] + w.rx_pending_g("glucose")) * 1000.0 / water
        xg = (tot[SP.BY_NAME["yeast"]] + w.rx_pending_g("yeast")) * 1000.0 / water
        assert sg == pytest.approx(S_ref, rel=3e-2, abs=2e-3), (h, sg, S_ref)
        assert xg == pytest.approx(X_ref, rel=3e-2), (h, xg, X_ref)


def test_the_yeast_amount_is_the_only_life_no_flag():
    """No yeast, no ferment (not a flag: the driver reads the amount). More yeast, sooner.
    A hot must (above the gate) stops. MUTATION: a driver that ignores the yeast amount:
    the yeast-free jar ferments."""
    w0, c0 = S.ferment_jar(50.0, 0.0)
    for _ in range(12):
        w0.chem_run(3600.0, dt=300.0)
    assert w0.rx.extents.get("ferment", 0.0) == 0.0
    done = []
    for yk in (0.1, 0.4):
        w, c = S.ferment_jar(50.0, yk)
        for _ in range(8):
            _hold_T(w, c)
            w.chem_run(3600.0, dt=300.0)
        done.append(w.rx.extents["ferment"])
    assert done[1] > 1.5 * done[0]
    hot, ch = S.ferment_jar(50.0, 1.0, T=60.0)
    hot.chem_run(3600.0, dt=300.0)
    assert hot.rx.extents.get("ferment", 0.0) == 0.0


def test_ethanol_stops_the_ferment_and_leaves_sugar_in_a_strong_must():
    """A 300 g/kg must would make 138 g/kg ethanol: the inhibition stops it near the 110 g/kg
    of the row (about 14 percent v/v), sugar left. MUTATION: remove the Inhibition driver:
    all the sugar goes."""
    w, c = S.ferment_jar(300.0, 5.0, must_ml=100.0)
    for _ in range(160):
        _hold_T(w, c)
        w.chem_run(3600.0, dt=300.0)
    tot = w.rx_mass_g(by_species=True)
    water = tot[SP.BY_NAME["water"]]
    eth = (tot[SP.BY_NAME["ethanol"]] + w.rx_pending_g("ethanol")) * 1000.0 / water
    sug = (tot[SP.BY_NAME["glucose"]] + w.rx_pending_g("glucose")) * 1000.0 / water
    assert 95.0 < eth < 112.0 and sug > 20.0


# ---------------------------------------------------------------- the one kernel
def test_the_kernel_conserves_and_keeps_the_maximum_principle():
    """T-B1 and T-B5 on the shared kernel: random graph, random conductances, random start.
    MUTATION: a one-sided flux (only the ia side changes): the sum leaks."""
    rng = np.random.default_rng(3)
    n = 40
    ia = rng.integers(0, n, 120)
    ib = (ia + rng.integers(1, n, 120)) % n
    G = rng.uniform(0.0, 3.0, (120, 2))
    cap = rng.uniform(0.5, 4.0, n)
    m = rng.uniform(0.0, 5.0, (n, 2))
    c0 = m / cap[:, None]
    out, _b, nsub, short, _dt = FS.diffuse(m, cap, ia, ib, G, 20.0)
    assert out.sum(axis=0) == pytest.approx(m.sum(axis=0), rel=1e-12)
    c1 = out / cap[:, None]
    assert (c1.min(axis=0) >= c0.min(axis=0) - 1e-12).all() and (c1.max(axis=0) <= c0.max(axis=0) + 1e-12).all()


# ---------------------------------------------------------------- carbonation through plaster
def _dry(w, cells):
    """The water the reaction made leaves (open air, a warm room): booked by the caller."""
    g = 0.0
    for c in cells:
        if w.fvol[c] > 0:
            g += float(w.fvol[c]) * 1.0
            w.fvol[c] = 0
            w.fl[c] = 0
            w.fcomp[c] = 0
    return g


def test_carbonation_front_follows_the_stefan_law_and_the_co2_is_booked():
    """Plaster (slaked lime, porosity 0.80) with CO2 diffusing in through its pore air from an
    open face at 1 atm CO2: the carbonated depth is x = sqrt(2 D C t / a), D = D_air x
    Millington-Quirk, a the CO2 the lime binds per volume (Stefan; the slowforms front). The
    lattice depth plus half a cell (the pore centre sits half a cell in from the face) is the Stefan
    depth within 5 percent at 800 and 1600 s (10 and 15 mm, 5 and 7 cells). CO2 closes: bath supply = pore air + CO2 in the CaCO3.
    MUTATION: swap the face distance (dx for 2 dx): the depth moves by 40 percent."""
    w, cells, air = S.plaster_block(n=24, voxel_cm=0.2, co2_g_m3=1800.0)
    D = 1.6e-5 * 0.8 ** (10 / 3) / 0.8 ** 2
    C, a = 1.8, 450.0 * RCO2
    ca = float(w.smass[cells[0]])
    ratio = {}
    dried = 0.0
    for k in range(1, 1601):
        w._chem_box(1.0)
        w.E[...] = 0.0
        if w.cb.pend_E is not None:
            w.cb.pend_E[...] = 0.0
        dried += _dry(w, cells)
        if k in (400, 800, 1600):
            depth = w.rx.extents["carbonate_pore"] / ca * 0.002
            ratio[k] = depth / math.sqrt(2 * D * C * k / a)
            if k > 400:                                           # the pore centre is half a cell in
                assert (depth + 0.001) / math.sqrt(2 * D * C * k / a) == pytest.approx(1.0, abs=0.05)
    assert ratio[400] < ratio[800] < ratio[1600] < 1.0           # the half-cell lag fades
    ext = w.rx.extents["carbonate_pore"]
    co2_used = ext * RCO2
    pore = float(sum(w.cb.pore["CO2"][c] for c in cells))
    assert w.fk.gas_bath_g["CO2"] == pytest.approx(pore + co2_used, rel=1e-9)
    assert dried == pytest.approx(ext * M["H2O"] / M["Ca(OH)2"], rel=2e-3)   # the water it made, by the books


def test_carbonation_needs_the_water_film_window_and_a_dry_surface_door():
    """Too dry (aw 0.3): the film gate is shut, nothing carbonates, the CO2 only fills the pores."""
    w, cells, air = S.plaster_block(n=8, voxel_cm=0.2, rh=0.3, co2_g_m3=1800.0)
    for _ in range(300):
        w._chem_box(1.0)
    assert w.rx.extents.get("carbonate_pore", 0.0) == 0.0
    assert float(w.cb.pore["CO2"][cells[0]]) > 0.0


def test_the_open_air_store_is_debited_through_the_pending_store_when_not_held():
    """Without a draft the open gas cell pays what the pores take, through gpend (counted in
    the mass check): store + gpend + pore + CO2 in the CaCO3 is constant.
    MUTATION: do not book the sub-ulp remainder: the sum drifts."""
    w, cells, air = S.plaster_block(n=6, voxel_cm=0.2, co2_g_m3=1800.0, hold=False)
    st = w.chem_store()
    base = _gas_g(w, "CO2")
    for _ in range(200):
        w._chem_box(1.0)
        w.E[...] = 0.0
        if w.cb.pend_E is not None:
            w.cb.pend_E[...] = 0.0
        _dry(w, cells)
    ext = w.rx.extents["carbonate_pore"]
    assert ext > 0.0
    assert _gas_g(w, "CO2") + ext * RCO2 == pytest.approx(base, rel=1e-6)
    assert float(st.excess("CO2")[air]) < 1.0e-5                         # the small air cell was drawn down


# ---------------------------------------------------------------- the woodwater hook
def _wood_total(w):
    return w.bound_water_g()


def test_wood_hook_conserves_water_and_the_heat_of_sorption():
    """Bound water moves cell to cell: the grams (counting the pending store) and the enthalpy
    (E + bound_enthalpy_J) are constant. MUTATION: skip the heat move: the energy drifts by W(u)."""
    w, cells = S.wood_plank(n=6, moisture=0.05, grain="x")
    w.wood_bound[cells[0]] = np.float32(0.30 * float(w.smass[cells[0]]))
    w0 = _wood_total(w)
    e0 = float(w.total_energy()) + w.bound_enthalpy_J()
    for _ in range(30):
        w.chem_run(86400.0, dt=3600.0)
    assert _wood_total(w) == pytest.approx(w0, rel=1e-12)
    assert float(w.total_energy()) + w.bound_enthalpy_J() == pytest.approx(e0, abs=0.05)
    m = w.moisture()
    assert m[cells[0]] < 0.30 and m[cells[3]] > 0.0505                     # it spread inward
    assert all(m[cells[i]] >= m[cells[i + 1]] - 1e-9 for i in range(5))   # monotone: the maximum principle


def test_wood_hook_goes_faster_along_the_grain():
    """T-B4. The same plank, grain along the plank (x) or across it (z): after the same days the
    water has gone further along the grain, by about the root of GRAIN_RATIO.
    MUTATION: read the wrong grain axis: the two planks are equal."""
    reach = {}
    for grain in ("x", "z"):
        w, cells = S.wood_plank(n=6, moisture=0.05, grain=grain)
        w.wood_bound[cells[0]] = np.float32(0.30 * float(w.smass[cells[0]]))
        for _ in range(20):
            w.chem_run(86400.0, dt=3600.0)
        reach[grain] = float(w.moisture()[cells[2]])
    assert reach["x"] > 2.0 * (reach["z"] - 0.05) + 0.05
    assert reach["z"] > 0.05


def test_wood_hook_pending_store_is_in_the_mass_check_and_in_a_snapshot():
    """A flux below 16 float32 ulp is held in cb.wpend: counted in bound_water_g, and a deep copy
    taken mid-run ends the same as the original. MUTATION: leave wpend out of bound_water_g."""
    w, cells = S.wood_plank(n=4, moisture=0.05, grain="x")
    c = cells[0]
    w.wood_bound[c] = np.float32(float(w.wood_bound[c]) + 3e-3)       # a small step: 0.003 g
    w0 = _wood_total(w)
    w.chem_run(600.0, dt=60.0)
    assert float(np.abs(w.cb.wpend).sum()) > 0.0                         # something is pending
    assert _wood_total(w) == pytest.approx(w0, rel=1e-12)
    w2 = copy.deepcopy(w)
    for q in (w, w2):
        for _ in range(5):
            q.chem_run(600.0, dt=60.0)
    assert np.array_equal(w.wood_bound, w2.wood_bound) and np.array_equal(w.cb.wpend, w2.cb.wpend)


def test_gate_off_the_wood_is_the_old_wood():
    """No set_fick: the wood law runs as before and nothing is added to the world."""
    w, cells = S.wood_plank(n=4)
    w.fick_off()
    b0 = w.wood_bound.copy()
    w.chem_run(86400.0, dt=3600.0)
    assert np.array_equal(w.wood_bound, b0)


# ---------------------------------------------------------------- the one step order
def test_one_box_step_runs_fick_then_rows_then_fick_with_the_fields_in_one_order():
    """The critic's problem 4: ONE clock, ONE order: half Fick (pore water, pore gas, wood), the
    rows, half Fick again. MUTATION: run the rows first (reaction before transport)."""
    log = []

    class W(S.make_world(4, 4, 4).__class__):
        pass

    w, c = S.ferment_jar(10.0, 0.1)
    w.set_fick(species=("tannin",), gases=("CO2",), wood=True)
    orig_w, orig_g, orig_wd, orig_r = (w._pore_water_pass, w._pore_gas_pass, getattr(w, "_wood_face_pass"), w._rx_pass)
    w._pore_water_pass = lambda dt: (log.append(("water", dt)), orig_w(dt))[1]
    w._pore_gas_pass = lambda dt: (log.append(("gas", dt)), orig_g(dt))[1]
    w._wood_face_pass = lambda dt: (log.append(("wood", dt)), orig_wd(dt))[1]
    w._rx_pass = lambda dt: (log.append(("rows", dt)), orig_r(dt))[1]
    w._chem_box(10.0)
    assert [k for k, _ in log] == ["water", "gas", "wood", "rows", "water", "gas", "wood"]
    assert all(dt == 5.0 for k, dt in log if k != "rows") and dict(log)["rows"] == 10.0
