"""Insert ALL 20 Security and IAM sub-subtopics (13 Written with exact #heading= anchor links
+ 7 Planned parts 3–9) directly beneath row 1.4 in Master Outline (tab t.avot8g27g9t9).
"""

import json, subprocess, tempfile, os

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

FUND_FOLDER_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
SEC_FOLDER_URL = "https://drive.google.com/drive/folders/1PWQzVeO_7LqKsc30I55XMsr9o18d3c0I"
SEC_BASE = "https://docs.google.com/document/d/1VXGqTgVZV6illasdMG_l1jk0crKA1AeoCNWSYF60h4E/edit?tab=t.0"

LINK_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
BODY = {"red": 0.118, "green": 0.161, "blue": 0.231}
GREEN = {"red": 0.086, "green": 0.639, "blue": 0.290}
SLATE = {"red": 0.392, "green": 0.455, "blue": 0.545}

SUBTOPICS = [
    ("1.4.1.1", "1.1 IAM basics", f"{SEC_BASE}#heading=h.ict37uu3edg6", "Written"),
    ("1.4.1.2", "1.2 IdP, PEP and PDP", f"{SEC_BASE}#heading=h.l3do9smhkisb", "Written"),
    ("1.4.1.3", "1.3 Workforce, Customer and Workload IAM", f"{SEC_BASE}#heading=h.ooaz9mt6i7s9", "Written"),
    ("1.4.2.1", "2.1 Identity proofing", f"{SEC_BASE}#heading=h.zdb6576e2zt0", "Written"),
    ("1.4.2.2", "2.2 Identification, authentication and authorization", f"{SEC_BASE}#heading=h.40mnqm2z4q38", "Written"),
    ("1.4.2.3", "2.3 The authentication factors", f"{SEC_BASE}#heading=h.82px7fj31r7x", "Written"),
    ("1.4.2.4", "2.4 Password storage", f"{SEC_BASE}#heading=h.uuuypyimy491", "Written"),
    ("1.4.2.5", "2.5 Password policy and NIST 800-63B", f"{SEC_BASE}#heading=h.y6tptt37givh", "Written"),
    ("1.4.2.6", "2.6 Multi-factor authentication (MFA)", f"{SEC_BASE}#heading=h.ab580hejqcgz", "Written"),
    ("1.4.2.7", "2.7 Passkeys (WebAuthn and FIDO2)", f"{SEC_BASE}#heading=h.38qsl223s312", "Written"),
    ("1.4.2.8", "2.8 Account recovery", f"{SEC_BASE}#heading=h.a4azpemwzmz", "Written"),
    ("1.4.2.9", "2.9 OS, SSH, Kerberos and database authentication", f"{SEC_BASE}#heading=h.miy2cqrendv7", "Written"),
    ("1.4.2.10", "2.10 Mutual TLS (mTLS)", f"{SEC_BASE}#heading=h.e896n84nuuob", "Written"),
    ("1.4.3", "3. Sessions and tokens (Stateful, JWT, PASETO, Phantom Tokens, API Keys, HMAC)", SEC_BASE, "Planned"),
    ("1.4.4", "4. Federation and single sign-on (OAuth 2.0/2.1, PKCE, OIDC, SAML 2.0, SCIM 2.0)", SEC_BASE, "Planned"),
    ("1.4.5", "5. Authorization (ACL, RBAC, ABAC, ReBAC/Zanzibar, OPA/Cedar, Postgres RLS)", SEC_BASE, "Planned"),
    ("1.4.6", "6. Cryptography and secrets (Envelope Encryption, KMS/HSM, Vault, SPIFFE/SPIRE)", SEC_BASE, "Planned"),
    ("1.4.7", "7. Web and API attack defenses", SEC_BASE, "Planned"),
    ("1.4.8", "8. Cloud and infrastructure IAM", SEC_BASE, "Planned"),
    ("1.4.9", "9. Governance, detection and response", SEC_BASE, "Planned"),
]


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def batch(reqs: list) -> None:
    for i in range(0, len(reqs), 100):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(reqs[i:i + 100], f)
            tmp = f.name
        try:
            print(run(f'gdocs mutate batch {DOC_ID} --file "{tmp}" --tab {TAB_ID}'))
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)


def cell_text(cell: dict) -> str:
    return "".join(
        r.get("textRun", {}).get("content", "")
        for el in cell.get("content", [])
        if el.get("paragraph")
        for r in el["paragraph"].get("elements", [])
    ).strip()


def find_14(data: dict) -> tuple[int, int, dict]:
    for el in data.get("content", []):
        tbl = el.get("table")
        if not tbl:
            continue
        for ri, row in enumerate(tbl.get("tableRows", [])):
            cells = [cell_text(c) for c in row.get("tableCells", [])]
            if cells and cells[0] == "1.4":
                return el["startIndex"], ri, tbl
    raise RuntimeError("Row 1.4 not found")


def main() -> None:
    d0 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    t_start, ri_14, tbl0 = find_14(d0)
    existing = {cell_text(r["tableCells"][0]) for r in tbl0["tableRows"] if r.get("tableCells")}
    if any(code in existing for code, *_ in SUBTOPICS):
        print("Rows 1.4.x already exist; skipping.")
        return

    ins_reqs = [
        {"op": "raw", "raw_request": {"insertTableRow": {
            "tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": ri_14, "columnIndex": 0},
            "insertBelow": True,
        }}}
        for _ in SUBTOPICS
    ]
    batch(ins_reqs)

    d1 = json.loads(run(f"gdocs readonly dump-body {DOC_ID} --tab {TAB_ID} --json"))
    _, ri_14, tbl1 = find_14(d1)
    fill_reqs = []
    for offset in reversed(range(len(SUBTOPICS))):
        code, title, url, status = SUBTOPICS[offset]
        row = tbl1["tableRows"][ri_14 + 1 + offset]
        vals = [code, "1. Fundamentals", "Security and IAM", title, status]
        links = [None, FUND_FOLDER_URL, SEC_FOLDER_URL, url, None]
        for ci in reversed(range(5)):
            c_idx = row["tableCells"][ci]["content"][0]["startIndex"]
            txt = vals[ci]
            fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
            if links[ci]:
                st = {"bold": False, "foregroundColor": {"color": {"rgbColor": LINK_BLUE}}, "link": {"url": links[ci]}, "underline": True}
                flds = "bold,foregroundColor,link,underline"
            elif ci == 4:
                fg = GREEN if status == "Written" else SLATE
                st = {"bold": True, "foregroundColor": {"color": {"rgbColor": fg}}}
                flds = "bold,foregroundColor"
            else:
                st = {"bold": (ci == 0), "foregroundColor": {"color": {"rgbColor": BODY}}}
                flds = "bold,foregroundColor"
            fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": TAB_ID}, "textStyle": st, "fields": flds}}})
    batch(fill_reqs)
    print(f"[DONE] Inserted {len(SUBTOPICS)} Security and IAM sub-subtopics (13 Written + 7 Planned)!")


if __name__ == "__main__":
    main()
