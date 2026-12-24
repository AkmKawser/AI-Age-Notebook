#!/usr/bin/env python3
"""
engine/scripts/gdocs_notes/check_index_sync.py
Rule 80 / Rule 90: check the local Word copy of the Master Outline, and refresh it
from a cloud export.

Checks (offline):
  * the outline table is present (columns '#' ... 'Status');
  * every written networking note is in networking/order.json (old note code to
    new outline number);
  * every row fills 'System Design?', and exactly the Yes cells are green;
  * every number in that file has exactly one outline row, marked Written, with
    one Google Docs link for each note it holds (one in all once the entry in
    order.json says "merged": true).

The local copy can only be compared with the cloud through an export of the
Google Doc. With a `gdocs` command on PATH the export is automatic; without it,
download the doc as .docx and pass it with --export.

Exit code: 0 = no problems found, 1 = problems found or export rejected.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DOCX_PATH = ROOT / "System Design — Master Outline & Document Directory.docx"
NOTES_DIR = HERE / "networking" / "notes"
ORDER_PATH = HERE / "networking" / "order.json"
MASTER_OUTLINE_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
SYSTEM_DESIGN_GREEN = "b6d7a8"  # Rule 123: cell background of a "Yes" row


def networking_note_codes(folder: Path = NOTES_DIR) -> list[str]:
    """Codes of every written note: notes/*.note, plus notes built from note_<code>.py."""
    # merge_sources/ holds old notes that are still published until their merge is done
    codes = {p.stem for p in [*folder.glob("*.note"), *folder.parent.glob("merge_sources/*.note")]}
    for p in folder.parent.glob("note_*.py"):
        match = re.fullmatch(r"note_(\d+(?:_\d+)+)", p.stem)
        if match:
            codes.add(match.group(1).replace("_", "."))
    return sorted(codes)


def read_rows(path: Path) -> list[dict] | None:
    """Rows of the outline table, or None if the file has no such table."""
    try:
        doc = Document(path)
    except Exception:  # missing, or not a Word file (for example a sign-in page)
        return None
    for table in doc.tables:
        head = [cell.text.strip() for cell in table.rows[0].cells]
        if "#" not in head or "Status" not in head:
            continue
        rows = []
        for row in table.rows[1:]:
            cells = [cell.text.strip() for cell in row.cells]
            ids = [h.get(qn("r:id")) for h in row._tr.iter(qn("w:hyperlink"))]
            links = [doc.part.rels[i].target_ref for i in ids if i in doc.part.rels]
            sd = cells[head.index("System Design?")] if "System Design?" in head else None
            fill = None
            if sd is not None:
                shd = row.cells[head.index("System Design?")]._tc.find(f"{qn('w:tcPr')}/{qn('w:shd')}")
                fill = None if shd is None else (shd.get(qn("w:fill")) or "").lower()
            rows.append({"cells": cells, "status": cells[head.index("Status")], "links": links,
                         "sd": sd, "fill": fill})
        return rows
    return None


def load_order(path: Path = ORDER_PATH) -> list[dict]:
    """[{"new": "0.4", "title": ..., "old": ["0.0.4", "0.7"]}, ...] in reading order."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def find_problems(path: Path, note_codes: list[str], order: list[dict] | None = None) -> list[str]:
    rows = read_rows(path)
    if rows is None:
        return [f"{Path(path).name}: missing, unreadable, or has no outline table"]
    order = load_order() if order is None else order
    placed = [code for entry in order for code in entry["old"]]
    # a merged note's own file carries the new number, not one of the old codes
    placed += [entry["new"] for entry in order if entry.get("merged")]
    problems = [f"{code}: note is not in order.json" for code in note_codes if code not in placed]
    problems += [f"row {r['cells'][0]}: 'System Design?' is empty (Rule 123)" for r in rows
                 if r.get("sd") is not None and r["sd"] not in ("Yes", "Domain-specific")]
    problems += [f"row {r['cells'][0]}: 'System Design?' is Yes but the cell is not green (Rule 123)"
                 for r in rows if r.get("sd") == "Yes" and r["fill"] != SYSTEM_DESIGN_GREEN]
    problems += [f"row {r['cells'][0]}: Domain-specific but the cell is green (Rule 123)"
                 for r in rows if r.get("sd") == "Domain-specific" and r["fill"] == SYSTEM_DESIGN_GREEN]
    for entry in order:
        new = entry["new"]
        # A number is followed by a space, so '0.1' does not also match '0.10'.
        hits = [r for r in rows if "Networking" in r["cells"]
                and any(c.startswith(new + " ") for c in r["cells"])]
        if len(hits) != 1:
            problems.append(f"{new}: {len(hits)} rows in the outline, expected 1")
            continue
        links = [link for link in hits[0]["links"] if "/document/d/" in link]
        if not hits[0]["status"].startswith("Written"):
            problems.append(f"{new}: notes exist but status is {hits[0]['status']}")
        else:
            # "merged": the old notes now live in one note, so one link is right
            expected = 1 if entry.get("merged") else len(entry["old"])
            if len(links) != expected:
                problems.append(f"{new}: {len(links)} note links, expected {expected}")
    return problems


def install_export(export: Path, target: Path = DOCX_PATH) -> bool:
    """Replace the local copy with a cloud export, after checking it is the outline."""
    new = read_rows(export)
    if not new:
        print(f"[IndexChecker] Rejected {export}: not an export of the Master Outline. Local copy unchanged.")
        return False
    old = read_rows(target) or []
    old_set = {(tuple(r["cells"]), tuple(r["links"])) for r in old}
    new_set = {(tuple(r["cells"]), tuple(r["links"])) for r in new}
    if not (target.exists() and target.samefile(export)):
        shutil.copyfile(export, target)
    print(f"[IndexChecker] Local copy refreshed: {len(new_set - old_set)} rows new or changed, "
          f"{len(old_set - new_set)} old rows gone, {len(new)} rows now.")
    return True


def fetch_export(folder: Path) -> Path | None:
    """Download the outline with the `gdocs` command, if this computer has it."""
    exe = shutil.which("gdocs")
    if not exe:
        return None
    out = folder / "outline.docx"
    res = subprocess.run(
        [exe, "readonly", "export", MASTER_OUTLINE_DOC_ID, "--format", "docx", "--output", str(out)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
    )
    if res.returncode != 0:
        print(f"[IndexChecker] gdocs export failed: {(res.stderr or res.stdout).strip()}")
        return None
    return out


def sync_if_needed(refresh: bool = False, export: Path | None = None) -> bool:
    """True when the local copy passes every check. `refresh` is kept for note_engine.py."""
    with tempfile.TemporaryDirectory() as tmp:
        source = export or fetch_export(Path(tmp))
        if source and not install_export(Path(source), DOCX_PATH):
            return False
    if not source:
        print("[IndexChecker] Not compared with the cloud (no export available). "
              "Download the Master Outline as .docx and run with --export FILE.")

    codes = networking_note_codes()
    problems = find_problems(DOCX_PATH, codes)
    for line in problems:
        print(f"[IndexChecker] PROBLEM {line}")
    print(f"[IndexChecker] Local copy: {len(codes)} networking notes checked, {len(problems)} problems.")
    return not problems


def main():
    ap = argparse.ArgumentParser(description="Check the local Master Outline copy against the notes")
    ap.add_argument("--export", type=Path, help="fresh .docx export of the Master Outline to install and check")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(0 if sync_if_needed(export=args.export) else 1)


if __name__ == "__main__":
    main()
