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

# Rule 58: Warm readable study-note yellow highlighter (#FFF59D)
YELLOW_RGB = {"red": 1.0, "green": 0.9607843, "blue": 0.6156863}

# High-signal domain phrases per topic to highlight where they appear in NORMAL_TEXT body paragraphs
TOPIC_PHRASES = {
    "1.3": [
        "three distinct identity planes",
        "Workforce IAM",
        "Customer IAM",
        "Workload IAM",
        "short-lived cryptographic credentials",
        "fail closed",
        "blast radius",
        "SCIM",
        "On-Behalf-Of",
        "never mix",
        "issuer-pinned",
    ],
    "2.1": [
        "Resolution, Validation, and Verification",
        "Identity Assurance Level",
        "IAL1, IAL2, and IAL3",
        "HMAC blind index",
        "fail closed",
        "liveness detection",
        "selective-disclosure",
        "purge raw",
        "before login",
        "deepfake",
    ],
    "2.2": [
        "Identification claims who",
        "Authentication proves",
        "Authorization decides",
        "401 Unauthorized",
        "403 Forbidden",
        "Broken Object Level Authorization",
        "IDOR",
        "never trust",
        "ID Token",
        "Access Token",
        "fail closed",
    ],
    "2.3": [
        "Something You Know",
        "Something You Have",
        "Something You Are",
        "two independent factor families",
        "phishing-resistant",
        "origin-bound",
        "biometric stays local",
        "NIST AAL",
        "amr claim",
        "reverse-proxy phishing",
    ],
    "2.4": [
        "Argon2id",
        "memory-hard",
        "per-user random salt",
        "KMS pepper",
        "never decrypt",
        "progressive re-hashing",
        "72-byte truncation",
        "constant-time",
        "19 MiB",
        "memory-DoS",
    ],
    "2.5": [
        "length over complexity",
        "breach blocklist",
        "k-Anonymity",
        "5-character SHA-1 prefix",
        "never force periodic rotation",
        "allow paste",
        "password managers",
        "zxcvbn",
        "NIST SP 800-63B",
        "rate limiting",
    ],
    "2.6": [
        "Adversary-in-the-Middle",
        "Push Fatigue",
        "Number Matching",
        "phishing-resistant",
        "single-use",
        "anti-replay",
        "pre-auth token",
        "step-up authentication",
        "FIDO2",
        "KMS",
    ],
    "2.7": [
        "origin-bound",
        "phishing-resistant",
        "rpIdHash",
        "Discoverable",
        "single-use challenge",
        "GETDEL",
        "User Verification",
        "signCount",
        "AAGUID",
        "synced passkeys",
    ],
    "2.8": [
        "Assurance Symmetry",
        "recovery parity",
        "non-enumerating",
        "SHA-256",
        "POST",
        "hardcoded",
        "Host header",
        "active sessions",
        "cooling-off",
        "antivirus",
    ],
    "2.9": [
        "TrustedUserCAKeys",
        "offline verification",
        "short-lived SSH certificates",
        "Ticket-Granting Ticket",
        "Kerberoasting",
        "SCRAM-SHA-256",
        "sslmode=verify-full",
        "clock skew",
        "IAM database authentication",
        "PAM",
    ],
    "2.10": [
        "bidirectional authentication",
        "Private CA",
        "CertificateVerify",
        "SAN URI",
        "clientAuth EKU",
        "x5t#S256",
        "STRICT mTLS",
        "strip external XFCC",
        "HTTP/2",
        "short-lived",
    ],
}


def is_excluded_para(p: dict, txt: str) -> bool:
    if not txt or txt.startswith("Diagram ") or txt.startswith("Source attribution:"):
        return True
    ps = p.get("paragraphStyle", {})
    if ps.get("namedStyleType", "") != "NORMAL_TEXT":
        return True
    # Skip code boxes (#F2F5F7) and amber Key idea: callouts (#FFF7D9)
    bg = ps.get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
    if bg and (bg.get("red", 0) > 0.5 or bg.get("green", 0) > 0.5 or bg.get("blue", 0) > 0.5):
        return True
    for e in p.get("elements", []):
        font = e.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "")
        if "Consolas" in font or "Courier" in font:
            return True
    return False


def build_highlight_requests(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])

    topic_paras = {t: [] for t in TARGETS}
    cur = None
    cur_sec = 0
    for el in content:
        if "paragraph" not in el:
            continue
        p = el["paragraph"]
        st = p.get("paragraphStyle", {}).get("namedStyleType", "")
        raw = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", []))
        txt = raw.strip()
        if st == "HEADING_1":
            cur = next((t for t in TARGETS if txt.startswith(t + " ")), None)
            cur_sec = 0
            continue
        if not cur:
            continue
        if st == "HEADING_2":
            m = re.match(r"^(\d+)\.", txt)
            cur_sec = int(m.group(1)) if m else 0
            continue
        if cur_sec == 21 or is_excluded_para(p, txt):
            continue
        topic_paras[cur].append((el["startIndex"], raw, cur_sec))

    reqs = []
    summary = {}
    for t in TARGETS:
        phrases = TOPIC_PHRASES[t]
        hits = []
        used_ranges = []
        for phrase in phrases:
            pat = re.compile(re.escape(phrase), re.IGNORECASE)
            found = False
            for p_start, raw, sec in topic_paras[t]:
                m = pat.search(raw)
                if not m:
                    continue
                hs = p_start + m.start()
                he = p_start + m.end()
                assert hs > 84000, f"Safety guard: {hs} inside 1.1/1.2!"
                # Avoid overlapping highlights in the same paragraph
                if any(not (he <= us or hs >= ue) for us, ue in used_ranges):
                    continue
                used_ranges.append((hs, he))
                hits.append((hs, he, raw[m.start():m.end()], sec))
                reqs.append({
                    "op": "raw",
                    "raw_request": {
                        "updateTextStyle": {
                            "range": {"startIndex": hs, "endIndex": he, "tabId": TAB_ID},
                            "textStyle": {
                                "backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}
                            },
                            "fields": "backgroundColor",
                        }
                    },
                })
                found = True
                break
        summary[t] = hits
    return reqs, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-file", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    reqs, summary = build_highlight_requests(Path(args.dump_file))
    total = sum(len(v) for v in summary.values())
    for t in TARGETS:
        sample = [h[2] for h in summary[t][:5]]
        print(f"  [{t}] {len(summary[t]):2d} yellow highlights: {sample}")
    print(f"TOTAL YELLOW HIGHLIGHTS: {total} across 11 topics.")

    if args.dry_run:
        return

    batch_file = SCRATCH / "yellow_highlights_batch.json"
    batch_file.write_text(json.dumps(reqs, indent=2), encoding="utf-8")
    res = subprocess.run(
        f'gdocs mutate batch {DOC_ID} --file "{batch_file}" --tab {TAB_ID}',
        shell=True,
        capture_output=True,
        text=True,
    )
    print(res.stdout)
    if res.returncode != 0:
        print("ERROR:", res.stderr, file=sys.stderr)
        sys.exit(res.returncode)
    print("YELLOW HIGHLIGHTER COMPLETE!")


if __name__ == "__main__":
    main()
