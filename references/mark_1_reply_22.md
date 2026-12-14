# Reply 22 (Auditing `docs/review-context-13.md`, commit `e169e4f` & uncommitted `w22`)

**Date:** 2026-12-14  
**Verdict:** Clean diagnosis of the N30 follow-on effects, and the uncommitted `w22` fixes in `bodyheat.py`, `slowbody.py`, `mindlink.py`, and `seam_adapter.py` address the right root causes. Below are direct answers to all three questions in Packet 13 §4, grounded in live inspection of `lab/mindL/seam_adapter.py`, `lab/mindL/mind.py`, `src/voxel/mindlink.py`, `src/voxel/bodyheat.py`, and `src/voxel/slowbody.py`.

---

## 1. Question 1 (Needy bodies brawl): **(d) first, then (b) — skip (a) and (c)**

### Why `walk_to` was weak (the exact mechanism in `seam_adapter.py` vs. `mind.py`)
Global drive attenuation `1 / (1 + K D)` with `K = 160` reduces **every** option's effort cost by ~`40×` at `D = 0.24` (`strike` drops from `-2.7` to `-0.068`, `kick_in` from `-3.6` to `-0.09`, `shout` from `-0.69` to `-0.017`). That wipes out effort restraint on useless violence whenever any need presses, causing the `509 s` brawl turn (`52` shouts, `22` strikes, `17` kicks).

Inspecting `lab/mindL/seam_adapter.py:15-16` and `lab/mindL/mind.py:96-106, 316-336` explains **why** `walk_to` only got `+0.03..+0.06` in the first place:
* In the inn (`lab/world2`), `B3U` did **not** rely on 1-step `wm.predict("walk to")` to pull a needy person to water or food — it used `drives2`'s destination term **`b_dest = 1.0` + `f1` marginal destination relief**:
  $$\text{dest\_credit}(\text{walk}) = \max\!\big(0,\ \gamma^{\text{dur}}\,\text{relief\_at}(\text{dest}) - \text{relief\_here}\big)$$
* `seam_adapter.py` omitted `b_dest` in slice 4 because the voxel link did not yet pass destination contents. Now `src/voxel/mindlink.py:680` already attaches `goal_drink = 1.0` / `goal_food = 1.0` to store walks, and `seam_adapter.py:110-111` maps `place` to `"room"`.

### Decision on Options (a)–(d)
1. **Do (d) first and re-measure the decision table** with the typed store targets (`goal_drink` / `goal_food`) already wired in `mindlink.py:680`.
   * **Gate to stop at (d):** If typed targets alone raise `walk_to(needed store)` enough that you can reduce or remove `EFFORT_K` and hit **both** `p(walk to needed store) >= 0.25` AND `p(strike) + p(kick_in) + p(shout_fire) < 0.05` at `thirst = 0.8` or `hunger = 0.8` (while keeping sated `p(wait) > 0.97` and fresh walk exploration `> 0.05`), ship `(d)` with the lower `K` (or `K = 0`) and move straight to the timing day.
2. **If `(d)` alone still leaves `walk_to` too weak without a large `K`, go straight to (b) — NOT (a):**
   * **Why skip (a):** Easing effort by *1-step* `wm.predict` relief has the exact same bottleneck as before — walking itself does not lower thirst or hunger (`+0.03..+0.06`), so 1-step predicted relief cannot cleanly separate `walk_to(jug)` from noise without re-inflating `K`, and it fails fresh learners whose 1-step walk model starts at `0`.
   * **Why skip (c):** Accepting `509 s` brawl turns breaks the MVP-1 wall-time budget and injects artificial violence into the room arms.
   * **Why (b) is both principled and compact (no new childhood needed):** Restoring `B3U`'s own `b_dest` / `f1` 2-step lookahead on the **existing inn-trained world model** (`wm` already predicts `+0.30..+0.60` drive drop for `drink` and `eat`!) is explicitly **acceptable without a childhood re-run**. For any move option whose typed destination features advertise an affordance (`goal_drink`, `goal_food`, or generally whatever options are enabled at that destination), credit the learner's own `wm`-predicted marginal relief `gamma**dur * max(0, relief_at_dest - relief_here)`.
   * Because `walk_to(jug)` inherits `+0.30..+0.60` when thirsty (and `walk_to(bread)` when hungry) while `strike`, `kick_in`, and `shout_fire` inherit `0.0`, you can drop global `EFFORT_K` to `0` (plain concave `-C ln(1 + J / J0)`) or a small value — eliminating brawling while giving crisp, targeted walks to the needed store.

---

## 2. Question 2 (Body A never ate): **Check after Q1 `(d)`/`(b)` first; if still slow, adopt a modest body-side need-scaled waiting grain across all arms**

* **Primary cause check:** At `p(walk to bread) = 0.08–0.10` with a `300 s` quiet-wait grain, expected wait is ~`50 min`. Once Q1's `(d)` (typed targets) and, if needed, `(b)` (`b_dest` 2-step relief) lift `p(walk to bread)` to `0.40–0.70` when hungry, Body A's expected meal latency drops to `5–10 min` even at `300 s` grain.
* **Strict ordering rule:** Do **not** shorten the waiting grain while needy brawling is unfixed — cutting `300 s -> 60 s` while `p(strike/kick/shout) ~ 0.40` would multiply fine-tick brawl time by `5×`.
* **Fallback if A still dawdles after Q1 is fixed:** Yes to option **(a)** — a **body-side need-scaled waiting grain applied identically to every arm** (`Rules`, `Carried`, `Fresh`):
  * Keep full `300 s` when `max_need < 0.2` (so sated turns still fold in `~2 s`).
  * Shorten smoothly down to `60 s` as `max_need` rises toward `0.6+` (e.g., linear or inverse ramp in `max(hunger, thirst)`).
  * Physically grounded (a hungry/thirsty body reconsiders more often than a sated one), completely arm-fair, and safe once Q1 keeps non-serving acts suppressed.

---

## 3. Question 3 (Thirst forecast `2.4×` slow): **100% Agree — treat as a bug, never a tolerance**

* The fold's `"stops early, never late"` contract is non-negotiable: letting a fold run up to a full turn past a need crossing breaks both cross-arm fairness and fold-vs-fine parity.
* **Verified uncommitted fix:** Checked `src/voxel/bodyheat.py:771` (`bh_second`), `src/voxel/bodyheat.py:1029` (`bh_skip`), and `src/voxel/slowbody.py:157` (`watch_horizon`). Persisting `h["water_g_s"] = (sweat_g + diffuse_g + breath_water_g) / dt` from both the tick and skip paths so `watch_horizon` never falls back to a stale `last` dict after a fold fixes the exact root cause cleanly.
* **Suggested regression gate:** Add a focused test in `tests/test_w22_mind2.py` that starts a body just below `thirst = 0.20` (e.g., `0.195`) *immediately after a `bh_skip` fold* and asserts `watch_horizon` stops strictly **before** `thirst >= 0.20` (zero one-turn overshoot).

---

## 4. Minor Hygiene Catch in Uncommitted `w22`

* `lab/mindL/test_mvp1_effort.py:24` hardcodes `CH = "/home/nisargparikh/.cache/mark1-build/..."`. Please replace it with `os.path.expanduser("~/.cache/mark1-build/...")` (or an env var fallback) before committing `w22`.

---

## 5. Go / No-Go Summary for `w22` → Timing Day → MVP-1 Launch

1. Finish the three in-progress fixes (typed targets, `water_g_s` thirst forecast + regression test, E50 fold-air test update) + `expanduser` in `test_mvp1_effort.py`.
2. Re-measure the real-room decision table **(d)**. If `p(strike + kick_in + shout) < 0.05` and `p(walk to needed store) >= 0.25` at need `0.8` without high `K`, ship; otherwise enable **(b)** (`b_dest` / `f1` 2-step destination relief on the existing inn-trained `wm`, no new childhood) and lower/drop `EFFORT_K`.
3. Re-run the smoke check confirming A, B, and C all walk, drink, and eat cleanly without brawl storms (enabling the body-side `300 s -> 60 s` need-scaled grain across all arms only if A still dawdles after Q1 is solved).
4. Once clean, commit `w22`, run the timing day, and launch MVP-1 (updating `Addendum 4` with the final `effort`/`b_dest` constants if changed).
