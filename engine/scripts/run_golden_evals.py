"""Run frozen golden regression evals against handoff schemas and multi-agent invariants.

Verifies that schema contracts, routing config, and known historical failure modes
(e.g., unexplained terms, invalid Note Type, missing _NoteSourcesDB sync, missing trace_id)
are caught deterministically before shipping any prompt, rule, or config change.

Usage:
    python engine/scripts/run_golden_evals.py
    python engine/scripts/run_golden_evals.py --ci
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parents[1]
sys.path.insert(0, str(SCRIPTS))

import validate_handoff  # noqa: E402

CASES_PATH = REPO / "multi_agent" / "evals" / "golden_cases.json"
CONFIG_PATH = REPO / "multi_agent" / "config.json"


def run_evals(cases_path: Path = CASES_PATH) -> tuple[int, int, list[str]]:
    data = json.loads(cases_path.read_text(encoding="utf-8-sig"))
    cases = data.get("cases", [])
    passed = 0
    failed = 0
    failures: list[str] = []

    for case in cases:
        cid = case["id"]
        kind = case["kind"]
        expect_pass = bool(case["expect_pass"])

        if kind == "schema":
            schema = validate_handoff.load_schema(case["schema"])
            errs = validate_handoff.validate_payload(case["payload"], schema)
            actual_pass = len(errs) == 0
            detail = "; ".join(errs) if errs else "valid"
        elif kind == "config_routing":
            cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
            agents = {a["id"]: a for a in cfg.get("agents", [])}
            checks = []
            for agent_id, expected_tier in case.get("expected_tiers", {}).items():
                got = agents.get(agent_id, {}).get("model_tier")
                if got != expected_tier:
                    checks.append(f"{agent_id}: expected tier '{expected_tier}', got '{got}'")
            actual_pass = len(checks) == 0
            detail = "; ".join(checks) if checks else "tiers matched"
        else:
            actual_pass = False
            detail = f"unknown eval kind '{kind}'"

        if actual_pass == expect_pass:
            passed += 1
            print(f"PASS [{cid}] {case['name']} (expected={'PASS' if expect_pass else 'FAIL'}, got={'PASS' if actual_pass else 'FAIL'})")
        else:
            failed += 1
            msg = f"FAIL [{cid}] {case['name']}: expected={'PASS' if expect_pass else 'FAIL'}, got={'PASS' if actual_pass else 'FAIL'} ({detail})"
            print(msg)
            failures.append(msg)

    return passed, failed, failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run golden regression eval suite.")
    parser.add_argument("--ci", action="store_true", help="Exit non-zero on any failure")
    args = parser.parse_args(argv)

    passed, failed, _ = run_evals()
    print(f"\nGolden Eval Summary: {passed} passed, {failed} failed")
    if failed and args.ci:
        return 1
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
