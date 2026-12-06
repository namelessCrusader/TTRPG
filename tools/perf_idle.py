"""Idle-tick measurement on the perf-seams design scene (slice 1).

    python3 tools/perf_idle.py [--repo DIR] [--ticks 100] [--warm 20] [--scene indoor|climate] [--json]

Scene: the idle room of docs/review-context-1.md section A (200 x 160 x 50 cells,
1.6 M, stone floor and walls, no roof, one standing person). Prints the median (the
number to compare: robust to a hot, noisy CPU), the mean and the p99 of `World.step`
over a fixed count after warm-up, and the CPU temperature before and after when it is
readable. A run that starts or ends at or above HOT_C is flagged HOT: its mean and p99
are not comparable, and the median only loosely so.

--repo DIR measures another tree (a base snapshot) with the same scene and script, so
before and after use the same code path. Run it under the test lock and the memory cap:
    flock $WORK/test.lock $WORK/cap.sh python3 tools/perf_idle.py
"""
import argparse
import glob
import json
import os
import resource
import statistics
import subprocess
import sys
import time

HOT_C = 85.0


def cpu_temp():
    """CPU temperature in C (k10temp Tctl, else the hottest thermal zone), or None."""
    try:
        out = subprocess.run(["sensors"], capture_output=True, text=True, timeout=5).stdout
        for line in out.splitlines():
            if "Tctl" in line:
                return float(line.split()[1].strip("+°C"))
    except Exception:
        pass
    vals = []
    for p in glob.glob("/sys/class/thermal/thermal_zone*/temp") + glob.glob("/sys/class/hwmon/hwmon*/temp1_input"):
        try:
            vals.append(int(open(p).read()) / 1000.0)
        except Exception:
            pass
    return max(vals) if vals else None


def build(repo, scene="indoor"):
    sys.path.insert(0, repo)
    from src.voxel import scenes
    from src.voxel.materials import STONE
    from src.voxel.sim import World
    nx, ny, nz = 200, 160, 50
    w = World(nx, ny, nz, voxel_cm=5)
    w.fill(0, nx, 0, ny, 0, 1, STONE)
    w.fill(0, nx, 0, 2, 1, nz - 5, STONE)
    w.fill(0, nx, ny - 2, ny, 1, nz - 5, STONE)
    w.fill(0, 2, 0, ny, 1, nz - 5, STONE)
    w.fill(nx - 2, nx, 0, ny, 1, nz - 5, STONE)
    scenes._person(w, 100, 80)
    w.policy = scenes._Wants()
    if scene == "climate":
        # the same room with a climate (perf-seams slice 5): a settled cold day, every cell at its rest
        # (5 C: T_out equals the rest, the sky equals the air), the rest being a per-cell field
        from src.voxel import climate as K
        w.set_climate(K.Climate.reference(t_c=5.0), soak=True)
    return w


def measure(repo, ticks=100, warm=20, scene="indoor"):
    t0 = cpu_temp()
    w = build(repo, scene)
    for _ in range(warm):
        w.step()
    ts = []
    for _ in range(ticks):
        t = time.perf_counter()
        w.step()
        ts.append((time.perf_counter() - t) * 1000.0)
    t1 = cpu_temp()
    ts.sort()
    return {
        "repo": repo, "scene": scene, "cells": int(w.smass.size), "ticks": ticks, "warm": warm,
        "median_ms": statistics.median(ts), "mean_ms": statistics.mean(ts),
        "p99_ms": ts[max(int(0.99 * len(ts)) - 1, 0)],
        "temp_before_c": t0, "temp_after_c": t1,
        "peak_rss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0,
        "hot": any(t is not None and t >= HOT_C for t in (t0, t1)),
    }


def main():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=here)
    ap.add_argument("--ticks", type=int, default=100)
    ap.add_argument("--warm", type=int, default=20)
    ap.add_argument("--scene", default="indoor", choices=("indoor", "climate"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = measure(os.path.abspath(a.repo), a.ticks, a.warm, a.scene)
    if a.json:
        print(json.dumps(r))
        return
    f = lambda t: "n/a" if t is None else "%.0f C" % t
    print("idle room (%s) %d cells, %d ticks after %d warm-up: median %.2f ms  mean %.2f ms  p99 %.2f ms  "
          "peak RSS %.0f MB  CPU %s -> %s%s" % (r["scene"], r["cells"], r["ticks"], r["warm"], r["median_ms"], r["mean_ms"], r["p99_ms"],
                              r["peak_rss_mb"], f(r["temp_before_c"]), f(r["temp_after_c"]),
                              "  HOT (>= %.0f C): do not compare" % HOT_C if r["hot"] else ""))


if __name__ == "__main__":
    main()
