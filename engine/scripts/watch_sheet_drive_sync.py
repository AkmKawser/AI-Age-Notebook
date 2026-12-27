"""Two-Way Sheet <-> Drive Deletion Safety Watcher with Blocking GUI Approval (Rule 135).

Snapshots every row's full formula contents + linked Google Doc ID and Google Slides ID
from the Master Index Google Sheet (`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`).

STRICTLY DELETIONS ONLY — NEVER pops up for normal edits, additions, or formatting!
NEVER deletes or restores anything automatically!

When a tracked row disappears from the Master Sheet (Sheet -> Drive) OR a tracked
Google Doc / Slides deck is deleted/trashed in Drive (Drive -> Sheet):
  - Pops up a BIG, fullscreen-locked, always-on-top blocking modal GUI (`tkinter`)
    showing the exact deleted item, location, and affected linked Drive/Sheet item(s).
  - Window close (`X`) and `Alt+F4` are disabled until the user explicitly clicks:
      1. [YES — Delete Linked Too]   (soft-trash Drive file / remove Sheet row)
      2. [NO  — Keep Linked Only]    (accept the deletion, keep linked item safe)
      3. [RESTORE BACK]              (untrash Drive file / restore backed-up Sheet row)
  - Logs every decision to `engine/state/sheet_drive_sync_decisions.jsonl` and
    `engine/state/sheet_drive_sync_alerts.md` and announces via `watch_agent_activity.py`.

Usage:
    python engine/scripts/watch_sheet_drive_sync.py status
    python engine/scripts/watch_sheet_drive_sync.py --once [--verify-drive] [--no-gui]
    python engine/scripts/watch_sheet_drive_sync.py --watch [--interval 45]
    python engine/scripts/watch_sheet_drive_sync.py --test-gui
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
TRASH_FOLDER_ID = "1GmS_PTv9_7HL0xYuA7ixZzkXg3-DLcbj"  # Rule 136: .trash quarantine folder (kawserreading@gmail.com)
SNAPSHOT_PATH = REPO / "engine" / "state" / "sheet_drive_sync_snapshot.json"
ALERTS_PATH = REPO / "engine" / "state" / "sheet_drive_sync_alerts.md"
DECISIONS_PATH = REPO / "engine" / "state" / "sheet_drive_sync_decisions.jsonl"
CHANGES_PATH = REPO / "engine" / "state" / "sheet_metadata_changes.jsonl"
MEMORY_PATH = REPO / "engine" / "state" / "sheet_memory.md"
LOCK_PATH = REPO / "engine" / "state" / "watch_sheet_drive_sync.lock"
ACTIVITY_SCRIPT = REPO / "engine" / "scripts" / "watch_agent_activity.py"

PILLAR_TABS = ["1. Fundamentals", "2. HLD", "4. Projects"]
DOC_RE = re.compile(r"docs\.google\.com/document/d/([A-Za-z0-9_-]{25,})")
SLIDE_RE = re.compile(r"docs\.google\.com/presentation/d/([A-Za-z0-9_-]{25,})")
HYP_RE = re.compile(r'^=HYPERLINK\("([^"]+)",\s*"(.*)"\)$')

sys.path.insert(0, str(Path(__file__).resolve().parent))
from google_api_retry import run_google_cli


def run_cli(cmd: str, timeout: int = 30) -> tuple[int, str]:
    return run_google_cli(cmd, timeout=timeout, max_retries=4, base_wait=15.0, min_gap_s=1.5)


def fetch_sheet_links() -> dict[str, dict]:
    """Read rows + embedded HYPERLINK formulas across all pillar tabs, skipping category banners."""
    items: dict[str, dict] = {}
    for tab in PILLAR_TABS:
        rc, out = run_cli(f'gsheets readonly read "{SHEET_ID}" "\'{tab}\'!A2:L500" --value-render-option FORMULA')
        if rc != 0:
            rc, out = run_cli(f'gsheets readonly read "{SHEET_ID}" "\'{tab}\'!A2:L500"')
        if rc != 0:
            continue
        for r_idx, line in enumerate(out.splitlines(), start=2):
            cols = line.split("\t")
            first = cols[0].strip() if cols else ""
            # Skip empty rows and merged dark-navy category banner rows (`▸ ...`)
            if not first or first.startswith("▸"):
                continue
            if len(cols) < 2 or not cols[1].strip():
                continue
            raw_title = cols[1].strip()
            raw_slide = cols[8].strip() if len(cols) > 8 else ""
            m_hyp = HYP_RE.match(raw_title)
            title = m_hyp.group(2) if m_hyp else raw_title
            if title in ("—", "-") or not title:
                m_a = HYP_RE.match(first)
                title = m_a.group(2) if m_a else first
            doc_m = DOC_RE.search(raw_title) or DOC_RE.search(first)
            slide_m = SLIDE_RE.search(raw_slide)
            key = f"{tab}::{title}"
            raw_cols = (cols + [""] * 12)[:12]
            items[key] = {
                "tab": tab,
                "row": r_idx,
                "title": title,
                "backend_pillar": raw_cols[2].strip(),
                "note_type": raw_cols[3].strip(),
                "status": raw_cols[4].strip(),
                "system_design": raw_cols[6].strip(),
                "standards_sync": raw_cols[7].strip(),
                "doc_id": doc_m.group(1) if doc_m else "",
                "slide_id": slide_m.group(1) if slide_m else "",
                "raw_cols": raw_cols,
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


def log_decision(event: dict, choice: str, action_result: str) -> None:
    rec = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "direction": event["direction"],
        "title": event["title"],
        "location": event["location"],
        "doc_id": event.get("doc_id", ""),
        "slide_id": event.get("slide_id", ""),
        "choice": choice,
        "action_result": action_result,
    }
    DECISIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DECISIONS_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def show_blocking_deletion_modal(event: dict) -> str:
    """Show a BIG, fullscreen-locked, always-on-top blocking GUI modal for deletions ONLY.

    Blocks user interaction until one of the 3 explicit buttons is clicked:
      - 'delete_linked' : Trash linked Drive file(s) / remove Sheet row
      - 'keep_linked'   : Accept the deletion, leave linked item untouched
      - 'restore'       : Restore deleted/trashed item back
    """
    import tkinter as tk
    import winsound

    choice_holder = {"value": None}

    try:
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
    except Exception:
        pass

    root = tk.Tk()
    root.title("⚠ DELETION APPROVAL REQUIRED — Rule 135")
    root.configure(bg="#020617")
    root.attributes("-fullscreen", True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.94)
    root.lift()
    root.focus_force()

    # Prevent dismissing via X, Alt+F4, or Escape
    root.protocol("WM_DELETE_WINDOW", lambda: None)
    root.bind("<Alt-F4>", lambda e: "break")
    root.bind("<Escape>", lambda e: "break")

    # Keep topmost continuously
    def keep_on_top() -> None:
        if choice_holder["value"] is None:
            try:
                root.attributes("-topmost", True)
                root.lift()
                root.focus_force()
            except Exception:
                return
            root.after(800, keep_on_top)

    root.after(800, keep_on_top)

    # Centered high-contrast card
    card = tk.Frame(root, bg="#0F172A", highlightbackground="#DC2626", highlightthickness=4, padx=38, pady=28)
    card.place(relx=0.5, rely=0.5, anchor="center", width=860)

    # Header banner
    hdr = tk.Frame(card, bg="#DC2626", padx=18, pady=12)
    hdr.pack(fill="x", pady=(0, 18))
    tk.Label(
        hdr,
        text="⚠  DELETION DETECTED  —  APPROVAL REQUIRED (RULE 135)",
        font=("Segoe UI", 16, "bold"),
        bg="#DC2626",
        fg="#FFFFFF",
    ).pack()

    sub_text = "Nothing has been auto-deleted or auto-restored. You MUST pick an action below to continue."
    tk.Label(
        card,
        text=sub_text,
        font=("Segoe UI", 11, "bold"),
        bg="#0F172A",
        fg="#FDE047",
        wraplength=760,
        justify="center",
    ).pack(pady=(0, 16))

    # Details panel
    det = tk.Frame(card, bg="#1E293B", highlightbackground="#475569", highlightthickness=1, padx=22, pady=18)
    det.pack(fill="x", pady=(0, 22))

    def add_detail(label: str, value: str, fg: str = "#F8FAFC") -> None:
        row = tk.Frame(det, bg="#1E293B")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=f"{label}:", font=("Segoe UI", 11, "bold"), bg="#1E293B", fg="#94A3B8", width=18, anchor="w").pack(side="left", anchor="n")
        tk.Label(row, text=value, font=("Segoe UI", 11, "bold"), bg="#1E293B", fg=fg, wraplength=560, justify="left", anchor="w").pack(side="left", fill="x", expand=True)

    add_detail("Direction", event["direction"], "#FCA5A5")
    add_detail("Deleted Item", event["title"], "#FDE047")
    add_detail("Location", event["location"], "#E2E8F0")
    doc_txt = f"https://docs.google.com/document/d/{event['doc_id']}/edit" if event.get("doc_id") else "None linked"
    slide_txt = f"https://docs.google.com/presentation/d/{event['slide_id']}/edit" if event.get("slide_id") else "None linked"
    add_detail("Linked Doc", doc_txt, "#93C5FD" if event.get("doc_id") else "#64748B")
    add_detail("Linked Slides", slide_txt, "#93C5FD" if event.get("slide_id") else "#64748B")
    add_detail("Detected At", event["detected_at"], "#CBD5E1")

    def pick(val: str) -> None:
        choice_holder["value"] = val
        try:
            root.grab_release()
        except Exception:
            pass
        root.destroy()

    # 3 explicit decision buttons
    btn_frame = tk.Frame(card, bg="#0F172A")
    btn_frame.pack(fill="x", pady=(4, 6))

    del_lbl = "YES — Move Linked Drive File(s) to .trash" if "Sheet → Drive" in event["direction"] else "YES — Remove Row from Sheet"
    tk.Button(
        btn_frame,
        text=f"🗑  {del_lbl}",
        font=("Segoe UI", 11, "bold"),
        bg="#DC2626", fg="#FFFFFF", activebackground="#B91C1C", activeforeground="#FFFFFF",
        relief="flat", padx=16, pady=14, cursor="hand2",
        command=lambda: pick("delete_linked"),
    ).pack(fill="x", pady=5)

    tk.Button(
        btn_frame,
        text="✓  NO — Keep Linked Item Safe (Accept Only What I Deleted)",
        font=("Segoe UI", 11, "bold"),
        bg="#0F766E", fg="#FFFFFF", activebackground="#115E59", activeforeground="#FFFFFF",
        relief="flat", padx=16, pady=14, cursor="hand2",
        command=lambda: pick("keep_linked"),
    ).pack(fill="x", pady=5)

    tk.Button(
        btn_frame,
        text="↩  RESTORE BACK (Undo My Deletion)",
        font=("Segoe UI", 11, "bold"),
        bg="#D97706", fg="#FFFFFF", activebackground="#B45309", activeforeground="#FFFFFF",
        relief="flat", padx=16, pady=14, cursor="hand2",
        command=lambda: pick("restore"),
    ).pack(fill="x", pady=5)

    tk.Label(
        card,
        text="Window closing (X / Alt+F4 / Esc) is locked until you explicitly choose one option above.",
        font=("Segoe UI", 9, "italic"),
        bg="#0F172A",
        fg="#64748B",
    ).pack(pady=(10, 0))

    try:
        root.grab_set()
    except Exception:
        pass
    root.mainloop()
    return choice_holder["value"] or "keep_linked"


def execute_choice(event: dict, choice: str) -> str:
    """Apply the user's explicit GUI choice safely (soft-trash / untrash / append row)."""
    if choice == "keep_linked":
        return "User chose KEEP LINKED — no additional deletion or restore executed."

    if event["direction"].startswith("Sheet → Drive"):
        if choice == "delete_linked":
            msgs = []
            for fid, label in [(event.get("doc_id"), "Doc"), (event.get("slide_id"), "Slides")]:
                if not fid:
                    continue
                rc, out = run_cli(f'gdrive mutate mv "{fid}" "{TRASH_FOLDER_ID}"', timeout=20)
                if rc == 0:
                    msgs.append(f"Moved linked {label} `{fid}` into .trash (`{TRASH_FOLDER_ID}`)")
                else:
                    msgs.append(f"PENDING_AGENT_ACTION: failed to move {label} `{fid}` into .trash ({out[:120]})")
            return "; ".join(msgs) if msgs else "No linked Drive files to move to .trash."

        if choice == "restore":
            raw_cols = event.get("raw_cols") or []
            tab = event.get("tab", "")
            if not raw_cols or not tab:
                return "PENDING_AGENT_ACTION: missing raw row backup to restore automatically."
            tmp = REPO / "engine" / "state" / "_restore_row.json"
            tmp.write_text(json.dumps([{"op": "append", "range": f"'{tab}'!A1", "data": [raw_cols]}]), encoding="utf-8")
            rc, out = run_cli(f'gsheets mutate batch "{SHEET_ID}" -f "{tmp}"', timeout=25)
            try:
                tmp.unlink(missing_ok=True)
            except Exception:
                pass
            if rc == 0:
                return f"Restored row `{event['title']}` back into `{tab}`."
            return f"PENDING_AGENT_ACTION: could not restore row automatically ({out[:120]})"

    else:  # Drive → Sheet
        if choice == "restore":
            fid = event.get("doc_id") or event.get("slide_id") or ""
            if not fid:
                return "No Drive file ID to untrash."
            rc, out = run_cli(f'gdrive mutate untrash "{fid}"', timeout=20)
            return f"Untrashed `{fid}`." if rc == 0 else f"PENDING_AGENT_ACTION: failed to untrash `{fid}` ({out[:120]})"
        if choice == "delete_linked":
            return f"PENDING_AGENT_ACTION: remove orphaned row `{event['title']}` from `{event.get('tab')}` (row {event.get('row')})."

    return "Logged."


def write_agent_memory(curr: dict[str, dict], recent_changes: list[dict], now: str) -> None:
    """Keep a compact live memory file of Sheet metadata & recent changes for AI agents."""
    from collections import Counter
    nt_counts = Counter(v.get("note_type", "") for v in curr.values() if v.get("note_type"))
    st_counts = Counter(v.get("status", "") for v in curr.values() if v.get("status"))

    # Read last 25 persisted metadata changes (most recent first)
    history: list[dict] = []
    if CHANGES_PATH.exists():
        for line in CHANGES_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                history.append(json.loads(line))
            except Exception:
                pass
    recent = list(reversed(history[-25:]))

    lines = [
        "# Master Sheet Live Memory (Auto-Synced for Both Agents)",
        "",
        f"> Last Sync: `{now}` · Sheet: `1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0` · Tracked rows: **`{len(curr)}`**",
        "> **Agent Rule:** Before writing, updating, or gating any note, follow its live **`Note Type`** from this Sheet",
        "> (e.g. if the user changed a row from `Concept` → `Catalog`, write it as a **`Catalog`** and pass `--type catalog`).",
        "",
        "## Live Counts",
        f"- **Note Types:** " + " · ".join(f"`{k}`: {v}" for k, v in sorted(nt_counts.items())),
        f"- **Status:** " + " · ".join(f"`{k}`: {v}" for k, v in sorted(st_counts.items())),
        "",
        "## Recent Sheet Metadata Changes (Newest First — NO GUI Popup)",
    ]
    if recent:
        for ch in recent:
            lines.append(
                f"- `{ch['timestamp']}` · **`{ch['title']}`** (`{ch['tab']}`) — "
                f"`{ch['field']}`: `{ch['old']}` → **`{ch['new']}`**"
            )
    else:
        lines.append("- _(No metadata edits detected since baseline snapshot.)_")
    lines.append("")
    MEMORY_PATH.write_text("\n".join(lines), encoding="utf-8")


def scan(verify_drive: bool = False, show_gui: bool = True) -> dict:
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

    events: list[dict] = []
    meta_changes: list[dict] = []
    tracked_fields = [
        ("backend_pillar", "Backend Pillar(s)"),
        ("note_type", "Note Type"),
        ("status", "Status"),
        ("system_design", "System Design?"),
        ("standards_sync", "Standards Sync"),
    ]

    # 0. Non-deletion metadata sync (NO blocking GUI popup — silently syncs into agent memory!)
    for key, item in curr.items():
        old = prev.get(key)
        if not old:
            continue
        for fkey, flabel in tracked_fields:
            if fkey not in old:
                # Baseline field didn't exist in older snapshot — seed silently without false alert
                continue
            ov = (old.get(fkey) or "").strip()
            nv = (item.get(fkey) or "").strip()
            if ov != nv:
                ch = {
                    "timestamp": now,
                    "tab": item["tab"],
                    "title": item["title"],
                    "field": flabel,
                    "old": ov or "—",
                    "new": nv or "—",
                }
                meta_changes.append(ch)
    if meta_changes:
        CHANGES_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(CHANGES_PATH, "a", encoding="utf-8") as f:
            for ch in meta_changes:
                f.write(json.dumps(ch, ensure_ascii=False) + "\n")
        for ch in meta_changes[:10]:
            announce(f"Sheet metadata changed (auto-synced to memory): '{ch['title']}' [{ch['tab']}] {ch['field']}: {ch['old']} -> {ch['new']}")
        if len(meta_changes) > 10:
            announce(f"...and {len(meta_changes) - 10} more Sheet metadata changes logged in engine/state/sheet_memory.md")
    write_agent_memory(curr, meta_changes, now)

    # 1. Sheet -> Drive: detect rows deleted from the Master Sheet (DELETIONS ONLY!)
    for key, old in prev.items():
        if key not in curr:
            events.append({
                "direction": "Sheet → Drive (Row Deleted)",
                "tab": old.get("tab", ""),
                "row": old.get("row", 0),
                "title": old.get("title", key),
                "location": f"Master Sheet (`{old.get('tab', '')}`, row {old.get('row', '?')})",
                "doc_id": old.get("doc_id", ""),
                "slide_id": old.get("slide_id", ""),
                "raw_cols": old.get("raw_cols", []),
                "detected_at": now,
            })

    # 2. Drive -> Sheet: optionally verify tracked Doc/Slide IDs still exist in Drive
    if verify_drive:
        for key, item in curr.items():
            if item.get("doc_id") and check_drive_exists(item["doc_id"]) is False:
                events.append({
                    "direction": "Drive → Sheet (Google Doc Trashed/Deleted)",
                    "tab": item["tab"],
                    "row": item["row"],
                    "title": item["title"],
                    "location": f"Google Drive (Doc ID `{item['doc_id']}`)",
                    "doc_id": item["doc_id"],
                    "slide_id": item.get("slide_id", ""),
                    "raw_cols": item.get("raw_cols", []),
                    "detected_at": now,
                })
            if item.get("slide_id") and check_drive_exists(item["slide_id"]) is False:
                events.append({
                    "direction": "Drive → Sheet (Google Slides Trashed/Deleted)",
                    "tab": item["tab"],
                    "row": item["row"],
                    "title": item["title"],
                    "location": f"Google Drive (Slides ID `{item['slide_id']}`)",
                    "doc_id": item.get("doc_id", ""),
                    "slide_id": item["slide_id"],
                    "raw_cols": item.get("raw_cols", []),
                    "detected_at": now,
                })

    alerts_md: list[str] = []
    if events:
        for ev in events:
            if show_gui:
                choice = show_blocking_deletion_modal(ev)
                result = execute_choice(ev, choice)
                log_decision(ev, choice, result)
                alerts_md.append(
                    f"- **[{ev['direction']}]** `{ev['title']}` · Choice: **`{choice}`** · Result: {result}"
                )
                announce(f"Deletion approval resolved for '{ev['title']}': {choice} ({result})")
                # If restored back into Sheet, re-read snapshot next tick instead of dropping it
                if choice == "restore" and ev["direction"].startswith("Sheet → Drive"):
                    curr_refresh = fetch_sheet_links()
                    if curr_refresh:
                        curr = curr_refresh
            else:
                doc_info = f"Google Doc `{ev['doc_id']}`" if ev.get("doc_id") else "no linked Doc"
                slide_info = f"Google Slides `{ev['slide_id']}`" if ev.get("slide_id") else "no linked Slides"
                alerts_md.append(
                    f"- **[APPROVAL NEEDED · {ev['direction']}]** Row **`{ev['title']}`** ({ev['location']}, {doc_info}, {slide_info})."
                )
        if not show_gui:
            announce(f"{len(events)} Sheet<->Drive deletion approval alert(s) recorded in engine/state/sheet_drive_sync_alerts.md")

    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(
        json.dumps({"sheet_id": SHEET_ID, "last_scan": now, "items": curr}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    if alerts_md:
        md = [
            "# Sheet ↔ Drive Sync Alerts (Deletion Approval — Rule 135)",
            "",
            f"> Last Scan: `{now}` · **Nothing is auto-deleted or auto-restored.**",
            "",
            *alerts_md,
            "",
        ]
        ALERTS_PATH.write_text("\n".join(md), encoding="utf-8")
    else:
        ALERTS_PATH.write_text(
            f"# Sheet ↔ Drive Sync Alerts\n\n> Last Scan: `{now}` · **All synced — 0 pending deletion alerts.**\n",
            encoding="utf-8",
        )

    return {
        "status": "ok",
        "rows_tracked": len(curr),
        "docs_linked": sum(1 for v in curr.values() if v.get("doc_id")),
        "slides_linked": sum(1 for v in curr.values() if v.get("slide_id")),
        "meta_changes": len(meta_changes),
        "events": len(events),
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
    ap = argparse.ArgumentParser(description="Two-way Sheet <-> Drive deletion safety watcher with blocking GUI modal.")
    ap.add_argument("cmd", nargs="?", default="status", choices=["status"])
    ap.add_argument("--once", action="store_true", help="Run one scan and exit")
    ap.add_argument("--verify-drive", action="store_true", help="Also probe Drive existence for linked Docs/Slides")
    ap.add_argument("--no-gui", action="store_true", help="Log alerts without popping up the blocking GUI modal")
    ap.add_argument("--watch", action="store_true", help="Poll continuously in background (default every 45s)")
    ap.add_argument("--interval", type=int, default=45, help="Polling interval in seconds (default 45)")
    ap.add_argument("--test-gui", action="store_true", help="Preview the blocking deletion modal safely (no real actions)")
    args = ap.parse_args()

    if args.test_gui:
        ev = {
            "direction": "Sheet → Drive (TEST PREVIEW — No Real Deletion)",
            "tab": "1. Fundamentals",
            "row": 4,
            "title": "0.2 Data Serialization, Encoding & Compression (DEMO)",
            "location": "Master Sheet (`1. Fundamentals`, row 4)",
            "doc_id": "1nM9ZCyLwKibkDOcLuYvNSVX7J45l2FFSFdBfnGcZXdM",
            "slide_id": "",
            "detected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        picked = show_blocking_deletion_modal(ev)
        print(json.dumps({"test_gui_choice": picked, "real_action": "none (preview mode)"}, indent=2))
        return

    if args.watch:
        if not acquire_lock():
            return
        try:
            while True:
                scan(verify_drive=args.verify_drive, show_gui=not args.no_gui)
                time.sleep(max(15, args.interval))
        finally:
            try:
                LOCK_PATH.unlink(missing_ok=True)
            except Exception:
                pass
        return

    res = scan(verify_drive=args.verify_drive, show_gui=not args.no_gui)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
