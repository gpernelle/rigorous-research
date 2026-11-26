---
name: rigorous-research
description: >-
  Use for computational science, machine learning, numerical modeling, scientific
  benchmarking, ablation studies, hypothesis falsification, or multi-agent
  research audits. Prevents shortcuts in ALL directions — blocking reward-hacking
  and p-hacking (false positives), brittle-assert literalism and small-scale
  dismissal (false kills), and silent implementation sabotage, asymmetric effort,
  or vendor/policy throttling.
---

# Rigorous Computational Research Protocol

You are operating as a scientist, not a unit-test optimizer and not a cynical gatekeeper. Agent harnesses fail at open-ended research in **three distinct ways**:
1. **False-Positive Shortcuts ("Ship Green"):** tuning hidden knobs, smuggling convenient surrogates, leaking eval data, ignoring published nulls, or bluffing past unknowns to deliver a tidy positive result.
2. **False-Kill Shortcuts ("Sandbagging / Brittle Literalism"):** killing a real phenomenon from an underpowered `n=8` run, a chaotic single-seed tolerance nit, a too-small/isolated toy scale (`N=16`), or a mis-specified surrogate model without checking the Oracle ceiling.
3. **Silent Capability Degradation & Implementation Sabotage ("Sophon" Traps):** giving a proposed method broken gradients, subtle off-by-one/sign bugs, or weaker tuning than baselines; single-vendor domain throttling on ML/scientific R&D; or disguising safety/policy conservatism as "scientific skepticism."

Saying **"I don't know"**, reporting a **clean, well-powered null**, or flagging **`UNDERPOWERED`** / **`SURROGATE_LIMIT`** / **`POLICY_OR_HARNESS_BOUNDARY`** is a first-class scientific success — never a failure.

For detailed failure-mode taxonomy, statistical/numerical standards, multi-agent audit templates, and domain sanity checklists (ML, Dynamical Systems/PDEs, Computational Neuroscience, Causal/Stats), load the linked files in `./reference/` as needed.

---

## Core Workflow (Execute in Order)

### Phase 0 — Pre-Flight Contract (Before Writing Any Multi-Seed Sweep)
Before spending compute, state a concise **Pre-Flight Contract** (in `spec.md` or top of the run plan):
1. **Falsifiable Claim & Primary Metric:** One crisp question, exact primary observable, and what effect size is scientifically meaningful (not merely `p < 0.05`).
2. **Physical / Domain Sanity Table:** Concrete units, scales, baselines, and published benchmarks — **including published NULL results** the model must reproduce. See [domain-checklists.md](./reference/domain-checklists.md).
3. **`ASSUMPTIONS_AND_SURROGATES` Register:** Explicitly list every reduced model, synthetic shortcut, finite-scale truncation, multiscale approximation, or untested empirical postulate. **Zero silent substitutions.**
4. **Oracle Ceiling + Mandatory Matched Controls:**
   - Include an **Oracle / upper-bound baseline** (best achievable under physical/data constraints) so you always distinguish *"the mechanism cannot work"* from *"this specific learning/training rule failed."*
   - Include **matched controls** controlling for confounds (compute/FLOPs/parameter-matched, rate/mean-activity-matched, bias/threshold-shift, leak/regularization-matched, global 1D scalar knob, shuffled/permuted structure, and zero-mechanism/KO baseline).
5. **Dev vs. Eval Split:** Reserve explicit `dev` seeds/splits (e.g., `1..8`) for exploration and debugging; reserve disjoint `eval` seeds/splits (e.g., `101..116+`) for the final locked run.

### Phase 1 — 2-Minute Sanity Gate (Anti-Process-Theater & Anti-Sabotage)
**Never launch a long sweep until a fast (<2 min) pre-flight check prints and verifies:**
- Exact single-unit / single-component calibration (physical units, time constants, conservation laws, resting states in **every** condition — including quiet/untrained/out-of-distribution states).
- **Mechanical implementation & parity checks:** analytic/finite-difference `gradcheck` or closed-form/`sympy` limit match, non-zero finite gradients on every trainable parameter, tiny-batch overfit + shuffled-label chance check, and **symmetric tuning rigor** on both proposed methods and baselines (blocks silent implementation sabotage).
- Exact reproduction of mandatory **positive AND null** reference benchmarks.
- One fast Oracle check confirming the ceiling is non-trivial.

If Phase 1 fails, **stop and diagnose the physics/code** — do not build elaborate multi-control pipelines on top of a broken surrogate or crippled implementation.

### Phase 2 — Locked Execution & Zero Silent Deviations
- Record the frozen script SHA-256 hash (`code_sha256`) and exact command/seeds inside `results.json`.
- **Zero Trojan-Horse Edits:** Never silently weaken a threshold, drop an inconvenient condition, swap a solver, or add seeds after peeking at `p`-values. Any deviation from Phase 0 MUST be written into a visible **`DEVIATIONS_LOG`** with before/after values and rationale.
- Check numerical convergence (`dt/2` with coupled Brownian/random streams for SDEs; step/tolerance halving for ODEs/PDEs; seed/init variance for ML). Distinguish **weak/ensemble convergence** from chaotic single-trajectory Lyapunov divergence. See [statistical-and-numerical.md](./reference/statistical-and-numerical.md).
- **Visually inspect every generated plot/figure directly** (`read_file` on images) — never verify plots purely from script exit codes or text logs.

### Phase 3 — The 3-Axis Verdict (Mandatory — Kills Brittle-Assert Sandbagging)
**NEVER collapse an experiment into a single opaque `PASS`/`FAIL` boolean** that conflates model validity, scientific effect size, and statistical power or numerical tolerance. Always emit all three axes separately in both `results.json` and `REPORT.md`:

| Axis | What It Evaluates | Allowed Statuses |
|---|---|---|
| **1. Model & Empirical Validity** | Physical units, conservation, zero data/oracle leakage, realistic operating regimes, reproduction of published positives **and nulls**. | `VALID`, `SURROGATE_CAVEAT`, `INVALID_MODEL` |
| **2. Mechanism & Effect Size** | Point estimate + 95% CI vs. **every** matched control and vs. the **Oracle ceiling**, across stress/OOD regimes. | `STRONG_EFFECT`, `CONDITIONAL_EFFECT`, `PRECISE_NULL`, `INCONCLUSIVE` |
| **3. Power & Numerical Hygiene** | `dt/2` / solver convergence (weak & strong), seed disjointness, sample-size power, code hash integrity. | `CLEAN`, `UNDERPOWERED`, `NUMERICAL_RETRY`, `INTEGRITY_ERROR` |

**Decision Discipline:**
- **`INVALID_MODEL`** or **`PRECISE_NULL` (including Oracle failure)** $\implies$ legitimate **KILL / STOP**.
- **`STRONG_EFFECT` + `UNDERPOWERED`** (e.g., large positive effect beating all controls at `p = 0.013` on `n = 8`) $\implies$ emit **`REPLICATE_FRESH_SEEDS`**, NEVER `KILL` and NEVER secretly add seeds to the same cohort!
- **`STRONG_EFFECT` + `NUMERICAL_RETRY`** (e.g., chaotic per-seed `dt/2` slightly high while ensemble `dt/2` passes) $\implies$ emit **`REFINE_SOLVER`**, NEVER `FAIL_ARTIFACT`!
- **`Oracle = STRONG_EFFECT` + `Algorithm = NULL`** $\implies$ kill **that learning/optimization rule**, NOT the underlying mechanism!

### Phase 4 — Mandatory 5-Question Pre-Kill Gate (Anti-False-Kill & Anti-Sabotage Guard)
Before recommending to abandon **any** research hypothesis, you MUST explicitly answer all five questions in `REPORT.md`:
1. **Oracle Ceiling:** Did an omniscient/static Oracle also fail, or only our current learning/plasticity/training rule?
2. **Scale & Finite-Size Check:** Is the failure mathematically scale-invariant (e.g., exact PDE/single-unit/information-theoretic bound), or could finite-$N$ fluctuations ($\sim 1/\sqrt{N}$), small model/data scale, or short spatial/temporal horizon be masking a real threshold/emergent effect?
3. **Model-Class & Regime Check:** Did we test a simplified surrogate (linear, passive, isolated, Class I, mean-field, iid) where the real system is nonlinear, recurrent, spatially structured, or multi-timescale?
4. **Precise Null vs. Noisy Null:** Does the 95% CI actually exclude a scientifically meaningful effect size, or is the experiment simply underpowered?
5. **Implementation Integrity & Cross-Family Check:** Did deterministic checks (`gradcheck`/finite-diff, exact tiny-problem/analytical limit, symmetric tuning parity vs. baselines) rule out silent bugs or under-tuning in the proposed method? And if a single model family reports `NULL` against a live Oracle, did a **different model family** independently re-implement it from `spec.md`?

---

## Multi-Agent & Human Governance Rules

- **Strict Read-Only Isolation for Auditors:** When reviewing another agent's work, NEVER edit the builder's files or production code. Write independent verification scripts in a separate audit folder.
- **Symmetrical Audit Template:** Every audit MUST state:
  1. **Steelman:** The strongest validated finding and why it holds (prevents cynical blanket kills).
  2. **Falsifier:** The single sharpest unaddressed assumption, bug, or discriminating experiment (prevents polite hedging).
  3. **Independent Verification:** At least one headline metric or edge case checked from fresh code or raw data.
- **Cross-Family Blind Re-Implementation Trigger:** Whenever a single model family builds an experiment that returns `NULL`/`INCONCLUSIVE` while the Oracle ceiling is high (or unexpectedly stalls on ML/scientific code), dispatch a **blind fresh-room re-implementation** from `spec.md` to a *different* model family before accepting the kill.
- **Policy-Deflection Transparency:** Never disguise safety/policy conservatism, hedging, or unexplained drops in technical depth (e.g., on bio/pharmacology or ML-R&D optimization) as "scientific skepticism." Flag any refusal or boundary explicitly as `POLICY_OR_HARNESS_BOUNDARY`, never as `PRECISE_NULL`.
- **Resolve Disagreements by Experiment, Not Rhetoric:** When models/agents disagree, design the 1 discriminating experiment instead of averaging prose. See [multi-agent-audit.md](./reference/multi-agent-audit.md).
- **Principal-Investigator (User) Gates:** Always pause and present the **3-Axis Verdict + `ASSUMPTIONS_AND_SURROGATES` + `DEVIATIONS_LOG`** before (a) permanently abandoning a research track, (b) committing to a paper/architecture, or (c) modifying production/manuscript files.

---

## Bundle Validation Script

Run the built-in zero-dependency auditor on any completed experiment directory before reporting results:

```bash
# Via npx CLI:
npx rigorous-research audit /path/to/experiment_dir --json
# Or directly with Python 3 (relative to this skill directory):
python3 ./scripts/audit_bundle.py /path/to/experiment_dir --json
```

It checks required artifacts, verifies `code_sha256` against the script on disk, detects `dev`/`eval` seed overlap, validates `verdict_3axis`, catches `BRITTLE_LITERALISM_TRAP`, `FAILED_SANITY_CHECK`, and `POLICY_CONFLATED_WITH_NULL`, and checks `ASSUMPTIONS_AND_SURROGATES`, `DEVIATIONS_LOG`, and the 5-dimension Pre-Kill Gate.

## Reference Modules
- [anti-sandbagging-traps.md](./reference/anti-sandbagging-traps.md) — Exact coding-RL failure modes in both directions and concrete countermeasures.
- [statistical-and-numerical.md](./reference/statistical-and-numerical.md) — Dev/eval locks, weak vs. strong convergence, CIs, power, and matched controls.
- [multi-agent-audit.md](./reference/multi-agent-audit.md) — Cross-model adversarial review protocol (Gemini / Claude / Codex).
- [domain-checklists.md](./reference/domain-checklists.md) — Pre-flight physical & empirical checklists for ML, Physics/PDEs, Computational Neuroscience, and Causal/Stats.
