"""Unified Diagram Watcher — merges watch_diagram_store.py and watch_diagram_overlap.py into one daemon.

Monitors diagram scripts, SVG icon store, builders, and `.note` files. Whenever any file changes:
  1. Syncs the SVG icon store & gallery (`watch_diagram_store.sync()`).
  2. Runs the diagram overlap/defect checker (`watch_diagram_overlap.py --once`) in a fresh subprocess.

Keeps both original scripts intact as standalone CLI tools.

Usage:
    python engine/scripts/watch_diagrams.py --once
    python engine/scripts/watch_diagrams.py --watch
"""
from __future__ import annotations

import socket
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parents[1]
STORE = REPO / "engine" / "diagram_style" / "icons"
BUILDERS = SCRIPTS / "gdocs_notes"
HOME = Path.home() / ".ai-age-notebook"
OVERLAP_REPORT = HOME / "diagram_overlap_report.txt"
LOG_PATH = Path.home() / "watch_diagrams.log"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LOCK_PORT = 47815


def _run_once() -> None:
    """Execute one diagram store sync followed by one overlap check."""
    try:
        sys.path.insert(0, str(SCRIPTS))
        import watch_diagram_store
        watch_diagram_store.sync()
    except Exception as e:
        LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} store: {e!r}\n")

    try:
        done = subprocess.run(
            [sys.executable, str(SCRIPTS / "watch_diagram_overlap.py"), "--once"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=NO_WINDOW,
        )
        HOME.mkdir(exist_ok=True)
        OVERLAP_REPORT.write_text(
            f"{time.ctime()} exit {done.returncode}\n{done.stdout}{done.stderr}",
            encoding="utf-8",
        )
    except Exception as e:
        LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} overlap: {e!r}\n")


def _watched_stamp() -> list[tuple[str, int]]:
    files = [
        *SCRIPTS.glob("alex_xu_*.py"),
        *STORE.glob("*.svg"),
        *BUILDERS.glob("*.py"),
        *(BUILDERS / "notes").glob("*.note"),
    ]
    out: list[tuple[str, int]] = []
    for f in files:
        try:
            out.append((str(f), f.stat().st_mtime_ns))
        except OSError:
            pass
    return sorted(out)


def watch() -> None:
    lock = socket.socket()
    try:
        lock.bind(("127.0.0.1", LOCK_PORT))
    except OSError:
        return
    seen = None
    while True:
        try:
            stamp = _watched_stamp()
            if stamp != seen:
                time.sleep(3)  # let edits settle
                _run_once()
                seen = stamp
        except Exception as e:
            LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} loop: {e!r}\n")
        time.sleep(5)


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if arg == "--watch":
        watch()
        return 0
    _run_once()
    print("watch_diagrams: store synced & overlap check completed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
