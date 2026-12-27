import json, subprocess
from pathlib import Path

SID = "1xuh09LYh2aAujbwUbKl9THtWlonRdUy7eJOEFJuChrk"
STATE = Path("engine/state")

new_hdr = [["Slides Link", "GitHub Repos / Notes", "Docs / Articles", "Videos / Books"]]
acid_row = [[
    '=HYPERLINK("https://docs.google.com/presentation/d/1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs/present","Open Deck (26 Slides) ↗")',
    '=HYPERLINK("https://github.com/donnemartin/system-design-primer#acid","System Design Primer ↗")',
    '=HYPERLINK("https://www.postgresql.org/docs/current/transaction-iso.html","Postgres 17 Isolation ↗")',
    '=HYPERLINK("https://dataintensive.net/","DDIA Ch. 7 ↗")',
]]

ext_rows = [
    ["Pillar / Category", "Sub-Topic", "Resource Title", "Type", "Link", "Notes"],
    ["1. Fundamentals", "Database", "PostgreSQL 17: Transaction Isolation (Ch. 13.2)", "Docs", '=HYPERLINK("https://www.postgresql.org/docs/current/transaction-iso.html","Open Docs ↗")', "Official isolation levels, MVCC & SSI guide"],
    ["1. Fundamentals", "Database", "MySQL 8.4: InnoDB Locking & Transaction Model", "Docs", '=HYPERLINK("https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-transaction-model.html","Open Docs ↗")', "Gap locks, next-key locks & RR default"],
    ["1. Fundamentals", "Database", "Designing Data-Intensive Applications (Ch. 7)", "Book", '=HYPERLINK("https://dataintensive.net/","Open Site ↗")', "Gold standard chapter on ACID & anomalies"],
    ["1. Fundamentals", "System Design", "The System Design Primer (donnemartin)", "GitHub Repo", '=HYPERLINK("https://github.com/donnemartin/system-design-primer","Open GitHub ↗")', "Most starred system design GitHub guide"],
    ["1. Fundamentals", "System Design", "Awesome System Design Resources (ashishps1)", "GitHub Repo", '=HYPERLINK("https://github.com/ashishps1/awesome-system-design-resources","Open GitHub ↗")', "Curated concepts, trade-offs & case studies"],
    ["1. Fundamentals", "System Design", "ByteByteGo System Design 101", "GitHub Repo", '=HYPERLINK("https://github.com/ByteByteGoHq/system-design-101","Open GitHub ↗")', "Visual explanations of core system topics"],
    ["1. Fundamentals", "System Design", "Awesome Scalability (binhnguyennus)", "GitHub Repo", '=HYPERLINK("https://github.com/binhnguyennus/awesome-scalability","Open GitHub ↗")', "Real-world architecture blogs & engineering notes"],
    ["2. HLD", "Case Studies", "System Design Interview Guide (karanpratapsingh)", "GitHub Repo", '=HYPERLINK("https://github.com/karanpratapsingh/system-design","Open GitHub ↗")', "Free full course covering core building blocks & HLD"],
    ["2. HLD", "Case Studies", "Hello Interview System Design in a Hurry", "Article", '=HYPERLINK("https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction","Open Guide ↗")', "Practical staff-level interview patterns & trade-offs"],
    ["1. Fundamentals", "Architecture", "High Scalability Archive", "Article", '=HYPERLINK("https://highscalability.com/","Open Site ↗")', "Classic real-world production architectures"],
    ["1. Fundamentals", "Networking", "Beej Guide to Network Programming", "Book", '=HYPERLINK("https://beej.us/guide/bgnet/","Open Guide ↗")', "Clear beginner guide to sockets, TCP & UDP"],
]

ops = [
    {"op": "write", "range": "'1. Fundamentals'!H1:K1", "data": new_hdr},
    {"op": "write", "range": "'2. HLD'!H1:K1", "data": new_hdr},
    {"op": "write", "range": "'4. Projects'!H1:K1", "data": new_hdr},
    {"op": "write", "range": "'1. Fundamentals'!H94:K94", "data": acid_row},
    {"op": "write", "range": "'External Resources'!A1", "data": ext_rows},
]
(STATE / "_res_ops.json").write_text(json.dumps(ops, ensure_ascii=False), encoding="utf-8")

def rgb(hx):
    hx = hx.lstrip("#")
    return {"red": int(hx[0:2],16)/255.0, "green": int(hx[2:4],16)/255.0, "blue": int(hx[4:6],16)/255.0}
def grid(sid, r0, r1, c0, c1):
    return {"sheetId": sid, "startRowIndex": r0, "endRowIndex": r1, "startColumnIndex": c0, "endColumnIndex": c1}

reqs = []
def fmt(sid, r0, r1, c0, c1, bg=None, fg="#FFFFFF", bold=True, fs=10, align="CENTER"):
    cf = {"verticalAlignment": "MIDDLE", "horizontalAlignment": align, "wrapStrategy": "WRAP",
          "textFormat": {"fontFamily": "Roboto", "fontSize": fs, "bold": bold, "foregroundColor": rgb(fg)}}
    fields = ["userEnteredFormat.verticalAlignment","userEnteredFormat.horizontalAlignment","userEnteredFormat.wrapStrategy","userEnteredFormat.textFormat"]
    if bg:
        cf["backgroundColor"] = rgb(bg); fields.append("userEnteredFormat.backgroundColor")
    reqs.append({"repeatCell": {"range": grid(sid,r0,r1,c0,c1), "cell": {"userEnteredFormat": cf}, "fields": ",".join(fields)}})

def col_w(sid, c, px):
    reqs.append({"updateDimensionProperties": {"range": {"sheetId": sid, "dimension": "COLUMNS", "startIndex": c, "endIndex": c+1}, "properties": {"pixelSize": px}, "fields": "pixelSize"}})

def borders(sid, r0, r1, c0, c1):
    b = {"style": "SOLID", "color": rgb("#CBD5E1")}
    reqs.append({"updateBorders": {"range": grid(sid,r0,r1,c0,c1), "top": b, "bottom": b, "left": b, "right": b, "innerHorizontal": b, "innerVertical": b}})

for sid, nrows in [(1611281987, 228), (1012203717, 87), (356172344, 2)]:
    fmt(sid, 0, 1, 7, 8, bg="#0F766E")
    fmt(sid, 0, 1, 8, 9, bg="#1E293B")
    fmt(sid, 0, 1, 9, 10, bg="#3730A3")
    fmt(sid, 0, 1, 10, 11, bg="#B45309")
    fmt(sid, 1, nrows, 7, 11, bg=None, fg="#1D4ED8", bold=False, fs=9, align="CENTER")
    for ci, px in [(7, 175), (8, 190), (9, 195), (10, 145)]:
        col_w(sid, ci, px)
    borders(sid, 0, nrows, 7, 11)
    reqs.append({"setBasicFilter": {"filter": {"range": grid(sid, 0, nrows, 0, 11)}}})

er = 715009354
nr = len(ext_rows)
reqs.append({"updateSheetProperties": {"properties": {"sheetId": er, "tabColor": rgb("#3730A3"), "gridProperties": {"frozenRowCount": 1}}, "fields": "tabColor,gridProperties.frozenRowCount"}})
fmt(er, 0, 1, 0, 6, bg="#3730A3")
fmt(er, 1, nr, 0, 6, bg="#FFFFFF", fg="#1E293B", bold=False, fs=9, align="LEFT")
fmt(er, 1, nr, 3, 5, bg="#FFFFFF", fg="#1E293B", bold=True, fs=9, align="CENTER")
for ci, px in enumerate([145, 130, 320, 110, 130, 310]):
    col_w(er, ci, px)
borders(er, 0, nr, 0, 6)
reqs.append({"setBasicFilter": {"filter": {"range": grid(er, 0, nr, 0, 6)}}})
reqs.append({"setDataValidation": {"range": grid(er, 1, 200, 3, 4), "rule": {"condition": {"type": "ONE_OF_LIST", "values": [{"userEnteredValue": v} for v in ["GitHub Repo","Docs","Article","Video","Book","Course"]]}, "showCustomUi": True, "strict": False}}})
for val, bg, fg in [("GitHub Repo","#E0F2FE","#0369A1"),("Docs","#DCFCE7","#15803D"),("Book","#FEF3C7","#B45309"),("Article","#F3E8FF","#6D28D9"),("Video","#FFE4E6","#BE123C")]:
    reqs.append({"addConditionalFormatRule": {"rule": {"ranges": [grid(er, 1, 200, 3, 4)], "booleanRule": {"condition": {"type": "TEXT_EQ", "values": [{"userEnteredValue": val}]}, "format": {"backgroundColor": rgb(bg), "textFormat": {"foregroundColor": rgb(fg), "bold": True}}}}, "index": 0}})

(STATE / "_res_fmt.json").write_text(json.dumps({"requests": reqs}, ensure_ascii=False), encoding="utf-8")

for cmd in [
    f'gsheets mutate batch {SID} -f "engine/state/_res_ops.json"',
    f'gsheets mutate raw-batch {SID} -f "engine/state/_res_fmt.json"',
]:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(cmd, "-> rc", res.returncode, res.stdout.strip(), res.stderr.strip()[:400])
    if res.returncode != 0:
        raise SystemExit(res.returncode)
print("SUCCESS!")
