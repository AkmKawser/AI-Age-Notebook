"""Polish all hyperlink styling (blue underlined #1D4ED8), fix row 3 typo, and beautify Case Studies tab."""
import json, subprocess
from pathlib import Path

SID = "1xuh09LYh2aAujbwUbKl9THtWlonRdUy7eJOEFJuChrk"

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("FAILED:", cmd, "\n", r.stderr[:500])
        raise SystemExit(r.returncode)
    return r.stdout

def rgb(hx):
    hx = hx.lstrip("#")
    return {"red": int(hx[0:2],16)/255.0, "green": int(hx[2:4],16)/255.0, "blue": int(hx[4:6],16)/255.0}

def grid(sid, r0, r1, c0, c1):
    return {"sheetId": sid, "startRowIndex": r0, "endRowIndex": r1, "startColumnIndex": c0, "endColumnIndex": c1}

# 1. Fix Row 3 typo on 1. Fundamentals (preserve its existing Doc URL if present!)
b3_raw = run(f'gsheets readonly inspect-cell {SID} "\'1. Fundamentals\'!B3"')
print("B3 before:", b3_raw.strip().replace("\n", " | "))
import re
m = re.search(r'=HYPERLINK\("([^"]+)"', b3_raw)
clean_title = "0.2 Data Serialization, Encoding & Compression"
b3_val = f'=HYPERLINK("{m.group(1)}","{clean_title}")' if m else clean_title
ops = [{"op": "write", "range": "'1. Fundamentals'!B3", "data": [[b3_val]]}]
Path("engine/state/_fix_b3.json").write_text(json.dumps(ops, ensure_ascii=False), encoding="utf-8")
run(f'gsheets mutate batch {SID} -f "engine/state/_fix_b3.json"')

# 2. Read Case Studies rows to find exact category divider rows
cs_text = run(f'gsheets readonly read {SID} "\'Case Studies\'!A1:I60"')
cs_lines = cs_text.splitlines()
cat_names = {"Full product", "Core building blocks", "Storage and data", "Messaging and social", "Media", "Location", "Booking, money and games"}
cat_rows = []
data_rows = []
for i, line in enumerate(cs_lines):
    if i == 0:
        continue
    first = line.split("\t")[0].strip()
    if first in cat_names:
        cat_rows.append(i)
    elif first:
        data_rows.append(i)
print("Case Studies cat_rows (0-idx):", cat_rows, "data_rows:", len(data_rows))

reqs = []
def link_style(sid, r0, r1, c0, c1, align="LEFT"):
    # Apply blue + underline text style cleanly ONLY to link columns (preserving existing bg!)
    reqs.append({"repeatCell": {
        "range": grid(sid, r0, r1, c0, c1),
        "cell": {"userEnteredFormat": {
            "textFormat": {"foregroundColor": rgb("#1D4ED8"), "underline": True, "fontFamily": "Roboto", "fontSize": 9, "bold": False},
            "horizontalAlignment": align,
        }},
        "fields": "userEnteredFormat.textFormat.foregroundColor,userEnteredFormat.textFormat.underline,userEnteredFormat.horizontalAlignment",
    }})

# Style ALL hyperlink columns blue + underlined so users immediately see they're clickable!
for sid, nrows in [(1611281987, 228), (1012203717, 87), (356172344, 2)]:
    link_style(sid, 1, nrows, 0, 2, align="LEFT")    # Sub-Topic & Sub-Sub-Topic
    link_style(sid, 1, nrows, 7, 11, align="CENTER") # Slides Link + 3 Resource Link cols
# Source Links tab: cols B & C (URLs)
link_style(1928047327, 1, 6, 1, 3, align="LEFT")
# External Resources tab: col E (Link)
link_style(715009354, 1, 12, 4, 5, align="CENTER")

# Beautify Case Studies tab (22673741)
cs = 22673741
nr = len(cs_lines)
reqs.append({"updateDimensionProperties": {"range": {"sheetId": cs, "dimension": "ROWS", "startIndex": 0, "endIndex": 1}, "properties": {"pixelSize": 34}, "fields": "pixelSize"}})
reqs.append({"repeatCell": {
    "range": grid(cs, 0, 1, 0, 9),
    "cell": {"userEnteredFormat": {
        "backgroundColor": rgb("#9F1239"),
        "textFormat": {"foregroundColor": rgb("#FFFFFF"), "bold": True, "fontFamily": "Roboto", "fontSize": 10},
        "horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE", "wrapStrategy": "WRAP",
    }},
    "fields": "userEnteredFormat",
}})

# Style data rows with clean zebra stripes + centered metadata columns
for k, r in enumerate(data_rows):
    bg = "#FFFFFF" if k % 2 == 0 else "#F8FAFC"
    reqs.append({"updateDimensionProperties": {"range": {"sheetId": cs, "dimension": "ROWS", "startIndex": r, "endIndex": r+1}, "properties": {"pixelSize": 28}, "fields": "pixelSize"}})
    reqs.append({"repeatCell": {
        "range": grid(cs, r, r+1, 0, 9),
        "cell": {"userEnteredFormat": {
            "backgroundColor": rgb(bg),
            "textFormat": {"foregroundColor": rgb("#1E293B"), "fontFamily": "Roboto", "fontSize": 9},
            "verticalAlignment": "MIDDLE", "wrapStrategy": "WRAP",
        }},
        "fields": "userEnteredFormat.backgroundColor,userEnteredFormat.textFormat,userEnteredFormat.verticalAlignment,userEnteredFormat.wrapStrategy",
    }})
    # Center #, Rank, Vol 1, Vol 2, Staff, Status, Added On
    for c0, c1 in [(0, 2), (3, 7), (8, 9)]:
        reqs.append({"repeatCell": {"range": grid(cs, r, r+1, c0, c1), "cell": {"userEnteredFormat": {"horizontalAlignment": "CENTER"}}, "fields": "userEnteredFormat.horizontalAlignment"}})
    # Bold Case Study name (col 2)
    reqs.append({"repeatCell": {"range": grid(cs, r, r+1, 2, 3), "cell": {"userEnteredFormat": {"horizontalAlignment": "LEFT", "textFormat": {"bold": True, "foregroundColor": rgb("#0F172A"), "fontFamily": "Roboto", "fontSize": 9}}}, "fields": "userEnteredFormat.horizontalAlignment,userEnteredFormat.textFormat"}})

# Style category banner rows (merged A:I, dark slate navy #1E293B, yellow bold text!)
for r in cat_rows:
    reqs.append({"updateDimensionProperties": {"range": {"sheetId": cs, "dimension": "ROWS", "startIndex": r, "endIndex": r+1}, "properties": {"pixelSize": 30}, "fields": "pixelSize"}})
    reqs.append({"mergeCells": {"range": grid(cs, r, r+1, 0, 9), "mergeType": "MERGE_ALL"}})
    reqs.append({"repeatCell": {
        "range": grid(cs, r, r+1, 0, 9),
        "cell": {"userEnteredFormat": {
            "backgroundColor": rgb("#1E293B"),
            "textFormat": {"foregroundColor": rgb("#FDE047"), "bold": True, "fontFamily": "Roboto", "fontSize": 10},
            "horizontalAlignment": "LEFT", "verticalAlignment": "MIDDLE",
        }},
        "fields": "userEnteredFormat",
    }})

# Add Paused conditional formatting + Status dropdown on Case Studies
for val, bg, fg in [("Done", "#DCFCE7", "#15803D"), ("Paused", "#FEF3C7", "#B45309"), ("In Progress", "#DBEAFE", "#1D4ED8"), ("Planned", "#F1F5F9", "#475569")]:
    reqs.append({"addConditionalFormatRule": {"rule": {
        "ranges": [grid(cs, 1, nr, 6, 7)],
        "booleanRule": {"condition": {"type": "TEXT_EQ", "values": [{"userEnteredValue": val}]},
                        "format": {"backgroundColor": rgb(bg), "textFormat": {"foregroundColor": rgb(fg), "bold": True}}},
    }, "index": 0}})
reqs.append({"setDataValidation": {
    "range": grid(cs, 1, nr, 6, 7),
    "rule": {"condition": {"type": "ONE_OF_LIST", "values": [{"userEnteredValue": v} for v in ["Done", "In Progress", "Paused", "Planned"]]}, "showCustomUi": True, "strict": False},
}})

# Crisp borders on Case Studies
b = {"style": "SOLID", "color": rgb("#CBD5E1")}
reqs.append({"updateBorders": {"range": grid(cs, 0, nr, 0, 9), "top": b, "bottom": b, "left": b, "right": b, "innerHorizontal": b, "innerVertical": b}})

# Spacious column widths on Case Studies
for ci, px in enumerate([44, 52, 300, 62, 62, 62, 95, 250, 128]):
    reqs.append({"updateDimensionProperties": {"range": {"sheetId": cs, "dimension": "COLUMNS", "startIndex": ci, "endIndex": ci+1}, "properties": {"pixelSize": px}, "fields": "pixelSize"}})

Path("engine/state/_polish_sheet.json").write_text(json.dumps({"requests": reqs}, ensure_ascii=False), encoding="utf-8")
run(f'gsheets mutate raw-batch {SID} -f "engine/state/_polish_sheet.json"')
print(f"Applied {len(reqs)} link & Case Studies polish requests!")
