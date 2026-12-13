"""w20/engine item 4: the work_out books close to 1e-6 J on every path a body's joules take.

RESIDUAL (w19 books lane): an actor with NO heat record in a world that counts work_out (BodyWorld before the first body second, or
body_heat off) used to get the old stopgap on a deposit: +J to E (the heat) and +J to work_out (the credit), so total_energy GAINED J.
Nobody paid (a strike without a record pays from the limb's reserve, which is not a book term), so the joules came from nowhere that is
booked, like a spring's: `mech_in`, which the closure subtracts."""
import numpy as np

from src.voxel import scenes
from src.voxel.bodyworld import BodyWorld
from src.voxel.materials import AIR, STONE
from tests.test_w17_door_energy import NX, NY, NZ, WALL_Y, _Stay


def closure(w):
    return float(w.total_energy()) - float(w.mech_in)


def _bare_door_room(body_heat):
    w = BodyWorld(NX, NY, NZ, voxel_cm=5)
    w.body_heat = bool(body_heat)
    w.fill(0, NX, 0, NY, 0, 1, STONE)
    w.fill(0, NX, WALL_Y, WALL_Y + 1, 1, 45, STONE)
    w.fill(9, 31, WALL_Y, WALL_Y + 1, 1, 45, AIR)
    mid = w.add_door((10, WALL_Y), 20, 40, swing=-1, along=(1, 0), corner=(-1, -1), heavy=False)
    w.policy = _Stay()
    scenes._person(w, 38, 6)
    return w, mid, w.persons[0]


def test_a_kick_by_a_body_with_no_heat_record_closes_and_books_mech_in():
    w, mid, p = _bare_door_room(body_heat=False)
    for _ in range(3):
        w.step()
    assert p.get("heat") is None and hasattr(w, "release_work")      # a world that counts work_out, an actor nobody paid for
    c0, wo0, mi0 = closure(w), float(w.work_out), float(w.mech_in)
    out = w.kick(p, mid)
    assert out["result"] != "spent"
    for _ in range(4):
        w.step()
    assert abs(closure(w) - c0) < 1e-6, closure(w) - c0              # before: +J (heat and a credit for the same joules)
    assert float(w.work_out) == wo0                                  # no credit: nothing was paid from a store
    assert float(w.mech_in) > mi0                                    # the blow's joules came from nowhere that is booked


def test_a_body_with_a_record_still_pays_and_the_books_close_without_mech_in():
    w, mid, p = _bare_door_room(body_heat=True)
    for _ in range(43):
        w.step()
    assert p.get("heat") is not None
    c0, mi0 = closure(w), float(w.mech_in)
    w.kick(p, mid)
    for _ in range(4):
        w.step()
    assert abs(closure(w) - c0) < 1e-6
    assert float(w.mech_in) == mi0


# ---------------------------------------------------------------- a shove or a take swaps the air it displaces
def _warm_block_world():
    from src.voxel.materials import WOOD
    w = BodyWorld(30, 12, 12, voxel_cm=5)
    w.fill(0, 30, 0, 12, 0, 1, STONE)
    w.fill(4, 6, 4, 6, 1, 7, WOOD)                       # a 2 x 2 x 6 wood bar (a thing)
    air = (w.mat == AIR)
    cap = w.heat_capacity()
    w.E[:, :, :] = np.where(air, cap * np.linspace(0.0, 6.0, 30)[:, None, None], w.E)     # air warm toward +x (a room with a gradient)
    return w


def test_a_shove_into_warm_air_keeps_every_joule_of_the_air_it_displaces():
    """hands._shove put the thing over the arriving cells and left the vacated ones empty: the displaced air's heat vanished (the
    take of a bar into the warm room: -6.737 J on one tick in the w19 room replay, -5.8 to -15 J on later takes). A swap, as lift_bar does."""
    w = _warm_block_world()
    cells = np.array([(x, y, z) for x in range(4, 6) for y in range(4, 6) for z in range(1, 7)], np.int64)
    E0 = float(w.E.sum(dtype=np.float64))
    mat0 = int(w.mat[4, 4, 1])
    assert w._shove(cells, 6, 0, 0)                        # six cells east, into warmer air
    assert int(w.mat[10, 4, 1]) == mat0 and int(w.mat[4, 4, 1]) == AIR
    assert abs(float(w.E.sum(dtype=np.float64)) - E0) < 1e-9, float(w.E.sum(dtype=np.float64)) - E0
    assert float(w.E[4, 4, 1]) != 0.0                     # the air that was there went to the vacated cells


def test_a_shove_that_overlaps_itself_swaps_only_the_air():
    w = _warm_block_world()
    cells = np.array([(x, y, z) for x in range(4, 6) for y in range(4, 6) for z in range(1, 7)], np.int64)
    E0 = float(w.E.sum(dtype=np.float64))
    assert w._shove(cells, 1, 0, 0)                        # one cell: half of the arriving cells are its own
    assert abs(float(w.E.sum(dtype=np.float64)) - E0) < 1e-9


def test_a_take_up_by_a_body_in_a_warm_room_closes_with_the_lift_credited():
    """The take's lift is billed (work_out holds m g dh); the displaced air no longer takes joules with it."""
    from src.voxel.materials import WOOD
    w = BodyWorld(40, 24, 40, voxel_cm=5)
    w.fill(0, 40, 0, 24, 0, 1, STONE)
    w.policy = _Stay()
    p = scenes._person(w, 12, 12)
    for _ in range(45):
        w.step()
    air = (w.mat == AIR)
    w.E[air] += w.heat_capacity()[air] * 2.0              # a warm room
    c, sl = w._person_cells(p)
    own = w._claim_cells(p, c, sl)
    x, y, z = int(own[:, 0].max()) + 2, int(own[:, 1].mean()), 1
    w.fill(x, x + 2, y, y + 2, z, z + 8, WOOD)
    c0, wo0 = closure(w), float(w.work_out)
    p["held"] = {"cell": (x, y, z), "mat": WOOD, "label": "wood", "arm": w._hand(p, own, toward=(x, y, z), free=True)}
    w._take_up(p, own)
    assert abs(closure(w) - c0) < 1e-6, closure(w) - c0
    assert float(w.work_out) - wo0 >= 0.0
