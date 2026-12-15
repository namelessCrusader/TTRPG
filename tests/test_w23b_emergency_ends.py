"""w23b/diag: a commitment with nothing to carry ends with the decision (will.py, end of _carry_out).

The rules arm's seed-10 day stepped 44 of its 243 smoke turns whole (12,000 ticks each, the room quiet): a body that heard an
alarm and shouted had `emergency` set by the percept and nothing to clear it (no goal: no arrival, no give-up); it then only
waited, but the fold refused it for good ("an emergency, a fall or a drag") and its gaze stayed frozen on the facing.
REAL CASE: lab/mindL seed 10 rules arm, body C at tick 1,968,000 (checkpoint of turn 163): emergency True, job a wait, goal None.
[F] a fact of the wiring."""
import pytest

from tests.test_e41_awake_wait_fold import _awake_room
from src.voxel import slowtwins as TW


def _decide(w, p, picks, percept="hears_alarm"):
    cells, _sl = w._person_cells(p)
    w._carry_out(p, picks, percept, cells, None)


def test_F_an_alarm_that_leaves_no_goal_does_not_commit_the_body_for_good():
    w, p = _awake_room()
    assert TW.idle_wait(w, p) == (True, "")
    _decide(w, p, {"mouth": {"verb": "say", "line": "Fire!", "voice": None}})
    assert not p.get("emergency")
    assert TW.idle_wait(w, p)[0] is True, TW.idle_wait(w, p)


def test_F_a_stay_put_after_a_percept_does_not_commit_the_body_for_good():
    w, p = _awake_room()
    _decide(w, p, {"legs": {"verb": "stay", "key": "stay", "tag": "stay"}})
    assert p["goal"] is None and not p.get("emergency")


def test_F_a_decision_with_a_goal_still_commits_the_body_until_the_goal_ends():
    w, p = _awake_room()
    _decide(w, p, {"legs": {"verb": "go", "goal": (5, 5), "route": [], "tag": "x", "key": "go [x]", "mid": False}})
    assert p["goal"] is not None and p["emergency"] is True


def test_F_the_latch_law_is_as_it_was():
    w, p = _awake_room()
    w.attention = "latch"
    _decide(w, p, {"mouth": {"verb": "say", "line": "Fire!", "voice": None}})
    assert p["emergency"] is True
