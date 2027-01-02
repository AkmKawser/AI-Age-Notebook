"""Lightweight per-note checkpoint state machine, trace logger, and token/cost tracker.

Provides LangGraph-style resumable checkpoints (PENDING -> RESEARCHED -> DRAFTED ->
BUILT -> AUDITED -> PUBLISHED), unified trace_id observability, and per-task token/cost
accounting without heavy framework dependencies.

State files:
    engine/state/pipeline_runs.json    - latest resumable state per note
    engine/state/pipeline_traces.jsonl - append-only structured execution trace log

Usage:
    python engine/scripts/pipeline_state.py start --note "AF 0.6" --title "Request-Response Lifecycle & APIs"
    python engine/scripts/pipeline_state.py step --note "AF 0.6" --stage RESEARCHED --agent research-source --duration-ms 4200 --tokens-in 3200 --tokens-out 850 --cost-usd 0.012
    python engine/scripts/pipeline_state.py status
    python engine/scripts/pipeline_state.py summary
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
import uuid
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
STATE_DIR = REPO / "engine" / "state"
RUNS_PATH = STATE_DIR / "pipeline_runs.json"
TRACES_PATH = STATE_DIR / "pipeline_traces.jsonl"

STAGES = ("PENDING", "RESEARCHED", "DRAFTED", "BUILT", "AUDITED", "PUBLISHED", "FAILED")


def _now_iso() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def load_runs(path: Path = RUNS_PATH) -> dict[str, Any]:
    if not path.exists():
        return {"updated_at": _now_iso(), "notes": {}}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def save_runs(data: dict[str, Any], path: Path = RUNS_PATH) -> None:
    data["updated_at"] = _now_iso()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def append_trace(event: dict[str, Any], path: Path = TRACES_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def start_note(
    note_code: str,
    title: str,
    mode: str = "multi-agent",
    trace_id: str | None = None,
    runs_path: Path = RUNS_PATH,
    traces_path: Path = TRACES_PATH,
) -> dict[str, Any]:
    runs = load_runs(runs_path)
    tid = trace_id or f"tr-{uuid.uuid4().hex[:12]}"
    entry = {
        "note_code": note_code,
        "title": title,
        "mode": mode,
        "trace_id": tid,
        "stage": "PENDING",
        "retries": 0,
        "tokens_in": 0,
        "tokens_out": 0,
        "tool_calls": 0,
        "duration_ms": 0,
        "cost_usd": 0.0,
        "artifacts": {},
        "last_error": "",
        "started_at": _now_iso(),
        "updated_at": _now_iso(),
    }
    runs["notes"][note_code] = entry
    save_runs(runs, runs_path)
    append_trace({"ts": _now_iso(), "trace_id": tid, "note_code": note_code, "event": "start", "stage": "PENDING", "mode": mode}, traces_path)
    return entry


def record_step(
    note_code: str,
    stage: str,
    agent: str,
    status: str = "OK",
    duration_ms: int = 0,
    tokens_in: int = 0,
    tokens_out: int = 0,
    tool_calls: int = 0,
    cost_usd: float = 0.0,
    artifact: str = "",
    error: str = "",
    is_retry: bool = False,
    runs_path: Path = RUNS_PATH,
    traces_path: Path = TRACES_PATH,
) -> dict[str, Any]:
    stage_u = stage.upper()
    if stage_u not in STAGES:
        raise ValueError(f"Invalid stage '{stage}'. Must be one of {STAGES}")

    runs = load_runs(runs_path)
    if note_code not in runs["notes"]:
        raise KeyError(f"Note '{note_code}' not initialized. Run start first.")

    entry = runs["notes"][note_code]
    entry["stage"] = stage_u
    entry["duration_ms"] = int(entry.get("duration_ms", 0)) + int(duration_ms)
    entry["tokens_in"] = int(entry.get("tokens_in", 0)) + int(tokens_in)
    entry["tokens_out"] = int(entry.get("tokens_out", 0)) + int(tokens_out)
    entry["tool_calls"] = int(entry.get("tool_calls", 0)) + int(tool_calls)
    entry["cost_usd"] = round(float(entry.get("cost_usd", 0.0)) + float(cost_usd), 6)
    if is_retry:
        entry["retries"] = int(entry.get("retries", 0)) + 1
    if artifact:
        entry.setdefault("artifacts", {})[stage_u] = artifact
    entry["last_error"] = error
    entry["updated_at"] = _now_iso()

    save_runs(runs, runs_path)
    append_trace(
        {
            "ts": _now_iso(),
            "trace_id": entry["trace_id"],
            "note_code": note_code,
            "event": "step",
            "agent": agent,
            "stage": stage_u,
            "status": status,
            "duration_ms": duration_ms,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "tool_calls": tool_calls,
            "cost_usd": round(float(cost_usd), 6),
            "retry": is_retry,
            "artifact": artifact,
            "error": error,
        },
        traces_path,
    )
    return entry


def cost_summary(runs_path: Path = RUNS_PATH) -> dict[str, Any]:
    runs = load_runs(runs_path)
    notes = list(runs.get("notes", {}).values())
    total_cost = round(sum(float(n.get("cost_usd", 0.0)) for n in notes), 6)
    total_in = sum(int(n.get("tokens_in", 0)) for n in notes)
    total_out = sum(int(n.get("tokens_out", 0)) for n in notes)
    total_tools = sum(int(n.get("tool_calls", 0)) for n in notes)
    total_retries = sum(int(n.get("retries", 0)) for n in notes)
    published = sum(1 for n in notes if n.get("stage") == "PUBLISHED")
    return {
        "total_notes": len(notes),
        "published_notes": published,
        "total_tokens_in": total_in,
        "total_tokens_out": total_out,
        "total_tool_calls": total_tools,
        "total_retries": total_retries,
        "total_cost_usd": total_cost,
        "avg_cost_per_published_usd": round(total_cost / published, 6) if published else 0.0,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Checkpoint state machine, tracer & cost tracker.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_start = sub.add_parser("start", help="Initialize checkpoint for a note")
    p_start.add_argument("--note", required=True)
    p_start.add_argument("--title", required=True)
    p_start.add_argument("--mode", default="multi-agent")
    p_start.add_argument("--trace-id", default=None)

    p_step = sub.add_parser("step", help="Record a stage transition & telemetry")
    p_step.add_argument("--note", required=True)
    p_step.add_argument("--stage", required=True, choices=STAGES)
    p_step.add_argument("--agent", required=True)
    p_step.add_argument("--status", default="OK")
    p_step.add_argument("--duration-ms", type=int, default=0)
    p_step.add_argument("--tokens-in", type=int, default=0)
    p_step.add_argument("--tokens-out", type=int, default=0)
    p_step.add_argument("--tool-calls", type=int, default=0)
    p_step.add_argument("--cost-usd", type=float, default=0.0)
    p_step.add_argument("--artifact", default="")
    p_step.add_argument("--error", default="")
    p_step.add_argument("--retry", action="store_true")

    sub.add_parser("status", help="Show current checkpoint status for all tracked notes")
    sub.add_parser("summary", help="Show aggregate token/cost/retry summary")

    args = parser.parse_args(argv)
    if args.cmd == "start":
        print(json.dumps(start_note(args.note, args.title, args.mode, args.trace_id), indent=2))
    elif args.cmd == "step":
        print(
            json.dumps(
                record_step(
                    args.note,
                    args.stage,
                    args.agent,
                    status=args.status,
                    duration_ms=args.duration_ms,
                    tokens_in=args.tokens_in,
                    tokens_out=args.tokens_out,
                    tool_calls=args.tool_calls,
                    cost_usd=args.cost_usd,
                    artifact=args.artifact,
                    error=args.error,
                    is_retry=args.retry,
                ),
                indent=2,
            )
        )
    elif args.cmd == "status":
        print(json.dumps(load_runs(), indent=2))
    elif args.cmd == "summary":
        print(json.dumps(cost_summary(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
