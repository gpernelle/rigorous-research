# Domain Pre-Flight Sanity Checklists

Load the relevant section during **Phase 0/1** (before launching sweeps) to catch silent surrogate bugs early.

---

## 1. Machine Learning & Deep Learning
- **Zero Data Leakage:** Verify train/val/test splits are strictly disjoint *before* scaling, tokenization, imputation, feature selection, or negative sampling; check for group/entity/temporal leakage across splits.
- **Symmetric Baseline & Proposed-Method Parity:** Compare against a properly tuned strong baseline (e.g., linear/XGBoost/standard transformer/AdamW) at **matched FLOPs, parameter count, wall-clock budget, and tuning budget** — AND apply that exact same tuning/engineering rigor symmetrically to the **proposed method** (guards against both strawman baselines and under-tuned/sabotaged proposed methods).
- **Mechanical Implementation & Sanity Probes (2-min checks):**
  - Finite-difference `gradcheck` / Jacobian verification on any custom op, loss, or backward pass.
  - Assert **non-zero, finite gradient norms** on every trainable parameter after 1 step (catches silent `.detach()`, dead branches, wrong broadcasting, or frozen layers).
  - Overfit 1 tiny batch to near-zero loss (verifies optimization wiring, shapes, and label alignment/off-by-one shifts).
  - Shuffled-label control drops cleanly to chance (catches target leakage).
  - Check OOD / distribution shift, calibration (ECE/Brier), and worst-group performance, not just aggregate accuracy.
- **Scaling Check:** Before killing an architecture on a tiny toy dataset/model, check whether capacity/data scale (`10×` params or data) changes the scaling slope.

## 2. Dynamical Systems, Physics & PDEs
- **Dimensional Analysis & Analytical Limits First:** Check every equation's physical units, dimensionless ratios (Reynolds, Peclet, Damkohler, coupling-to-leak), and characteristic timescales ($\tau_{\text{fast}}$ vs $\tau_{\text{slow}}$), and match at least one closed-form / `sympy` linearized or single-unit analytical limit before simulating sweeps.
- **Conservation & Invariants:** Verify mass/energy/momentum/charge/probability conservation in the live integrator, plus exact boundary-condition behavior (periodic vs open/absorbing vs reflecting).
- **Finite-Size & Continuum Limits:** Check whether the effect scales with system size $L$ or particle count $N$ ($1/\sqrt{N}$ finite-size bifurcation smearing; $L$-hop wave propagation vs local decay length $\lambda$), and check mesh/grid refinement ($\Delta x \to \Delta x/2$, $\Delta t \to \Delta t/2$).
- **Linear vs Nonlinear Regime:** Explicitly check whether a failure occurs only in a linear/overdamped regime vs near a bifurcation, wave threshold, or resonant attractor.

## 3. Computational Neuroscience & Biophysics
- **Single-Cell Physical Units (Verify by Current-Clamp Pulse, Never Guess):**
  - Membrane capacitance $C_m$ (pF), input resistance $R_{\text{in}}$ (M$\Omega$), passive time constant $\tau_m = R_{\text{in}} C_m$ (ms) — **beware phenomenological/reduced neuron models with unphysically tiny effective $C_m$!**
  - Excitability class (Class I integrator vs Class II subthreshold resonator / Hopf jump `f_min`), spike half-width, AHP depth/duration, and burst/rebound properties.
- **Synaptic & Electrical-Coupling Anchoring:**
  - Verify realistic E/I balance, synaptic kinetics/reversal potentials, and conduction delays against physiological benchmarks.
  - For electrical/gap-junction circuits: verify coupling coefficients (isolated AND in-situ at realistic local degree $k$), organic spikelet + AHP waveforms (flag any synthetic surrogate term), exact Kirchhoff current conservation ($|\sum_i I_i| < 10^{-11}\text{ pA}$), exact conductance symmetry ($G_{ij} = G_{ji}$), and realistic local spatial radius / degree $k$ (never silently scale $k \propto N$!).
- **Every Behavioral State Checked:** Measure live resting $V_m$, subthreshold $\sigma_V$, and spontaneous firing rate across **every** regime (active/stimulated, **quiet unstimulated baseline**, and sleep/oscillatory states).
- **Empirical Slice Protocols (Positives AND Nulls):** Calibrate plasticity with zero rate inflation on exact experimental protocols (duration + washout), explicitly testing **published NULL conditions** alongside potentiation/depression conditions.
- **Localism Audit:** Programmatically verify (`inspect.signature`) that local plasticity rules read only biophysically accessible local variables (`V`, spikes, local `Ca²⁺`/traces) — zero access to global error currents or oracle labels.

## 4. Statistical, Econometric & Causal Modeling
- **Identification & Confounding:** State the causal DAG / identification assumptions explicitly; run placebo/negative-control outcome and negative-control exposure tests.
- **Uncertainty & Multiple Testing:** Account for clustering/autocorrelation in standard errors (block bootstrap / cluster-robust SEs) and apply FWER/FDR correction across exploratory slices.
- **Sensitivity Analysis:** Report how much unmeasured confounding, missingness, or prior/specification shift is required to overturn the conclusion (E-value / specification curve).
