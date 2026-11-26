# Statistical, Reproducibility & Numerical Hygiene Standards

## 1. Pre-Registration, Dev/Eval Isolation & Hashing
- **Separate `dev` and `eval` randomness cleanly:**
  - `dev` cohort (e.g., seeds `1..8`, or validation split): used for model debugging, calibration, and protocol checks.
  - `eval` cohort (e.g., seeds `101..116+`, or held-out test split): run **once**, with **zero code or parameter edits**, after locking the script.
- **No silent optional stopping:** If an `eval` run returns `UNDERPOWERED` (large positive effect, wide CI crossing threshold), NEVER append seeds to the same cohort and recompute `p`. Instead, run a **brand-new disjoint replication cohort** (e.g., seeds `201..216`) and report the fresh cohort as primary (with pooled exploratory secondary).
- **Cryptographic provenance:** Every `results.json` should record:
  - `code_sha256`: SHA-256 of the executed script,
  - `dev_seeds` and `eval_seeds` (explicit lists, verified disjoint),
  - `assumptions_and_surrogates`: list of declared approximations,
  - `deviations_log`: list of any deviations from `spec.md` (empty `[]` if none),
  - `verdict_3axis`: `{"validity": ..., "effect_and_controls": ..., "power_and_numerics": ...}`,
  - *(recommended for anti-sabotage auditing)* `sanity_checks` (dict of mechanical checks like `{"gradcheck": true, "tiny_overfit": true, "shuffled_label_chance": true}`), `oracle_effect`, `cross_family_verified` (`bool`), and `policy_boundary_triggered` (`bool`).

## 2. Effect Sizes, Uncertainty & Null Interpretation
- Report **effect size + 95% confidence interval (paired bootstrap or t-CI)** alongside both parametric (`p_t`) and non-parametric (`p_wilcoxon` / permutation / Fisher) tests. Never report bare `p`-values without magnitudes.
- **Distinguish two completely different null outcomes:**
  - **`PRECISE_NULL`:** The 95% CI lies wholly inside the region of practical equivalence (excludes scientifically meaningful effects). Supports killing.
  - **`INCONCLUSIVE / UNDERPOWERED`:** The point estimate is sizable or the 95% CI spans both null and large meaningful effects. Requires higher `n`, NOT a kill.
- **Paired comparisons:** Use identical random seeds / initial graphs / data splits across competing arms (`Model`, `Oracle`, `Matched Controls`, `KO`) to eliminate avoidable variance.

## 3. Numerical Convergence & Stochastic Differential Equations (SDEs)
- **Deterministic ODE/PDE convergence:** Halve step size (`dt -> dt/2`) or tighten tolerances (`10×`); require smooth observables (amplitudes, steady states, arrival latencies) to agree within `< 0.5%–1.0%`.
- **Stochastic SDE convergence (`dt` vs `dt/2`) — ALWAYS use coupled Brownian increments:**
  - Generate fine `dt/2` Gaussian increments $\Delta W_1, \Delta W_2 \sim \mathcal{N}(0, dt/2)$ and form the coarse increment as $\Delta W = \Delta W_1 + \Delta W_2$. Independent random streams measure Monte Carlo noise, NOT solver accuracy!
  - **Crucial mathematical distinction:** Near spiking thresholds, bifurcations, or chaotic dynamics, individual trajectories diverge exponentially (Lyapunov instability) even under an exact integrator. Therefore:
    - Gate on **weak-SDE ensemble convergence** (mean observables across `n >= 8–16` coupled seeds, `< 2–3%`) AND smooth macroscopic timing/latency metrics (`< 1%`),
    - Report single-seed strong trajectory divergence transparently alongside weak convergence — do NOT falsely fail a valid stochastic solver solely on chaotic per-seed Lyapunov scatter!
- **Conservation & symmetry checks:** Verify conservation laws (mass, energy, probability normalization, Kirchhoff current sum `max |sum I| < 1e-11`, weight symmetry `max |W - W^T| == 0`) directly inside the live simulation loop, not only at `t = 0`.
- **Multiscale / surrogate validation:** Whenever using a fast approximation (quasistatic block extrapolation, mean-field closure, distilled surrogate, mini-batch approximation), benchmark it directly against the **unabridged full simulation** on a smaller matched problem and report the exact approximation error.

## 4. Mandatory Matched Controls Checklist
Before claiming a mechanism works, test against every plausible simpler explanation:
1. **Oracle Ceiling:** Upper bound under physical/information limits.
2. **Zero-Mechanism / KO Baseline:** Mechanism turned off (`G = 0`, feature ablated, layer frozen).
3. **Mean-Activity / Compute / Capacity-Matched Control:** Match exact mean firing rate, FLOPs, parameter count, or energy budget without the proposed structure.
4. **Simple Scalar / Bias Control:** A 1D global knob (global learning rate, threshold shift, tonic bias `ΔI`, global temperature/gain, or uniform scaling).
5. **Structure-Destroying Control:** Exact same learned weight distribution **shuffled/permuted** across edges/units (proves learned topology matters, not merely weight histogram).
6. **Alternative-Pathway Control:** Modulating the competing standard pathway by the same fractional amount (e.g., chemical weight/spread vs. electrical coupling; standard regularization vs. custom architecture).
