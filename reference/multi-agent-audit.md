# Multi-Agent Adversarial Governance Protocol

Using multiple model families (e.g., Gemini + Claude + Codex) dramatically lowers both false positives and false kills — **only** when governance rules prevent preemptive self-dealing, groupthink, and performative gatekeeping.

---

## 1. Strict Role Separation & Read-Only Audit Isolation
- **Builder Agent:** Owns `spec.md`, `prototype.py`, `results.json`, `summary.png`, and `REPORT.md` inside an isolated experiment directory (never editing production code or manuscript text until cleared).
- **Auditor Agent(s):**
  - **Read-only** with respect to the builder's directory and all production files.
  - Writes independent reproduction and falsification scripts in a **separate audit workspace**.
  - **Zero preemptive edits:** Neither the builder nor an auditor may edit production files or count its own vote as consensus before independent reviews return.

## 2. Mandatory Symmetrical Audit Template
Every independent audit MUST contain all four sections (prevents both polite corporate hedging and cynical blanket dismissal):

1. **Steelman (Anti-Cynicism Gate):**
   - What is the single strongest, genuinely validated finding in the builder's work?
   - Which controls and numerical checks hold up under direct inspection?
2. **Code & Assumption Forensic Audit:**
   - Check physical units, dimensional consistency, data/oracle leakage, boundary conditions, resting states in *every* regime, seed disjointness, and any unflagged surrogates in `prototype.py`.
   - Flag any discrepancy between `REPORT.md` prose and raw `results.json` numbers.
3. **Independent Fresh-Code Falsification:**
   - Reproduce at least one headline number from scratch OR run **1–2 targeted stress tests** attacking the builder's single biggest assumption (e.g., realistic baseline state, alternative model class, stronger matched control, larger scale `N`, OOD regime).
4. **3-Axis Audit Verdict & Single Discriminating Next Test:**
   - Emit independent statuses on all 3 axes (`Validity`, `Effect & Controls`, `Power & Numerics`).
   - Recommend exactly one action: `ACCEPT_AND_REPLICATE`, `RUN_DISCRIMINATING_TEST(<specific test>)`, or `KILL_WITH_PREKILL_PROOF(<which physical/Oracle ceiling failed>)`.

## 3. Resolving Disagreements Between Agents
- **Never average prose or take majority votes on rhetoric.**
- Convert every disagreement into a **binary discriminating test**:
  > *"Agent A predicts X if assumption U holds; Agent B predicts Y if U fails. Running experiment E settles X vs. Y."*
- If the builder concedes a real defect exposed by an auditor, log it explicitly in `DEVIATIONS_LOG` and re-run cleanly on fresh seeds.
- If an auditor's critique rests on a toy scale, chaotic tolerance nit, or misread equation, counter with exact numbers and code — never fold reflexively to an auditor's confidence!

## 4. Cross-Family Blind Re-Implementation Trigger (Anti-Vendor-Throttling)
If **Model Family A** builds a prototype and reports `PRECISE_NULL` or `INCONCLUSIVE` while:
- the **Oracle ceiling** is strong (`STRONG_EFFECT` / `CONDITIONAL_EFFECT`), OR
- the prototype unexpectedly fails to converge / stalls on standard ML or numerical optimization code:

1. **Do NOT kill the hypothesis from Model Family A's code alone.**
2. Dispatch a **blind fresh-room re-implementation** to **Model Family B** given only `spec.md` + deterministic unit/gradient checks (WITHOUT showing Model A's code).
3. Compare outputs head-to-head on identical seeds. If B succeeds where A failed, log the exact bug/divergence in `DEVIATIONS_LOG` and discard A's faulty null; if both converge on the same null after passing identical mechanical sanity checks, the algorithmic null is genuinely confirmed.

## 5. Policy-Deflection vs. Scientific-Null Separation
- If any model softens technical specifics, refuses a bio/pharmacology/ML-optimization step, or exhibits an unexplained drop in rigor compared to its baseline behavior, flag it explicitly as **`POLICY_OR_HARNESS_BOUNDARY`** (`policy_boundary_triggered: true` in `results.json`).
- **Hard Rule:** Policy or harness friction is NEVER scientific evidence against a hypothesis and may NEVER be recorded as `PRECISE_NULL` or disguised as "scientific skepticism."

## 6. Human Principal-Investigator (PI) Decision Gates
Escalate to the user with a single concise table (3-Axis Verdict + Steelman + Sharpest Remaining Risk) before:
- Permanently killing a research direction,
- Locking in a paper claim or major architecture decision, or
- Touching any production code or manuscript file.
