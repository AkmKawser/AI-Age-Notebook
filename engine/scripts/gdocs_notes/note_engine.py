import asyncio
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = Path(
    r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
)

# Exact Claude Section 3.1 RGB tokens
NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
H2_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
H2_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 6, "unit": "PT"},
    "width": {"magnitude": 4.5, "unit": "PT"},
}
CALLOUT_BG_RGB = {"red": 1.0, "green": 0.96862745, "blue": 0.8509804}
CALLOUT_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.70980394, "green": 0.32941177, "blue": 0.039215688}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 4, "unit": "PT"},
}
CODE_BG_RGB = {"red": 0.9490196, "green": 0.9607843, "blue": 0.96862745}
CODE_BORDER = {
    "color": {"color": {"rgbColor": {"red": 0.05882353, "green": 0.45882353, "blue": 0.43137255}}},
    "dashStyle": "SOLID",
    "padding": {"magnitude": 8, "unit": "PT"},
    "width": {"magnitude": 3, "unit": "PT"},
}


class BatchNoteBuilder:
    """Builds a single gdocs mutate batch array obeying Rules 25, 26, 29, 30, 31, 37, 44, 48, 54, 56."""

    def __init__(self):
        self.ops = []

    def add_h1(self, text: str):
        self.ops.append({
            "op": "heading",
            "text": text,
            "level": "1",
            "font_size": 22,
            "bold": True,
            "text_color": "#FFFFFF",
            "space_above": 30,
            "space_below": 14,
        })

    def add_h2(self, text: str):
        self.ops.append({
            "op": "heading",
            "text": text,
            "level": "2",
            "text_color": "#475469",
            "space_above": 22,
            "space_below": 10,
        })

    def add_h3(self, text: str):
        self.ops.append({
            "op": "heading",
            "text": text,
            "level": "3",
            "space_above": 12,
            "space_below": 6,
        })

    def add_body(self, segments, sb=8, sa=0, bg=None, bullet=False):
        runs = []
        for text, is_bold in segments:
            runs.append({
                "text": text,
                "bold": bool(is_bold),
                "italic": False,
                "text_color": "#302E82" if is_bold else "#202124",
            })
        op = {
            "op": "rich-text",
            "runs": runs,
            "space_above": sa,
            "space_below": sb,
        }
        if bg:
            op["paragraph_bg_color"] = bg
        if bullet:
            op["bullet_preset"] = "BULLET_DISC_CIRCLE_SQUARE"
        self.ops.append(op)

    def add_bullets(self, items):
        for i, segs in enumerate(items):
            sb = 8 if i == len(items) - 1 else 3
            self.add_body(segs, sb=sb, sa=0, bullet=True)

    def add_callout(self, label: str, body):
        if isinstance(body, str):
            segs = [(label, True), (" " + body, False)]
        else:
            segs = [(label, True)] + list(body)
        self.add_body(segs, sb=10, sa=4, bg="#FFF7D9")

    def add_code(self, code_lines):
        self.ops.append({
            "op": "append",
            "text": "\v".join(code_lines),
            "font_family": "Consolas",
            "font_size": 9,
            "text_color": "#1F2937",
            "paragraph_bg_color": "#F2F5F7",
            "space_above": 4,
            "space_below": 10,
        })

    def add_diagram(self, num: int, caption: str):
        self.ops.append({
            "op": "append",
            "text": f"[[IMG_{num:02d}]]",
            "alignment": "CENTER",
            "space_above": 6,
            "space_below": 2,
        })
        self.ops.append({
            "op": "append",
            "text": f"Diagram {num}: {caption}",
            "italic": True,
            "font_size": 10,
            "text_color": "#596678",
            "alignment": "CENTER",
            "space_above": 0,
            "space_below": 14,
        })

    def add_table(self, data, col_widths):
        assert abs(sum(col_widths) - 698.0) < 1.0, f"Rule 56 width violation: sum={sum(col_widths)}"
        nrows = len(data)
        ncols = len(data[0])
        cell_colors, cell_text_colors, cell_bold = [], [], []
        for r in range(nrows):
            if r == 0:
                cell_colors.append([""] * ncols)
                cell_text_colors.append([""] * ncols)
                cell_bold.append([True] * ncols)
            else:
                bg = "#FFFFFF" if r % 2 == 1 else "#F2F5FA"
                cell_colors.append([bg] * ncols)
                cell_text_colors.append(["#302E82"] + ["#202124"] * (ncols - 1))
                cell_bold.append([True] + [False] * (ncols - 1))
        self.ops.append({
            "op": "insert-table",
            "table_data": data,
            "table_header_bold": True,
            "table_header_bg_color": "#475469",
            "table_header_text_color": "#FFFFFF",
            "table_font_size": 10,
            "table_cell_colors": cell_colors,
            "table_cell_text_colors": cell_text_colors,
            "table_cell_bold": cell_bold,
            "table_col_widths": col_widths,
            "table_border_color": "#D0D7DE",
            "table_border_width": 0.5,
        })
        # Rule 44: blank line immediately after every table
        self.ops.append({"op": "append", "text": "", "space_above": 0, "space_below": 0})


def load_json(path: Path):
    raw = Path(path).read_bytes()
    enc = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return json.loads(raw.decode(enc))


def run_gdocs(args_str: str, retries: int = 5) -> str:
    cmd = f"gdocs {args_str}"
    for attempt in range(1, retries + 1):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8")
        if res.returncode == 0:
            return res.stdout
        err = (res.stderr or "") + "\n" + (res.stdout or "")
        if any(k in err for k in ("RATE_LIMIT_EXCEEDED", "rateLimitExceeded", "429", "503", "UNAVAILABLE", "backendError")) and attempt < retries:
            wait = 65 if ("RATE_LIMIT" in err or "rateLimit" in err or "429" in err) else 20 * attempt
            print(f"Transient API error (attempt {attempt}/{retries}). Sleeping {wait}s...", flush=True)
            time.sleep(wait)
            continue
        print("FAILED CMD:", cmd, file=sys.stderr, flush=True)
        print("STDOUT:", res.stdout, file=sys.stderr, flush=True)
        print("STDERR:", res.stderr, file=sys.stderr, flush=True)
        sys.exit(1)
    sys.exit(1)


def dump_live(out_path: Path, retries: int = 4):
    for attempt in range(1, retries + 1):
        res = subprocess.run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID}", shell=True, capture_output=True)
        if res.returncode == 0 and len(res.stdout) > 1000:
            out_path.write_bytes(res.stdout)
            try:
                import gdocs_manifest
                gdocs_manifest.update_manifest_from_json(TAB_ID, out_path)
            except Exception:
                pass
            return
        print(f"dump-body retry {attempt}/{retries}...", flush=True)
        time.sleep(15 * attempt)
    print("FAILED DUMP after retries", file=sys.stderr)
    sys.exit(1)


async def render_svg_specs(specs, out_dir: Path, wrap_fn):
    out_dir.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1120, "height": 740}, device_scale_factor=1)
        for fname, title, body in specs:
            svg = wrap_fn(title, body)
            html = f"<!DOCTYPE html><html><body style='margin:0;padding:0;background:#fff;'>{svg}</body></html>"
            await page.set_content(html)
            raw_png = out_dir / f"_raw_{fname}"
            final_png = out_dir / fname
            await page.screenshot(path=str(raw_png), full_page=False)
            trim(raw_png)
            with Image.open(raw_png) as im:
                im.convert("RGB").save(final_png, format="PNG", dpi=(200, 200), optimize=True)
            raw_png.unlink(missing_ok=True)
        await browser.close()
    print(f"Rendered {len(specs)} PNG diagrams (1120x740 @ 200 DPI -> ~403x266pt) in {out_dir}", flush=True)


def make_raw_para_style(start: int, end: int, shading_rgb=None, border_left=None):
    ps = {}
    fields = []
    if shading_rgb:
        ps["shading"] = {"backgroundColor": {"color": {"rgbColor": shading_rgb}}}
        fields.append("shading")
    if border_left:
        ps["borderLeft"] = border_left
        fields.append("borderLeft")
    return {
        "op": "raw",
        "raw_request": {
            "updateParagraphStyle": {
                "range": {"startIndex": start, "endIndex": end, "tabId": TAB_ID},
                "paragraphStyle": ps,
                "fields": ",".join(fields),
            }
        },
    }


def para_text(el) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def parse_topic_tuple(code_str: str):
    m = re.match(r"^(\d+)\.(\d+)\b", code_str.strip())
    return (int(m.group(1)), int(m.group(2))) if m else None


def find_serial_insert_index(body: list, topic_code: str) -> int:
    """Rule 72: insert immediately before the first existing H1 with a greater catalog number, or at tail."""
    target = parse_topic_tuple(topic_code)
    if target is not None:
        for el in body:
            if "paragraph" in el:
                st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
                if st == "HEADING_1":
                    existing = parse_topic_tuple(para_text(el))
                    if existing is not None and existing > target:
                        return el["startIndex"]
    return body[-1]["endIndex"] - 1


def rule68_70_content_gate(ops: list, topic_code: str):
    """Automated pre-flight Rule 68 & Rule 70 depth/jargon gate before touching Google Docs."""
    rules_path = Path(__file__).resolve().parents[2] / "rules" / "universal_rules.md"
    if not rules_path.exists():
        print(f"[{topic_code}] BLOCKED: {rules_path} missing!", file=sys.stderr)
        sys.exit(1)

    steps = {}
    cur_step = None
    for op in ops:
        if op.get("op") == "heading" and str(op.get("level")) == "2":
            m = re.match(r"^(\d+)\.\s+", op.get("text", "").strip())
            if m:
                cur_step = int(m.group(1))
                steps[cur_step] = {"paras": 0, "words": 0, "text": []}
        elif cur_step is not None:
            if op.get("op") == "rich-text":
                txt = "".join(r.get("text", "") for r in op.get("runs", [])).strip()
                if txt and not txt.startswith("Diagram "):
                    steps[cur_step]["paras"] += 1
                    steps[cur_step]["words"] += len(txt.split())
                    steps[cur_step]["text"].append(txt)
            elif op.get("op") == "insert-table":
                for row in op.get("table_data", []):
                    for cell in row:
                        steps[cur_step]["words"] += len(str(cell).split())

    errors = []
    narrative_steps = {1, 2, 7, 8, 11, 12, 14, 15}
    for s in range(1, 21):
        info = steps.get(s)
        if not info:
            errors.append(f"Step {s} missing")
            continue
        if s == 1 and (info["paras"] < 5 or info["words"] < 350):
            errors.append(f"Step 1 too short ({info['paras']} paras, {info['words']} words; min 5 paras / 350 words)")
        elif s in narrative_steps and (info["paras"] < 4 or info["words"] < 180):
            errors.append(f"Step {s} too short ({info['paras']} paras, {info['words']} words; min 4 paras / 180 words)")
        elif s not in narrative_steps and (info["paras"] < 2 or info["words"] < 65):
            errors.append(f"Step {s} too short ({info['paras']} paras, {info['words']} words; min 2 paras / 65 words)")
        joined = " ".join(info["text"])
        if re.search(r"\b(back[\s-]end|front[\s-]end|full[\s-]stack)\b", joined, re.I):
            errors.append(f"Step {s} violates Rule 48 hyphenation")

    if errors:
        print(f"[{topic_code}] RULE 68/70 CONTENT GATE FAILED:\n  - " + "\n  - ".join(errors), file=sys.stderr)
        sys.exit(1)
    print(f"[{topic_code}] Rule 68/70 Content Gate PASSED across all 20 steps.", flush=True)


def run_topic_pipeline(
    slug: str,
    heading_title: str,
    topic_code: str,
    catalog_table_idx: int,
    catalog_row_idx: int,
    build_note_fn,
    diagram_specs,
    svg_wrap_fn,
    expected_tables: int,
):
    sys.stdout.reconfigure(encoding="utf-8")
    img_dir = SCRATCH / f"sec_{slug}_imgs"

    print(f"\n================ STARTING {heading_title} ================", flush=True)
    # 1. Render 21 PNG diagrams
    asyncio.run(render_svg_specs(diagram_specs, img_dir, svg_wrap_fn))

    # 2. Live pre-read (Rule 22)
    pre_json = SCRATCH / f"live_pre_{slug}.json"
    print(f"[{topic_code}] Fetching live document before write (Rule 22)...", flush=True)
    dump_live(pre_json)
    d_pre = load_json(pre_json)
    body_pre = d_pre.get("body", d_pre).get("content", [])

    # Check idempotency: if heading_title already exists, abort so we don't duplicate
    for el in body_pre:
        if "paragraph" in el and para_text(el).strip() == heading_title:
            print(f"[{topic_code}] Heading '{heading_title}' already exists in live doc! Aborting duplicate insert.", file=sys.stderr)
            sys.exit(1)

    start_index = find_serial_insert_index(body_pre, topic_code)
    print(f"[{topic_code}] Serial insertion index (Rule 72): {start_index}", flush=True)

    # 3. Batch 1: Build & execute text + rich styling + tables
    builder = build_note_fn()
    rule68_70_content_gate(builder.ops, topic_code)
    ops_path = SCRATCH / f"note_{slug}_pass1_ops.json"
    ops_path.write_text(json.dumps(builder.ops, indent=2), encoding="utf-8")
    print(f"[{topic_code}] Batch 1: executing {len(builder.ops)} ops at {start_index}...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{ops_path}" --index {start_index} --tab {TAB_ID}'), flush=True)

    # 4. Pass 1 Live dump -> collect H1/H2/callout/code ranges + headingId + Catalog row
    pass1_json = SCRATCH / f"live_{slug}_pass1.json"
    dump_live(pass1_json)
    d1 = load_json(pass1_json)
    body1 = d1.get("body", d1).get("content", [])

    sec_idx, h1_hid = None, None
    next_h1_idx = len(body1)
    for i, el in enumerate(body1):
        if "paragraph" in el:
            st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            t = para_text(el).strip()
            if sec_idx is None and t == heading_title:
                sec_idx = i
                h1_hid = el["paragraph"].get("paragraphStyle", {}).get("headingId")
            elif sec_idx is not None and i > sec_idx and st == "HEADING_1" and parse_topic_tuple(t) is not None:
                next_h1_idx = i
                break
    assert sec_idx is not None and h1_hid, f"Could not find live H1 or headingId for {heading_title}"

    b2_ops = []
    for idx_b, el in enumerate(body1[sec_idx:next_h1_idx], sec_idx):
        if "paragraph" not in el:
            continue
        p = el["paragraph"]
        st = p.get("paragraphStyle", {}).get("namedStyleType", "")
        s, e = el["startIndex"], el["endIndex"]
        txt = para_text(el).strip()
        is_code = any(
            r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily") == "Consolas"
            for r in p["elements"]
        )
        if idx_b == sec_idx:
            b2_ops.append(make_raw_para_style(s, e, shading_rgb=NAVY_RGB))
        elif st == "HEADING_2":
            b2_ops.append(make_raw_para_style(s, e, shading_rgb=H2_BG_RGB, border_left=H2_BORDER))
        else:
            # Rule 72 safety: reset any inherited HEADING_1 + NAVY_RGB shading from inserting before a later H1
            if st == "HEADING_1":
                b2_ops.append({
                    "op": "raw",
                    "raw_request": {
                        "updateParagraphStyle": {
                            "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                            "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"},
                            "fields": "namedStyleType,shading,borderLeft",
                        }
                    },
                })
            if txt.startswith(("Key idea:", "Caution:", "Where the analogy breaks:")):
                b2_ops.append(make_raw_para_style(s, e, shading_rgb=CALLOUT_BG_RGB, border_left=CALLOUT_BORDER))
            elif is_code:
                b2_ops.append(make_raw_para_style(s, e, shading_rgb=CODE_BG_RGB, border_left=CODE_BORDER))
            elif p.get("paragraphStyle", {}).get("shading"):
                b2_ops.append({
                    "op": "raw",
                    "raw_request": {
                        "updateParagraphStyle": {
                            "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                            "paragraphStyle": {},
                            "fields": "shading,borderLeft",
                        }
                    },
                })

    # Catalog update: Topic cell -> H1 URL, Status cell -> bold green Written
    tables1 = [el for el in body1 if "table" in el]
    row_cells = tables1[catalog_table_idx]["table"]["tableRows"][catalog_row_idx]["tableCells"]
    top_p = row_cells[1]["content"][0]
    stat_p = row_cells[2]["content"][0]
    top_s, top_e = top_p["startIndex"], top_p["endIndex"] - 1
    stat_s, stat_e = stat_p["startIndex"], stat_p["endIndex"] - 1
    stat_txt = para_text(stat_p).strip()
    if stat_txt != "Written":
        b2_ops.append({"op": "delete-range", "start": stat_s, "end": stat_e})
        b2_ops.append({"op": "insert", "start": stat_s, "text": "Written"})
        b2_ops.append({"op": "style", "start": stat_s, "end": stat_s + len("Written"), "bold": True, "font_size": 10, "text_color": "#0F756E"})

    b2_file = SCRATCH / f"note_{slug}_pass2_ops.json"
    b2_file.write_text(json.dumps(b2_ops, indent=2), encoding="utf-8")
    print(f"[{topic_code}] Batch 2a: applying {len(b2_ops)} border/shading/catalog status ops...", flush=True)
    print(run_gdocs(f'mutate batch {DOC_ID} -f "{b2_file}" --tab {TAB_ID}'), flush=True)

    # Set Topic H1 hyperlink explicitly via format-text --url (guaranteed URL #heading= link)
    url = f"https://docs.google.com/document/d/{DOC_ID}/edit?tab={TAB_ID}#heading={h1_hid}"
    print(run_gdocs(f'mutate format-text {DOC_ID} --start {top_s} --end {top_e} --url "{url}" --tab {TAB_ID}'), flush=True)
    time.sleep(3.0)

    # 5. Live pre-image dump (Rule 52) & insert 21 images highest -> lowest
    pre_img_json = SCRATCH / f"live_{slug}_pre_images.json"
    dump_live(pre_img_json)
    d_img = load_json(pre_img_json)
    body_img = d_img.get("body", d_img).get("content", [])

    img_tasks = []
    for el in body_img:
        if "paragraph" in el:
            t = para_text(el)
            if re.fullmatch(r"\[\[IMG_\d+\]\]", t):
                img_tasks.append((el["startIndex"], el["endIndex"], t))
    assert len(img_tasks) == len(diagram_specs), f"Expected {len(diagram_specs)} placeholders, found {len(img_tasks)}"

    fname_by_num = {f"[[IMG_{i+1:02d}]]": spec[0] for i, spec in enumerate(diagram_specs)}
    img_tasks.sort(key=lambda x: x[0], reverse=True)
    for idx, (s, e, tag) in enumerate(img_tasks, 1):
        run_gdocs(f"mutate delete {DOC_ID} {s} {e - 1} --confirm --tab {TAB_ID}")
        png = img_dir / fname_by_num[tag]
        run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png}" --index {s} --tab {TAB_ID}')
        print(f"[{topic_code}] Image [{idx}/{len(img_tasks)}] {tag} -> {fname_by_num[tag]} at {s}", flush=True)
        time.sleep(2.5)

    # 6. Final verification read (Rule 51) + Unified Universal Audit (Rule 75)
    final_json = SCRATCH / f"verify_{slug}_final.json"
    dump_live(final_json)
    ok = verify_note(final_json, heading_title, topic_code, catalog_table_idx, catalog_row_idx, expected_tables, len(diagram_specs))
    import audit_universal
    audit_universal.audit_after_edit(TAB_ID, auto_fix=True)
    try:
        import check_index_sync
        check_index_sync.sync_if_needed(refresh=False)
    except Exception:
        pass
    return ok


def verify_note(json_path: Path, heading_title: str, topic_code: str, cat_tbl_idx: int, cat_row_idx: int, exp_tables: int, exp_imgs: int):
    d = load_json(json_path)
    body = d.get("body", d).get("content", [])
    start_idx = None
    next_h1_idx = len(body)
    h1_shaded = False
    all_h1_codes = []
    for i, el in enumerate(body):
        if "paragraph" in el:
            st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
            t = para_text(el).strip()
            if st == "HEADING_1":
                ct = parse_topic_tuple(t)
                if ct is not None:
                    all_h1_codes.append(ct)
            if start_idx is None and t == heading_title:
                start_idx = i
                h1_shaded = bool(el["paragraph"].get("paragraphStyle", {}).get("shading"))
            elif start_idx is not None and i > start_idx and st == "HEADING_1" and parse_topic_tuple(t) is not None:
                next_h1_idx = i
                break
    assert start_idx is not None, f"{heading_title} missing in final dump!"
    sec = body[start_idx:next_h1_idx]
    serial_ok = (all_h1_codes == sorted(all_h1_codes))

    steps = []
    h2_styled = 0
    for el in sec:
        if "paragraph" in el:
            ps = el["paragraph"].get("paragraphStyle", {})
            t = para_text(el).strip()
            m = re.match(r"^(\d+)\.\s+", t)
            if m and ps.get("namedStyleType") == "HEADING_2":
                steps.append(int(m.group(1)))
                if ps.get("shading") and ps.get("borderLeft"):
                    h2_styled += 1

    leftover = [para_text(el) for el in body if "paragraph" in el and re.search(r"\[\[(IMG|TBL)_\d+\]\]", para_text(el))]
    imgs = [el["paragraph"].get("paragraphStyle", {}).get("alignment", "START") for el in sec if "paragraph" in el and any("inlineObjectElement" in e for e in el["paragraph"].get("elements", []))]

    tbl_indices = [i for i, el in enumerate(sec) if "table" in el]
    missing_blank, narrow, first_bugs = [], [], []
    for pos, ti in enumerate(tbl_indices, 1):
        if ti + 1 >= len(sec) or "paragraph" not in sec[ti + 1] or para_text(sec[ti + 1]).strip() != "":
            missing_blank.append(pos)
        cols = sec[ti]["table"].get("tableStyle", {}).get("tableColumnProperties", [])
        tw = sum(c.get("width", {}).get("magnitude", 0) or 0 for c in cols)
        if tw < 695.0:
            narrow.append((pos, tw))
        for r_idx, row in enumerate(sec[ti]["table"].get("tableRows", [])):
            for c_idx, cell in enumerate(row.get("tableCells", [])):
                for cel in cell.get("content", []):
                    if "paragraph" in cel:
                        runs = [r for r in cel["paragraph"].get("elements", []) if r.get("textRun", {}).get("content", "").strip()]
                        if len(runs) > 1 and len(runs[0]["textRun"]["content"]) == 1:
                            first_bugs.append((pos, r_idx, c_idx))

    rule48 = [para_text(el)[:80] for el in sec if "paragraph" in el and re.search(r"\b(back[\s-]end|front[\s-]end|full[\s-]stack)\b", para_text(el), re.I)]
    all_tables = [el for el in body if "table" in el]
    cat_row = all_tables[cat_tbl_idx]["table"]["tableRows"][cat_row_idx]["tableCells"]
    c_num = para_text(cat_row[0]["content"][0]).strip()
    c_status = para_text(cat_row[2]["content"][0]).strip()
    c_links = [r.get("textRun", {}).get("textStyle", {}).get("link") for r in cat_row[1]["content"][0]["paragraph"]["elements"] if r.get("textRun", {}).get("textStyle", {}).get("link")]
    has_hlink = any("#heading=" in (lnk.get("url") or "") for lnk in c_links)

    ok = (
        h1_shaded
        and steps == list(range(1, 22))
        and h2_styled == 21
        and len(leftover) == 0
        and len(imgs) == exp_imgs
        and all(a == "CENTER" for a in imgs)
        and len(tbl_indices) == exp_tables
        and len(missing_blank) == 0
        and len(narrow) == 0
        and len(first_bugs) == 0
        and len(rule48) == 0
        and c_num == topic_code
        and c_status == "Written"
        and has_hlink
        and serial_ok
    )
    print(f"[{topic_code}] VERIFY -> h1={h1_shaded}, steps={len(steps)}, h2_styled={h2_styled}, imgs={len(imgs)}, tbls={len(tbl_indices)}, blank_err={len(missing_blank)}, narrow={narrow}, bugs={len(first_bugs)}, r48={len(rule48)}, status={c_status}, hlink={has_hlink}, serial={serial_ok} => {'PASS' if ok else 'FAIL'}", flush=True)
    if not ok:
        print(f"FAIL DETAILS for {topic_code}: leftover={leftover}, rule48={rule48}, links={c_links}", file=sys.stderr)
        sys.exit(1)
    return True
