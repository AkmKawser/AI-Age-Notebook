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
PROSE_IN = SCRATCH / "prose_11"
PROSE_OUT = SCRATCH / "prose_11_rewritten"

TARGETS = ["1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10"]
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}
BODY_RGB = {"red": 0.1254902, "green": 0.12941177, "blue": 0.14117648}
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}


def is_code_para(p: dict) -> bool:
    ps = p.get("paragraphStyle", {})
    bg = ps.get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
    if bg and abs(bg.get("red", 0) - 0.949) < 0.02 and abs(bg.get("blue", 0) - 0.969) < 0.02:
        return True
    for e in p.get("elements", []):
        font = e.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "")
        if "Consolas" in font or "Courier" in font:
            return True
    return False


def extract_all(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])
    PROSE_IN.mkdir(parents=True, exist_ok=True)
    PROSE_OUT.mkdir(parents=True, exist_ok=True)

    cur_t = None
    cur_s = 0
    by_topic = {t: [] for t in TARGETS}

    for el in content:
        if "paragraph" not in el:
            continue
        p = el["paragraph"]
        st = p.get("paragraphStyle", {}).get("namedStyleType", "")
        raw = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", []))
        txt = raw.strip()
        if st == "HEADING_1":
            cur_t = next((t for t in TARGETS if txt.startswith(t + " ")), None)
            cur_s = 0
            continue
        if not cur_t:
            continue
        if st == "HEADING_2":
            m = re.match(r"^(\d+)\.", txt)
            cur_s = int(m.group(1)) if m else 0
            continue
        if cur_s == 0 or cur_s == 21 or st != "NORMAL_TEXT":
            continue
        if not txt or txt.startswith("Diagram ") or is_code_para(p):
            continue
        if any("inlineObjectElement" in e for e in p.get("elements", [])):
            continue

        # Detect bold lead-in (first run bold ending with ':' or '?')
        lead_bold = ""
        elems = [e for e in p.get("elements", []) if "textRun" in e and e["textRun"].get("content", "").replace("\n", "")]
        if elems and elems[0]["textRun"].get("textStyle", {}).get("bold"):
            c0 = elems[0]["textRun"]["content"].replace("\n", "")
            if len(c0) < len(txt):
                lead_bold = c0

        cites = sorted(set(re.findall(r"\[[1-4]\]", txt)))
        yellows = []
        for e in elems:
            bg = e["textRun"].get("textStyle", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
            if bg and bg.get("red", 0) > 0.95 and bg.get("green", 0) > 0.9 and bg.get("blue", 0) < 0.75:
                yc = e["textRun"]["content"].replace("\n", "").strip()
                if yc:
                    yellows.append(yc)

        by_topic[cur_t].append({
            "pid": len(by_topic[cur_t]),
            "step": cur_s,
            "startIndex": el["startIndex"],
            "endIndex": el["endIndex"] - 1,  # exclude trailing '\n'
            "lead_bold": lead_bold,
            "citations": cites,
            "yellows": yellows,
            "text": raw.rstrip("\n"),
        })

    total = 0
    for t in TARGETS:
        slug = t.replace(".", "_")
        out_f = PROSE_IN / f"{slug}.json"
        out_f.write_text(json.dumps(by_topic[t], indent=2, ensure_ascii=False), encoding="utf-8")
        total += len(by_topic[t])
        print(f"  [{t}] extracted {len(by_topic[t]):3d} prose paragraphs -> {out_f.name}")
    print(f"TOTAL EXTRACTED: {total} prose paragraphs across 11 notes.")


def apply_topics(topics: list, dry_run: bool = False):
    order_rank = {t: i for i, t in enumerate(TARGETS)}
    # Strictly descending by topic so higher indices never shift lower ones
    topics_desc = sorted(topics, key=lambda t: order_rank[t], reverse=True)

    all_edits = []  # (startIndex, endIndex, new_text, lead_bold, yellows, topic, pid)
    for t in topics_desc:
        slug = t.replace(".", "_")
        orig = json.loads((PROSE_IN / f"{slug}.json").read_text(encoding="utf-8"))
        rewr_path = PROSE_OUT / f"{slug}.json"
        assert rewr_path.exists(), f"Missing rewritten file: {rewr_path}"
        rewr = json.loads(rewr_path.read_text(encoding="utf-8"))
        assert len(rewr) == len(orig), f"{t}: length mismatch {len(rewr)} vs {len(orig)}"

        # Validate Rule 7 citations & Rule 48 spelling
        orig_cites = set()
        new_cites = set()
        for o, r in zip(orig, rewr):
            assert o["pid"] == r["pid"], f"{t}: pid mismatch"
            new_txt = r["text"].replace("\n", " ").strip()
            assert new_txt, f"{t} pid {o['pid']}: empty text!"
            # Enforce Rule 48 spelling automatically just in case
            new_txt = re.sub(r"\bback[\s-]end\b", "backend", new_txt, flags=re.I)
            new_txt = re.sub(r"\bfront[\s-]end\b", "frontend", new_txt, flags=re.I)
            new_txt = re.sub(r"\bfull[\s-]stack\b", "fullstack", new_txt, flags=re.I)
            # Ensure every citation in original paragraph is still present
            for c in o["citations"]:
                orig_cites.add(c)
                if c not in new_txt:
                    if new_txt.endswith("."):
                        new_txt = new_txt[:-1] + f" {c}."
                    else:
                        new_txt = new_txt + f" {c}"
                new_cites.add(c)
            # Determine bold lead-in in rewritten text
            lead = r.get("lead_bold", o["lead_bold"])
            if lead and not new_txt.startswith(lead):
                # Check if rewritten text starts with a colon-terminated lead-in
                m = re.match(r"^([A-Za-z0-9\s,'()/-]{2,45}:\s)", new_txt)
                lead = m.group(1) if (m and o["lead_bold"]) else ""
            # Collect yellow highlight terms (either from r["highlight"] or preserved o["yellows"])
            yellows = r.get("yellows", o["yellows"])
            all_edits.append((o["startIndex"], o["endIndex"], new_txt, lead, yellows, t, o["pid"]))
        assert orig_cites == new_cites, f"{t}: citation mismatch {orig_cites} vs {new_cites}"
        print(f"  Validated [{t}]: {len(orig)} paragraphs, citations {sorted(new_cites)} OK", flush=True)

    # Sort ALL edits strictly descending by startIndex!
    all_edits.sort(key=lambda x: x[0], reverse=True)
    print(f"Prepared {len(all_edits)} paragraph rewrites across {topics_desc} (highest={all_edits[0][0]} -> lowest={all_edits[-1][0]}).", flush=True)
    if dry_run:
        return

    # Execute in chunks of ~120 paragraphs per batchUpdate (~400 API reqs/batch)
    chunk_size = 110
    for ci in range(0, len(all_edits), chunk_size):
        chunk = all_edits[ci:ci + chunk_size]
        ops = []
        for s, e, new_txt, lead, yellows, t, pid in chunk:
            assert s > 84000, f"Safety guard: {s} inside 1.1/1.2!"
            if e > s:
                ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}}}})
            ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": s, "tabId": TAB_ID}, "text": new_txt}}})
            # Reset base text style cleanly (11pt normal dark body, no leftover highlight)
            ops.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": s, "endIndex": s + len(new_txt), "tabId": TAB_ID},
                        "textStyle": {
                            "bold": False,
                            "italic": False,
                            "fontSize": {"magnitude": 11, "unit": "PT"},
                            "foregroundColor": {"color": {"rgbColor": BODY_RGB}},
                        },
                        "fields": "bold,italic,fontSize,foregroundColor,backgroundColor",
                    }
                },
            })
            # Re-apply bold indigo lead-in if present
            if lead and new_txt.startswith(lead):
                ops.append({
                    "op": "raw",
                    "raw_request": {
                        "updateTextStyle": {
                            "range": {"startIndex": s, "endIndex": s + len(lead), "tabId": TAB_ID},
                            "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}},
                            "fields": "bold,foregroundColor",
                        }
                    },
                })
            # Re-apply Rule 58 yellow highlights where phrase appears in rewritten text
            for yp in yellows:
                if not yp or len(yp) < 3:
                    continue
                m = re.search(re.escape(yp), new_txt, re.I)
                if m:
                    ops.append({
                        "op": "raw",
                        "raw_request": {
                            "updateTextStyle": {
                                "range": {"startIndex": s + m.start(), "endIndex": s + m.end(), "tabId": TAB_ID},
                                "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}},
                                "fields": "backgroundColor",
                            }
                        },
                    })
        tag = f"r63_full_{'_'.join(t.replace('.', '_') for t in topics_desc)}_{ci // chunk_size}"
        bf = SCRATCH / f"{tag}.json"
        bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        res = subprocess.run(f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}', shell=True, capture_output=True, text=True)
        print(f"  [{tag}] ({len(chunk)} paras, {len(ops)} reqs) rc={res.returncode}: {res.stdout.strip()}", flush=True)
        if res.returncode != 0:
            print(f"  ERROR: {res.stderr}", file=sys.stderr)
            sys.exit(1)
    print(f"APPLIED FULL RULE 63 REWRITE FOR {topics_desc}!", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--extract", type=str, default=None, help="Dump JSON path to extract prose from")
    ap.add_argument("--apply", nargs="+", default=None, help="Topics to apply rewritten prose for")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.extract:
        extract_all(Path(args.extract))
    if args.apply:
        apply_topics(args.apply, dry_run=args.dry_run)
