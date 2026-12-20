"""Watcher for chat/chatLog.md.

Monitors recent Git commits in the repository and automatically appends a
structured entry to chat/chatLog.md whenever commits land that did not
already update chat/chatLog.md.

Usage:
  python engine/scripts/watch_chatlog.py --once
  python engine/scripts/watch_chatlog.py --watch --interval 30
  python engine/scripts/watch_chatlog.py --watch --interval 30 --auto-commit
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CHAT_LOG = REPO_ROOT / "chat" / "chatLog.md"
STATE_FILE = REPO_ROOT / "engine" / "scripts" / "cache" / "chatlog_watcher_state.json"


def run_git(*args: str) -> str:
    res = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return res.stdout.strip()


def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"last_sha": run_git("rev-parse", "HEAD")}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def commit_touched_chatlog(sha: str) -> bool:
    files = run_git("show", "--name-only", "--format=", sha).splitlines()
    return any(f.strip().replace("\\", "/") == "chat/chatLog.md" for f in files)


def sync_once(auto_commit: bool = False) -> bool:
    state = load_state()
    last_sha = state.get("last_sha", "")
    head_sha = run_git("rev-parse", "HEAD")

    if not last_sha or last_sha == head_sha:
        return False

    log_lines = run_git("log", f"{last_sha}..{head_sha}", "--reverse", "--format=%H|%s").splitlines()
    unlogged: list[tuple[str, str, list[str]]] = []

    for line in log_lines:
        if "|" not in line:
            continue
        sha, subject = line.split("|", 1)
        if subject.startswith("Auto-update chatLog.md") or commit_touched_chatlog(sha):
            continue
        files = [f.strip() for f in run_git("show", "--name-only", "--format=", sha).splitlines() if f.strip()]
        unlogged.append((sha[:7], subject, files))

    updated = False
    if unlogged:
        today = dt.date.today().isoformat()
        summary_lines = [f"- `{short_sha}`: {subj} ({', '.join(files[:5])}{'...' if len(files) > 5 else ''})" for short_sha, subj, files in unlogged]
        entry = (
            f"\n\n### {today} — Auto-Logged Repository Update\n"
            f"- **Watcher Trigger**: Detected {len(unlogged)} commit(s) without a `chat/chatLog.md` update.\n"
            f"- **Changes**:\n"
            + "\n".join(f"  {ln}" for ln in summary_lines)
            + "\n"
        )
        with CHAT_LOG.open("a", encoding="utf-8") as fh:
            fh.write(entry)
        updated = True
        print(f"[chatLog Watcher] Appended {len(unlogged)} unlogged commit(s) to chat/chatLog.md.", flush=True)

        if auto_commit:
            run_git("add", "chat/chatLog.md")
            run_git("commit", "-m", f"Auto-update chatLog.md ({len(unlogged)} commit(s))")
            run_git("push", "origin", "main")
            head_sha = run_git("rev-parse", "HEAD")

    state["last_sha"] = head_sha
    save_state(state)
    return updated


def main() -> int:
    parser = argparse.ArgumentParser(description="Watch repository commits and keep chat/chatLog.md updated.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--once", action="store_true", help="Check once and exit (default).")
    mode.add_argument("--watch", action="store_true", help="Run continuously, polling every --interval seconds.")
    parser.add_argument("--interval", type=int, default=30, help="Polling interval in seconds for --watch mode.")
    parser.add_argument("--auto-commit", action="store_true", help="Commit and push chat/chatLog.md when updated.")
    args = parser.parse_args()

    if args.watch:
        print(f"[chatLog Watcher] Watching {REPO_ROOT} every {args.interval}s...", flush=True)
        while True:
            try:
                sync_once(auto_commit=args.auto_commit)
            except Exception as exc:
                print(f"[chatLog Watcher] Warning: {exc}", flush=True)
            time.sleep(args.interval)
    else:
        sync_once(auto_commit=args.auto_commit)
        print("[chatLog Watcher] Check complete.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
