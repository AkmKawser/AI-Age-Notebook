"""Insert detailed plain-English 'Diagram N Description:' blocks (Rule 100)
directly beneath each '#E0F2FE How to read Diagram N:' paragraph in
0.5 Domain, DNS & Web Hosting (1rSOY_vtRbSOjVbNGc13C1Ry_IIlnHnGY4VXMNAP5k_4).
Styles every block with #F8FAFC shading, #64748B left border, Bold Indigo #302E82
lead-in (Rule 64), and Blue #1D4ED8 inline bracketed definitions (Rule 83).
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

DESC_BG = {"red": 0.9725, "green": 0.9804, "blue": 0.9882}   # #F8FAFC
DESC_BORDER = {"color": {"color": {"rgbColor": {"red": 0.3922, "green": 0.4549, "blue": 0.5451}}}, "dashStyle": "SOLID", "padding": {"magnitude": 8, "unit": "PT"}, "width": {"magnitude": 3.5, "unit": "PT"}}
INDIGO_RGB = {"red": 0.1882, "green": 0.1804, "blue": 0.5098} # #302E82
BLUE_RGB = {"red": 0.1137, "green": 0.3059, "blue": 0.8471}   # #1D4ED8
BODY_RGB = {"red": 0.1176, "green": 0.1608, "blue": 0.2314}   # #1E293B

DESCRIPTIONS = {
    1: (
        "Diagram 1 Description: This diagram shows the three growth stages of putting a web app online. "
        "Stage 1 (Shared / Single VPS) sits on the left with only a raw IP address (203.0.113.10, a numeric machine address humans cannot memorize). "
        "Arrow 1 (10x growth) introduces the middle box, where you attach a human-friendly domain name (myshop.com), point its DNS records (the Domain Layer box below containing A, AAAA, CNAME, MX, TXT, and TTL entries) to a Load Balancer or PaaS (a managed hosting platform), and enable HTTPS. "
        "Arrow 2 (100x growth) moves to Edge CDN + Multi-AZ cloud hosting (servers spread across multiple datacenters and global edge caches). "
        "Without the Domain Layer arrow pointing into the middle stage, upgrading from one VPS to a Load Balancer or CDN would force every user to learn a new numeric IP. "
        "Takeaway: Keep the domain name fixed while your hosting behind it evolves from one box to global infrastructure."
    ),
    2: (
        "Diagram 2 Description: This diagram splits the web launch problem into two completely separate dashed boxes. "
        "Inside the left box (Domain & DNS Half), the Registrar (the store where you lease a domain name like Cloudflare or Namecheap) points to Nameservers (computers holding your DNS Zone File). "
        "The downward arrow (resolves) shows those nameservers reading your DNS Records to find the matching IP or alias. "
        "Arrow 1 (returns IP / CNAME) crosses the gap from DNS to the right box (Web Hosting Half), where Shared, VPS, PaaS, Cloud, or Static hosting runs your actual Live Origin Host (your app code and files). "
        "The downward arrow (runs app) connects your hosting platform to the live server process. "
        "Without the left box, nobody can find your server by name; without the right box, your domain name loads an empty parking page. "
        "Takeaway: You always need both halves wired together by DNS records."
    ),
    3: (
        "Diagram 3 Description: This diagram traces a single real-world user opening https://myshop.com from a laptop or phone. "
        "Arrow 1 (DNS) travels from the user's device to DNS (Route 53 or Cloudflare), which looks up the A or CNAME record and hands back the edge IP. "
        "Arrow 2 (HTTPS) opens an encrypted TLS 1.3 connection (protecting passwords and card tokens) to the Edge / CDN layer. "
        "Static files (HTML, CSS, JS, and product images) return straight from edge cache for low latency, while arrow 3 (Proxy) forwards dynamic API requests (/api/cart, /api/pay) to the Host Origin (your live VPS or cloud server). "
        "If arrow 1 breaks, the browser shows a DNS lookup error before reaching any server; if arrow 2 breaks, browsers show an unsafe-certificate warning. "
        "Takeaway: Every page load flows through DNS first, encrypted Edge second, and your Origin host only for dynamic work."
    ),
    4: (
        "Diagram 4 Description: This before-and-after diagram compares life without DNS (left) against life with DNS (right). "
        "On the left, users try to reach a raw numeric IP (203.0.113.9). The red X marks what happens when the old server dies or moves to a new IP: every bookmark, link, and mobile app breaks immediately. "
        "On the right, users always request myshop.com through DNS. When you replace or upgrade the server behind it, you update the A or CNAME record once in your DNS zone file, and traffic smoothly flows to the new machine without users noticing. "
        "Without this indirection layer (a stable name pointing to a changeable IP), routine server maintenance would cause permanent broken links. "
        "Takeaway: DNS turns brittle hardware addresses into portable, permanent names."
    ),
    5: (
        "Diagram 5 Description: This diagram maps the three core technical parts to an everyday physical coffee shop. "
        "The left box (Domain Name) represents the brand sign hanging above your door (myshop.com) that customers remember. "
        "Arrow 1 (listed in) connects the sign to the middle box (DNS Zone), which acts like a city phonebook or Google Maps listing translating the shop name into a real street address. "
        "Arrow 2 (points to) sends customers to the right box (Web Hosting), which is the physical space you rent for your tables and espresso machines. "
        "The bottom strip compares hosting tiers as real estate: Shared Hosting (a tiny food-court kiosk), VPS (a locked apartment), Dedicated Server (an entire building), and Cloud Hosting (an elastic mall that adds rooms during rush hour). "
        "Takeaway: Pick the hosting tier that matches your traffic size, just as you pick shop space that matches your crowd."
    ),
    6: (
        "Diagram 6 Description: This diagram walks through all five steps of a recursive DNS lookup when a browser does not yet know the IP for myshop.com. "
        "Step 1 (query) goes from the Browser Stub (the tiny DNS client inside Chrome or Safari) to the Recursive Resolver (a middleman helper server run by your ISP or Cloudflare 1.1.1.1). "
        "Inside that resolver sits a cache (a fast temporary memory notebook). On a miss, step 2 asks the Root server (.) which servers handle .com. "
        "Step 3 walks down to the TLD server (the .com registry manager), which replies with your domain's nameservers. "
        "Step 4 asks your Authoritative Nameserver (your domain's real owner server) for the final answer, and step 5 returns the A record IP back to the browser. "
        "The Fast Cache box on the right shows that TTL (Time To Live, the cache lifetime in seconds) stores this answer so later users skip steps 2 to 4 completely. "
        "Takeaway: Hierarchical delegation lets DNS scale globally, and TTL caching makes it feel instant."
    ),
    7: (
        "Diagram 7 Description: This diagram zooms inside a single web host to show how incoming HTTPS traffic safely reaches your app and database. "
        "Users connect on encrypted port 443 to arrow 1 (TLS), hitting the Reverse Proxy (Nginx or Caddy, a front-door traffic router) rather than your raw app code. "
        "The reverse proxy holds the TLS certificate (auto-renewed every 60 days by Certbot or Let's Encrypt), decrypts HTTPS, handles HTTP/2 or HTTP/3, and forwards plain local requests along arrow 2 (proxy_pass) to your App Process on internal port 8000. "
        "Arrow 3 (SQL) lets your app query the private PostgreSQL database (never exposed to the public internet). "
        "If the reverse proxy is removed, every app process would need to manage certificates, compression, and raw internet exposure itself. "
        "Takeaway: Put a reverse proxy in front of your app to isolate TLS, ports, and private databases cleanly."
    ),
    8: (
        "Diagram 8 Description: This diagram visualizes how each line inside a DNS Zone File wires up to a real hosting or email destination. "
        "The left box holds four sample records: an A record mapping @ (the root domain myshop.com) to an IPv4 address (203.0.113.10), a CNAME aliasing www to myshop.com, an MX record routing mail to mail.zoho.com, and a TXT record carrying SPF verification rules. "
        "The top blue arrow sends A-record traffic straight to your VPS or Load Balancer IP; the middle green arrow routes CNAME traffic to a CDN or PaaS edge; and the bottom purple arrow routes MX and TXT records to Mail Auth (SPF, DKIM, and DMARC anti-spam checks). "
        "If you forget the MX or TXT records when moving hosts, your website stays online while business emails silently bounce or land in spam. "
        "Takeaway: Every record type in your zone file serves a distinct job—verify web, CDN, and email records together."
    ),
    9: (
        "Diagram 9 Description: This diagram is a two-gate troubleshooting map showing exactly where a failing domain request stops. "
        "Arrow 1 carries the client request into DNS Lookup. If it stops at the red X (NXDOMAIN or stale TTL), the problem is in your nameservers, A/CNAME records, or cached TTL—Fix 1 tells you to inspect with dig before touching your server code. "
        "If DNS passes, arrow 2 moves to TLS & Proxy. If it stops at the second red X (502 Bad Gateway or expired certificate), DNS worked—Fix 2 tells you to check the SSL certificate, firewall ports (80/443), and whether your backend app process is listening on its internal port. "
        "Only when both gates pass does the green arrow return 200 OK from the live app. "
        "Takeaway: Debug left to right (DNS first, TLS/proxy second, app third) to find hosting outages in minutes instead of guessing."
    ),
    10: (
        "Diagram 10 Description: This diagram shows the exact three-step sequence for migrating web hosting with zero downtime. "
        "In Step 1 (Lower TTL), you shrink your DNS cache lifetime from 86,400 seconds (24 hours) down to 60 seconds and wait one full day so old long-lived caches expire everywhere. "
        "In Step 2 (Stand Up New Host), you deploy your app onto the new server and verify every page and API using /etc/hosts or curl --resolve before any real user sees it. "
        "In Step 3 (Update A/CNAME), you switch the DNS record to the new host (most users move within 60 seconds) and later raise TTL back up to 3,600 seconds to save DNS query costs. "
        "The dashed purple return arrow reminds you to keep the old host running warm for 48 hours so you can roll back instantly if an unexpected bug appears. "
        "Takeaway: Lower TTL early, test before cutting over, and never delete the old server on migration day."
    ),
}


def run_gdocs(args_str: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(f"gdocs {args_str}", shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout.strip()
        err = res.stderr or res.stdout
        if ("429" in err or "rateLimitExceeded" in err or "Quota exceeded" in err) and attempt < retries - 1:
            wait = 15 * (attempt + 1)
            time.sleep(wait)
            continue
        raise RuntimeError(f"gdocs failed: {args_str}\n{err}")
    raise RuntimeError("gdocs failed after retries")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def para_text(el: dict) -> str:
    return "".join(r.get("textRun", {}).get("content", "") for r in el.get("paragraph", {}).get("elements", [])).rstrip("\n")


def mutate(ops: list, tag: str) -> None:
    p = SCRATCH / f"d100_{tag}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p}" --tab {TAB_ID}')
    p.unlink(missing_ok=True)


def main() -> None:
    d = json.loads(run_gdocs(f"readonly read {DOC_ID} --json"))
    body = d["tabs"][0]["documentTab"]["body"]["content"]

    # Skip any description already inserted (idempotent!)
    existing = set()
    targets = []
    for el in body:
        if "paragraph" not in el:
            continue
        txt = para_text(el)
        m_ex = re.match(r"^Diagram (\d+) Description:", txt)
        if m_ex:
            existing.add(int(m_ex.group(1)))
        m_hw = re.match(r"^How to read Diagram (\d+):", txt)
        if m_hw:
            targets.append((int(m_hw.group(1)), el["endIndex"]))

    to_insert = [(num, idx) for num, idx in targets if num in DESCRIPTIONS and num not in existing]
    to_insert.sort(key=lambda x: x[1], reverse=True)

    ops = []
    blue_total = 0
    for num, ins_idx in to_insert:
        txt = DESCRIPTIONS[num] + "\n"
        end_idx = ins_idx + u16len(txt)
        lead = f"Diagram {num} Description:"
        ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": ins_idx, "tabId": TAB_ID}, "text": txt}}})
        ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins_idx, "endIndex": end_idx, "tabId": TAB_ID}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 122, "spaceAbove": {"magnitude": 2, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": DESC_BG}}}, "borderLeft": DESC_BORDER}, "fields": "namedStyleType,lineSpacing,spaceAbove,spaceBelow,shading,borderLeft"}}})
        ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins_idx, "endIndex": end_idx - 1, "tabId": TAB_ID}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": False, "foregroundColor": {"color": {"rgbColor": BODY_RGB}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
        ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins_idx, "endIndex": ins_idx + u16len(lead), "tabId": TAB_ID}, "textStyle": {"bold": True, "foregroundColor": {"color": {"rgbColor": INDIGO_RGB}}}, "fields": "bold,foregroundColor"}}})
        # Rule 83: Blue (#1D4ED8) on every inline bracketed definition (...)
        for m in re.finditer(r"\([^()]{2,}\)", DESCRIPTIONS[num]):
            ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins_idx + u16len(DESCRIPTIONS[num][:m.start()]), "endIndex": ins_idx + u16len(DESCRIPTIONS[num][:m.end()]), "tabId": TAB_ID}, "textStyle": {"foregroundColor": {"color": {"rgbColor": BLUE_RGB}}}, "fields": "foregroundColor"}}})
            blue_total += 1

    if ops:
        for i in range(0, len(ops), 120):
            mutate(ops[i:i + 120], f"ins_{i}")
    print(f"Inserted {len(to_insert)} Diagram Descriptions (Rule 100) with {blue_total} Blue (#1D4ED8) inline definitions!")

    ok = postpublish_verify(DOC_ID, TAB_ID)
    print(f"postpublish_verify={ok}")


if __name__ == "__main__":
    main()
