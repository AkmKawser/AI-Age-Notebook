#!/usr/bin/env python3
"""
engine/scripts/gdocs_notes/gdocs_manifest.py
Maintains a lightweight local structural index (gdocs_manifest.json) and a
Google Drive modifiedTime smart cache so reading/auditing Google Docs tabs
takes <0.1s with zero redundant API calls when a tab has not changed.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne

DOC_ID = ne.DOC_ID
SCRATCH = ne.SCRATCH
MANIFEST_PATH = Path(__file__).resolve().parent / "gdocs_manifest.json"

KNOWN_TABS = {
    "t.avot8g27g9t9": "Outline.",
    "t.gxuw2zdfib3o": "1. Fundamentals",
    "t.n5w6y293ippa": "2. HLD",
    "t.wtjk7egjht0y": "Distributed Systems",
    "t.a1nop1g6zmy9": "Traffic Ingress",
    "t.nrlv5aen8zu5": "Scaling Databases",
    "t.p30lrnph23z8": "Messaging & Queues",
}


def load_manifest() -> dict:
    if MANIFEST_PATH.exists():
        try:
            return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"doc_id": DOC_ID, "modifiedTime": "", "tabs": {}}


def save_manifest(data: dict):
    MANIFEST_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")


def get_drive_modified_time() -> str:
    """Fast 1-call metadata check via gdrive CLI."""
    try:
        res = subprocess.run(
            f"gdrive readonly info {DOC_ID} --json",
            shell=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=20,
        )
        if res.returncode == 0 and res.stdout.strip():
            info = json.loads(res.stdout)
            return info.get("modifiedTime", "") or ""
    except Exception:
        pass
    return ""


def summarize_tab_json(tab_id: str, json_path: Path) -> dict:
    d = ne.load_json(json_path)
    body = d.get("body", d).get("content", [])
    tables_count = sum(1 for el in body if "table" in el)
    images_count = sum(
        1
        for el in body
        if "paragraph" in el
        for r in el["paragraph"].get("elements", [])
        if "inlineObjectElement" in r
    )

    h1_indices = []
    for i, el in enumerate(body):
        if "paragraph" in el and el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_1":
            t = ne.para_text(el).strip()
            ct = ne.parse_topic_tuple(t)
            if ct is not None:
                h1_indices.append((i, el["startIndex"], f"{ct[0]}.{ct[1]}", t, el["paragraph"].get("paragraphStyle", {}).get("headingId", "")))

    headings = []
    for idx_h, (b_i, s_idx, code, title, hid) in enumerate(h1_indices):
        next_b_i = h1_indices[idx_h + 1][0] if idx_h + 1 < len(h1_indices) else len(body)
        e_idx = body[next_b_i - 1].get("endIndex", s_idx) if next_b_i > b_i else s_idx
        words = 0
        steps = 0
        for el in body[b_i:next_b_i]:
            if "paragraph" in el:
                txt = ne.para_text(el).strip()
                words += len(txt.split())
                if el["paragraph"].get("paragraphStyle", {}).get("namedStyleType") == "HEADING_2" and re.match(r"^\d+\.\s+", txt):
                    steps += 1
        headings.append({
            "code": code,
            "title": title,
            "headingId": hid,
            "startIndex": s_idx,
            "endIndex": e_idx,
            "wordCount": words,
            "stepsCount": steps,
        })

    return {
        "name": KNOWN_TABS.get(tab_id, tab_id),
        "tablesCount": tables_count,
        "imagesCount": images_count,
        "cachedDumpPath": str(json_path),
        "headings": headings,
    }


def update_manifest_from_json(tab_id: str, json_path: Path, modified_time: str = ""):
    mf = load_manifest()
    if modified_time:
        mf["modifiedTime"] = modified_time
    mf["tabs"][tab_id] = summarize_tab_json(tab_id, json_path)
    save_manifest(mf)


def smart_dump_tab(tab_id: str, out_path: Path, force: bool = False) -> Path:
    """Reuses cached tab JSON if Google Drive modifiedTime is unchanged; otherwise fetches live."""
    mf = load_manifest()
    live_mtime = "" if force else get_drive_modified_time()
    tab_entry = mf.get("tabs", {}).get(tab_id, {})
    cached_p = Path(tab_entry.get("cachedDumpPath", "")) if tab_entry.get("cachedDumpPath") else None

    if (
        not force
        and live_mtime
        and live_mtime == mf.get("modifiedTime")
        and cached_p
        and cached_p.exists()
    ):
        if cached_p.resolve() != out_path.resolve():
            out_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cached_p, out_path)
        return out_path

    ne.TAB_ID = tab_id
    ne.dump_live(out_path)
    if not live_mtime:
        live_mtime = get_drive_modified_time()
    update_manifest_from_json(tab_id, out_path, modified_time=live_mtime)
    return out_path


def seed_from_scratch():
    """Seeds gdocs_manifest.json from existing latest scratch dumps without extra API calls."""
    candidates = {
        "t.wtjk7egjht0y": SCRATCH / "audit_univ_t.wtjk7egjht0y.json",
        "t.a1nop1g6zmy9": SCRATCH / "audit_univ_t.a1nop1g6zmy9.json",
        "t.nrlv5aen8zu5": SCRATCH / "audit_univ_t.nrlv5aen8zu5.json",
        "t.p30lrnph23z8": SCRATCH / "audit_univ_t.p30lrnph23z8.json",
        "t.n5w6y293ippa": SCRATCH / "audit_univ_t.n5w6y293ippa.json",
        "t.avot8g27g9t9": SCRATCH / "outline_attr_pre.json",
    }
    mtime = get_drive_modified_time()
    mf = load_manifest()
    if mtime:
        mf["modifiedTime"] = mtime
    seeded = 0
    for tid, p in candidates.items():
        if p.exists():
            mf["tabs"][tid] = summarize_tab_json(tid, p)
            seeded += 1
    save_manifest(mf)
    print(f"Seeded {seeded} tab(s) into {MANIFEST_PATH.name} (modifiedTime={mtime or 'unknown'}).", flush=True)


def print_summary():
    mf = load_manifest()
    print(f"=== GDOCS MANIFEST ({mf.get('modifiedTime') or 'untracked'}) ===")
    for tid, info in mf.get("tabs", {}).items():
        print(f"[{info.get('name', tid)} ({tid})] Tables={info.get('tablesCount')}, Images={info.get('imagesCount')}")
        for h in info.get("headings", []):
            print(f"  {h['code']} {h['title']} [{h['startIndex']}..{h['endIndex']}, {h['stepsCount']} steps, {h['wordCount']}w, hid={h['headingId']}]")


def main():
    ap = argparse.ArgumentParser(description="Fast Google Docs manifest & modifiedTime smart cache")
    ap.add_argument("--summary", action="store_true", help="Print 1-line-per-topic instant summary from manifest")
    ap.add_argument("--seed", action="store_true", help="Seed manifest from existing scratch dumps")
    ap.add_argument("--refresh", action="store_true", help="Refresh all known tabs (uses smart modifiedTime cache unless --force)")
    ap.add_argument("--force", action="store_true", help="Force live download ignoring modifiedTime cache")
    args = ap.parse_args()

    if args.seed:
        seed_from_scratch()
    if args.refresh:
        for tid in KNOWN_TABS:
            smart_dump_tab(tid, SCRATCH / f"audit_univ_{tid}.json", force=args.force)
        print("Refreshed manifest!", flush=True)
    if args.summary or (not args.seed and not args.refresh):
        print_summary()


if __name__ == "__main__":
    main()
