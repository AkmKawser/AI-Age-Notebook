import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_topic_images import load_doc_json

TARGETS = ["1.3", "2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10"]

HEAVY_WORDS = [
    r"cuts horizontally across",
    r"the boundary between",
    r"downstream services enforce fine-grained",
    r"orthogonal",
    r"exfiltration",
    r"lateral movement",
    r"non-repudiation",
    r"deterministic",
    r"disparate",
    r"proliferat\w+",
    r"mitigat\w+",
    r"remediat\w+",
    r"adversarial",
    r"granularity",
    r"indistinguishable",
    r"ephemeral",
    r"immutable",
    r"attestation",
    r"cryptographic\w*",
    r"fine-grained",
    r"decoupl\w+",
    r"conflat\w+",
    r"paradigm",
    r"encompass\w+",
    r"inherent\w*",
]
PAT = re.compile("|".join(HEAVY_WORDS), re.I)

doc = load_doc_json(Path(sys.argv[1]))
content = doc.get("body", doc).get("content", [])

cur = None
counts = {t: 0 for t in TARGETS}
total_hits = 0
samples = []

for el in content:
    if "paragraph" not in el:
        continue
    p = el["paragraph"]
    st = p.get("paragraphStyle", {}).get("namedStyleType", "")
    txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
    if st == "HEADING_1":
        cur = next((t for t in TARGETS if txt.startswith(t + " ")), None)
        continue
    if not cur or st != "NORMAL_TEXT" or not txt or txt.startswith("Diagram "):
        continue
    # Skip code boxes
    if any("Consolas" in e.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "") for e in p.get("elements", [])):
        continue
    matches = PAT.findall(txt)
    if matches:
        counts[cur] += len(matches)
        total_hits += len(matches)
        if len(samples) < 25:
            samples.append((cur, el["startIndex"], sorted(set(m.lower() for m in matches)), txt[:110]))

for t in TARGETS:
    print(f"  [{t}] {counts[t]:3d} heavy-word hits")
print(f"TOTAL HEAVY-WORD HITS: {total_hits}")
print("\nSAMPLES:")
for s in samples[:15]:
    print(" ", s)
