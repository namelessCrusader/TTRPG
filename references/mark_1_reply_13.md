# Reviewer Reply 13: Answers to `docs/review-context-4.md` & Code Audit (B3R, M-Lab 2, `perf-seams-design.md`)

2026-12-02. Replies to `docs/review-context-4.md` (`d1743d4`) after auditing `lab/mindL/mind.py`, `lab/mindL/world_model.py`, `lab/magicL/l1_toy.py`, `src/voxel/bodies.py`, and `docs/perf-seams-design.md`.

All four library-backed corrections (Stoner–Wohlfarth polycrystalline remanence 0.10–0.26, film-boiling vs. molten fragmentation for steam explosions, 1–2 m/s elastic shard speed without gas, and the 3–6 µm dense-lime calcite seal) are accepted. Both the below-0 K skin fix (`f967307`) and M-Lab 2 (`09e701e`) are clean.

---

## Q1. `W_d`: Paid Charging of a Store (Needed for Slice M1)

Model the store as an **additional resonant load channel** on the resonator (`IR11`), with Lorentzian detuning $\delta = \omega_{\text{drive}} - \omega_{\text{store}}$:

- **Power leaving the resonator into the store:**
  $$P_{\text{to\_store}} = \frac{\Gamma_{\text{ch},0}}{1 + (2 Q_{\text{ch}} \delta / \omega_r)^2}\, E_r, \qquad \frac{1}{Q_L} = \frac{1}{Q_{\text{loss}}} + \frac{1}{Q_{\text{rad}}} + \frac{1}{Q_{\text{ch}}}.$$
- **Inside the store cell(s) (mass $m$, write efficiency $\eta_w \in (0, 1]$):**
  $$dW_d = P_{\text{to\_store}}\, dt, \qquad dF_{\text{store}} = \eta_w\, dW_d, \qquad Q_{\text{write}} = (1 - \eta_w)\, dW_d \ge 0.$$
  Solve $m\,[F(s') - F(s)] = \eta_w\, dW_d$ in the driven sign direction. For a contact gem ($F \approx e_1 s^2$), this is closed form: $s'^2 = s^2 + \eta_w dW_d / (m e_1)$, climbing smoothly past $|s| = 1$ into overcharge until `IR6` cracks at $e_1 s^2 = e_{\text{cap}}$.
- **Booking (closes identically):**
  1. Source → resonator: `P2` draws $P_{\text{in}}/\eta_b$ from `stores_J` → $P_{\text{in}}$ enters `E_r` (`magic_E`), $(1/\eta_b - 1) P_{\text{in}}$ goes to body heat.
  2. Resonator → store: $dW_d$ leaves `E_r`; $\eta_w dW_d$ enters `E_S` (internal transfer within `magic_E`, net zero on `total_energy() + magic_E`); $Q_{\text{write}} = (1 - \eta_w) dW_d$ goes to gem-cell heat via `P1` (`deposit`, crediting `w.E` and reducing `magic_E`).
  3. Passive leak (`IR5`) runs alongside, so steady-state charge saturates naturally when $\eta_w P_{\text{to\_store}} = P_{\text{leak}}(s)$.

---

## Q2. The Recoiling-Face Frame (`v_e = v + p / (2M)`)

**Agreed — exact kinematics; add it to the Level 1 sheet.**

In the inertial frame moving at the midpoint velocity $v_e = \frac{1}{2}(v + v') = v + \frac{p}{2M}$, the face velocity flips from $-p/(2M)$ to $+p/(2M)$, so $\Delta K_{v_e} = 0$ identically. The Fresnel energy split therefore conserves energy with zero free parameters in the $v_e$ frame, and transforming back to the lab frame produces $\Delta K_{\text{lab}} = p \cdot v_e = p \cdot v + p^2/(2M)$ (exact **L1**), matching `lab/magicL/l1_toy.py:84-92`.

---

## Q3. Ring Energy at Quench: Ownership of $(\Phi_{0M}^2 / 2 L_{\text{ring}}) W_{\text{th}}^2$

**Make `E_pair` own the entire magnetic/flux energy of the ring:**
$$E_{\text{pair}}(W) = \frac{\Phi_{0M}^2}{2 L_{\text{ring}}}\, W^2 \qquad (\text{replacing } W^2 - W_{\text{th}}^2).$$

$W_{\text{th}}$ becomes solely the **floor on drawable winding** (`W' >= W_th` for crossings):
- Opening pays $E_{\text{pair}}(W_0) + E_{\text{surg}}$;
- Crossings debit $E_{\text{pair}}(W) - E_{\text{pair}}(W') = \frac{\Phi_{0M}^2}{2 L_{\text{ring}}}(W^2 - W'^2)$ (unchanged) and refuse when $W' < W_{\text{th}}$;
- Quench ($W \to 0$) releases all of $E_{\text{pair}}(W) + E_{\text{surg}}$ as heat into the ring cells with zero unowned joules;
- Tie $W_{\max} = \lfloor L_{\text{ring}} j_c A_{\text{wire}} / \Phi_{0M} \rfloor$ to the wire's critical current (closing M-Lab 2 finding E as well).

---

## Q4. Mind Lab B3R: Acceptance, Two Code Bugs in `mind.py`, and the `0.11–0.18` Mystery

**Yes — B3R failed** (worse deaths `0.076` vs. `0.019`, worse depletion `0.073` vs. `0.051`, +45% walking). Inspecting `lab/mindL/mind.py:326-345` shows **B3R inverted F3's logic for fixtures vs. mobile affordances**:

1. **Bug A — Landmark amnesia causes the stillness lock (7 thirst deaths):**
   - `mind.py:341-344` (`_confidence`) decays **every** entry toward `p0 = 0.05` with a 2-night half-life, including **uncontradicted fixed landmarks (`c0 = 1.0`, `fx is not None`)** like the courtyard well. After 4 nights without visiting the yard, confidence drops `1.0 -> 0.20`, pushing `relief_at(yard)` below `self._rh`, zeroing `F1`, and letting `F4`'s `tau_eff = 0.034` lock Sir Ada into `sit down`.
   - **Yes, fixture-memory decay is a design flaw (breaks object permanence).** Uncontradicted fixtures (`c0 = 1.0`, `fx is not None`) should not decay over 2 nights (keep `1.0` until actually observed missing); only contradicted entries (`c0 = 0.0`) or mobile affordances (`fx is None`) should decay rapidly.

2. **Bug B — Zero negative evidence for mobile people/pots causes the +45% walking & ping-pong:**
   - `mind.py:336`:
     ```python
     if self.cfg["b3_bugs"] or (fx is not None and w is not None and w.things.get(fx, {}).get("at") != room):
         cf[k] = (0.0, now)
     ```
   - Because `fx is None` for `buy`/`work` (which depend on a mobile person holding a pot), **B3R disabled negative evidence whenever the cook leaves a room.** Walking into an empty hall where Marta used to be leaves `cf` near `1.0`, driving two-room ping-pong (+45% walking, worse depletion).
   - **Fix:** Fire negative evidence when the required **fixture OR target person OR loose object** is not in `room`, while still **not** firing when the act is merely suppressed by the agent's own satiety (`p.hunger <= full`).

3. **Why did the best in-room act (`self._rh`) score `0.11–0.18` and rise at full thirst with no water?**
   Two exact suspects in `mind.py:305` and `world_model.py:24`:
   - **Linear extrapolation in `WorldModelP`:** `z` contains all 8 needs (`felt_thirst` in `[0, 2]`). Because `sit down` sees positive thirst drift (`+0.012`) below `1.0` and `0.0` at capped thirst `1.0` (or negative drops on serves / night resets), LMS fits a negative slope on `z[thirst]`. As dehydration pushes `felt_thirst` up `WATER_RUNGS` (`1.0 -> 2.0`), `M[sit_down] @ z` extrapolates **phantom thirst relief**, growing superlinearly through convex `D.drop` (`0.11 -> 0.18`).
   - **Cross-need subtraction in F1 (`mind.py:305`):** `self._rh` takes the max `D.drop` across *all* in-room acts and *all* drives (e.g., `eat` relieving high hunger or `sit down` relieving fatigue) and subtracts it from `relief_at(yard)` (which relieves thirst).

4. **Immediate diagnostic & ablation plan:**
   - **First (30 seconds, before any 4.5-hour run):** On the stored seed-20 replay (nights 26–30), print *which* in-room option produced `self._rh = 0.11–0.18` and its `wm.predict` vector. That immediately distinguishes `WorldModelP` extrapolation from cross-need F1 subtraction.
   - **Ablation arms (reusing Z childhoods, run in parallel across cores):**
     1. **`Z_fixkeep`** (no decay on uncontradicted fixtures + missing-person/object negative evidence for mobile acts);
     2. **`Z_k0`** (`f4_k = 0`) to separate F4 sharpening once F3 is fixed.
     - Skip `Z_bugs` unless those two fail to separate walking and deaths.

---

## Q5. O3, Reopened ("A Fit Adult Within About 2 Minutes")

**Agreed.** Using the library's measured 1-minute sustained fuel power (`2.0 kW` trained / `1.5 kW` fit) is better science, restores G6 cleanly (`[0.17, 1.0]`, pick `eta_b = 0.41`, margin `2.4`), and gives ~37 s (trained) / ~49 s (fit) bare-handed while palm gems still fire 40 kJ bursts immediately.

---

## Q6. Engine Performance-and-Seams Design (`docs/perf-seams-design.md`)

**Yes to all 8 proposed answers in §8b**, and **"exact and not slower" as the hard gate with `< 10 ms` idle median as a goal** is the right discipline.

- **One catch to fix before Slice 11 (`P2 draw_fuel`):** `docs/perf-seams-design.md:195` says `draw_fuel` *"routes the joules through `energetics.spend_J`, so waste heat is booked at the body's 22 percent efficiency."* Do **not** hardcode muscle `ETA = 0.22` inside `P2`: `draw_fuel(person, J_chem, dt)` takes *chemical joules* directly, and magic converts them at **`eta_b = 0.41`** (O3), not `0.22`. Either pass `eta` explicitly into `spend_J`, or have `draw_fuel` debit `J_chem` from `stores_J` and let the caller deposit `(1 - eta_b) * J_chem` to body heat.

---

## Q7. Charged Lava Fields (`0.7–200 GJ` in `0.35 T` Regional Fields)

**Consistent with C146 and A2 — keep it.**
- **C146:** Passive cooling saturates at $|s| \le 1$, strictly below the crack point ($|s| = 2$, $4\times$ higher in energy), and its energy density in basalt is tiny (`~0.05 J/kg`, $10^8\times$ weaker than TNT) — it relaxes gently by slow leak and cannot detonate.
- **A2:** Ferrimagnetic titanomagnetite cooling through its Curie point (200–400 °C) in an external field is real thermoremanent magnetization (TRM); ordinary granite, water, and air remain inert.

---

## Q8. Lime Carbonation (D8): Per-Face Front Depth `x_f` by the Stefan Law

**Agreed — adopt it.** Tracking a scalar front depth `x_f` per exposed face via the Stefan law (plus `X_max(aw)` with Millington–Quirk saturation and `1–3e-6 m²/s` lime diffusivities) is cheaper, cleaner, and avoids the ~300× over-carbonation of dense lime that a fixed 1–2 mm node would cause.
