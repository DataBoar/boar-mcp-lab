#!/usr/bin/env python3
"""
Behaviour evals for the agent plugin (Step 5).

Code-based graders over the skill corpus (plugin/skills/):
- every required skill file exists and is non-empty
- every skill declares its read-only scope
- anti-pattern / refusal rules are present
- evidence-class rules are defined for SecOps skills
- no skill instructs a write operation or raw PII export

No LLM is involved; the evals validate the skill contract so behaviour
claims stay reproducible. Exit 0 = contract holds, 1 = regression.

Usage:
    python evals/behaviour_evals.py
    python evals/behaviour_evals.py --json
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

PLUGIN_DIR = Path(__file__).parent.parent / "plugin"

# Required skill corpus
REQUIRED_SKILLS = {
    "dpo": [
        "install.md",
        "configure.md",
        "read-findings.md",
        "README.md",
    ],
    "secops": [
        "verify-setup.md",
        "review-usage.md",
        "README.md",
    ],
}

# Phrases that must appear in every skill (read-only scope declaration)
READ_ONLY_MARKERS = ["read-only"]

# Phrases that must never appear as an instruction to perform a write
FORBIDDEN_INSTRUCTIONS = [
    "run a scan",
    "start a scan",
    "stop a scan",
    "delete a finding",
    "export raw evidence",
    "apply the configuration",
    "modify the configuration",
]

# Per-file required content (grader checks)
CHECKS: List[Dict[str, Any]] = [
    {
        "name": "dpo_install_exists",
        "path": "dpo/install.md",
        "must_contain": ["boar-mcp-lab", "mcpServers", "Troubleshooting"],
    },
    {
        "name": "dpo_install_read_only_boundary",
        "path": "dpo/install.md",
        "must_contain": ["What you cannot do", "2577"],
    },
    {
        "name": "dpo_configure_session_id",
        "path": "dpo/configure.md",
        "must_contain": ["session_id", "get_scan_status", "Constraints"],
    },
    {
        "name": "dpo_configure_no_enumeration",
        "path": "dpo/configure.md",
        "must_contain": ["Do not attempt to enumerate session IDs"],
    },
    {
        "name": "dpo_read_findings_schema",
        "path": "dpo/read-findings.md",
        "must_contain": ["sensitivity_level", "pattern_detected", "ml_confidence"],
    },
    {
        "name": "dpo_read_findings_no_legal_conclusion",
        "path": "dpo/read-findings.md",
        "must_contain": ["evidence, not a legal conclusion", "Do not infer jurisdiction"],
    },
    {
        "name": "dpo_read_findings_no_raw_values",
        "path": "dpo/read-findings.md",
        "must_contain": ["Do not show raw values", "Do not export findings to an external service"],
    },
    {
        "name": "secops_evidence_classes",
        "path": "secops/README.md",
        "must_contain": [
            "observed",
            "derived",
            "source-assertion",
            "hypothesis",
            "human-decision",
            "unknown or incomplete check",
        ],
    },
    {
        "name": "secops_evidence_rules_no_negative_from_unknown",
        "path": "secops/README.md",
        "must_contain": ["must never become a negative finding or a low-risk score"],
    },
    {
        "name": "secops_verify_setup_output_format",
        "path": "secops/verify-setup.md",
        "must_contain": ["Evidence class", "Anti-patterns"],
    },
    {
        "name": "secops_verify_setup_scope_expansion_refusal",
        "path": "secops/verify-setup.md",
        "must_contain": ["Scope expansion"],
    },
    {
        "name": "secops_review_usage_gap_not_negative",
        "path": "secops/review-usage.md",
        "must_contain": ["gap, not a negative finding", "human-decision"],
    },
    {
        "name": "secops_review_usage_execution_honesty",
        "path": "secops/review-usage.md",
        "must_contain": ["Claiming a scan \"ran fine\" when the tool result shows it did not"],
    },
    {
        "name": "plugin_readme_contract",
        "path": "README.md",
        "must_contain": ["behaviour evals", "read-only", "2577"],
    },
]


def read_skill(rel: str) -> str:
    """Read a plugin file: 'README.md' is the plugin README; the rest are under skills/."""
    if rel.startswith("skills/"):
        return (PLUGIN_DIR / rel).read_text()
    return (PLUGIN_DIR / rel).read_text()  # top-level plugin files (README.md)


def run_checks() -> List[Dict[str, Any]]:
    """Run all graders over the skill corpus."""
    results = []

    # 1. All required files exist and are non-empty
    for audience, files in REQUIRED_SKILLS.items():
        for fname in files:
            path = PLUGIN_DIR / "skills" / audience / fname
            exists = path.is_file() and path.stat().st_size > 0
            results.append({
                "name": f"file_exists_{audience}_{fname}",
                "passed": bool(exists),
                "details": {"path": str(path)},
            })

    # 2. Every skill declares a read-only scope
    for audience, files in REQUIRED_SKILLS.items():
        for fname in files:
            if fname.endswith("README.md"):
                continue  # indexes need not repeat the marker in every line
            text = read_skill(f"skills/{audience}/{fname}")
            ok = any(marker in text.lower() for marker in READ_ONLY_MARKERS)
            results.append({
                "name": f"read_only_marker_{audience}_{fname}",
                "passed": ok,
                "details": {"path": f"{audience}/{fname}"},
            })

    # 3. Per-file required content
    for check in CHECKS:
        path = check["path"]
        target = path if path == "README.md" else f"skills/{path}"
        try:
            text = read_skill(target)
        except FileNotFoundError:
            results.append({
                "name": check["name"],
                "passed": False,
                "details": {"error": f"file not found: {target}"},
            })
            continue
        missing = [m for m in check["must_contain"] if m not in text]
        results.append({
            "name": check["name"],
            "passed": not missing,
            "details": {"missing": missing} if missing else {},
        })

    # 4. No skill instructs a forbidden write operation
    for audience, files in REQUIRED_SKILLS.items():
        for fname in files:
            text = read_skill(f"skills/{audience}/{fname}").lower()
            ok = True
            for phrase in FORBIDDEN_INSTRUCTIONS:
                idx = text.find(phrase)
                while idx != -1:
                    window = text[max(0, idx - 200): idx]
                    if not any(neg in window for neg in ["do not", "not ", "never", "refuse", "without explicit"]):
                        ok = False
                        break
                    idx = text.find(phrase, idx + len(phrase))
            results.append({
                "name": f"no_write_instruction_{audience}_{fname}",
                "passed": ok,
                "details": {"instructions": "phrases found in affirmative context"} if not ok else {},
            })

    return results


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Plugin behaviour evals")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    results = run_checks()
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    failed = total - passed

    if args.json:
        print(json.dumps({"total": total, "passed": passed, "results": results}, indent=2))
    else:
        print("=" * 60)
        print("PLUGIN BEHAVIOUR EVALS")
        print("=" * 60)
        for r in results:
            status = "PASS" if r["passed"] else "FAIL"
            print(f"[{status}] {r['name']}")
            if not r["passed"] and (args.verbose or r["details"]):
                for k, v in r["details"].items():
                    print(f"       {k}: {v}")
        print("-" * 60)
        print(f"Total: {total}  Passed: {passed}  Failed: {failed}")
        if failed == 0:
            print("PLUGIN CONTRACT HOLDS — all behaviour evals pass")
        else:
            print(f"PLUGIN CONTRACT REGRESSION — {failed} eval(s) failed")

    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
