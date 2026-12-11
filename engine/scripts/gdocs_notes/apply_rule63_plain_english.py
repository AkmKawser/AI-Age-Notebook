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

# Exact whole-sentence / phrase plain-English rewrites (Rule 63)
EXACT_REWRITES = [
    (
        "The boundary between Identification, Authentication, and Authorization cuts horizontally across High-Level Design (choosing gateways, IdPs, and PDPs) and Application Architecture (request middleware ordering). That is, your edge gateway authenticates the caller first, while downstream services enforce fine-grained authorization near the data.",
        "You will see these three checks in two places in your system: the big-picture design (picking your front-door gateway and login server) and the app code itself (the order your code runs each check). Let us break that down. First, the front door of your system—called the API gateway—checks who the user really is. Next, the smaller service closer to your database checks whether that exact user is allowed to open that exact record. In simple words: the front door checks your ID card, and the room inside checks if you own that file.",
    ),
]

# Phrase-level plain-English replacements (case-preserving on first letter)
PHRASE_REWRITES = [
    (r"\bcuts horizontally across\b", "shows up across both"),
    (r"\bthe boundary between\b", "the line separating"),
    (r"\bdownstream services enforce fine-grained\b", "smaller services near your database check exact"),
    (r"\bfine-grained\b", "detailed"),
    (r"\bdecoupled\b", "kept separate"),
    (r"\bdecouple\b", "keep separate"),
    (r"\bconflating\b", "mixing up"),
    (r"\bconflate\b", "mix up"),
    (r"\bephemeral\b", "short-lived"),
    (r"\bimmutable\b", "write-once (cannot be changed)"),
    (r"\bexfiltration\b", "data theft"),
    (r"\blateral movement\b", "moving sideways to other servers"),
    (r"\bmitigates\b", "blocks"),
    (r"\bmitigate\b", "block"),
    (r"\bmitigating\b", "blocking"),
    (r"\bremediation\b", "fix"),
    (r"\bdeterministic\b", "predictable"),
    (r"\bindistinguishable\b", "identical"),
    (r"\bdisparate\b", "separate"),
    (r"\bparadigm\b", "approach"),
    (r"\bcryptographically\b", "mathematically (using keys)"),
    (r"\badversarial\b", "attacker"),
    (r"\bgranularity\b", "level of detail"),
    (r"\bproliferate\b", "pile up"),
    (r"\bnon-repudiation\b", "tamper-proof proof of who acted"),
]


def match_case(orig: str, repl: str) -> str:
    if orig and orig[0].isupper() and repl and repl[0].islower():
        return repl[0].upper() + repl[1:]
    return repl


def is_code_para(p: dict) -> bool:
    for e in p.get("elements", []):
        font = e.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "")
        if "Consolas" in font or "Courier" in font:
            return True
    return False


def build_edits(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])

    cur = None
    edits = []  # (start_idx, end_idx, old, new, topic)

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
        assert p_start > 84000, f"Safety guard: index {p_start} inside 1.1/1.2!"

        # Check exact whole-sentence rewrites first
        used_spans = []
        for old_s, new_s in EXACT_REWRITES:
            pos = raw.find(old_s)
            if pos != -1:
                s, e = p_start + pos, p_start + pos + len(old_s)
                used_spans.append((s, e))
                edits.append((s, e, old_s, new_s, cur))

        # Check phrase-level plain-English rewrites
        for pat_str, repl in PHRASE_REWRITES:
            for m in re.finditer(pat_str, raw, re.I):
                s, e = p_start + m.start(), p_start + m.end()
                if any(not (e <= us or s >= ue) for us, ue in used_spans):
                    continue
                old_tok = raw[m.start():m.end()]
                new_tok = match_case(old_tok, repl)
                used_spans.append((s, e))
                edits.append((s, e, old_tok, new_tok, cur))

    # Sort strictly descending by startIndex so no edit shifts a later edit!
    edits.sort(key=lambda x: x[0], reverse=True)
    return edits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-file", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    edits = build_edits(Path(args.dump_file))
    print(f"Prepared {len(edits)} Rule 63 plain-English rewrites across 11 notes (1.3 and 2.1..2.10).")
    if args.dry_run:
        for s, e, old, new, t in edits[:20]:
            print(f"  [{t} @ {s}] {old[:45]!r} -> {new[:55]!r}")
        if len(edits) > 20:
            print(f"  ... ({len(edits) - 20} more)")
        return

    ops = []
    for s, e, old, new, t in edits:
        ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}}}})
        ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": s, "tabId": TAB_ID}, "text": new}}})

    bf = SCRATCH / "apply_rule63_batch.json"
    bf.write_text(json.dumps(ops, indent=2), encoding="utf-8")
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
    print("RULE 63 PLAIN-ENGLISH SIMPLIFICATION COMPLETE!")


if __name__ == "__main__":
    main()
