"""E12: the BH1 skin-to-core conductance is worked out at the body's own cells only (faceenv.FaceEnv.gsb), and gives the
bits of the whole-window form (`_gsb_whole`) -- also after the body has MOVED (its overlay ids travel with it, so a mask kept
from before the move would be stale). Nothing is kept between calls: the cell list is scanned from `bz` each time."""
import numpy as np

from src.voxel import faceenv as FE
from src.voxel.bodyworld import BodyWorld
from src.voxel.scenes import _person


def _world():
    w = BodyWorld(40, 30, 40, voxel_cm=5)
    p = _person(w, 12, 12)
    for _ in range(45):
        w.step()
        if p.get("heat") is not None:
            break
    assert p.get("heat") is not None
    return w, p


def _both(w, sl=None):
    sl = sl or tuple(slice(0, n) for n in w.shape)
    u = w._surfaces(sl)
    env = w._face_env(sl)
    dx = np.float32(0.1 * w.scale)
    return env, u, dx


def test_gsb_equals_the_whole_window_form_before_and_after_a_move():
    w, p = _world()
    env, u, dx = _both(w)
    a, b = env.gsb(u, dx), env._gsb_whole(u, dx)
    assert a.dtype == b.dtype == np.float32 and a.tobytes() == b.tobytes()
    assert (a != u.Gsb).any(), "the body's cells must carry a changed conductance, or the test sees nothing"
    # move the body 6 cells east: the overlay ids are carried, the mask is new
    cells = p["heat"]["cells"]
    idx = tuple(cells.T)
    lifted = w._lift(idx)
    new = cells + np.array([6, 0, 0])
    w._put(tuple(new.T), lifted)
    p["heat"]["cells"] = new
    env, u, dx = _both(w)
    a2, b2 = env.gsb(u, dx), env._gsb_whole(u, dx)
    assert a2.tobytes() == b2.tobytes()
    at_new = a2[tuple(new.T)] != u.Gsb[tuple(new.T)]
    assert at_new.mean() > 0.5, "the conductance must be set at the body's new cells"


def test_gsb_on_a_window_and_with_no_body_returns_u_gsb():
    w, p = _world()
    sl = tuple(slice(max(int(c.min()) - 2, 0), int(c.max()) + 3) for c in p["heat"]["cells"].T)
    env, u, dx = _both(w, sl)
    assert env.gsb(u, dx).tobytes() == env._gsb_whole(u, dx).tobytes()
    far = (slice(30, 40), slice(20, 30), slice(30, 40))
    env, u, dx = _both(w, far)
    assert env.gsb(u, dx) is u.Gsb or env.gsb(u, dx).tobytes() == u.Gsb.tobytes()
