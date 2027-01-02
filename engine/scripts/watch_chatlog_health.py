"""Monitor chat/chatLog.md freshness and Google Drive sync parity (Rule 174).

Does not replace watch_universal_rules.py; instead tracks whether agents are
actually updating local chat/chatLog.md (long-term memory) and whether Google Drive
('Chatlog (never delete)') has the exact matching copy.

State written to:
    engine/state/chatlog_health.json

Usage:
    python engine/scripts/watch_chatlog_health.py --once
    python engine/scripts/watch_chatlog_health.py --once --auto-sync
    pythonw engine/scripts/watch_chatlog_health.py --watch --auto-sync
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
CHAT_LOG = REPO / "chat" / "chatLog.md"
DRIVE_SYNC_STATE = REPO / "engine" / "state" / "chatlog_drive_sync.json"
HEALTH_PATH = REPO / "engine" / "state" / "chatlog_health.json"
SYNC_PS1 = REPO / "engine" / "scripts" / "sync_chatlog_drive.ps1"

DEFAULT_STALE_HOURS = 6.0
DEFAULT_POLL_SECONDS = 120
NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def _now_dt() -> datetime.datetime:
    return datetime.datetime.now().astimezone()


def _fmt_12h(dt: datetime.datetime) -> str:
    return dt.strftime("%Y-%m-%d %I:%M:%S %p")


def _read_drive_state() -> dict[str, Any]:
    if not DRIVE_SYNC_STATE.exists():
        return {}
    try:
        return json.loads(DRIVE_SYNC_STATE.read_text(encoding="utf-8-sig"))
    except Exception:
        return {}


def check_health(stale_hours: float = DEFAULT_STALE_HOURS, auto_sync: bool = False) -> dict[str, Any]:
    now = _now_dt()
    drive_state = _read_drive_state()
    drive_entry = (drive_state.get("files") or {}).get("chatLog.md") or {}
    drive_size = int(drive_entry.get("size") or 0)
    drive_id = str(drive_entry.get("id") or "")
    drive_updated_at = str(drive_state.get("updated_at") or "")

    if not CHAT_LOG.exists() or CHAT_LOG.stat().st_size == 0:
        report = {
            "checked_at": _fmt_12h(now),
            "status": "MISSING",
            "local_exists": False,
            "local_size": 0,
            "local_mtime": "",
            "hours_since_update": None,
            "drive_synced": False,
            "drive_size": drive_size,
            "drive_id": drive_id,
            "drive_updated_at": drive_updated_at,
            "stale_threshold_hours": stale_hours,
            "message": "Rule 174 alert: local chat/chatLog.md is missing or empty. Run sync_chatlog_drive.ps1 -Download.",
        }
        HEALTH_PATH.parent.mkdir(parents=True, exist_ok=True)
        HEALTH_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        return report

    st = CHAT_LOG.stat()
    local_size = int(st.st_size)
    mtime_dt = datetime.datetime.fromtimestamp(st.st_mtime).astimezone()
    hours_since = round((now - mtime_dt).total_seconds() / 3600.0, 2)
    drive_synced = (drive_size == local_size and bool(drive_id))
    auto_sync_result = ""

    if not drive_synced and auto_sync and SYNC_PS1.exists():
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SYNC_PS1), "-Upload"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW,
        )
        auto_sync_result = (proc.stdout + proc.stderr).strip()[:300]
        if proc.returncode == 0:
            drive_state = _read_drive_state()
            drive_entry = (drive_state.get("files") or {}).get("chatLog.md") or {}
            drive_size = int(drive_entry.get("size") or 0)
            drive_id = str(drive_entry.get("id") or "")
            drive_updated_at = str(drive_state.get("updated_at") or "")
            drive_synced = (drive_size == local_size and bool(drive_id))

    if not drive_synced:
        status = "DRIFT"
        msg = f"Local chatLog.md ({local_size} B) differs from Drive copy ({drive_size} B). Upload pending."
    elif hours_since > stale_hours:
        status = "STALE"
        msg = f"chatLog.md has not been updated for {hours_since}h (threshold: {stale_hours}h). Append session summary!"
    else:
        status = "HEALTHY"
        msg = f"chatLog.md is up to date ({hours_since}h old) and synced to Google Drive."

    report = {
        "checked_at": _fmt_12h(now),
        "status": status,
        "local_exists": True,
        "local_size": local_size,
        "local_mtime": _fmt_12h(mtime_dt),
        "hours_since_update": hours_since,
        "drive_synced": drive_synced,
        "drive_size": drive_size,
        "drive_id": drive_id,
        "drive_updated_at": drive_updated_at,
        "stale_threshold_hours": stale_hours,
        "auto_sync_result": auto_sync_result,
        "message": msg,
    }
    HEALTH_PATH.parent.mkdir(parents=True, exist_ok=True)
    HEALTH_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Monitor chat/chatLog.md freshness and Drive sync parity.")
    parser.add_argument("--once", action="store_true", help="Run one check and exit")
    parser.add_argument("--watch", action="store_true", help="Run continuously in the background")
    parser.add_argument("--auto-sync", action="store_true", help="Auto-upload to Drive if local size differs")
    parser.add_argument("--stale-hours", type=float, default=DEFAULT_STALE_HOURS)
    parser.add_argument("--interval", type=int, default=DEFAULT_POLL_SECONDS)
    args = parser.parse_args(argv)

    if args.watch and not args.once:
        while True:
            check_health(stale_hours=args.stale_hours, auto_sync=args.auto_sync)
            time.sleep(max(30, args.interval))
    else:
        report = check_health(stale_hours=args.stale_hours, auto_sync=args.auto_sync)
        print(json.dumps(report, indent=2))
        return 0 if report["status"] == "HEALTHY" else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
