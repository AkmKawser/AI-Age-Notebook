"""Layer 1 — Universal Source Ingestion Engine (Rules 129, 141, 142, 143).

Plug-in adapters for ANY source format (Course .md with base64 images, PDF book/paper,
Web URL / RFC / GitHub repo, or plain .txt) that all normalize into ONE canonical
`UniversalSourceBundle` (`source_bundle.json` + `source_images/` + contact sheet):
  - metadata: source_name, source_type, source_url, source_tag
  - concept_inventory[]: extracted headings, key terms, definitions & core topics
  - visual_inventory[]: deduplicated key source diagrams + adaptation metadata
  - code_demo_inventory[]: extracted fenced code blocks & CLI commands
  - table_data_inventory[]: extracted markdown/HTML tables & benchmarks

Usage:
    python engine/scripts/ingest_universal_source.py "<path_or_url>" --out "<scratch_dir>" \
        --source-type "Course (User Provided)" --source-name "Hussein Nasser — Backend Engineering" \
        [--source-tag "[Source: Hussein Nasser — Backend Engineering, Sec 3 Lec 03]"]
"""
import argparse
import json
import pathlib
import re
import sys
import urllib.request
from collections import Counter

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import extract_md_visuals  # reuses proven dHash deduplication + contact sheet + PDF extractor

CODE_BLOCK_RE = re.compile(r"```([a-zA-Z0-9_+-]*)\n(.*?)```", re.S)
MD_TABLE_RE = re.compile(r"(?:^\|.+\|\s*\n)+", re.M)
HEADING_RE = re.compile(r"^(#{1,4})\s+(.+)$", re.M)
TECH_TERM_RE = re.compile(r"\b(?:[A-Z]{2,}[0-9/-]*|[A-Z][a-z]+[A-Z][A-Za-z0-9]*|HTTP/[0-9.]+|TLS\s*1\.[0-9]|IPv[46]|L[1-7])\b")


def _extract_inventories_from_text(clean_text: str):
    """Extract concept candidates, fenced code blocks, and markdown tables from normalized text."""
    # 1. Code / CLI demos
    code_demos = []
    for idx, m in enumerate(CODE_BLOCK_RE.finditer(clean_text), start=1):
        lang = (m.group(1) or "text").strip()
        body = m.group(2).strip()
        if len(body) >= 12:
            code_demos.append({"id": f"code_{idx}", "lang": lang, "snippet": body[:1200]})

    # 2. Tables
    tables = []
    for idx, m in enumerate(MD_TABLE_RE.finditer(clean_text), start=1):
        lines = [l.strip() for l in m.group(0).strip().splitlines() if l.strip()]
        if len(lines) >= 2:
            tables.append({"id": f"table_{idx}", "rows": len(lines), "preview": "\n".join(lines[:6])[:800]})

    # 3. Headings & high-signal technical concepts
    headings = [m.group(2).replace("**", "").strip() for m in HEADING_RE.finditer(clean_text)]
    non_slide_headings = [h for h in headings if not re.match(r"^Slide\s+\d+", h, re.I)]
    term_counts = Counter(TECH_TERM_RE.findall(clean_text))
    top_terms = [{"term": t, "mentions": c} for t, c in term_counts.most_common(45) if c >= 2 and len(t) >= 2]

    concepts = []
    for h in non_slide_headings[:40]:
        concepts.append({"kind": "heading", "name": h, "keywords": [h.lower()]})
    for tc in top_terms:
        concepts.append({"kind": "term", "name": tc["term"], "mentions": tc["mentions"], "keywords": [tc["term"].lower()]})

    return concepts, code_demos, tables


def ingest_course_md(src: pathlib.Path, out_dir: pathlib.Path, threshold: int = 12):
    # Extract clean text (strip base64 image lines)
    clean_lines = []
    with src.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("[image") and "data:image/" in line:
                continue
            if line.strip().startswith("!["):
                continue
            clean_lines.append(line)
    clean_text = "".join(clean_lines)
    (out_dir / "clean_text.txt").write_text(clean_text, encoding="utf-8")

    # Extract & deduplicate all embedded visuals
    vis_dir = out_dir / "source_images"
    extract_md_visuals.extract_from_md(src, vis_dir, threshold=threshold)
    vman = json.loads((vis_dir / "visual_manifest.json").read_text(encoding="utf-8"))

    concepts, code_demos, tables = _extract_inventories_from_text(clean_text)
    visuals = [
        {
            "id": f"vis_{kf['key_index']:02d}",
            "slides_range": kf["slides_range"],
            "frames_merged": kf["frames_merged"],
            "image_path": kf["key_file"],
            "adaptation_mode": "redraw_pro_c4",
            "transcript_excerpt": kf["transcript_excerpt"][:300],
        }
        for kf in vman.get("key_frames", [])
    ]
    return clean_text, concepts, visuals, code_demos, tables, vman.get("contact_sheet", "")


def ingest_pdf(src: pathlib.Path, out_dir: pathlib.Path):
    import fitz  # PyMuPDF
    doc = fitz.open(str(src))
    pages_txt = [f"## Page {i}\n{p.get_text('text')}" for i, p in enumerate(doc, start=1)]
    clean_text = "\n\n".join(pages_txt)
    (out_dir / "clean_text.txt").write_text(clean_text, encoding="utf-8")

    vis_dir = out_dir / "source_images"
    extract_md_visuals.extract_from_pdf(src, vis_dir)
    vman = json.loads((vis_dir / "visual_manifest.json").read_text(encoding="utf-8"))

    concepts, code_demos, tables = _extract_inventories_from_text(clean_text)
    visuals = [
        {
            "id": f"vis_{kf['key_index']:02d}",
            "slides_range": kf["slides_range"],
            "frames_merged": 1,
            "image_path": kf["key_file"],
            "adaptation_mode": "redraw_pro_c4",
            "transcript_excerpt": kf["transcript_excerpt"][:300],
        }
        for kf in vman.get("key_frames", [])
    ]
    return clean_text, concepts, visuals, code_demos, tables, ""


def ingest_web_url(url: str, out_dir: pathlib.Path):
    req = urllib.request.Request(url, headers={"User-Agent": "Multi-Agent-Notebook/1.0"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
    # Strip scripts/styles and tags lightly for clean extraction
    no_script = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S | re.I)
    img_urls = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', no_script, re.I)
    clean_text = re.sub(r"<[^>]+>", "\n", no_script)
    clean_text = re.sub(r"\n{3,}", "\n\n", clean_text).strip()
    (out_dir / "clean_text.txt").write_text(clean_text, encoding="utf-8")
    concepts, code_demos, tables = _extract_inventories_from_text(clean_text)
    visuals = [
        {"id": f"web_img_{i:02d}", "slides_range": url, "image_path": u, "adaptation_mode": "inspect_and_redraw"}
        for i, u in enumerate(dict.fromkeys(img_urls), start=1)
        if not u.startswith("data:") and not any(k in u.lower() for k in ("icon", "logo", "avatar", "pixel"))
    ][:25]
    return clean_text, concepts, visuals, code_demos, tables, ""


def ingest_plain_text(src: pathlib.Path, out_dir: pathlib.Path):
    clean_text = src.read_text(encoding="utf-8", errors="ignore")
    (out_dir / "clean_text.txt").write_text(clean_text, encoding="utf-8")
    concepts, code_demos, tables = _extract_inventories_from_text(clean_text)
    return clean_text, concepts, [], code_demos, tables, ""


def main():
    ap = argparse.ArgumentParser(description="Layer 1: Universal Source Ingestion Engine")
    ap.add_argument("source", help="Local path (.md, .pdf, .txt) or Web URL (http/https)")
    ap.add_argument("--out", required=True, help="Output scratch directory for UniversalSourceBundle")
    ap.add_argument("--source-type", default="Course (User Provided)",
                    choices=["Course (User Provided)", "PDF (User Provided)", "URL (User Provided)", "Agent Research (External)"])
    ap.add_argument("--source-name", default="")
    ap.add_argument("--source-url", default="")
    ap.add_argument("--source-tag", default="")
    ap.add_argument("--threshold", type=int, default=12)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    is_url = args.source.lower().startswith(("http://", "https://"))
    if is_url:
        adapter = "WebUrlAdapter"
        clean_text, concepts, visuals, code_demos, tables, contact = ingest_web_url(args.source, out_dir)
        sname = args.source_name or args.source
    else:
        src = pathlib.Path(args.source)
        ext = src.suffix.lower()
        sname = args.source_name or src.stem
        if ext == ".md":
            adapter = "CourseMdAdapter"
            clean_text, concepts, visuals, code_demos, tables, contact = ingest_course_md(src, out_dir, threshold=args.threshold)
        elif ext == ".pdf":
            adapter = "PdfBookAdapter"
            clean_text, concepts, visuals, code_demos, tables, contact = ingest_pdf(src, out_dir)
        else:
            adapter = "PlainTextAdapter"
            clean_text, concepts, visuals, code_demos, tables, contact = ingest_plain_text(src, out_dir)

    bundle = {
        "schema_version": "1.0",
        "adapter": adapter,
        "metadata": {
            "source_input": args.source,
            "source_name": sname,
            "source_type": args.source_type,
            "source_url": args.source_url or (args.source if is_url else ""),
            "source_tag": args.source_tag or f"[Source: {sname}]",
            "word_count": len(clean_text.split()),
            "contact_sheet": contact,
        },
        "counts": {
            "concepts": len(concepts),
            "visuals": len(visuals),
            "code_demos": len(code_demos),
            "tables": len(tables),
        },
        "concept_inventory": concepts,
        "visual_inventory": visuals,
        "code_demo_inventory": code_demos,
        "table_data_inventory": tables,
    }
    bpath = out_dir / "source_bundle.json"
    bpath.write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"UNIVERSAL BUNDLE READY ({adapter}): {bpath}")
    print(f"  Words: {bundle['metadata']['word_count']:,} | Concepts: {len(concepts)} | Visuals: {len(visuals)} | Code: {len(code_demos)} | Tables: {len(tables)}")


if __name__ == "__main__":
    main()
