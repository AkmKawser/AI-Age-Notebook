"""Unified Sheet & Standards Watcher — merges watch_standards_sync.py and watch_sheet_drive_sync.py into one daemon.

Runs on a single paced 60s cycle to halve Master Google Sheet reads and keep both systems aligned:
  1. Dual-Track Standards Sync (`watch_standards_sync.scan(announce_on_drift=True)`): tracks Google Doc
     (Col I) and Google Slide (Col J) SHA8 fingerprints and refreshes `Standards Changelog` payloads.
  2. Two-Way Sheet <-> Drive Safety Sync (`watch_sheet_drive_sync.py --once --no-gui`): detects Sheet/Drive
     deletions (never auto-deletes) and logs metadata edits to `engine/state/sheet_memory.md`.

Keeps both original scripts intact as standalone CLI tools.

Usage:
    python engine/scripts/watch_sheet_standards.py --once
    python engine/scripts/watch_sheet_standards.py --watch
"""
from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
LOG_PATH = Path.home() / "watch_sheet_standards.log"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LOCK_PORT = 47816
INTERVAL_SECONDS = 60


def _run_once() -> None:
    try:
        sys.path.insert(0, str(SCRIPTS))
        import watch_standards_sync
        watch_standards_sync.scan(announce_on_drift=True)
    except Exception as e:
        LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} standards: {e!r}\n")

    try:
        done = subprocess.run(
            [sys.executable, str(SCRIPTS / "watch_sheet_drive_sync.py"), "--once", "--no-gui"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
            creationflags=NO_WINDOW,
        )
        if done.returncode != 0:
            LOG_PATH.open("a", encoding="utf-8").write(
                f"{time.ctime()} drive_sync exit {done.returncode}: {(done.stderr or done.stdout)[:300]}\n"
            )
    except Exception as e:
        LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} drive_sync: {e!r}\n")


def watch() -> None:
    lock = socket.socket()
    try:
        lock.bind(("127.0.0.1", LOCK_PORT))
    except OSError:
        return
    while True:
        try:
            _run_once()
        except Exception as e:
            LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} loop: {e!r}\n")
        time.sleep(INTERVAL_SECONDS)


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if arg == "--watch":
        watch()
        return 0
    _run_once()
    print("watch_sheet_standards: standards scan & sheet/drive sync completed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
