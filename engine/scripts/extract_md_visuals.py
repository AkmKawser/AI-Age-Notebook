"""Universal Source Visual Extractor & Key-Frame Deduplicator (Rules 129, 142, 143).

Extracts embedded base64 images ([image-N]: data:image/...) from course Markdown (.md)
exports (or embedded figures from PDF books via PyMuPDF when installed), pairs every
image with its exact Slide/Page heading and surrounding transcript text, and uses
perceptual difference hashing (dHash via Pillow) to collapse 90+ incremental video
frames into ~8-15 distinct completed key diagrams + a visual contact sheet.

Usage:
    python engine/scripts/extract_md_visuals.py "<source.md|source.pdf>" --out "<scratch_dir>" [--threshold 10]
"""
import argparse
import base64
import json
import pathlib
import re
from PIL import Image, ImageDraw, ImageFont

IMG_DEF_RE = re.compile(r"^\[([^\]]+)\]:\s*data:image/([a-zA-Z0-9+.-]+);base64,(.+)$")
IMG_REF_RE = re.compile(r"!\[([^\]]*)\]\[([^\]]+)\]")
SLIDE_RE = re.compile(r"^##\s+(.+)$")


def dhash(img: Image.Image, hash_size: int = 8) -> int:
    """Compute a 64-bit perceptual difference hash (dHash) for fast slide deduplication."""
    g = img.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    px = list(g.getdata())
    bits = 0
    for row in range(hash_size):
        row_start = row * (hash_size + 1)
        for col in range(hash_size):
            bits = (bits << 1) | (1 if px[row_start + col] > px[row_start + col + 1] else 0)
    return bits


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def extract_from_md(md_path: pathlib.Path, out_dir: pathlib.Path, threshold: int = 10):
    raw_dir = out_dir / "raw_images"
    key_dir = out_dir / "key_images"
    raw_dir.mkdir(parents=True, exist_ok=True)
    key_dir.mkdir(parents=True, exist_ok=True)

    # Pass 1: parse slide sections, image refs, transcript text, and base64 defs
    slides = []  # [{"heading": ..., "img_id": ..., "alt": ..., "text": ...}]
    img_defs = {}  # img_id -> (ext, b64)

    cur_heading = "Intro"
    cur_text = []
    cur_img = None

    with md_path.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            m_def = IMG_DEF_RE.match(s)
            if m_def:
                img_defs[m_def.group(1)] = (m_def.group(2).lower().replace("jpeg", "jpg"), m_def.group(3))
                continue
            m_slide = SLIDE_RE.match(s)
            if m_slide:
                if cur_img is not None:
                    slides.append({
                        "heading": cur_heading,
                        "img_id": cur_img[0],
                        "alt": cur_img[1],
                        "transcript": " ".join(cur_text).strip(),
                    })
                cur_heading = m_slide.group(1).strip()
                cur_text = []
                cur_img = None
                continue
            m_ref = IMG_REF_RE.search(s)
            if m_ref:
                cur_img = (m_ref.group(2), m_ref.group(1))
                continue
            if s and not s.startswith("_Nothing was said"):
                cur_text.append(s)

    if cur_img is not None:
        slides.append({
            "heading": cur_heading,
            "img_id": cur_img[0],
            "alt": cur_img[1],
            "transcript": " ".join(cur_text).strip(),
        })

    # Pass 2: decode raw images & compute dHash
    decoded = []
    for idx, sl in enumerate(slides, start=1):
        iid = sl["img_id"]
        if iid not in img_defs:
            continue
        ext, b64 = img_defs[iid]
        img_bytes = base64.b64decode(b64)
        fname = f"{idx:03d}_{iid}.{ext}"
        fpath = raw_dir / fname
        fpath.write_bytes(img_bytes)
        with Image.open(fpath) as im:
            w, h = im.size
            hval = dhash(im)
        decoded.append({
            "seq": idx,
            "heading": sl["heading"],
            "img_id": iid,
            "raw_file": str(fpath),
            "size": [w, h],
            "dhash": hval,
            "transcript": sl["transcript"][:600],
        })

    # Pass 3: cluster consecutive near-duplicate frames (keep the LAST/most-complete frame of each cluster!)
    clusters = []
    for item in decoded:
        if not clusters:
            clusters.append([item])
            continue
        prev = clusters[-1][-1]
        if hamming(item["dhash"], prev["dhash"]) <= threshold:
            clusters[-1].append(item)
        else:
            clusters.append([item])

    # Global dedup across non-adjacent clusters (e.g., returning to same title slide)
    key_frames = []
    seen_hashes = []
    for cid, cl in enumerate(clusters, start=1):
        rep = cl[-1]  # last frame in incremental build usually has the full diagram!
        if any(hamming(rep["dhash"], sh) <= max(4, threshold - 3) for sh in seen_hashes):
            continue
        seen_hashes.append(rep["dhash"])
        combined_txt = " ".join(x["transcript"] for x in cl if x["transcript"]).strip()
        src_p = pathlib.Path(rep["raw_file"])
        dst_p = key_dir / f"key_{len(key_frames)+1:02d}_{src_p.name}"
        dst_p.write_bytes(src_p.read_bytes())
        key_frames.append({
            "key_index": len(key_frames) + 1,
            "slides_range": f"{cl[0]['heading']} -> {cl[-1]['heading']}" if len(cl) > 1 else cl[0]["heading"],
            "frames_merged": len(cl),
            "key_file": str(dst_p),
            "size": rep["size"],
            "transcript_excerpt": combined_txt[:800],
        })

    # Build a crisp 3-column contact sheet PNG so an agent can visually inspect ALL key diagrams in 1 read_file!
    contact_path = out_dir / "key_visuals_contact_sheet.png"
    if key_frames:
        cols = 3
        thumb_w, thumb_h = 520, 310
        pad, label_h = 16, 36
        rows = (len(key_frames) + cols - 1) // cols
        cw = cols * (thumb_w + pad) + pad
        ch = rows * (thumb_h + label_h + pad) + pad
        sheet = Image.new("RGB", (cw, ch), (248, 250, 252))
        draw = ImageDraw.Draw(sheet)
        for i, kf in enumerate(key_frames):
            r, c = divmod(i, cols)
            x0 = pad + c * (thumb_w + pad)
            y0 = pad + r * (thumb_h + label_h + pad)
            draw.rectangle([x0 - 2, y0 - 2, x0 + thumb_w + 2, y0 + thumb_h + label_h + 2], outline=(148, 163, 184), width=2)
            draw.rectangle([x0, y0, x0 + thumb_w, y0 + label_h], fill=(15, 23, 42))
            lbl = f"#{kf['key_index']:02d} | {kf['slides_range'][:58]} ({kf['frames_merged']}f)"
            draw.text((x0 + 8, y0 + 10), lbl, fill=(253, 224, 71))
            with Image.open(kf["key_file"]) as im:
                im_rgb = im.convert("RGB")
                im_rgb.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
                sheet.paste(im_rgb, (x0 + (thumb_w - im_rgb.width) // 2, y0 + label_h + (thumb_h - im_rgb.height) // 2))
        sheet.save(contact_path)

    manifest = {
        "source": str(md_path),
        "total_slide_images": len(decoded),
        "key_diagrams_count": len(key_frames),
        "threshold": threshold,
        "contact_sheet": str(contact_path),
        "key_frames": key_frames,
    }
    (out_dir / "visual_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Extracted {len(decoded)} raw images -> {len(key_frames)} distinct key diagrams!")
    print(f"Contact sheet: {contact_path}")
    print(f"Manifest:      {out_dir / 'visual_manifest.json'}")
    for kf in key_frames:
        print(f"  #{kf['key_index']:02d} ({kf['frames_merged']:2d}f): {kf['slides_range']}")


def extract_from_pdf(pdf_path: pathlib.Path, out_dir: pathlib.Path):
    import fitz  # PyMuPDF
    key_dir = out_dir / "key_images"
    key_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    key_frames = []
    seen = set()
    for pno, page in enumerate(doc, start=1):
        ptxt = page.get_text("text").strip()[:600]
        for img_idx, info in enumerate(page.get_images(full=True), start=1):
            xref = info[0]
            if xref in seen:
                continue
            seen.add(xref)
            base = doc.extract_image(xref)
            if base["width"] < 150 or base["height"] < 100:
                continue
            ext = base["ext"]
            fp = key_dir / f"p{pno:03d}_img{img_idx:02d}.{ext}"
            fp.write_bytes(base["image"])
            key_frames.append({
                "key_index": len(key_frames) + 1,
                "slides_range": f"Page {pno}",
                "frames_merged": 1,
                "key_file": str(fp),
                "size": [base["width"], base["height"]],
                "transcript_excerpt": ptxt,
            })
    manifest = {"source": str(pdf_path), "key_diagrams_count": len(key_frames), "key_frames": key_frames}
    (out_dir / "visual_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Extracted {len(key_frames)} figures from PDF -> {out_dir / 'visual_manifest.json'}")


def main():
    ap = argparse.ArgumentParser(description="Universal Source Visual Extractor & Key-Frame Deduplicator")
    ap.add_argument("source", help="Path to course .md or book .pdf")
    ap.add_argument("--out", required=True, help="Output scratch directory")
    ap.add_argument("--threshold", type=int, default=10, help="dHash Hamming threshold for merging consecutive frames (default 10)")
    args = ap.parse_args()
    src = pathlib.Path(args.source)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".pdf":
        extract_from_pdf(src, out)
    else:
        extract_from_md(src, out, threshold=args.threshold)


if __name__ == "__main__":
    main()
