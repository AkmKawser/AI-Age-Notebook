import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json

doc = load_doc_json(Path(sys.argv[1]))
content = doc.get("body", doc).get("content", [])

cur_h1 = "TOP"
bad_width = []
bad_hdr = []
bad_text_style = []
total = 0

for idx, el in enumerate(content):
    if "paragraph" in el:
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        if st == "HEADING_1":
            cur_h1 = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"].get("elements", [])).strip()[:35]
    elif "table" in el:
        total += 1
        t = el["table"]
        cols = t.get("tableStyle", {}).get("tableColumnProperties", [])
        widths = [round(c.get("width", {}).get("magnitude", 0) or 0, 1) for c in cols]
        wsum = round(sum(widths), 1)
        r0 = t["tableRows"][0]
        r0_bg = r0["tableCells"][0].get("tableCellStyle", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
        c0_txt = "".join(e.get("textRun", {}).get("content", "") for pe in r0["tableCells"][0]["content"] if "paragraph" in pe for e in pe["paragraph"]["elements"]).strip()[:25]
        c0_runs = [e.get("textRun", {}).get("textStyle", {}) for pe in r0["tableCells"][0]["content"] if "paragraph" in pe for e in pe["paragraph"]["elements"] if e.get("textRun", {}).get("content", "").strip()]
        r0_bold = bool(c0_runs and c0_runs[0].get("bold"))
        r0_fg = c0_runs[0].get("foregroundColor", {}).get("color", {}).get("rgbColor", {}) if c0_runs else {}
        if wsum < 690:
            bad_width.append((total, cur_h1, el["startIndex"], wsum, widths, c0_txt))
        if not r0_bg:
            bad_hdr.append((total, cur_h1, el["startIndex"], c0_txt))
        if not r0_bold or r0_fg.get("red", 0) < 0.9:
            bad_text_style.append((total, cur_h1, el["startIndex"], r0_bold, r0_fg, c0_txt))

print(f"TOTAL TABLES IN TAB: {total}")
print(f"BAD WIDTH (<690pt): {len(bad_width)}")
for x in bad_width[:20]:
    print("  WIDTH:", x)
print(f"MISSING HEADER BG: {len(bad_hdr)}")
for x in bad_hdr[:20]:
    print("  HDR_BG:", x)
print(f"BAD HEADER TEXT STYLE (not bold white): {len(bad_text_style)}")
for x in bad_text_style[:20]:
    print("  HDR_TXT:", x)
