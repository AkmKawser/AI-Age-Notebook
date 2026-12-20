"""Build & publish the complete 22-step study note for
14. Cloud Computing / 0.5 Domain, DNS & Web Hosting
(Doc ID: 1rSOY_vtRbSOjVbNGc13C1Ry_IIlnHnGY4VXMNAP5k_4) under kawserreading@gmail.com.

Enforces Rule 49 (Landscape 500pt diagrams), Rule 86 (Pages -> Landscape 792x612pt),
Rule 88 (#E0F2FE 'How to read Diagram N:'), Rule 92 (upfront 'In real life:'),
Rule 93 (full 22-step format + 10 diagrams + 10 tables), and Rule 94 (note_quality_gate.py).
"""

import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from note_quality_gate import preflight_check, postpublish_verify

DOC_ID = "1rSOY_vtRbSOjVbNGc13C1Ry_IIlnHnGY4VXMNAP5k_4"
RAW_BASE = "https://raw.githubusercontent.com/AkmKawser/System-Design/main/engine/scripts/cache/alex_xu_diagrams"
SCRATCH = Path(r"C:\Users\USER\.gemini\antigravity\brain\c3475fc9-8fb8-4c9f-a99d-17dd5554654a\scratch")
SCRATCH.mkdir(parents=True, exist_ok=True)

# Styling tokens (matching publish_sdlc_22step.py)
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
HDR_BG = {"red": 0.2784, "green": 0.3294, "blue": 0.4118}
ALT_BG = {"red": 0.9725, "green": 0.9804, "blue": 0.9882}

ITEMS = [
    {"kind": "h1", "text": "0.5 Domain, DNS & Web Hosting"},
    {"kind": "p", "text": "Complete 22-Step Study Guide (14. Cloud Computing) — how a human-readable domain name becomes a secure HTTPS connection to a live web host, from a single VPS to global edge networks [1]."},

    {"kind": "h2", "text": "1. Concept Buildup: From Zero to Scale"},
    {"kind": "p", "text": "In real life: a web server is a real physical computer sitting inside a datacenter rack with a power cord, cooling fans, an SSD, and a numeric network address like 203.0.113.10. Software (a domain registrar, DNS servers, and a reverse proxy like Nginx or Caddy) gives that physical box a friendly name and serves your website over HTTPS."},
    {"kind": "p", "text": "Imagine you launch your first web app on a single $5/month VPS. At first, you can open http://203.0.113.10:8000 in a browser. Nobody else can remember that IP address, and browsers warn visitors that HTTP is insecure."},
    {"kind": "p", "text": "Next, you buy a domain name (myshop.com), point its DNS A record to your server's IP, add free TLS certificates via Let's Encrypt [3], and put Nginx or a PaaS in front. As traffic grows 10x to 100x, you swap a single VPS for a Load Balancer, CDN edge cache, and multi-AZ cloud hosts without changing the domain your users know."},
    {"kind": "img", "file": "dh_01.png", "w": 500, "h": 196, "caption": "Diagram 1: From Raw IP Address to Domain, DNS & Global Hosting."},
    {"kind": "diag_read", "text": "How to read Diagram 1: Start on the left at a single Shared/VPS host with a raw IP. Follow arrow 1 (10x growth) to a Domain + DNS + PaaS setup backed by DNS records (A, AAAA, CNAME, MX, TXT, TTL). Follow arrow 2 (100x growth) to Edge CDN + Multi-AZ cloud hosting."},
    {"kind": "key_idea", "text": "Key idea: Domain & DNS handle naming and routing; Web Hosting handles compute and storage. Keeping them decoupled lets you upgrade or move servers anytime without breaking a single user link."},

    {"kind": "h2", "text": "2. The concept in detail"},
    {"kind": "p", "text": "Putting any website or API on the internet requires two separate halves working together: the Domain & DNS half (so browsers find your server by name) and the Web Hosting half (so a running computer actually answers the request)."},
    {"kind": "p", "text": "The Domain & DNS half starts at a Domain Registrar (such as Cloudflare Registrar, Namecheap, or GoDaddy), where you lease a unique name under a Top-Level Domain (TLD) like .com, .org, or .dev coordinated by ICANN. Your registrar delegates authority to Nameservers (NS), which host your DNS Zone File—a small table of records mapping names to IP addresses (A/AAAA), aliases (CNAME), email servers (MX), and verification/security policies (TXT) [1, 2]."},
    {"kind": "p", "text": "The Web Hosting half is the rented compute environment where your files, runtime, and database live. Hosting ranges from Shared Hosting (many sites sharing one OS and CPU), to a VPS (isolated virtual machine with root access), to Dedicated Servers (whole physical machine), to PaaS (Vercel, Render, Railway—git push to deploy), to Cloud IaaS & Containers (AWS EC2, ECS, EKS, Cloud Run) and Static Object Hosting (S3 + CloudFront)."},
    {"kind": "p", "text": "What it is NOT: buying a domain name does NOT include a web server, database, or email inbox. Likewise, renting a hosting server does NOT automatically give you a custom .com name. You must purchase or provision both halves and wire them together via DNS records."},
    {"kind": "img", "file": "dh_02.png", "w": 500, "h": 207, "caption": "Diagram 2: How Domain/DNS and Web Hosting Fit Together."},
    {"kind": "diag_read", "text": "How to read Diagram 2: Look at the two dashed boxes. On the left, the Registrar delegates to Nameservers and the DNS Zone File. Follow arrow 1 across as DNS returns the IP or CNAME target to the Live Origin Host inside the Web Hosting box on the right."},
    {"kind": "key_idea", "text": "Key idea: Buying a domain only rents the street sign; renting hosting leases the building. DNS is the directory entry that connects the sign to the building."},

    {"kind": "h2", "text": "3. Real-world example"},
    {"kind": "p", "text": "Consider a small online store called myshop.com that serves both a React storefront and a checkout API. Every time a customer taps the site link on their phone, Domain, DNS, TLS, and Web Hosting collaborate behind the scenes in under 200 milliseconds."},
    {"kind": "words", "text": "Words you need: Registrar = company where you rent a domain name. Nameserver (NS) = server that holds your DNS records. TTL (Time To Live) = how many seconds resolvers cache an answer. TLS = encryption that puts the padlock (https://) in the browser [4]. Reverse Proxy = front-door software forwarding HTTPS traffic to your app port."},
    {"kind": "p", "text": "Step 1: The customer opens https://myshop.com in Chrome or Safari. The browser asks a recursive DNS resolver (ISP or Cloudflare 1.1.1.1) for the IP address of myshop.com."},
    {"kind": "p", "text": "Step 2: The resolver checks its cache; on a miss, it follows the Root -> .com TLD -> Authoritative Nameserver chain [1] and receives the A record IP (or CNAME to a CDN/PaaS edge)."},
    {"kind": "p", "text": "Step 3: The phone opens a TCP/QUIC connection on port 443 and performs a TLS 1.3 handshake [4], verifying the certificate issued by a Certificate Authority such as Let's Encrypt [3]."},
    {"kind": "p", "text": "Step 4: The CDN/Edge serves static assets (HTML, CSS, JS, product images) immediately from cache and proxies dynamic API requests (/api/cart, /api/pay) to the origin Web Host."},
    {"kind": "p", "text": "Without Domain, DNS & proper hosting separation: users would have to type raw IP addresses, moving to a bigger server would break every bookmark, and plain HTTP would leak passwords and payment tokens on public Wi-Fi."},
    {"kind": "p", "text": "With Domain, DNS & edge-backed hosting: changing hosts is a single DNS edit, TLS protects every packet, and static assets scale effortlessly at the edge."},
    {"kind": "img", "file": "dh_03.png", "w": 500, "h": 196, "caption": "Diagram 3: Real-World Action — Opening https://myshop.com."},
    {"kind": "diag_read", "text": "How to read Diagram 3: Follow left to right from User Opens myshop.com. Arrow 1 queries DNS (Route53 / Cloudflare), arrow 2 connects over HTTPS to Edge / TLS, and arrow 3 proxies dynamic requests to the Host Origin."},

    {"kind": "h2", "text": "4. Where it fits in system design"},
    {"kind": "tbl", "widths": [150, 240, 258], "rows": [
        ["Design Level", "What Happens Here", "Status for Domain, DNS & Hosting"],
        ["Requirements", "Choose domain, SLA, region, and budget", "Impacts cost, latency, and compliance"],
        ["High-Level Design (HLD)", "Route traffic via DNS, CDN, LB, and cloud hosts", "CURRENT PRIMARY HOME (Ingress Layer)"],
        ["Application Architecture", "TLS termination, reverse proxy, env URLs", "Wired via Host headers & CORS"],
        ["Low-Level Design (LLD)", "TCP sockets, HTTP headers, port binding", "Handled by OS & web server runtime"],
    ]},

    {"kind": "h2", "text": "5. Before you start: the basics"},
    {"kind": "p", "text": "IP Address: A numeric address like 203.0.113.10 (IPv4) or 2001:db8::1 (IPv6) that uniquely identifies a machine on the internet."},
    {"kind": "p", "text": "Port: A numbered door on a server (port 80 for HTTP, port 443 for HTTPS, port 22 for SSH, port 5432 for PostgreSQL)."},
    {"kind": "p", "text": "Domain Hierarchy: Read right to left. In api.myshop.com, .com is the Top-Level Domain (TLD), myshop.com is the root/apex domain, and api is a subdomain."},
    {"kind": "p", "text": "Nameserver vs. Web Host: Your Nameserver tells the world WHERE your server is. Your Web Host IS the server where your website code runs."},
    {"kind": "p", "text": "Bandwidth vs. Latency: Bandwidth is how much data fits per second (Mbps/Gbps). Latency is how long one round-trip takes (ms). Hosting near your users lowers latency."},

    {"kind": "h2", "text": "6. History and origin"},
    {"kind": "p", "text": "In the early ARPANET days (1970s), every computer on the network was listed in a single shared text file called HOSTS.TXT downloaded from Stanford Research Institute. As thousands of machines joined, keeping one flat text file synchronized collapsed under churn and collisions. Paul Mockapetris designed the Domain Name System (DNS) in 1983 (standardized in RFC 1034 and RFC 1035 in 1987 [1, 2]) to turn naming into a distributed, hierarchical, cached database."},
    {"kind": "tbl", "widths": [90, 210, 348], "rows": [
        ["Year", "Milestone", "Why It Mattered"],
        ["1970s", "HOSTS.TXT file", "Single flat file mapped names to IPs; could not scale globally."],
        ["1983 / 1987", "DNS (RFC 1034 / 1035 [1, 2])", "Paul Mockapetris introduced hierarchical, delegated, cached naming."],
        ["1998", "ICANN founded", "Centralized coordination of TLDs, registrars, and root DNS governance."],
        ["2000s", "Shared Hosting & VPS boom", "cPanel, virtual machines, and LAMP stack made web hosting affordable."],
        ["2006+", "AWS EC2 & Cloud Hosting", "Pay-as-you-go elastic infrastructure replaced buying physical racks."],
        ["2015+", "Let's Encrypt [3] & Edge PaaS", "Free automated TLS + git-push hosting (Vercel, Render, Cloud Run)."],
    ]},

    {"kind": "h2", "text": "7. Why it has this name"},
    {"kind": "tbl", "widths": [150, 230, 268], "rows": [
        ["Term", "Origin / Literal Meaning", "Easy Way to Remember"],
        ["Domain", "An administrative area of control", "Your own named corner of the internet (myshop.com)."],
        ["DNS", "Domain Name System", "The internet's distributed phonebook turning names into IPs."],
        ["TLD", "Top-Level Domain (.com, .org, .dev)", "The rightmost extension managed by a registry."],
        ["Hosting", "Playing 'host' to guests' files", "The server computer that 'hosts' your app 24/7."],
        ["CNAME", "Canonical Name record", "An alias pointing one domain name to another domain name."],
    ]},

    {"kind": "h2", "text": "8. The problem it solves"},
    {"kind": "p", "text": "Without Domain & DNS, every user would have to memorize numeric IPv4 or IPv6 addresses. Worse, the moment your hosting provider replaced a failed server or you upgraded from a VPS to a Cloud Load Balancer, every link, mobile app, and bookmark pointing to the old IP would break permanently."},
    {"kind": "p", "text": "Decoupling names from hardware gives you zero-fear portability: users keep visiting myshop.com forever while you freely swap shared hosting -> VPS -> PaaS -> Kubernetes behind the scenes."},
    {"kind": "img", "file": "dh_04.png", "w": 500, "h": 207, "caption": "Diagram 4: The Problem Domain, DNS & Flexible Hosting Solve."},
    {"kind": "diag_read", "text": "How to read Diagram 4: Compare left and right. Without DNS (left), users hit a dead raw IP when a server moves. With DNS (right), users always call myshop.com and you update the A/CNAME target once."},

    {"kind": "h2", "text": "9. Real-life analogy"},
    {"kind": "p", "text": "Think of launching a physical coffee shop. Your domain name (myshop.com) is your brand sign above the door. DNS is the city directory and Google Maps listing that tells customers which street address to drive to. Web hosting is the physical building space you rent to put your espresso machines and tables."},
    {"kind": "p", "text": "Different hosting tiers mirror real estate: Shared Hosting is a tiny stall inside a shared food court, a VPS is your own locked apartment in a bigger building, a Dedicated Server is owning the entire building, and Cloud/Serverless Hosting is an elastic mall that automatically adds extra rooms only during rush hour."},
    {"kind": "img", "file": "dh_05.png", "w": 500, "h": 196, "caption": "Diagram 5: Real-Life Analogy — Sign, Phonebook & Rented Space."},
    {"kind": "diag_read", "text": "How to read Diagram 5: Read left to right. Domain Name (Brand Sign) -> listed in DNS Zone (Phonebook/GPS) -> points to Web Hosting (Rented Shop Space). Check the bottom box for the real-estate analogy across hosting tiers."},

    {"kind": "h2", "text": "10. Where you will use it"},
    {"kind": "tbl", "widths": [150, 230, 268], "rows": [
        ["Hosting / DNS Type", "Popular Tools / Providers", "Best For"],
        ["Domain Registrar & DNS", "Cloudflare, Route 53, Namecheap, Porkbun", "Buying domains, fast DNS, DDoS & TLS proxy"],
        ["Static & Edge Hosting", "Cloudflare Pages, Vercel, Netlify, S3+CDN", "React/Next.js SPAs, docs, landing pages"],
        ["Shared Hosting", "Hostinger, Bluehost, SiteGround (cPanel)", "Simple WordPress blogs & tiny business sites"],
        ["VPS (Virtual Private Server)", "DigitalOcean, Hetzner, Linode, Lightsail", "Full Linux control, Docker Compose, low fixed cost"],
        ["PaaS (Platform as a Service)", "Render, Railway, Fly.io, Heroku", "Fast git-push backend APIs without sysadmin work"],
        ["Cloud IaaS / Containers", "AWS EC2/ECS/EKS, GCP Cloud Run, Azure", "High-scale production, VPC isolation, multi-AZ HA"],
    ]},

    {"kind": "h2", "text": "11. The parts"},
    {"kind": "tbl", "widths": [110, 170, 368], "rows": [
        ["Part", "Role", "Key Details & Examples"],
        ["A / AAAA Record", "Maps name -> IP", "A = IPv4 (203.0.113.10); AAAA = IPv6 address [2]."],
        ["CNAME Record", "Maps alias -> name", "www.myshop.com -> myshop.com (cannot sit on apex @ in classic DNS)."],
        ["ALIAS / ANAME", "Root-domain alias", "Provider feature (Route 53 Alias, Cloudflare flattening) for apex @ -> LB."],
        ["NS Record", "Delegates authority", "Tells the internet which DNS provider controls this domain's records."],
        ["MX Record", "Email routing", "Directs email (you@myshop.com) to Google Workspace, Zoho, or Fastmail."],
        ["TXT Record", "Verification & mail auth", "Proves domain ownership and carries SPF, DKIM, and DMARC policies."],
        ["TTL", "Cache lifetime", "Seconds resolvers cache a record (e.g., 60s before migration, 3600s normal)."],
    ]},

    {"kind": "h2", "text": "12. How the parts cooperate"},
    {"kind": "p", "text": "When your browser needs the IP for myshop.com and does not have it cached locally, your device sends one query to a recursive resolver (your ISP or 1.1.1.1 / 8.8.8.8). That resolver walks the DNS tree step by step: first asking a Root server (.) which servers handle .com, then asking the .com TLD server which authoritative nameservers own myshop.com, and finally asking the authoritative nameserver for the A record [1]."},
    {"kind": "p", "text": "Once the answer arrives, the recursive resolver caches it for the record's TTL duration so the next million users in the same city get an instant answer without hitting your authoritative nameserver."},
    {"kind": "img", "file": "dh_06.png", "w": 500, "h": 228, "caption": "Diagram 6: How DNS Parts Cooperate (Recursive Lookup)."},
    {"kind": "diag_read", "text": "How to read Diagram 6: Start at Browser Stub. Follow 1. query to Recursive Resolver (ISP / 1.1.1.1), 2. .com? to Root (.), 3. ask TLD down to TLD, 4. ask NS left to Auth NS, and 5. A record IP back to the browser. TTL caches the answer on the right."},

    {"kind": "h2", "text": "13. What happens inside the tools"},
    {"kind": "p", "text": "Inside a typical VPS or cloud container host, your Node.js, Python, or Go app does not usually listen directly on public port 443. Instead, a reverse proxy like Nginx, Caddy, or an AWS Application Load Balancer sits in front, holds the TLS certificate [4], terminates HTTPS encryption, handles HTTP/2 or HTTP/3, compresses responses, and forwards plain local traffic (proxy_pass) to your app on 127.0.0.1:8000."},
    {"kind": "p", "text": "Tools like Caddy or Certbot automate the ACME protocol (RFC 8555 [3]) against Let's Encrypt: they prove you control the domain (HTTP-01 or DNS-01 challenge), download a short-lived TLS certificate, and auto-renew it every 60 days so your site never expires."},
    {"kind": "img", "file": "dh_07.png", "w": 500, "h": 196, "caption": "Diagram 7: Inside a Web Host (TLS Termination & Reverse Proxy)."},
    {"kind": "diag_read", "text": "How to read Diagram 7: Follow left to right from HTTPS :443 through TLS arrow 1 to Nginx / Caddy, proxy_pass arrow 2 to your App Process (Port 8000), and SQL arrow 3 to private Postgres. Certbot / Let's Encrypt keeps TLS certificates renewed automatically."},

    {"kind": "h2", "text": "14. See it in code"},
    {"kind": "p", "text": "Below is a real-world minimal DNS zone file paired with an Nginx reverse-proxy block and the exact dig command used to verify DNS resolution from a terminal."},
    {"kind": "code", "text": "; --- 1. Minimal DNS Zone File (myshop.com) ---\n@      300   IN  A       203.0.113.10\nwww    300   IN  CNAME   myshop.com.\napi    300   IN  A       203.0.113.20\n@      3600  IN  MX  10  mx.zoho.com.\n@      3600  IN  TXT     \"v=spf1 include:zoho.com ~all\"\n\n# --- 2. Verify DNS from terminal ---\ndig myshop.com A +short\ndig www.myshop.com CNAME +short\ncurl -Iv https://myshop.com\n\n# --- 3. Minimal Nginx Reverse Proxy (/etc/nginx/sites-enabled/myshop) ---\nserver {\n    listen 443 ssl http2;\n    server_name myshop.com www.myshop.com;\n    location / {\n        proxy_pass http://127.0.0.1:8000;\n        proxy_set_header Host $host;\n        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n    }\n}"},
    {"kind": "img", "file": "dh_08.png", "w": 500, "h": 196, "caption": "Diagram 8: Wiring DNS Zone File Records to Hosting Targets."},
    {"kind": "diag_read", "text": "How to read Diagram 8: Start at the DNS Zone File on the left. Follow each arrow to see where each record type points: A record -> VPS/LB IP, CNAME -> CDN/PaaS, and MX/TXT -> Mail Auth (SPF, DKIM, DMARC)."},

    {"kind": "h2", "text": "15. Error handling and testing"},
    {"kind": "p", "text": "When a domain fails to load, narrow the failure layer in order: (1) DNS lookup (NXDOMAIN, SERVFAIL, stale TTL cache), (2) TCP & firewall (connection timed out on port 80/443), (3) TLS handshake (expired cert, hostname mismatch, Cloudflare SSL mode loop), and (4) origin app (502 Bad Gateway when Nginx cannot reach port 8000)."},
    {"kind": "p", "text": "Always test new DNS records with dig @1.1.1.1 myshop.com and test a new host before switching DNS by adding its IP temporarily to your local /etc/hosts file or using curl --resolve myshop.com:443:<NEW_IP> https://myshop.com."},
    {"kind": "img", "file": "dh_09.png", "w": 500, "h": 207, "caption": "Diagram 9: Diagnosing DNS, TLS & Hosting Errors Fast."},
    {"kind": "diag_read", "text": "How to read Diagram 9: Follow the client request left to right. If step 1 fails at DNS Lookup (NXDOMAIN/TTL), check NS and A/CNAME records. If step 2 fails at TLS & Proxy (502/expired cert), check app port, firewall, and SSL certificate."},

    {"kind": "h2", "text": "16. Going deeper"},
    {"kind": "p", "text": "Zero-downtime hosting migration relies on TTL planning. Because resolvers cache old IP addresses for the TTL duration, switching an A record with an 86,400-second (24-hour) TTL means users split between old and new servers for an entire day."},
    {"kind": "p", "text": "Senior engineers lower TTL to 60 seconds 24 hours BEFORE migration, verify the new host using curl --resolve, update the DNS record, keep the old host warm for 48 hours for instant rollback, and finally raise TTL back up to 3,600 seconds to save DNS query costs. At global scale, Anycast DNS (Route 53, Cloudflare) and health-checked failover routing steer traffic away from dead regions automatically [5]."},
    {"kind": "img", "file": "dh_10.png", "w": 500, "h": 196, "caption": "Diagram 10: Zero-Downtime Hosting Migration With TTL Strategy."},
    {"kind": "diag_read", "text": "How to read Diagram 10: Follow steps 1 -> 2 -> 3 left to right: lower TTL (86400s -> 60s), wait 24h, stand up and verify the new host, then cut over DNS and raise TTL back. The dashed purple return arrow keeps the old host warm 48h for instant rollback."},

    {"kind": "h2", "text": "17. Common beginner mistakes"},
    {"kind": "tbl", "widths": [190, 210, 248], "rows": [
        ["Mistake", "What Breaks", "Correct Approach"],
        ["Assuming domain = hosting", "Site shows registrar parking page", "Buy/provision hosting and wire A/CNAME records."],
        ["Putting CNAME on root (@)", "Breaks MX email records on apex", "Use A/AAAA or provider ALIAS/flattening on @."],
        ["Forgetting DNS propagation TTL", "Old IP stays cached during launch", "Lower TTL to 60s a day before migrating."],
        ["Skipping SPF/DKIM/DMARC TXT", "Emails land in Spam folder", "Add all three mail-auth TXT/CNAME records."],
        ["Exposing DB port 5432 publicly", "Bots brute-force database", "Bind DB to private VPC/localhost only; expose 80/443."],
    ]},

    {"kind": "h2", "text": "18. Close relatives"},
    {"kind": "tbl", "widths": [150, 220, 278], "rows": [
        ["Related Concept", "How It Differs", "Where Covered in Notes"],
        ["DNS Protocol Internals", "Deep packet format, Anycast, DNSSEC", "03. Networking / 0.1 Networking & DNS"],
        ["TLS / HTTPS Handshake", "Asymmetric certs, cipher suites, mTLS", "03. Networking / 0.3 TLS & HTTPS"],
        ["CDN & Load Balancers", "Edge caching & multi-origin routing", "03. Networking / 0.4 & 2.2 HLD"],
        ["CI/CD & Deployment", "How code gets built & pushed to host", "12. CI/CD & Deployment"],
    ]},

    {"kind": "h2", "text": "19. When to use it and trade-offs"},
    {"kind": "tbl", "widths": [140, 250, 258], "rows": [
        ["Hosting Choice", "Strengths", "Trade-Offs"],
        ["Static + CDN (Vercel / S3)", "Fastest global latency, near-zero cost, zero server patching", "No persistent backend process or local DB"],
        ["PaaS (Render / Railway)", "Push-to-deploy speed, managed TLS & previews", "Higher unit cost at scale; less kernel control"],
        ["VPS (Hetzner / DO)", "Predictable low cost, full root & Docker control", "You patch OS, backups, firewall & uptime"],
        ["Cloud IaaS / K8s (AWS/GCP)", "Elastic auto-scaling, multi-AZ HA, managed DBs", "Steep complexity & FinOps cost-watch needed [6]"],
    ]},

    {"kind": "h2", "text": "20. Questions an interviewer may ask"},
    {"kind": "tbl", "widths": [250, 398], "rows": [
        ["Interview Question", "Strong Answer Summary"],
        ["What happens in DNS when you type google.com?", "Browser cache -> OS cache -> recursive resolver -> Root (.) -> TLD (.com) -> authoritative NS -> A/AAAA record cached per TTL [1]."],
        ["A record vs. CNAME record?", "A maps a name directly to an IPv4 address. CNAME maps an alias to another domain name (useful for CDNs/PaaS whose IPs change)."],
        ["Why can't you put a standard CNAME on the apex (@)?", "RFC 1034 forbids CNAME coexisting with other records (like NS, SOA, MX). Use ALIAS/ANAME or Cloudflare CNAME flattening instead."],
        ["How do you migrate hosting with zero downtime?", "Lower TTL to 60s 24h early, test new host with curl --resolve, flip DNS, monitor logs, keep old host warm 48h for rollback."],
        ["Why put Nginx/LB in front of your app server?", "Centralizes TLS termination [4], HTTP/2/3, rate limiting, compression, static files, and lets apps restart or scale safely."],
    ]},

    {"kind": "h2", "text": "21. Check yourself"},
    {"kind": "tbl", "widths": [270, 378], "rows": [
        ["Self-Check Prompt", "Answer"],
        ["You changed your A record, and your friend sees the new site while you see the old one. Why?", "DNS TTL caching—your local OS/ISP resolver still holds the old record until its TTL expires."],
        ["Which DNS record routes email for hello@myshop.com?", "The MX (Mail Exchange) record, paired with SPF, DKIM, and DMARC TXT records for deliverability."],
        ["Your HTTPS site returns 502 Bad Gateway. Where is the fault?", "DNS and TLS succeeded, and the reverse proxy is reachable—but the backend app process on its internal port is down or unreachable."],
        ["When should you pick a VPS over static CDN hosting?", "When you need a long-running backend process, custom system packages, WebSockets, or self-hosted databases."],
    ]},

    {"kind": "h2", "text": "22. References"},
    {"kind": "p", "text": "[1] P. Mockapetris, RFC 1034 — Domain Names: Concepts and Facilities (IETF, 1987). Backs DNS hierarchy, zones, caching, and apex record rules."},
    {"kind": "p", "text": "[2] P. Mockapetris, RFC 1035 — Domain Names: Implementation and Specification (IETF, 1987). Backs A, CNAME, MX, NS, TXT records, and TTL."},
    {"kind": "p", "text": "[3] R. Barnes et al., RFC 8555 — Automatic Certificate Management Environment (ACME) (IETF, 2019). Backs automated TLS certificates via Let's Encrypt."},
    {"kind": "p", "text": "[4] E. Rescorla, RFC 8446 — The Transport Layer Security (TLS) Protocol Version 1.3 (IETF, 2018). Backs HTTPS handshakes and TLS termination."},
    {"kind": "p", "text": "[5] AWS Route 53 Documentation — Routing Policies, Alias Records & Health Checks (AWS). Backs apex aliasing and failover routing."},
    {"kind": "p", "text": "[6] AWS Well-Architected Framework — Operational Excellence & Cost Optimization Pillars (AWS). Backs cloud hosting trade-offs and FinOps."},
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


def mutate(tab_id: str, ops: list, tag: str) -> None:
    if not ops:
        return
    p = SCRATCH / f"dh_{tag}.json"
    p.write_text(json.dumps(ops, indent=2), encoding="utf-8")
    run_gdocs(f'mutate batch {DOC_ID} -f "{p}" --tab {tab_id}')
    p.unlink(missing_ok=True)


def main() -> None:
    # 1. Pre-flight Quality Gate (Rule 94)
    preflight_check(ITEMS, allow_non_22_exception=False)
    print("[Gate] Pre-flight check PASSED (22 steps, 10 diagrams, 8 tables, In real life, #E0F2FE)")

    # 2. Clear doc & enforce Landscape 792x612pt
    d = json.loads(run_gdocs(f"readonly read {DOC_ID} --json"))
    tab_id = d["tabs"][0]["tabProperties"]["tabId"]
    body = d["tabs"][0]["documentTab"]["body"]["content"]
    end_idx = body[-1]["endIndex"] - 1
    init_ops = [
        {"op": "raw", "raw_request": {"updateDocumentStyle": {"documentStyle": {"pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}}, "marginTop": {"magnitude": 72, "unit": "PT"}, "marginBottom": {"magnitude": 72, "unit": "PT"}, "marginLeft": {"magnitude": 72, "unit": "PT"}, "marginRight": {"magnitude": 72, "unit": "PT"}}, "fields": "pageSize,marginTop,marginBottom,marginLeft,marginRight"}}}
    ]
    if end_idx > 1:
        init_ops.append({"op": "raw", "raw_request": {"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end_idx, "tabId": tab_id}}}})
    mutate(tab_id, init_ops, "init")

    # 3. Stream items cleanly (tables inserted in 2-step read-after-insert for exact indices)
    for idx, item in enumerate(ITEMS):
        kind = item["kind"]
        d_cur = json.loads(run_gdocs(f"readonly read {DOC_ID} --json"))
        ins = d_cur["tabs"][0]["documentTab"]["body"]["content"][-1]["endIndex"] - 1

        if kind == "tbl":
            rows = item["rows"]
            widths = item["widths"]
            mutate(tab_id, [{"op": "raw", "raw_request": {"insertTable": {"location": {"index": ins, "tabId": tab_id}, "rows": len(rows), "columns": len(widths)}}}], f"t{idx}a")
            d_t = json.loads(run_gdocs(f"readonly read {DOC_ID} --json"))
            tbl = [el for el in d_t["tabs"][0]["documentTab"]["body"]["content"] if "table" in el][-1]
            t_start = tbl["startIndex"]
            ops = [
                {"op": "raw", "raw_request": {"updateTableColumnProperties": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "columnIndices": [c_i], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": {"magnitude": w_pt, "unit": "PT"}}, "fields": "width,widthType"}}}
                for c_i, w_pt in enumerate(widths)
            ]
            # Style header & alternating row backgrounds
            for r_i in range(len(rows)):
                bg = HDR_BG if r_i == 0 else (ALT_BG if r_i % 2 == 0 else {"red": 1.0, "green": 1.0, "blue": 1.0})
                ops.append({"op": "raw", "raw_request": {"updateTableCellStyle": {"tableRange": {"tableCellLocation": {"tableStartLocation": {"index": t_start, "tabId": tab_id}, "rowIndex": r_i, "columnIndex": 0}, "rowSpan": 1, "columnSpan": len(widths)}, "tableCellStyle": {"backgroundColor": {"color": {"rgbColor": bg}}, "borderTop": CELL_BORDER, "borderBottom": CELL_BORDER, "borderLeft": CELL_BORDER, "borderRight": CELL_BORDER, "paddingTop": {"magnitude": 5, "unit": "PT"}, "paddingBottom": {"magnitude": 5, "unit": "PT"}, "paddingLeft": {"magnitude": 7, "unit": "PT"}, "paddingRight": {"magnitude": 7, "unit": "PT"}, "contentAlignment": "MIDDLE"}, "fields": "backgroundColor,borderTop,borderBottom,borderLeft,borderRight,paddingTop,paddingBottom,paddingLeft,paddingRight,contentAlignment"}}})
            # Insert text bottom-right -> top-left
            for r_i in reversed(range(len(rows))):
                for c_i in reversed(range(len(widths))):
                    c_idx = tbl["table"]["tableRows"][r_i]["tableCells"][c_i]["content"][0]["startIndex"]
                    txt = rows[r_i][c_i]
                    ops.append({"op": "raw", "raw_request": {"insertText": {"location": {"index": c_idx, "tabId": tab_id}, "text": txt}}})
                    is_hdr = r_i == 0
                    fg = {"red": 1.0, "green": 1.0, "blue": 1.0} if is_hdr else {"red": 0.1176, "green": 0.1608, "blue": 0.2314}
                    ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": c_idx, "endIndex": c_idx + u16len(txt), "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 10, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "bold": (is_hdr or c_i == 0), "foregroundColor": {"color": {"rgbColor": fg}}}, "fields": "fontSize,weightedFontFamily,bold,foregroundColor"}}})
            mutate(tab_id, ops, f"t{idx}b")
        elif kind == "img":
            cap = item["caption"] + "\n"
            block = "\n" + cap
            s_im = ins
            s_cap = s_im + 1
            s_end = s_cap + u16len(cap)
            mutate(tab_id, [
                {"op": "raw", "raw_request": {"insertText": {"location": {"index": ins, "tabId": tab_id}, "text": block}}},
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_im, "endIndex": s_cap, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 3, "unit": "PT"}}, "fields": "alignment,spaceAbove,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": s_cap, "endIndex": s_end, "tabId": tab_id}, "paragraphStyle": {"alignment": "CENTER", "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "alignment,spaceBelow"}}},
                {"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": s_cap, "endIndex": s_end - 1, "tabId": tab_id}, "textStyle": {"italic": True, "fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}, "foregroundColor": {"color": {"rgbColor": {"red": 0.3490, "green": 0.4000, "blue": 0.4706}}}}, "fields": "italic,fontSize,weightedFontFamily,foregroundColor"}}},
                {"op": "raw", "raw_request": {"insertInlineImage": {"location": {"index": s_im, "tabId": tab_id}, "uri": f"{RAW_BASE}/{item['file']}", "objectSize": {"width": {"magnitude": item["w"], "unit": "PT"}, "height": {"magnitude": item["h"], "unit": "PT"}}}}},
            ], f"i{idx}")
        else:
            txt = item["text"] + "\n"
            end_t = ins + u16len(txt)
            ops = [{"op": "raw", "raw_request": {"insertText": {"location": {"index": ins, "tabId": tab_id}, "text": txt}}}]
            if kind == "h1":
                ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins, "endIndex": end_t, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_1", "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,spaceBelow"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": end_t - 1, "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": NAVY_RGB}}, "bold": True}, "fields": "foregroundColor,bold"}}})
            elif kind == "h2":
                ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins, "endIndex": end_t, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "HEADING_2", "spaceAbove": {"magnitude": 14, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": H2_BG_RGB}}}, "borderLeft": H2_BORDER}, "fields": "namedStyleType,spaceAbove,spaceBelow,shading,borderLeft"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": end_t - 1, "tabId": tab_id}, "textStyle": {"foregroundColor": {"color": {"rgbColor": NAVY_RGB}}, "bold": True}, "fields": "foregroundColor,bold"}}})
            elif kind == "key_idea":
                ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins, "endIndex": end_t, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 120, "spaceAbove": {"magnitude": 6, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": CALLOUT_BG_RGB}}}, "borderLeft": CALLOUT_BORDER}, "fields": "namedStyleType,lineSpacing,spaceAbove,spaceBelow,shading,borderLeft"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": end_t - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": ins + u16len("Key idea:")}, "textStyle": {"bold": True}, "fields": "bold"}}})
            elif kind == "words":
                ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins, "endIndex": end_t, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 120, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 6, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": WORDS_BG_RGB}}}, "borderLeft": WORDS_BORDER}, "fields": "namedStyleType,lineSpacing,spaceAbove,spaceBelow,shading,borderLeft"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": end_t - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 10.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": ins + u16len("Words you need:")}, "textStyle": {"bold": True}, "fields": "bold"}}})
            elif kind == "diag_read":
                ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins, "endIndex": end_t, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 120, "spaceBelow": {"magnitude": 8, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": DIAG_READ_BG_RGB}}}, "borderLeft": DIAG_READ_BORDER}, "fields": "namedStyleType,lineSpacing,spaceBelow,shading,borderLeft"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": end_t - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}})
                colon = txt.find(":") + 1
                if colon > 0:
                    ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": ins + u16len(txt[:colon])}, "textStyle": {"bold": True}, "fields": "bold"}}})
            elif kind == "code":
                ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins, "endIndex": end_t, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 112, "spaceAbove": {"magnitude": 4, "unit": "PT"}, "spaceBelow": {"magnitude": 8, "unit": "PT"}, "shading": {"backgroundColor": {"color": {"rgbColor": CODE_BG_RGB}}}, "borderLeft": CODE_BORDER}, "fields": "namedStyleType,lineSpacing,spaceAbove,spaceBelow,shading,borderLeft"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": end_t - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 9.5, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Consolas"}}, "fields": "fontSize,weightedFontFamily"}}})
            else:
                ops.append({"op": "raw", "raw_request": {"updateParagraphStyle": {"range": {"startIndex": ins, "endIndex": end_t, "tabId": tab_id}, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "lineSpacing": 122, "spaceBelow": {"magnitude": 6, "unit": "PT"}}, "fields": "namedStyleType,lineSpacing,spaceBelow"}}})
                ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": end_t - 1, "tabId": tab_id}, "textStyle": {"fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial"}}, "fields": "fontSize,weightedFontFamily"}}})
                for lead in ("In real life:", "Step 1:", "Step 2:", "Step 3:", "Step 4:", "Without Domain, DNS & proper hosting separation:", "With Domain, DNS & edge-backed hosting:", "What it is NOT:"):
                    if txt.startswith(lead):
                        ops.append({"op": "raw", "raw_request": {"updateTextStyle": {"range": {"startIndex": ins, "endIndex": ins + u16len(lead)}, "textStyle": {"bold": True}, "fields": "bold"}}})
                        break
            mutate(tab_id, ops, f"p{idx}")
        if idx % 10 == 0:
            print(f"[Progress] {idx + 1}/{len(ITEMS)} blocks published...", flush=True)

    # 4. Post-publish Quality Gate (Rule 94)
    postpublish_verify(DOC_ID, tab_id, allow_non_22_exception=False)
    print(f"[DONE] 0.5 Domain, DNS & Web Hosting ({DOC_ID}) passed ALL Rule 94 checks!")


if __name__ == "__main__":
    main()
