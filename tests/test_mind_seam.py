"""The chooser seam (src/mind/seam.py): the typed menu reaches a chooser by its own
path; DecisionRequest is not widened; Rules through the seam picks as Rules does."""
import dataclasses
import json
import ast
from pathlib import Path

import pytest

from src.mind.api import Decision, DecisionRequest, Menu, Option, Ref, SelfState
from src.mind.choosers import Rules
from src.mind.loop import Mind, MindConfig, run
from src.mind.seam import Blind, Seam, Seen
from src.rooms import RoomsBackend
from src.rooms.__main__ import SETTING


def _menu():
    a = Option("drink", {"target": Ref("thing", "w1", "the well")}, "drink from the well", "body", 3, features={"need": 0.8})
    b = Option("wait", {}, "wait", "idle", 1)
    return Menu((a, b), (), (a, b), (), (0.2, 0.1), (0.2, 0.1), (0.0, 0.0))


def _req(m, rid="r1"):
    return DecisionRequest(rid, "Ann", "idle", "s", "q", tuple(o.text for o in m.options), tuple(o.group for o in m.options),
                           m.prior, m.prior_avg, m.habit)


class Spy:
    name = "spy"

    def decide(self, req, seen):
        self.got = seen
        return Decision(req.id, 1, self.name)


def test_the_request_is_not_widened():
    assert [f.name for f in dataclasses.fields(DecisionRequest)] == [
        "id", "who", "reason", "situation", "question", "options", "groups", "prior", "prior_avg", "habit"]


def test_seam_hands_the_typed_menu_and_body_and_returns_the_pick():
    m, spy = _menu(), Spy()
    s = Seam(spy)
    s.see("r1", Seen(m, SelfState("Ann"), {"thirst": 0.7}))
    s.submit(_req(m))
    d = s.poll("r1")
    assert d.pick == 1 and d.request == "r1" and s.poll("r1") is None
    assert spy.got.menu is m and spy.got.need("thirst") == 0.7 and spy.got.need("hunger", 0.0) == 0.0


def test_unseen_or_wrong_menu_is_an_error_not_a_fallback():
    m = _menu()
    s = Seam(Spy())
    with pytest.raises(RuntimeError):
        s.submit(_req(m))
    s.see("r1", Seen(m, SelfState("Ann")))
    other = dataclasses.replace(_req(m), options=("x", "y"))
    with pytest.raises(ValueError):
        s.submit(other)


def test_blind_rules_through_the_seam_equals_rules():
    m = _menu()
    plain, seam = Rules(seed=3), Seam(Blind(Rules(seed=3)))
    for i in range(5):
        r = _req(m, f"r{i}")
        plain.submit(r)
        seam.see(r.id, Seen(m, SelfState("Ann")))
        seam.submit(r)
        assert seam.poll(r.id) == plain.poll(r.id)


def test_the_rooms_nights_through_the_seam_are_the_rules_nights():
    rows = []
    for npc in (None, Seam(Blind(Rules(2)))):
        b = RoomsBackend(2, 120)
        mind = Mind(MindConfig(seed=2, setting=SETTING), npc=npc)
        run(b, mind, 120)
        rows.append(json.dumps(mind.rows, sort_keys=True))
    assert rows[0] == rows[1] and len(json.loads(rows[0])) > 5


def test_src_mind_imports_no_lab_code():
    for f in Path("src/mind").glob("*.py"):
        for n in ast.walk(ast.parse(f.read_text())):
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []
            assert not any(x.split(".")[0] == "lab" for x in mods), f
