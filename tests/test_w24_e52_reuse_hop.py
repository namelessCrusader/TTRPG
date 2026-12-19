"""w24/e52 (E52 part 2): a hop shorter than two probe periods is jumped when the last probe's proof still holds.

Before: advance() asked the room only while MORE than two periods (1,204 ticks) were left and jumped only a hop of two periods or more,
so the stretch before a watchpoint nearer than that (a need about to be felt: the fold stops at 80 percent of the way, and the last 20
percent of a long wait is under two periods) and the tail of every turn were stepped whole, a real tick at a time, whether or not the proof
of the last probe, which costs a digest and no ticks, held. Now a hop of REUSE_HOP_MIN ticks or more is jumped on a proof that holds; with no
proof the old behaviour stays (the event is stepped to and past: a probe would cost its period).

Each test says the mutation it must catch.
"""
from src.voxel import quiet as Q
from src.voxel import slowtime as ST
from tests.test_e41_awake_wait_fold import _awake_room

PERIOD = Q.period()
SPAN = 900                       # under two periods (1,200), over REUSE_HOP_MIN


def test_the_constant_sits_between_a_jumps_cost_and_two_periods():
    assert 100 <= ST.REUSE_HOP_MIN < 2 * PERIOD


def test_a_short_advance_on_a_held_proof_is_jumped_not_stepped():
    """MUTATION: the old gate (`left > 2 * PERIOD + 4`, a hop under two periods always stepped): 900 ticks stepped."""
    w, p = _awake_room()
    s = w.slow
    assert Q.quiet(w, 1, probe_=True, sched=s).ok and s.proof is not None
    t0, hits = w.tick, s.proof_hits
    rep = ST.advance(w, SPAN, approx=True, sched=s, max_fine_ticks=SPAN)
    assert w.tick == t0 + SPAN
    assert rep.jumped >= SPAN - 20 and rep.stepped <= 20, (rep.jumped, rep.stepped, rep.halted_by)
    assert s.proof_hits > hits, "the jump was taken on the proof of the last probe, not on a new one"


def test_a_short_advance_with_no_proof_is_still_stepped_not_probed():
    """MUTATION: a probe started for a hop too short to pay for it (it would step a whole period before the jump)."""
    w, p = _awake_room()
    s = w.slow
    assert s.proof is None
    t0 = w.tick
    rep = ST.advance(w, SPAN, approx=True, sched=s, max_fine_ticks=SPAN)
    assert w.tick == t0 + SPAN
    assert rep.jumped == 0 and rep.stepped == SPAN, (rep.jumped, rep.stepped)
    assert s.proof is None


def test_a_hop_under_the_minimum_is_stepped_even_on_a_held_proof():
    w, p = _awake_room()
    s = w.slow
    assert Q.quiet(w, 1, probe_=True, sched=s).ok
    n = ST.REUSE_HOP_MIN // 2
    rep = ST.advance(w, n, approx=True, sched=s, max_fine_ticks=n)
    assert rep.jumped == 0 and rep.stepped == n


def test_a_fold_that_starts_before_a_decision_boundary_never_crosses_it_and_one_after_it_is_the_next_waits():
    """tests/test_e41_awake_wait_fold.py::test_P_a_fold_never_crosses_a_decision_boundary asserts the margin for EVERY jump of the advance, and
    now a 398-tick hop after the boundary (12,002 to 12,400, inside the NEXT wait, on the proof the new wait leaves) is a jump too. The property
    is the same one with the carve-out the need test of that file already makes ("a fold after it is the next wait's")."""
    w, p = _awake_room()
    end = p["job"].state["steps"][p["job"].state["i"]]["ends"]
    start = w.tick
    rep = ST.advance(w, (end - start) + 400, approx=True, sched=w.slow, max_fine_ticks=2000)
    assert rep.jumped > 0.3 * (end - start)
    for before, k, _owned in rep.jumps:
        if before < end:
            assert before + k <= end - 2, (before, k, end)         # the margin of two ticks the jump always keeps
    assert [e for e in w.policy.backend.job_events if e.phase == "start"][1].t >= end
