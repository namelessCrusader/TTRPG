"""E10c: THE SCENES THAT WROTE THE ARRAYS BY HAND, UNDER THE LAZY AUDIT AND THE PER-WRITER ENERGY SCOPES.

Four slow tests failed under `MARK1_AUDIT_LAZY=1` (found 2026-12-06, pre-existing since the performance slices 3-7,
because T2 had never run audited): the tin and forge scenes and the hand on the cold end drive thermostat blocks
through `tests/test_realism_heat._heat_only`, which writes E cell by cell the way `World.step` does, but did not
report the cell the way `step` does (`bricks.touch_index`); the crown scene (`tests/test_bonds._hinge`) cut the tree
with `w.mat[...] = AIR` and did not report the box. A writer that does not report is what the audit exists to
find: the lazy gate then says "nothing is unsettled" (or "matter has not moved") while the full scan finds it.
The writers were the scene helpers, not the engine: this file runs a short version of each scene under the audit,
so a helper that stops reporting fails in the normal suite, and runs the heat scenes with every law in an E scope
(`writer_audit.install_scopes`, family "E") to show the engine writers they drive report their own cells.
"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import writer_audit as WA                            # noqa: E402
from src.voxel import lazyaudit                      # noqa: E402
from src.voxel.materials import IRON, LEAD, STONE, TIN, WOOD, TICK_S   # noqa: E402
from src.voxel.sim import World                      # noqa: E402
from test_brick_energy_audit import _scoped          # noqa: E402


def _tin():
    from test_realism_heat import _heat_only
    w = World(7, 7, 7, voxel_cm=5)
    w.fill(0, 7, 0, 7, 0, 1, STONE)
    w.fill(2, 5, 2, 5, 1, 4, STONE)
    w.thermostats = [(x, y, z, 600.0) for x in range(2, 5) for y in range(2, 5) for z in range(1, 4)
                     if (x, y, z) != (3, 3, 2)]
    w.fill(3, 4, 3, 4, 2, 3, TIN)
    _heat_only(w, 120)


def _forge():
    from test_realism_heat import _bed, _heat_only
    w = World(7, 7, 7, voxel_cm=5)
    w.fill(0, 7, 0, 7, 0, 1, STONE)
    _bed(w, 2, 5, 2, 5, 1, 4, 850.0)
    w.thermostats = [t for t in w.thermostats if t[:3] != (3, 3, 2)]
    w.fill(3, 4, 3, 4, 2, 3, LEAD)
    _heat_only(w, 120)


def _hand():
    from test_realism_heat import _heat_only
    w = World(18, 5, 5, voxel_cm=5)
    w.fill(0, 18, 0, 5, 0, 1, STONE)
    w.fill(2, 14, 2, 3, 2, 3, IRON)
    w.thermostats = [(2, 2, 2, 1100.0)]
    _heat_only(w, 120)
    w = World(5, 5, 9, voxel_cm=5)
    w.fill(0, 5, 0, 5, 0, 1, STONE)
    w.fill(2, 3, 2, 3, 1, 7, WOOD)
    w.thermostats = [(2, 2, 6, 250.0)]
    _heat_only(w, 120)


def _crown():
    from test_bonds import _hinge
    _hinge(False, steps=17)                          # the first cut of the axe is at step 15


SCENES = {"tin_over_embers": _tin, "forge_lead": _forge, "hand_on_the_cold_end": _hand, "crown_dry": _crown}


@pytest.mark.parametrize("scene", sorted(SCENES))
def test_the_hand_written_scenes_agree_with_a_full_scan_under_the_lazy_audit(scene, monkeypatch):
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    seen = dict(lazyaudit.COUNTS)
    SCENES[scene]()                                  # a LazyMismatch is raised from inside
    assert sum(lazyaudit.COUNTS.values()) > sum(seen.values()), "the audit never ran: this proves nothing"


@pytest.mark.parametrize("scene", ["tin_over_embers", "forge_lead", "hand_on_the_cold_end"])
def test_the_laws_the_heat_scenes_drive_report_the_cells_they_changed_in_E(scene, monkeypatch):
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    WA.install_scopes(monkeypatch, _scoped, "E")
    SCENES[scene]()                                  # a WriterAuditError is raised from inside
    assert sum(r[1] for r in WA.RESULT.values()) > 0, "no scope saw E change: this proves nothing"


@pytest.mark.parametrize("scene", sorted(SCENES))
def test_the_matter_writers_the_scenes_drive_report_their_own_bricks(scene, monkeypatch):
    monkeypatch.setenv("MARK1_AUDIT_LAZY", "1")
    WA.install(monkeypatch)                          # every matter writer of the per-writer audit, in a scope
    SCENES[scene]()                                  # a WriterAuditError is raised from inside
    assert WA.RESULT, "no writer ran: this proves nothing"
