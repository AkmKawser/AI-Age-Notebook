"""Two-Way Sheet <-> Drive Deletion & Sync Safety Watcher (Rule 135).

Snapshots every row's linked Google Doc ID and Google Slides ID from the Master Index
Google Sheet (`1xuh09LYh2aAujbwUbKl9THtWlonRdUy7eJOEFJuChrk`) and compares against Drive.

NEVER deletes or restores anything automatically! Instead:
  - Sheet -> Drive: If a row disappears from the Master Sheet, logs an approval request
    asking whether to also delete its linked Google Doc and Google Slides deck.
  - Drive -> Sheet: If a tracked Google Doc or Slides deck is deleted/trashed in Drive,
    logs an approval request asking whether to also remove its row from the Master Sheet.

Usage:
    python engine/scripts/watch_sheet_drive_sync.py status
    python engine/scripts/watch_sheet_drive_sync.py --once
    python engine/scripts/watch_sheet_drive_sync.py --watch
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SHEET_ID = "1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0"
SNAPSHOT_PATH = REPO / "engine" / "state" / "sheet_drive_sync_snapshot.json"
ALERTS_PATH = REPO / "engine" / "state" / "sheet_drive_sync_alerts.md"
LOCK_PATH = REPO / "engine" / "state" / "watch_sheet_drive_sync.lock"
ACTIVITY_SCRIPT = REPO / "engine" / "scripts" / "watch_agent_activity.py"

PILLAR_TABS = ["1. Fundamentals", "2. HLD", "4. Projects"]
DOC_RE = re.compile(r"docs\.google\.com/document/d/([A-Za-z0-9_-]{25,})")
SLIDE_RE = re.compile(r"docs\.google\.com/presentation/d/([A-Za-z0-9_-]{25,})")


sys.path.insert(0, str(Path(__file__).resolve().parent))
from google_api_retry import run_google_cli


def run_cli(cmd: str, timeout: int = 30) -> tuple[int, str]:
    return run_google_cli(cmd, timeout=timeout, max_retries=4, base_wait=15.0, min_gap_s=1.5)


def fetch_sheet_links() -> dict[str, dict]:
    """Read rows + embedded HYPERLINK formulas across all pillar tabs."""
    items: dict[str, dict] = {}
    for tab in PILLAR_TABS:
        rc, out = run_cli(f'gsheets readonly read "{SHEET_ID}" "\'{tab}\'!A2:H300" --value-render-option FORMULA')
        if rc != 0:
            # Fallback without flag if CLI version doesn't accept --value-render
            rc, out = run_cli(f'gsheets readonly read "{SHEET_ID}" "\'{tab}\'!A2:H300"')
        if rc != 0:
            continue
        for r_idx, line in enumerate(out.splitlines(), start=2):
            cols = line.split("\t")
            if len(cols) < 2 or not cols[1].strip():
                continue
            raw_title = cols[1].strip()
            raw_slide = cols[7].strip() if len(cols) > 7 else ""
            # Clean title from =HYPERLINK("...","title") if formula mode returned it
            m_lbl = re.search(r',"([^"]+)"\)$', raw_title)
            title = m_lbl.group(1) if m_lbl else raw_title
            doc_m = DOC_RE.search(raw_title)
            slide_m = SLIDE_RE.search(raw_slide)
            key = f"{tab}::{title}"
            items[key] = {
                "tab": tab,
                "row": r_idx,
                "title": title,
                "doc_id": doc_m.group(1) if doc_m else "",
                "slide_id": slide_m.group(1) if slide_m else "",
            }
    return items


def check_drive_exists(file_id: str) -> bool | None:
    """Return True if exists & not trashed, False if missing/trashed, None on transient error."""
    if not file_id:
        return None
    rc, out = run_cli(f'gdrive readonly info "{file_id}"', timeout=15)
    if rc != 0:
        if "404" in out or "not found" in out.lower() or "File not found" in out:
            return False
        return None
    if "trashed: true" in out.lower() or '"trashed": true' in out.lower():
        return False
    return True


def announce(msg: str) -> None:
    try:
        subprocess.run(
            [sys.executable, str(ACTIVITY_SCRIPT), "say", "--agent", "sheet-drive-sync", msg],
            timeout=15, capture_output=True
        )
    except Exception:
        pass


def scan(verify_drive: bool = False) -> dict:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    prev = {}
    if SNAPSHOT_PATH.exists():
        try:
            prev = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8")).get("items", {})
        except Exception:
            prev = {}

    curr = fetch_sheet_links()
    if not curr:
        return {"status": "skipped", "reason": "Could not fetch sheet rows"}

    alerts: list[str] = []

    # 1. Sheet -> Drive: detect rows deleted from the Master Sheet
    for key, old in prev.items():
        if key not in curr:
            doc_info = f"Google Doc `{old['doc_id']}`" if old.get("doc_id") else "no linked Doc"
            slide_info = f"Google Slides `{old['slide_id']}`" if old.get("slide_id") else "no linked Slides"
            alerts.append(
                f"- **[APPROVAL NEEDED · Sheet → Drive]** Row **`{old['title']}`** was removed from `{old['tab']}` "
                f"({doc_info}, {slide_info}). *Should I also delete the linked Drive file(s)?*"
            )

    # 2. Drive -> Sheet: optionally verify tracked Doc/Slide IDs still exist in Drive
    if verify_drive:
        for key, item in curr.items():
            if item.get("doc_id"):
                exists = check_drive_exists(item["doc_id"])
                if exists is False:
                    alerts.append(
                        f"- **[APPROVAL NEEDED · Drive → Sheet]** Linked Google Doc **`{item['doc_id']}`** for "
                        f"**`{item['title']}`** (`{item['tab']}` row {item['row']}) was deleted/trashed in Drive. "
                        f"*Should I also remove its row from the Master Sheet?*"
                    )
            if item.get("slide_id"):
                exists = check_drive_exists(item["slide_id"])
                if exists is False:
                    alerts.append(
                        f"- **[APPROVAL NEEDED · Drive → Sheet]** Linked Google Slides **`{item['slide_id']}`** for "
                        f"**`{item['title']}`** (`{item['tab']}` row {item['row']}) was deleted/trashed in Drive. "
                        f"*Should I also clear its Slides Link in the Master Sheet?*"
                    )

    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(
        json.dumps({"sheet_id": SHEET_ID, "last_scan": now, "items": curr}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    if alerts:
        md = [
            "# Sheet ↔ Drive Sync Alerts (Approval Required — Rule 135)",
            "",
            f"> Last Scan: `{now}` · **Nothing is auto-deleted or auto-restored.** Ask the user before acting.",
            "",
            *alerts,
            "",
        ]
        ALERTS_PATH.write_text("\n".join(md), encoding="utf-8")
        announce(f"{len(alerts)} Sheet<->Drive sync approval alert(s) recorded in engine/state/sheet_drive_sync_alerts.md")
    else:
        ALERTS_PATH.write_text(
            f"# Sheet ↔ Drive Sync Alerts\n\n> Last Scan: `{now}` · **All synced — 0 pending deletion/sync alerts.**\n",
            encoding="utf-8",
        )

    return {
        "status": "ok",
        "rows_tracked": len(curr),
        "docs_linked": sum(1 for v in curr.values() if v.get("doc_id")),
        "slides_linked": sum(1 for v in curr.values() if v.get("slide_id")),
        "alerts": len(alerts),
    }


def acquire_lock() -> bool:
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    if LOCK_PATH.exists():
        try:
            pid = int(LOCK_PATH.read_text(encoding="utf-8").strip())
            if pid and pid != os.getpid():
                res = subprocess.run(["tasklist", "/FI", f"PID eq {pid}"], capture_output=True, text=True)
                if str(pid) in res.stdout:
                    return False
        except Exception:
            pass
    LOCK_PATH.write_text(str(os.getpid()), encoding="utf-8")
    return True


def main() -> None:
    ap = argparse.ArgumentParser(description="Two-way Sheet <-> Drive deletion & sync safety watcher.")
    ap.add_argument("cmd", nargs="?", default="status", choices=["status"])
    ap.add_argument("--once", action="store_true", help="Run one scan and exit")
    ap.add_argument("--verify-drive", action="store_true", help="Also probe Drive existence for linked Docs/Slides")
    ap.add_argument("--watch", action="store_true", help="Poll continuously every 5 minutes")
    args = ap.parse_args()

    if args.watch:
        if not acquire_lock():
            return
        try:
            while True:
                scan(verify_drive=False)
                time.sleep(300)
        finally:
            try:
                LOCK_PATH.unlink(missing_ok=True)
            except Exception:
                pass
        return

    res = scan(verify_drive=args.verify_drive)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
