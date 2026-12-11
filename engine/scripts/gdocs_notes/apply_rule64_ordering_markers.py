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
INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}

# Comprehensive Rule 64 patterns:
# 1. "First is <Label>:", "Second is <Label>:", "Third is <Label>:", "Step 1 — <Label>:" (sentence start)
ORD_COLON_PAT = re.compile(
    r"(?:^|(?<=\.\s)|(?<=!\s)|(?<=\?\s)|(?<=:\s))("
    r"(?:First|Second|Third|Fourth|Fifth|Firstly|Secondly|Thirdly|Step\s+\d+|Stage\s+\d+)"
    r"(?:\s+is\s+[A-Za-z0-9\s,'()/-]{2,45}:|\s*[:,])"
    r")"
)
# 2. Standalone sentence-start ordering words (with or without comma): First, Second, Third, Fourth, Fifth, Firstly, Secondly, Thirdly, Next, Finally, Step N, Stage N
ORD_WORD_PAT = re.compile(
    r"(?:^|(?<=\.\s)|(?<=!\s)|(?<=\?\s)|(?<=\s))("
    r"Step\s+\d+:?|Stage\s+\d+:?|"
    r"(?:First|Second|Third|Fourth|Fifth|Firstly|Secondly|Thirdly|Next|Finally)(?:,|(?=\s+(?:is|comes|the|you|we|it|your|a|an|this|that|our|every|never|always|check|verify|run|send|use)))"
    r")"
)
# 3. Leading numbered step items ("1. ", "2. ", "3. ")
LEAD_NUM_PAT = re.compile(r"^(\d+\.\s)")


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


def build_requests(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])

    cur = None
    reqs = []
    per_topic = {t: 0 for t in TARGETS}
    samples = []

    for el in content:
        if "paragraph" not in el:
            continue
        p = el["paragraph"]
        st = p.get("paragraphStyle", {}).get("namedStyleType", "")
        raw = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", []))
        txt = raw.strip()
        if st == "HEADING_1":
            cur = next((t for t in TARGETS if txt.startswith(t + " ")), None)
            continue
        if not cur or st != "NORMAL_TEXT" or not txt or txt.startswith("Diagram ") or is_code_para(p):
            continue

        p_start = el["startIndex"]
        assert p_start > 84000, f"Safety guard: {p_start} inside 1.1/1.2!"
        used = []

        def add_span(rs, re_end, matched_text):
            s, e = p_start + rs, p_start + re_end
            if any(not (e <= us or s >= ue) for us, ue in used):
                return
            used.append((s, e))
            reqs.append({
                "op": "raw",
                "raw_request": {
                    "updateTextStyle": {
                        "range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID},
                        "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}},
                        "fields": "bold,foregroundColor",
                    }
                },
            })
            per_topic[cur] += 1
            if len(samples) < 25 and ("is " in matched_text or cur == "2.4"):
                samples.append((cur, s, matched_text))

        # 1. Leading "1. ", "2. ", ...
        m_lead = LEAD_NUM_PAT.match(raw)
        if m_lead:
            add_span(m_lead.start(1), m_lead.end(1), m_lead.group(1))

        # 2. "First is Salting:", "Second is Key Stretching...:", "Step 1:"
        for m in ORD_COLON_PAT.finditer(raw):
            add_span(m.start(1), m.end(1), m.group(1))

        # 3. Any other ordering word ("First", "Second", "Third", "Step 1", "Stage 2", "Next", "Finally")
        for m in ORD_WORD_PAT.finditer(raw):
            add_span(m.start(1), m.end(1), m.group(1))

    return reqs, per_topic, samples


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-file", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    reqs, per_topic, samples = build_requests(Path(args.dump_file))
    for t in TARGETS:
        print(f"  [{t}] {per_topic[t]:3d} ordering markers styled Bold Indigo")
    print(f"TOTAL RULE 64 MARKERS: {len(reqs)} across 11 topics.")
    print("SAMPLES (including 2.4 & 'First is ...'):")
    for s in samples[:20]:
        print(" ", s)
    if args.dry_run:
        return

    chunk_size = 450
    for ci in range(0, len(reqs), chunk_size):
        chunk = reqs[ci:ci + chunk_size]
        bf = SCRATCH / f"apply_rule64_v2_{ci // chunk_size}.json"
        bf.write_text(json.dumps(chunk, indent=2), encoding="utf-8")
        res = subprocess.run(
            f'gdocs mutate batch {DOC_ID} --file "{bf}" --tab {TAB_ID}',
            shell=True,
            capture_output=True,
            text=True,
        )
        print(f"  [batch {ci // chunk_size}] ({len(chunk)} reqs) rc={res.returncode}: {res.stdout.strip()}", flush=True)
        if res.returncode != 0:
            print(f"ERROR: {res.stderr}", file=sys.stderr)
            sys.exit(1)
    print("RULE 64 v2 ORDERING MARKERS COMPLETE!", flush=True)


if __name__ == "__main__":
    main()
