"""STORES: a vessel or a stock in the world, and the one act that takes from it into a mouth
(wave 16, E35 and E37; docs/mvp1-room-spec.md R1, R3).

WHAT IT IS. A store is a finite matter record that stands at a cell of the world: a jug of
water (a `vessel.py` cup-scale record whose layers own the water, its grams and its heat
above 20 C) or a stock of a food (a number of grams of one `digestion.FOOD_ROWS` food). The
store owns its matter; nothing else does, so the world's books can count it
(`stores_owned`, added to `total_energy` for its heat, and read by the mass books).

THE ACT (`store_consume`). One act, one law, from the store to a body's gut: the mouthful is
taken from the store (`vessel.take_top`, or the stock's grams) and put in the stomach by the
call the body already has (`World.drink`, `World.eat`, bodyheat.py), in the same tick. Grams
and joules move exactly:
  * grams: what the store loses is what `digestion.ingest` is handed (and so what
    `digestion.stores_g` gains); a store that has less than a mouthful gives what is there,
    and a store that has nothing REFUSES (the event says "empty" and nothing moves);
  * the heat of the water above 20 C (it may be cold or warm) goes into the body's heat pool
    (`T_pool`), so the pool warms or cools by exactly what the water carried;
  * the chemical energy of a food keeps the engine's contract (`World.eat`): it is the named
    injection "food", and the stock's own ledger holds grams and heat only.
Nothing here decides that a body should drink: that is a mind's choice, offered as a row of
the MOUTH's menu (`store_rows`) when a store is within an arm's reach.

NUMBERS. A mouthful of drink and of food are (u) choices, one swallow-sequence sized: a cup
(250 ml, the usual cup of the energetics tables) and a bite-sequence of bread (50 g). A
store of other contents (oil, brine) is not drinkable here (`DRINKABLE`: only species named
in it), a stated softness: no taste or toxin law exists yet.

A world with no store is the old world bit for bit: `stores` is None, every hook starts there.
"""
import math

from . import digestion as DG, vessel as VS

DRINK_ML = 250.0                # (u) one drink of a cup, ml
EAT_G = 50.0                    # (u) one helping of bread, g
DRINKABLE = frozenset({"water"})     # (u) species of a layer a body will drink


class StoresMixin:
    """Part of BodyWorld's bases: a world whose bodies are heat engines is the world where a
    drink and a meal have a body to go into."""

    stores = None               # None until the first store is added: the gate

    # ------------------------------------------------------------ building
    def add_store(self, kind, cell, name, vessel=None, food=None, grams=0.0, cook=None):
        """A store at `cell` (x, y, z): kind "water" with a `vessel` record, or kind "food"
        with `food` (a digestion.FOOD_ROWS name) and `grams`. Returns its id. A store is
        declared by a scene or an act, never inferred."""
        if kind not in ("water", "food"):
            raise ValueError(f"a store is water or food, not {kind!r}")
        if kind == "water" and vessel is None:
            raise ValueError("a water store needs a vessel record")
        if kind == "food" and (food not in DG.FOOD_ROWS or grams < 0):
            raise ValueError(f"a food store needs a known food and grams >= 0, not {food!r} {grams!r}")
        if self.stores is None:
            self.stores = {}
        sid = max(self.stores, default=-1) + 1
        self.stores[sid] = {"sid": sid, "kind": kind, "name": str(name),
                            "cell": tuple(int(c) for c in cell), "vessel": vessel,
                            "food": food, "g": float(grams), "cook": cook}
        return sid

    # ------------------------------------------------------------ what is in one
    def store_grams(self, s):
        """Grams the store holds now (water: the layers' grams; a stock: its grams)."""
        if s["kind"] == "water":
            return math.fsum(VS.layer_grams(l) for l in s["vessel"]["layers"])
        return float(s["g"])

    def store_has(self, s):
        """Is there a mouthful to take: a drinkable top layer with water in it, or food."""
        if s["kind"] == "water":
            ls = s["vessel"]["layers"]
            return bool(ls) and VS.layer_ml(ls[-1]) > 0.0 and set(ls[-1]["sp"]) <= DRINKABLE
        return s["g"] > 0.0

    def stores_owned(self):
        """What the stores own: {"g": grams, "J": heat above 20 C, J}. Exact zeros when there
        is none. `total_energy` adds the J."""
        if not self.stores:
            return {"g": 0.0, "J": 0.0}
        g = math.fsum(self.store_grams(s) for s in self.stores.values())
        J = math.fsum(VS.owned(s["vessel"])["J"] for s in self.stores.values() if s["kind"] == "water")
        return {"g": g, "J": J}

    def stores_owned_E(self):
        return self.stores_owned()["J"]

    # ------------------------------------------------------------ in reach
    def _store_reach(self, p, s, cells):
        """Is the store within the arm of body `p` (centre of its cell to its surface)?"""
        if cells is None or not len(cells):
            return False
        R = max(int(round(self._reach_of(p) / max(0.1 * self.scale, 1e-9))), 1)
        return bool(self._in_reach(cells, [s["cell"]], R))

    def store_rows(self, p, cells):
        """The rows of the MOUTH's menu for the stores in reach of `p`: a drink of each water
        store that has water, a helping of each food store that has food. Never a word of
        whether the body is thirsty or hungry: that is the mind's business. Only facts filter
        (a body that is out, or has no heat record, has no mouth that works)."""
        if not self.stores or not p["alive"] or not p["awake"] or p.get("heat") is None:
            return []
        out = []
        for sid, s in sorted(self.stores.items()):
            if not self.store_has(s) or not self._store_reach(p, s, cells):
                continue
            verb = "drink" if s["kind"] == "water" else "eat"
            away = round(float(math.dist(s["cell"][:2], (float(cells[:, 0].mean()),
                                                         float(cells[:, 1].mean())))) * 0.1 * self.scale, 4)
            out.append({"key": f"{verb} from {s['name']}" if verb == "drink" else f"eat from {s['name']}",
                        "tag": verb, "verb": verb, "sid": sid, "away": away})
        return out

    # ------------------------------------------------------------ the act
    def store_consume(self, p, sid):
        """THE ACT: body `p` takes one mouthful from store `sid` into its stomach. Returns
        (result, grams): "drank" or "ate" with the grams moved, or "empty" / "far" / "out"
        with 0.0 and nothing moved. The event of the act is on the record either way."""
        s = (self.stores or {}).get(sid)
        verb = "drinks" if s is not None and s["kind"] == "water" else "eats"
        res, grams = "empty", 0.0
        if s is None or not p["alive"] or p.get("heat") is None or not p["awake"]:
            res = "out"
        elif not self._store_reach(p, s, self._person_cells_of(p)):
            res = "far"
        elif self.store_has(s):
            grams = self._store_to_mouth(p, s)
            res = "drank" if s["kind"] == "water" else "ate"
        self.emit(verb, actor=p["pid"], target=("store", sid), result=res,
                  text=f"{p['name']} {res if res in ('drank', 'ate') else 'could not take anything from'}"
                       f" {s['name'] if s else 'a store'}",
                  data=(("g", grams),), to=p, site="stores:consume")
        return res, grams

    def _store_to_mouth(self, p, s):
        """The matter and heat step: store -> body, exactly. Returns the grams moved."""
        h = p["heat"]
        if s["kind"] == "water":
            frags = VS.take_top(s["vessel"], DRINK_ML)
            grams = math.fsum(VS.layer_grams(f) for f in frags)
            J = math.fsum(VS.layer_J(f) for f in frags)
            self.drink(p, grams)                     # DG.food("water", grams): grams in, no chemistry
            h["T_pool"] = float(h["T_pool"]) + J / h["C_pool"]   # the heat the water carried
            return grams
        g = min(EAT_G, s["g"])
        rest = s["g"] - g if g < s["g"] else 0.0     # (the whole of what is left leaves exactly)
        rec = DG.food(s["food"], g, cook=s["cook"])
        s["g"] = rest
        return self.eat(p, rec)
