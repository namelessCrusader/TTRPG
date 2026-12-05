"""The chooser seam: how a chooser that reads typed values sits behind the
chooser interface (docs/mvp1-plan.md, sections 4 and 7, slice 2).

A `Chooser` (api.py) gets a `DecisionRequest`: texts and rule scores. That
stays as it is. A learner needs the typed `Menu` (each `Option.features`) and
the `SelfState`, and the numbers of the body. They must not go into the
request, because a model chooser must not get numbers it should not see. So
the loop hands them to the chooser on a SECOND, separate path:

    chooser.see(request_id, Seen(menu, state, body))      then
    chooser.submit(request)                                 as for any chooser

`Seam` is that kind of chooser. It wraps a `TypedChooser` (an object with
`decide(req, seen) -> Decision`) and checks that what it saw is the menu the
request was made from. A `Blind` wraps a plain chooser (Rules) and drops what
was seen: through the seam, it picks exactly as the plain chooser does.

RULES. This module uses only src.mind. It imports no backend and no `lab`
code. `lab/mindL` writes a TypedChooser and imports this module, never the
other way. Nothing here calls a model.
"""
from __future__ import annotations

from dataclasses import dataclass

from .api import Decision, DecisionRequest, Menu, SelfState, _Frozen


@dataclass(frozen=True)
class Seen(_Frozen):
    """What a typed chooser sees besides the request: the menu the request
    was made from (`menu.options` are in the request's order), the character's
    state, and `body`: (name, number) pairs of the body's own measures, sorted
    by name ("hunger", "thirst", "dep_thirst", ...). A backend that has no
    numbers gives none (`body = ()`)."""
    menu: Menu
    state: SelfState
    body: tuple[tuple[str, float], ...] = ()

    def need(self, name, default=None):
        return next((float(v) for k, v in self.body if k == name), default)


class Blind:
    """A plain chooser as a typed one: `seen` is dropped."""

    def __init__(self, chooser):
        self.chooser, self.name = chooser, chooser.name

    def decide(self, req: DecisionRequest, seen: Seen) -> Decision:
        self.chooser.submit(req)
        return self.chooser.poll(req.id, block=True)

    def average(self, req):
        return self.chooser.average(req) if hasattr(self.chooser, "average") else None


class Seam:
    """A `Chooser` made from a typed chooser. Synchronous. `see` must come
    before `submit` of the same request, once; a request that was not seen is
    an error, never a silent fallback."""
    remote = False
    informed = True

    def __init__(self, typed):
        self.typed, self.name = typed, typed.name
        self._seen, self._done = {}, {}

    def see(self, req_id: str, seen: Seen) -> None:
        if req_id in self._seen:
            raise ValueError(f"{self.name}: request {req_id} was seen already")
        self._seen[req_id] = seen

    def submit(self, req: DecisionRequest) -> None:
        seen = self._seen.pop(req.id, None)
        if seen is None:
            raise RuntimeError(f"{self.name}: request {req.id} was not seen (this chooser needs the typed menu)")
        if tuple(o.text for o in seen.menu.options) != req.options:
            raise ValueError(f"{self.name}: what was seen is not the menu of request {req.id}")
        if req.id in self._done:
            raise ValueError(f"{self.name}: request {req.id} was submitted already")
        d = self.typed.decide(req, seen)
        if d.request != req.id:
            raise ValueError(f"{self.name}: the decision is for request {d.request}, not {req.id}")
        self._done[req.id] = d

    def poll(self, req_id, block=True):
        return self._done.pop(req_id, None)

    def average(self, req):
        f = getattr(self.typed, "average", None)
        return f(req) if f else None
