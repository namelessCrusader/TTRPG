"""MVP-1 slice 1: the one-room household as DATA (docs/mvp1-room-spec.md), built only from existing engine APIs.

    from lab.mindL import mvp1_room as R
    room = R.build(seed=0)            # a dict: w (BodyWorld), persons (3), sids, meta
    R.settle(room)                    # one body-second so each body has its heat record, then the start states are set

Engine APIs used and nothing else: BodyWorld, World.fill, World.add_door (with locks.make_lock for the deadbolt), scenes._person (with a bodysheet sheet), the stores mixin
(add_store), vessel.new_vessel/make_layer/add_layer, digestion stores of the body's heat record. No file under src/ is touched.

THE ROOM (spec section 2, TRIMMED 2026-12-11 by reply 18 section 3): floor 3.2 m x 3.2 m (64 x 64 cells at 5 cm), 2.2 m high (44 cells), stone shell
2 cells (10 cm) on walls and roof (the floor slab is one cell), one wood door in the south wall, no window, air 20 C, no climate, no fire. THE DOOR IS
FASTENED FROM OUTSIDE AND NO KEY IS INSIDE (reply 18 Q5). The leaf opens OUTWARD (swing -1: `swing_n` points south). Outside the door: 22 cells (1.1 m)
of lattice air, because the outward leaf is 18 cells wide and needs the clear air to swing (u: one margin cell each side).
THE FASTENING (`FASTENING`, default "bar", w19 E46). The reviewer asked for the engine's physical bar on the outside (mechlaw add_door(bar=True): a wood bar
thing in two brackets on the swing side, on two cleats) and a STOUT door (reply 19 Q3). Reach used to have no occlusion (a body at the door lifted the bar
through 10 cm of stone), so w18 used a keyless deadbolt instead, which a 154 J kick broke (strike screws). E46 is closed: a part is in reach only along a
clear straight line from the hand (shoulder height) to it, so a body inside cannot touch a bar outside (the menu has no "lift the bar" row for it). The door is
the engine's own parts and sizes, nothing tuned: a 5 cm wood leaf (4.5 cm real), three pinned hinges, a latch whose keeper jamb is STUDDED (add_door stud=True:
t_e 30 mm behind the keeper instead of 12), and the 38 x 89 mm pine bar in two cleated brackets on the outside. `open` stays on the menu (it jams, "barred") and
so does `kick_in`; if a body ever breaks something the physics allows it, and the runner counts it as LEFT. Margins (tests/test_w19_door_bar.py, a tiny world of the
same door with 40 kicks in a row at 150 J, 200 J and 300 J): no link breaks, the worst Miner damage is the keeper's split. The deadbolt options stay selectable.
FASTENING = "deadbolt" or "both" selects them (u marks a number that is the author's choice, not a source.)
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
IN_X, IN_Y, IN_Z = 64, 64, 44          # 3.2 x 3.2 x 2.2 m (reply 18 Q3: the trim)
WALL = 2                               # 10 cm of stone
OUT_Y = 22                             # lattice air outside the door (1.1 m): the outward leaf is 18 cells
NX, NY, NZ = IN_X + 2 * WALL, OUT_Y + IN_Y + 2 * WALL, 1 + IN_Z + WALL     # floor 1, room 44, roof 2
WATER_ML = 12000.0                     # (u) spec section 3
LOAVES, LOAF_G = 8, 500.0              # (u) spec section 4
DOOR_W, DOOR_H = 18, 40                # a 0.9 m x 2.0 m leaf
EXIT_BEYOND = DOOR_W + 2               # the exit cell lies this many cells outside the wall's outer face: past the whole swing of the leaf (u: 2 cells margin)
FASTENING = "bar"                      # "bar" (default, see the docstring), "deadbolt" or "both": how the door is fastened from outside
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


def door_kwargs(fastening, seed=0):
    """The add_door arguments of the room's door: ONE place, so the room and the tiny-world kick tests build the same door. A STOUT door is the engine's own
    stud option (the jamb behind the keeper 30 mm, not 12); the bar is the engine's bar (38 x 89 mm pine in two cleated brackets on the swing side)."""
    assert fastening in ("deadbolt", "bar", "both"), fastening
    kw = {"stud": True}
    if fastening in ("deadbolt", "both"):
        from src.voxel import locks
        kw.update(deadbolt=True, lock=locks.make_lock(seed, lock_id="the room's lock"))      # thrown (the lock's default); no key is made anywhere
    if fastening in ("bar", "both"):
        kw["bar"] = True
    return kw


def shell(w, fastening=None, seed=0):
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
    # swing -1: the leaf opens outward (swing_n = south), which is where a bar would lie (the bar is on the swing side). corner=(-1, 1) as before.
    fastening = FASTENING if fastening is None else fastening
    mid = w.add_door((xh, y0), DOOR_W, DOOR_H, swing=-1, along=(1, 0), corner=(-1, 1), name="the door", **door_kwargs(fastening, seed))
    # THE WAY OUT IS A PLACE OUTSIDE (w20): arrival is "within 12 cm of the exit cell" (will.py), so an exit on the leaf made standing at a shut,
    # barred door count as LEFT (w19 integration, finding 1: all three bodies LEFT in turn 2 with the door held). The exit cell is on the ground
    # beyond the leaf's whole swing (EXIT_BEYOND cells south of the wall: the leaf is DOOR_W long, plus a margin of 2 cells (u)), so it is
    # reached only through an open doorway: the bar lifted, the leaf swung or broken.
    w.exits = [(xh + DOOR_W // 2, y0 - EXIT_BEYOND)]
    return mid, xh


def build(seed=0, body_heat=True, n_bodies=3, water_ml=WATER_ML, loaves=LOAVES, fastening=None):
    """The room as a dict. `seed` is carried only as a label (the engine's laws are deterministic; the bodies' dials are the sheet)."""
    w = BodyWorld(NX, NY, NZ, voxel_cm=VOXEL_CM)
    w.body_heat = bool(body_heat)
    mid, xh = shell(w, fastening, seed)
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
                meta=dict(seed=seed, shape=(NX, NY, NZ), voxel_cm=VOXEL_CM, water_ml=water_ml, loaves=loaves, loaf_g=LOAF_G, fastening=FASTENING if fastening is None else fastening))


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
