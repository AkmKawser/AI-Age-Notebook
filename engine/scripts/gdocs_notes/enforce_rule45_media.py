import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

TARGETS = ["1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10"]

# Canonical Rule 60 / Rule 45 mapping (cloned from t.2x5ix85h4e1i MVC/MVVM)
CANONICAL_MEDIA = {
    1: "Diagram",
    2: "Diagram",
    3: "Table",
    4: "No diagram",
    5: "Table",
    6: "Table",
    7: "Diagram",
    8: "Diagram",
    9: "Table",
    10: "Table",
    11: "Diagram",
    12: "Diagram",
    13: "Diagram",
    14: "Diagram",
    15: "Diagram",
    16: "Table",
    17: "Table",
    18: "Table",
    19: "Table",
    20: "Table",
    21: "Table",
}

DIAGRAM_STEPS = [s for s, m in CANONICAL_MEDIA.items() if m == "Diagram"]  # [1,2,7,8,11,12,13,14,15]
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}


def build_edits(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    doc_end = content[-1]["endIndex"]
    edits = []  # (sort_idx, desc, list_of_raw_reqs)

    # 1. Update Col 2 ("Diagram?") in the top Rule 60 21-Step Table
    rule60_tbl = next(el for el in content[:10] if "table" in el)
    rows = rule60_tbl["table"]["tableRows"]
    assert len(rows) == 22, f"Expected 22-row Rule 60 table, got {len(rows)}"
    for step_num in range(1, 22):
        cell2 = rows[step_num]["tableCells"][2]
        p0 = next(pe for pe in cell2["content"] if "paragraph" in pe)
        old_txt = "".join(e.get("textRun", {}).get("content", "") for e in p0["paragraph"]["elements"]).strip()
        new_txt = CANONICAL_MEDIA[step_num]
        if old_txt != new_txt:
            cs, ce = p0["startIndex"], p0["endIndex"] - 1
            reqs = []
            if ce > cs:
                reqs.append({"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce, "tabId": TAB_ID}}})
            reqs.append({"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": new_txt}})
            reqs.append({
                "updateTextStyle": {
                    "range": {"startIndex": cs, "endIndex": cs + len(new_txt), "tabId": TAB_ID},
                    "textStyle": {
                        "bold": False,
                        "fontSize": {"magnitude": 10, "unit": "PT"},
                        "foregroundColor": {"color": {"rgbColor": BODY_RGB}},
                    },
                    "fields": "bold,fontSize,foregroundColor",
                }
            })
            edits.append((cs, f"RULE60 Step {step_num:2d}: '{old_txt}' -> '{new_txt}' @ {cs}", reqs))

    # 2. Scan our 11 authored notes (1.3 and 2.1..2.10) — NEVER touch 1.1 or 1.2!
    cur_topic = None
    cur_step = None
    removed_imgs = 0
    renumbered_caps = 0

    for i, el in enumerate(content):
        if "paragraph" not in el:
            continue
        p = el["paragraph"]
        st = p.get("paragraphStyle", {}).get("namedStyleType", "")
        txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()

        if st == "HEADING_1":
            cur_topic = next((t for t in TARGETS if txt.startswith(t + " ")), None)
            cur_step = None
            continue
        if not cur_topic:
            continue
        if st == "HEADING_2":
            m = re.match(r"^(\d+)\.", txt)
            cur_step = int(m.group(1)) if m else None
            continue
        if cur_step is None or cur_step not in CANONICAL_MEDIA:
            continue

        has_img = any("inlineObjectElement" in e for e in p.get("elements", []))
        if not has_img:
            continue

        s, e = el["startIndex"], el["endIndex"]
        assert s > 84000, f"Safety guard: index {s} inside 1.1/1.2!"

        # Find immediately following Diagram N: caption paragraph (within next 2 elements)
        cap_el = None
        for j in range(i + 1, min(i + 3, len(content))):
            if "paragraph" in content[j]:
                ctxt = "".join(x.get("textRun", {}).get("content", "") for x in content[j]["paragraph"].get("elements", [])).strip()
                if ctxt.startswith("Diagram "):
                    cap_el = content[j]
                    break

        media_type = CANONICAL_MEDIA[cur_step]
        if media_type in ("Table", "No diagram"):
            # Delete caption first (higher index), then image paragraph
            # Rule 44 safety: if previous element is a table, keep the image paragraph's '\n' as blank spacer!
            prev_is_table = (i > 0 and "table" in content[i - 1])
            if cap_el is not None:
                cs, ce = cap_el["startIndex"], min(cap_el["endIndex"], doc_end - 1)
                if ce > cs:
                    edits.append((
                        cs,
                        f"{cur_topic} step {cur_step:2d} ({media_type}) DEL caption [{cs}:{ce}]",
                        [{"deleteContentRange": {"range": {"startIndex": cs, "endIndex": ce, "tabId": TAB_ID}}}],
                    ))
            if prev_is_table:
                # Keep trailing '\n' as clean NORMAL_TEXT blank line after table (Rule 44)
                edits.append((
                    s,
                    f"{cur_topic} step {cur_step:2d} ({media_type}) DEL img-char only (keep Rule 44 blank) [{s}:{e-1}]",
                    [
                        {"deleteContentRange": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": TAB_ID}}},
                        {
                            "updateParagraphStyle": {
                                "range": {"startIndex": s, "endIndex": s + 1, "tabId": TAB_ID},
                                "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "alignment": "START"},
                                "fields": "namedStyleType,alignment,shading,borderLeft",
                            }
                        },
                    ],
                ))
            else:
                edits.append((
                    s,
                    f"{cur_topic} step {cur_step:2d} ({media_type}) DEL img para [{s}:{e}]",
                    [{"deleteContentRange": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}}}],
                ))
            removed_imgs += 1
        else:
            # Keep Diagram! Renumber its caption cleanly to Diagram 1..9
            new_dnum = DIAGRAM_STEPS.index(cur_step) + 1
            if cap_el is not None:
                ctxt = "".join(x.get("textRun", {}).get("content", "") for x in cap_el["paragraph"].get("elements", []))
                m = re.match(r"^(Diagram\s+)(\d+)(:)", ctxt)
                if m and int(m.group(2)) != new_dnum:
                    ds = cap_el["startIndex"] + len(m.group(1))
                    de = ds + len(m.group(2))
                    edits.append((
                        ds,
                        f"{cur_topic} step {cur_step:2d} RENUMBER Diagram {m.group(2)} -> {new_dnum} @ {ds}",
                        [
                            {"deleteContentRange": {"range": {"startIndex": ds, "endIndex": de, "tabId": TAB_ID}}},
                            {"insertText": {"location": {"index": ds, "tabId": TAB_ID}, "text": str(new_dnum)}},
                        ],
                    ))
                    renumbered_caps += 1

    edits.sort(key=lambda x: x[0], reverse=True)
    idxs = [x[0] for x in edits]
    assert len(idxs) == len(set(idxs)), "Index collision detected!"
    return edits, removed_imgs, renumbered_caps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-file", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    edits, removed_imgs, renumbered_caps = build_edits(Path(args.dump_file))
    print(f"Prepared {len(edits)} edits: removing {removed_imgs} non-Diagram images (12/note x 11 = 132), renumbering {renumbered_caps} kept captions (Diagram 1..9), updating Rule 60 table.")
    if args.dry_run:
        for _, desc, _ in edits[:20]:
            print(f"  {desc}")
        print(f"  ... ({len(edits) - 20} more)")
        return

    ops = []
    for _, _, raw_reqs in edits:
        for r in raw_reqs:
            ops.append({"op": "raw", "raw_request": r})

    bf = SCRATCH / "enforce_rule45_batch.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"Executing {len(ops)} raw API requests in 1 batch call...")
    res = subprocess.run(
        f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}',
        shell=True,
        capture_output=True,
        text=True,
    )
    print(res.stdout)
    if res.returncode != 0:
        print("ERROR:", res.stderr, file=sys.stderr)
        sys.exit(res.returncode)
    print("RULE 45 / RULE 60 MEDIA SYNC COMPLETE!")


if __name__ == "__main__":
    main()
