import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json
from enforce_rule45_media import CANONICAL_MEDIA

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.gxuw2zdfib3o"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

NAVY_RGB = {"red": 0.12156863, "green": 0.23137255, "blue": 0.5411765}
BADGE_COLORS = {
    "Diagram":    ({"red": 0.863, "green": 0.988, "blue": 0.906}, {"red": 0.082, "green": 0.502, "blue": 0.239}),
    "Table":      ({"red": 0.859, "green": 0.918, "blue": 0.996}, {"red": 0.114, "green": 0.306, "blue": 0.847}),
    "No diagram": ({"red": 1.0,   "green": 0.894, "blue": 0.902}, {"red": 0.745, "green": 0.071, "blue": 0.235}),
}

doc = load_doc_json(Path(sys.argv[1]))
content = doc.get("body", doc).get("content", [])
r60 = next(el for el in content[:10] if "table" in el)
tbl_start = r60["startIndex"]
rows = r60["table"]["tableRows"]

reqs = []
for c_idx, w_pt in enumerate([34.0, 170.0, 119.0, 375.0]):
    reqs.append({
        "updateTableColumnProperties": {
            "tableStartLocation": {"index": tbl_start, "tabId": TAB_ID},
            "columnIndices": [c_idx],
            "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}},
            "fields": "width,widthType",
        }
    })
reqs.append({
    "updateTableCellStyle": {
        "tableRange": {
            "tableCellLocation": {"tableStartLocation": {"index": tbl_start, "tabId": TAB_ID}, "rowIndex": 0, "columnIndex": 0},
            "rowSpan": 1,
            "columnSpan": 4,
        },
        "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": NAVY_RGB}}},
        "fields": "backgroundColor",
    }
})
for step_num in range(1, 22):
    val = CANONICAL_MEDIA[step_num]
    bg, fg = BADGE_COLORS[val]
    reqs.append({
        "updateTableCellStyle": {
            "tableRange": {
                "tableCellLocation": {"tableStartLocation": {"index": tbl_start, "tabId": TAB_ID}, "rowIndex": step_num, "columnIndex": 2},
                "rowSpan": 1,
                "columnSpan": 1,
            },
            "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}},
            "fields": "backgroundColor",
        }
    })
    p0 = next(pe for pe in rows[step_num]["tableCells"][2]["content"] if "paragraph" in pe)
    if p0["endIndex"] - 1 > p0["startIndex"]:
        reqs.append({
            "updateTextStyle": {
                "range": {"startIndex": p0["startIndex"], "endIndex": p0["endIndex"] - 1, "tabId": TAB_ID},
                "textStyle": {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": fg}}},
                "fields": "bold,fontSize,foregroundColor",
            }
        })

ops = [{"op": "raw", "raw_request": r} for r in reqs]
bf = SCRATCH / "fix_rule60_style.json"
bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
res = subprocess.run(f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}', shell=True, capture_output=True, text=True)
print(res.stdout)
if res.returncode != 0:
    print(res.stderr, file=sys.stderr)
    sys.exit(res.returncode)
