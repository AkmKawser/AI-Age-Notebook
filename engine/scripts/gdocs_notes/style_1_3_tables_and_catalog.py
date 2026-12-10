import json
import os
import shutil
import subprocess
import sys
import time

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch"
PASS2_JSON = os.path.join(SCRATCH, "live_1_3_pass2.json")
GDOCS = shutil.which("gdocs") or "gdocs"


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


def load_json(path):
    with open(path, "rb") as f:
        raw = f.read()
    enc = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return json.loads(raw.decode(enc))


def cell_text_span(cell):
    """Return (startIndex, endIndex_without_newline, text) for the first paragraph in a table cell."""
    for el in cell.get("content", []):
        if "paragraph" in el:
            elems = el["paragraph"].get("elements", [])
            txt = "".join(r.get("textRun", {}).get("content", "") for r in elems).rstrip("\n")
            s = el["startIndex"]
            e = el["endIndex"] - 1
            return s, e, txt
    return None, None, ""


def main():
    d = load_json(PASS2_JSON)
    body = d.get("body", d).get("content", [])
    tables = [el for el in body if "table" in el]
    print(f"Total live tables: {len(tables)}", flush=True)
    if len(tables) < 56:
        print(f"Expected >= 56 tables, found {len(tables)}", file=sys.stderr)
        sys.exit(1)

    # 1. Batch all background color styles for Tables 50..56 (indices 49..55)
    bg_ops = []
    for t_idx in range(49, 56):
        t_num = t_idx + 1
        rows = tables[t_idx]["table"].get("tableRows", [])
        for r_idx in range(len(rows)):
            if r_idx == 0:
                bg = "#475469"
            elif r_idx % 2 == 1:
                bg = "#FFFFFF"
            else:
                bg = "#F2F5FA"
            bg_ops.append({"op": "style-table", "table_num": t_num, "row": r_idx, "bg_color": bg})

    bg_file = os.path.join(SCRATCH, "_tmp_table_bgs.json")
    with open(bg_file, "w", encoding="utf-8") as f:
        json.dump(bg_ops, f)
    run(["gdocs", "mutate", "batch", DOC_ID, "-f", bg_file, "--tab", TAB_ID])
    print(f"Applied {len(bg_ops)} row background styles across Tables 50..56.", flush=True)

    # 2. Style text inside every cell of Tables 50..56 using exact live indices (Rule 50)
    cell_count = 0
    for t_idx in range(49, 56):
        t_num = t_idx + 1
        rows = tables[t_idx]["table"].get("tableRows", [])
        for r_idx, row in enumerate(rows):
            cells = row.get("tableCells", [])
            for c_idx, cell in enumerate(cells):
                s, e, txt = cell_text_span(cell)
                if s is not None and e > s:
                    cmd = ["gdocs", "mutate", "format-text", DOC_ID, "--start", str(s), "--end", str(e), "--font-size", "10", "--tab", TAB_ID]
                    if r_idx == 0 or c_idx == 0:
                        cmd.append("--bold")
                    run(cmd)
                    cell_count += 1
        print(f"Styled all cells in Table {t_num} ({len(rows)} rows).", flush=True)

    print(f"Total cells styled with exact live indices: {cell_count}", flush=True)

    # 3. Update Category 1 Catalog Table (Table 1, index 0): mark 1.2 and 1.3 as Written (highest index -> lowest)
    cat_rows = tables[0]["table"].get("tableRows", [])
    updates = []
    for r_idx, row in enumerate(cat_rows):
        cells = row.get("tableCells", [])
        if len(cells) >= 3:
            _, _, topic_txt = cell_text_span(cells[0])
            s, e, status_txt = cell_text_span(cells[2])
            if (topic_txt.startswith("1.2 ") or topic_txt.startswith("1.3 ")) and status_txt.strip() != "Written":
                updates.append((s, e, topic_txt.strip()))

    updates.sort(key=lambda x: x[0], reverse=True)
    for s, e, label in updates:
        run(["gdocs", "mutate", "delete", DOC_ID, str(s), str(e), "--confirm", "--tab", TAB_ID])
        run(["gdocs", "mutate", "insert-text", DOC_ID, "Written", "--index", str(s), "--tab", TAB_ID])
        run(["gdocs", "mutate", "format-text", DOC_ID, "--start", str(s), "--end", str(s + len("Written")), "--bold", "--font-size", "10", "--tab", TAB_ID])
        print(f"Updated Catalog status to Written for: {label}", flush=True)

    # 4. Final verification dump (Rule 51 & 52)
    final_json = os.path.join(SCRATCH, "verify_1_3_final.json")
    out = run(["gdocs", "readonly", "dump-body", DOC_ID, "--tab", TAB_ID])
    with open(final_json, "w", encoding="utf-8") as f:
        f.write(out)
    print("PASS 3 COMPLETE! Dumped verify_1_3_final.json.", flush=True)


if __name__ == "__main__":
    main()
