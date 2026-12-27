"""Standards Sync Watcher — tracks which written notes match the latest note, diagram & slide standards.

Whenever a canonical standard file changes (note gold standard, slide gold standard, Pro C4-Plus
diagram library, shared universal opener, animated Relation GIF, or universal rules), this
watcher computes a new component-level SHA256 fingerprint, automatically marks every previously
synced note as `Needs Update` (listing the exact components that drifted), regenerates
`documentation/standards-sync-status.md`, and announces drift via `watch_agent_activity.py`.

Usage:
    python engine/scripts/watch_standards_sync.py status
    python engine/scripts/watch_standards_sync.py mark-synced 1.8.13 [1.0 ...]
    python engine/scripts/watch_standards_sync.py --once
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
PLAIN_REPORT_PATH = REPO / "engine" / "state" / "standards_sync_tab.txt"
LOCK_PATH = REPO / "engine" / "state" / "watch_standards_sync.lock"
INDEX_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
INDEX_OUTLINE_TAB = "t.avot8g27g9t9"
INDEX_SYNC_TAB = "t.24755hx16imo"
ACTIVITY_SCRIPT = REPO / "engine" / "scripts" / "watch_agent_activity.py"

STANDARD_FILES: dict[str, tuple[str, Path]] = {
    "note":    ("9-Section Note Standard",    REPO / "documentation" / "note-gold-standard.md"),
    "slide":   ("10-Slide Master Standard",   REPO / "documentation" / "slide-gold-standard.md"),
    "diagram": ("Pro C4-Plus Diagram Engine", REPO / "engine" / "scripts" / "pro_c4_diagrams.py"),
    "opener":  ("Universal Opener Module",    REPO / "engine" / "scripts" / "gdocs_notes" / "slides" / "universal_opener.py"),
    "rel_gif": ("6-Pillar Relation GIF",      REPO / "engine" / "scripts" / "gdocs_notes" / "slides" / "assets" / "compass_2x3_relationship_animated.gif"),
    "rules":   ("Universal Rules",            REPO / "rules" / "universal_rules.md"),
}

LABELS = {
    "note":    "Note (9-Section)",
    "slide":   "Slide (10-Slide Deck)",
    "diagram": "Diagram (Pro C4-Plus)",
    "opener":  "Opener (universal_opener.py)",
    "rel_gif": "Relation GIF",
    "rules":   "Universal Rules",
}

WRITTEN_STATUSES = {"written", "done", "complete", "completed", "published"}


def sha8(path: Path) -> str:
    if not path.exists():
        return "missing"
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:8]


def compute_standard_hashes() -> tuple[str, dict[str, str]]:
    comps = {k: sha8(p) for k, (_, p) in STANDARD_FILES.items()}
    joined = "|".join(f"{k}:{comps[k]}" for k in sorted(comps))
    overall = hashlib.sha256(joined.encode("utf-8")).hexdigest()[:8]
    return overall, comps


def read_master_index_notes(existing_notes: dict[str, dict] | None = None) -> list[dict]:
    """Read outline rows from the CLOUD Master Index Google Doc (fallback: cached ledger)."""
    try:
        res = subprocess.run(
            f'gdocs readonly extract-tables {INDEX_DOC_ID} --tab {INDEX_OUTLINE_TAB} --json',
            shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
        )
        if res.returncode == 0 and res.stdout.strip():
            data = json.loads(res.stdout)
            tables = data.get("tables", data) if isinstance(data, dict) else data
            for tbl in tables:
                trows = tbl.get("rows", []) if isinstance(tbl, dict) else tbl
                if not trows or len(trows) < 10:
                    continue
                header = [str(c).strip().lower() for c in (trows[0].get("cells", trows[0]) if isinstance(trows[0], dict) else trows[0])]
                if any("sub-sub-topic" in h for h in header):
                    rows = []
                    for r in trows[1:]:
                        vals = [str(c).strip().replace("\n", " ") for c in (r.get("cells", r) if isinstance(r, dict) else r)]
                        if len(vals) < 6 or not vals[0]:
                            continue
                        code, topic, sub_topic, title, note_type, status = vals[:6]
                        is_written = status.lower() in WRITTEN_STATUSES or status.lower().startswith("written")
                        rows.append({
                            "code": code, "topic": topic, "sub_topic": sub_topic,
                            "title": title, "note_type": note_type,
                            "index_status": status, "written": is_written,
                        })
                    if rows:
                        return rows
    except Exception:
        pass
    # Fallback to already-cached notes in ledger so offline/rate-limited scans still work cleanly
    if existing_notes:
        return [
            {k: v[k] for k in ("code", "topic", "sub_topic", "title", "note_type", "index_status", "written")}
            for v in existing_notes.values()
        ]
    return []


def load_ledger() -> dict:
    if LEDGER_PATH.exists():
        try:
            return json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"version": 1, "current_std_hash": "", "component_hashes": {}, "notes": {}}


def save_ledger(data: dict) -> None:
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def recompute_missing(synced_hashes: dict[str, str], current_comps: dict[str, str]) -> list[str]:
    missing = []
    for k in ("note", "diagram", "slide", "opener", "rel_gif", "rules"):
        if synced_hashes.get(k) != current_comps.get(k):
            missing.append(LABELS[k])
    return missing


def scan(announce_on_drift: bool = False) -> dict:
    overall, comps = compute_standard_hashes()
    ledger = load_ledger()
    prev_overall = ledger.get("current_std_hash", "")
    prev_comps = ledger.get("component_hashes", {})

    changed_components = [
        LABELS[k] for k in STANDARD_FILES if prev_comps and prev_comps.get(k) != comps.get(k)
    ]

    notes_map: dict[str, dict] = ledger.get("notes", {})
    index_rows = read_master_index_notes(existing_notes=notes_map)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    for row in index_rows:
        code = row["code"]
        entry = notes_map.get(code, {})
        synced_hashes = entry.get("synced_hashes", {})
        if row["written"]:
            missing = recompute_missing(synced_hashes, comps)
            sync_state = "Synced" if not missing else "Needs Update"
        else:
            missing = []
            sync_state = "Not Written"

        notes_map[code] = {
            **row,
            "sync_state": sync_state,
            "synced_hashes": synced_hashes,
            "last_synced": entry.get("last_synced", ""),
            "missing_upgrades": missing,
            "last_checked": now,
        }

    ledger["version"] = 1
    ledger["current_std_hash"] = overall
    ledger["component_hashes"] = comps
    ledger["last_scan"] = now
    ledger["notes"] = notes_map
    save_ledger(ledger)
    write_report(ledger)

    if announce_on_drift and prev_overall and prev_overall != overall:
        msg = f"Standards changed ({prev_overall} -> {overall}): {', '.join(changed_components) or 'config'}. Updated standards-sync-status.md."
        try:
            subprocess.run(
                [sys.executable, str(ACTIVITY_SCRIPT), "say", "--agent", "standards-watcher", msg],
                timeout=15, capture_output=True
            )
        except Exception:
            pass
    return ledger


def mark_synced(codes: list[str]) -> dict:
    ledger = scan(announce_on_drift=False)
    comps = ledger["component_hashes"]
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    updated = []
    for code in codes:
        if code in ledger["notes"]:
            ledger["notes"][code]["synced_hashes"] = dict(comps)
            ledger["notes"][code]["sync_state"] = "Synced"
            ledger["notes"][code]["missing_upgrades"] = []
            ledger["notes"][code]["last_synced"] = now
            updated.append(code)
        else:
            print(f"WARNING: code '{code}' not found in Master Index ledger.")
    save_ledger(ledger)
    write_report(ledger)
    print(f"Marked Synced ({ledger['current_std_hash']}): {', '.join(updated) if updated else 'none'}")
    return ledger


def write_report(ledger: dict) -> None:
    notes = list(ledger["notes"].values())
    written = [n for n in notes if n["written"]]
    synced = [n for n in written if n["sync_state"] == "Synced"]
    needs = [n for n in written if n["sync_state"] == "Needs Update"]
    not_written = [n for n in notes if not n["written"]]

    lines = [
        "# Standards Sync Status (Auto-Generated)",
        "",
        "> Managed by `engine/scripts/watch_standards_sync.py`. Do not edit by hand.",
        f"> **Last Scan:** `{ledger.get('last_scan', '')}` · **Active Standard Hash:** `STD-{ledger.get('current_std_hash', '')}`",
        "",
        "## 1. Summary Dashboard",
        "",
        "| Total Topics | Written | Synced (Up-to-Date) | Needs Update | Not Written |",
        "|---:|---:|---:|---:|---:|",
        f"| {len(notes)} | {len(written)} | **{len(synced)}** | **{len(needs)}** | {len(not_written)} |",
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

    lines.extend([
        "",
        "## 3. Synced Notes (Match Current Standard)",
        "",
    ])
    if synced:
        lines.append("| Code | Topic | Title | Last Synced |")
        lines.append("|---|---|---|---|")
        for n in synced:
            lines.append(f"| `{n['code']}` | {n['sub_topic']} | {n['title']} | {n.get('last_synced', '')} |")
    else:
        lines.append("_None currently match the active standard hash._")

    lines.extend([
        "",
        f"## 4. Written Notes That Need Update ({len(needs)})",
        "",
        "| Code | Topic | Title | Missing Upgrades |",
        "|---|---|---|---|",
    ])
    for n in needs:
        miss = ", ".join(n["missing_upgrades"]) if n["missing_upgrades"] else "Unverified"
        lines.append(f"| `{n['code']}` | {n['sub_topic']} | {n['title']} | {miss} |")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Plain-text version for reliable Google Docs tab sync via `gdocs mutate write`
    plain = [
        "STANDARDS SYNC STATUS DASHBOARD",
        f"Last Scan: {ledger.get('last_scan', '')}   |   Active Standard: STD-{ledger.get('current_std_hash', '')}",
        "Managed automatically by engine/scripts/watch_standards_sync.py (Watcher #9)",
        "",
        "1. SUMMARY",
        f"Total Topics : {len(notes)}",
        f"Written      : {len(written)}",
        f"Synced       : {len(synced)}   (matches latest 9-Section + Pro C4-Plus + 10-Slide Master Deck)",
        f"Needs Update : {len(needs)}   (written on older format — queued for upgrade)",
        f"Not Written  : {len(not_written)}",
        "",
        "2. ACTIVE STANDARD FINGERPRINTS",
    ]
    for key, (label, _) in STANDARD_FILES.items():
        plain.append(f"  {label:<28}: {comps.get(key, '')}")
    plain.extend(["", f"3. SYNCED NOTES ({len(synced)})"])
    for n in synced:
        plain.append(f"  [OK] {n['code']}  —  {n['title']}  (synced {n.get('last_synced', '')})")
    plain.extend(["", f"4. WRITTEN NOTES THAT NEED UPDATE ({len(needs)})"])
    for n in needs:
        miss = ", ".join(n["missing_upgrades"]) if n["missing_upgrades"] else "Unverified"
        plain.append(f"  [NEEDS UPDATE] {n['code']}  —  {n['title']}  |  Missing: {miss}")
    PLAIN_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    PLAIN_REPORT_PATH.write_text("\n".join(plain) + "\n", encoding="utf-8")


def print_status(ledger: dict) -> None:
    notes = list(ledger["notes"].values())
    written = [n for n in notes if n["written"]]
    synced = [n for n in written if n["sync_state"] == "Synced"]
    needs = [n for n in written if n["sync_state"] == "Needs Update"]
    print(f"Standard Hash : STD-{ledger['current_std_hash']}")
    print(f"Total Topics  : {len(notes)}")
    print(f"Written       : {len(written)}")
    print(f"  Synced      : {len(synced)}")
    print(f"  Needs Update: {len(needs)}")
    if synced:
        print("Synced codes  :", ", ".join(n["code"] for n in synced))
    print(f"Report        : {REPORT_PATH}")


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
    ap = argparse.ArgumentParser(description="Track which written notes match the latest standards.")
    ap.add_argument("cmd", nargs="?", default="status", choices=["status", "mark-synced"])
    ap.add_argument("codes", nargs="*", help="Note codes for mark-synced (e.g., 1.8.13)")
    ap.add_argument("--once", action="store_true", help="Run one scan and exit")
    ap.add_argument("--watch", action="store_true", help="Poll continuously every 60s")
    ap.add_argument("--sync-tab", action="store_true", help="Push standards-sync-status.md to the Master Index Standards Sync tab")
    args = ap.parse_args()

    if args.cmd == "mark-synced":
        if not args.codes:
            ap.error("mark-synced requires at least one note code (e.g., 1.8.13)")
        mark_synced(args.codes)
        if args.sync_tab:
            subprocess.run(
                f'gdocs mutate write {INDEX_DOC_ID} --file "{PLAIN_REPORT_PATH}" --clear --tab {INDEX_SYNC_TAB}',
                shell=True, timeout=60
            )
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
    if args.sync_tab:
        subprocess.run(
            f'gdocs mutate write {INDEX_DOC_ID} --file "{PLAIN_REPORT_PATH}" --clear --tab {INDEX_SYNC_TAB}',
            shell=True, timeout=60
        )


if __name__ == "__main__":
    main()
