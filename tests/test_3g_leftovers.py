"""Wave 15 batch 3, lane 3g: the BODY LEFTOVERS of batch 2.

  1. the blade direction reaches the wound (bodies._blade_dir -> physiology._entry_cell)
  2. heat pain drives the vasovagal reflex (injury.burn_pain); the fall mode reads the
     re-orientation share and the shed floor (injury.chosen_mode, landing_effects)
  3. first aid as chosen acts (aidlaw.py, the menu rows, the mind link, the verbs file)
  4. the hold sites read the rested hand when the grip law is on (skeleton._hold_N)
  5. the hold's metabolic work is booked (grip.book_static); the safety margin SM is held
  6. the life law's temperature read (physiology._TView) is the same bits as T()

Each test names the mutation it catches.
"""
import math

import numpy as np
import pytest

from src.voxel import aidlaw as AID, digestion as DG, energetics as EN, fatigue as FT
from src.voxel import firstaid as FA, grip as G, impact as IM, injury as IJ, scenes
from src.voxel import vasculature as VA
from src.voxel.materials import AMBIENT, BODY, ROPE, STONE, TICK_S
from src.voxel.scenes import _Wants
from src.voxel.sim import World
from src.voxel import bricks as _BR

AXE = 2e-4


def _two(wound_bone="left thigh", cut=True, dir_from="medial"):
    """A world with a victim (pid 0, bleeding from a deep cut on the thigh) and a medic (pid 1)
    three cells away."""
    w = World(30, 20, 40, voxel_cm=5)
    w.fill(0, 30, 0, 20, 0, 1, STONE)
    scenes._person(w, 12, 10)
    w.step()
    scenes._person(w, 15, 10)
    w.step()
    a, b = w.persons
    a["name"], b["name"] = "victim", "medic"
    c = w._bone_parts(a, [wound_bone])[0]
    cell = tuple(int(v) for v in c[len(c) // 2])
    fr = w._bone_frame(a, wound_bone)
    d = {"medial": -fr["e2"], "front": -fr["f"], "back": fr["f"]}[dir_from]
    wd = w._blow(a, cell, 5000.0, AXE, dir=d)
    return w, a, b, wd


# ============================================================================
# 1. THE BLADE DIRECTION
# ============================================================================
def _thigh_cut(direction):
    w, a, b, wd = _two(dir_from=direction)
    return wd


def test_a_cut_enters_by_the_face_the_blade_came_from():
    """A thigh one or two cells wide has no side of its own, so the blade's own path decides
    which face it enters by. From the medial side it reaches the femoral artery, vein and
    saphenous; from behind it reaches none. MUTATION: `dir=None` in bodies._spend gives az 0
    for both (the batch 2 bug: the duel axe crossed no vessel)."""
    med, back = _thigh_cut("medial"), _thigh_cut("back")
    assert med["az"] == pytest.approx(90.0) and back["az"] == pytest.approx(180.0)
    assert {c["vessel"] for c in med["cuts"]} >= {"femoral artery", "femoral vein"}
    assert not back.get("cuts")


def test_no_direction_is_the_old_cell_and_a_blade_along_the_limb_keeps_the_cell():
    w, a, b, wd0 = _two()
    c = w._bone_parts(a, ["left thigh"])[0]
    cell = tuple(int(v) for v in c[len(c) // 2])
    fr = w._bone_frame(a, "left thigh")
    assert w._entry_cell(a, "left thigh", cell, None, 0.05) == cell
    assert w._entry_cell(a, "left thigh", cell, fr["axis"], 0.05) == cell      # along the limb: no entry face
    got = w._entry_cell(a, "left thigh", cell, -fr["e2"], 0.05)
    assert got != cell
    # the entry point is the half thickness (0.5 cell at 5 cm) back along the blade's line
    assert np.linalg.norm(np.array(got) - np.array(cell)) == pytest.approx(0.5, abs=1e-6)


def test_a_struck_cell_off_the_axis_keeps_its_own_side():
    """MUTATION: moving every cell by the direction (not only the on-axis ones) moves this."""
    w, a, b, _ = _two()
    fr = w._bone_frame(a, "left thigh")
    cell = tuple(float(x) for x in fr["o"] + 1.0 * fr["e2"])      # a full cell off the axis
    assert w._entry_cell(a, "left thigh", cell, fr["f"], 0.05) == cell


class _Swing(dict):
    pass


def test_the_blade_direction_of_a_swing_is_the_tangent_and_of_a_flier_its_velocity():
    w = World(30, 20, 40, voxel_cm=5)
    sw = {"Nm": 1, "axis": 0, "pivot": 5.0, "zb": 10.0, "s": 1, "omega": 0.1}
    up = (5, 4, 15)                                              # straight above the pivot
    d = w._blade_dir(sw, up)
    assert d == pytest.approx([1.0, 0.0, 0.0])                   # swinging toward +x
    assert w._blade_dir(dict(sw, omega=-0.1), up) == pytest.approx([-1.0, 0.0, 0.0])
    assert w._blade_dir(dict(sw, s=-1), up) == pytest.approx([-1.0, 0.0, 0.0])
    ahead = (10, 4, 10)                                           # level with the pivot, ahead of it
    assert w._blade_dir(sw, ahead) == pytest.approx([0.0, 0.0, -1.0])    # going down
    fl = {"fly": True, "vel": np.array([0.0, 3.0, 4.0])}
    assert w._blade_dir(fl, (1, 1, 1)) == pytest.approx([0.0, 0.6, 0.8])
    assert w._blade_dir({"fly": False}, (1, 1, 1)) is None
    assert w._blade_dir({"fly": True, "vel": np.zeros(3)}, (1, 1, 1)) is None


# ============================================================================
# 2. HEAT PAIN AND THE FALL
# ============================================================================
def _vagal_person(**kw):
    p = {"pid": 1, "name": "x", "hurt": 0.0, "burn": 0.0, "awake": True, "vagal_dial": 0.6}
    p.update(kw)
    return p


def _run_vagal(p, ticks=400, face=0.0025):
    for t in range(2, 2 + ticks):
        IJ.vagal_step(p, True, t, face)
    return p.get("vagal", 0.0)


def test_heat_pain_on_a_tenth_of_the_skin_is_the_median_threshold():
    n = 200
    p = _vagal_person(pain_heat_m2=0.10 * n * 0.0025, body={"skin_n": n})
    assert IJ.burn_pain(p, 0.0025) == pytest.approx(IJ.VAGAL_MEDIAN)
    assert IJ.burn_pain(_vagal_person(), 0.0025) is None            # no faces: the old drive


def test_a_burn_in_pain_faints_the_person_through_the_vagal_outflow():
    """MUTATION: not reading pain_heat_m2 leaves vagal at 0 (the switch row skinworld.vagal_pain_unwired)."""
    n = 200
    big = _vagal_person(pain_heat_m2=0.30 * n * 0.0025, body={"skin_n": n})
    small = _vagal_person(pain_heat_m2=0.02 * n * 0.0025, body={"skin_n": n})
    none = _vagal_person(pain_heat_m2=0.0, body={"skin_n": n})
    assert _run_vagal(big) > 0.9
    assert _run_vagal(small) == 0.0
    assert _run_vagal(none) == 0.0


def test_the_pain_stops_when_the_faces_cool_and_the_shock_view_is_not_pain():
    n = 200
    p = _vagal_person(pain_heat_m2=0.30 * n * 0.0025, body={"skin_n": n})
    _run_vagal(p, 200)
    assert p["vagal"] > 0.5
    p["pain_heat_m2"] = 0.0
    _run_vagal(p, 1200)
    assert p["vagal"] < 0.05
    # p["burn"] growing (the written view of the SHOCK of the faces) is not a new pain
    q = _vagal_person(pain_heat_m2=0.0, body={"skin_n": n})
    for t in range(2, 300):
        q["burn"] = min(0.002 * t, 0.9)
        IJ.vagal_step(q, True, t, 0.0025)
    assert q.get("pain_acute", 0.0) == 0.0 and q.get("vagal", 0.0) == 0.0


def test_a_body_with_no_faces_keeps_the_old_burn_increment_drive():
    q = _vagal_person(vagal_dial=0.2)
    for t in range(2, 300):
        q["burn"] = min(0.002 * t, 0.9)
        IJ.vagal_step(q, True, t, 0.0025)
    assert q["vagal"] > 0.5


def test_reorient_share_is_the_odds_of_turning_and_each_person_has_a_draw():
    """MUTATION: a mode choice that ignores the share leaves 'side' at 1.0 s of air."""
    p = {"pid": 3, "name": "faller", "awake": True}
    assert IJ.chosen_mode(p, "side", 0.2, True, 5) == "side"            # no time to turn
    assert all(IJ.chosen_mode(p, "side", 1.0, True, t) == "feet" for t in range(50))
    got = [IJ.chosen_mode(p, "side", 0.68, True, t) for t in range(3000)]
    share = got.count("feet") / len(got)
    assert share == pytest.approx(IM.reorient_share(0.68), abs=0.04)
    assert IJ.chosen_mode(p, "side", 0.68, True, 7) == IJ.chosen_mode(p, "side", 0.68, True, 7)


def test_only_a_lying_awake_unforeseen_faller_turns():
    p = {"pid": 3, "name": "faller"}
    for mode in ("feet", "head", "arms", "shoulder"):
        assert IJ.chosen_mode(p, mode, 1.5, True, 1) == mode
    assert IJ.chosen_mode(p, "side", 1.5, False, 1) == "side"            # unconscious
    assert IJ.chosen_mode(p, "back", 1.5, True, 1, foreseen=True) == "back"   # a chosen jump
    assert IJ.chosen_mode(p, "back", 1.5, True, 1) == "feet"


def _lying():
    return np.array([[float(i), 0.0, 0.0] for i in range(10)])


def _faller(**kw):
    p = {"pid": 1, "name": "f", "awake": True, "alive": True}
    p.update(kw)
    return p


def test_a_lying_body_from_a_height_lands_feet_first_and_a_low_fall_stays_on_its_side():
    sheet_m = IJ.sheet_of(_faller())["mass_kg"]
    hi = IJ.landing_effects(_faller(), sheet_m * 9.81 * 6.0, _lying(), None, 1, 0)
    lo = IJ.landing_effects(_faller(), sheet_m * 9.81 * 0.6, _lying(), None, 1, 0)
    assert hi["mode"] == "feet"
    assert lo["mode"] == "side"


def test_the_shed_floor_bounds_what_a_table_takes_and_the_real_tables_sit_under_it(monkeypatch):
    """An aware body's tables take 12 to 30 percent, under 1 - shed_floor = 38 percent, so the
    floor never binds on them (a limp body has no hands to shed with: not asked of it).
    MUTATION: a table that takes 90 percent is cut back to the floor."""
    cap = 1.0 - IM.shed_floor()
    for name, spec in IM.MODES.items():
        if spec["f_E"] is not None:
            assert spec["f_E"][0] <= cap, name
    sheet_m = IJ.sheet_of(_faller())["mass_kg"]
    J = sheet_m * 9.81 * 0.6
    base = IJ.landing_effects(_faller(), J, _lying(), None, 1, 0)
    assert base["res"]["E_contact_J"] <= cap * J + 1e-9
    monkeypatch.setitem(IM.MODES, "side", dict(IM.MODES["side"], f_E=(0.9, 0.9)))
    cut = IJ.landing_effects(_faller(), J, _lying(), None, 1, 0)
    assert cut["res"]["E_contact_J"] == pytest.approx(cap * J)
    limp = IJ.landing_effects(_faller(awake=False), J, _lying(), None, 1, 0)
    assert limp["res"]["E_contact_J"] == pytest.approx(0.9 * J)          # nothing sheds it for the limp


# ============================================================================
# 3. FIRST AID AS CHOSEN ACTS
# ============================================================================
def _rows(w, p, limb="hands"):
    return w._menu(p, w._person_cells_of(p), None, limb, {}, cap=10 ** 6)


def _give_rope(w, b):
    w.fill(15, 16, 12, 13, 5, 6, ROPE)
    b["held"] = {"cell": (15, 12, 5), "mat": int(ROPE), "label": "rope", "arm": None, "eid": 0}


def test_the_rows_are_offered_in_reach_of_a_bleeding_person_and_not_with_the_gate_off():
    w, a, b, wd = _two()
    w.aid_menu = False                       # (ON for every world since batch 3c: set the gate off here)
    assert not any(r["tag"] in ("press", "bind", "tourniquet") for r in _rows(w, b))   # gate off
    w.aid_menu = True
    got = {r["tag"] for r in _rows(w, b)}
    assert "press" in got and "bind" not in got and "tourniquet" not in got            # no strap
    assert any(r["tag"] == "press" for r in _rows(w, a))                               # itself too
    _give_rope(w, b)
    tags = {r["tag"] for r in _rows(w, b)}
    assert {"bind", "tourniquet"} <= tags and "press" not in tags                      # a hand busy with the strap
    for r in _rows(w, b):
        if r["tag"] in ("press", "bind", "tourniquet"):
            assert r["verb"] == r["tag"]


def test_no_row_out_of_reach_or_for_a_person_who_does_not_bleed():
    w, a, b, wd = _two()
    w.aid_menu = True
    far = scenes._person(w, 26, 16)
    w.step()
    c = w.persons[-1]
    assert not any(r["tag"] == "press" for r in _rows(w, c))                           # out of reach
    wd["open"] = False
    for x in wd["cuts"]:
        x["sealed"] = True
    assert not any(r["tag"] == "press" for r in _rows(w, b))


def test_a_pressed_wound_stops_the_artery_and_the_medic_pays_for_it():
    """The press is the firstaid law's own (a thigh artery, 150 N on a finger pad: tests/
    test_bleed_wired T3). MUTATION: the act that writes no record bleeds as the control does."""
    def run(press):
        w, a, b, wd = _two(dir_from="medial")
        w.aid_menu = True
        w._spill_from = lambda p_, bone, fluid, ml: ml
        if press:
            row = next(r for r in AID.rows(w, b, w._person_cells_of(b)) if r["tag"] == "press")
            assert AID.do(w, b, row) == "pressed"
        t = 0.0
        while t < 20.0:
            w.tick += 1
            w._law_bleed()
            t += TICK_S
        return 1.0 - a["blood_ml"] / a["blood0_ml"]
    assert run(True) < 0.5 * run(False)


def test_the_press_is_a_hold_that_tires_and_lets_go_and_the_hand_has_to_be_there():
    w, a, b, wd = _two()
    w.aid_menu = True
    row = next(r for r in AID.rows(w, b, w._person_cells_of(b)) if r["tag"] == "press")
    AID.do(w, b, row)
    pr = wd["press"]
    assert pr["by"] == 1 and pr["F_eff"] == pytest.approx(AID.PRESS_F_FRAC * pr["mvc_N"])
    # the presser takes something in the hand: the press is lifted
    b["held"] = {"cell": (1, 1, 1), "mat": int(STONE), "label": "x", "arm": None, "eid": 0}
    AID.press_check(w, a, wd)
    assert "press" not in wd and "pressed" not in wd
    b["held"] = None


def test_a_press_is_let_go_when_the_presser_is_out_of_reach_at_the_next_look():
    """MUTATION: no reach check keeps the hand on a wound ten metres away."""
    w, a, b, wd = _two()
    scenes._person(w, 26, 16)
    w.step()
    far = w.persons[-1]
    rec = FA.press(wd, 100.0, 4e-4, 400.0)
    rec["by"] = far["pid"]
    w.tick += (-(w.tick + far["pid"])) % AID.PRESS_CHECK_TICKS           # a tick on which it looks
    AID.press_check(w, a, wd)
    assert "press" not in wd and "pressed" not in wd
    rec = FA.press(wd, 100.0, 4e-4, 400.0)
    rec["by"] = b["pid"]                                                  # the medic beside it keeps it
    w.tick += (-(w.tick + b["pid"])) % AID.PRESS_CHECK_TICKS
    AID.press_check(w, a, wd)
    assert "press" in wd


def test_a_press_is_let_go_when_the_presser_is_down_or_dead():
    w, a, b, wd = _two()
    w.aid_menu = True
    row = next(r for r in AID.rows(w, b, w._person_cells_of(b)) if r["tag"] == "press")
    AID.do(w, b, row)
    b["awake"] = False
    AID.press_check(w, a, wd)
    assert "press" not in wd


def test_a_tourniquet_above_the_wound_closes_the_artery_with_the_tension_that_just_does_it():
    """T chosen = the least that closes the artery (aop_pa) with a margin, or all the hand and
    windlass give. MUTATION: no margin gives a cuff under AOP and the cut still bleeds."""
    w, a, b, wd = _two()
    w.aid_menu = True
    _give_rope(w, b)
    row = next(r for r in AID.rows(w, b, w._person_cells_of(b)) if r["tag"] == "tourniquet")
    assert AID.do(w, b, row) == "tourniqueted"
    assert b["held"] is None                                   # the strap is on the limb
    tq = a["tourniquets"][0]
    circ = 2.0 * math.pi * tq["r_m"]
    aop = VA.aop_pa(FA.SBP_PA, circ, tq["width_m"])
    assert tq["pressure_Pa"] == pytest.approx(AID.TQ_MARGIN * aop, rel=1e-6)
    assert tq["pos"] < wd["along"]                             # above the wound, never on it
    art = next(c for c in wd["cuts"] if c["vessel"] == "femoral artery")
    assert FA.cut_pext(art, wd, a["tourniquets"]) >= aop


def test_a_weak_hand_cannot_close_the_artery_and_the_law_says_so():
    w, a, b, wd = _two()
    w.aid_menu = True
    _give_rope(w, b)
    b["strength_N"] = 5.0                                      # 4 x 5 N of windlass: nowhere near
    row = next(r for r in AID.rows(w, b, w._person_cells_of(b)) if r["tag"] == "tourniquet")
    AID.do(w, b, row)
    tq = a["tourniquets"][0]
    art = next(c for c in wd["cuts"] if c["vessel"] == "femoral artery")
    assert FA.cut_pext(art, wd, a["tourniquets"]) == 0.0       # under AOP: the artery stays open


def test_a_bind_is_a_snug_hoop_pressure_and_a_rope_is_the_only_strap():
    w, a, b, wd = _two()
    w.aid_menu = True
    _give_rope(w, b)
    row = next(r for r in AID.rows(w, b, w._person_cells_of(b)) if r["tag"] == "bind")
    assert AID.do(w, b, row) == "bound"
    bd = wd["bind"]
    assert bd["T_N"] == pytest.approx(AID.BIND_PULL_FRAC * G.hand_rested_N(b, G.dominant_arm(b)))
    assert bd["T_max_N"] == pytest.approx(9.4e7 * AID.CORD_A_M2, rel=0.01)
    b["held"] = {"cell": (1, 1, 1), "mat": int(STONE), "label": "x", "arm": None, "eid": 0}
    assert AID.strap_of(w, b) is None                          # a stone is not a strap


def test_a_bleeding_belly_or_head_has_no_limb_to_bind():
    w, a, b, wd = _two()
    w.aid_menu = True
    _give_rope(w, b)
    wd["bone"] = "torso"
    assert not any(r["tag"] in ("bind", "tourniquet") for r in AID.rows(w, b, w._person_cells_of(b)))


def test_the_job_of_a_first_aid_verb_runs_through_the_mind_link():
    from src.voxel import mindlink
    w, a, b, wd = _two()
    w.aid_menu = True
    pol = mindlink.link(w)
    be = pol.backend
    opts = be.bind("1")
    verbs = {o.verb for o in opts}
    assert "press_wound" in verbs
    o = next(o for o in opts if o.verb == "press_wound")
    assert o.role("target").name == "victim"
    prior, _avg, _h = be.rule_scores("1", opts)
    assert prior[opts.index(o)] == mindlink.AID_SCORE["press_wound"]
    # a person with no wound in reach has no such option
    assert not any(x.verb in ("press_wound", "bind_wound", "tourniquet_limb")
                   and x.role("target").name != "yourself" for x in be.bind("0"))
    # and a sealed wound is no reason
    for x in wd["cuts"]:
        x["sealed"] = True
    wd["open"] = False
    assert not any(x.verb == "press_wound" for x in be.bind("1"))


def test_the_self_state_names_a_pressed_bound_or_tourniqueted_wound():
    from src.voxel import mindlink
    w, a, b, wd = _two()
    w.aid_menu = True
    pol = mindlink.link(w)
    be = pol.backend
    assert "pressed" not in be.self_state("0").feels
    FA.press(wd, 100.0, 4e-4, 400.0)
    assert "pressed" in be.self_state("0").feels
    FA.tourniquet_on(a, "left thigh", 0.2, 50.0, 0.06, 0.04, 1e9)
    assert "tourniqueted" in be.self_state("0").feels


def test_the_will_carries_out_a_press_row():
    w, a, b, wd = _two()
    w.aid_menu = True
    cells = w._person_cells_of(b)
    row = next(r for r in _rows(w, b) if r["tag"] == "press")
    w._carry_out(b, {"hands": row}, None, cells)
    assert (wd.get("press") or {}).get("by") == b["pid"]
    assert any(e.verb == "holds" and e.actor == b["pid"] and e.result == "pressed"
               for e in w.events.rows)


def test_the_gate_off_world_is_unchanged_a_world_with_a_wound_gets_no_new_row():
    w, a, b, wd = _two()
    assert World.aid_menu is True               # ON for every world since batch 3c (W15-Q8)
    w.aid_menu = False
    for p in (a, b):
        for limb in ("hands", "legs"):
            assert not any(r["tag"] in ("press", "bind", "tourniquet") for r in _rows(w, p, limb))


# ============================================================================
# 4. THE HOLD SITES
# ============================================================================
def test_the_hold_sites_read_the_rested_hand_with_the_grip_law_on_and_strength_off():
    w = World(30, 20, 40, voxel_cm=5)
    w.fill(0, 30, 0, 20, 0, 1, STONE)
    scenes._person(w, 12, 10)
    w.step()
    p = w.persons[0]
    p["strength_N"], p["training"] = 400.0, 1.0
    assert w.grip_law is False
    assert w._hold_N(p) == w._strength(p)
    assert w._hand_strength(p, "left arm") == pytest.approx(0.8 * w._strength(p))
    w.grip_law = True
    assert w._hold_N(p) == pytest.approx(G.hand_rested_N(p, G.dominant_arm(p)))
    assert w._hold_N(p) == pytest.approx(w._strength(p))       # the same muscle, rested
    p.setdefault("body", {}).setdefault("fat", {})["right arm"] = {"gam": 0.8, "wp": 1.0}
    assert w._hold_N(p) == pytest.approx(G.hand_rested_N(p, "right arm"))       # fatigue is the grip's own, read where the hold is tested
    assert w._hold_N(p, "left arm") == pytest.approx(G.hand_rested_N(p, "left arm"))
    assert w._hand_strength(p, "left arm") == pytest.approx(G.hand_rested_N(p, "left arm"))


def test_the_off_hand_numbers_agree():
    assert BODY["off_hand"] == G.OFF_HAND


# ============================================================================
# 5. THE HOLD IS PAID FOR, AND THE MARGIN IS HELD
# ============================================================================
def test_the_safety_margin_is_one_point_three_and_sets_the_squeeze_the_rate_and_the_endurance():
    """Literal numbers, not read from grip.SM, so that a changed margin is caught (the batch 2
    verifier's mutation of SM went uncaught because the old test used G.SM on both sides).
    A 150 N load on dry skin: N_req 150, N_use 1.3 x 150 = 195 N, f = 195 / 400, Rohmert
    ET = 21.9 f^-1.98 s, and 60 f^1.5 W of static power."""
    p = {"pid": 1, "name": "holder", "strength_N": 400.0, "exert_z": {"lift": 1.0}}
    r = G.step(p, "right arm", 150.0, 0.5, TICK_S)
    assert r["N_req"] == pytest.approx(150.0)
    assert r["N_use"] == pytest.approx(195.0)
    assert r["f"] == pytest.approx(0.4875)
    assert r["static_W"] == pytest.approx(60.0 * 0.4875 ** 1.5)
    p = {"pid": 1, "name": "holder", "strength_N": 400.0, "exert_z": {"lift": 1.0}}
    want = 21.9 * 0.4875 ** -1.98
    t, dt = 0.0, 0.05
    while t < 3 * want:
        t += dt
        if not G.step(p, "right arm", 150.0, 0.5, dt)["holds"]:
            break
    assert t == pytest.approx(want, rel=0.05)
    assert G.SM == 1.3


def test_the_squeeze_is_capped_by_what_the_hand_has():
    p = {"pid": 1, "name": "weak", "strength_N": 100.0, "exert_z": {"lift": 1.0}}
    r = G.step(p, "right arm", 90.0, 0.5, TICK_S)             # N_req 90, 1.3 x = 117 > 100
    assert r["f"] == pytest.approx(1.0) and r["N_use"] <= 100.0 + 1e-9


def _heat_person():
    return {"stores": DG.new_stores(70.0, 0.2), "sheet": {"mass_kg": 70.0}, "work": EN.new_book()}


def test_book_static_pays_from_the_stores_as_heat_and_credits_no_work():
    h = _heat_person()
    p = {"heat": h}
    j0 = DG.stores_J(h["stores"])
    got = G.book_static(p, 20.0, 1.0, {"torso": 3.0, "head": 1.0})
    assert got == pytest.approx(20.0, rel=1e-6)
    assert j0 - DG.stores_J(h["stores"]) == pytest.approx(got, rel=1e-3)         # the tanks paid it
    pz = h["work"]["pending_zone_J"]
    assert sum(pz.values()) == pytest.approx(got)                               # and it is all heat in the body
    assert h["work"]["met_J"] == pytest.approx(got)
    assert h["work"]["work_out_J"] == 0.0                                         # nothing was delivered
    assert G.book_static({"pid": 1}, 20.0, 1.0, {}) == 0.0                        # no heat record: nothing to pay from
    assert G.book_static(p, 0.0, 1.0, {"torso": 1.0}) == 0.0


def test_an_empty_body_books_only_what_it_could_burn():
    h = _heat_person()
    for k in ("glyc_g", "gluc_g", "lean_g", "fat_g"):
        if k in h["stores"]:
            h["stores"][k] = 0.0
    got = G.book_static({"heat": h}, 20.0, 1.0, {"torso": 1.0})
    assert got < 20.0 and sum(h["work"]["pending_zone_J"].values()) == pytest.approx(got)


def test_a_world_with_a_heat_record_pays_a_hold_from_the_stores_each_tick():
    from src.voxel.bodyworld import BodyWorld
    w = BodyWorld(32, 32, 40, voxel_cm=5)
    w.grip_law = True
    w.fill(0, 32, 0, 32, 0, 1, STONE)
    scenes._person(w, 12, 12)
    w.step()
    p = w.persons[0]
    assert p.get("heat")
    zw = {z: 1.0 for z in ("torso",)}
    j0 = DG.stores_J(p["heat"]["stores"])
    w._book_static(p, 30.0)
    assert j0 - DG.stores_J(p["heat"]["stores"]) == pytest.approx(30.0 * TICK_S, rel=1e-3)
    assert sum(p["heat"]["work"]["pending_zone_J"].values()) == pytest.approx(30.0 * TICK_S, rel=1e-6)


# ============================================================================
# 6. THE LIFE LAW'S TEMPERATURE READ
# ============================================================================
def test_the_temperature_view_is_the_same_bits_as_the_whole_field():
    from src.voxel.coldworld import ColdWorld
    w = ColdWorld(40, 30, 40, voxel_cm=5)
    w.fill(0, 40, 0, 30, 0, 1, STONE)
    scenes._person(w, 12, 12)
    w.step()
    w.E[20:23, 10:13, 2:5] = 40000.0                          # a warm lump (so the box is not empty)
    _BR.touch_all(w, "E")          # (a raw write says where it wrote)
    full = w.T()
    view = w._life_T()
    assert type(view).__name__ == "_TView"
    for idx in ((slice(5, 30), slice(5, 25), slice(0, 12)), (21, 11, 3), (22, 12, 4),
                (np.array([20, 21, 3]), np.array([10, 11, 4]), np.array([2, 3, 4]))):
        a, b = np.asarray(full[idx]), np.asarray(view[idx])
        assert a.dtype == b.dtype and np.array_equal(a, b)
    assert float(full[21, 11, 3]) == float(view[21, 11, 3])
    sl = (slice(5, 30), slice(5, 25), slice(0, 12))
    mask = np.zeros((25, 20, 12), bool)
    mask[15:18, 5:8, 2:6] = True
    a, b = full[sl][mask], view.at(sl, np.argwhere(mask))
    assert a.dtype == b.dtype and np.array_equal(a, b)


def test_a_world_without_windows_gets_the_whole_field():
    w = World(30, 20, 40, voxel_cm=5)
    w.fill(0, 30, 0, 20, 0, 1, STONE)
    w.windows = False
    assert isinstance(w._life_T(), np.ndarray)


def test_the_view_does_not_make_the_whole_field(monkeypatch):
    """MUTATION: calling T() in _law_life again makes np.full of the lattice every tick."""
    from src.voxel.coldworld import ColdWorld
    w = ColdWorld(40, 30, 40, voxel_cm=5)
    w.fill(0, 40, 0, 30, 0, 1, STONE)
    scenes._person(w, 12, 12)
    w.step()
    called = []
    orig = ColdWorld.T
    monkeypatch.setattr(ColdWorld, "T", lambda self: (called.append(1), orig(self))[1])
    assert w._windows_on()
    w._law_life()
    assert not called


def test_a_flier_that_strikes_a_limb_enters_by_the_face_it_came_from_through_the_spend_seam():
    """The whole road: loose -> flight -> _spend -> _blade_dir -> _blow -> _entry_cell. An
    edged bolt coming from the +y side of the victim's thigh opens it on the +y face (az 270:
    the bone's medial is -y). MUTATION: `dir=None` in bodies._spend leaves az 0."""
    from src.voxel.materials import IRON
    w = World(40, 20, 40, voxel_cm=5)
    w.fill(0, 40, 0, 20, 0, 1, STONE)
    scenes._person(w, 12, 10)
    w.step()
    a = w.persons[0]
    fr = w._bone_frame(a, "left thigh")
    c = w._bone_parts(a, ["left thigh"])[0]
    cell = np.array([int(v) for v in c[len(c) // 2]])
    start = cell + np.round(-fr["e2"] * 4).astype(int)
    w.loose(tuple(float(x) for x in start), tuple(fr["e2"] * 80.0), IRON, 300.0, edge=AXE)
    for _ in range(30):
        w.step()
        if a.get("wounds"):
            break
    wd = next(x for x in a["wounds"] if x["bone"] == "left thigh")
    assert wd["az"] == pytest.approx(270.0)
