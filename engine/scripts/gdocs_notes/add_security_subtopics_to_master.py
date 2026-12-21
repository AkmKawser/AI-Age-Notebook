"""Insert all 6 Security and IAM sub-subtopic rows (1.4.1–1.4.6) directly beneath row 1.4
in System Design — Master Outline & Document Directory (tab t.avot8g27g9t9).
"""

import json, subprocess, tempfile, os

DOC_ID = "1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY"
TAB_ID = "t.avot8g27g9t9"

FUND_FOLDER_URL = "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx"
SEC_FOLDER_URL = "https://drive.google.com/drive/folders/1PWQzVeO_7LqKsc30I55XMsr9o18d3c0I"
SEC_MAIN_DOC_URL = "https://docs.google.com/document/d/1VXGqTgVZV6illasdMG_l1jk0crKA1AeoCNWSYF60h4E/edit?tab=t.0"

LINK_BLUE = {"red": 0.067, "green": 0.333, "blue": 0.800}
BODY = {"red": 0.118, "green": 0.161, "blue": 0.231}
SLATE = {"red": 0.392, "green": 0.455, "blue": 0.545}

SUBTOPICS = [
    ("1.4.1", "0.2 IAM Foundations, CIA Triad, Zero-Trust & STRIDE Threat Modeling"),
    ("1.4.2", "0.3 Authentication (AuthN): Passwords, Hashing/Salting, MFA, Passkeys & Non-Web Auth"),
    ("1.4.3", "0.4 Session & Token Mechanics: Stateful Sessions, JWT, PASETO, Phantom Tokens & HMAC"),
    ("1.4.4", "0.5 Federated Identity & SSO: OAuth 2.0/2.1, PKCE, OIDC, SAML 2.0 & SCIM 2.0"),
    ("1.4.5", "0.6 Authorization (AuthZ): ACL, RBAC, ABAC, ReBAC (Zanzibar), OPA/Cedar & Postgres RLS"),
    ("1.4.6", "0.7 Applied Cryptography, Envelope Encryption (KMS/HSM), Vault & SPIFFE/SPIRE"),
]


def run(cmd: str) -> str:
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(f"Failed: {cmd}\n{res.stderr or res.stdout}")
    return res.stdout


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def batch(reqs: list) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(reqs, f)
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
    if any(code in existing for code, _ in SUBTOPICS):
        print("Rows 1.4.1+ already exist; skipping.")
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
        code, title = SUBTOPICS[offset]
        row = tbl1["tableRows"][ri_14 + 1 + offset]
        vals = [code, "1. Fundamentals", "Security and IAM", title, "Planned"]
        links = [None, FUND_FOLDER_URL, SEC_FOLDER_URL, SEC_MAIN_DOC_URL, None]
        for ci in reversed(range(5)):
            c_idx = row["tableCells"][ci]["content"][0]["startIndex"]
            txt = vals[ci]
            fill_reqs.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": TAB_ID}, "text": txt}}})
            if links[ci]:
                st = {"bold": False, "foregroundColor": {"color": {"rgbColor": LINK_BLUE}}, "link": {"url": links[ci]}, "underline": True}
                flds = "bold,foregroundColor,link,underline"
            elif ci == 4:
                st = {"bold": True, "foregroundColor": {"color": {"rgbColor": SLATE}}}
                flds = "bold,foregroundColor"
            else:
                st = {"bold": (ci == 0), "foregroundColor": {"color": {"rgbColor": BODY}}}
                flds = "bold,foregroundColor"
            fill_reqs.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": TAB_ID}, "textStyle": st, "fields": flds}}})
    batch(fill_reqs)
    print(f"[DONE] Inserted {len(SUBTOPICS)} Security and IAM sub-subtopic rows (1.4.1–1.4.6)!")


if __name__ == "__main__":
    main()
