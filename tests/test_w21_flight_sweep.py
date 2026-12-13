"""E51 item 1 (w21): no flight crosses a one-voxel wall. A leaper's whole footprint (every cell of the body, and what
it holds) is tested at every sub-step of the flight (`bodies._law_bodies`), so a leap aimed beyond a one-cell leaf stops
at the leaf, at ordinary and at very high launch speeds, straight and oblique. Reviewer reply 20, Q3: the sweep is the
body's occupied cell set, not a centre ray. The room finding (a body leaping through the closed door, w20 integrate) is
not reproduced here at any speed; this test is the guard that the tiny-world physics holds."""
import numpy as np
import pytest

from tests.test_balance import FLOOR, _cells, _room, _stands
from src.voxel.sim import STONE, WOOD


def _leap_at(wall_y, goal, face, mat, x0=18, y0=10, speed=None):
    w = _room(nx=48, ny=60, nz=60)
    p = _stands(w, x0, y0)
    w.mat[1:47, wall_y:wall_y + 1, FLOOR:59] = mat
    w.smass[1:47, wall_y:wall_y + 1, FLOOR:59] = 1000.0
    w._torque_solid = None
    w.step()
    c = _cells(w, p)
    p["facing"] = face
    w._leap(p, c, goal=goal)
    if speed is not None:                       # a harder push than the legs give (a knock-back, a throw)
        for b in w.bodies:
            if b.get("fly"):
                v = np.asarray(b["vel"], float)
                h = np.hypot(v[0], v[1])
                if h > 0:
                    b["vel"][:2] = v[:2] * speed / h
    ymax = -1
    for _ in range(120):
        w.step()
        cc = _cells(w, p)
        if len(cc):
            ymax = max(ymax, int(cc[:, 1].max()))
        if not any(b.get("fly") for b in w.bodies) and len(cc) > 300:
            break
    return w, p, ymax


@pytest.mark.parametrize("mat", [STONE, WOOD])
@pytest.mark.parametrize("face,goal", [((0.0, 1.0), (18, 30)), ((0.3, 1.0), (24, 30)), ((-0.4, 1.0), (10, 28))])
def test_a_leap_stops_at_a_one_voxel_wall(mat, face, goal):
    w, p, ymax = _leap_at(20, goal, face, mat)
    assert ymax < 20, "no cell of the body ever stood in or beyond the wall"
    assert len(_cells(w, p)) > 300, "and he came down whole"


@pytest.mark.parametrize("speed", [3.0, 8.0, 30.0, 90.0])
def test_a_fast_flight_does_not_tunnel_a_one_voxel_wall(speed):
    w, p, ymax = _leap_at(20, (18, 30), (0.0, 1.0), STONE, speed=speed)
    assert ymax < 20
