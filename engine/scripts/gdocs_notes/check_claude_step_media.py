import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json


def check_note(dump_path: Path, h1_prefix: str):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    in_note = False
    cur_h2 = None
    stats = []
    cur_imgs = 0
    cur_tbls = 0
    for el in content:
        if "paragraph" in el:
            p = el["paragraph"]
            st = p.get("paragraphStyle", {}).get("namedStyleType", "")
            txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
            if st == "HEADING_1":
                if txt.startswith(h1_prefix):
                    in_note = True
                    continue
                elif in_note:
                    break
            if not in_note:
                continue
            if st == "HEADING_2":
                if cur_h2 is not None:
                    stats.append((cur_h2, cur_imgs, cur_tbls))
                cur_h2 = txt
                cur_imgs = 0
                cur_tbls = 0
            elif cur_h2 is not None:
                if any("inlineObjectElement" in e for e in p.get("elements", [])):
                    cur_imgs += 1
        elif "table" in el and in_note and cur_h2 is not None:
            cur_tbls += 1
    if cur_h2 is not None:
        stats.append((cur_h2, cur_imgs, cur_tbls))
    print(f"=== {h1_prefix} ===")
    for h2, imgs, tbls in stats:
        kind = "Diagram+Table" if (imgs and tbls) else ("Diagram" if imgs else ("Table" if tbls else "No diagram"))
        print(f"  {h2:45s} | imgs={imgs} tbls={tbls} -> {kind}")


check_note(Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\verify_reordered_final.json"), "1.1 ")
check_note(Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\verify_reordered_final.json"), "1.2 ")
check_note(Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch\live_arch_patterns_dropdowns.json"), "1.1 ")
