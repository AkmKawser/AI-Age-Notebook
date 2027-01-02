"""Unit tests for handoff schema validation, checkpoint state machine, tracing, cost tracking, and golden evals."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

import pipeline_state  # noqa: E402
import run_golden_evals  # noqa: E402
import validate_handoff  # noqa: E402


class HandoffValidationTests(unittest.TestCase):
    def test_valid_audit_report_passes(self) -> None:
        schema = validate_handoff.load_schema("audit_report")
        payload = {
            "trace_id": "tr-test-001",
            "topic_code": "AF 0.6",
            "verdict": "PASS",
            "fresher_cold_read_pass": True,
            "unexplained_terms_found": [],
            "repetition_or_count_issues": [],
            "section5_real_code": True,
            "std_hash": "STD-12345678",
            "issues": [],
        }
        self.assertEqual(validate_handoff.validate_payload(payload, schema), [])

    def test_invalid_note_type_rejected(self) -> None:
        schema = validate_handoff.load_schema("note_draft")
        payload = {
            "trace_id": "tr-test-002",
            "topic_code": "AF 0.6",
            "title": "0.6 Test Note",
            "note_type": "Overview",  # Retired by Rule 137 / 182
            "docx_path": "scratch/test.docx",
            "steps_present": [0, 1, 2, 3, 4, 5, 6, 7, 8],
            "inline_source_tags_count": 2,
        }
        errors = validate_handoff.validate_payload(payload, schema)
        self.assertTrue(any("note_type" in e for e in errors))


class PipelineStateTests(unittest.TestCase):
    def test_checkpoint_trace_and_cost_accumulation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            runs = Path(td) / "runs.json"
            traces = Path(td) / "traces.jsonl"

            started = pipeline_state.start_note("AF 0.6", "Lifecycle", trace_id="tr-abc123", runs_path=runs, traces_path=traces)
            self.assertEqual(started["stage"], "PENDING")
            self.assertEqual(started["trace_id"], "tr-abc123")

            pipeline_state.record_step(
                "AF 0.6",
                "RESEARCHED",
                "research-source",
                duration_ms=1500,
                tokens_in=1000,
                tokens_out=300,
                tool_calls=2,
                cost_usd=0.005,
                runs_path=runs,
                traces_path=traces,
            )
            after = pipeline_state.record_step(
                "AF 0.6",
                "PUBLISHED",
                "cloud-publisher",
                duration_ms=900,
                tokens_in=400,
                tokens_out=100,
                tool_calls=3,
                cost_usd=0.002,
                is_retry=True,
                artifact="doc:12345",
                runs_path=runs,
                traces_path=traces,
            )
            self.assertEqual(after["stage"], "PUBLISHED")
            self.assertEqual(after["retries"], 1)
            self.assertEqual(after["tokens_in"], 1400)
            self.assertEqual(after["tool_calls"], 5)
            self.assertAlmostEqual(after["cost_usd"], 0.007, places=6)

            summary = pipeline_state.cost_summary(runs_path=runs)
            self.assertEqual(summary["published_notes"], 1)
            self.assertAlmostEqual(summary["avg_cost_per_published_usd"], 0.007, places=6)

            lines = [json.loads(line) for line in traces.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(len(lines), 3)
            self.assertTrue(all(line["trace_id"] == "tr-abc123" for line in lines))


class GoldenEvalTests(unittest.TestCase):
    def test_all_golden_evals_pass(self) -> None:
        passed, failed, failures = run_golden_evals.run_evals()
        self.assertEqual(failed, 0, f"Golden evals failed: {failures}")
        self.assertGreaterEqual(passed, 9)


if __name__ == "__main__":
    unittest.main()
