"""Standardize all Lens 1 headings across Overview Google Docs to '4. Lens 1 — Follow ...'
and ensure 03. Networking's 'How to read Diagram 1:' matches its vertical Alex Xu diagram.
"""

import json
import subprocess
import time
from pathlib import Path

SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")

REPLACEMENTS = [
    ("01. Data", "1a8JVatYJFv5XzLKvqWWqP0fsiOX8AyzGcBCYbPopB9g", [
        ("4. Following Data From App to Disk", "4. Lens 1 — Follow Data From App to Disk"),
    ]),
    ("02. Operating Systems", "1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0", [
        ("2. Following a Request Inside One Server (Relationship Map & Flow)", "2. Relationship Map & Lens 1 — Follow a Request"),
    ]),
    ("03. Networking", "1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg", [
        ("4. Following a Request", "4. Lens 1 — Follow a Request"),
        (
            "How to read Diagram 1: Follow the top row left to right from 0.1 Networking & DNS to 0.2 TCP, UDP & Sockets and 0.3 TLS & HTTPS. Then follow the arrow down to the bottom row: 0.4 Proxies & Load Balancing, 0.5 Network Performance & HTTP/3 (QUIC), and 0.6 Real-Time & Streaming Networking.",
            "How to read Diagram 1: Start at Client Device (with incoming bridge from 02. Operating Systems and outgoing bridge to 04. API · 07. Security). Follow arrow 1 to DNS & Anycast (0.1), arrow 2 through TCP + TLS Handshake (0.2, 0.3) to CDN / Load Balancer (0.4), and arrows 3–5 down to QUIC / HTTP3 (0.5), WebSockets / SSE (0.6), and TLS Certificates (0.3).",
        ),
    ]),
    ("04. API", "1NrS0ZWeRtBGtZZlkju5IhkX0YF-_dIvE30GNH6sgLiA", [
        ("4. Following a Request Through the API Layer", "4. Lens 1 — Follow a Request Through the API Layer"),
    ]),
    ("05. Backend Communication Design Patterns", "1QRIBhPubRxBDf1e40OAnn9p3TwiFrgeK5xqNhVn6_8I", [
        ("4. Following an Async Order Across Communication Patterns", "4. Lens 1 — Follow an Async Order Across Communication Patterns"),
    ]),
    ("06. Database", "1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI", [
        ("4. Following a Write & Query Inside One Database", "4. Lens 1 — Follow a Write & Query Inside One Database"),
    ]),
    ("07. Security and IAM", "18a-cHuwQOf_36V9vtx3LJ0xIgQLAKj12Q5wV5dECGyg", [
        ("4. Following an Authenticated Request (AuthN -> AuthZ)", "4. Lens 1 — Follow an Authenticated Request (AuthN -> AuthZ)"),
    ]),
    ("08. Software Architecture & Principles", "1XrMioKJ1TpE71mQS-RQaEuKuEi1XGo6uXAir5GQxRQ8", [
        ("4. Following a Feature Through Architecture Layers", "4. Lens 1 — Follow a Feature Through Architecture Layers"),
    ]),
    ("09. Frameworks, Frontend & Tech Stack", "1ucxhmKQjyQIve7-09H7640NMla8CCBydbFL_VhYggnI", [
        ("4. Following a Request From Frontend UI to Backend Framework", "4. Lens 1 — Follow a Request From Frontend UI to Backend Framework"),
    ]),
    ("10. Testing", "1EC0wLvEJDLHOle2Bo7ym5YabZhhDr5-Ym_CTrXd2wkM", [
        ("4. Following a Change Through Automated & Load Testing", "4. Lens 1 — Follow a Change Through Automated & Load Testing"),
    ]),
    ("11. SDLC", "1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8", [
        ("4. Following a Code Change From RFC to Production", "4. Lens 1 — Follow a Code Change From RFC to Production"),
    ]),
    ("12. Cloud Computing", "1MtjaUkBRzzyHvypGchm-SQ9MtaR54cjkPSEi7w7RLNk", [
        ("4. Following a Request Inside Production Cloud Infrastructure", "4. Lens 1 — Follow a Request Inside Production Cloud Infrastructure"),
    ]),
    ("3. Projects", "17Y_gEChR1se75zkflVool1hzxDBDVDODMGz7ILEYgc4", [
        ("4. Following One Product From MVP to Millions of Users", "4. Lens 1 — Follow One Product From MVP to Millions of Users"),
    ]),
]


def main() -> None:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    for folder, doc_id, pairs in REPLACEMENTS:
        d = json.loads(subprocess.check_output(f"gdocs readonly read {doc_id} --json", shell=True))
        tab_id = d["tabs"][0]["tabProperties"]["tabId"]
        ops = [
            {
                "op": "raw",
                "raw_request": {
                    "replaceAllText": {
                        "containsText": {"text": old, "matchCase": True},
                        "replaceText": new,
                        "tabsCriteria": {"tabIds": [tab_id]},
                    }
                },
            }
            for old, new in pairs
        ]
        p = SCRATCH / f"l1_{doc_id[:8]}.json"
        p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
        out = subprocess.check_output(f'gdocs mutate batch {doc_id} -f "{p}" --tab {tab_id}', shell=True, text=True).strip()
        p.unlink(missing_ok=True)
        print(f"[Renamed Lens 1] {folder}: {out.splitlines()[-1]}", flush=True)
        time.sleep(0.3)


if __name__ == "__main__":
    main()
