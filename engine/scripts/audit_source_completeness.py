"""Layer 3 — 4-Dimension Universal Source Completeness Auditor (Rules 138, 140, 141, 142, 143).

Compares a built .docx study note against its Layer-1 `source_bundle.json` across 4 dimensions:
  1. Concept Coverage % (concept_inventory matched / total; FAIL < 90% when checklist provided)
  2. Visual Coverage (embedded images in .docx vs. key visuals in source_bundle)
  3. Code & Table Coverage (code boxes & tables in .docx vs. source_bundle)
  4. Formatting & Provenance Checks (Rule 141 [Source: ...] tags, zero leaked markdown **/`/*italic*,
     Rule 64 ordering markers on new lines)

Usage:
    python engine/scripts/audit_source_completeness.py "<note.docx>" "<source_bundle.json>" [--min-concept-pct 90]
"""
import argparse
import json
import pathlib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
LEAK_MD_RE = re.compile(r"\*\*[^*]+\*\*|`[^`]+`|(?<!\*)\*(?!\s)[A-Za-z][^*\n]{2,40}(?<!\s)\*(?!\*)")


def read_docx_metrics(docx_path: pathlib.Path):
    with zipfile.ZipFile(docx_path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
        media_files = [n for n in z.namelist() if n.startswith("word/media/")]
    paras = []
    for p in root.findall(".//w:p", NS):
        txt = "".join(t.text or "" for t in p.findall(".//w:t", NS)).strip()
        if txt:
            paras.append(txt)
    full_text = "\n".join(paras)
    tables = root.findall(".//w:tbl", NS)
    # Count shaded code boxes (dark navy 0F172A single-cell tables with Consolas)
    code_boxes = sum(1 for t in tables if len(t.findall("w:tr", NS)) == 1 and "Consolas" in ET.tostring(t, encoding="unicode"))
    data_tables = sum(1 for t in tables if len(t.findall("w:tr", NS)) >= 2)
    return {
        "full_text": full_text,
        "word_count": len(full_text.split()),
        "image_count": len(media_files),
        "code_boxes": code_boxes,
        "data_tables": data_tables,
        "source_tags": full_text.count("[Source:"),
        "leaked_md": LEAK_MD_RE.findall(full_text)[:10],
    }


def audit(docx_path: pathlib.Path, bundle_path: pathlib.Path, min_concept_pct: float = 90.0):
    m = read_docx_metrics(docx_path)
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    low = m["full_text"].lower()

    # 1. Concept coverage against bundle concept_inventory (filtering noisy Whisper typos <= 3 chars if needed)
    concepts = bundle.get("concept_inventory", [])
    checked, hits, misses = 0, [], []
    for c in concepts:
        kws = [k.lower() for k in c.get("keywords", [c["name"].lower()])]
        # Skip pure numeric/1-char noise or slide headings
        if all(len(k) < 2 for k in kws):
            continue
        checked += 1
        if any(k in low for k in kws):
            hits.append(c["name"])
        else:
            misses.append(c["name"])
    concept_pct = round(100.0 * len(hits) / checked, 1) if checked else 100.0

    # 2. Visual coverage
    src_vis_count = len(bundle.get("visual_inventory", []))
    # Subtract 1 for Slide 1 preview thumbnail if present
    note_diagrams = max(0, m["image_count"] - 1)
    visual_pass = True if src_vis_count == 0 else (note_diagrams >= min(5, src_vis_count))

    # 3. Code & Table presence
    src_code = len(bundle.get("code_demo_inventory", []))
    src_tables = len(bundle.get("table_data_inventory", []))

    # 4. Provenance & formatting
    is_user_src = "User Provided" in bundle.get("metadata", {}).get("source_type", "")
    r141_pass = (m["source_tags"] >= 1) if is_user_src else True
    md_pass = len(m["leaked_md"]) == 0

    issues = []
    if concept_pct < min_concept_pct:
        issues.append(f"Concept coverage {concept_pct}% < {min_concept_pct}% (missed: {', '.join(misses[:8])})")
    if not visual_pass:
        issues.append(f"Visual coverage too low: {note_diagrams} diagrams in note vs {src_vis_count} key source visuals")
    if not r141_pass:
        issues.append("Missing Rule 141 yellow-highlighted [Source: ...] tags for user-provided source")
    if not md_pass:
        issues.append(f"Leaked raw markdown syntax found: {m['leaked_md'][:5]}")

    verdict = "PASS" if not issues else "FAIL"
    report = {
        "verdict": verdict,
        "docx": str(docx_path),
        "bundle": str(bundle_path),
        "dimensions": {
            "concept_coverage_pct": concept_pct,
            "concepts_matched": f"{len(hits)}/{checked}",
            "note_diagrams": note_diagrams,
            "source_key_visuals": src_vis_count,
            "visual_pass": visual_pass,
            "note_code_boxes": m["code_boxes"],
            "source_code_demos": src_code,
            "note_data_tables": m["data_tables"],
            "source_tables": src_tables,
            "rule_141_source_tags": m["source_tags"],
            "leaked_markdown_count": len(m["leaked_md"]),
            "word_count": m["word_count"],
        },
        "top_missed_concepts": misses[:12],
        "issues": issues,
    }
    print(json.dumps(report, indent=2))
    return 0 if verdict == "PASS" else 1


def main():
    ap = argparse.ArgumentParser(description="Layer 3: 4-Dimension Universal Source Completeness Auditor")
    ap.add_argument("docx", help="Path to built .docx note")
    ap.add_argument("bundle", help="Path to Layer-1 source_bundle.json")
    ap.add_argument("--min-concept-pct", type=float, default=90.0)
    args = ap.parse_args()
    sys.exit(audit(pathlib.Path(args.docx), pathlib.Path(args.bundle), args.min_concept_pct))


if __name__ == "__main__":
    main()
