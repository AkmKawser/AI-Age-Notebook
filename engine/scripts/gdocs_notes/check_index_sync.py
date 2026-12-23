#!/usr/bin/env python3
"""
engine/scripts/gdocs_notes/check_index_sync.py
Rule 80 / Rule 90: check the local Word copy of the Master Outline, and refresh it
from a cloud export.

Checks (offline):
  * the outline table is present (columns '#' ... 'Status');
  * every written networking note has exactly one outline row, marked Written,
    with a Google Docs link.

The local copy can only be compared with the cloud through an export of the
Google Doc. With a `gdocs` command on PATH the export is automatic; without it,
download the doc as .docx and pass it with --export.

Exit code: 0 = no problems found, 1 = problems found or export rejected.
"""
import argparse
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
MASTER_OUTLINE_DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"


def networking_note_codes(folder: Path = NOTES_DIR) -> list[str]:
    """Codes of every written note: notes/*.note, plus notes built from note_<code>.py."""
    codes = {p.stem for p in folder.glob("*.note")}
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
            rows.append({"cells": cells, "status": cells[head.index("Status")], "links": links})
        return rows
    return None


def find_problems(path: Path, note_codes: list[str]) -> list[str]:
    rows = read_rows(path)
    if rows is None:
        return [f"{Path(path).name}: missing, unreadable, or has no outline table"]
    problems = []
    for code in note_codes:
        # A code is followed by a space, so '0.1' does not also match '0.1.1'.
        hits = [r for r in rows if "Networking" in r["cells"]
                and any(c.startswith(code + " ") for c in r["cells"])]
        if len(hits) != 1:
            problems.append(f"{code}: {len(hits)} rows in the outline, expected 1")
        elif hits[0]["status"] != "Written":
            problems.append(f"{code}: note exists but status is {hits[0]['status']}")
        elif not any("/document/d/" in link for link in hits[0]["links"]):
            problems.append(f"{code}: no Google Docs link")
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
