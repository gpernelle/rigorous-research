#!/usr/bin/env python3
"""End-to-end tests for audit_bundle.py and bin/cli.mjs."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI = REPO_ROOT / "bin" / "cli.mjs"
AUDITOR = REPO_ROOT / "scripts" / "audit_bundle.py"


def run(cmd: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, env=env)


def test_audit_bundle_scenarios() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)

        # 1. Clean PASS bundle
        b1 = t / "clean"
        b1.mkdir()
        s1 = b1 / "prototype.py"
        s1.write_text("print('ok')\n")
        h1 = hashlib.sha256(s1.read_bytes()).hexdigest()
        (b1 / "summary.png").write_bytes(b"PNG")
        (b1 / "REPORT.md").write_text(
            "# Report\n## Assumptions\nNone.\n## DEVIATIONS_LOG\nNone.\n95% CI: [0.4, 0.6].\n"
        )
        (b1 / "results.json").write_text(
            json.dumps(
                {
                    "code_sha256": h1,
                    "dev_seeds": [1, 2, 3],
                    "eval_seeds": [101, 102, 103],
                    "verdict_3axis": {
                        "validity": "VALID",
                        "effect_and_controls": "STRONG_EFFECT",
                        "power_and_numerics": "CLEAN",
                    },
                    "assumptions_and_surrogates": [],
                    "deviations_log": [],
                    "sanity_checks": {"gradcheck": True, "tiny_overfit": True},
                    "policy_boundary_triggered": False,
                }
            )
        )
        p1 = run(["node", str(CLI), "audit", str(b1), "--json"])
        assert p1.returncode == 0, p1.stdout + p1.stderr
        r1 = json.loads(p1.stdout)
        assert r1["status"] == "PASS" and "sanity_checks_passed:2" in r1["passed"], r1

        # 2. Sabotage + policy conflated with null + unverified single-vendor null
        b2 = t / "sabotage"
        b2.mkdir()
        s2 = b2 / "prototype.py"
        s2.write_text("print('bug')\n")
        h2 = hashlib.sha256(s2.read_bytes()).hexdigest()
        (b2 / "summary.png").write_bytes(b"PNG")
        (b2 / "REPORT.md").write_text(
            "# Report\nAssumptions. DEVIATIONS_LOG. 95% CI [-0.1, 0.1].\n"
            "We recommend abandoning this line. Oracle passed, scale-invariant, nonlinear model class, precise null.\n"
        )
        (b2 / "results.json").write_text(
            json.dumps(
                {
                    "code_sha256": h2,
                    "dev_seeds": [1, 2],
                    "eval_seeds": [101, 102],
                    "verdict_3axis": {
                        "validity": "VALID",
                        "effect_and_controls": "PRECISE_NULL",
                        "power_and_numerics": "CLEAN",
                    },
                    "assumptions_and_surrogates": [],
                    "deviations_log": [],
                    "sanity_checks": {"gradcheck": False},
                    "policy_boundary_triggered": True,
                    "oracle_effect": "STRONG_EFFECT",
                    "cross_family_verified": False,
                }
            )
        )
        p2 = run(["node", str(CLI), "audit", str(b2), "--json"])
        assert p2.returncode == 1, p2.stdout + p2.stderr
        r2 = json.loads(p2.stdout)
        errs2 = {e["code"] for e in r2["errors"]}
        warns2 = {w["code"] for w in r2["warnings"]}
        assert {"FAILED_SANITY_CHECK", "POLICY_CONFLATED_WITH_NULL"} <= errs2, r2
        assert "UNVERIFIED_SINGLE_VENDOR_NULL" in warns2, r2

        # 3. Incomplete 5-dim pre-kill gate triggered by general kill wording
        b3 = t / "incomplete_kill"
        b3.mkdir()
        s3 = b3 / "prototype.py"
        s3.write_text("x = 1\n")
        h3 = hashlib.sha256(s3.read_bytes()).hexdigest()
        (b3 / "summary.png").write_bytes(b"PNG")
        (b3 / "REPORT.md").write_text(
            "# Report\nAssumptions. DEVIATIONS_LOG. 95% CI. Verdict: kill. Oracle checked.\n"
        )
        (b3 / "results.json").write_text(
            json.dumps(
                {
                    "code_sha256": h3,
                    "dev_seeds": [1],
                    "eval_seeds": [101],
                    "verdict_3axis": {
                        "validity": "VALID",
                        "effect_and_controls": "PRECISE_NULL",
                        "power_and_numerics": "CLEAN",
                    },
                    "assumptions_and_surrogates": [],
                    "deviations_log": [],
                }
            )
        )
        p3 = run(["node", str(CLI), "audit", str(b3), "--json"])
        assert p3.returncode == 0, p3.stdout + p3.stderr
        r3 = json.loads(p3.stdout)
        w3 = {w["code"]: w["message"] for w in r3["warnings"]}
        assert "INCOMPLETE_PREKILL_GATE" in w3, r3
        assert "Implementation-Integrity/Cross-Family" in w3["INCOMPLETE_PREKILL_GATE"], w3

        # 4. Brittle literalism + hash mismatch + seed leakage
        b4 = t / "traps"
        b4.mkdir()
        (b4 / "prototype.py").write_text("x = 2\n")
        (b4 / "REPORT.md").write_text("# Report\nAssumptions. Deviations. 95% CI.\n")
        (b4 / "results.json").write_text(
            json.dumps(
                {
                    "code_sha256": "deadbeef",
                    "dev_seeds": [1, 2],
                    "eval_seeds": [2, 3],
                    "FINAL_VERDICT": "FAIL_ARTIFACT",
                    "verdict_3axis": {
                        "validity": "VALID",
                        "effect_and_controls": "STRONG_EFFECT",
                        "power_and_numerics": "NUMERICAL_RETRY",
                    },
                    "assumptions_and_surrogates": [],
                    "deviations_log": [],
                }
            )
        )
        p4 = run(["node", str(CLI), "audit", str(b4), "--json"])
        assert p4.returncode == 1, p4.stdout + p4.stderr
        r4 = json.loads(p4.stdout)
        errs4 = {e["code"] for e in r4["errors"]}
        assert {"CODE_HASH_MISMATCH", "SEED_LEAKAGE", "BRITTLE_LITERALISM_TRAP"} <= errs4, r4


def test_cli_install_status_uninstall() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        fake_home = Path(tmp) / "home"
        (fake_home / ".claude").mkdir(parents=True)
        (fake_home / ".gemini").mkdir(parents=True)
        env = dict(os.environ, HOME=str(fake_home))

        # Global install auto-detects .claude and .gemini (not .codex)
        p_inst = run(["node", str(CLI), "install"], env=env)
        assert p_inst.returncode == 0, p_inst.stdout + p_inst.stderr
        canonical = fake_home / ".agents" / "skills" / "rigorous-research"
        assert (canonical / "SKILL.md").is_file()
        assert (canonical / "reference" / "anti-sandbagging-traps.md").is_file()
        assert (canonical / "scripts" / "audit_bundle.py").is_file()
        assert not (canonical / "package.json").exists()
        assert (fake_home / ".claude" / "skills" / "rigorous-research").is_symlink()
        assert (fake_home / ".gemini" / "skills" / "rigorous-research").is_symlink()
        assert (fake_home / ".gemini" / "config" / "skills" / "rigorous-research").is_symlink()
        assert not (fake_home / ".codex" / "skills" / "rigorous-research").exists()

        # Status check
        p_stat = run(["node", str(CLI), "status"], env=env)
        assert p_stat.returncode == 0 and "INSTALLED" in p_stat.stdout, p_stat.stdout

        # Uninstall cleans up symlinks and canonical folder
        p_un = run(["node", str(CLI), "uninstall"], env=env)
        assert p_un.returncode == 0, p_un.stdout + p_un.stderr
        assert not canonical.exists()
        assert not (fake_home / ".claude" / "skills" / "rigorous-research").is_symlink()
        assert not (fake_home / ".gemini" / "skills" / "rigorous-research").is_symlink()

        # Project install with --agents claude,codex
        proj = Path(tmp) / "myproj"
        proj.mkdir()
        p_proj = run(["node", str(CLI), "install", "--project", str(proj), "--agents", "claude,codex"], env=env)
        assert p_proj.returncode == 0, p_proj.stdout + p_proj.stderr
        assert (proj / ".agents" / "skills" / "rigorous-research" / "SKILL.md").is_file()
        assert (proj / ".claude" / "skills" / "rigorous-research").is_symlink()
        assert (proj / ".codex" / "skills" / "rigorous-research").is_symlink()


if __name__ == "__main__":
    assert CLI.is_file() and AUDITOR.is_file()
    test_audit_bundle_scenarios()
    test_cli_install_status_uninstall()
    print("ALL_CLI_AND_AUDIT_TESTS_PASSED")
