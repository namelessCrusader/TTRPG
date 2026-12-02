"""THE CONVERGENCE HARNESS (wave 15 batch 3, lane 3f; audit F2, owner EA6).

Question: when the tick is halved (dt/2) or the cell is halved (dx/2), how far do the FACTS of a case move?
A fact is what the case is about (golden.py FACT GOLDENS: ignition time, flame height, peak and core
temperature, mass and energy closure, death or survival, the time to an event). A fact that moves a lot when
only the numerics are refined is either numerical noise the model must live with, or a hidden constant that
does not scale (a per-tick stride, a 5 cm cell written as a number). Both are findings.

    python3 tools/converge.py run    --tick-s 0.025  --scale 1 --out base.json   [--only A,B]
    python3 tools/converge.py run    --tick-s 0.0125 --scale 2 --out half.json   [--only A,B]
    python3 tools/converge.py dx     --out dx.json                 # cell halved, on scenes built in metres
    python3 tools/converge.py report base.json half.json [dx.json] [--write tools/golden_spread.json]
    python3 tools/converge.py hidden [--json]                      # every hidden copy of the tick and the cell

`run` applies TICK_S BEFORE the sim is imported (every `from .materials import TICK_S` and every constant the
policy derives from it at import then reads the new value), runs each golden case that follows the tick count
(`scalable`: scenes, proof cases, harvest) for scale times as many ticks (the same simulated time), and reads
the facts with golden.py. Cases with a bespoke loop are listed as not run. The tick-count gates that are not
derived from TICK_S (bodyheat.BODY_PERIOD, heat.RAD_EVERY, ...) are NOT rescaled: they are part of what is
measured, and `hidden` lists them.

THE TOLERANCE of a fact golden is set from this spread (golden.py `facts record --spread FILE`).

THE TWO CONSTANTS. TICK_S lives in materials.py; the voxel edge is `0.1 * world.scale` metres (scale =
voxel_cm / 10). The one reader for both is `tick_s()` and `vox_m(world)` below, and `hidden()` is the list of the
copies that read neither. Run it under the test lock and the memory cap, like every heavy run.

Marks: (d) design choice, (u) unverified.
"""
import ast
import json
import os
import sys
import time

if os.environ.get("PYTHONHASHSEED") != "0":              # the golden hasher's seed: set sets iterate the same
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.realpath(os.environ.get("MARK1_REPO", os.path.dirname(HERE)))
sys.path.insert(0, REPO)

TICK_COPIES = (("climate", "TICK_S"), ("slowforms", "TICK_S"), ("bodyheat", "TICK_S_DEFAULT"))


def tick_s():
    """THE tick in seconds: materials.TICK_S, read at call time."""
    from src.voxel import materials
    return materials.TICK_S


def vox_m(world):
    """THE voxel edge in metres of a world: voxel_cm / 100, which is 0.1 * world.scale."""
    return 0.1 * world.scale


def set_tick(value):
    """Make the whole sim run at `value` seconds a tick: materials.TICK_S first, then the known literal copies
    (TICK_COPIES), then any other loaded module that holds the old number under the name TICK_S."""
    import importlib
    from src.voxel import materials as M
    old = M.TICK_S
    M.TICK_S = float(value)
    for mod, attr in TICK_COPIES:
        m = importlib.import_module("src.voxel." + mod)
        setattr(m, attr, float(value))
    for name, m in list(sys.modules.items()):
        if name.startswith("src.voxel.") and getattr(m, "TICK_S", None) == old:
            m.TICK_S = float(value)
    return old


def load_golden():
    import importlib.util
    spec = importlib.util.spec_from_file_location("golden_for_converge", os.path.join(HERE, "golden.py"))
    g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(g)
    return g


def _only(argv, g):
    if "--only" not in argv:
        return None
    got = [k for k in argv[argv.index("--only") + 1].split(",") if k]
    bad = [k for k in got if k not in g.ALL]
    if bad:
        sys.exit(f"converge.py: no such case {bad}")
    return got


def cmd_run(argv):
    val = float(argv[argv.index("--tick-s") + 1]) if "--tick-s" in argv else 0.025
    scale = float(argv[argv.index("--scale") + 1]) if "--scale" in argv else 1.0
    out = argv[argv.index("--out") + 1]
    set_tick(val)
    g = load_golden()
    set_tick(val)                                       # modules the golden imported late
    g.RUN_SCALE = scale
    names = _only(argv, g) or list(g.ALL)
    res = {"__meta__": {"tick_s": val, "scale": scale, "repo": REPO, "numba": bool(g.sim.HAVE_NUMBA)}}
    for k in names:
        if not getattr(g.ALL[k], "scalable", False) and scale != 1.0:
            res[k] = {"skipped": "bespoke loop: its tick count does not follow the scale"}
            print(f"  {k:16s} not run at scale {scale:g} (bespoke loop)", flush=True)
            continue
        t0 = time.perf_counter()
        try:
            res[k] = {"facts": g.facts_case(k), "seconds": round(time.perf_counter() - t0, 2)}
            print(f"  {k:16s} {res[k]['seconds']:7.2f}s  {len(res[k]['facts'])} facts", flush=True)
        except g.Absent as e:
            res[k] = {"skipped": f"no module {e}"}
        except Exception as e:                          # one broken case must not hide the rest
            res[k] = {"error": f"{type(e).__name__}: {e}"}
            print(f"  {k:16s} RAISED {type(e).__name__}: {e}", flush=True)
    json.dump(res, open(out + ".part", "w"), indent=1, sort_keys=True)
    os.replace(out + ".part", out)
    return 0


# ── dx/2: scenes built in METRES, so that the cell can be halved ─────────────────────────────────────────────

def _cells(m, edge):
    return max(1, int(round(m / edge)))


def _dx_kettle(r):
    """A 15 cm square cup with 5 cm of water at 108 C in a stone pot on the wet world (golden w13_wet_kettle)."""
    from src.voxel import sim, wetworld
    e = 0.05 / r
    c = lambda m: _cells(m, e)
    w = wetworld.WetWorld(c(0.70), c(0.70), c(0.70), voxel_cm=5.0 / r)
    w.fill(0, c(0.70), 0, c(0.70), 0, c(0.05), sim.STONE)
    x0, x1 = c(0.20), c(0.45)
    w.fill(x0, x1, x0, x1, c(0.05), c(0.20), sim.STONE)
    a0, a1 = x0 + c(0.05), x1 - c(0.05)
    w.fill(a0, a1, a0, a1, c(0.05), c(0.20), sim.AIR)
    z0, z1 = c(0.05), c(0.10)                           # 5 cm of water
    for x in range(a0, a1):
        for y in range(a0, a1):
            for z in range(z0, z1):
                w.pour(x, y, z, sim.WATER, w.cap)
    C = w.heat_capacity()
    sl = (slice(a0, a1), slice(a0, a1), slice(z0, z1))
    w.E[sl] = (108.0 - sim.AMBIENT) * C[sl]
    w.enable_wet(rh=0.5)
    return w, {"water": sl}


def _dx_probe_kettle(w, info):
    from src.voxel import sim
    sl = info["water"]
    return {"water_ml": float(w.total_fluid(sim.WATER)),
            "water_T_C": float(w.T()[sl].mean())}


def _dx_block(r):
    """A 30 cm stone cube at 200 C on a stone floor in still air: conduction, convection, radiation only."""
    from src.voxel import sim
    e = 0.05 / r
    c = lambda m: _cells(m, e)
    w = sim.World(c(1.0), c(1.0), c(0.80), voxel_cm=5.0 / r)
    w.fill(0, c(1.0), 0, c(1.0), 0, c(0.05), sim.STONE)
    lo, hi = c(0.35), c(0.65)
    w.fill(lo, hi, lo, hi, c(0.05), c(0.35), sim.STONE)
    C = w.heat_capacity()
    sl = (slice(lo, hi), slice(lo, hi), slice(c(0.05), c(0.35)))
    w.E[sl] = (200.0 - sim.AMBIENT) * C[sl]
    mid = ((lo + hi) // 2, (lo + hi) // 2, (c(0.05) + c(0.35)) // 2)
    return w, {"block": sl, "mid": mid}


def _dx_probe_block(w, info):
    T = w.T()
    return {"block_mean_T_C": float(T[info["block"]].mean()), "block_mid_T_C": float(T[info["mid"]])}


def _dx_torch(r):
    """The oil-soaked torch of golden torch_pillar (10 cm x 10 cm x 70 cm handle, a 10 cm soaked head), lit."""
    from src.voxel import sim
    from src.voxel.materials import IGNITER_W
    e = 0.05 / r
    c = lambda m: _cells(m, e)
    w = sim.World(c(2.0), c(2.0), c(1.8), voxel_cm=5.0 / r)
    w.fill(0, c(2.0), 0, c(2.0), 0, c(0.05), sim.STONE)
    x0, x1, y0, y1 = c(0.45), c(0.55), c(0.95), c(1.05)
    w.fill(x0, x1, y0, y1, c(0.05), c(0.80), sim.WOOD, frac=0.5)
    h0, h1 = c(0.70), c(0.80)
    w.fl[x0:x1, y0:y1, h0:h1] = sim.OIL
    w.fvol[x0:x1, y0:y1, h0:h1] = 50.0 / r ** 3         # 50 ml per 5 cm cell, per cell at this size
    w.ignite(x0, y0, c(0.75), IGNITER_W["torch"], 12.0)
    return w, {"wood": (slice(x0, x1), slice(y0, y1), slice(c(0.05), c(0.80)))}


def _dx_probe_torch(w, info):
    return {"wood_g": float(w.smass[info["wood"]].sum())}


DX_CASES = {"dx_kettle": (_dx_kettle, _dx_probe_kettle, 160),
            "dx_hot_block": (_dx_block, _dx_probe_block, 400),
            "dx_torch": (_dx_torch, _dx_probe_torch, 120)}


def dx_run_one(name, r):
    g = load_golden()
    build, probe, ticks = DX_CASES[name]
    w, info = build(r)
    g.REC = g._FactRec()
    try:
        g.REC.note(w)
        for _ in range(ticks):
            w.step()
            g.REC.note(w)
        facts = g.REC.facts()
        facts.update(probe(w, info))
    finally:
        g.REC = None
    return facts


def cmd_dx(argv):
    out = argv[argv.index("--out") + 1]
    res = {"__meta__": {"refine": [1, 2]}}
    for name in DX_CASES:
        for r in (1, 2):
            t0 = time.perf_counter()
            try:
                res[f"{name}@{r}"] = {"facts": dx_run_one(name, r), "seconds": round(time.perf_counter() - t0, 2)}
                print(f"  {name}@{r}  {res[f'{name}@{r}']['seconds']:7.2f}s", flush=True)
            except Exception as e:
                res[f"{name}@{r}"] = {"error": f"{type(e).__name__}: {e}"}
                print(f"  {name}@{r}  RAISED {type(e).__name__}: {e}", flush=True)
    json.dump(res, open(out + ".part", "w"), indent=1, sort_keys=True)
    os.replace(out + ".part", out)
    return 0


# ── the report ───────────────────────────────────────────────────────────────────────────────────────────────

def movement(a, b):
    """(absolute move, relative move, note) of one fact between two runs."""
    if a is None and b is None:
        return 0.0, 0.0, ""
    if a is None or b is None:
        return float("inf"), float("inf"), "event happens in only one run"
    d = abs(b - a)
    return d, (d / abs(a) if a else (0.0 if d == 0 else float("inf"))), ""


def compare_runs(base, other):
    """{case: {fact: (base, other, move, rel, note)}} over the cases both runs have facts for."""
    out = {}
    for k, v in base.items():
        if k == "__meta__" or "facts" not in v or "facts" not in other.get(k, {}):
            continue
        fo = other[k]["facts"]
        rows = {}
        for f, a in v["facts"].items():
            b = fo.get(f)
            m, rel, note = movement(a, b)
            rows[f] = (a, b, m, rel, note)
        out[k] = rows
    return out


def render(title, cmp_, floors=None):
    lines = [title, ""]
    for k, rows in cmp_.items():
        lines.append(f"CASE {k}")
        for f, (a, b, m, rel, note) in rows.items():
            fl = ""
            if floors is not None:
                import importlib.util
            lines.append("  %-26s %14s %14s  move %-10s %7s %s"
                         % (f, "None" if a is None else "%.6g" % a, "None" if b is None else "%.6g" % b,
                            "-" if m == float("inf") else "%.4g" % m,
                            "-" if rel == float("inf") else "%.1f%%" % (100 * rel), note))
        lines.append("")
    return "\n".join(lines)


def cmd_report(argv):
    files = [a for a in argv if a.endswith(".json") and not a.startswith("--")]
    write = argv[argv.index("--write") + 1] if "--write" in argv else None
    base = json.load(open(files[0]))
    half = json.load(open(files[1]))
    cmp_ = compare_runs(base, half)
    text = [render("dt/2: the same simulated time at half the tick (TICK_S 0.0125), facts that moved", cmp_)]
    skipped = [k for k, v in half.items() if k != "__meta__" and "skipped" in v]
    errors = {k: v["error"] for k, v in {**base, **half}.items() if k != "__meta__" and "error" in v}
    if skipped:
        text.append("NOT RUN at dt/2 (bespoke tick loop): " + ", ".join(skipped))
    for k, e in errors.items():
        text.append(f"RAISED {k}: {e}")
    if len(files) > 2:
        dx = json.load(open(files[2]))
        dxc = {}
        for k in {k.split("@")[0] for k in dx if k != "__meta__"}:
            a, b = dx.get(k + "@1", {}), dx.get(k + "@2", {})
            if "facts" in a and "facts" in b:
                dxc[k] = compare_runs({k: a}, {k: b})[k]
            else:
                text.append(f"dx {k}: {a.get('error') or b.get('error')}")
        text.append(render("dx/2: the cell halved (5 cm -> 2.5 cm), same metres, same tick", dxc))
    print("\n".join(text))
    if write:
        spread = {}
        for k, rows in cmp_.items():
            spread[k] = {f: (None if m == float("inf") else m) for f, (a, b, m, rel, n) in rows.items()}
        json.dump(spread, open(write, "w"), indent=1, sort_keys=True)
    return 0


# ── the hidden copies ────────────────────────────────────────────────────────────────────────────────────────

def hidden(root=None):
    """{kind: [(file, line, text)]}: where the sim holds its own copy of the tick or of the cell edge, found with
    ast over src/voxel/*.py. Kinds: tick_literal (0.025 as a number in code), tick_assign (a TICK_S-like name set to a
    number), tick_gates (a declared tick-count period that does not follow TICK_S), cell_edge (0.1 * scale, the
    voxel edge written out) and cell_literal (a dx-like name set to 0.05)."""
    root = root or os.path.join(REPO, "src", "voxel")
    out = {"tick_literal": [], "tick_assign": [], "cell_edge": [], "cell_literal": []}
    for fn in sorted(os.listdir(root)):
        if not fn.endswith(".py"):
            continue
        src = open(os.path.join(root, fn), encoding="utf-8").read()
        lines = src.splitlines()
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            ln = getattr(node, "lineno", 0)
            text = lines[ln - 1].strip()[:110] if ln else ""
            if isinstance(node, ast.Constant) and isinstance(node.value, float) and node.value == 0.025:
                out["tick_literal"].append((fn, ln, text))
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) \
                    and isinstance(node.value.value, (int, float)):
                for t in node.targets:
                    nm = getattr(t, "id", None) or getattr(t, "attr", None)
                    if nm and nm.upper().startswith(("TICK_S", "DT_TICK")) and nm.upper() != "TICK_S_DEFAULT_X":
                        out["tick_assign"].append((fn, ln, text))
                    if nm and nm in ("DX", "dx", "VOX_M", "vox_m", "CELL_M", "VOXEL_M") and node.value.value == 0.05:
                        out["cell_literal"].append((fn, ln, text))
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
                a, b = node.left, node.right
                for c, o in ((a, b), (b, a)):
                    if isinstance(c, ast.Constant) and c.value == 0.1 and \
                            (getattr(o, "attr", None) == "scale" or getattr(o, "id", None) == "scale"):
                        out["cell_edge"].append((fn, ln, text))
            if isinstance(node, ast.arg) and node.arg == "dx" and False:
                pass
            if isinstance(node, ast.FunctionDef):
                a = node.args
                names = [x.arg for x in a.args]
                for nm, d in zip(names[len(names) - len(a.defaults):], a.defaults):
                    if nm in ("dx", "vox_m") and isinstance(d, ast.Constant) and d.value == 0.05:
                        out["cell_literal"].append((fn, node.lineno, f"def {node.name}(... {nm}=0.05)"))
    try:
        from src.voxel import quiet
        out["tick_gates"] = [(row[1], 0, f"{row[0]} = {row[3]} ticks: {row[4][:80]}")
                             for row in quiet.DECLARED_PERIODS if row[3]]
    except Exception:
        out["tick_gates"] = []
    return out


def cmd_hidden(argv):
    h = hidden()
    if "--json" in argv:
        print(json.dumps(h, indent=1))
        return 0
    for kind, rows in h.items():
        print(f"{kind}: {len(rows)}")
        for fn, ln, text in rows[:60]:
            print(f"    {fn}:{ln}  {text}")
    return 0


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    return {"run": cmd_run, "dx": cmd_dx, "report": cmd_report, "hidden": cmd_hidden}[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
