"""MVP-1 slice 1: the one-room household as DATA (docs/mvp1-room-spec.md), built only from existing engine APIs.

    from lab.mindL import mvp1_room as R
    room = R.build(seed=0)            # a dict: w (BodyWorld), persons (3), sids, meta
    R.settle(room)                    # one body-second so each body has its heat record, then the start states are set

Engine APIs used and nothing else: BodyWorld, World.fill, World.add_door, scenes._person (with a bodysheet sheet), the stores mixin
(add_store), vessel.new_vessel/make_layer/add_layer, digestion stores of the body's heat record. No file under src/ is touched.

THE ROOM (spec section 2): floor 4.0 m x 4.0 m (80 x 80 cells at 5 cm), 2.5 m high (50 cells), stone shell 3 cells (15 cm) on floor, walls and
roof, one wood door in the south wall, no window, air 20 C, no climate, no fire. Outside the door: 12 cells (0.6 m) of lattice air, so a shut door
has a side to open to. (u marks a number that is the author's choice, not a source.)
WATER (W1): one vessel record of 12 L at 20 C against the north wall (u: 12 L, spec section 3). FOOD: one stock of bread, 8 loaves of 500 g =
4000 g on the east side (u, spec section 4). BODIES: A adult male, B adult female (other sex, other mass), C low reserve (50 kg, fat 0.10, glycogen
x0.4, water deficit 1 percent of body mass; spec section 5, (u) numbers). C is a start STATE and DIALS, not a flag.
"""
from __future__ import annotations

import math

from src.voxel import bodysheet as BS, digestion as DG, vessel as VS
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, STONE, WOOD
from src.voxel.scenes import _person
from src.voxel.sim import World

VOXEL_CM = 5
IN_X, IN_Y, IN_Z = 80, 80, 50          # 4.0 x 4.0 x 2.5 m
WALL = 3                               # 15 cm of stone
OUT_Y = 12                             # lattice air outside the door (0.6 m)
NX, NY, NZ = IN_X + 2 * WALL, OUT_Y + IN_Y + 2 * WALL, 1 + IN_Z + WALL     # floor 1, room 50, roof 3
WATER_ML = 12000.0                     # (u) spec section 3
LOAVES, LOAF_G = 8, 500.0              # (u) spec section 4
DOOR_W, DOOR_H = 18, 40                # a 0.9 m x 2.0 m leaf
SHEET_C = dict(mass_kg=50.0, fat_frac=0.10)    # (u) the low-reserve body (spec section 5)
C_FULL, C_DEFICIT_PCT = 0.4, 1.0               # (u) glycogen x0.4, water deficit 1 percent of body mass

BODIES = (("A", "adult male", {}, 1.0, 0.0),
          ("B", "adult female", {"mass_kg": 64.0}, 1.0, 0.0),
          ("C", "adult male", SHEET_C, C_FULL, C_DEFICIT_PCT))


def engine_commit(root="."):
    """The engine commit the run is on, read from .git/HEAD and the ref it names (git itself is never run)."""
    import os
    head = open(os.path.join(root, ".git", "HEAD")).read().strip()
    if head.startswith("ref:"):
        ref = head.split(None, 1)[1]
        p = os.path.join(root, ".git", ref)
        if os.path.exists(p):
            return open(p).read().strip()
        for line in open(os.path.join(root, ".git", "packed-refs")):
            if line.strip().endswith(ref):
                return line.split()[0]
    return head


def shell(w):
    """Stone floor, walls and roof; the room hollowed to air; one door gap in the south wall with a wood door (a mechanism record)."""
    y0 = OUT_Y                                          # south wall outer face
    w.fill(0, NX, y0, NY, 0, 1, STONE)                  # floor under the room (outside stays lattice air on the ground slab too)
    w.fill(0, NX, 0, y0, 0, 1, STONE)                   # ground outside
    w.fill(0, NX, y0, NY, 1, 1 + IN_Z, STONE)           # the block
    w.fill(0, NX, y0, NY, 1 + IN_Z, NZ, STONE)          # roof
    w.fill(WALL, NX - WALL, y0 + WALL, NY - WALL, 1, 1 + IN_Z, AIR)       # hollowed
    xh = NX // 2 - DOOR_W // 2                          # hinge cell of the leaf
    w.fill(xh - 1, xh + DOOR_W + 1, y0, y0 + 1, 1, 1 + DOOR_H + 1, AIR)  # the leaf row's opening with its jambs' cells (add_door stamps them)
    w.fill(xh, xh + DOOR_W, y0 + 1, y0 + WALL, 1, 1 + DOOR_H, AIR)       # the two inner cells of the doorway
    mid = w.add_door((xh, y0), DOOR_W, DOOR_H, swing=+1, along=(1, 0), corner=(-1, 1), name="the door")
    w.exits = [(xh + DOOR_W // 2, y0)]                  # the way out, as a body that has seen it knows it
    return mid, xh


def build(seed=0, body_heat=True, n_bodies=3, water_ml=WATER_ML, loaves=LOAVES):
    """The room as a dict. `seed` is carried only as a label (the engine's laws are deterministic; the bodies' dials are the sheet)."""
    w = BodyWorld(NX, NY, NZ, voxel_cm=VOXEL_CM)
    w.body_heat = bool(body_heat)
    mid, xh = shell(w)
    x_mid = NX // 2
    y_in0, y_in1 = OUT_Y + WALL, NY - WALL
    # the water: against the north wall, centred
    jug = VS.new_vessel(0.07, 0.45)
    VS.add_layer(jug, VS.make_layer({"water": float(water_ml)}, T=VS.T_REF))
    sid_w = w.add_store("water", (x_mid, y_in1 - 2, 1), "the water jug", vessel=jug)
    # the food: the east side, mid depth
    sid_f = w.add_store("food", (NX - WALL - 3, (y_in0 + y_in1) // 2, 1), "the bread", food="bread", grams=loaves * LOAF_G)
    spots = [(x_mid - 14, y_in0 + 14), (x_mid + 14, y_in0 + 14), (x_mid, y_in0 + 30)][:n_bodies]
    persons = []
    for (name, sheet_name, over, _full, _def), (px, py) in zip(BODIES, spots):
        p = _person(w, px, py, sheet=BS.get_sheet(sheet_name, **over))
        p["name"] = name
        persons.append(p)
    return dict(w=w, persons=persons, sids=dict(water=sid_w, food=sid_f), door=mid,
                meta=dict(seed=seed, shape=(NX, NY, NZ), voxel_cm=VOXEL_CM, water_ml=water_ml, loaves=loaves, loaf_g=LOAF_G))


def settle(room, steps=40):
    """Step until every body has its heat record (a body second), then set the start STATES of the spec: glycogen and water deficit of the
    low-reserve body, each with its books closed (the change of the stores' chemical energy goes through the named injection)."""
    w = room["w"]
    for _ in range(steps):
        w.step()
        if all(p.get("heat") is not None for p in room["persons"]):
            break
    for p, (name, _sn, _ov, full, deficit_pct) in zip(room["persons"], BODIES):
        h = p["heat"]
        st = h["stores"]
        if full != 1.0:
            J0 = DG.stores_J(st)
            glyc = DG.GLYC_G_PER_KG * st["mass0_kg"] * 0.9 * full
            st["glyc_g"] = glyc
            st["liver_g"] = min(st["liver_cap_g"] * full, glyc)
            dJ = DG.stores_J(st) - J0
            w.bh_injected()["stores_init"] += dJ
            w.shed -= dJ
        if deficit_pct:
            st["water_ml"] -= deficit_pct / 100.0 * st["mass0_kg"] * 1000.0
    return room


def state(room):
    """A flat reading of the room for reports: per body thirst, hunger, deficit_pct, deficit_tbw_pct, alive, awake; the stores' grams."""
    w = room["w"]
    out = {}
    for p in room["persons"]:
        st = p["heat"]["stores"] if p.get("heat") else None
        sig = DG.signals(st) if st else {}
        out[p["name"]] = dict(alive=bool(p["alive"]), awake=bool(p["awake"]),
                              thirst=sig.get("thirst"), hunger=sig.get("hunger"),
                              deficit_pct=DG.deficit_pct(st) if st else None,
                              water_ml=st["water_ml"] if st else None)
    out["stores_g"] = w.stores_owned()["g"]
    return out
