import json
import os
import re
import shutil
import subprocess
import sys
import time

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
RESUME_JSON = os.path.join(SCRATCH, "live_1_3_pass2_resume.json")
IMG_DIR = os.path.join(SCRATCH, "sec_1_3_imgs")
GDOCS = shutil.which("gdocs") or "gdocs"

from apply_1_3_visuals_and_tables import IMG_FILES, TABLES


def run(cmd, retries=3):
    if cmd[0] == "gdocs":
        cmd = [GDOCS] + cmd[1:]
    for attempt in range(1, retries + 1):
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", shell=False)
        if res.returncode == 0:
            return res.stdout
        err = (res.stderr or "") + "\n" + (res.stdout or "")
        if ("RATE_LIMIT_EXCEEDED" in err or "rateLimitExceeded" in err or "429" in err) and attempt < retries:
            print(f"Rate limit hit (attempt {attempt}/{retries}). Sleeping 65s...", flush=True)
            time.sleep(65)
            continue
        print("FAILED CMD:", " ".join(cmd), file=sys.stderr, flush=True)
        print("STDOUT:", res.stdout, file=sys.stderr, flush=True)
        print("STDERR:", res.stderr, file=sys.stderr, flush=True)
        sys.exit(1)


def main():
    with open(RESUME_JSON, "rb") as f:
        raw = f.read()
    enc = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    d = json.loads(raw.decode(enc))
    body = d.get("body", d).get("content", [])

    total_tables = sum(1 for el in body if "table" in el)
    print(f"Live tables count before resume: {total_tables}", flush=True)

    tasks = []
    has_img10_placeholder = False
    for i, el in enumerate(body):
        if "paragraph" in el:
            txt = "".join(r.get("textRun", {}).get("content", "") for r in el["paragraph"].get("elements", [])).rstrip("\n")
            if re.fullmatch(r"\[\[(IMG|TBL)_\d+\]\]", txt):
                tasks.append((el["startIndex"], el["endIndex"], txt, True))
                if txt == "[[IMG_10]]":
                    has_img10_placeholder = True
            elif "Diagram 10:" in txt and not has_img10_placeholder:
                prev = body[i - 1]
                prev_elems = prev.get("paragraph", {}).get("elements", [])
                has_img = any("inlineObjectElement" in e for e in prev_elems)
                prev_txt = "".join(r.get("textRun", {}).get("content", "") for r in prev_elems).rstrip("\n")
                if not has_img and prev_txt == "":
                    tasks.append((prev["startIndex"], prev["endIndex"], "[[IMG_10]]", False))
                    print(f"Detected empty paragraph at {prev['startIndex']} for [[IMG_10]] (already deleted).", flush=True)

    print(f"Remaining tasks: {len(tasks)}. Processing highest index -> lowest...", flush=True)
    tasks.sort(key=lambda x: x[0], reverse=True)

    for idx, (start, end, tag, needs_delete) in enumerate(tasks, 1):
        if needs_delete:
            run(["gdocs", "mutate", "delete", DOC_ID, str(start), str(end - 1), "--confirm", "--tab", TAB_ID])
        if tag.startswith("[[IMG_"):
            img_path = os.path.join(IMG_DIR, IMG_FILES[tag])
            run(["gdocs", "mutate", "insert-image-from-file", DOC_ID, img_path, "--index", str(start), "--tab", TAB_ID])
            print(f"[{idx}/{len(tasks)}] Inserted image {tag} at {start}", flush=True)
            time.sleep(2.5)
        else:
            tbl = TABLES[tag]
            ops_file = os.path.join(SCRATCH, f"_tmp_{tag.strip('[]')}.json")
            with open(ops_file, "w", encoding="utf-8") as f:
                json.dump([{"op": "insert-table", "table_data": tbl["data"], "table_header_bold": True}], f)
            run(["gdocs", "mutate", "batch", DOC_ID, "-f", ops_file, "--index", str(start), "--tab", TAB_ID])
            print(f"[{idx}/{len(tasks)}] Inserted table {tag} ({len(tbl['data'])}x{len(tbl['data'][0])}) at {start}", flush=True)
            time.sleep(1.0)

    # Now all 7 new tables are tables 50..56 (49 existing + 7 new = 56)
    tbl_tags_in_doc_order = ["[[TBL_02]]", "[[TBL_03]]", "[[TBL_10]]", "[[TBL_13]]", "[[TBL_14]]", "[[TBL_18]]", "[[TBL_21]]"]
    for offset, tag in enumerate(tbl_tags_in_doc_order, 1):
        t_num = 49 + offset
        run(["gdocs", "mutate", "style-table-columns", DOC_ID, "--table", str(t_num), "--col-widths", TABLES[tag]["widths"], "--tab", TAB_ID])
        print(f"Set column widths for Table {t_num} ({tag}): {TABLES[tag]['widths']}", flush=True)

    pass2_json = os.path.join(SCRATCH, "live_1_3_pass2.json")
    out = run(["gdocs", "readonly", "dump-body", DOC_ID, "--tab", TAB_ID])
    with open(pass2_json, "w", encoding="utf-8") as f:
        f.write(out)
    print("PASS 2 RESUME COMPLETE! Dumped live_1_3_pass2.json.", flush=True)


if __name__ == "__main__":
    main()
