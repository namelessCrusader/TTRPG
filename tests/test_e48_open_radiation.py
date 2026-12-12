"""E48: THE FOLD'S BOUNDARY SHED IN A ROOM THAT IS NOT SEALED (reply 19 Q1, build map E48).

THE FINDING (measured on the MVP-1 room, seed 10, rules arm, one 300 s turn from the same checkpoint, 12,000 real ticks against
the fold): the fold shed 99.5 kJ (97 percent) LESS than the ticks and kept +92 kJ more in the room, 330 W, three bodies' radiation.
The room has a door gap at the floor, so `shutroom.room_of` says "not sealed" and the OLD law stays: the lattice radiates every
surface that looks onto gas to the fixed 20 C world and that heat LEAVES the world (`shed`). The ticks did that for the bodies'
surface cells (335 W of the 343 W the turn shed); the night skip (`bodyheat.bh_skip`) handed the body's radiation to the room's AIR
(only a sealed room's star routed it to the walls). Walls, roof, floor and the outside strip agree already (fold 3.2 kJ, ticks 3.7 kJ).

THE LAW NOW: with no shut room the skip asks the lattice's own radiation seam for the body's cells, before and after the step, and
books that (times the ticks of the step) to `shed`; the rest of the body's sensible heat warms the air. The body gave the room its
whole sensible heat, so every joule is booked once and only the split moved.

WHAT STAYS OPEN (the xfail below, measured, not hidden): the mean air of the fold is still off by 0.4 to 0.8 K per turn
because the compact body law and the lattice's tick law do not agree on the body's total sensible output at the same state
(the compact law radiates 44.7 W of the sleeper's 79 W sensible; the lattice's seam radiates 104 W alone). That is a body-law
reconciliation (E50 in the report), not a boundary term.
"""
import numpy as np
import pytest

from src.voxel import shutroom as SR
from src.voxel import slowtime as ST
from src.voxel import twinharness as H
from src.voxel.bodyheat import BodyHeatMixin
from src.voxel.materials import AIR, TICK_S
from src.voxel.scenes_slow import scene_inn_body

K = 3


def _open_inn(n_sleepers=1, settle=40):
    """The inn scene with a doorway through the wall to the lattice edge: gas leaves the room, so it is no shut room and the
    lattice's old radiation law (every surface to the fixed 20 C world) is the law."""
    w, _ps = scene_inn_body(nx=24, ny=20, nz=32, wall=K, n_sleepers=n_sleepers, settle=settle)
    w.fill(0, K, K + 8, K + 12, K, K + 8, AIR)
    w.step()
    assert SR.room_of(w) is None
    return w


def _facts(air_k=0.05):
    return [H.Fact("shed_J", lambda w: float(w.shed), "change", 0.01, 0.0),
            H.Fact("air_rise_K", lambda w: w.airsink.mean_temp(), "change", 0.0, air_k)]


def _jump(w, n):
    ST.advance(w, n, approx=True, sched=w.slow, max_fine_ticks=3000)


def test_the_skips_radiation_seam_is_the_tick_laws_for_the_bodys_cells():
    """`_bh_lattice_rad` (the box of the body) is exactly what the whole-world seam takes from the body's cells."""
    w = _open_inn()
    h = w.persons[0]["heat"]
    u = w._surfaces(tuple(slice(0, n) for n in w.shape))
    sc, _fc = w._mix_window(tuple(slice(0, n) for n in w.shape))
    from src.voxel.heat import _mix_pick
    eps = w._eps_over(_mix_pick(w.mixes, "eps", w._emiss_table()[u.mat], sc), tuple(slice(0, n) for n in w.shape))
    whole = w._env_radiation(u, eps, tuple(slice(0, n) for n in w.shape))
    want = float(whole[tuple(np.asarray(h["cells"]).T)].sum(dtype=np.float64))
    assert want > 0.0
    assert abs(w._bh_lattice_rad(h) - want) <= 1e-9 * want


def test_E48_the_night_skip_books_the_radiation_to_shed_and_every_joule_once():
    """Same body, same step: the old split (all of the sensible heat to the air) and the new one differ only in where the
    radiated joules are booked. The world's total (it holds `shed`) + the vapour's latent heat is the same to the joule."""
    def run(old):
        w = _open_inn()
        if old:
            w._bh_lattice_rad = lambda h: 0.0          # the old split: the seam is never asked
        for _ in range(int(20.0 / TICK_S)):
            w.step()
        w.bh_skip(w.persons[0], 45.0)
        w.airsink.flush()
        return w, w.total_energy() + w.airsink.latent_J         # total_energy already holds `shed`
    w_new, tot_new = run(old=False)
    w_old, tot_old = run(old=True)
    assert abs(tot_new - tot_old) < 1e-6 * max(abs(tot_old), 1.0) + 1e-3, (tot_new, tot_old)
    assert float(w_new.shed) - float(w_old.shed) > 1000.0           # 45 s of a sleeper's radiation went to the world


def test_E48_the_fold_sheds_what_the_ticks_shed_in_a_room_with_a_door_gap():
    """THE TWIN CHECK (fold against real ticks from the same state, 45 s): the boundary shed within 1 percent of the run's heat flow.
    Before the fix the fold shed 66 percent less (1,684 J against 5,006 J)."""
    rep = H.compare("open inn, 1 sleeper, 45 s", _open_inn, int(45.0 / TICK_S), _jump, _facts()[:1], grade=H.APPROX)
    print("\n" + rep.table())
    rep.assert_ok()
    row = {r.name: r for r in rep.rows}["shed_J"]
    assert row.full > 1000.0 and abs(row.coarse / row.full - 1.0) < 0.01


@pytest.mark.xfail(strict=True, reason="E48 open item (E50): the compact body law and the lattice's tick law split a sleeper's sensible "
                   "heat differently (radiation 44.7 W of 79 W against the lattice seam's 104 W), so the fold's mean air is 0.4 to 0.8 K off a "
                   "300 s turn (MVP-1 room from a fold checkpoint: -0.47 K; this inn: -0.44 K fresh, -0.77 K settled 900 s). The boundary "
                   "terms are closed; the target 0.05 K stays here until the body law is reconciled")
def test_E48_the_folds_mean_air_is_within_005_K_of_the_ticks_over_a_turn():
    rep = H.compare("open inn air, 1 sleeper, 45 s", _open_inn, int(45.0 / TICK_S), _jump, _facts()[1:], grade=H.APPROX)
    print("\n" + rep.table())
    rep.assert_ok()


def test_the_sealed_rooms_star_path_is_untouched():
    """A sealed room keeps routing the body's radiation to the walls it sees (the star): the skip never asks the open-world seam."""
    w, _ = scene_inn_body(nx=24, ny=20, nz=32, wall=K, n_sleepers=1, settle=40)
    assert SR.room_of(w) is not None
    asked = []
    real = BodyHeatMixin._bh_lattice_rad
    BodyHeatMixin._bh_lattice_rad = lambda self, h: asked.append(1) or 0.0
    try:
        w.bh_skip(w.persons[0], 20.0)
    finally:
        BodyHeatMixin._bh_lattice_rad = real
    assert not asked
