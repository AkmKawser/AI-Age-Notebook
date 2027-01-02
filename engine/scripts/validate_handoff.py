"""Validate multi-agent handoff JSON payloads against multi_agent/schemas/*.schema.json.

Uses only the Python standard library so it works locally and in GitHub Actions CI
without extra installs.

Usage:
    python engine/scripts/validate_handoff.py <schema_name> <payload.json>
    python engine/scripts/validate_handoff.py audit_report path/to/audit_report.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
SCHEMA_DIR = REPO / "multi_agent" / "schemas"


def load_schema(schema_name: str) -> dict[str, Any]:
    """Load a schema by short name (e.g., 'audit_report') or file path."""
    p = Path(schema_name)
    if not p.exists():
        filename = schema_name if schema_name.endswith(".schema.json") else f"{schema_name}.schema.json"
        p = SCHEMA_DIR / filename
    if not p.exists():
        raise FileNotFoundError(f"Schema not found: {schema_name} (looked in {SCHEMA_DIR})")
    return json.loads(p.read_text(encoding="utf-8-sig"))


def _matches_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def validate_payload(payload: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    """Return a list of human-readable validation error strings (empty = valid)."""
    errors: list[str] = []

    expected_type = schema.get("type")
    if expected_type and not _matches_type(payload, expected_type):
        return [f"{path}: expected type '{expected_type}', got '{type(payload).__name__}'"]

    if "enum" in schema and payload not in schema["enum"]:
        errors.append(f"{path}: value {payload!r} not in allowed enum {schema['enum']}")

    if isinstance(payload, dict):
        for req in schema.get("required", []):
            if req not in payload:
                errors.append(f"{path}: missing required key '{req}'")

        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for k in payload:
                if k not in props:
                    errors.append(f"{path}: unexpected key '{k}'")

        for k, subschema in props.items():
            if k in payload:
                errors.extend(validate_payload(payload[k], subschema, f"{path}.{k}"))

    elif isinstance(payload, list):
        min_items = schema.get("minItems")
        if min_items is not None and len(payload) < min_items:
            errors.append(f"{path}: expected at least {min_items} items, got {len(payload)}")
        item_schema = schema.get("items")
        if item_schema:
            for idx, item in enumerate(payload):
                errors.extend(validate_payload(item, item_schema, f"{path}[{idx}]"))

    elif isinstance(payload, str):
        min_len = schema.get("minLength")
        if min_len is not None and len(payload.strip()) < min_len:
            errors.append(f"{path}: string length < {min_len} ({payload!r})")

    elif isinstance(payload, (int, float)) and not isinstance(payload, bool):
        minimum = schema.get("minimum")
        maximum = schema.get("maximum")
        if minimum is not None and payload < minimum:
            errors.append(f"{path}: value {payload} < minimum {minimum}")
        if maximum is not None and payload > maximum:
            errors.append(f"{path}: value {payload} > maximum {maximum}")

    return errors


def validate_file(schema_name: str, payload_path: str | Path) -> list[str]:
    schema = load_schema(schema_name)
    payload = json.loads(Path(payload_path).read_text(encoding="utf-8-sig"))
    return validate_payload(payload, schema)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a multi-agent handoff JSON file.")
    parser.add_argument("schema", help="Schema name (e.g. research_bundle, note_draft, audit_report, publish_receipt)")
    parser.add_argument("payload", help="Path to JSON payload file")
    args = parser.parse_args(argv)

    errors = validate_file(args.schema, args.payload)
    if errors:
        print(f"FAIL ({args.schema}): {len(errors)} error(s)")
        for err in errors:
            print(f"  - {err}")
        return 1
    print(f"PASS ({args.schema}): {args.payload}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
