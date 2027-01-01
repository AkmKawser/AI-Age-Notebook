"""System design schematic for Project 2 (WordPress), from docs 1.2 and 1.5. Rule 171 style.
Writes SVG and 3840x2280 PNG to architecture/architecture image/."""
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "architecture" / "architecture image"
INK, SUB, BUS, ACT, AMB, PLN = "#0F172A", "#475569", "#334155", "#047857", "#C2410C", "#64748B"
S = []

def t(x, y, s, size=10, fill=INK, w=400, anchor="middle", mono=False):
    f = "Consolas, monospace" if mono else "Segoe UI, sans-serif"
    S.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{f}" font-size="{size}" font-weight="{w}" fill="{fill}">{s}</text>')

def box(x, y, w, h, title, lines=(), kind="solid"):
    col, dash = {"solid": (ACT, ""), "test": (AMB, ""), "open": (PLN, ' stroke-dasharray="5,3"')}[kind]
    S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#FFFFFF" stroke="{col}" stroke-width="1.5"{dash}/>')
    S.append(f'<rect x="{x}" y="{y}" width="3.5" height="{h}" fill="{col}"/>')
    top = y + h / 2 - (len(lines) * 13) / 2 + 4
    t(x + w / 2, top, title, 12, w=700)
    for i, line in enumerate(lines):
        t(x + w / 2, top + 14 + i * 13, line, 9, SUB, mono=True)

def store(x, y, w, h, title, lines):
    S.append(f'<path d="M{x} {y+9} V{y+h-9} A{w/2} 9 0 0 0 {x+w} {y+h-9} V{y+9}" fill="#FFFFFF" stroke="{ACT}" stroke-width="1.5"/>')
    S.append(f'<ellipse cx="{x+w/2}" cy="{y+9}" rx="{w/2}" ry="9" fill="#FFFFFF" stroke="{ACT}" stroke-width="1.5"/>')
    t(x + w / 2, y + 35, title, 11.5, w=700)
    for i, line in enumerate(lines):
        t(x + w / 2, y + 49 + i * 12, line, 8.6, SUB, mono=True)

def actor(x, y, title, sub):
    S.append(f'<rect x="{x}" y="{y}" width="120" height="56" rx="2" fill="#F1F5F9" stroke="{INK}" stroke-width="1.4"/>')
    t(x + 60, y + 25, title, 11.5, w=700)
    t(x + 60, y + 41, sub, 8.8, SUB, mono=True)

def zone(x, y, w, h, label):
    S.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#94A3B8" stroke-width="1.2" stroke-dasharray="7,4"/>')
    t(x + 12, y + 15, label, 9.5, BUS, 700, "start", True)

def wire(pts, both=False):
    d = "M" + " L".join(f"{a} {b}" for a, b in pts)
    extra = ' marker-start="url(#a)"' if both else ""
    S.append(f'<path d="{d}" fill="none" stroke="{BUS}" stroke-width="1.3" marker-end="url(#a)"{extra}/>')

def label(x, y, s, anchor="middle"):
    w = len(s) * 4.7 + 6
    left = x - w / 2 if anchor == "middle" else x - 3
    S.append(f'<rect x="{left}" y="{y-9}" width="{w}" height="12" fill="#FFFFFF"/>')
    t(x, y, s, 8.5, BUS, anchor=anchor, mono=True)

# sheet, grid, spec strip
S.append('<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#334155"/></marker>'
         '<pattern id="g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#F1F5F9" stroke-width="1"/></pattern></defs>')
S.append('<rect width="1280" height="760" fill="#FFFFFF"/><rect width="1280" height="760" fill="url(#g)"/>')
S.append(f'<rect x="12" y="10" width="1256" height="30" fill="{INK}"/>')
t(26, 30, "FIG 2.1 | PROJECT 2 SYSTEM DESIGN: WORDPRESS FOR BANGLADESH (PDFs, VIDEOS, COURSES)", 12.5, "#FFFFFF", 700, "start", True)
t(1254, 30, "DESIGN ONLY, NOTHING BUILT | REV 1 | DOCS 1.2, 1.5", 11, "#FFFFFF", 400, "end", True)

zone(350, 90, 560, 470, "LITESPEED MANAGED HOST (SINGAPORE) | WORDPRESS 7.1 | PHP 8.4")
zone(965, 78, 290, 116, "VIDEO DELIVERY")
zone(185, 628, 535, 100, "DELIVERY PIPELINE")

actor(30, 262, "Student", "browser")
actor(30, 380, "Staff", "admin, support, finance")
box(200, 250, 115, 200, "Cloudflare", ("free CDN", "+ firewall"))

box(380, 122, 140, 52, "LiteSpeed Cache", ("public pages",))
box(560, 118, 320, 60, "Theme", ("GeneratePress child bd-learn + Elementor",))
box(560, 198, 320, 60, "WooCommerce", ("catalogue, cart, checkout, orders",))
box(560, 280, 320, 210, "Plugin bd-core", (
    "REST /wp-json/bd/v1:",
    "checkout, payments callback, orders,",
    "downloads, progress, refunds, dashboard",
    "",
    "services: Order, Payment, Enrolment,",
    "Download, Refund, Audit",
    "",
    "PaymentGateway adapters:",
    "Aggregator, bKash, BankTransfer",
    "(bank transfer: finance verifies)"))
store(380, 196, 140, 104, "MariaDB 11.8", ("WooCommerce +", "bd_ tables"))
store(380, 356, 140, 100, "Private files", ("PDFs, no public", "URL"))

box(980, 100, 125, 78, "Bunny Stream", ("paid video", "first candidate"), "test")
box(1117, 100, 125, 78, "YouTube", ("free video",))
box(980, 278, 262, 42, "SSLCommerz", ("cards, banking, wallets (candidate)",), "test")
box(980, 334, 262, 42, "bKash", ("tokenized checkout",))
box(980, 392, 262, 42, "Email", ("FluentSMTP + mail service",))
box(980, 446, 262, 42, "SMS provider", ("not chosen yet",), "open")
box(980, 512, 262, 42, "Google Drive", ("UpdraftPlus + host backups",))
box(980, 574, 262, 42, "Uptime monitoring", ("outside HTTP check",))

actor(30, 652, "Developer", "git push")
box(200, 652, 135, 56, "GitHub Actions", ("checks, tests",))
box(392, 652, 135, 56, "Staging", ("copy of the site",))
S.append(f'<polygon points="635,646 690,680 635,714 580,680" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>')
t(635, 677, "Owner", 10.5, w=700); t(635, 690, "approves?", 10.5, w=700)

# request path
wire([(150, 290), (200, 290)]); label(175, 283, "HTTPS")
wire([(150, 408), (200, 408)]); label(175, 401, "HTTPS")
wire([(315, 300), (335, 300), (335, 148), (380, 148)])
wire([(520, 148), (560, 148)])
wire([(720, 178), (720, 198)])
wire([(720, 258), (720, 280)], True)
wire([(560, 228), (520, 228)], True); label(540, 221, "SQL")
wire([(560, 320), (540, 320), (540, 272), (520, 272)], True)
wire([(560, 406), (520, 406)]); label(540, 399, "read")
# video goes straight to the browser
wire([(90, 262), (90, 66), (1105, 66), (1105, 78)], True)
label(640, 69, "video streams direct to the browser: signed link (paid), embed (free)")
# outside services
wire([(880, 299), (980, 299)], True); label(945, 292, "pay+callback")
wire([(880, 355), (980, 355)], True); label(945, 348, "pay+callback")
wire([(880, 413), (980, 413)]); label(945, 406, "send")
wire([(880, 467), (980, 467)]); label(945, 460, "send")
wire([(910, 533), (980, 533)]); label(945, 526, "backup")
wire([(980, 595), (860, 595), (860, 560)]); label(920, 588, "check")
# pipeline
wire([(150, 680), (200, 680)])
wire([(335, 680), (392, 680)]); label(363, 673, "deploy")
wire([(527, 680), (580, 680)])
wire([(690, 680), (760, 680), (760, 560)]); label(760, 622, "yes: deploy to production")
t(630, 545, "Payment callbacks are signed; the server re-checks the amount before access is granted.", 9.5, SUB, mono=True)

# legend
S.append(f'<rect x="980" y="636" width="272" height="104" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>')
t(992, 653, "LEGEND", 10, INK, 700, "start", True)
for i, (col, dash, s) in enumerate([(ACT, "", "designed component"), (AMB, "", "first candidate, test pending"), (PLN, ' stroke-dasharray="4,3"', "not chosen yet")]):
    y = 662 + i * 20
    S.append(f'<rect x="992" y="{y}" width="26" height="12" fill="#FFFFFF" stroke="{col}" stroke-width="1.6"{dash}/>')
    t(1028, y + 10, s, 9.5, SUB, anchor="start", mono=True)
S.append(f'<path d="M992 727 H1018" stroke="{BUS}" stroke-width="1.3" marker-start="url(#a)" marker-end="url(#a)"/>')
t(1028, 730, "request and reply", 9.5, SUB, anchor="start", mono=True)

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="760" viewBox="0 0 1280 760">' + "".join(S) + "</svg>")
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "project2_wordpress_architecture.svg").write_text(svg, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 760}, device_scale_factor=3)
    pg.set_content(f'<body style="margin:0">{svg}</body>')
    pg.screenshot(path=str(OUT / "project2_wordpress_architecture.png"))
    b.close()
print("done")
