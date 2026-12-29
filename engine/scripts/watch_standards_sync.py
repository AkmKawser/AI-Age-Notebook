"""Standards Sync Watcher (Sheet-First v2) — tracks which written notes match the latest standards.

Whenever a canonical standard file changes (9-Section note gold standard, 30-Slide Zero-GIF
animated slide gold standard, Pro C4-Plus 4K diagram engine, shared universal opener,
universal rules, system-design rules, or rules gate checker), this watcher computes a new
component-level SHA256 fingerprint, automatically flags every older written note as
`Needs Update` (listing the exact components that drifted), regenerates
`documentation/standards-sync-status.md`, exports an atomic Google Sheets batch payload
(`engine/state/sheet_standards_sync_batch.json` + `sheet_standards_sync_raw.json`), and
announces drift via `watch_agent_activity.py`.

Single source of truth: Master Index Google Sheet (`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`).
Deprecated legacy Master Index Google Doc and `compass_2x3_relationship_animated.gif` removed.

Usage:
    python engine/scripts/watch_standards_sync.py status
    python engine/scripts/watch_standards_sync.py mark-synced "1. Fundamentals:3" ["1. Fundamentals:5" ...]
    python engine/scripts/watch_standards_sync.py mark-prefix "Backend Execution Patterns"
    python engine/scripts/watch_standards_sync.py --once --export-sheet-batch
    python engine/scripts/watch_standards_sync.py --watch
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LEDGER_PATH = REPO / "engine" / "state" / "note_standards_ledger.json"
REPORT_PATH = REPO / "documentation" / "standards-sync-status.md"
SHEET_BATCH_PATH = REPO / "engine" / "state" / "sheet_standards_sync_batch.json"
SHEET_RAW_PATH = REPO / "engine" / "state" / "sheet_standards_sync_raw.json"
LOCK_PATH = REPO / "engine" / "state" / "watch_standards_sync.lock"
ACTIVITY_SCRIPT = REPO / "engine" / "scripts" / "watch_agent_activity.py"

MASTER_SHEET_ID = "1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0"
SHEET_TABS: list[tuple[str, int, str]] = [
    ("1. Fundamentals", 1611281987, "A1:J300"),
    ("2. HLD",          1012203717, "A1:J150"),
    ("4. Projects",      356172344, "A1:J100"),
]

DOC_KEYS   = ("note", "builder", "diagram", "rules", "sd_rules")
SLIDE_KEYS = ("slide", "opener", "movie", "gate", "rules")

STANDARD_FILES: dict[str, tuple[str, Path]] = {
    "note":     ("9-Section Note Standard (Rule 116/138/151)", REPO / "documentation" / "note-gold-standard.md"),
    "builder":  ("Universal Note Builder (Rule 151)",          REPO / "engine" / "scripts" / "universal_note_builder.py"),
    "slide":    ("Cartoon Movie Slide Standard (Rule 152)",    REPO / "documentation" / "slide-gold-standard.md"),
    "movie":    ("Cartoon Movie Engine (Rule 152)",            REPO / "engine" / "scripts" / "render_cartoon_movie.py"),
    "diagram":  ("Pro C4-Plus 4K Diagram Engine",              REPO / "engine" / "scripts" / "pro_c4_diagrams.py"),
    "opener":   ("Universal Opener Module",                    REPO / "engine" / "scripts" / "gdocs_notes" / "slides" / "universal_opener.py"),
    "rules":    ("Universal Rules",                            REPO / "rules" / "universal_rules.md"),
    "sd_rules": ("System Design Rules",                        REPO / "rules" / "rules-system_design.md"),
    "gate":     ("Rules Gate Checker",                         REPO / "engine" / "scripts" / "watch_rules_gate.py"),
}

LABELS = {
    "note":     "Note (8-Section / 9.7in / R151)",
    "builder":  "Universal Note Builder (R151)",
    "slide":    "Slide (Cartoon Movie / R152)",
    "movie":    "Cartoon Movie Engine (R152)",
    "diagram":  "Diagram (Pro C4-Plus 4K)",
    "opener":   "Opener (universal_opener.py)",
    "rules":    "Universal Rules (R152)",
    "sd_rules": "System Design Rules",
    "gate":     "Rules Gate Checker",
}

WRITTEN_STATUSES = {"written", "done", "complete", "completed", "published", "migrated"}

RED_BG   = {"red": 0.996, "green": 0.886, "blue": 0.886}
RED_FG   = {"red": 0.725, "green": 0.110, "blue": 0.110}
GREEN_BG = {"red": 0.863, "green": 0.988, "blue": 0.906}
GREEN_FG = {"red": 0.086, "green": 0.396, "blue": 0.204}


def sha8(path: Path) -> str:
    if not path.exists():
        return "missing"
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:8]


def _join_hash(comps: dict[str, str], keys: tuple[str, ...]) -> str:
    joined = "|".join(f"{k}:{comps[k]}" for k in sorted(keys))
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()[:8]


def compute_standard_hashes() -> tuple[str, str, str, dict[str, str]]:
    comps = {k: sha8(p) for k, (_, p) in STANDARD_FILES.items()}
    overall = _join_hash(comps, tuple(STANDARD_FILES.keys()))
    doc_hash = _join_hash(comps, DOC_KEYS)
    slide_hash = _join_hash(comps, SLIDE_KEYS)
    return overall, doc_hash, slide_hash, comps


def read_sheet_notes(existing_notes: dict[str, dict] | None = None) -> tuple[list[dict], bool]:
    """Read live note rows from Master Google Sheet (fallback: cached ledger)."""
    rows: list[dict] = []
    live_ok = False
    for tab_name, gid, rng in SHEET_TABS:
        try:
            res = subprocess.run(
                ["gsheets", "readonly", "read", MASTER_SHEET_ID, f"'{tab_name}'!{rng}", "--json"],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
            )
            if res.returncode != 0 or not res.stdout.strip():
                continue
            data = json.loads(res.stdout)
            if not isinstance(data, list) or len(data) < 2:
                continue
            live_ok = True
            for idx, r in enumerate(data[1:], start=2):
                if not r or not str(r[0]).strip():
                    continue
                sub_topic = str(r[0]).strip()
                if sub_topic.startswith("▸"):
                    continue
                title = str(r[1]).strip() if len(r) > 1 else ""
                pillars = str(r[2]).strip() if len(r) > 2 else ""
                # Canonical Rule 151/152 columns: D=Slides, E=Note Type, F=Status, G=Added On, H=System Design?, I=Doc Sync, J=Slide Sync
                note_type = str(r[4]).strip() if len(r) > 4 else ""
                status = str(r[5]).strip() if len(r) > 5 else ""
                sheet_sync = str(r[8]).strip() if len(r) > 8 else ""
                sheet_slide_sync = str(r[9]).strip() if len(r) > 9 else ""
                is_written = status.lower() in WRITTEN_STATUSES or status.lower().startswith("written")
                key = f"{tab_name}:{idx}"
                rows.append({
                    "key": key,
                    "tab": tab_name,
                    "gid": gid,
                    "row": idx,
                    "sub_topic": sub_topic,
                    "title": title,
                    "pillars": pillars,
                    "note_type": note_type,
                    "index_status": status,
                    "sheet_sync": sheet_sync,
                    "sheet_slide_sync": sheet_slide_sync,
                    "written": is_written,
                })
        except Exception:
            continue

    if rows:
        return rows, live_ok
    if existing_notes:
        return [
            {k: v.get(k, "") for k in ("key", "tab", "gid", "row", "sub_topic", "title", "pillars", "note_type", "index_status", "sheet_sync", "written")}
            for v in existing_notes.values()
            if v.get("key")
        ], False
    return [], False


def load_ledger() -> dict:
    if LEDGER_PATH.exists():
        try:
            data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
            if data.get("version") == 2:
                return data
        except Exception:
            pass
    return {"version": 2, "source": "google-sheet", "sheet_id": MASTER_SHEET_ID,
            "current_std_hash": "", "component_hashes": {}, "notes": {}}


def save_ledger(data: dict) -> None:
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def recompute_missing(synced_hashes: dict[str, str], current_comps: dict[str, str]) -> list[str]:
    return [LABELS[k] for k in STANDARD_FILES if synced_hashes.get(k) != current_comps.get(k)]


def scan(announce_on_drift: bool = False) -> dict:
    overall, comps = compute_standard_hashes()
    ledger = load_ledger()
    prev_overall = ledger.get("current_std_hash", "")
    prev_comps = ledger.get("component_hashes", {})
    changed_components = [LABELS[k] for k in STANDARD_FILES if prev_comps and prev_comps.get(k) != comps.get(k)]

    old_notes: dict[str, dict] = ledger.get("notes", {})
    sheet_rows, live_ok = read_sheet_notes(existing_notes=old_notes)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    new_notes: dict[str, dict] = {}
    for row in sheet_rows:
        key = row["key"]
        prev = old_notes.get(key, {})
        synced_hashes = prev.get("synced_hashes", {})
        if row["written"]:
            missing = recompute_missing(synced_hashes, comps)
            sync_state = "Synced" if not missing else "Needs Update"
        else:
            missing = []
            sync_state = "—"
        new_notes[key] = {
            **row,
            "sync_state": sync_state,
            "synced_hashes": synced_hashes,
            "last_synced": prev.get("last_synced", ""),
            "last_synced_hash": prev.get("last_synced_hash", ""),
            "missing_upgrades": missing,
            "last_checked": now,
        }

    ledger.update({
        "version": 2,
        "source": "google-sheet",
        "sheet_id": MASTER_SHEET_ID,
        "current_std_hash": overall,
        "component_hashes": comps,
        "last_scan": now,
        "last_scan_live_sheet": live_ok,
        "notes": new_notes,
    })
    save_ledger(ledger)
    write_report(ledger)
    export_sheet_batches(ledger)

    if announce_on_drift and prev_overall and prev_overall != overall:
        msg = (
            f"Standards changed (STD-{prev_overall} -> STD-{overall}): "
            f"{', '.join(changed_components) or 'standard file'}. "
            f"Older Synced notes flipped to Needs Update — run sheet_standards_sync_batch.json to sync Sheet!"
        )
        try:
            subprocess.run(
                [sys.executable, str(ACTIVITY_SCRIPT), "say", "--agent", "standards-watcher", msg],
                timeout=15, capture_output=True,
            )
        except Exception:
            pass
    return ledger


def mark_synced_keys(keys: list[str], ledger: dict | None = None) -> list[str]:
    if ledger is None:
        ledger = scan(announce_on_drift=False)
    comps = ledger["component_hashes"]
    overall = ledger["current_std_hash"]
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    updated = []
    for k in keys:
        if k in ledger["notes"]:
            n = ledger["notes"][k]
            n["synced_hashes"] = dict(comps)
            n["sync_state"] = "Synced"
            n["missing_upgrades"] = []
            n["last_synced"] = now
            n["last_synced_hash"] = overall
            updated.append(k)
        else:
            print(f"WARNING: key '{k}' not found in Sheet ledger.")
    save_ledger(ledger)
    write_report(ledger)
    export_sheet_batches(ledger)
    return updated


def export_sheet_batches(ledger: dict) -> tuple[int, int]:
    """Generate atomic gsheets batch + raw-batch payloads for every row whose Col I (Standards Sync) drifted."""
    ops = []
    reqs = []
    synced_cnt = needs_cnt = 0
    for n in ledger["notes"].values():
        if not n.get("written"):
            continue
        desired = n["sync_state"]
        if desired == "Synced":
            synced_cnt += 1
        else:
            needs_cnt += 1
        if n.get("sheet_sync") != desired:
            ops.append({
                "op": "write",
                "range": f"'{n['tab']}'!I{n['row']}",
                "data": [[desired]],
            })
            bg, fg = (GREEN_BG, GREEN_FG) if desired == "Synced" else (AMBER_BG, AMBER_FG)
            reqs.append({
                "repeatCell": {
                    "range": {
                        "sheetId": n["gid"],
                        "startRowIndex": n["row"] - 1,
                        "endRowIndex": n["row"],
                        "startColumnIndex": 8,
                        "endColumnIndex": 9,
                    },
                    "cell": {
                        "userEnteredFormat": {
                            "backgroundColor": bg,
                            "horizontalAlignment": "CENTER",
                            "textFormat": {"foregroundColor": fg, "bold": True},
                        }
                    },
                    "fields": "userEnteredFormat(backgroundColor,horizontalAlignment,textFormat(foregroundColor,bold))",
                }
            })
    SHEET_BATCH_PATH.parent.mkdir(parents=True, exist_ok=True)
    SHEET_BATCH_PATH.write_text(json.dumps(ops, indent=2, ensure_ascii=False), encoding="utf-8")
    SHEET_RAW_PATH.write_text(json.dumps({"requests": reqs}, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(ops), synced_cnt + needs_cnt


def write_report(ledger: dict) -> None:
    notes = list(ledger["notes"].values())
    written = [n for n in notes if n.get("written")]
    synced = [n for n in written if n.get("sync_state") == "Synced"]
    needs = [n for n in written if n.get("sync_state") == "Needs Update"]
    planned = [n for n in notes if not n.get("written")]
    drifted_sheet = [n for n in written if n.get("sheet_sync") != n.get("sync_state")]

    lines = [
        "# Standards Sync Status (Auto-Generated · Sheet-First v2)",
        "",
        "> Managed by `engine/scripts/watch_standards_sync.py`. Do not edit by hand.",
        f"> **Last Scan:** `{ledger.get('last_scan', '')}` · **Active Standard Hash:** `STD-{ledger.get('current_std_hash', '')}` · **Sheet Live Read:** `{ledger.get('last_scan_live_sheet', False)}`",
        f"> **Master Sheet:** [`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`](https://docs.google.com/spreadsheets/d/{MASTER_SHEET_ID}/edit)",
        "",
        "## 1. Summary Dashboard",
        "",
        "| Total Topics | Written / Migrated | Synced (Latest Std) | Needs Update | Planned | Sheet Drift Pending |",
        "|---:|---:|---:|---:|---:|---:|",
        f"| {len(notes)} | {len(written)} | **{len(synced)}** | **{len(needs)}** | {len(planned)} | **{len(drifted_sheet)}** |",
        "",
        "## 2. Active Standard Fingerprints",
        "",
        "| Component | File | SHA8 |",
        "|---|---|---|",
    ]
    comps = ledger.get("component_hashes", {})
    for key, (label, path) in STANDARD_FILES.items():
        rel = path.relative_to(REPO).as_posix()
        lines.append(f"| {label} | `{rel}` | `{comps.get(key, '')}` |")

    lines.extend(["", f"## 3. Synced Notes (`STD-{ledger.get('current_std_hash', '')}`) — {len(synced)}", ""])
    if synced:
        lines.extend(["| Tab:Row | Sub-Topic | Title | Last Synced |", "|---|---|---|---|"])
        for n in synced:
            lines.append(f"| `{n['key']}` | {n['sub_topic']} | {n['title']} | {n.get('last_synced', '')} |")
    else:
        lines.append("_None currently match the active standard hash._")

    lines.extend(["", f"## 4. Written Notes That Need Update ({len(needs)})", ""])
    if needs:
        lines.extend(["| Tab:Row | Sub-Topic | Title | Sheet Currently | Missing Upgrades |", "|---|---|---|---|---|"])
        for n in needs:
            miss = ", ".join(n.get("missing_upgrades") or ["Unverified"])
            lines.append(f"| `{n['key']}` | {n['sub_topic']} | {n['title']} | `{n.get('sheet_sync', '—')}` | {miss} |")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def print_status(ledger: dict) -> None:
    notes = list(ledger["notes"].values())
    written = [n for n in notes if n.get("written")]
    synced = [n for n in written if n.get("sync_state") == "Synced"]
    needs = [n for n in written if n.get("sync_state") == "Needs Update"]
    drifted = [n for n in written if n.get("sheet_sync") != n.get("sync_state")]
    print(f"Standard Hash : STD-{ledger['current_std_hash']}")
    print(f"Live Sheet    : {ledger.get('last_scan_live_sheet', False)}")
    print(f"Total Topics  : {len(notes)}")
    print(f"Written/Mig   : {len(written)}")
    print(f"  Synced      : {len(synced)}")
    print(f"  Needs Update: {len(needs)}")
    print(f"  Sheet Drift : {len(drifted)} row(s) pending update")
    print(f"Report        : {REPORT_PATH}")
    print(f"Sheet Batch   : {SHEET_BATCH_PATH}")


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
    ap = argparse.ArgumentParser(description="Sheet-first Standards Sync Watcher v2.")
    ap.add_argument("cmd", nargs="?", default="status", choices=["status", "mark-synced", "mark-prefix"])
    ap.add_argument("targets", nargs="*", help="Keys (e.g. '1. Fundamentals:3') or Sub-Topic prefixes")
    ap.add_argument("--once", action="store_true", help="Run one scan and exit")
    ap.add_argument("--watch", action="store_true", help="Poll continuously every 60s")
    ap.add_argument("--export-sheet-batch", action="store_true", help="Export atomic Sheet update JSON files")
    args = ap.parse_args()

    if args.cmd == "mark-synced":
        if not args.targets:
            ap.error("mark-synced requires at least one key (e.g. '1. Fundamentals:3')")
        updated = mark_synced_keys(args.targets)
        print(f"Marked Synced: {len(updated)} note(s)")
        return

    if args.cmd == "mark-prefix":
        if not args.targets:
            ap.error("mark-prefix requires at least one sub-topic prefix")
        ledger = scan(announce_on_drift=False)
        keys = [
            k for k, n in ledger["notes"].items()
            if n.get("written") and any(n.get("sub_topic", "").startswith(p) for p in args.targets)
        ]
        updated = mark_synced_keys(keys, ledger=ledger)
        print(f"Marked Synced by prefix {args.targets}: {len(updated)} note(s)")
        return

    if args.watch:
        if not acquire_lock():
            return
        try:
            while True:
                scan(announce_on_drift=True)
                time.sleep(60)
        finally:
            try:
                LOCK_PATH.unlink(missing_ok=True)
            except Exception:
                pass
        return

    ledger = scan(announce_on_drift=False)
    print_status(ledger)


if __name__ == "__main__":
    main()
