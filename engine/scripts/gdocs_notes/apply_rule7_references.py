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

# Keywords to locate the most relevant body sentence in sections 1..20 for each reference [1]..[4]
REF_KEYWORDS = {
    "1.3": [["800-63", "Zero Trust", "assurance"], ["Okta", "Auth0", "CIAM"], ["SPIFFE", "SPIRE", "SVID"], ["OWASP", "issuer", "plane"]],
    "2.1": [["800-63A", "IAL", "Resolution"], ["30107", "liveness", "PAD", "presentation"], ["18013", "mDL", "wallet"], ["FIDO", "Passkey", "binding"]],
    "2.2": [["6749", "OAuth", "RFC 9700"], ["OpenID", "OIDC", "ID Token"], ["OWASP", "BOLA", "IDOR"], ["9110", "401", "403"]],
    "2.3": [["800-63B", "AAL", "assurance"], ["8176", "amr"], ["WebAuthn", "FIDO", "biometric"], ["6238", "TOTP"]],
    "2.4": [["9106", "Argon2"], ["OWASP", "19 MiB", "memory"], ["800-63B", "5.1.1", "salted"], ["Dropbox", "pepper", "KMS"]],
    "2.5": [["800-63B", "800-63-4", "rotation"], ["Pwned", "HIBP", "k-Anonymity"], ["OWASP", "rate limit", "throttl"], ["zxcvbn", "entropy"]],
    "2.6": [["800-63B", "AAL2", "SMS"], ["6238", "TOTP", "HMAC"], ["CISA", "phishing-resistant", "FIDO"], ["WebAuthn", "origin-bound"]],
    "2.7": [["WebAuthn", "Conditional UI", "W3C"], ["CTAP", "caBLE", "hybrid"], ["Passkeys.dev", "synced", "Apple"], ["SimpleWebAuthn", "py_webauthn", "CBOR"]],
    "2.8": [["800-63B", "6.1.2", "symmetry", "parity"], ["OWASP", "Forgot Password", "hashed"], ["Passkey", "multi-device", "backup"], ["PortSwigger", "Host header", "Host-header"]],
    "2.9": [["4120", "Kerberos", "KDC"], ["OpenSSH", "certkeys", "TrustedUserCA"], ["7677", "SCRAM", "PostgreSQL"], ["PAM", "Linux-PAM", "pam_"]],
    "2.10": [["8446", "TLS 1.3", "CertificateVerify"], ["8705", "x5t#S256", "bound"], ["5280", "SAN", "EKU"], ["SPIFFE", "Istio", "Envoy"]],
}

INDIGO_RGB = {"red": 0.1882353, "green": 0.18039216, "blue": 0.50980395}


def is_code_or_caption(p: dict, txt: str) -> bool:
    if not txt or txt.startswith("Diagram ") or txt.startswith("Source attribution:"):
        return True
    # Skip code boxes (teal left border / Consolas font)
    bg = p.get("paragraphStyle", {}).get("shading", {}).get("backgroundColor", {}).get("color", {}).get("rgbColor", {})
    if bg and abs(bg.get("red", 0) - 0.949) < 0.02 and abs(bg.get("blue", 0) - 0.969) < 0.02:
        return True
    for e in p.get("elements", []):
        font = e.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "")
        if "Consolas" in font or "Courier" in font:
            return True
    return False


def find_insert_pos_in_para(el: dict, txt: str) -> int:
    """Find a clean position right before the final period (or end of paragraph text before newline)."""
    s = el["startIndex"]
    e = el["endIndex"]  # e-1 is '\n'
    raw = "".join(x.get("textRun", {}).get("content", "") for x in el["paragraph"].get("elements", []))
    raw_no_nl = raw.rstrip("\n")
    if raw_no_nl.endswith("."):
        return s + len(raw_no_nl) - 1
    return s + len(raw_no_nl)


def build_edits(dump_path: Path):
    doc = load_doc_json(dump_path)
    content = doc.get("body", doc).get("content", [])

    # Partition elements by target topic
    topic_elems = {t: [] for t in TARGETS}
    cur = None
    for el in content:
        if "paragraph" in el:
            p = el["paragraph"]
            st = p.get("paragraphStyle", {}).get("namedStyleType", "")
            txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
            if st == "HEADING_1":
                cur = next((t for t in TARGETS if txt.startswith(t + " ")), None)
        if cur:
            topic_elems[cur].append(el)

    # Collect atomic edit groups keyed by sort_index (strictly descending execution!)
    # Each entry: (sort_index, description, list_of_raw_requests_in_order)
    edits = []

    for t in TARGETS:
        elems = topic_elems[t]
        assert elems, f"Topic {t} not found!"
        top_src = None
        h21 = None
        ref_table = None
        body_paras = []
        in21 = False

        for el in elems:
            if "paragraph" in el:
                p = el["paragraph"]
                st = p.get("paragraphStyle", {}).get("namedStyleType", "")
                txt = "".join(e.get("textRun", {}).get("content", "") for e in p.get("elements", [])).strip()
                if txt.startswith("Source attribution:") and top_src is None:
                    top_src = el
                elif st == "HEADING_2" and txt.startswith("21."):
                    h21 = el
                    in21 = True
                elif not in21 and st == "NORMAL_TEXT" and not is_code_or_caption(p, txt) and len(txt) > 50:
                    body_paras.append((el, txt))
            elif "table" in el and in21 and ref_table is None:
                ref_table = el

        assert top_src is not None, f"{t}: missing top Source attribution"
        assert h21 is not None, f"{t}: missing Heading 21"
        assert ref_table is not None, f"{t}: missing Step 21 Reference table"
        assert len(ref_table["table"]["tableRows"]) == 5, f"{t}: Step 21 table does not have 5 rows"

        # 1. Top Source attribution deletion
        ts, te = top_src["startIndex"], top_src["endIndex"]
        assert ts > 84000, f"Safety guard: {t} top_src {ts} inside 1.1/1.2!"
        edits.append((
            ts,
            f"{t} DELETE top Source attribution [{ts}:{te}]",
            [{"deleteContentRange": {"range": {"startIndex": ts, "endIndex": te, "tabId": TAB_ID}}}],
        ))

        # 2. Inline citations [1]..[4] in sections 1..20 (distinct paragraphs so no index collision)
        used_starts = set()
        kw_groups = REF_KEYWORDS[t]
        for ref_num, kws in enumerate(kw_groups, 1):
            chosen = None
            for el, txt in body_paras:
                if el["startIndex"] in used_starts:
                    continue
                if any(kw.lower() in txt.lower() for kw in kws):
                    chosen = (el, txt)
                    break
            if chosen is None:
                # Fallback to next unused substantive body paragraph
                for el, txt in body_paras:
                    if el["startIndex"] not in used_starts:
                        chosen = (el, txt)
                        break
            assert chosen is not None, f"{t}: could not place inline [{ref_num}]"
            el, txt = chosen
            used_starts.add(el["startIndex"])
            pos = find_insert_pos_in_para(el, txt)
            edits.append((
                pos,
                f"{t} INLINE [{ref_num}] @ {pos} ('{txt[:45]}...')",
                [{"insertText": {"location": {"index": pos, "tabId": TAB_ID}, "text": f" [{ref_num}]"}}],
            ))

        # 3. Rename Heading 21: "21. Sources and further reading" -> "21. References"
        h21_txt = "".join(e.get("textRun", {}).get("content", "") for e in h21["paragraph"]["elements"])
        assert h21_txt.startswith("21. Sources and further reading"), f"{t}: unexpected H21 '{h21_txt}'"
        hs = h21["startIndex"] + 4  # right after "21. "
        he = h21["endIndex"] - 1    # right before "\n"
        edits.append((
            hs,
            f"{t} RENAME H21 [{hs}:{he}] -> 'References'",
            [
                {"deleteContentRange": {"range": {"startIndex": hs, "endIndex": he, "tabId": TAB_ID}}},
                {"insertText": {"location": {"index": hs, "tabId": TAB_ID}, "text": "References"}},
            ],
        ))

        # 4. Prepend "[1] ".."[4] " to Col 0 of rows 1..4 in Step 21 Reference table (+ Rule 50 bold indigo styling)
        for r_idx in range(1, 5):
            row = ref_table["table"]["tableRows"][r_idx]
            cell0 = row["tableCells"][0]
            first_p = next(pe for pe in cell0["content"] if "paragraph" in pe)
            cs = first_p["startIndex"]
            prefix = f"[{r_idx}] "
            edits.append((
                cs,
                f"{t} REF_TABLE [{r_idx}] @ {cs}",
                [
                    {"insertText": {"location": {"index": cs, "tabId": TAB_ID}, "text": prefix}},
                    {
                        "updateTextStyle": {
                            "range": {"startIndex": cs, "endIndex": cs + len(prefix), "tabId": TAB_ID},
                            "textStyle": {
                                "bold": True,
                                "fontSize": {"magnitude": 10, "unit": "PT"},
                                "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}},
                            },
                            "fields": "bold,fontSize,foregroundColor",
                        }
                    },
                ],
            ))

    # Sort strictly descending by sort_index so no earlier edit ever shifts a later edit's index!
    edits.sort(key=lambda x: x[0], reverse=True)
    # Sanity check: all sort_indices are strictly unique
    idxs = [e[0] for e in edits]
    assert len(idxs) == len(set(idxs)), "Index collision detected!"
    return edits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-file", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    edits = build_edits(Path(args.dump_file))
    print(f"Prepared {len(edits)} surgical Rule 7 edits across 11 topics (highest={edits[0][0]} -> lowest={edits[-1][0]}).")
    if args.dry_run:
        for idx, desc, _ in edits[:25]:
            print(f"  {desc}")
        print(f"  ... ({len(edits) - 25} more)")
        return

    ops = []
    for _, _, raw_reqs in edits:
        for r in raw_reqs:
            ops.append({"op": "raw", "raw_request": r})

    batch_file = SCRATCH / "rule7_migration_batch.json"
    batch_file.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(f"Writing {len(ops)} raw requests to {batch_file} and executing via gdocs mutate batch...")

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
    print("RULE 7 MIGRATION COMPLETE!")


if __name__ == "__main__":
    main()
