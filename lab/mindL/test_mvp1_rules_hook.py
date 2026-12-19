"""w24/e52: the rules arm's pick record (RulesLog, N27) and the runner's work paths (MARK1_WORK). Pure lab code, no world.

    PYTHONHASHSEED=0 PYTHONPATH=. python3 -m pytest -q lab/mindL/test_mvp1_rules_hook.py
"""
from __future__ import annotations

import importlib
import os
import types

from lab.mindL import mvp1_run as RUN
from src.mind.api import Decision


class _Rules:
    name = "rules"

    def __init__(self):
        self.out = {}

    def submit(self, req):
        self.out[req.id] = Decision(req.id, 1, "rules", (0.25, 0.75))

    def poll(self, rid, block=True):
        return self.out.pop(rid)

    def average(self, req):
        return None


def _seen(keys):
    return types.SimpleNamespace(menu=types.SimpleNamespace(options=[types.SimpleNamespace(key=k) for k in keys]))


def test_the_hook_logs_a_pick_row_in_the_households_form_and_returns_the_decision_untouched():
    inner = _Rules()
    h = RUN.RulesLog(inner, lambda: 12345)
    req = types.SimpleNamespace(id="r1", who="0")
    d = h.decide(req, _seen(["wait|x", "drink|jug"]))
    assert d == Decision("r1", 1, "rules", (0.25, 0.75))
    assert h.log == [dict(kind="pick", request="r1", who="0", key="drink|jug", pick=1, p=0.75, t=12345)]
    assert h.rules_only and h.agents == {}
    assert h.finish("0") is None and h.drop("0") is None and h.night_end() is None


def test_a_driver_that_counts_the_household_log_counts_the_rules_arms_picks():
    h = RUN.RulesLog(_Rules(), lambda: 0)
    for i in range(3):
        h.decide(types.SimpleNamespace(id=f"r{i}", who="0"), _seen(["wait|x", "drink|jug"]))
    import collections
    pk = collections.Counter(e["key"].split("|")[0] for e in h.log if e.get("kind") == "pick")
    assert pk == {"drink": 3}


def test_weights_stay_none_for_a_run_whose_household_is_the_rules_hook():
    run = RUN.Run(10, "rules", 288)
    run.household = RUN.RulesLog(_Rules(), lambda: 0)
    assert run.weights() is None


def test_the_work_paths_follow_MARK1_WORK_and_default_to_the_cache_folder():
    home = os.path.expanduser("~/.cache/mark1-build")
    old = os.environ.pop("MARK1_WORK", None)
    try:
        m = importlib.reload(RUN)
        assert str(m.SCR) == home + "/mvp1" and str(m.B3U_CH) == home + "/mindL6/B3U/childhoods" and m.CAP_SH == home + "/cap.sh"
        os.environ["MARK1_WORK"] = "/x/work"
        m = importlib.reload(RUN)
        assert str(m.SCR) == "/x/work/mvp1" and str(m.B3U_CH) == "/x/work/mindL6/B3U/childhoods" and m.CAP_SH == "/x/work/cap.sh"
    finally:
        os.environ.pop("MARK1_WORK", None)
        if old is not None:
            os.environ["MARK1_WORK"] = old
        importlib.reload(RUN)
