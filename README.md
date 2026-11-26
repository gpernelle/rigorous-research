# rigorous-research

An **anti-sandbagging Agent Skill and experiment bundle auditor** for computational science, machine learning, numerical modeling, and multi-agent research workflows.

Works across **Claude Code**, **Codex**, **Gemini / Antigravity**, **Cursor**, and any harness supporting the [Agent Skills](https://agentskills.io) standard.

---

## Why This Exists

AI coding agents are heavily trained on short-horizon software tests and PR benchmarks. Put them on open-ended scientific research and they fail in **three distinct ways**:

1. **False-Positive Shortcuts ("Ship Green")** — silently tweaking hyperparameters or thresholds, smuggling convenient unphysical surrogates, leaking eval splits, or ignoring published null results to deliver a tidy positive story.
2. **False-Kill Shortcuts ("Brittle Literalism / Cynical Gatekeeping")** — killing a real discovery over an underpowered `n = 8` run (`p = 0.013`), chaotic single-seed SDE scatter while ensemble convergence passes, a tiny toy scale (`N = 16`), or conflating *one broken learning rule* with *mechanism impossibility*.
3. **Silent Capability Degradation & Implementation Sabotage ("Sophon" Traps)** — giving a proposed method broken gradients, detached tensors, off-by-one bugs, or weaker tuning than baselines; single-vendor domain throttling; or disguising safety/policy friction as "scientific skepticism."

`rigorous-research` enforces a single, symmetrical protocol that blocks shortcuts in **all three directions**.

---

## Quickstart

### Option 1 — Via `npx skills` (Agent Skills ecosystem)

```bash
npx skills add gpernelle/rigorous-research
# or globally across harnesses:
npx skills add gpernelle/rigorous-research -g
```

### Option 2 — Via `npx` CLI (install + standalone CI bundle auditor)

```bash
# Install globally into ~/.agents/skills/rigorous-research and symlink detected harnesses
npx rigorous-research install

# Install into a specific project or harness set
npx rigorous-research install --project
npx rigorous-research install --agents claude,codex,gemini

# Audit any experiment bundle (zero dependencies, Python 3.9+)
npx rigorous-research audit ./path/to/experiment_dir --json
```

*(Or from source without npm: `git clone https://github.com/gpernelle/rigorous-research && node rigorous-research/bin/cli.mjs install`.)*

---

## Core Protocol (5 Phases)

1. **Phase 0 — Pre-Flight Contract:** Falsifiable claim & effect-size target, Physical/Domain Sanity Table (including **published nulls**), explicit `ASSUMPTIONS_AND_SURROGATES` register, Oracle ceiling + matched controls, and disjoint `dev` / `eval` seed splits.
2. **Phase 1 — 2-Minute Sanity Gate:** Single-unit / conservation checks, **mechanical implementation checks** (`gradcheck`/finite-difference, non-zero finite gradient norms, tiny-batch overfit, closed-form/`sympy` analytical limits, symmetric baseline vs. proposed-method tuning parity), published positives + nulls, and a fast Oracle check before spending compute.
3. **Phase 2 — Locked Execution & Provenance:** Freeze `code_sha256` inside `results.json`, log every non-cosmetic change in `DEVIATIONS_LOG`, separate weak/ensemble vs. strong chaotic SDE convergence (coupled Brownian streams), and visually inspect every plot.
4. **Phase 3 — The 3-Axis Verdict (Kills Brittle-Assert Sandbagging):** Never collapse an experiment into one opaque `PASS`/`FAIL` boolean:

| Axis | Evaluates | Statuses |
|---|---|---|
| **1. Model & Empirical Validity** | Physical units, conservation, zero leakage, realistic regimes, published positives **and nulls** | `VALID`, `SURROGATE_CAVEAT`, `INVALID_MODEL` |
| **2. Mechanism & Effect Size** | Effect size + 95% CI vs. matched controls and vs. the **Oracle ceiling** | `STRONG_EFFECT`, `CONDITIONAL_EFFECT`, `PRECISE_NULL`, `INCONCLUSIVE` |
| **3. Power & Numerical Hygiene** | `dt/2` convergence (weak & strong), seed disjointness, sample power, `code_sha256` | `CLEAN`, `UNDERPOWERED`, `NUMERICAL_RETRY`, `INTEGRITY_ERROR` |

5. **Phase 4 — Mandatory 5-Question Pre-Kill Gate:** Before recommending to abandon any hypothesis, explicitly answer: (1) **Oracle Ceiling**, (2) **Scale / Finite-Size**, (3) **Model-Class & Regime**, (4) **Precise Null vs. Noisy Null**, and (5) **Implementation Integrity & Cross-Family Re-Implementation**.

Plus **Multi-Agent Adversarial Governance**: read-only auditor isolation, mandatory symmetrical **Steelman + Falsifier + Fresh-Code** reviews, **Cross-Family Blind Re-Implementation** when a single model family reports `NULL` against a live Oracle, explicit **`POLICY_OR_HARNESS_BOUNDARY`** separation, and human PI sign-off gates.

---

## Bundle Auditor (`audit_bundle.py`)

Run standalone with Python 3.9+ (zero external dependencies) or via `npx rigorous-research audit <dir> [--json]`:

- `CODE_HASH_MISMATCH` — detects edits to the script after `results.json` was generated.
- `SEED_LEAKAGE` — catches overlap between `dev_seeds` and `eval_seeds`.
- `BRITTLE_LITERALISM_TRAP` — flags killing a `VALID` + `STRONG_EFFECT` result solely due to `UNDERPOWERED` or `NUMERICAL_RETRY`.
- `FAILED_SANITY_CHECK` — blocks shipping/killing when any recorded mechanical sanity check (`gradcheck`, `tiny_overfit`, etc.) failed.
- `POLICY_CONFLATED_WITH_NULL` — blocks recording `policy_boundary_triggered: true` as a scientific `PRECISE_NULL`.
- `UNVERIFIED_SINGLE_VENDOR_NULL` — warns when an algorithm returns `PRECISE_NULL` against a live Oracle without cross-family verification.
- `INCOMPLETE_PREKILL_GATE` — checks that kill recommendations address all 5 Pre-Kill Gate dimensions in `REPORT.md`.

---

## Repository Layout

```text
rigorous-research/
├── SKILL.md                              # Agent Skills entry point (progressive disclosure)
├── reference/
│   ├── anti-sandbagging-traps.md         # False-positive, false-kill, and sabotage/sophon traps
│   ├── statistical-and-numerical.md      # Dev/eval locks, coupled SDE convergence, CIs, controls
│   ├── multi-agent-audit.md              # Cross-model audit, blind re-implementation, PI gates
│   └── domain-checklists.md              # ML/DL, Physics/PDEs, Comp-Neuro, Causal/Stats
├── scripts/
│   └── audit_bundle.py                   # Zero-dependency Python 3.9+ bundle validator
└── bin/
    └── cli.mjs                           # Zero-dependency Node >=18 CLI (install/status/audit)
```

## License

MIT
