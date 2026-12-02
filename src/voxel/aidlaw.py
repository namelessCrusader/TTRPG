"""FIRST AID AS CHOSEN ACTS (wave 15, batch 3, lane 3g; owner W15-Q1, Q2).

The law is `firstaid` (press, bind and a tourniquet are only records that write ONE outside
pressure on the cut vessel) and `vasculature`. This file is the people's side of it: which
of those acts a body is OFFERED, what it does with its own hands when it takes one, and
what makes a press stop. Nothing here knows how bleeding works.

  press        a free hand on a wound that is open, within reach: F = PRESS_F_FRAC of the
               hand's rested maximum on a finger pad, so the hand tires by Rohmert's endurance
               (fatigue.step_static) and lets go when it is spent. The hand is a STATIC HOLD:
               its metabolic power is booked through the one static door (hands._book_static).
               It also stops when the presser is out of reach, down, or has taken something
               in the hand.
  bind         a held strap wound round a limb at the wound: the hand pulls BIND_PULL_FRAC of
               its maximum, the band is STRAP_W_M wide, and the hoop pressure is firstaid's
               (P = T / r w).
  tourniquet   the same strap with a windlass (WINDLASS_X times the pull), put BACK of the way
               up the bone from the wound (never on it: only a cut DISTAL to a cuff is
               helped). The person tightens until the bleeding below it stops, which is
               feedback and not a rule: the tension is the one that just closes the artery
               (vasculature.aop_pa for this cuff) with a margin TQ_MARGIN, or all the hand
               and windlass can give if that is less. Under AOP an artery stays open; the law
               says so, and a narrow cord needs more tension than a wide band.

A strap is a held thing of a fibre material (the matrec family "fibre": rope). Its tensile
limit is the material's own strength over a cord's cross-section (a 12 mm manila cord, 10.6
kN, matrec). The strap is used up in the act: it leaves the hand (it is not drawn on the
limb, a stated softness: the lattice has no cloth).

Numbers: every constant marked (u) is a choice. First-aid practice gives the shape (direct
pressure first, a wide band, above the wound, tightened until the bleeding stops: American
Red Cross, TCCC), not these values. Kragh et al. 2008 (J Trauma 64:S38): a 3.8 cm band
occluded where a narrower one did not."""
import math

from . import firstaid as FA, grip as G, vasculature as VA
from .materials import TICK_S

PRESS_F_FRAC = 0.375            # (u) 150 N of a 400 N hand: a firm press (tests: 100-200 N)
PAD_M2 = 4.0e-4                 # (u) a finger pad, 4 cm2
BIND_PULL_FRAC = 0.05           # (u) a pressure dressing is snug, not hard: ~10 kPa on a thigh
STRAP_W_M = 0.04                # (u) a cloth band; wide bands occlude better (Kragh 2008)
CORD_A_M2 = 1.13e-4             # 12 mm cord (matrec rope: 10.6 kN at 94 MPa)
WINDLASS_X = 4.0                # (u) a windlass turns a hand's pull into several times its force
TQ_MARGIN = 1.15                # (u) tighten a little past the point the artery shuts
TQ_BACK = 0.15                  # (u) the cuff goes this far up the bone from the wound (5-7 cm)
PRESS_CHECK_TICKS = 8           # a press is looked at for reach this often
AIDED = ("pressed", "bound", "tourniqueted")      # the `result` of the "holds" event of an act


def bleeding(q):
    """[(index, wound)] of the wounds of person q that are bleeding or can: open, or with a
    cut not yet sealed."""
    return [(i, w) for i, w in enumerate(q.get("wounds") or ())
            if w.get("open") or any(not c.get("sealed") for c in w.get("cuts") or ())]


def _flow_weight(w):
    """How much a wound bleeds, for choosing the one to attend on a bone: the open share of
    its cuts times their full flow (the capillary ooze counts a little)."""
    return 1e-3 + sum(c.get("f_open", 0.0) * c.get("Q_full", 0.0)
                      for c in w.get("cuts") or () if not c.get("sealed"))


def strap_of(world, p):
    """The strap in p's hand: {"mat", "eid", "T_max_N"}, or None. A held thing of a fibre
    material (matrec family "fibre"), whose limit is its strength over a cord's section."""
    h = p.get("held")
    if not h or h.get("mat") is None:
        return None
    try:
        from . import materials as M
        rec = M.MATREC.by_id_list[int(h["mat"])]
    except Exception:                                 # pragma: no cover
        return None
    if rec.family != "fibre" or rec.st <= 0.0:
        return None
    return {"mat": int(h["mat"]), "eid": h.get("eid") or world._held_eid(p),
            "T_max_N": float(rec.st) * CORD_A_M2}


def _label(p, q, bone):
    who = "your" if q is p else q["name"] + "'s"
    return f"{who} {bone}"


def rows(world, p, cells):
    """The menu rows of first aid for body p: for each person in reach (p itself too) and each
    bone with a bleeding wound, a press (a free hand and a wound not pressed), a bind (a strap
    in hand, a limb bone) and a tourniquet (a strap in hand, a wound with a vessel cut on a
    limb bone and room up the bone). Never a word of whether it will work."""
    if not p["alive"] or not p["awake"] or cells is None:
        return []
    R = max(int(round(world._reach_of(p) / max(0.1 * world.scale, 1e-9))), 1)
    free = world._hand(p, cells, free=True) if not p.get("held") else None
    strap = strap_of(world, p)
    if free is None and strap is None:
        return []
    out = []
    for q in world.persons:
        if not q["alive"] or q["safe"] or not q.get("wounds"):
            continue
        by_bone = {}
        for i, w in bleeding(q):
            b = w.get("bone")
            if b and (b not in by_bone or _flow_weight(w) > _flow_weight(q["wounds"][by_bone[b]])):
                by_bone[b] = i
        for bone, wi in sorted(by_bone.items()):
            w = q["wounds"][wi]
            parts = world._bone_parts(q, [bone])
            if not parts or not len(parts[0]):
                continue
            if not world._in_reach(cells, parts[0], R):
                continue
            away = round(float(((parts[0].mean(axis=0)[:2] - cells.mean(axis=0)[:2]) ** 2).sum()) ** 0.5
                         * 0.1 * world.scale, 4)
            base = {"pid": q["pid"], "bone": bone, "wi": wi, "away": away}
            lbl = _label(p, q, bone)
            if free is not None and not (w.get("press") or {}).get("F_eff"):
                out.append({**base, "key": f"press the wound on {lbl}", "tag": "press", "verb": "press"})
            limb = VA.limb_of_bone(bone)
            if strap is not None and limb is not None:
                out.append({**base, "key": f"bind the wound on {lbl}", "tag": "bind", "verb": "bind"})
                cuts = [c for c in w.get("cuts") or () if not c.get("sealed")]
                if cuts and w.get("along", 0.0) > 0.0:
                    out.append({**base, "key": f"put a tourniquet above the wound on {lbl}",
                                "tag": "tourniquet", "verb": "tourniquet"})
    return out


def _hand_N(p, arm):
    return G.hand_rested_N(p, arm)


def _limb_geometry(q, bone):
    """(region, limb radius m) of a bone of person q, from the vessel table's own limb
    thickness for this person's mass (bleeding.mass_kg)."""
    from . import bleeding as BL
    region = VA.region_of_bone(bone)
    if region is None:
        return None, None
    D = VA.limb_thickness_m(region, {"mass_kg": BL.mass_kg(q)})
    return region, 0.5 * D


def do(world, p, row):
    """Carry out a first-aid row. Returns the event result ("pressed", "bound",
    "tourniqueted") or None when it could not be done (the wound is gone, out of reach, no
    strap or hand now): the person then simply has not done it."""
    q = next((r for r in world.persons if r["pid"] == row["pid"]), None)
    if q is None or not q["alive"] or not p["alive"] or not p["awake"]:
        return None
    wounds = q.get("wounds") or ()
    wi = row["wi"]
    if wi >= len(wounds) or wounds[wi].get("bone") != row["bone"]:
        return None
    w = wounds[wi]
    verb = row["verb"]
    result = None
    if verb == "press":
        arm = world._hand(p, world._person_cells_of(p), free=True) if not p.get("held") else None
        if arm is None or (w.get("press") or {}).get("F_eff"):
            return None
        mvc = _hand_N(p, arm)
        rec = FA.press(w, PRESS_F_FRAC * mvc, PAD_M2, mvc)
        rec["by"], rec["arm"] = p["pid"], arm
        result = "pressed"
    else:
        strap = strap_of(world, p)
        region, r_m = _limb_geometry(q, row["bone"])
        if strap is None or region is None:
            return None
        arm = (p.get("held") or {}).get("arm") or G.dominant_arm(p)
        pull = _hand_N(p, arm)
        if verb == "bind":
            FA.bind(w, BIND_PULL_FRAC * pull, r_m, STRAP_W_M, strap["T_max_N"])
            result = "bound"
        else:
            circ = 2.0 * math.pi * r_m
            T_aop = VA.aop_pa(FA.SBP_PA, circ, STRAP_W_M) * r_m * STRAP_W_M
            T = min(WINDLASS_X * pull, TQ_MARGIN * T_aop)
            along = float(w.get("along_bone", w.get("along", 0.0)))
            cuff = max(along - TQ_BACK, 0.5 * along)
            FA.tourniquet_on(q, row["bone"], cuff, T, r_m, STRAP_W_M, strap["T_max_N"],
                             now_s=world.tick * TICK_S)
            result = "tourniqueted"
        p["held"] = None                               # the strap is on the limb, out of the hand
    world.emit("holds", actor=p["pid"], target=("person", q["pid"]), result=result,
               text=f"{p['name']} " + {"pressed": "presses", "bound": "binds",
                                       "tourniqueted": "puts a tourniquet on"}[result]
                    + f" the wound on {_label(p, q, row['bone'])}",
               to=p, site="decide:aid")
    return result


def press_check(world, q, w):
    """Called each tick for a wound that carries a press (physiology._law_bleed): the hand is
    let go when the presser is gone, down, has a thing in the hand now, or is out of reach
    (looked at every PRESS_CHECK_TICKS ticks); otherwise the hand's static effort is booked
    (the metabolic power of the load fraction the press asks of it)."""
    pr = w.get("press")
    by = pr.get("by") if pr else None
    if by is None:
        return
    p = next((r for r in world.persons if r["pid"] == by), None)
    if p is None or not p["alive"] or not p["awake"] or p.get("held"):
        FA.release_press(w)
        return
    if (world.tick + by) % PRESS_CHECK_TICKS == 0:
        cells = world._person_cells_of(p)
        parts = world._bone_parts(q, [w["bone"]]) if cells is not None else None
        R = max(int(round(world._reach_of(p) / max(0.1 * world.scale, 1e-9))), 1)
        if cells is None or not parts or not len(parts[0]) or not world._in_reach(cells, parts[0], R):
            FA.release_press(w)
            return
    if not w.get("cuts"):                  # (a wound with cuts is tired by the flow law's own step)
        FA.press_step(w, TICK_S)
    f = pr["F_eff"] / pr["mvc_N"] if pr["mvc_N"] > 0.0 else 0.0
    if f > 0.0:
        world._book_static(p, FA.FT.static_power_w(f))
