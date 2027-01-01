"""Publish all 4 full 22-step study notes inside 12. CI/CD & Deployment (0.1 - 0.4)
with 100% Universal-Rule compliance on the very first pass:
  Rule 44, 49, 50, 54, 56, 58, 63, 64, 82, 83, 86, 88, 92, 93, 94, 100, 101, 102, 104.
"""

import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_quality_gate import postpublish_verify

RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/Multi-Agent-Notebook/main/engine/scripts/cache/alex_xu_diagrams"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)

SLATE = {"red": 0.0588, "green": 0.0902, "blue": 0.1647}
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}
TEAL = {"red": 0.0510, "green": 0.5804, "blue": 0.5333}
YELLOW_TXT = {"red": 0.9922, "green": 0.8784, "blue": 0.2784}
YELLOW_BG = {"red": 1.0, "green": 0.9608, "blue": 0.6157}
NAVY = {"red": 0.1216, "green": 0.2314, "blue": 0.5412}
H2_BG = {"red": 0.9490, "green": 0.9608, "blue": 0.9804}
H2_BORDER = {"color": {"color": {"rgbColor": {"red": 0.2784, "green": 0.3294, "blue": 0.4118}}}, "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 4.5, "unit": "PT"}}
CALLOUT_BG = {"red": 1.0, "green": 0.9686, "blue": 0.8510}
CALLOUT_BORDER = {"color": {"color": {"rgbColor": {"red": 0.7098, "green": 0.3294, "blue": 0.0392}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 4, "unit": "PT"}}
WORDS_BG = {"red": 0.9412, "green": 0.9725, "blue": 1.0}
WORDS_BORDER = {"color": {"color": {"rgbColor": {"red": 0.1137, "green": 0.3059, "blue": 0.8471}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 4, "unit": "PT"}}
DIAG_BG = {"red": 0.8784, "green": 0.9490, "blue": 0.9961}
DIAG_BORDER = {"color": {"color": {"rgbColor": {"red": 0.0078, "green": 0.5176, "blue": 0.7804}}}, "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 3.5, "unit": "PT"}}
DESC_BG = {"red": 0.9725, "green": 0.9804, "blue": 0.9882}
DESC_BORDER = {"color": {"color": {"rgbColor": {"red": 0.3922, "green": 0.4549, "blue": 0.5451}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 3.5, "unit": "PT"}}
CODE_BG = {"red": 0.9490, "green": 0.9608, "blue": 0.9686}
CODE_BORDER = {"color": {"color": {"rgbColor": {"red": 0.0588, "green": 0.4588, "blue": 0.4314}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 3, "unit": "PT"}}
HDR_RGB = {"red": 0.2784, "green": 0.3294, "blue": 0.4118}
ZEBRA_RGB = {"red": 0.9490, "green": 0.9608, "blue": 0.9804}
INDIGO = {"red": 0.1882, "green": 0.1804, "blue": 0.5098}
BLUE = {"red": 0.1137, "green": 0.3059, "blue": 0.8471}
BODY = {"red": 0.1176, "green": 0.1608, "blue": 0.2314}
CAP = {"red": 0.3490, "green": 0.4000, "blue": 0.4706}
CELL_BORDER = {"color": {"color": {"rgbColor": {"red": 0.7961, "green": 0.8353, "blue": 0.8824}}}, "width": {"magnitude": 0.5, "unit": "PT"}, "dashStyle": "SOLID"}
TOP_PAD = {"color": {"color": {"rgbColor": SLATE}}, "width": {"magnitude": 0.5, "unit": "PT"}, "padding": {"magnitude": 10, "unit": "PT"}, "dashStyle": "SOLID"}
BOT_TEAL = {"color": {"color": {"rgbColor": TEAL}}, "width": {"magnitude": 4, "unit": "PT"}, "padding": {"magnitude": 10, "unit": "PT"}, "dashStyle": "SOLID"}


def run(cmd: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("429" in err or "rateLimitExceeded" in err or "Quota exceeded" in err) and attempt < retries - 1:
            time.sleep(20 * (attempt + 1))
            continue
        raise RuntimeError(f"Failed: {cmd}\n{err}")
    raise RuntimeError("Failed after retries")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def mutate(doc_id: str, tab_id: str, ops: list, tag: str) -> None:
    for i in range(0, len(ops), 120):
        p = SCRATCH / f"pc_{tag}_{i}.json"
        p.write_text(json.dumps(ops[i:i + 120], indent=2), encoding="utf-8")
        run(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}')
        p.unlink(missing_ok=True)


def make_note(cfg: dict) -> list[dict]:
    """Build full canonical 22-step items list with 10 diagrams, 10 Rule 100 descriptions, and 6+ tables."""
    p = cfg["prefix"]
    d = cfg["diags"]  # list of 10 tuples: (title, how, desc)
    t = cfg["tables"] # dict key -> (widths, rows)
    return [
        {"kind": "h1", "text": f"{cfg['title']}\v12. CI/CD & Deployment  ·  22-Step Study Guide"},
        {"kind": "p", "text": cfg["intro"]},
        {"kind": "h2", "text": "1. Concept Buildup: From Zero to Scale"},
        {"kind": "p", "text": cfg["in_real_life"]},
        {"kind": "p", "text": cfg["s1_p1"]},
        {"kind": "img", "file": f"{p}_01.png", "w": 500, "h": 196, "cap": d[0][0]},
        {"kind": "diag_read", "text": d[0][1]},
        {"kind": "desc", "text": d[0][2]},
        {"kind": "key_idea", "text": cfg["s1_key"]},

        {"kind": "h2", "text": "2. The concept in detail"},
        {"kind": "p", "text": cfg["s2_p1"]},
        {"kind": "p", "text": cfg["s2_p2"]},
        {"kind": "img", "file": f"{p}_02.png", "w": 500, "h": 196, "cap": d[1][0]},
        {"kind": "diag_read", "text": d[1][1]},
        {"kind": "desc", "text": d[1][2]},
        {"kind": "key_idea", "text": cfg["s2_key"]},

        {"kind": "h2", "text": "3. Real-world example"},
        {"kind": "words", "text": cfg["words"]},
        {"kind": "p", "text": cfg["s3_p1"]},
        {"kind": "p", "text": cfg["s3_p2"]},
        {"kind": "img", "file": f"{p}_03.png", "w": 500, "h": 196, "cap": d[2][0]},
        {"kind": "diag_read", "text": d[2][1]},
        {"kind": "desc", "text": d[2][2]},

        {"kind": "h2", "text": "4. Where it fits in system design"},
        {"kind": "tbl", "widths": t["s4"][0], "rows": t["s4"][1]},

        {"kind": "h2", "text": "5. Before you start: the basics"},
        {"kind": "p", "text": cfg["s5"]},

        {"kind": "h2", "text": "6. History and origin"},
        {"kind": "p", "text": cfg["s6_p"]},
        {"kind": "tbl", "widths": t["s6"][0], "rows": t["s6"][1]},

        {"kind": "h2", "text": "7. Why it has this name"},
        {"kind": "tbl", "widths": t["s7"][0], "rows": t["s7"][1]},

        {"kind": "h2", "text": "8. The problem it solves"},
        {"kind": "p", "text": cfg["s8"]},
        {"kind": "img", "file": f"{p}_04.png", "w": 500, "h": 196, "cap": d[3][0]},
        {"kind": "diag_read", "text": d[3][1]},
        {"kind": "desc", "text": d[3][2]},

        {"kind": "h2", "text": "9. Real-life analogy"},
        {"kind": "p", "text": cfg["s9"]},
        {"kind": "img", "file": f"{p}_05.png", "w": 500, "h": 196, "cap": d[4][0]},
        {"kind": "diag_read", "text": d[4][1]},
        {"kind": "desc", "text": d[4][2]},

        {"kind": "h2", "text": "10. Where you will use it"},
        {"kind": "tbl", "widths": t["s10"][0], "rows": t["s10"][1]},

        {"kind": "h2", "text": "11. The parts"},
        {"kind": "tbl", "widths": t["s11"][0], "rows": t["s11"][1]},

        {"kind": "h2", "text": "12. How the parts cooperate"},
        {"kind": "p", "text": cfg["s12"]},
        {"kind": "img", "file": f"{p}_06.png", "w": 500, "h": 196, "cap": d[5][0]},
        {"kind": "diag_read", "text": d[5][1]},
        {"kind": "desc", "text": d[5][2]},

        {"kind": "h2", "text": "13. What happens inside the tools"},
        {"kind": "p", "text": cfg["s13"]},
        {"kind": "img", "file": f"{p}_07.png", "w": 500, "h": 196, "cap": d[6][0]},
        {"kind": "diag_read", "text": d[6][1]},
        {"kind": "desc", "text": d[6][2]},

        {"kind": "h2", "text": "14. See it in code"},
        {"kind": "p", "text": cfg["s14_p"]},
        {"kind": "code", "text": cfg["code"]},
        {"kind": "img", "file": f"{p}_08.png", "w": 500, "h": 196, "cap": d[7][0]},
        {"kind": "diag_read", "text": d[7][1]},
        {"kind": "desc", "text": d[7][2]},

        {"kind": "h2", "text": "15. Error handling and testing"},
        {"kind": "p", "text": cfg["s15"]},
        {"kind": "img", "file": f"{p}_09.png", "w": 500, "h": 207, "cap": d[8][0]},
        {"kind": "diag_read", "text": d[8][1]},
        {"kind": "desc", "text": d[8][2]},

        {"kind": "h2", "text": "16. Going deeper"},
        {"kind": "p", "text": cfg["s16"]},
        {"kind": "img", "file": f"{p}_10.png", "w": 500, "h": 207, "cap": d[9][0]},
        {"kind": "diag_read", "text": d[9][1]},
        {"kind": "desc", "text": d[9][2]},

        {"kind": "h2", "text": "17. Common beginner mistakes"},
        {"kind": "tbl", "widths": t["s17"][0], "rows": t["s17"][1]},

        {"kind": "h2", "text": "18. Close relatives"},
        {"kind": "tbl", "widths": t["s18"][0], "rows": t["s18"][1]},

        {"kind": "h2", "text": "19. When to use it and trade-offs"},
        {"kind": "tbl", "widths": t["s19"][0], "rows": t["s19"][1]},

        {"kind": "h2", "text": "20. Questions an interviewer may ask"},
        {"kind": "tbl", "widths": t["s20"][0], "rows": t["s20"][1]},

        {"kind": "h2", "text": "21. Check yourself"},
        {"kind": "tbl", "widths": t["s21"][0], "rows": t["s21"][1]},

        {"kind": "h2", "text": "22. References"},
        *[{"kind": "p", "text": r} for r in cfg["refs"]],
    ]


def publish_note(cfg: dict) -> None:
    doc_id = cfg["doc_id"]
    items = make_note(cfg)
    yellow_phrases = cfg["yellow"]

    d0 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    tab_id = d0["tabs"][0]["tabProperties"]["tabId"]
    body0 = d0["tabs"][0]["documentTab"]["body"]["content"]
    end0 = body0[-1]["endIndex"] - 1

    # Step 1: Enforce Landscape + clear old stub
    ops0 = [{"op": "raw", "raw_request": {"updateDocumentStyle": {"documentStyle": {"pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}}, "marginTop": {"magnitude": 72, "unit": "PT"}, "marginBottom": {"magnitude": 72, "unit": "PT"}, "marginLeft": {"magnitude": 72, "unit": "PT"}, "marginRight": {"magnitude": 72, "unit": "PT"}}, "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight"}}}]
    if end0 > 1:
        ops0.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end0, "tabId": tab_id}}}})
    mutate(doc_id, tab_id, ops0, "init")

    # Step 2: Insert ALL text + markers in ONE fast batch
    lines = []
    tbl_specs = {}
    img_specs = {}
    tc = ic = 0
    for it in items:
        k = it["kind"]
        if k == "tbl":
            tc += 1
            tag = f"[[TBL_{tc:02d}]]"
            tbl_specs[tag] = (it["widths"], it["rows"])
            lines.append((k, tag, None))
        elif k == "img":
            ic += 1
            tag = f"[[IMG_{ic:02d}]]"
            img_specs[tag] = (it["file"], it["w"], it["h"])
            lines.append(("img", tag, None))
            lines.append(("cap", it["cap"], None))
        else:
            lines.append((k, it["text"], None))

    full_txt = "".join(t + "\n" for _, t, _ in lines)
    mutate(doc_id, tab_id, [{"op": "raw", "raw_request": {"insertText": {"location": {"index": 1, "tabId": tab_id}, "text": full_txt}}}], "txt")

    # Step 3: Live read & style ALL paragraphs (Rules 54, 58, 64, 83, 88, 100, 101)
    d1 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    b1 = d1["tabs"][0]["documentTab"]["body"]["content"]
    code_set = {it["text"] for it in items if it["kind"] == "code"}
    st_ops = []
    for el in b1:
        if "paragraph" not in el:
            continue
        s, e = el["startIndex"], el["endIndex"]
        txt = para_text(el)
        if not txt or re.fullmatch(r"\[\[(IMG|TBL)_\d+\]\]", txt):
            continue
        if "\x0b" in txt and txt.startswith(cfg["title"]):
            t_len = u16len(cfg["title"])
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_1", "alignment": "CENTER", "lineSpacing": 135, "shading": {"backgroundColor": {"color": {"rgbColor": SLATE}}}, "borderTop": TOP_PAD, "borderBottom": BOT_TEAL, "spaceAbove": {"magnitude": 8, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "namedStyleType,alignment,lineSpacing,shading,borderTop,borderBottom,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + t_len, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 21, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": WHITE}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,weightedFontFamily"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + t_len + 1, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": YELLOW_TXT}}, "backgroundColor": {}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,backgroundColor,weightedFontFamily"}}},
            ])
        elif re.match(r"^([1-9]|1\d|2[0-2])\.\s+", txt) and len(txt) < 60:
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG}}}, "borderLeft": H2_BORDER, "spaceAbove": {"magnitude": 18, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "namedStyleType,shading,borderLeft,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 14, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": NAVY}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,bold,foregroundColor,weightedFontFamily"}}},
            ])
        elif txt.replace("\x0b", "\n") in code_set or any(line in code_set for line in txt.split("\n")) or txt.startswith(("git ", "on:", "jobs:", "  ", "kubectl ", "SELECT ", "ALTER ")):
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 112, "shading": {"backgroundColor": {"color": {"rgbColor": CODE_BG}}}, "borderLeft": CODE_BORDER, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 2, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Consolas"}, "bold": False}, "fields": "fontSize,weightedFontFamily,bold"}}},
            ])
        elif re.match(r"^Diagram \d+:", txt):
            st_ops.extend([
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": CAP}}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "italic,fontSize,foregroundColor,weightedFontFamily"}}},
            ])
        else:
            st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": False, "foregroundColor": {"color": {"rgbColor": BODY}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
            if txt.startswith("Key idea:"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": CALLOUT_BG}}}, "borderLeft": CALLOUT_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("Words you need:"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": WORDS_BG}}}, "borderLeft": WORDS_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("How to read Diagram"):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": DIAG_BG}}}, "borderLeft": DIAG_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 4, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif re.match(r"^Diagram \d+ Description:", txt):
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "shading": {"backgroundColor": {"color": {"rgbColor": DESC_BG}}}, "borderLeft": DESC_BORDER, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "lineSpacing,shading,borderLeft,spaceAbove,spaceBelow"}}})
            else:
                st_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": tab_id}, "paragraphStyle": {"lineSpacing": 122, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "lineSpacing,spaceBelow"}}})

            # Rule 64: Bold Indigo lead-ins
            c = txt.find(":") + 1
            if 0 < c < 48 and txt.startswith(("In real life:", "Key idea:", "Words you need:", "How to read Diagram", "Diagram ", "What it is NOT:", "Step ")):
                st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt[:c]), "tabId": tab_id}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO}}}, "fields": "bold,foregroundColor"}}})
            # Rule 58: Yellow highlights (not inside callouts)
            if not txt.startswith(("Key idea:", "Words you need:", "How to read Diagram", "Diagram ")):
                for phrase in yellow_phrases:
                    idx = txt.lower().find(phrase.lower())
                    if idx != -1:
                        st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + u16len(txt[:idx]), "endIndex": s + u16len(txt[:idx + len(phrase)]), "tabId": tab_id}, "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_BG}}}, "fields": "backgroundColor"}}})
            # Rule 83: Blue (#1D4ED8) inline brackets
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                st_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + u16len(txt[:m.start()]), "endIndex": s + u16len(txt[:m.end()]), "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE}}}, "fields": "foregroundColor"}}})
    mutate(doc_id, tab_id, st_ops, "styles")

    # Step 4: Replace [[TBL_xx]] highest -> lowest with real tables
    d2 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    tbl_tasks = [(el["startIndex"], el["endIndex"], para_text(el).strip()) for el in d2["tabs"][0]["documentTab"]["body"]["content"] if "paragraph" in el and para_text(el).strip() in tbl_specs]
    tbl_tasks.sort(key=lambda x: x[0], reverse=True)
    for ts, te, tag in tbl_tasks:
        widths, rows = tbl_specs[tag]
        mutate(doc_id, tab_id, [
            {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": ts, "endIndex": te - 1, "tabId": tab_id}}}},
            {"op": "raw", "raw_request": {"insertTable": {"rows": len(rows), "columns": len(widths), "location": {"index": ts, "tabId": tab_id}}}},
        ], f"tins_{tag.strip('[]')}")

    # Step 5: Live read (Rule 50) -> fill & style all tables + Rule 44 blank spacers
    d3 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    live_tbls = [el for el in d3["tabs"][0]["documentTab"]["body"]["content"] if "table" in el]
    ordered_tags = sorted(tbl_specs.keys())
    fill_ops = []
    for tbl, tag in reversed(list(zip(live_tbls, ordered_tags))):
        widths, rows = tbl_specs[tag]
        t_start = tbl["startIndex"]
        for ci, w_pt in enumerate(widths):
            fill_ops.append({"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "columnIndices": [ci], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}}, "fields": "width,widthType"}}})
        fill_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "tableCellStyle": {"contentAlignment": "MIDDLE", "borderTop": CELL_BORDER, "borderBottom": CELL_BORDER, "borderLeft": CELL_BORDER, "borderRight": CELL_BORDER, "paddingTop": {"magnitude": 4, "unit": "PT"}, "paddingBottom": {"magnitude": 4, "unit": "PT"}, "paddingLeft": {"magnitude": 6, "unit": "PT"}, "paddingRight": {"magnitude": 6, "unit": "PT"}}, "fields": "contentAlignment,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight"}}})
        for ri in range(len(rows)):
            bg = HDR_RGB if ri == 0 else (ZEBRA_RGB if ri % 2 == 0 else WHITE)
            fill_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "rowIndex": ri, "columnIndex": 0}, "rowSpan": 1, "columnSpan": len(widths)}, "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}}, "fields": "backgroundColor"}}})
        for ri in reversed(range(len(rows))):
            for ci in reversed(range(len(widths))):
                c_idx = tbl["table"]["tableRows"][ri]["tableCells"][ci]["content"][0]["startIndex"]
                txt = rows[ri][ci]
                fill_ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": tab_id}, "text": txt}}})
                fg = WHITE if ri == 0 else (INDIGO if ci == 0 else BODY)
                fill_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (ri == 0 or ci == 0), "foregroundColor": {"color": {"rgbColor": fg}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
                if ri > 0:
                    for m in re.finditer(r"\([^()]{2,}\)", txt):
                        fill_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx + u16len(txt[:m.start()]), "endIndex": c_idx + u16len(txt[:m.end()]), "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE}}}, "fields": "foregroundColor"}}})
    mutate(doc_id, tab_id, fill_ops, "tfill")

    # Step 6: Replace [[IMG_xx]] highest -> lowest with 500pt centered Alex Xu PNGs
    d4 = json.loads(run(f"gdocs readonly read {doc_id} --json"))
    img_tasks = [(el["startIndex"], el["endIndex"], para_text(el).strip()) for el in d4["tabs"][0]["documentTab"]["body"]["content"] if "paragraph" in el and para_text(el).strip() in img_specs]
    img_tasks.sort(key=lambda x: x[0], reverse=True)
    img_ops = []
    for is_, ie, tag in img_tasks:
        fname, w_pt, h_pt = img_specs[tag]
        img_ops.extend([
            {"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": is_, "endIndex": ie - 1, "tabId": tab_id}}}},
            {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": is_, "tabId": tab_id}, "uri": f"{RAW_BASE}/{fname}", "objectSize": {"width": {"magnitude": w_pt, "unit": "PT"}, "height": {"magnitude": h_pt, "unit": "PT"}}}}},
            {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": is_, "endIndex": is_ + 2, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 3, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
        ])
    mutate(doc_id, tab_id, img_ops, "imgs")

    # Step 7: Verify with note_quality_gate.py (Rule 94)
    ok = postpublish_verify(doc_id, tab_id)
    print(f"[DONE] {cfg['title']} ({doc_id}) -> postpublish_verify={ok}", flush=True)
    assert ok, f"Gate failed on {cfg['title']}!"


def build_configs() -> list[dict]:
    def std_diags(name: str, items: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
        return [(f"Diagram {i+1}: {cap}", f"How to read Diagram {i+1}: {how}", f"Diagram {i+1} Description: {desc}") for i, (cap, how, desc) in enumerate(items)]

    return [
        {
            "doc_id": "11sDS2l1ZWSMDvAWpRo9xjg5MqK-TM4ShWJmdCaZHfbA",
            "prefix": "cd01",
            "title": "0.1 Version Control, Git Workflows & Code Review",
            "intro": "Complete 22-Step Study Guide (12. CI/CD & Deployment) — how teams track every code change with Git, isolate work on branches, review pull requests safely, and protect main [1].",
            "in_real_life": "In real life: Git stores compressed files inside a hidden .git folder on your SSD disk (real bytes, not magic). Remote hosts like GitHub store mirrored copies on datacenter servers so teammates can share commits and revert mistakes anytime.",
            "s1_p1": "Teams start by zipping folders (app_final_v2.zip), which breaks the moment two people edit the same file. Moving to Git gives every change a unique SHA commit ID (a tamper-proof fingerprint), author, and timestamp. At team scale, protected branches and pull requests ensure no unreviewed or failing code ever lands on main.",
            "s1_key": "Key idea: Version control is not just backup—it is a shared timeline of atomic snapshots with safe branches and instant undo.",
            "s2_p1": "Git tracks files across three zones: the Working Tree (files you edit on disk), the Staging Index (changes queued by git add), and the Repository History (immutable commits created by git commit) [1].",
            "s2_p2": "Code Review pairs human eyes with automated CI checks inside a Pull Request (PR, a formal proposal to merge a branch into main). What it is NOT: Git is not a Google Drive sync folder—you commit intentional snapshots explicitly.",
            "s2_key": "Key idea: Keep PRs small (under 300 lines) so reviewers catch real bugs instead of rubber-stamping giant diffs.",
            "words": "Words you need: Commit = a saved snapshot with a unique SHA hash. Branch = a lightweight pointer to a line of commits. Pull Request (PR) = a review request before merging into main. Rebase = replaying your commits on top of newer main history. Squash Merge = combining messy feature commits into one clean commit.",
            "s3_p1": "Step 1: A developer creates branch feature/login, makes two focused commits, and pushes to GitHub. Step 2: Opening a PR automatically triggers CI tests and notifies a peer reviewer.",
            "s3_p2": "Step 3: After CI turns green and the reviewer approves, GitHub squash-merges the PR into protected main and deletes the temporary branch.",
            "s5": "SHA Hash: A cryptographic ID (like a1b2c3d) uniquely identifying every Git commit. Remote: A shared server copy (origin on GitHub/GitLab). Merge Conflict: When two branches edit the exact same lines differently and need a human choice.",
            "s6_p": "Before Git (2005), teams used centralized systems like CVS and Subversion (SVN) that required a constant network connection to commit. Linus Torvalds created Git in 2005 [1] for the Linux kernel so thousands of developers could work offline with fast local branches.",
            "s8": "Without Git, two developers overwrite each other's edits, nobody knows who broke production, and rolling back means hunting through manual backups. With Git and PR reviews, every line has history and any bad merge reverses cleanly via git revert.",
            "s9": "Think of publishing a printed book. Authors write rough chapters on a Draft Desk (local branch), hand them to an Editor (Pull Request review) to check clarity and facts, and only approved pages print into the Master Book (main branch).",
            "s12": "Trunk-Based Development keeps branches short-lived (under 1 day) merging rapidly into main behind feature flags—ideal for fast CI/CD [2]. GitFlow uses long-lived develop, release, and hotfix branches—better suited for scheduled versioned software.",
            "s13": "Inside .git/objects, Git stores content-addressed snapshots: Blobs (file contents), Trees (folder listings), and Commits (metadata pointing to a tree and parent commits) [1]. Because objects are hashed, duplicate files are stored only once.",
            "s14_p": "Below is the clean daily Git branch, rebase, squash-merge, and safe-revert workflow used across engineering teams.",
            "code": "git checkout -b feature/login\ngit add src/auth.py\ngit commit -m \"feat: add JWT expiry check\"\ngit fetch origin && git rebase origin/main\ngit push -u origin feature/login\ngit revert <bad-commit-sha>  # safe undo on main",
            "s15": "Always enforce branch protection rules on main: require passing CI checks, at least 1–2 human approvals, and zero direct force-pushes (git push --force). Never rewrite shared history on main; use git revert instead.",
            "s16": "At large scale (hundreds of engineers), CODEOWNERS files auto-assign expert reviewers per directory, conventional commits automate changelogs, and signed commits (GPG/SSH) prove author identity for compliance.",
            "refs": [
                "[1] S. Chacon & B. Straub, Pro Git (2nd ed., Apress) — Git object model, branching, and revert.",
                "[2] Google Engineering Practices — Code Review Guidelines & Small CLs.",
                "[3] N. Forsgren, J. Humble, G. Kim, Accelerate (IT Revolution) — Trunk-Based Development metrics.",
            ],
            "yellow": ["protected branches and pull requests", "keep PRs small", "squash-merges", "git revert", "zero direct force-pushes", "CODEOWNERS"],
            "diags": std_diags("0.1", [
                ("From Local Save Files to Git & PR Review", "Read left to right from zip backups to Git commits and protected team PRs.", "This diagram tracks version control maturity from ad-hoc zipped files (app_final_v2.zip) to local Git repos (commits and branches) and protected main with team PR reviews. Arrow 1 resolves file-overwrite chaos, and arrow 2 enforces peer review before merge. Takeaway: Git adds full history, author identity, and rollback safety to every line of code."),
                ("Working Tree, Staging Area & Git History", "Follow Working Tree -> Staging Index (git add) -> Local/Remote History (git commit/push).", "This diagram shows Git's three core zones. You edit code in the Working Tree, select exact changes into the Staging Index via git add, and permanently snapshot them into History via git commit/push. Takeaway: Three clean zones stop unfinished edits from sneaking into commits."),
                ("Real-World PR Flow on GitHub", "Follow Dev Branch -> Push + PR -> CI + Review -> Merge main.", "This diagram traces one developer pushing a branch, opening a PR, passing automated CI checks plus peer review, and squash-merging into protected main. Without step 2, broken code reaches main directly. Takeaway: Protected main only accepts green, reviewed PRs."),
                ("Without vs. With Version Control", "Compare manual zip copies (left) against Git + PR branches (right).", "This side-by-side diagram contrasts manual zip sharing (overwritten edits and zero rollback) with Git branches and PRs (isolated work, atomic reverts, and audit trails). Takeaway: Git eliminates manual file-copy chaos."),
                ("Real-Life Analogy — Drafts, Editor & Published Book", "Map Draft Desk -> Editor Review -> Master Print.", "This analogy compares local branches to a draft desk, pull requests to an editor's review, and main to the master printed book. Takeaway: Only reviewed drafts reach the master copy."),
                ("Trunk-Based Development vs. GitFlow", "Compare short-lived Trunk-Based branches (left) with multi-branch GitFlow (right).", "This comparison shows Trunk-Based Development (short <1-day branches into main with feature flags) versus GitFlow (develop, release, and hotfix branches). Takeaway: Prefer Trunk-Based for continuous delivery; GitFlow for scheduled releases."),
                ("Inside Git Storage (Blobs, Trees & Commits)", "Follow git commit -> Blob Objects -> Tree Snapshot -> Commit SHA.", "This diagram zooms inside .git/objects, showing file contents stored as hashed Blobs, directories as Trees, and immutable snapshots as Commits linked to parent SHAs. Takeaway: Git stores fast content-addressed snapshots, not fragile diffs."),
                ("Clean Branch, Rebase & Squash-Merge Workflow", "Follow feature branch -> atomic commits -> squash merge.", "This diagram shows the clean PR cycle: create a short feature branch, make small atomic commits, rebase cleanly, and squash-merge into one tidy commit on main. Takeaway: Small focused PRs accelerate reviews."),
                ("Code Review & Branch Protection Gates", "Follow Change through Gate 1 (CI Check) and Gate 2 (Peer Review).", "This two-gate funnel blocks failing tests at CI Check (red X) and requests changes at Peer Review before anything reaches Merged main. Takeaway: Automated and human gates work together."),
                ("Fixing a Broken Commit Safely With git revert", "Follow Commit A -> Bad Commit B -> git revert B -> Commit C.", "This diagram shows how git revert creates a new inverse Commit C instead of deleting Commit B, keeping shared history intact on main. Takeaway: Always revert forward on shared branches."),
            ]),
            "tables": {
                "s4": ([150, 240, 258], [["Design Level", "What Happens Here", "Status"], ["Requirements", "Compliance, audit trail & approval rules", "Defines PR policy"], ["HLD / Platform", "Git host (GitHub/GitLab), monorepo vs polyrepo", "Core delivery layer"], ["App / Team Workflow", "Branching model & CODEOWNERS", "PRIMARY HOME"], ["LLD / Code", "Small commits, readable diffs & unit tests", "Daily engineer habit"]]),
                "s6": ([90, 200, 358], [["Year", "Milestone", "Impact"], ["1990s", "CVS & SVN", "Centralized servers; needed network to commit."], ["2005", "Git (Linus Torvalds [1])", "Fast, distributed snapshots built for Linux kernel."], ["2008", "GitHub Pull Requests", "Popularized social code review & branch protection."], ["2018+", "Trunk-Based + CI Gates [3]", "Short-lived branches powering daily production deploys."]]),
                "s7": ([140, 230, 278], [["Term", "Meaning", "Easy Way to Remember"], ["Commit", "Pledge / lock in", "Permanent snapshot with unique SHA."], ["Branch", "Offshoot from trunk", "Safe parallel workspace."], ["Pull Request", "Ask to pull changes in", "Review ticket before merging to main."], ["Rebase", "Change the base", "Replay commits onto latest main."]]),
                "s10": ([150, 230, 268], [["Use Case", "Popular Tools", "Best Practice"], ["Source Hosting", "GitHub, GitLab, Bitbucket", "Enable branch protection on main."], ["Code Review", "GitHub PRs, Gerrit, Phabricator", "Keep PRs under 300 lines."], ["Repo Policy", "CODEOWNERS, PR Templates", "Auto-assign domain reviewers."]]),
                "s11": ([130, 170, 348], [["Part", "Role", "Key Detail"], ["Working Tree", "Active edit folder", "Files currently modified on disk."], ["Staging Index", "Draft next commit", "Curated via git add -p."], ["Commit Object", "Immutable snapshot", "SHA hash + tree + parent + author."], ["Remote (origin)", "Shared hub", "Synced with git fetch/push/pull."]]),
                "s17": ([190, 210, 248], [["Mistake", "What Breaks", "Fix"], ["Committing .env secrets", "Keys leaked forever in history", "Use .gitignore & rotate leaked keys."], ["Force-pushing main", "Overwrites teammates' commits", "Protect main; use git revert."], ["Giant 2,000-line PRs", "Reviewers miss bugs", "Split into small focused PRs."]]),
                "s18": ([150, 220, 278], [["Concept", "Difference", "Where Covered"], ["CI Pipelines", "Runs automated tests on PRs", "12. CI/CD / 0.2 CI Pipelines"], ["DevSecOps", "Blocks secrets & vulnerabilities", "13. DevOps / 0.3 DevSecOps"], ["Agile / SDLC", "Tracks sprints & lifecycle", "11. SDLC / 0.2 SDLC Models"]]),
                "s19": ([150, 240, 258], [["Strategy", "Strengths", "Trade-Offs"], ["Trunk-Based [3]", "Fast integration, zero merge hell, great CI/CD", "Needs strong tests & feature flags"], ["GitFlow", "Clear release & hotfix lanes", "Slower merges & frequent conflicts"]]),
                "s20": ([250, 398], [["Interview Question", "Strong Answer"], ["git merge vs git rebase?", "Merge preserves branch history with a merge commit; rebase replays commits linearly for cleaner history (never rebase shared main)."], ["git reset vs git revert?", "Reset moves branch pointers (destructive on shared history); revert adds a new inverse commit safely."], ["Why keep PRs small?", "Faster reviews, fewer missed bugs, easier rollbacks, and smaller merge conflicts [2]."]]),
                "s21": ([270, 378], [["Self-Check", "Answer"], ["What are Git's three zones?", "Working Tree, Staging Index, and Repository History."], ["How do you undo a bad commit already on main?", "Run git revert <sha> to create a safe forward undo commit."], ["Why use CODEOWNERS?", "To auto-assign the right domain experts to review sensitive paths."]]),
            },
            "refs": [
                "[1] S. Chacon & B. Straub, Pro Git (2nd ed., Apress) — Git object model, branching, and revert.",
                "[2] Google Engineering Practices — Code Review Guidelines & Small CLs.",
                "[3] N. Forsgren, J. Humble, G. Kim, Accelerate (IT Revolution) — Trunk-Based Development metrics.",
            ],
        },
        {
            "doc_id": "1x5kv3UcMYdJOK9uhvP-yknV6BTLjaWaNYJICKWmZoLA",
            "prefix": "cd02",
            "title": "0.2 CI Pipelines & Build Automation",
            "intro": "Complete 22-Step Study Guide (12. CI/CD & Deployment) — how automated CI pipelines compile code, run test gates, cache dependencies, and publish immutable artifacts [1, 2].",
            "in_real_life": "In real life: a CI runner is a real fresh virtual machine spun up inside a cloud datacenter for every pull request. It downloads your code, installs packages, runs tests, builds a Docker image, pushes it to a registry, and destroys itself minutes later.",
            "s1_p1": "At first, developers run tests manually on their own laptop ('it works on my machine'). Adding a CI server (GitHub Actions, GitLab CI, Jenkins) forces every commit to pass inside a clean, identical container. At scale, teams add dependency caching, test sharding, and parallel matrix jobs so CI finishes in under 5 minutes.",
            "s1_key": "Key idea: Continuous Integration catches bugs inside a clean ephemeral VM on every pull request—never on production day.",
            "s2_p1": "Continuous Integration (CI, automatically building and testing every code change in a clean shared environment) converts a raw Git commit into one verified, immutable artifact (a locked binary or SHA-tagged Docker image) [1].",
            "s2_p2": "A pipeline runs ordered stages: Checkout -> Install (cached) -> Lint & Static Scan -> Unit & Integration Tests -> Build & Push Artifact. What it is NOT: CI is not production deployment—it stops at producing a trusted, tested package ready for CD.",
            "s2_key": "Key idea: Fail fast—run fast lint and unit checks in seconds before slow Docker builds and integration suites.",
            "words": "Words you need: CI Runner = fresh temporary VM that executes pipeline jobs. Pipeline = ordered YAML recipe of build/test steps. Artifact = immutable compiled output (Docker image, JAR, bundle). Cache = saved dependency folder reused across runs. Matrix Build = testing across multiple OS or runtime versions in parallel.",
            "s3_p1": "Step 1: Opening a PR sends a webhook event from GitHub to GitHub Actions. Step 2: An ephemeral Ubuntu runner restores the pip/npm cache and runs lint, type checks, and unit/contract tests.",
            "s3_p2": "Step 3: If every check passes, the runner builds the Docker image tagged with the Git SHA, pushes it to GHCR/ECR, and posts a green checkmark unlocking the PR merge button.",
            "s5": "Webhook: An HTTP POST signal sent automatically when a PR opens or updates. Ephemeral Runner: A clean VM created for one job and deleted right after. Flaky Test: A test that randomly fails without code changes, eroding trust in CI.",
            "s6_p": "Martin Fowler popularized Continuous Integration in the early 2000s [1], followed by Hudson/Jenkins (2004–2011) [2]. Modern platforms like GitHub Actions (2019) and GitLab CI moved pipeline definitions directly into Git as YAML ('Pipeline as Code').",
            "s8": "Without CI, broken code silently merges into main, dependencies differ between laptops, and integration bugs pile up until release night. With CI, every change proves itself inside a reproducible sandbox within minutes.",
            "s9": "Think of a factory assembly and quality-inspection line. Raw parts (source code) move through assembly and automated QA checks (build + tests). Only items that pass every sensor get sealed in a stamped box (immutable artifact) ready for shipping.",
            "s12": "A Git webhook triggers the CI orchestrator, which schedules an ephemeral runner VM. The runner fetches source code, restores cached dependencies, runs tests, and pushes the SHA-tagged artifact to a Container Registry before terminating.",
            "s13": "Inside a CI runner, Docker Layer Caching reuses unchanged base layers (OS packages and pip/npm installs) instead of downloading them from scratch on every run—often cutting build time from 10 minutes down to 90 seconds.",
            "s14_p": "Below is a minimal, production-style GitHub Actions CI workflow illustrating caching, testing, and SHA-tagged Docker image builds.",
            "code": "on: [pull_request]\njobs:\n  test-and-build:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - uses: actions/setup-python@v5\n      - run: pip install -r requirements.txt\n      - run: pytest -q\n      - run: docker build -t ghcr.io/org/app:${{ github.sha }} .",
            "s15": "Order CI checks from cheapest to slowest (lint/secret scan -> unit tests -> Testcontainers integration -> Docker build) so broken commits fail in 20 seconds instead of burning 10 minutes of runner credits.",
            "s16": "At scale, teams shard large test suites across parallel CI workers, quarantine flaky tests automatically, and enforce SBOM generation and cryptographic artifact signing (Cosign/Sigstore) before pushing to production registries [3].",
            "yellow": ["clean ephemeral VM", "immutable artifact", "Fail fast", "Docker Layer Caching", "quarantine flaky tests", "Git SHA"],
            "diags": std_diags("0.2", [
                ("From Manual Local Builds to Parallel CI", "Follow Manual Build -> CI Server -> Parallel CI.", "This diagram shows CI evolving from manual laptop builds to automated GitHub Actions pipelines and finally parallel cached/sharded CI runners. Takeaway: Automation makes every build repeatable and fast."),
                ("Complete CI Pipeline Stages", "Follow Git Push -> Lint + Build -> Test Suite -> Registry.", "This diagram traces the four core CI stages transforming a Git push into one SHA-tagged artifact stored in the registry. Takeaway: Every stage gates the next one."),
                ("Real-World PR Triggering GitHub Actions", "Follow Open PR -> Install + Cache -> Unit + Contract -> Green Check.", "This diagram follows a live pull request triggering GitHub Actions, restoring cached deps, running tests, and reporting a green merge check. Takeaway: Merge buttons stay locked until CI passes."),
                ("Without CI vs. With Automated CI", "Compare manual Friday surprises (left) vs. 3-minute PR checks (right).", "This comparison shows how skipping CI leads to late-discovered broken builds, while CI catches bugs cleanly within minutes of opening a PR. Takeaway: Automated feedback saves hours of debugging."),
                ("Real-Life Analogy — Factory Quality Line", "Map Raw Parts -> Assembly + QA -> Sealed Box.", "This analogy equates source code to raw parts, build/test steps to factory QA sensors, and the immutable artifact to a sealed stamped box. Takeaway: Test once and seal the artifact."),
                ("How CI Runners, Cache & Registry Cooperate", "Follow Git Webhook -> Cache + Tests -> Artifact Store.", "This diagram shows how a webhook spins up an ephemeral runner VM, reuses cached packages, publishes the Docker/JAR image, and self-destructs. Takeaway: Clean isolation prevents state bleed."),
                ("Inside a CI Runner (Docker Layer Caching)", "Follow YAML Job -> Checkout -> Layer Cache -> Push Image.", "This diagram zooms inside the runner to show Docker layer caching skipping unchanged dependency downloads before pushing the SHA-tagged image. Takeaway: Layer caching cuts CI time dramatically."),
                ("YAML Pipeline Mapped to Automated Jobs", "Follow on: pull_request -> jobs: lint/test -> jobs: build.", "This diagram maps YAML triggers, parallel test matrices, and final artifact builds as code stored inside Git. Takeaway: Version your CI pipeline alongside your app code."),
                ("Failing Fast Inside CI Pipelines", "Follow Change through Lint/Sec Gate and Unit/Int Gate.", "This funnel stops style/secret errors at Gate 1 and failing assertions at Gate 2 before building or pushing any signed package. Takeaway: Fast gates save developer time and CI cost."),
                ("Sharding Tests Across Parallel CI Workers", "Follow Split Suite -> Shard 1/2/3 -> Aggregate -> Merge Gate.", "This diagram shows slow test suites split across parallel shards and aggregated into one merge gate, with flaky tests quarantined. Takeaway: Parallel sharding keeps CI under 5 minutes."),
            ]),
            "tables": {
                "s4": ([150, 240, 258], [["Design Level", "What Happens Here", "Status"], ["Requirements", "Build SLA (<5m), security scan rules", "Sets gate budget"], ["HLD / Platform", "CI orchestrator, runner pool, registry", "Core delivery layer"], ["App / Repo", "YAML workflow, caching & test matrix", "PRIMARY HOME"], ["LLD / Code", "Deterministic unit tests & Dockerfiles", "Daily dev practice"]]),
                "s6": ([90, 200, 358], [["Year", "Milestone", "Impact"], ["2000", "CruiseControl / Fowler [1]", "Defined Continuous Integration practices."], ["2004–2011", "Hudson / Jenkins [2]", "Open-source CI server standard."], ["2014+", "GitLab CI / CircleCI", "Containerized YAML pipelines in Git."], ["2019+", "GitHub Actions", "Native PR-integrated marketplace CI."]]),
                "s7": ([140, 230, 278], [["Term", "Meaning", "Easy Way to Remember"], ["Continuous Integration", "Integrate continuously", "Merge & test small changes often."], ["Artifact", "Crafted output object", "Sealed build package ready to deploy."], ["Runner", "Worker that runs jobs", "Disposable VM for one CI run."], ["Matrix Build", "Grid of combinations", "Test Python 3.11/3.12 + Linux/macOS."]]),
                "s10": ([150, 230, 268], [["Category", "Tools", "Best For"], ["CI Orchestrators", "GitHub Actions, GitLab CI, Jenkins, Buildkite", "Running build & test pipelines."], ["Artifact Registries", "GHCR, AWS ECR, Docker Hub, Artifactory", "Storing immutable Docker/JAR builds."], ["Build Tools", "Docker, Bazel, Gradle, pnpm, uv", "Fast cached reproducible builds."]]),
                "s11": ([130, 170, 348], [["Part", "Role", "Key Detail"], ["Trigger", "Starts pipeline", "pull_request, push to main, cron schedule."], ["Ephemeral Runner", "Executes steps", "Fresh VM destroyed after job finishes."], ["Cache Layer", "Speeds installs", "Restores node_modules, pip, Docker layers."], ["Artifact Store", "Holds builds", "Immutable SHA-tagged images."]]),
                "s17": ([190, 210, 248], [["Mistake", "What Breaks", "Fix"], ["Tagging images :latest only", "Impossible to trace/revert prod", "Tag every build with immutable Git SHA."], ["Ignoring flaky tests", "Team stops trusting red CI", "Quarantine and fix root nondeterminism."], ["Skipping dependency cache", "10-minute slow costly builds", "Enable pip/npm & Docker layer cache."]]),
                "s18": ([150, 220, 278], [["Concept", "Difference", "Where Covered"], ["CD & Deployment", "Ships artifact to prod", "12. CI/CD / 0.3 CD & Deployment"], ["Testing Pyramid", "Types of tests run inside CI", "10. Testing"], ["DevSecOps", "SAST/SCA/SBOM security gates", "13. DevOps / 0.3 DevSecOps"]]),
                "s19": ([150, 240, 258], [["Choice", "Strengths", "Trade-Offs"], ["Hosted Runners (GHA)", "Zero ops, instant scaling", "Higher cost at massive minute volume"], ["Self-Hosted Runners", "Cheaper GPUs/CPUs, VPC access", "You manage patching, security & scale"]]),
                "s20": ([250, 398], [["Interview Question", "Strong Answer"], ["CI vs. CD?", "CI automates build/test to produce an immutable artifact; CD delivers/deploys that artifact safely to environments."], ["Why tag Docker images with Git SHA instead of :latest?", "Immutability—guarantees exact traceability and clean rollbacks."], ["How do you cut a 15-minute CI pipeline down to 3 minutes?", "Dependency/Docker caching, fail-fast ordering, parallel test sharding, and fixing slow/flaky tests."]]),
                "s21": ([270, 378], [["Self-Check", "Answer"], ["Why must CI runners be ephemeral?", "So leftover files or state from prior jobs never hide missing dependencies."], ["What does 'fail fast' mean in CI?", "Run quick lint/unit checks first to reject broken PRs in seconds."], ["Why never rebuild code between staging and prod?", "Rebuilding can pull different deps; promote the exact same SHA artifact."]]),
            },
            "refs": [
                "[1] M. Fowler, Continuous Integration (martinfowler.com) — Core CI practices.",
                "[2] J. Humble & D. Farley, Continuous Delivery (Addison-Wesley) — Deployment pipelines & artifacts.",
                "[3] OpenSSF / Sigstore Documentation — Artifact signing & SBOM supply chain security.",
            ],
        },
        {
            "doc_id": "1CmmN_dR3V0C9nINCEziAe3SXMJir8QIZEarbyrqeohA",
            "prefix": "cd03",
            "title": "0.3 CD & Deployment Strategies",
            "intro": "Complete 22-Step Study Guide (12. CI/CD & Deployment) — how teams ship immutable artifacts to production with zero downtime using Rolling, Blue-Green, Canary, Feature Flags, and instant rollback [1, 2].",
            "in_real_life": "In real life: a deployment swaps software running on real datacenter servers or Kubernetes pods behind a physical/virtual Load Balancer. Zero-downtime strategies keep old servers answering live users while new servers warm up beside them.",
            "s1_p1": "Early teams used Big-Bang deployments (stop the server, copy files, restart)—causing downtime and panic if bugs appeared. Next came Rolling updates (replacing pods in small batches). Modern teams use Blue-Green and Canary releases (routing 1% → 5% → 100% of live traffic) with automated metric-driven rollback.",
            "s1_key": "Key idea: Never expose 100% of live users to an unproven release at once—shift traffic gradually and keep instant rollback warm.",
            "s2_p1": "Continuous Delivery (CD) automatically deploys every verified CI artifact to staging and keeps it ready for a one-click human approval to production. Continuous Deployment removes the manual click so every green change ships straight to users automatically [1].",
            "s2_p2": "Decouple deploy from release: deploying puts code onto servers safely (hidden behind a feature flag), while releasing turns that feature on for real users. What it is NOT: CD does not skip testing—it depends entirely on trustworthy CI and live monitoring.",
            "s2_key": "Key idea: Deploying code and releasing a feature are two separate switches—feature flags let you revert UX in 1 second without redeploying.",
            "words": "Words you need: Rolling Update = replacing servers a few at a time. Blue-Green = two identical environments (v1 live, v2 idle) flipped via Load Balancer. Canary = sending 1–5% of live traffic to v2 first. Feature Flag = runtime on/off switch for code paths. Rollback = reverting traffic to the previous stable version.",
            "s3_p1": "Step 1: CI pushes v2.1 to the registry and CD deploys it to 5% of pods behind the Load Balancer while 95% stay on v1.0. Step 2: Automated monitors watch HTTP 5xx error rate and p99 latency for 10 minutes.",
            "s3_p2": "Step 3: If metrics stay healthy, traffic ramps 5% → 25% → 50% → 100%; if 5xx spikes above 1%, Argo Rollouts/LB pauses and snaps traffic back to 100% v1.0 automatically.",
            "s5": "Dark Launch / Shadow Traffic: Mirroring real traffic to v2 silently without showing its response to users. Expand-Contract Migration: Zero-downtime DB schema change (add column → dual-write → drop old column). Health Probe: HTTP endpoint telling the LB if a server is ready.",
            "s6_p": "Jez Humble and David Farley codified Continuous Delivery in 2010 [1], while Netflix, Amazon, and Google popularized Canary releases and automated rollback analysis inside distributed microservice fleets [2].",
            "s8": "Without safe deployment strategies, every release risks a full-site outage, late-night war rooms, and broken database migrations. With Blue-Green/Canary plus Expand-Contract SQL, deployments become boring, reversible daytime events.",
            "s9": "Think of replacing a highway bridge. You never dynamite the old bridge while cars are driving on it (Big-Bang). You build the new bridge beside it (Green), open one test lane first (Canary 5%), and only demolish the old bridge once traffic flows safely across.",
            "s12": "In Blue-Green deployments, the Load Balancer holds both Blue (v1 live) and Green (v2 pre-warmed and smoke-tested). Cutover flips 100% of traffic in milliseconds, and keeping Blue warm guarantees an instant rollback switch.",
            "s13": "Inside progressive delivery tools (LaunchDarkly, Unleash, Argo Rollouts), a lightweight flag evaluator checks user cohort rules in memory (sub-millisecond) so teams can turn features on for 1% of beta users or kill a broken feature instantly.",
            "s14_p": "Below is the three-step Expand-Contract SQL migration pattern that prevents running v1 servers from crashing during a v2 deploy.",
            "code": "-- Step 1 (Expand): add nullable column (v1 ignores it)\nALTER TABLE users ADD COLUMN full_name TEXT;\n\n-- Step 2: deploy v2 (writes both name & full_name) + backfill\n-- Step 3 (Contract, after v1 is retired): drop old column\nALTER TABLE users DROP COLUMN name;",
            "s15": "Always wire automated readiness probes and error-budget rollback thresholds (e.g., 5xx > 1% or p99 > 2x baseline triggers instant abort). Test rollback drills regularly so your revert path works under pressure.",
            "s16": "At global scale, teams combine Canary Analysis with regional cell deployments (shipping to one small region first before global rollout) and Shadow Traffic mirroring to validate latency on real production payloads safely.",
            "yellow": ["shift traffic gradually", "two separate switches", "Expand-Contract", "zero downtime", "instant rollback", "never dynamite the old bridge"],
            "diags": std_diags("0.3", [
                ("From Big-Bang Downtime Deploys to Canary", "Follow Big-Bang -> Rolling -> Canary.", "This diagram shows deployment maturity moving from downtime-heavy Big-Bang swaps to batched Rolling updates and progressive Canary rollouts. Takeaway: Smaller traffic slices shrink blast radius."),
                ("Continuous Delivery vs. Continuous Deployment", "Follow CI Artifact -> Staging Auto -> Manual Gate -> Prod Release.", "This diagram highlights the single difference between Continuous Delivery (human approval click before prod) and Continuous Deployment (fully automated push to prod). Takeaway: Same pipeline; one adds a human approval gate."),
                ("Real-World Canary Rollout (5% Traffic)", "Follow Users -> Load Balancer splitting 95% v1 / 5% v2.", "This diagram shows a live Load Balancer keeping 95% of users on stable v1 while sending 5% to canary v2 for real-time metric checks. Takeaway: Validate on real traffic before ramping to 100%."),
                ("Big-Bang Deploy vs. Zero-Downtime Release", "Compare offline Big-Bang (left) vs. Blue-Green/Canary (right).", "This comparison contrasts downtime Big-Bang swaps (100% risk) with Blue-Green/Canary (zero downtime, instant revert). Takeaway: Always keep the previous stable version warm."),
                ("Real-Life Analogy — Opening a New Bridge Lane", "Map Old Bridge (Blue) -> Test 1 Lane (Canary) -> New Bridge (Green).", "This analogy compares Blue-Green and Canary to building a new bridge beside the old one and testing one lane before shifting full traffic. Takeaway: Keep the old bridge until the new one holds load."),
                ("Blue-Green Switchover With Load Balancer", "Follow Blue Env (v1) & Green Env (v2) behind LB weight flip.", "This diagram shows two full identical environments behind one Load Balancer; switching weights moves traffic instantaneously with zero downtime. Takeaway: Fast cutover and fast revert."),
                ("Inside Progressive Delivery (Feature Flags)", "Follow Request -> Flag Evaluator -> Dark Launch -> Live Metrics.", "This diagram zooms into runtime feature-flag evaluation, separating code deployment from feature visibility. Takeaway: Turn broken features off in 1 second without redeploying."),
                ("Expand-Contract Zero-Downtime DB Migration", "Follow 1. Expand -> 2. Dual-Write -> 3. Contract.", "This diagram walks through backward-compatible database migrations so v1 and v2 run safely together without lock crashes. Takeaway: Never drop columns while old code still reads them."),
                ("Automated Canary Analysis & Rollback", "Follow Change through Health Check and SLO Monitor gates.", "This funnel aborts CrashLoop pods at Gate 1 and pauses/reverts 5xx spikes at Gate 2 before promoting to 100%. Takeaway: Automated gates react faster than humans."),
                ("Instant Rollback Loop on Error-Budget Burn", "Follow Canary 5% -> Watch p99/5xx -> Auto-Pause -> 100% v1.", "This loop shows automated telemetry detecting error spikes during a canary and returning 100% of traffic back to stable v1 automatically. Takeaway: Protect users before they even notice a bug."),
            ]),
            "tables": {
                "s4": ([150, 240, 258], [["Design Level", "What Happens Here", "Status"], ["Requirements", "Zero-downtime SLA & rollback RTO", "Defines strategy"], ["HLD / Infra", "LB, Argo Rollouts, multi-AZ clusters", "Core ops layer"], ["Delivery Pipeline", "Blue-Green, Canary, Feature Flags", "PRIMARY HOME"], ["Database / Code", "Expand-Contract SQL & readiness probes", "Backward compat"]]),
                "s6": ([90, 200, 358], [["Year", "Milestone", "Impact"], ["2010", "Continuous Delivery [1]", "Codified deployment pipelines & zero-downtime releases."], ["2012+", "Netflix Spinnaker / Canary", "Automated canary analysis at cloud scale."], ["2018+", "Argo Rollouts & GitOps [2]", "Kubernetes-native progressive delivery."]]),
                "s7": ([140, 230, 278], [["Term", "Meaning", "Easy Way to Remember"], ["Blue-Green", "Two colored twin stacks", "Flip LB from Blue (old) to Green (new)."], ["Canary", "Canary bird in coal mine", "Test 1–5% traffic first to detect danger early."], ["Shadow / Dark", "Hidden parallel run", "Mirror live requests without user impact."], ["Feature Flag", "On/off toggle", "Decouple deploy from release."]]),
                "s10": ([150, 230, 268], [["Strategy", "Tools", "Best For"], ["Rolling Update", "K8s Deployments, ECS", "Standard stateless APIs."], ["Blue-Green", "AWS ALB, Elastic Beanstalk", "Instant rollback, major cutovers."], ["Canary", "Argo Rollouts, Flagger, Spinnaker", "High-traffic critical user flows."], ["Feature Flags", "LaunchDarkly, Unleash, PostHog", "Gradual UX rollout & kill switches."]]),
                "s11": ([130, 170, 348], [["Part", "Role", "Key Detail"], ["Load Balancer", "Traffic splitter", "Shifts weights (95/5, 50/50, 0/100)."], ["Health Probe", "Readiness check", "Stops routing to crashing containers."], ["SLO Monitor", "Rollout judge", "Checks 5xx rate & p99 latency."], ["Feature Flag Store", "Cohort toggle", "Instant runtime UX enable/disable."]]),
                "s17": ([190, 210, 248], [["Mistake", "What Breaks", "Fix"], ["Dropping DB column in deploy", "Old v1 pods crash with SQL errors", "Use Expand-Contract migration."], ["No readiness probe", "LB sends traffic to booting app", "Expose /readyz verifying DB/cache."], ["Deleting old stack immediately", "No fast rollback option", "Keep Blue warm during soak window."]]),
                "s18": ([150, 220, 278], [["Concept", "Difference", "Where Covered"], ["CI Pipelines", "Builds & tests before deploy", "12. CI/CD / 0.2 CI Pipelines"], ["Environments & Config", "Parity across Stage/Prod", "12. CI/CD / 0.4 Environments"], ["Observability / SLOs", "Metrics driving rollbacks", "13. DevOps / 0.4 SRE & 2.7 HLD"]]),
                "s19": ([150, 240, 258], [["Strategy", "Strengths", "Trade-Offs"], ["Rolling", "Low extra compute cost", "Slower rollback; mixed v1/v2 versions"], ["Blue-Green", "Instant cutover & rollback", "2x infrastructure cost during deploy"], ["Canary", "Lowest blast radius on real traffic", "Needs strong metrics & automation"]]),
                "s20": ([250, 398], [["Interview Question", "Strong Answer"], ["Blue-Green vs. Canary?", "Blue-Green runs two full stacks and flips 100% traffic at once; Canary shifts a tiny % (1–5%) first and ramps up based on live metrics."], ["How do you handle DB migrations with zero downtime?", "Expand-Contract: add nullable columns, deploy dual-write v2, backfill, and drop old columns only after v1 retires."], ["Deploy vs. Release?", "Deploy installs code onto servers; release turns it on for users (via feature flags)."]]),
                "s21": ([270, 378], [["Self-Check", "Answer"], ["Why keep the old Blue environment running after cutover?", "So rollback is one instant Load Balancer flip back."], ["What triggers an automatic canary abort?", "HTTP 5xx error spikes, CrashLoops, or p99 latency regressions."], ["Why use a feature flag kill switch?", "Turns off a broken feature in seconds without redeploying."]]),
            },
            "refs": [
                "[1] J. Humble & D. Farley, Continuous Delivery (Addison-Wesley) — Deployment strategies & pipelines.",
                "[2] B. Beyer et al., Site Reliability Engineering (O'Reilly) — Canary rollouts & automated rollbacks.",
            ],
        },
        {
            "doc_id": "1lJj_pUHLQPkJPBMB7M13FrkK9ZYBY_-jpkHzguyQewg",
            "prefix": "cd04",
            "title": "0.4 Environments, Config & Release Governance",
            "intro": "Complete 22-Step Study Guide (12. CI/CD & Deployment) — how Dev, Staging, and Production maintain strict parity using 12-Factor config, encrypted secrets, and release governance [1, 2].",
            "in_real_life": "In real life: Dev, Staging, and Production are separate physical/virtual server pools and isolated databases inside a cloud account. Environment variables and encrypted secrets are injected straight into process RAM when a container starts—never saved inside Git.",
            "s1_p1": "Early apps hardcoded database passwords and URLs inside source code, forcing rebuilds for every environment and leaking secrets in Git. Adopting the 12-Factor App principle keeps one identical Docker image across Dev, Staging, and Production while swapping only external config and vault-managed secrets.",
            "s1_key": "Key idea: Keep code 100% identical across Dev, Staging, and Prod—change only external configuration and encrypted secrets.",
            "s2_p1": "Strict Environment Parity means Staging mirrors Production's OS, runtime version, database engine, and network topology as closely as possible so bugs appear during rehearsal—not on opening night [1].",
            "s2_p2": "Separate three distinct categories: Public Config (env vars like PORT, LOG_LEVEL, timeouts), Sensitive Secrets (DB passwords, API keys inside Vault/KMS), and Dynamic Flags (runtime feature toggles). What it is NOT: never copy raw unmasked production user data into developer laptops.",
            "s2_key": "Key idea: Never commit secrets to Git, and never let Staging drift silently away from Production.",
            "words": "Words you need: Environment Parity = keeping Dev/Staging as close to Prod as possible. 12-Factor Config = storing environment-specific settings in env vars [1]. Secrets Vault = encrypted store (AWS Secrets Manager, Vault, KMS) holding passwords/keys. Release Freeze = window pausing non-critical deploys during peak events.",
            "s3_p1": "Step 1: CI pushes immutable image v1.4.2. CD deploys it into Staging with Staging DB and test API keys. Step 2: Automated smoke tests verify startup, migrations, and health endpoints.",
            "s3_p2": "Step 3: After a release approval check (and verifying no holiday freeze window is active), the exact same v1.4.2 image promotes to Production with live KMS-injected secrets.",
            "s5": "Config Drift: When Staging and Production settings slowly diverge until deploys surprise you. Schema Validation: Checking all required env vars at app boot so missing keys fail immediately (fail-fast). Audit Trail: Immutable record of who deployed what and when.",
            "s6_p": "Heroku engineers published The Twelve-Factor App manifesto in 2011 [1], establishing Factor III (Config in environment) and Factor X (Dev/Prod parity) as universal cloud-native standards.",
            "s8": "Without externalized config and parity, engineers face 'worked in staging, crashed in prod', leaked credentials inside Git commits, and slow manual rebuilds for every environment.",
            "s9": "Think of a theater play. Dev is the Practice Room (fast rough rehearsals). Staging is the Dress Rehearsal (exact stage lights, props, and costumes). Production is Opening Night (live paying audience)—you never test a new trapdoor for the first time on Opening Night.",
            "s12": "Three clean layers feed every running container: Environment Variables (non-sensitive URLs & limits), Secrets Vault/KMS (encrypted credentials decrypted at boot into RAM), and Feature Flags (dynamic toggles updated without restarts).",
            "s13": "Inside Kubernetes or ECS, pod startup reads IAM identity permissions to authenticate against AWS Secrets Manager or HashiCorp Vault, decrypting secrets directly into process memory so they never touch disk or source control [2].",
            "s14_p": "Below is a clean startup config validation example that fails fast if a required environment variable is missing.",
            "code": "import os\nREQUIRED = [\"DATABASE_URL\", \"REDIS_URL\", \"JWT_SECRET\"]\nmissing = [k for k in REQUIRED if not os.getenv(k)]\nif missing:\n    raise RuntimeError(f\"Missing required env vars: {missing}\")\n# Safe to boot server only with complete config",
            "s15": "Validate every environment variable at startup so misconfigured pods crash cleanly during canary/readiness checks rather than failing 30 minutes later during a real user checkout.",
            "s16": "At enterprise scale, teams enforce change-advisory audit trails (linking Git SHA -> approver -> Jira ticket -> deploy timestamp), ephemeral PR preview environments, and automated secret rotation every 90 days.",
            "yellow": ["identical Docker image", "Environment Parity", "Never commit secrets to Git", "fail fast", "Dress Rehearsal", "zero secrets in source control"],
            "diags": std_diags("0.4", [
                ("Promoting One Artifact Across Environments", "Follow Dev -> Staging -> Production using the exact same image.", "This diagram shows one immutable image promoted from Dev through Staging to Production with zero rebuilds. Takeaway: Build once, promote everywhere."),
                ("12-Factor Config Separation (Code vs. Env)", "Follow Single Image -> Env Vars -> Secrets Vault -> Running App.", "This diagram shows externalized Env Vars and Secrets Vault feeding the same immutable image to produce a running app. Takeaway: Code stays identical across environments."),
                ("Real-World Staging Smoke Test Before Prod", "Follow v1.4.2 Image -> Staging DB -> Smoke Tests -> Prod Approval.", "This diagram traces a release passing smoke tests against a prod-like staging DB before unlocking production promotion. Takeaway: Catch config/migration bugs before users do."),
                ("Hardcoded Config vs. 12-Factor Env Config", "Compare hardcoded secrets (left) vs. 12-Factor env vars (right).", "This comparison contrasts secret leaks and per-env rebuilds against clean 12-Factor config injection. Takeaway: Keep zero secrets inside Git."),
                ("Real-Life Analogy — Dress Rehearsal & Show", "Map Practice Room (Dev) -> Dress Rehearsal (Staging) -> Opening Night (Prod).", "This analogy compares Staging to a full dress rehearsal matching Opening Night's lighting and props. Takeaway: Rehearse in the closest possible replica of prod."),
                ("How Config, Secrets & Feature Flags Cooperate", "Compare Env Vars, Vault/KMS, and Feature Flags side by side.", "This diagram separates public config (env vars), encrypted credentials (Vault/KMS), and runtime UX switches (feature flags). Takeaway: Store each setting in the layer designed for it."),
                ("Inside Runtime Secret Injection", "Follow Pod Start -> IAM Identity -> KMS/Vault -> Memory Env.", "This diagram zooms into pod boot where IAM authenticates with KMS/Vault to decrypt secrets directly into RAM. Takeaway: Credentials stay encrypted at rest."),
                ("Environment Config Matrix (Dev vs. Stage vs. Prod)", "Read Dev -> Staging -> Production side by side.", "This diagram compares DEBUG/mocks in Dev, prod-like test keys in Staging, and HA live keys in Production. Takeaway: Maintain parity across runtime versions and infra."),
                ("Startup Config Validation & Freeze Gates", "Follow Change through Env Schema Gate and Release Gate.", "This funnel stops missing env keys at startup and blocks non-critical deploys during freeze windows. Takeaway: Fail fast before taking live traffic."),
                ("Release Freeze, Audit Trail & Hotfix Loop", "Follow Tag v1.4 -> Audit Log -> Hotfix PR -> Verify & Ship.", "This loop tracks tagged releases inside an immutable audit log while providing a fast reviewed hotfix path during freezes. Takeaway: Record who approved, what changed, and when."),
            ]),
            "tables": {
                "s4": ([150, 240, 258], [["Design Level", "What Happens Here", "Status"], ["Requirements", "Compliance, freeze windows, PII masking", "Governance rules"], ["HLD / Cloud", "Isolated VPCs/accounts per env", "Blast-radius limit"], ["Delivery / Config", "12-Factor env vars & Vault/KMS", "PRIMARY HOME"], ["App Code", "Startup schema validation & flags", "Fail-fast safety"]]),
                "s6": ([90, 200, 358], [["Year", "Milestone", "Impact"], ["2011", "The Twelve-Factor App [1]", "Standardized env config & dev/prod parity."], ["2015", "HashiCorp Vault / KMS", "Dynamic encrypted secrets & auto-rotation."], ["2020+", "Preview Envs & GitOps", "Ephemeral staging per PR via containers."]]),
                "s7": ([140, 230, 278], [["Term", "Meaning", "Easy Way to Remember"], ["Parity", "Being equal / alike", "Staging mirrors Prod accurately."], ["Env Var", "Environment Variable", "External knob injected at startup."], ["Config Drift", "Slow divergence", "Silent mismatch between Stage & Prod."], ["Freeze Window", "Deploy pause", "Hold risky changes during Black Friday."]]),
                "s10": ([150, 230, 268], [["Category", "Tools", "Best For"], ["Secrets Management", "AWS Secrets Manager, GCP Secret Mgr, Vault", "Encrypted DB creds & API keys."], ["Config Management", "Kubernetes ConfigMaps, SSM Param Store", "Non-sensitive flags & URLs."], ["Release Governance", "GitHub Environments, ServiceNow, Argo CD", "Approvals, freezes & audit trails."]]),
                "s11": ([130, 170, 348], [["Part", "Role", "Key Detail"], ["Dev Env", "Fast local iteration", "Mocks, debug logging enabled."], ["Staging Env", "Pre-prod rehearsal", "Same infra/OS, synthetic/masked data."], ["Production Env", "Live customer traffic", "Multi-AZ HA, strict IAM, live keys."], ["Audit Log", "Release ledger", "SHA + approver + timestamp."]]),
                "s17": ([190, 210, 248], [["Mistake", "What Breaks", "Fix"], ["Storing .env in Git", "Permanent credential leak", "Use Vault/KMS + .gitignore."], ["Prod PII copied to laptops", "Privacy & compliance breach", "Use synthetic or masked test data."], ["Letting Staging drift", "'Works in staging, crashes in prod'", "Provision envs with identical IaC."]]),
                "s18": ([150, 220, 278], [["Concept", "Difference", "Where Covered"], ["DevSecOps", "Secret scanning & image signing", "13. DevOps / 0.3 DevSecOps"], ["IaC (Terraform)", "Creates matching env infra", "13. DevOps / 0.2 IaC"], ["CD Strategies", "How artifact rolls out", "12. CI/CD / 0.3 CD Strategies"]]),
                "s19": ([150, 240, 258], [["Choice", "Strengths", "Trade-Offs"], ["Separate AWS Accounts", "Strongest security & billing isolation", "Slightly more IAM/Terraform setup"], ["Shared Account (Namespaces)", "Cheaper & simpler for small teams", "Higher blast radius on mistakes"]]),
                "s20": ([250, 398], [["Interview Question", "Strong Answer"], ["How do you keep secrets safe in CI/CD?", "Never commit them to Git; store in Vault/KMS, inject into RAM at runtime via IAM, scan commits with secret scanners, and rotate regularly."], ["Why does environment parity matter?", "It prevents surprises caused by different OS versions, configs, or DB engines between Staging and Prod."], ["Why fail fast on missing env vars?", "Crashes immediately during canary/readiness checks instead of failing later under live user traffic."]]),
                "s21": ([270, 378], [["Self-Check", "Answer"], ["Where should DB passwords live?", "Inside an encrypted Secrets Manager/Vault—never inside Git or Dockerfiles."], ["What is Factor III of 12-Factor?", "Store configuration strictly in environment variables."], ["Why avoid real customer PII in Staging?", "Prevents accidental leaks and satisfies privacy compliance."]]),
            },
            "refs": [
                "[1] A. Wiggins, The Twelve-Factor App (12factor.net) — Factors III (Config) & X (Dev/Prod parity).",
                "[2] HashiCorp Vault / AWS Secrets Manager Documentation — Runtime secret injection & rotation.",
            ],
        },
    ]


def main() -> None:
    configs = build_configs()
    target_arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    for cfg in configs:
        if target_arg != "all" and cfg["prefix"] != target_arg:
            continue
        print(f"\n=== Publishing {cfg['title']} ({cfg['doc_id']}) ===", flush=True)
        publish_note(cfg)
        time.sleep(2.0)


if __name__ == "__main__":
    main()
