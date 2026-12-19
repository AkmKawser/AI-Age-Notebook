#!/usr/bin/env python3
"""
engine/scripts/gdocs_notes/check_index_sync.py
Checks whether any new topics exist in Google Docs (via gdocs_manifest.json)
that are missing from System_Design_Index.docx, and automatically regenerates
System_Design_Index.docx so all written notes and links stay in sync.
"""
import argparse
import sys
from pathlib import Path
from docx import Document

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gdocs_manifest as gm
import generate_gdocs_portal_docx as portal
import sync_written_to_outline_tabs as sync_out

DOCX_PATH = portal.ROOT / "System Design — Master Outline & Document Directory.docx"


def get_docx_tab_names() -> set[str]:
    if not DOCX_PATH.exists():
        return set()
    doc = Document(DOCX_PATH)
    if not doc.tables:
        return set()
    return {row.cells[0].text.strip() for row in doc.tables[0].rows[1:] if row.cells[0].text.strip()}


def get_docx_topic_codes() -> set[str]:
    if not DOCX_PATH.exists():
        return set()
    doc = Document(DOCX_PATH)
    if len(doc.tables) < 2:
        return set()
    codes = set()
    for row in doc.tables[1].rows[1:]:
        code = row.cells[0].text.strip()
        if code:
            codes.add(code)
    return codes


def get_manifest_topics() -> dict:
    mf = gm.load_manifest()
    found = {}
    for tid, info in mf.get("tabs", {}).items():
        for h in info.get("headings", []):
            code = h.get("code", "")
            if code:
                found[code] = (tid, h.get("title", ""), h.get("headingId", ""))
    return found


MASTER_OUTLINE_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"


def export_master_outline_docx() -> bool:
    """Rule 90: Export an exact 1:1 .docx copy of System Design — Master Outline & Document Directory."""
    import subprocess
    import time

    cmd = f'gdocs readonly export {MASTER_OUTLINE_DOC_ID} --format docx --output "{DOCX_PATH}"'
    for attempt in range(4):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            print(f"[IndexChecker] Exported exact 1:1 copy of Master Outline ({MASTER_OUTLINE_DOC_ID}) -> {DOCX_PATH.name}", flush=True)
            return True
        err = res.stderr or res.stdout
        if ("rateLimitExceeded" in err or "Quota exceeded" in err) and attempt < 3:
            time.sleep(25 * (attempt + 1))
            continue
        raise RuntimeError(f"Master Outline export failed: {err}")
    return False


def sync_if_needed(refresh: bool = False, force_regen: bool = False) -> bool:
    if refresh:
        for tid in gm.KNOWN_TABS:
            gm.smart_dump_tab(tid, gm.SCRATCH / f"audit_univ_{tid}.json")

    manifest_topics = get_manifest_topics()
    docx_codes = get_docx_topic_codes()
    docx_tabs = get_docx_tab_names()
    expected_tabs = {name for name, _, _ in portal.MAIN_TABS}
    missing_tabs = sorted(expected_tabs - docx_tabs)
    missing_in_docx = sorted(set(manifest_topics.keys()) - docx_codes, key=lambda c: tuple(int(x) for x in c.split(".")))

    if missing_tabs or missing_in_docx or not DOCX_PATH.exists() or force_regen:
        print(f"[IndexChecker] Syncing System_Design_Index.docx (missing tabs: {len(missing_tabs)}, new topics: {missing_in_docx})...", flush=True)
        return export_master_outline_docx()
    print(f"[IndexChecker] System_Design_Index.docx is up to date ({len(docx_tabs)} tabs, {len(docx_codes)} topics).", flush=True)
    return False


def main():
    ap = argparse.ArgumentParser(description="Check and auto-sync System_Design_Index.docx with Google Docs")
    ap.add_argument("--refresh", action="store_true", help="Check Google Drive modifiedTime and refresh changed tabs first")
    ap.add_argument("--force", action="store_true", help="Force regenerate System_Design_Index.docx")
    args = ap.parse_args()
    sync_if_needed(refresh=args.refresh, force_regen=args.force)


if __name__ == "__main__":
    main()
