"""Retroactively apply ALL universal rules (Rules 44, 54, 56, 58, 63, 64, 82, 83, 88, 94)
to 0.5 Domain, DNS & Web Hosting (1rSOY_vtRbSOjVbNGc13C1Ry_IIlnHnGY4VXMNAP5k_4).

Fixes:
- Rule 82: Replaces compressed DNS lookup sentences with 'Anatomy Before Action' stepping stones
  and adds plain-English inline definitions inside (...) for unfamiliar terms.
- Rule 83: Styles EVERY inline bracketed definition (...) in Blue (#1D4ED8) across body prose,
  callouts, and table cells (never inside Consolas code blocks).
- Rule 58: Applies 10 selective Yellow (#FFF59D) highlights on high-signal takeaways.
- Rule 64: Styles all sequential/lead-in markers in Bold Indigo (#302E82).
- Rule 56: Styles Col 0 Bold Indigo (#302E82), #475469 Bold White header, #F2F5FA zebra rows, 648pt.
- Rule 44: Inserts a blank NORMAL_TEXT spacer paragraph after every table that lacks one.
- Rule 54: Enforces exact H1/H2/Caption/Callout/Code colors, borders, and spacing tokens.
"""

import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_quality_gate import postpublish_verify

DOC_ID = "1rSOY_vtRbSOjVbNGc13C1Ry_IIlnHnGY4VXMNAP5k_4"
TAB_ID = "t.0"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)

NAVY_RGB = {"red": 0.1216, "green": 0.2314, "blue": 0.5412}
H2_BG_RGB = {"red": 0.9490, "green": 0.9608, "blue": 0.9804}
H2_BORDER = {"color": {"color": {"rgbColor": {"red": 0.2784, "green": 0.3294, "blue": 0.4118}}}, "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 4.5, "unit": "PT"}}
CALLOUT_BG_RGB = {"red": 1.0, "green": 0.9686, "blue": 0.8510}
CALLOUT_BORDER = {"color": {"color": {"rgbColor": {"red": 0.7098, "green": 0.3294, "blue": 0.0392}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 4, "unit": "PT"}}
WORDS_BG_RGB = {"red": 0.9412, "green": 0.9725, "blue": 1.0}
WORDS_BORDER = {"color": {"color": {"rgbColor": {"red": 0.1137, "green": 0.3059, "blue": 0.8471}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 4, "unit": "PT"}}
DIAG_READ_BG_RGB = {"red": 0.8784, "green": 0.9490, "blue": 0.9961}
DIAG_READ_BORDER = {"color": {"color": {"rgbColor": {"red": 0.0078, "green": 0.5176, "blue": 0.7804}}}, "dashStyle": "SOLID", "padding": {"magnitude": 6, "unit": "PT"}, "width": {"magnitude": 3.5, "unit": "PT"}}
CODE_BG_RGB = {"red": 0.9490, "green": 0.9608, "blue": 0.9686}
CODE_BORDER = {"color": {"color": {"rgbColor": {"red": 0.0588, "green": 0.4588, "blue": 0.4314}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 3, "unit": "PT"}}
CELL_BORDER = {"color": {"color": {"rgbColor": {"red": 0.7961, "green": 0.8353, "blue": 0.8824}}}, "width": {"magnitude": 0.5, "unit": "PT"}, "dashStyle": "SOLID"}
HDR_RGB = {"red": 0.2784, "green": 0.3294, "blue": 0.4118}
ZEBRA_RGB = {"red": 0.9490, "green": 0.9608, "blue": 0.9804}
WHITE_RGB = {"red": 1.0, "green": 1.0, "blue": 1.0}
BLUE_RGB = {"red": 0.1137, "green": 0.3059, "blue": 0.8471}   # #1D4ED8 (Rule 83)
INDIGO_RGB = {"red": 0.1882, "green": 0.1804, "blue": 0.5098} # #302E82 (Rule 64)
YELLOW_RGB = {"red": 1.0, "green": 0.9608, "blue": 0.6157}    # #FFF59D (Rule 58)
CAP_RGB = {"red": 0.3490, "green": 0.4000, "blue": 0.4706}    # #596678
BODY_RGB = {"red": 0.1176, "green": 0.1608, "blue": 0.2314}   # #1E293B

LEAD_INS = [
    "In real life:", "Step 1:", "Step 2:", "Step 3:", "Step 4:",
    "Key idea:", "Words you need:", "What it is NOT:",
    "Without Domain, DNS & proper hosting separation:",
    "With Domain, DNS & edge-backed hosting:",
    "IP Address:", "Port:", "Domain Hierarchy:", "Nameserver vs. Web Host:", "Bandwidth vs. Latency:",
]

YELLOW_PHRASES = [
    "Domain & DNS handle naming and routing; Web Hosting handles compute and storage.",
    "buying a domain name does NOT include a web server, database, or email inbox",
    "Decoupling names from hardware gives you zero-fear portability",
    "lower TTL to 60 seconds 24 hours BEFORE migration",
    "keep the old host warm for 48 hours for instant rollback",
    "cannot coexist with other records",
    "centralizes TLS termination",
    "narrow the failure layer in order",
    "Fast temporary memory notebook",
    "auto-renew it every 60 days",
]

# Rule 82 ("Anatomy Before Action") + Rule 83 inline bracketed definitions
TEXT_UPGRADES = [
    (
        "Step 2: The resolver checks its cache; on a miss, it follows the Root -> .com TLD -> Authoritative Nameserver chain [1] and receives the A record IP (or CNAME to a CDN/PaaS edge).",
        "Step 2: Inside your ISP or Cloudflare (1.1.1.1) runs a helper computer called a Recursive Resolver (a middleman server that hunts down IP addresses for you). Inside that helper sits a cache (a fast temporary memory notebook holding recent domain-to-IP answers so it does not have to ask global servers from scratch). On a cache miss, it asks three specialized servers one by one: first a Root server (the master directory knowing which servers manage .com), next a TLD server (the .com manager knowing which DNS provider owns myshop.com), and finally your Authoritative Nameserver (your domain's real owner server holding the final A record IP or CNAME alias) [1].",
    ),
    (
        "When your browser needs the IP for myshop.com and does not have it cached locally, your device sends one query to a recursive resolver (your ISP or 1.1.1.1 / 8.8.8.8). That resolver walks the DNS tree step by step: first asking a Root server (.) which servers handle .com, then asking the .com TLD server which authoritative nameservers own myshop.com, and finally asking the authoritative nameserver for the A record [1].",
        "When your browser needs the IP address (the numeric street address of a server) for myshop.com, it first checks its own browser cache (a tiny memory list inside Chrome or Safari). If missing, it asks a Recursive Resolver (a middleman helper server run by your ISP or Cloudflare 1.1.1.1). Inside that helper sits a shared cache (a fast temporary memory notebook). If the notebook does not have myshop.com, the helper walks three layers one at a time: first a Root server (which points to the .com extension manager), next the .com TLD server (which points to your domain's DNS host), and finally your Authoritative Nameserver (the official server holding your DNS zone file and A record) [1].",
    ),
    (
        "Next, you buy a domain name (myshop.com), point its DNS A record to your server's IP, add free TLS certificates via Let's Encrypt [3], and put Nginx or a PaaS in front.",
        "Next, you rent a domain name (myshop.com, a friendly name humans can remember), point its DNS A record (a lookup entry mapping a domain name to an IPv4 number) to your server's IP, add free TLS certificates (digital ID cards that enable the encrypted https:// padlock) via Let's Encrypt [3], and put Nginx (a reverse-proxy front door) or a PaaS (Platform as a Service, a managed host that runs your code on git push) in front.",
    ),
    (
        "Your registrar delegates authority to Nameservers (NS), which host your DNS Zone File—a small table of records mapping names to IP addresses (A/AAAA), aliases (CNAME), email servers (MX), and verification/security policies (TXT) [1, 2].",
        "Your registrar (the store where you lease a domain name) delegates authority to Nameservers (specialized computers that answer DNS queries for your domain). Inside those nameservers sits a DNS Zone File (a plain-text lookup table of records) mapping names to IP addresses (A for IPv4, AAAA for IPv6), aliases (CNAME, pointing one name to another), email servers (MX, routing mail like you@myshop.com), and verification/security policies (TXT, holding SPF, DKIM, and DMARC anti-spam rules) [1, 2].",
    ),
    (
        "At global scale, Anycast DNS (Route 53, Cloudflare) and health-checked failover routing steer traffic away from dead regions automatically [5].",
        "At global scale, Anycast DNS (a routing trick where many datacenters share one IP so users hit the physically closest one, used by Route 53 and Cloudflare) and health-checked failover routing (automatic checks that swap out dead servers) steer traffic away from failed regions automatically [5].",
    ),
]


def run_gdocs(args_str: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("429" in err or "rateLimitExceeded" in err or "Quota exceeded" in err) and attempt < retries - 1:
            wait = 15 * (attempt + 1)
            print(f"[rate-limit] Waiting {wait}s...", flush=True)
            time.sleep(wait)
            continue
        raise RuntimeError(f"gdocs failed: {args_str}\n{err}")
    raise RuntimeError("gdocs failed after retries")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def mutate(ops: list, tag: str) -> None:
    if not ops:
        return
    p = SCRATCH / f"pol_{tag}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p}" --tab {TAB_ID}')
    p.unlink(missing_ok=True)


def main() -> None:
    # 1. Upgrade prose to Rule 82 ("Anatomy Before Action") + Rule 83 inline definitions
    rep_ops = [
        {"op": "raw", "raw_request": {"replaceAllText": {"containsText": {"text": old, "matchCase": True}, "replaceText": new, "tabsCriteria": {"tabIds": [TAB_ID]}}}}
        for old, new in TEXT_UPGRADES
    ]
    mutate(rep_ops, "rule82")
    print(f"[1/4] Applied {len(TEXT_UPGRADES)} Rule 82 Anatomy-Before-Action prose upgrades")

    # 2. Rule 44: Insert blank spacer paragraph directly after any table not followed by an empty paragraph
    d1 = json.loads(run_gdocs(f"readonly read {DOC_ID} --json"))
    body1 = d1["tabs"][0]["documentTab"]["body"]["content"]
    blank_inserts = []
    for i, el in enumerate(body1):
        if "table" in el and i + 1 < len(body1):
            nxt = body1[i + 1]
            if "paragraph" in nxt and para_text(nxt).strip() != "":
                blank_inserts.append(nxt["startIndex"])
    if blank_inserts:
        ops_blk = [
            {"op": "raw", "raw_request": {"insertText": {"location": {"index": idx, "tabId": TAB_ID}, "text": "\n"}}}
            for idx in sorted(blank_inserts, reverse=True)
        ]
        mutate(ops_blk, "rule44")
    print(f"[2/4] Inserted {len(blank_inserts)} Rule 44 blank spacer line(s) after tables")

    # 3. Live read & apply ALL visual styles (Rules 54, 56, 58, 64, 83, 88)
    d2 = json.loads(run_gdocs(f"readonly read {DOC_ID} --json"))
    body2 = d2["tabs"][0]["documentTab"]["body"]["content"]
    style_ops = []
    blue_count = 0
    yellow_count = 0
    lead_count = 0

    for el in body2:
        if "paragraph" not in el:
            continue
        s, e = el["startIndex"], el["endIndex"]
        st = el["paragraph"].get("paragraphStyle", {}).get("namedStyleType", "")
        txt = para_text(el)
        if not txt:
            continue

        # Detect code block (Consolas)
        is_code = any(
            r.get("textRun", {}).get("textStyle", {}).get("weightedFontFamily", {}).get("fontFamily", "") == "Consolas"
            for r in el["paragraph"].get("elements", [])
        ) or txt.startswith(("; ---", "# ---", "server {", "    listen", "    proxy_pass", "dig ", "curl -Iv"))

        if st == "HEADING_1":
            style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": NAVY_RGB}}}, "spaceAbove": {"magnitude": 16, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "shading,spaceAbove,spaceBelow"}}})
            style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 22, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": WHITE_RGB}}}, "fields": "fontSize,bold,foregroundColor"}}})
        elif st == "HEADING_2":
            style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}}, "borderLeft": H2_BORDER, "spaceAbove": {"magnitude": 20, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "shading,borderLeft,spaceAbove,spaceBelow"}}})
            style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 14, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": NAVY_RGB}}}, "fields": "fontSize,bold,foregroundColor"}}})
        elif is_code:
            style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": CODE_BG_RGB}}}, "borderLeft": CODE_BORDER, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 2, "unit": "PT"}}, "fields": "shading,borderLeft,spaceAbove,spaceBelow"}}})
        elif re.match(r"^Diagram \d+:", txt):
            style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 12, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}})
            style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(txt), "tabId": TAB_ID}, "textStyle": {"italic": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": CAP_RGB}}}, "fields": "italic,fontSize,foregroundColor"}}})
        else:
            # Callout boxes
            if txt.startswith("Key idea:"):
                style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": CALLOUT_BG_RGB}}}, "borderLeft": CALLOUT_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("Words you need:"):
                style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": WORDS_BG_RGB}}}, "borderLeft": WORDS_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}}, "fields": "shading,borderLeft,spaceAbove,spaceBelow"}}})
            elif txt.startswith("How to read Diagram"):
                style_ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e, "tabId": TAB_ID}, "paragraphStyle": {"shading": {"backgroundColor": {"color": {"rgbColor": DIAG_READ_BG_RGB}}}, "borderLeft": DIAG_READ_BORDER, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}}, "fields": "shading,borderLeft,spaceAbove,spaceBelow"}}})

            # Rule 83: Blue (#1D4ED8) on EVERY inline bracketed explanation (...)
            for m in re.finditer(r"\([^()]{2,}\)", txt):
                style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + u16len(txt[:m.start()]), "endIndex": s + u16len(txt[:m.end()]), "tabId": TAB_ID}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE_RGB}}}, "fields": "foregroundColor"}}})
                blue_count += 1

            # Rule 58: Selective Yellow (#FFF59D) highlights (skip callouts)
            if not txt.startswith(("Key idea:", "Words you need:", "How to read Diagram")):
                for phrase in YELLOW_PHRASES:
                    idx = txt.lower().find(phrase.lower())
                    if idx != -1:
                        style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s + u16len(txt[:idx]), "endIndex": s + u16len(txt[:idx + len(phrase)]), "tabId": TAB_ID}, "textStyle": {"backgroundColor": {"color": {"rgbColor": YELLOW_RGB}}}, "fields": "backgroundColor"}}})
                        yellow_count += 1

            # Rule 64: Bold Indigo (#302E82) on lead-in markers
            for lbl in LEAD_INS:
                if txt.startswith(lbl):
                    style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(lbl), "tabId": TAB_ID}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}}, "fields": "bold,foregroundColor"}}})
                    lead_count += 1
                    break
            m_dr = re.match(r"^How to read Diagram \d+:", txt)
            if m_dr:
                style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s, "endIndex": s + u16len(m_dr.group(0)), "tabId": TAB_ID}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}}, "fields": "bold,foregroundColor"}}})
                lead_count += 1

    # Rule 56 + Rule 83 inside ALL table cells
    tbls = [el for el in body2 if "table" in el]
    for tbl in tbls:
        t_start = tbl["startIndex"]
        ncols = len(tbl["table"]["tableRows"][0]["tableCells"])
        style_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "tableCellStyle": {"contentAlignment": "MIDDLE", "borderTop": CELL_BORDER, "borderBottom": CELL_BORDER, "borderLeft": CELL_BORDER, "borderRight": CELL_BORDER, "paddingTop": {"magnitude": 5, "unit": "PT"}, "paddingBottom": {"magnitude": 5, "unit": "PT"}, "paddingLeft": {"magnitude": 7, "unit": "PT"}, "paddingRight": {"magnitude": 7, "unit": "PT"}}, "fields": "contentAlignment,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight"}}})
        for r_i, row in enumerate(tbl["table"]["tableRows"]):
            bg = HDR_RGB if r_i == 0 else (ZEBRA_RGB if r_i % 2 == 0 else WHITE_RGB)
            style_ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": TAB_ID}, "rowIndex": r_i, "columnIndex": 0}, "rowSpan": 1, "columnSpan": ncols}, "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}}, "fields": "backgroundColor"}}})
            for c_i, cell in enumerate(row["tableCells"]):
                cp = cell["content"][0]
                cs = cp["startIndex"]
                ct = para_text(cp)
                if not ct:
                    continue
                if r_i == 0:
                    style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs, "endIndex": cs + u16len(ct), "tabId": TAB_ID}, "textStyle": {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": WHITE_RGB}}}, "fields": "bold,fontSize,foregroundColor"}}})
                elif c_i == 0:
                    style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs, "endIndex": cs + u16len(ct), "tabId": TAB_ID}, "textStyle": {"bold": True, "fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}}, "fields": "bold,fontSize,foregroundColor"}}})
                else:
                    style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs, "endIndex": cs + u16len(ct), "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}}, "fields": "fontSize,foregroundColor"}}})
                # Rule 83 inside table body cells
                if r_i > 0:
                    for m in re.finditer(r"\([^()]{2,}\)", ct):
                        style_ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": cs + u16len(ct[:m.start()]), "endIndex": cs + u16len(ct[:m.end()]), "tabId": TAB_ID}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE_RGB}}}, "fields": "foregroundColor"}}})
                        blue_count += 1

    # Batch in chunks of 120 ops so request size stays clean
    for i in range(0, len(style_ops), 120):
        mutate(style_ops[i:i + 120], f"st{i}")
    print(f"[3/4] Applied {len(style_ops)} style ops (blue_brackets={blue_count}, yellow={yellow_count}, indigo_leads={lead_count}, tables={len(tbls)})")

    # 4. Run Rule 94 post-publish quality gate
    ok = postpublish_verify(DOC_ID, TAB_ID)
    print(f"[4/4] postpublish_verify={ok}")


if __name__ == "__main__":
    main()
