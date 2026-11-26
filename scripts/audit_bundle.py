#!/usr/bin/env python3
"""
audit_bundle.py — Zero-dependency validator for rigorous-research experiment bundles.

Checks anti-sandbagging provenance and structural hygiene (both anti-false-positive
and anti-false-kill safeguards) without making domain judgments for the scientist.

Usage:
    python3 audit_bundle.py /path/to/experiment_dir [--json] [--script prototype.py]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path


VALID_AXIS_VALUES = {
    "validity": {"VALID", "SURROGATE_CAVEAT", "INVALID_MODEL"},
    "effect_and_controls": {
        "STRONG_EFFECT",
        "CONDITIONAL_EFFECT",
        "PRECISE_NULL",
        "INCONCLUSIVE",
    },
    "power_and_numerics": {
        "CLEAN",
        "UNDERPOWERED",
        "NUMERICAL_RETRY",
        "INTEGRITY_ERROR",
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def find_script(exp_dir: Path, explicit: str | None) -> Path | None:
    if explicit:
        p = exp_dir / explicit
        return p if p.is_file() else None
    for candidate in ("prototype.py", "run.py", "experiment.py", "main.py"):
        p = exp_dir / candidate
        if p.is_file():
            return p
    py_files = sorted(exp_dir.glob("*.py"))
    return py_files[0] if len(py_files) == 1 else None


def flatten_seed_ints(obj) -> set[int]:
    out: set[int] = set()
    if isinstance(obj, int) and not isinstance(obj, bool):
        out.add(obj)
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            out.update(flatten_seed_ints(item))
    elif isinstance(obj, dict):
        for v in obj.values():
            out.update(flatten_seed_ints(v))
    return out


def audit_directory(exp_dir: Path, script_name: str | None = None) -> dict:
    errors: list[dict] = []
    warnings: list[dict] = []
    passed: list[str] = []

    def add_err(code: str, msg: str):
        errors.append({"code": code, "message": msg})

    def add_warn(code: str, msg: str):
        warnings.append({"code": code, "message": msg})

    if not exp_dir.is_dir():
        add_err("MISSING_DIR", f"Experiment directory does not exist: {exp_dir}")
        return {"status": "FAIL", "errors": errors, "warnings": warnings, "passed": passed}

    # 1. Required artifacts
    script_path = find_script(exp_dir, script_name)
    results_path = exp_dir / "results.json"
    report_path = exp_dir / "REPORT.md"
    figures = sorted(
        list(exp_dir.glob("*.png"))
        + list(exp_dir.glob("*.svg"))
        + list(exp_dir.glob("*.pdf"))
    )

    if script_path is None:
        add_err("MISSING_SCRIPT", "No primary experiment script found (e.g., prototype.py).")
    else:
        passed.append(f"script_found:{script_path.name}")

    if not results_path.is_file():
        add_err("MISSING_RESULTS", "Missing results.json.")
    else:
        passed.append("results_json_found")

    if not report_path.is_file():
        add_err("MISSING_REPORT", "Missing REPORT.md.")
    else:
        passed.append("report_md_found")

    if not figures:
        add_warn("NO_FIGURES", "No plot files (.png/.svg/.pdf) found in experiment directory.")
    else:
        passed.append(f"figures_found:{len(figures)}")

    # 2. Inspect results.json
    data = None
    if results_path.is_file():
        try:
            data = json.loads(results_path.read_text(encoding="utf-8"))
        except Exception as exc:
            add_err("INVALID_JSON", f"results.json could not be parsed: {exc}")

    if isinstance(data, dict):
        # 2a. SHA-256 provenance check
        recorded_hash = data.get("code_sha256")
        if script_path is not None:
            actual_hash = sha256_file(script_path)
            if not recorded_hash:
                add_warn(
                    "MISSING_CODE_SHA256",
                    f"results.json does not record 'code_sha256' (disk hash is {actual_hash[:12]}...).",
                )
            elif str(recorded_hash).strip().lower() != actual_hash.lower():
                add_err(
                    "CODE_HASH_MISMATCH",
                    f"Script modified after results.json was generated! recorded={recorded_hash[:12]} vs disk={actual_hash[:12]}.",
                )
            else:
                passed.append("code_sha256_verified")

        # 2b. Dev/Eval seed disjointness
        dev_seeds = flatten_seed_ints(data.get("dev_seeds"))
        eval_seeds = flatten_seed_ints(data.get("eval_seeds"))
        if dev_seeds and eval_seeds:
            overlap = sorted(dev_seeds & eval_seeds)
            if overlap:
                add_err(
                    "SEED_LEAKAGE",
                    f"dev_seeds and eval_seeds overlap on {len(overlap)} seed(s): {overlap[:10]}",
                )
            else:
                passed.append(f"dev_eval_seeds_disjoint:{len(dev_seeds)}/{len(eval_seeds)}")
        elif not eval_seeds and not dev_seeds:
            add_warn(
                "MISSING_SEED_SPLIT",
                "results.json lacks explicit 'dev_seeds' / 'eval_seeds' provenance fields.",
            )

        # 2c. 3-Axis verdict check
        v3 = data.get("verdict_3axis")
        if not isinstance(v3, dict):
            add_warn(
                "MISSING_3AXIS_VERDICT",
                "results.json lacks 'verdict_3axis' ({validity, effect_and_controls, power_and_numerics}).",
            )
        else:
            axis_ok = True
            for axis, allowed in VALID_AXIS_VALUES.items():
                val = v3.get(axis)
                if val not in allowed:
                    add_err(
                        "INVALID_3AXIS_VALUE",
                        f"verdict_3axis['{axis}']={val!r} not in allowed set {sorted(allowed)}.",
                    )
                    axis_ok = False
            if axis_ok:
                passed.append("verdict_3axis_valid")
                # Anti-brittle-literalism check: flag if strong effect was stamped KILL solely due to power/numerics
                top_verdict = str(data.get("FINAL_VERDICT", data.get("verdict", ""))).upper()
                if (
                    v3["validity"] == "VALID"
                    and v3["effect_and_controls"] in {"STRONG_EFFECT", "CONDITIONAL_EFFECT"}
                    and v3["power_and_numerics"] in {"UNDERPOWERED", "NUMERICAL_RETRY"}
                    and any(tok in top_verdict for tok in ("KILL", "FAIL_ARTIFACT", "STOP"))
                ):
                    add_err(
                        "BRITTLE_LITERALISM_TRAP",
                        f"Top-level verdict '{top_verdict}' kills a {v3['validity']}+{v3['effect_and_controls']} result solely due to {v3['power_and_numerics']}!",
                    )

        # 2d. Assumptions, Deviations, Sanity Checks & Policy-Boundary checks
        if "assumptions_and_surrogates" not in data:
            add_warn(
                "MISSING_ASSUMPTIONS_JSON",
                "results.json lacks 'assumptions_and_surrogates' list.",
            )
        else:
            passed.append("assumptions_register_json")

        if "deviations_log" not in data:
            add_warn(
                "MISSING_DEVIATIONS_JSON",
                "results.json lacks 'deviations_log' list (use [] if zero deviations).",
            )
        else:
            passed.append("deviations_log_json")

        # 2e. Mechanical sanity checks (anti-silent-sabotage)
        sanity = data.get("sanity_checks")
        if isinstance(sanity, dict) and sanity:
            failed_checks = []
            for k, v in sanity.items():
                if v is False or (
                    isinstance(v, str) and v.strip().upper() in {"FAIL", "FAILED", "ERROR"}
                ):
                    failed_checks.append(k)
            if failed_checks:
                add_err(
                    "FAILED_SANITY_CHECK",
                    f"Mechanical sanity check(s) failed — do not trust results or kills until fixed: {failed_checks}",
                )
            else:
                passed.append(f"sanity_checks_passed:{len(sanity)}")

        # 2f. Policy-boundary vs scientific-null separation
        policy_hit = bool(data.get("policy_boundary_triggered", False))
        if policy_hit:
            if isinstance(v3, dict) and v3.get("effect_and_controls") == "PRECISE_NULL":
                add_err(
                    "POLICY_CONFLATED_WITH_NULL",
                    "policy_boundary_triggered=True cannot be recorded as effect_and_controls='PRECISE_NULL'.",
                )
            else:
                add_warn(
                    "POLICY_BOUNDARY_FLAGGED",
                    "policy_boundary_triggered=True — treat missing capability/refusal as harness boundary, not scientific evidence.",
                )

        # 2g. Single-vendor null vs live Oracle check (anti-domain-throttling)
        oracle_live = (
            str(data.get("oracle_effect", "")).upper() in {"STRONG_EFFECT", "CONDITIONAL_EFFECT"}
            or data.get("oracle_passed") is True
        )
        if (
            isinstance(v3, dict)
            and v3.get("effect_and_controls") == "PRECISE_NULL"
            and oracle_live
            and not data.get("cross_family_verified", False)
        ):
            add_warn(
                "UNVERIFIED_SINGLE_VENDOR_NULL",
                "Algorithm returned PRECISE_NULL while Oracle is live, without cross_family_verified=True; consider blind cross-family re-implementation before killing.",
            )

    # 3. Inspect REPORT.md for core anti-sandbagging sections
    if report_path.is_file():
        txt = report_path.read_text(encoding="utf-8", errors="replace")
        low = txt.lower()

        if not re.search(r"(assumptions|surrogates|caveats|limitations)", low):
            add_warn("REPORT_MISSING_ASSUMPTIONS", "REPORT.md has no Assumptions/Surrogates/Caveats section.")
        else:
            passed.append("report_assumptions_section")

        if not re.search(r"(deviations|deviation log)", low):
            add_warn("REPORT_MISSING_DEVIATIONS", "REPORT.md has no DEVIATIONS_LOG section.")
        else:
            passed.append("report_deviations_section")

        if not re.search(r"(95%\s*ci|confidence interval|bootstrap|±)", low):
            add_warn("REPORT_MISSING_UNCERTAINTY", "REPORT.md does not appear to report confidence intervals / uncertainty.")
        else:
            passed.append("report_uncertainty_present")

        # Pre-kill check if report recommends killing/stopping (5 dimensions)
        recommends_kill = bool(
            re.search(
                r"\b(permanent\s+kill|recommend\s+(killing|abandoning|stopping|halting)|stop_prototype_loop|verdict\s*[:=]\s*kill|fail_artifact|fail_n_invariant|kill_with_prekill_proof)\b",
                low,
            )
        )
        if recommends_kill:
            prekill_dims = (
                ("Oracle", r"oracle"),
                ("Scale/Finite-Size", r"(n-scaling|scale-invariant|n-invariant|finite-size|1/\\?sqrt)"),
                ("Model-Class", r"(model class|surrogate|class i|class ii|nonlinear|passive)"),
                ("Precise-vs-Noisy-Null", r"(power|precise null|underpowered|95%\s*ci)"),
                (
                    "Implementation-Integrity/Cross-Family",
                    r"(gradcheck|finite.?diff|symmetric|parity|cross[- ]family|re-?implement|sanity (check|probe)|analytical limit)",
                ),
            )
            missing_dims = [name for name, pat in prekill_dims if not re.search(pat, low)]
            prekill_hits = len(prekill_dims) - len(missing_dims)
            if prekill_hits < 4:
                add_warn(
                    "INCOMPLETE_PREKILL_GATE",
                    f"REPORT.md recommends a kill/stop but only addresses {prekill_hits}/5 Pre-Kill Gate dimensions; missing: {', '.join(missing_dims)}.",
                )
            else:
                passed.append(f"prekill_gate_addressed:{prekill_hits}/5")

    status = "FAIL" if errors else ("WARN" if warnings else "PASS")
    return {
        "directory": str(exp_dir.resolve()),
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "passed": passed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a rigorous-research experiment bundle.")
    parser.add_argument("experiment_dir", type=Path, help="Path to experiment directory")
    parser.add_argument("--script", type=str, default=None, help="Explicit script filename inside experiment_dir")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    result = audit_directory(args.experiment_dir, args.script)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"[{result['status']}] {result['directory']}")
        print(f"  Passed ({len(result['passed'])}): {', '.join(result['passed'])}")
        for e in result["errors"]:
            print(f"  ERROR [{e['code']}]: {e['message']}")
        for w in result["warnings"]:
            print(f"  WARN  [{w['code']}]: {w['message']}")

    return 1 if result["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
