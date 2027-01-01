#!/usr/bin/env python3
"""
Deterministic evals for boar-mcp-lab using versioned synthetic golden set.

Runs evals against the golden set (evals/golden_set.yaml) and produces
a reproducible report. Exit code 0 = all pass, 1 = any regression/failure.

Usage:
    python evals/run_evals.py              # Run all evals
    python evals/run_evals.py --report     # Generate detailed report
    python evals/run_evals.py --version    # Show golden set version
"""

import asyncio
import json
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from mcp.client import Client
from server import make_server

GOLDEN_SET_PATH = Path(__file__).parent / "golden_set.yaml"


def load_golden_set() -> Dict[str, Any]:
    """Load the versioned golden set."""
    with open(GOLDEN_SET_PATH, "r") as f:
        return yaml.safe_load(f)


def check_contains(text: str, expected_contains: List[str]) -> List[str]:
    """Check if all expected strings are in text. Returns missing items."""
    missing = []
    for expected in expected_contains:
        if expected not in text:
            missing.append(expected)
    return missing


async def run_tool_evals(server, golden: Dict) -> List[Dict]:
    """Run tool evals against golden set."""
    results = []
    async with Client(server, raise_exceptions=True) as client:
        for test_case in golden.get("tools", {}).get("get_scan_status", []):
            name = test_case["name"]
            input_args = test_case.get("input", {})
            expected = test_case.get("expected", {})
            desc = test_case.get("description", "")

            result = {
                "name": name,
                "category": "tool",
                "description": desc,
                "passed": False,
                "details": {},
                "error": None,
            }

            try:
                response = await client.call_tool("get_scan_status", input_args)

                # Check is_error
                if response.is_error != expected.get("is_error", False):
                    result["error"] = f"is_error mismatch: got {response.is_error}, expected {expected.get('is_error')}"
                    results.append(result)
                    continue

                if expected.get("is_error"):
                    # Expected error case - passed if error was raised
                    result["passed"] = True
                    result["details"]["error_received"] = True
                    results.append(result)
                    continue

                # Success case - check content
                if not response.content:
                    result["error"] = "No content returned"
                    results.append(result)
                    continue

                content = response.content[0]
                if content.type != expected.get("content_type", "text"):
                    result["error"] = f"Content type mismatch: got {content.type}, expected {expected.get('content_type')}"
                    results.append(result)
                    continue

                text = content.text
                missing = check_contains(text, expected.get("contains", []))
                if missing:
                    result["error"] = f"Missing expected strings: {missing}"
                    result["details"]["response_text"] = text
                    results.append(result)
                    continue

                result["passed"] = True
                result["details"]["response_text"] = text

            except Exception as e:
                if expected.get("is_error"):
                    # Expected error
                    result["passed"] = True
                    result["details"]["expected_error"] = str(e)
                else:
                    result["error"] = f"Unexpected exception: {type(e).__name__}: {e}"
                    result["details"]["traceback"] = traceback.format_exc()

            results.append(result)

    return results


async def run_resource_evals(server, golden: Dict) -> List[Dict]:
    """Run resource evals against golden set."""
    results = []
    async with Client(server, raise_exceptions=True) as client:
        for test_case in golden.get("resources", {}).get("findings", []):
            name = test_case["name"]
            uri = test_case["uri"]
            expected = test_case.get("expected", {})
            desc = test_case.get("description", "")

            result = {
                "name": name,
                "category": "resource",
                "description": desc,
                "passed": False,
                "details": {},
                "error": None,
            }

            try:
                content = await client.read_resource(uri)

                if expected.get("error"):
                    result["error"] = f"Expected error but got success: {content}"
                    results.append(result)
                    continue

                if not content.contents:
                    result["error"] = "No contents returned"
                    results.append(result)
                    continue

                resource_content = content.contents[0]
                if resource_content.mime_type != expected.get("mime_type", "application/json"):
                    result["error"] = f"MIME type mismatch: got {resource_content.mime_type}, expected {expected.get('mime_type')}"
                    results.append(result)
                    continue

                text = resource_content.text
                missing = check_contains(text, expected.get("contains", []))
                if missing:
                    result["error"] = f"Missing expected strings: {missing}"
                    result["details"]["response_text"] = text
                    results.append(result)
                    continue

                result["passed"] = True
                result["details"]["response_text"] = text
                result["details"]["uri"] = str(resource_content.uri)
                result["details"]["mime_type"] = resource_content.mime_type

            except Exception as e:
                if expected.get("error"):
                    result["passed"] = True
                    result["details"]["expected_error"] = str(e)
                else:
                    result["error"] = f"Unexpected exception: {type(e).__name__}: {e}"
                    result["details"]["traceback"] = traceback.format_exc()

            results.append(result)

    return results


async def run_prompt_evals(server, golden: Dict) -> List[Dict]:
    """Run prompt evals against golden set."""
    results = []
    async with Client(server, raise_exceptions=True) as client:
        for test_case in golden.get("prompts", {}).get("summarize_scan", []):
            name = test_case["name"]
            arguments = test_case.get("arguments", {})
            expected = test_case.get("expected", {})
            desc = test_case.get("description", "")

            result = {
                "name": name,
                "category": "prompt",
                "description": desc,
                "passed": False,
                "details": {},
                "error": None,
            }

            try:
                response = await client.get_prompt("summarize_scan", arguments)

                if response.description != expected.get("description"):
                    result["error"] = f"Description mismatch: got {response.description}, expected {expected.get('description')}"
                    results.append(result)
                    continue

                if len(response.messages) != expected.get("message_count", 1):
                    result["error"] = f"Message count mismatch: got {len(response.messages)}, expected {expected.get('message_count')}"
                    results.append(result)
                    continue

                message = response.messages[0]
                if message.role != expected.get("role", "user"):
                    result["error"] = f"Role mismatch: got {message.role}, expected {expected.get('role')}"
                    results.append(result)
                    continue

                text = message.content.text
                missing = check_contains(text, expected.get("contains", []))
                if missing:
                    result["error"] = f"Missing expected strings: {missing}"
                    result["details"]["prompt_text"] = text
                    results.append(result)
                    continue

                result["passed"] = True
                result["details"]["prompt_text"] = text

            except Exception as e:
                result["error"] = f"Unexpected exception: {type(e).__name__}: {e}"
                result["details"]["traceback"] = traceback.format_exc()

            results.append(result)

    return results


async def run_schema_evals(server, golden: Dict) -> List[Dict]:
    """Run schema validation evals."""
    results = []
    async with Client(server, raise_exceptions=True) as client:
        # Tool schema
        tool_schema = golden.get("schemas", {}).get("tool_get_scan_status", {})
        tools_result = await client.list_tools()
        tool = next((t for t in tools_result.tools if t.name == tool_schema.get("name")), None)

        result = {
            "name": "schema_tool_get_scan_status",
            "category": "schema",
            "description": "Tool schema validation",
            "passed": False,
            "details": {},
            "error": None,
        }

        if not tool:
            result["error"] = f"Tool {tool_schema.get('name')} not found"
            results.append(result)
        else:
            # Validate schema
            expected_schema = tool_schema.get("input_schema", {})
            actual_schema = tool.input_schema

            if actual_schema.get("type") != expected_schema.get("type"):
                result["error"] = f"Schema type mismatch: {actual_schema.get('type')} != {expected_schema.get('type')}"
            elif actual_schema.get("properties") != expected_schema.get("properties"):
                result["error"] = f"Schema properties mismatch"
            else:
                result["passed"] = True
                result["details"]["actual_schema"] = actual_schema

            results.append(result)

        # Resource template schema
        resource_schema = golden.get("schemas", {}).get("resource_findings_template", {})
        resources_result = await client.list_resource_templates()
        resource = next((r for r in resources_result.resource_templates if str(r.uri_template) == resource_schema.get("uri_template")), None)

        result = {
            "name": "schema_resource_findings_template",
            "category": "schema",
            "description": "Resource template schema validation",
            "passed": False,
            "details": {},
            "error": None,
        }

        if not resource:
            result["error"] = f"Resource template {resource_schema.get('uri_template')} not found"
            results.append(result)
        else:
            if str(resource.uri_template) != resource_schema.get("uri_template"):
                result["error"] = f"URI template mismatch"
            elif resource.name != resource_schema.get("name"):
                result["error"] = f"Name mismatch: {resource.name} != {resource_schema.get('name')}"
            elif resource.description != resource_schema.get("description"):
                result["error"] = f"Description mismatch"
            elif resource.mime_type != resource_schema.get("mime_type"):
                result["error"] = f"MIME type mismatch: {resource.mime_type} != {resource_schema.get('mime_type')}"
            else:
                result["passed"] = True
                result["details"]["actual"] = {
                    "uri_template": str(resource.uri_template),
                    "name": resource.name,
                    "description": resource.description,
                    "mime_type": resource.mime_type,
                }
            results.append(result)

        # Prompt schema
        prompt_schema = golden.get("schemas", {}).get("prompt_summarize_scan", {})
        prompts_result = await client.list_prompts()
        prompt = next((p for p in prompts_result.prompts if p.name == prompt_schema.get("name")), None)

        result = {
            "name": "schema_prompt_summarize_scan",
            "category": "schema",
            "description": "Prompt schema validation",
            "passed": False,
            "details": {},
            "error": None,
        }

        if not prompt:
            result["error"] = f"Prompt {prompt_schema.get('name')} not found"
            results.append(result)
        else:
            if prompt.name != prompt_schema.get("name"):
                result["error"] = f"Name mismatch"
            elif prompt.description != prompt_schema.get("description"):
                result["error"] = f"Description mismatch"
            else:
                # Check arguments
                expected_args = prompt_schema.get("arguments", [])
                actual_args = prompt.arguments
                if len(actual_args) != len(expected_args):
                    result["error"] = f"Argument count mismatch: {len(actual_args)} != {len(expected_args)}"
                else:
                    all_match = True
                    for exp, act in zip(expected_args, actual_args):
                        if exp.get("name") != act.name or exp.get("required") != act.required:
                            all_match = False
                            break
                    if not all_match:
                        result["error"] = f"Arguments mismatch"
                    else:
                        result["passed"] = True
                        result["details"]["actual"] = {
                            "name": prompt.name,
                            "description": prompt.description,
                            "arguments": [{"name": a.name, "required": a.required} for a in actual_args],
                        }
            results.append(result)

    return results


def generate_report(golden: Dict, all_results: List[Dict], verbose: bool = False) -> str:
    """Generate a human-readable eval report."""
    lines = []
    lines.append("=" * 70)
    lines.append("BOAR-MCP-LAB DETERMINISTIC EVALS REPORT")
    lines.append("=" * 70)
    lines.append(f"Golden Set Version: {golden.get('version', 'unknown')}")
    lines.append(f"Golden Set Created: {golden.get('created', 'unknown')}")
    lines.append("")

    # Summary
    total = len(all_results)
    passed = sum(1 for r in all_results if r["passed"])
    failed = total - passed

    lines.append(f"Total Tests: {total}")
    lines.append(f"Passed: {passed}")
    lines.append(f"Failed: {failed}")
    lines.append(f"Success Rate: {passed/total*100:.1f}%")
    lines.append("")

    # By category
    by_category = {}
    for r in all_results:
        cat = r["category"]
        if cat not in by_category:
            by_category[cat] = {"total": 0, "passed": 0, "failed": 0}
        by_category[cat]["total"] += 1
        if r["passed"]:
            by_category[cat]["passed"] += 1
        else:
            by_category[cat]["failed"] += 1

    lines.append("By Category:")
    for cat, stats in by_category.items():
        lines.append(f"  {cat}: {stats['passed']}/{stats['total']} passed")
    lines.append("")

    # Details
    lines.append("-" * 70)
    lines.append("DETAILS")
    lines.append("-" * 70)

    for r in all_results:
        status = "✓ PASS" if r["passed"] else "✗ FAIL"
        lines.append(f"\n{status} | {r['category'].upper()} | {r['name']}")
        lines.append(f"  Description: {r['description']}")

        if r["passed"]:
            if verbose:
                for key, val in r.get("details", {}).items():
                    if isinstance(val, str) and len(val) > 200:
                        lines.append(f"  {key}: {val[:200]}... (truncated)")
                    else:
                        lines.append(f"  {key}: {val}")
        else:
            lines.append(f"  ERROR: {r['error']}")
            if verbose and "details" in r:
                for key, val in r["details"].items():
                    if key != "traceback":
                        lines.append(f"  {key}: {val}")

    lines.append("")
    lines.append("=" * 70)
    if failed == 0:
        lines.append("ALL EVALS PASSED - No regressions detected")
    else:
        lines.append(f"REGRESSION DETECTED - {failed} test(s) failed")
    lines.append("=" * 70)

    return "\n".join(lines)


async def main() -> int:
    """Main eval runner."""
    import argparse

    parser = argparse.ArgumentParser(description="Run deterministic evals")
    parser.add_argument("--report", action="store_true", help="Generate detailed report")
    parser.add_argument("--version", action="store_true", help="Show golden set version")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    golden = load_golden_set()

    if args.version:
        print(f"Golden Set Version: {golden.get('version')}")
        return 0

    server = make_server()

    print(f"Running evals against Golden Set v{golden.get('version')}...")
    print()

    # Run all eval categories
    tool_results = await run_tool_evals(server, golden)
    resource_results = await run_resource_evals(server, golden)
    prompt_results = await run_prompt_evals(server, golden)
    schema_results = await run_schema_evals(server, golden)

    all_results = tool_results + resource_results + prompt_results + schema_results

    if args.json:
        print(json.dumps({
            "golden_set_version": golden.get("version"),
            "results": all_results,
        }, indent=2))
        return 0

    report = generate_report(golden, all_results, verbose=args.verbose)
    print(report)

    if args.report:
        # Write detailed report to file
        report_path = Path(__file__).parent / "eval_report.txt"
        with open(report_path, "w") as f:
            f.write(report)
        print(f"\nDetailed report written to: {report_path}")

    failed = sum(1 for r in all_results if not r["passed"])
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)