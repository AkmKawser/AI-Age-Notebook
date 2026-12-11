import json
import os
import re
import subprocess
import sys
import time

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
PASS1_JSON = os.path.join(SCRATCH, "live_2_1_pass1.json")
IMG_DIR = os.path.join(SCRATCH, "sec_2_1_imgs")

IMG_FILES = {
    "[[IMG_01]]": "d01_concept.png",
    "[[IMG_02]]": "d02_history.png",
    "[[IMG_03]]": "d03_name.png",
    "[[IMG_04]]": "d04_fit.png",
    "[[IMG_05]]": "d05_where_used.png",
    "[[IMG_06]]": "d06_basics.png",
    "[[IMG_07]]": "d07_meaning.png",
    "[[IMG_08]]": "d08_problem.png",
    "[[IMG_09]]": "d09_analogy.png",
    "[[IMG_10]]": "d10_parts.png",
    "[[IMG_11]]": "d11_cooperate.png",
    "[[IMG_12]]": "d12_tools.png",
    "[[IMG_13]]": "d13_code.png",
    "[[IMG_14]]": "d14_testing.png",
    "[[IMG_15]]": "d15_deeper.png",
    "[[IMG_16]]": "d16_mistakes.png",
    "[[IMG_17]]": "d17_relatives.png",
    "[[IMG_18]]": "d18_tradeoffs.png",
    "[[IMG_19]]": "d19_interview.png",
    "[[IMG_20]]": "d20_check.png",
    "[[IMG_21]]": "d21_sources.png",
}


def run_gdocs(args_str, retries=3):
    cmd = f"gdocs {args_str}"
    for attempt in range(1, retries + 1):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8")
        if res.returncode == 0:
            return res.stdout
        err = (res.stderr or "") + "\n" + (res.stdout or "")
        if ("RATE_LIMIT_EXCEEDED" in err or "rateLimitExceeded" in err or "429" in err) and attempt < retries:
            print(f"Rate limit hit (attempt {attempt}/{retries}). Sleeping 65s...", flush=True)
            time.sleep(65)
            continue
        print("FAILED CMD:", cmd, file=sys.stderr, flush=True)
        print("STDOUT:", res.stdout, file=sys.stderr, flush=True)
        print("STDERR:", res.stderr, file=sys.stderr, flush=True)
        sys.exit(1)


def load_json(path):
    with open(path, "rb") as f:
        raw = f.read()
    enc = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return json.loads(raw.decode(enc))


def dump_to(path):
    res = subprocess.run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID}", shell=True, capture_output=True)
    if res.returncode != 0:
        print("FAILED DUMP:", res.stderr, file=sys.stderr)
        sys.exit(res.returncode)
    with open(path, "wb") as f:
        f.write(res.stdout)


def make_raw_para_style(start, end, shading_rgb=None, border_left=None):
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


def main():
    # Step A: Inspect live Pass 1 dump
    d = load_json(PASS1_JSON)
    body = d.get("body", d).get("content", [])

    sec_start_idx = None
    h1_heading_id = None
    for i, el in enumerate(body):
        if "paragraph" in el:
            t = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"]["elements"]).strip()
            if t == "2.1 Identity proofing":
                sec_start_idx = i
                h1_heading_id = el["paragraph"].get("paragraphStyle", {}).get("headingId")
                break
    if sec_start_idx is None or not h1_heading_id:
        print("FAIL: Could not find '2.1 Identity proofing' heading or headingId!", file=sys.stderr)
        sys.exit(1)

    print(f"Located '2.1 Identity proofing' at body[{sec_start_idx}], headingId={h1_heading_id}", flush=True)

    # Exact Section 3.1 RGB tokens from 1.1 IAM basics
    NAVY = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
    H2_BG = {"red": 0.9490196, "green": 0.9607843, "blue": 0.98039216}
    H2_BORDER = {
        "color": {"color": {"rgbColor": {"red": 0.2784314, "green": 0.32941177, "blue": 0.4117647}}},
        "dashStyle": "SOLID",
        "padding": {"magnitude": 6, "unit": "PT"},
        "width": {"magnitude": 4.5, "unit": "PT"},
    }
    CALLOUT_BG = {"red": 1.0, "green": 0.96862745, "blue": 0.8509804}
    CALLOUT_BORDER = {
        "color": {"color": {"rgbColor": {"red": 0.70980394, "green": 0.32941177, "blue": 0.039215688}}},
        "dashStyle": "SOLID",
        "padding": {"magnitude": 8, "unit": "PT"},
        "width": {"magnitude": 4, "unit": "PT"},
    }
    CODE_BG = {"red": 0.9490196, "green": 0.9607843, "blue": 0.96862745}
    CODE_BORDER = {
        "color": {"color": {"rgbColor": {"red": 0.05882353, "green": 0.45882353, "blue": 0.43137255}}},
        "dashStyle": "SOLID",
        "padding": {"magnitude": 8, "unit": "PT"},
        "width": {"magnitude": 3, "unit": "PT"},
    }

    batch2_ops = []
    for el in body[sec_start_idx:]:
        if "paragraph" not in el:
            continue
        p = el["paragraph"]
        ps = p.get("paragraphStyle", {})
        st = ps.get("namedStyleType", "")
        s, e = el["startIndex"], el["endIndex"]
        txt = "".join(r.get("textRun", {}).get("content", "") for r in p["elements"]).strip()
        is_code = any(
            r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily") == "Consolas"
            for r in p["elements"]
        )
        if st == "HEADING_1":
            batch2_ops.append(make_raw_para_style(s, e, shading_rgb=NAVY))
        elif st == "HEADING_2":
            batch2_ops.append(make_raw_para_style(s, e, shading_rgb=H2_BG, border_left=H2_BORDER))
        elif txt.startswith(("Key idea:", "Caution:", "Where the analogy breaks:")):
            batch2_ops.append(make_raw_para_style(s, e, shading_rgb=CALLOUT_BG, border_left=CALLOUT_BORDER))
        elif is_code:
            batch2_ops.append(make_raw_para_style(s, e, shading_rgb=CODE_BG, border_left=CODE_BORDER))

    # Also update Catalog Table 2 Row 1 (2.1 Identity proofing): Status -> Written & Topic -> #heading link
    # Apply highest index -> lowest index AFTER the raw paragraph styles (which all sit > 102000, while Table 2 is ~1300)
    # Wait: editing Table 2 BEFORE raw ops shifts 102000+; editing Table 2 AFTER raw ops keeps all 102000+ raw indices exact!
    tables = [el for el in body if "table" in el]
    t2_row1 = tables[1]["table"]["tableRows"][1]["tableCells"]
    topic_p = t2_row1[1]["content"][0]
    status_p = t2_row1[2]["content"][0]
    top_s, top_e = topic_p["startIndex"], topic_p["endIndex"] - 1
    stat_s, stat_e = status_p["startIndex"], status_p["endIndex"] - 1

    # Add hyperlink to 'Identity proofing' (omit tab_id inside op so url with #heading= sets cleanly)
    url = f"https://docs.google.com/document/d/{DOC_ID}/edit?tab={TAB_ID}#heading={h1_heading_id}"
    batch2_ops.append({"op": "style", "start": top_s, "end": top_e, "url": url})

    # Replace 'New' -> 'Written' in Status cell (~1349..1352) LAST so no earlier ops shift!
    stat_txt = "".join(r.get("textRun", {}).get("content", "") for r in status_p["paragraph"]["elements"]).strip()
    if stat_txt != "Written":
        batch2_ops.append({"op": "delete-range", "start": stat_s, "end": stat_e})
        batch2_ops.append({"op": "insert", "start": stat_s, "text": "Written"})
        batch2_ops.append({"op": "style", "start": stat_s, "end": stat_s + len("Written"), "bold": True, "font_size": 10, "text_color": "#0F756E"})

    b2_file = os.path.join(SCRATCH, "note_2_1_pass2_styles_ops.json")
    with open(b2_file, "w", encoding="utf-8") as f:
        json.dump(batch2_ops, f, indent=2)

    print(f"Batch 2a: applying {len(batch2_ops)} shading/border/catalog ops in 1 batch call...", flush=True)
    out = run_gdocs(f'mutate batch {DOC_ID} -f "{b2_file}" --tab {TAB_ID}')
    print(out, flush=True)

    # Rule 52: Read live positions right before inserting the 21 images!
    live_img_json = os.path.join(SCRATCH, "live_2_1_pre_images.json")
    print("Dumping live pre-image body to lock exact [[IMG_NN]] indices (Rule 52)...", flush=True)
    dump_to(live_img_json)

    d_img = load_json(live_img_json)
    body_img = d_img.get("body", d_img).get("content", [])
    img_tasks = []
    for el in body_img:
        if "paragraph" in el:
            t = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])).rstrip("\n")
            if re.fullmatch(r"\[\[IMG_\d+\]\]", t):
                img_tasks.append((el["startIndex"], el["endIndex"], t))

    print(f"Found {len(img_tasks)} image placeholders. Inserting highest index -> lowest...", flush=True)
    if len(img_tasks) != 21:
        print(f"FAIL: Expected 21 image placeholders, got {len(img_tasks)}", file=sys.stderr)
        sys.exit(1)

    img_tasks.sort(key=lambda x: x[0], reverse=True)
    for idx, (s, e, tag) in enumerate(img_tasks, 1):
        run_gdocs(f'mutate delete {DOC_ID} {s} {e - 1} --confirm --tab {TAB_ID}')
        png = os.path.join(IMG_DIR, IMG_FILES[tag])
        run_gdocs(f'mutate insert-image-from-file {DOC_ID} "{png}" --index {s} --tab {TAB_ID}')
        print(f"[{idx}/21] Inserted {tag} ({IMG_FILES[tag]}) at {s}", flush=True)
        time.sleep(2.5)

    final_json = os.path.join(SCRATCH, "verify_2_1_final.json")
    print("Dumping final live body into verify_2_1_final.json (Rule 51)...", flush=True)
    dump_to(final_json)
    print("PASS 2 COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
