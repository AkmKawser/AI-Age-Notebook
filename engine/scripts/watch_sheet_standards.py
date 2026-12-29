"""Unified Sheet & Standards Auto-Sync Watcher — watches ONLY the System Design Master Sheet.

Runs on a single paced 60s cycle to halve Master Google Sheet reads and automatically apply
safe, non-destructive updates (NEVER auto-deletes rows or Drive files — Rules 135 & 136):
  1. Dual-Track Standards Sync (`watch_standards_sync.scan`): tracks Google Doc (Col I) and
     Google Slide (Col J) SHA8 fingerprints and refreshes `Standards Changelog`.
  2. Live `.xlsx` Safe Auto-Sync (`sync_master_sheet_safe`):
     - Rebuilds `_SearchIndex` (`gid=9001001`) whenever topics are added/renamed/removed.
     - Recounts section banner labels (`▸  ...   ·   N topics`) when child row counts drift.
     - Applies `Standards Changelog` tab updates when Doc/Slide standard hashes change.
  3. Two-Way Sheet <-> Drive Safety Check (`watch_sheet_drive_sync.py --once --no-gui`):
     - Records deletion alerts (asks user first) & updates `engine/state/sheet_memory.md`.

Usage:
    python engine/scripts/watch_sheet_standards.py --once
    python engine/scripts/watch_sheet_standards.py --watch
"""
from __future__ import annotations

import json
import re
import socket
import subprocess
import sys
import tempfile
import time
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parents[1]
STATE_DIR = REPO / "engine" / "state"
AUTOSYNC_STATE = STATE_DIR / "sheet_autosync_state.json"
AUTOSYNC_LOG = STATE_DIR / "sheet_autosync_log.md"
AUTOSYNC_RAW = STATE_DIR / "sheet_safe_autosync_raw.json"
CHANGELOG_RAW = STATE_DIR / "sheet_standards_changelog_raw.json"
LEDGER_PATH = STATE_DIR / "note_standards_ledger.json"
LOG_PATH = Path.home() / "watch_sheet_standards.log"

SHEET_ID = "1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0"
SEARCH_INDEX_GID = 9001001
OUTLINE_TABS: list[tuple[str, int]] = [
    ("1. Fundamentals", 1611281987),
    ("2. HLD",          1012203717),
    ("4. Projects",      356172344),
]
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LOCK_PORT = 47816
INTERVAL_SECONDS = 60

SORT_RANK = {
    "written": 2, "migrated": 2, "done": 2, "complete": 2, "completed": 2, "published": 2,
    "in progress": 1, "draft": 1, "planned": 3,
}


def _log_md(msg: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%d/%m/%Y %I:%M %p")
    line = f"- `[{ts}]` {msg}\n"
    if not AUTOSYNC_LOG.exists():
        AUTOSYNC_LOG.write_text("# Master Sheet Safe Auto-Sync Log\n\n", encoding="utf-8")
    with AUTOSYNC_LOG.open("a", encoding="utf-8") as f:
        f.write(line)


def _load_state() -> dict:
    if AUTOSYNC_STATE.exists():
        try:
            return json.loads(AUTOSYNC_STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"last_applied_doc_hash": "", "last_applied_slide_hash": "", "last_search_index_count": 0}


def _save_state(state: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    AUTOSYNC_STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def _extract_hyperlink_url(formula_text: str) -> str:
    if not formula_text:
        return ""
    m = re.search(r'HYPERLINK\("([^"]+)"', formula_text, re.I)
    return m.group(1) if m else ""


def _parse_xlsx(xlsx_path: Path) -> tuple[list[list[str]], list[dict], int]:
    """Return (search_index_rows, banner_fixes, current_indexed_count)."""
    with zipfile.ZipFile(xlsx_path) as z:
        ss: list[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS):
                ss.append("".join(t.text or "" for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rmap = {r.attrib["Id"]: r.attrib["Target"] for r in rels}
        smap = {
            s.attrib["name"]: "xl/" + rmap[s.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]].lstrip("/")
            for s in wb.findall(".//m:sheet", NS)
        }

        def read_sheet_rows(tab_name: str) -> tuple[dict[int, dict[str, str]], dict[int, dict[str, str]]]:
            if tab_name not in smap:
                return {}, {}
            root = ET.fromstring(z.read(smap[tab_name]))
            vals: dict[int, dict[str, str]] = {}
            formulas: dict[int, dict[str, str]] = {}
            for c in root.findall(".//m:c", NS):
                m = re.match(r"^([A-Z]+)(\d+)$", c.attrib["r"])
                if not m:
                    continue
                col, row = m.group(1), int(m.group(2))
                t = c.attrib.get("t", "")
                v = c.find("m:v", NS)
                fe = c.find("m:f", NS)
                if fe is not None and fe.text:
                    formulas.setdefault(row, {})[col] = fe.text
                if v is not None and v.text is not None:
                    vals.setdefault(row, {})[col] = ss[int(v.text)] if t == "s" else v.text
            return vals, formulas

        si_vals, _ = read_sheet_rows("_SearchIndex")
        current_indexed = sum(1 for r, row in si_vals.items() if r >= 2 and row.get("C", "").strip())

        index_rows: list[list[str]] = []
        banner_fixes: list[dict] = []

        for tab_name, gid in OUTLINE_TABS:
            vals, formulas = read_sheet_rows(tab_name)
            max_row = max(vals.keys(), default=1)
            active_banner: tuple[int, str, int | None] | None = None
            banner_children = 0

            def flush_banner() -> None:
                if active_banner is None:
                    return
                brow, btext, old_n = active_banner
                if old_n is not None and old_n != banner_children:
                    new_text = re.sub(r"\d+\s+topics?", f"{banner_children} {'topic' if banner_children == 1 else 'topics'}", btext)
                    banner_fixes.append({"tab": tab_name, "gid": gid, "row": brow, "old": btext, "new": new_text})

            for r in range(2, max_row + 1):
                row = vals.get(r, {})
                f_row = formulas.get(r, {})
                a = row.get("A", "").strip()
                if not a:
                    continue
                if a.startswith("▸"):
                    flush_banner()
                    m = re.search(r"(\d+)\s+topics?", a)
                    old_n = int(m.group(1)) if m else None
                    active_banner = (r, a, old_n)
                    banner_children = 0
                    continue
                if active_banner is not None:
                    banner_children += 1
                title = row.get("B", "").strip() or a
                note_type = row.get("E", "").strip()
                status = row.get("F", "").strip()
                sd = row.get("H", "").strip()
                doc_sync = row.get("I", "").strip()
                doc_url = _extract_hyperlink_url(f_row.get("B", "")) or _extract_hyperlink_url(f_row.get("A", ""))
                slides_url = _extract_hyperlink_url(f_row.get("D", ""))
                key = f"{tab_name}|{a}|{title}"
                rank = str(SORT_RANK.get(status.lower(), 3))
                label = "Open Note ↗" if doc_url else "Planned"
                index_rows.append([tab_name, a, title, note_type, status, sd, doc_sync, doc_url, slides_url, key, rank, label])
            flush_banner()

    return index_rows, banner_fixes, current_indexed


def sync_master_sheet_safe(dry_run: bool = False, xlsx_override: Path | None = None) -> list[str]:
    """Export live Master Sheet once (or use --xlsx), then prepare/apply safe non-destructive updates."""
    actions: list[str] = []
    state = _load_state()
    if xlsx_override and xlsx_override.exists():
        index_rows, banner_fixes, current_indexed = _parse_xlsx(xlsx_override)
    else:
        with tempfile.TemporaryDirectory() as td:
            xlsx = Path(td) / "master_sheet.xlsx"
            exp = subprocess.run(
                ["gdrive", "readonly", "export", SHEET_ID, str(xlsx), "--format", "xlsx"],
                capture_output=True, text=True, timeout=60, creationflags=NO_WINDOW,
            )
            if exp.returncode != 0 or not xlsx.exists():
                return [f"export_skipped: {(exp.stderr or exp.stdout)[:160].strip()}"]
            index_rows, banner_fixes, current_indexed = _parse_xlsx(xlsx)

    reqs: list[dict] = []

    # 1. Fix any drifted section banner counts
    for bf in banner_fixes:
        reqs.append({
            "updateCells": {
                "range": {"sheetId": bf["gid"], "startRowIndex": bf["row"] - 1, "endRowIndex": bf["row"], "startColumnIndex": 0, "endColumnIndex": 1},
                "rows": [{"values": [{"userEnteredValue": {"stringValue": bf["new"]}}]}],
                "fields": "userEnteredValue",
            }
        })
        actions.append(f"banner {bf['tab']}!A{bf['row']}: {bf['old']} -> {bf['new']}")

    # 2. Rebuild _SearchIndex if live topic count changed
    if len(index_rows) != current_indexed:
        # Clear old rows A2:L1000 safely (only internal search index cache)
        reqs.append({
            "updateCells": {
                "range": {"sheetId": SEARCH_INDEX_GID, "startRowIndex": 1, "endRowIndex": max(current_indexed + 5, len(index_rows) + 5), "startColumnIndex": 0, "endColumnIndex": 12},
                "fields": "userEnteredValue",
            }
        })
        rows_payload = [
            {"values": [{"userEnteredValue": {"stringValue": str(cell)}} for cell in r]}
            for r in index_rows
        ]
        reqs.append({
            "updateCells": {
                "range": {"sheetId": SEARCH_INDEX_GID, "startRowIndex": 1, "endRowIndex": 1 + len(rows_payload), "startColumnIndex": 0, "endColumnIndex": 12},
                "rows": rows_payload,
                "fields": "userEnteredValue",
            }
        })
        actions.append(f"_SearchIndex rebuilt: {current_indexed} -> {len(index_rows)} topics")

    if reqs:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        AUTOSYNC_RAW.write_text(json.dumps({"requests": reqs}, indent=2, ensure_ascii=False), encoding="utf-8")
        if not dry_run:
            res = subprocess.run(
                ["gsheets", "mutate", "raw-batch", SHEET_ID, "-f", str(AUTOSYNC_RAW)],
                capture_output=True, text=True, timeout=60, creationflags=NO_WINDOW,
            )
            if res.returncode != 0:
                actions.append(f"raw-batch queued in {AUTOSYNC_RAW.name} (apply via bare gsheets)")
            else:
                state["last_search_index_count"] = len(index_rows)
                _save_state(state)

    # 3. Apply Standards Changelog tab update whenever Doc/Slide hash changed
    if LEDGER_PATH.exists() and CHANGELOG_RAW.exists() and not dry_run:
        try:
            led = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
            dh = led.get("doc_std_hash", "")
            sh = led.get("slide_std_hash", "")
            if dh and sh and (dh != state.get("last_applied_doc_hash") or sh != state.get("last_applied_slide_hash")):
                res = subprocess.run(
                    ["gsheets", "mutate", "raw-batch", SHEET_ID, "-f", str(CHANGELOG_RAW)],
                    capture_output=True, text=True, timeout=60, creationflags=NO_WINDOW,
                )
                if res.returncode == 0:
                    state["last_applied_doc_hash"] = dh
                    state["last_applied_slide_hash"] = sh
                    _save_state(state)
                    actions.append(f"Standards Changelog synced ({dh} / {sh})")
        except Exception as e:
            actions.append(f"changelog err: {e!r}")

    if actions:
        _log_md("; ".join(actions))
    return actions


def _run_once() -> list[str]:
    summary: list[str] = []
    try:
        sys.path.insert(0, str(SCRIPTS))
        import watch_standards_sync
        watch_standards_sync.scan(announce_on_drift=True)
    except Exception as e:
        LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} standards: {e!r}\n")

    try:
        summary.extend(sync_master_sheet_safe())
    except Exception as e:
        LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} autosync: {e!r}\n")

    try:
        done = subprocess.run(
            [sys.executable, str(SCRIPTS / "watch_sheet_drive_sync.py"), "--once", "--no-gui"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=90, creationflags=NO_WINDOW,
        )
        if done.returncode != 0:
            LOG_PATH.open("a", encoding="utf-8").write(
                f"{time.ctime()} drive_sync exit {done.returncode}: {(done.stderr or done.stdout)[:300]}\n"
            )
    except Exception as e:
        LOG_PATH.open("a", encoding="utf-8").write(f"{time.ctime()} drive_sync: {e!r}\n")
    return summary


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
    import argparse
    ap = argparse.ArgumentParser(description="Unified Sheet & Standards Auto-Sync Watcher")
    ap.add_argument("--once", action="store_true", help="Run one cycle and exit")
    ap.add_argument("--watch", action="store_true", help="Poll continuously every 60s")
    ap.add_argument("--xlsx", type=Path, help="Pre-exported Master Sheet .xlsx path")
    ap.add_argument("--dry-run", action="store_true", help="Generate batch JSON only (do not invoke gsheets)")
    args = ap.parse_args()
    if args.watch:
        watch()
        return 0
    if args.xlsx:
        actions = sync_master_sheet_safe(dry_run=args.dry_run, xlsx_override=args.xlsx)
    else:
        actions = _run_once()
    print("watch_sheet_standards:", "; ".join(actions) if actions else "everything in sync (0 updates needed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
