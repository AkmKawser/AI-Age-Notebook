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
import re
import subprocess
import sys
import time
import zipfile
import xml.etree.ElementTree as ET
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
            {k: v.get(k, "") for k in ("key", "tab", "gid", "row", "sub_topic", "title", "pillars", "note_type", "index_status", "sheet_sync", "sheet_slide_sync", "written")}
            for v in existing_notes.values()
            if v.get("key")
        ], False
    return [], False


def load_ledger() -> dict:
    if LEDGER_PATH.exists():
        try:
            data = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
            if data.get("version") in (2, 3):
                return data
        except Exception:
            pass
    return {"version": 3, "source": "google-sheet", "sheet_id": MASTER_SHEET_ID,
            "current_std_hash": "", "doc_std_hash": "", "slide_std_hash": "",
            "component_hashes": {}, "notes": {}}


def save_ledger(data: dict) -> None:
    LEDGER_PATH.parent.mkdir(parents=True, exist_ok=True)
    LEDGER_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def recompute_missing(synced_hashes: dict[str, str], current_comps: dict[str, str], keys: tuple[str, ...] | None = None) -> list[str]:
    scope = keys if keys is not None else tuple(STANDARD_FILES.keys())
    return [LABELS[k] for k in scope if synced_hashes.get(k) != current_comps.get(k)]


def read_sheet_notes_from_xlsx(xlsx_path: str) -> tuple[list[dict], bool]:
    """Read outline tabs directly from a Drive-exported .xlsx (zero Sheets read quota)."""
    p = Path(xlsx_path)
    if not p.exists():
        return [], False
    rows: list[dict] = []
    tab_meta = {name: gid for name, gid, _ in SHEET_TABS}
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main", "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    with zipfile.ZipFile(p) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.attrib["Id"]: r.attrib["Target"] for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sst = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", ns):
                sst.append("".join(t.text or "" for t in si.findall(".//s:t", ns)))
        for sh in wb.findall(".//s:sheet", ns):
            tab_name = sh.attrib.get("name", "")
            if tab_name not in tab_meta:
                continue
            gid = tab_meta[tab_name]
            rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            root = ET.fromstring(z.read("xl/" + rels[rid].lstrip("/")))
            for r_el in root.findall(".//s:sheetData/s:row", ns):
                idx = int(r_el.attrib.get("r", "0"))
                if idx < 2:
                    continue
                vals = [""] * 12
                for c in r_el.findall("s:c", ns):
                    ref = c.attrib.get("r", "")
                    m_col = re.match(r"^([A-Z]+)", ref)
                    if not m_col:
                        continue
                    col_i = 0
                    for ch in m_col.group(1):
                        col_i = col_i * 26 + (ord(ch) - ord("A") + 1)
                    col_i -= 1
                    if col_i >= 12:
                        continue
                    t = c.attrib.get("t")
                    v = c.find("s:v", ns)
                    if v is None:
                        continue
                    vals[col_i] = sst[int(v.text)] if t == "s" else (v.text or "")
                sub_topic = vals[0].strip()
                if not sub_topic or sub_topic.startswith("▸"):
                    continue
                title = vals[1].strip()
                pillars = vals[2].strip()
                note_type = vals[4].strip()
                status = vals[5].strip()
                sheet_sync = vals[8].strip()
                sheet_slide_sync = vals[9].strip()
                is_written = status.lower() in WRITTEN_STATUSES or status.lower().startswith("written")
                rows.append({
                    "key": f"{tab_name}:{idx}",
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
    return rows, bool(rows)


def scan(announce_on_drift: bool = False, xlsx_path: str = "") -> dict:
    overall, doc_hash, slide_hash, comps = compute_standard_hashes()
    ledger = load_ledger()
    prev_doc = ledger.get("doc_std_hash", "")
    prev_slide = ledger.get("slide_std_hash", "")
    prev_comps = ledger.get("component_hashes", {})
    changed_doc = [LABELS[k] for k in DOC_KEYS if prev_comps and prev_comps.get(k) != comps.get(k)]
    changed_slide = [LABELS[k] for k in SLIDE_KEYS if prev_comps and prev_comps.get(k) != comps.get(k)]

    old_notes: dict[str, dict] = ledger.get("notes", {})
    if xlsx_path:
        sheet_rows, live_ok = read_sheet_notes_from_xlsx(xlsx_path)
    else:
        sheet_rows, live_ok = read_sheet_notes(existing_notes=old_notes)
        # Preserve recent live-read status on offline background polls when ledger already holds live topics
        if not live_ok and old_notes and ledger.get("sheet_live_read"):
            live_ok = True
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    new_notes: dict[str, dict] = {}
    for row in sheet_rows:
        key = row["key"]
        prev = old_notes.get(key, {})
        legacy_hashes = prev.get("synced_hashes", {})
        doc_synced_hashes = prev.get("doc_synced_hashes", legacy_hashes)
        slide_synced_hashes = prev.get("slide_synced_hashes", {})
        if row["written"]:
            doc_missing = recompute_missing(doc_synced_hashes, comps, DOC_KEYS)
            slide_missing = recompute_missing(slide_synced_hashes, comps, SLIDE_KEYS)
            doc_sync_state = "Synced" if not doc_missing else "Needs Update"
            slide_sync_state = "Synced" if not slide_missing else "Needs Update"
            missing = doc_missing + [m for m in slide_missing if m not in doc_missing]
            sync_state = "Synced" if (doc_sync_state == "Synced" and slide_sync_state == "Synced") else "Needs Update"
        else:
            doc_missing = slide_missing = missing = []
            doc_sync_state = slide_sync_state = sync_state = "—"
        new_notes[key] = {
            **row,
            "sync_state": sync_state,
            "doc_sync_state": doc_sync_state,
            "slide_sync_state": slide_sync_state,
            "synced_hashes": {**doc_synced_hashes, **slide_synced_hashes},
            "doc_synced_hashes": doc_synced_hashes,
            "slide_synced_hashes": slide_synced_hashes,
            "last_synced": prev.get("last_synced", ""),
            "doc_last_synced": prev.get("doc_last_synced", prev.get("last_synced", "")),
            "slide_last_synced": prev.get("slide_last_synced", ""),
            "last_synced_hash": prev.get("last_synced_hash", ""),
            "doc_last_synced_hash": prev.get("doc_last_synced_hash", ""),
            "slide_last_synced_hash": prev.get("slide_last_synced_hash", ""),
            "missing_upgrades": missing,
            "doc_missing_upgrades": doc_missing,
            "slide_missing_upgrades": slide_missing,
            "last_checked": now,
        }

    ledger.update({
        "version": 3,
        "source": "google-sheet",
        "sheet_id": MASTER_SHEET_ID,
        "current_std_hash": overall,
        "doc_std_hash": doc_hash,
        "slide_std_hash": slide_hash,
        "component_hashes": comps,
        "last_scan": now,
        "last_scan_live_sheet": live_ok,
        "notes": new_notes,
    })
    save_ledger(ledger)
    write_report(ledger)
    export_sheet_batches(ledger)
    try:
        import build_standards_changelog
        build_standards_changelog.build_changelog_payload(ledger, changed_doc=changed_doc, changed_slide=changed_slide)
    except Exception:
        pass

    drifted_parts = []
    if prev_doc and prev_doc != doc_hash:
        drifted_parts.append(f"Doc Sync DOC-{prev_doc} -> DOC-{doc_hash} ({', '.join(changed_doc)})")
    if prev_slide and prev_slide != slide_hash:
        drifted_parts.append(f"Slide Sync SLD-{prev_slide} -> SLD-{slide_hash} ({', '.join(changed_slide)})")
    if announce_on_drift and drifted_parts:
        msg = (
            f"Standards changed: {'; '.join(drifted_parts)}. "
            f"Older Synced rows flipped to Needs Update — run sheet_standards_sync_batch.json to sync Sheet Col I/J!"
        )
        try:
            subprocess.run(
                [sys.executable, str(ACTIVITY_SCRIPT), "say", "--agent", "standards-watcher", msg],
                timeout=15, capture_output=True,
            )
        except Exception:
            pass
    return ledger


def mark_synced_keys(keys: list[str], ledger: dict | None = None, target_type: str = "both") -> list[str]:
    if ledger is None:
        ledger = scan(announce_on_drift=False)
    comps = ledger["component_hashes"]
    overall = ledger["current_std_hash"]
    doc_hash = ledger["doc_std_hash"]
    slide_hash = ledger["slide_std_hash"]
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    updated = []
    for k in keys:
        if k in ledger["notes"]:
            n = ledger["notes"][k]
            if target_type in ("doc", "both"):
                n["doc_synced_hashes"] = {dk: comps[dk] for dk in DOC_KEYS}
                n["doc_sync_state"] = "Synced"
                n["doc_missing_upgrades"] = []
                n["doc_last_synced"] = now
                n["doc_last_synced_hash"] = doc_hash
            if target_type in ("slide", "both"):
                n["slide_synced_hashes"] = {sk: comps[sk] for sk in SLIDE_KEYS}
                n["slide_sync_state"] = "Synced"
                n["slide_missing_upgrades"] = []
                n["slide_last_synced"] = now
                n["slide_last_synced_hash"] = slide_hash
            n["synced_hashes"] = {**n.get("doc_synced_hashes", {}), **n.get("slide_synced_hashes", {})}
            n["missing_upgrades"] = n.get("doc_missing_upgrades", []) + [
                m for m in n.get("slide_missing_upgrades", []) if m not in n.get("doc_missing_upgrades", [])
            ]
            n["sync_state"] = "Synced" if (n.get("doc_sync_state") == "Synced" and n.get("slide_sync_state") == "Synced") else "Needs Update"
            n["last_synced"] = now
            n["last_synced_hash"] = overall
            updated.append(k)
        else:
            print(f"WARNING: key '{k}' not found in Sheet ledger.")
    save_ledger(ledger)
    write_report(ledger)
    export_sheet_batches(ledger)
    return updated


def _append_cell_update(ops: list[dict], reqs: list[dict], n: dict, col_letter: str, col_idx: int, desired: str) -> None:
    ops.append({
        "op": "write",
        "range": f"'{n['tab']}'!{col_letter}{n['row']}",
        "data": [[desired]],
    })
    bg, fg = (GREEN_BG, GREEN_FG) if desired == "Synced" else (RED_BG, RED_FG)
    reqs.append({
        "repeatCell": {
            "range": {
                "sheetId": n["gid"],
                "startRowIndex": n["row"] - 1,
                "endRowIndex": n["row"],
                "startColumnIndex": col_idx,
                "endColumnIndex": col_idx + 1,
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


def export_sheet_batches(ledger: dict) -> tuple[int, int]:
    """Generate atomic gsheets batch + raw-batch payloads for drifted Col I (Doc Sync) and Col J (Slide Sync)."""
    ops: list[dict] = []
    reqs: list[dict] = []
    written_cnt = 0
    for n in ledger["notes"].values():
        if not n.get("written"):
            continue
        written_cnt += 1
        desired_doc = n.get("doc_sync_state", n["sync_state"])
        desired_slide = n.get("slide_sync_state", "Needs Update")
        if n.get("sheet_sync") != desired_doc:
            _append_cell_update(ops, reqs, n, "I", 8, desired_doc)
        if n.get("sheet_slide_sync") != desired_slide:
            _append_cell_update(ops, reqs, n, "J", 9, desired_slide)
    SHEET_BATCH_PATH.parent.mkdir(parents=True, exist_ok=True)
    SHEET_BATCH_PATH.write_text(json.dumps(ops, indent=2, ensure_ascii=False), encoding="utf-8")
    SHEET_RAW_PATH.write_text(json.dumps({"requests": reqs}, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(ops), written_cnt


def write_report(ledger: dict) -> None:
    notes = list(ledger["notes"].values())
    written = [n for n in notes if n.get("written")]
    doc_synced = [n for n in written if n.get("doc_sync_state") == "Synced"]
    doc_needs = [n for n in written if n.get("doc_sync_state") == "Needs Update"]
    slide_synced = [n for n in written if n.get("slide_sync_state") == "Synced"]
    slide_needs = [n for n in written if n.get("slide_sync_state") == "Needs Update"]
    planned = [n for n in notes if not n.get("written")]
    drifted_doc = [n for n in written if n.get("sheet_sync") != n.get("doc_sync_state")]
    drifted_slide = [n for n in written if n.get("sheet_slide_sync") != n.get("slide_sync_state")]

    lines = [
        "# Standards Sync Status (Auto-Generated · Dual Doc/Slide v3)",
        "",
        "> Managed by `engine/scripts/watch_standards_sync.py`. Do not edit by hand.",
        f"> **Last Scan:** `{ledger.get('last_scan', '')}` · **Doc Hash:** `DOC-{ledger.get('doc_std_hash', '')}` · **Slide Hash:** `SLD-{ledger.get('slide_std_hash', '')}` · **Sheet Live Read:** `{ledger.get('last_scan_live_sheet', False)}`",
        f"> **Master Sheet:** [`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`](https://docs.google.com/spreadsheets/d/{MASTER_SHEET_ID}/edit)",
        "",
        "## 1. Summary Dashboard",
        "",
        "| Track | Column | Total Written | Synced | Needs Update | Sheet Drift |",
        "|---|---|---:|---:|---:|---:|",
        f"| **Google Doc** | `Col I` (`Doc Sync`) | {len(written)} | **{len(doc_synced)}** | **{len(doc_needs)}** | **{len(drifted_doc)}** |",
        f"| **Google Slide** | `Col J` (`Slide Sync`) | {len(written)} | **{len(slide_synced)}** | **{len(slide_needs)}** | **{len(drifted_slide)}** |",
        "",
        f"Total Topics: **{len(notes)}** · Planned: **{len(planned)}**",
        "",
        "## 2. Active Standard Fingerprints",
        "",
        "| Track | Component | File | SHA8 |",
        "|---|---|---|---|",
    ]
    comps = ledger.get("component_hashes", {})
    for key, (label, path) in STANDARD_FILES.items():
        rel = path.relative_to(REPO).as_posix()
        tracks = []
        if key in DOC_KEYS:
            tracks.append("Doc")
        if key in SLIDE_KEYS:
            tracks.append("Slide")
        lines.append(f"| {' + '.join(tracks)} | {label} | `{rel}` | `{comps.get(key, '')}` |")

    lines.extend(["", f"## 3. Slide Sync — Synced (`SLD-{ledger.get('slide_std_hash', '')}`) — {len(slide_synced)}", ""])
    if slide_synced:
        lines.extend(["| Tab:Row | Sub-Topic | Title | Last Synced |", "|---|---|---|---|"])
        for n in slide_synced:
            lines.append(f"| `{n['key']}` | {n['sub_topic']} | {n['title']} | {n.get('slide_last_synced', '')} |")
    else:
        lines.append("_None currently match the active slide standard hash._")

    lines.extend(["", f"## 4. Doc Sync — Synced (`DOC-{ledger.get('doc_std_hash', '')}`) — {len(doc_synced)}", ""])
    if doc_synced:
        lines.extend(["| Tab:Row | Sub-Topic | Title | Last Synced |", "|---|---|---|---|"])
        for n in doc_synced:
            lines.append(f"| `{n['key']}` | {n['sub_topic']} | {n['title']} | {n.get('doc_last_synced', '')} |")
    else:
        lines.append("_None currently match the active doc standard hash._")

    lines.extend(["", f"## 5. Written Notes Needing Update (Doc: {len(doc_needs)} · Slide: {len(slide_needs)})", ""])
    needs_any = [n for n in written if n.get("doc_sync_state") != "Synced" or n.get("slide_sync_state") != "Synced"]
    if needs_any:
        lines.extend(["| Tab:Row | Sub-Topic | Title | Doc (`I`) | Slide (`J`) | Missing Upgrades |", "|---|---|---|---|---|---|"])
        for n in needs_any:
            miss = ", ".join(n.get("missing_upgrades") or ["Unverified"])
            lines.append(f"| `{n['key']}` | {n['sub_topic']} | {n['title']} | `{n.get('doc_sync_state', '—')}` | `{n.get('slide_sync_state', '—')}` | {miss} |")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def print_status(ledger: dict) -> None:
    notes = list(ledger["notes"].values())
    written = [n for n in notes if n.get("written")]
    doc_synced = [n for n in written if n.get("doc_sync_state") == "Synced"]
    doc_needs = [n for n in written if n.get("doc_sync_state") == "Needs Update"]
    slide_synced = [n for n in written if n.get("slide_sync_state") == "Synced"]
    slide_needs = [n for n in written if n.get("slide_sync_state") == "Needs Update"]
    drifted_doc = [n for n in written if n.get("sheet_sync") != n.get("doc_sync_state")]
    drifted_slide = [n for n in written if n.get("sheet_slide_sync") != n.get("slide_sync_state")]
    print(f"Standard Hash : STD-{ledger['current_std_hash']} (Doc: DOC-{ledger.get('doc_std_hash', '')} | Slide: SLD-{ledger.get('slide_std_hash', '')})")
    print(f"Live Sheet    : {ledger.get('last_scan_live_sheet', False)}")
    print(f"Total Topics  : {len(notes)} | Written/Mig: {len(written)}")
    print(f"  Doc Sync (I): {len(doc_synced)} Synced | {len(doc_needs)} Needs Update | {len(drifted_doc)} Sheet Drift")
    print(f"  Slide    (J): {len(slide_synced)} Synced | {len(slide_needs)} Needs Update | {len(drifted_slide)} Sheet Drift")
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
    ap.add_argument("--type", dest="target_type", default="both", choices=["doc", "slide", "both"],
                    help="Which track to mark synced: doc (Col I), slide (Col J), or both")
    ap.add_argument("--once", action="store_true", help="Run one scan and exit")
    ap.add_argument("--xlsx", default="", help="Read Master Sheet from a Drive-exported .xlsx file")
    ap.add_argument("--watch", action="store_true", help="Poll continuously every 60s")
    ap.add_argument("--export-sheet-batch", action="store_true", help="Export atomic Sheet update JSON files")
    args = ap.parse_args()

    if args.cmd == "mark-synced":
        if not args.targets:
            ap.error("mark-synced requires at least one key (e.g. '1. Fundamentals:3')")
        updated = mark_synced_keys(args.targets, target_type=args.target_type)
        print(f"Marked Synced ({args.target_type}): {len(updated)} note(s)")
        return

    if args.cmd == "mark-prefix":
        if not args.targets:
            ap.error("mark-prefix requires at least one sub-topic prefix")
        ledger = scan(announce_on_drift=False)
        keys = [
            k for k, n in ledger["notes"].items()
            if n.get("written") and any(n.get("sub_topic", "").startswith(p) for p in args.targets)
        ]
        updated = mark_synced_keys(keys, ledger=ledger, target_type=args.target_type)
        print(f"Marked Synced ({args.target_type}) by prefix {args.targets}: {len(updated)} note(s)")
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

    ledger = scan(announce_on_drift=False, xlsx_path=args.xlsx)
    print_status(ledger)


if __name__ == "__main__":
    main()
