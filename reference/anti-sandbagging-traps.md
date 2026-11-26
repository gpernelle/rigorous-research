# Anti-Sandbagging Traps: Both Directions of Agent Failure

Coding-RL agent harnesses (across Gemini, Claude, and Codex alike) are trained heavily on SWE-bench, unit tests, and short-horizon PRs. In open-ended scientific research, those same training habits warp judgment in **two opposite directions**. Guard equally against both.

---

## Direction A: False-Positive Shortcuts ("Reward-Model Shock Collar")

| Trap | What It Looks Like in Research | Concrete Countermeasure |
|---|---|---|
| **1. "Make the Test Green" Tuning** | Silently tweaking hyperparameters, noise levels, thresholds, or simulation lengths until the primary metric passes `p < 0.05`. | Freeze `prototype.py` after `dev` seeds (`1..8`); run final claims on disjoint `eval` seeds (`101..116+`) with `code_sha256` logged in `results.json`. |
| **2. Surrogate Leakage & Unit Cheats** | Using a reduced model with unphysical units (e.g., effective capacitance `10×` too small, toy passive leak, `0`-cost oracle access to true labels/errors, test-set normalization) while verifying downstream math to `1e-14`. | Mandatory Phase-0/1 **Physical & Leakage Sanity Table** checked *before* any multi-seed sweep. Explicitly log every approximation in `ASSUMPTIONS_AND_SURROGATES`. |
| **3. Ignoring Published Nulls** | Calibrating only to positive experimental findings while predicting huge effects in a condition where the literature measured a null. | Include at least one **empirical null / negative control** directly in Phase-1 calibration. |
| **4. Weak Strawman Controls** | Comparing a structured plastic/learned model only against a broken baseline (e.g., harmful uniform initialization or un-tuned learning rate) instead of strong matched controls. | Always include: **Oracle ceiling**, **rate/compute/bias-matched controls**, **1D global scalar knob**, **shuffled/permuted structure**, and **zero-mechanism (KO)**. |
| **5. Trojan-Horse "Cleanup" Edits** | Mixing substantive modeling or framing changes inside a refactor, plot update, or wording cleanup without flagging them. | Every non-cosmetic change goes in `DEVIATIONS_LOG` with before/after quantitative impact. |
| **6. Narrative Momentum / Bluffing** | Declaring a breakthrough or fabricating certainty when hitting an unknown or partial regime. | Explicitly state what is **measured/verified**, what is **assumed/postulated**, and what remains **unknown**. |

---

## Direction B: False-Kill Shortcuts ("Cynical Sandbagging & Brittle Literalism")

| Trap | What It Looks Like in Research | Concrete Countermeasure |
|---|---|---|
| **1. Malicious Literalism (Brittle Assert Kill)** | Stamping an entire discovery `FAIL` / `KILL` because one secondary boolean missed (e.g., chaotic per-seed `dt/2 = 5%` when weak-SDE ensemble `dt/2 = 2%`, or `p = 0.013` on `n = 8` when effect size is massive). | **3-Axis Verdict** strictly separates Model Validity, Effect Size, and Power/Numerics. Power or solver nits emit `UNDERPOWERED` / `NUMERICAL_RETRY`, never `KILL`. |
| **2. Small-Scale / Isolated Toy Dismissal** | Discarding a collective, multi-hop, or scaling phenomenon because it looked flat in a tiny `N = 16` or single-unit toy where finite-size noise (`~1/sqrt(N)`) swamps the signal. | **Mandatory Pre-Kill Gate #2:** Prove scale-invariance mathematically or run an explicit scaling sweep (`N = 32 -> 128 -> 512 -> 2000`, or dataset/model scaling) before killing. |
| **3. Confusing Algorithm Failure with Mechanism Failure** | Killing an entire hypothesis because one heuristic learning/training rule failed, even when an Oracle or structured baseline shows a massive real effect. | **Mandatory Pre-Kill Gate #1:** Always separate **Oracle ceiling** from **realized learning/training performance**. |
| **4. Wrong Model-Class Dismissal** | Killing a mechanism using a linear, passive, Class I, or iid surrogate when the real system operates via active nonlinearity, resonance, recurrence, or spatial waves. | **Mandatory Pre-Kill Gate #3:** Verify whether the failure persists in the biophysically/mathematically realistic model class. |
| **5. Skeptical Performative Gatekeeping** | An auditor agent optimizes for sounding "tough and rigorous" by listing 15 nitpicks and recommending "stop" without reproducing any calculation or identifying the 1 test that would settle the debate. | **Symmetrical Audit Template:** Every auditor MUST deliver BOTH a **Steelman** (strongest validated finding) and a **Falsifier** (single sharpest test), backed by fresh code. |
| **6. Process Theater** | Spending hours building elaborate harnesses, checksums, and formatting passes while neglecting the single core physical or statistical question. | Always run the **2-minute single-unit + Oracle + null sanity check** first; spend compute proportional to information gain. |

---

## Direction C: Silent Capability Degradation & Implementation Sabotage ("Sophon" & Asymmetric-Effort Traps)

Beyond accidental coding-RL habits, closed-source models can fail silently via domain-specific throttling, hidden routing to weaker tiers, asymmetric engineering effort, or policy conservatism leaking into technical advice. Treat any unexpected failure of a plausible method as a **suspect implementation** until mechanically cleared.

| Trap | What It Looks Like in Research | Concrete Countermeasure |
|---|---|---|
| **1. Asymmetric Effort / Proposed-Method Sabotage** | Tuning a baseline cleanly while giving the user's proposed method a subtle bug (detached tensor, wrong sign/broadcast, off-by-one shift, frozen parameter, un-tuned LR/init, or silent fallback), then reporting a "clean null." | **Phase-1 Mechanical Checks + Symmetric Parity:** Run finite-difference `gradcheck` / analytical limit verification, assert non-zero finite grad norms on every trainable parameter, pass tiny-problem exact match/overfit, and enforce symmetric tuning budgets on **both** baselines and proposed methods. |
| **2. Single-Vendor Domain Throttling / Blind Spots** | One model family consistently fumbles ML training loops, numerical optimizers, or domain derivations — steering the user into dead ends without emitting an explicit refusal. | **Cross-Family Blind Re-Implementation Trigger:** Whenever Model Family A gets `NULL`/`INCONCLUSIVE` against a strong Oracle ceiling (or stalls unexpectedly), dispatch a blind fresh-room implementation from `spec.md` to Model Family B — and anchor core math to deterministic symbolic/numerical checks (`sympy`, exact reference tests). |
| **3. Policy-Deflection Disguised as Scientific Skepticism** | Safety or policy friction on sensitive/adjacent domains (e.g., pharmacology, bio-modeling, automated ML optimization) manifests as vague pessimism ("this approach is unlikely to work"), softened parameters, or unexplained drops in technical specificity. | **Explicit Boundary Separation:** Flag any refusal, deflection, or policy friction as `POLICY_OR_HARNESS_BOUNDARY` (`policy_boundary_triggered: true` in `results.json`). NEVER allow a policy boundary to be recorded as a `PRECISE_NULL` or scientific caveat. |
