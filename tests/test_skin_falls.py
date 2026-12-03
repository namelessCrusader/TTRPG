"""The skin (surface excess, K, heat._skin_field) falls with its matter (wave 16, lane skin).

Found by the fuzzer (seed 92, tick 4): `skin` was not carried, so a hot cell that dropped one voxel
left its large negative excess in the vacated cell and the arriving cooler matter wore a skin that
belonged to nothing; the surface read AMBIENT + E/C + skin went below absolute zero.
Tag: [I] conservation (what is lifted is put) and [L] the 0 K floor of a real surface."""
import numpy as np

from src.voxel.materials import AMBIENT, STONE, WOOD
from src.voxel.sim import World


def test_an_unsupported_hot_wood_cell_drops_one_voxel_with_its_skin():
    w = World(8, 8, 10)
    w.open_sky = False
    w.fill(0, 8, 0, 8, 0, 1, STONE)
    at, below = (4, 4, 5), (4, 4, 4)
    w.fill(4, 5, 4, 5, 5, 6, WOOD)
    C = float(w.heat_capacity()[at])
    w.E[at] = 600.0 * C                                # hot: 600 K above ambient
    sk = w._skin_field()
    sk[at] = np.float32(-400.0)                        # a fast-cooled surface
    w.fl[:] = 0
    for _ in range(40):                                # gravity builds the speed: wait for the first voxel
        w._law_support()
        if w.mat[at] == 0:
            break
    assert w.mat[at] == 0 and w.mat[below] == WOOD, "it fell exactly one voxel"
    assert w.skin[below] == np.float32(-400.0), "the skin landed with the matter"
    assert w.skin[at] == 0.0, "and the vacated cell keeps none"
    solid = w.mat != 0
    T = AMBIENT + w.E / w.heat_capacity() + w.skin
    assert T[solid].min() > -273.15


def test_soot_pass_and_layers_do_not_see_a_sub_zero_k_surface_after_a_fall():
    w = World(8, 8, 10)
    w.open_sky = False
    w.fill(0, 8, 0, 8, 0, 1, STONE)
    w.fill(4, 5, 4, 5, 5, 6, WOOD)
    w.E[4, 4, 5] = 600.0 * float(w.heat_capacity()[4, 4, 5])
    w._skin_field()[4, 4, 5] = np.float32(-400.0)
    with np.errstate(invalid="raise"):
        for _ in range(6):
            w.step()
    solid = w.mat != 0
    assert (AMBIENT + w.E / w.heat_capacity() + w.skin)[solid].min() > -273.15
