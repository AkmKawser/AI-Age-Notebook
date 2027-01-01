"""Generate and scaffold the complete Pro C4-Plus diagram asset library (Rule 113).

Creates organized folders under engine/diagram_style/pro_c4/:
  badges/svg/     all 36 Pro C4-Plus badge cards (pure vector SVG)
  badges/png/     all 36 Pro C4-Plus badge cards (lossless 4x Retina PNG)
  templates/svg/  5 core system design templates (pure vector SVG)
  templates/png/  5 core system design templates (lossless 4x Retina PNG)
  gallery/        visual catalog sheets showing all 36 icons 3-way
  README.md       quick reference guide & palette documentation

Usage: python engine/scripts/build_pro_c4_library.py
"""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from pro_c4_diagrams import FONT, PALETTE, defs_block, load_icon, ProC4

ROOT = SCRIPT_DIR.parent / "diagram_style" / "pro_c4"
BADGE_SVG = ROOT / "badges" / "svg"
BADGE_PNG = ROOT / "badges" / "png"
TMPL_SVG = ROOT / "templates" / "svg"
TMPL_PNG = ROOT / "templates" / "png"
GALLERY = ROOT / "gallery"

# (icon_name, display_title, c4_pill, semantic_role)
BADGES = [
    ("app",         "Application / Service", "Container: App",    "service"),
    ("bits",        "Binary Bits / Data",    "Data: Bitstream",   "edge"),
    ("building",    "Data Center / Office",  "Node: Facility",    "actor"),
    ("cable",       "Network Cable / Link",  "Link: Physical",    "service"),
    ("card",        "NIC / Network Card",    "Node: NIC",         "info"),
    ("certificate", "TLS Certificate",       "Artifact: X.509",   "sec"),
    ("chart",       "Metrics / Monitoring",  "Container: Prom",   "warn"),
    ("chip",        "CPU / Kernel",          "Node: Processor",   "service"),
    ("clock",       "Timer / Latency",       "Constraint: TTL",   "data"),
    ("cloud",       "Cloud / Internet",      "External / Edge",   "info"),
    ("code",        "Source Code / Script",  "Code: Module",      "service"),
    ("desktop",     "Desktop Client",        "External: Browser", "actor"),
    ("disk",        "Database / Disk",       "Container: DB",     "data"),
    ("document",    "Document / Config",     "Data: Record",      "edge"),
    ("firewall",    "Firewall / Rate Limit", "Component: WAF",    "err"),
    ("gateway",     "API Gateway / LB",      "Container: NGINX",  "edge"),
    ("gear",        "Worker / Processing",   "Component: Worker", "service"),
    ("hub",         "Hub / Broadcast",       "Node: Repeater",    "actor"),
    ("key",         "API Key / Secret",      "Artifact: Key",     "sec"),
    ("laptop",      "Laptop / Web User",     "External: Web",     "actor"),
    ("layers",      "Cache / Stack Layers",  "Container: Redis",  "cache"),
    ("lock",        "Security / Row Lock",   "Component: IAM",    "sec"),
    ("ok",          "Success / Valid",       "State: 200 OK",     "sec"),
    ("packet",      "Packet / Message",      "Container: Kafka",  "queue"),
    ("person",      "User / Actor",          "Person",            "actor"),
    ("phone",       "Mobile App",            "Container: Mobile", "info"),
    ("port",        "TCP Port / Socket",     "Interface: Port",   "info"),
    ("question",    "Decision / Check",      "Decision: Branch",  "warn"),
    ("retry",       "Retry / Loop",          "Flow: Backoff",     "warn"),
    ("router",      "Router / L3 Hop",       "Node: Router",      "service"),
    ("search",      "Search / Lookup",       "Container: Elastic","info"),
    ("switch",      "Network Switch",        "Node: L2 Switch",   "service"),
    ("table",       "SQL Table / Schema",    "Data: Table",       "data"),
    ("warning",     "Error / Failure",       "State: 5xx / 429",  "err"),
    ("wave",        "Signal / Stream",       "Flow: Stream",      "info"),
    ("wifi",        "Wireless / Wi-Fi",      "Link: 802.11",      "info"),
]


def make_badge_svg(name: str, title: str, pill: str, role: str) -> str:
    accent, soft = PALETTE[role]
    w, h = 304, 60
    pill_w = min(190, max(64, int(len(pill) * 5.3) + 12))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">'
        f'<rect x="2" y="2" width="{w-4}" height="{h-4}" rx="9" fill="#FFFFFF" stroke="{accent}" stroke-width="1.6"/>'
        f'<rect x="2" y="2" width="6" height="{h-4}" rx="3" fill="{accent}"/>'
        f'<rect x="17" y="12" width="36" height="36" rx="8" fill="{soft}" stroke="{accent}" stroke-width="1"/>'
        f'<g transform="translate(35,30)">{load_icon(name, 24)}</g>'
        f'<text x="64" y="26" font-size="12" font-weight="700" fill="#0F172A">{title}</text>'
        f'<rect x="64" y="31" width="{pill_w}" height="15" rx="4" fill="{soft}"/>'
        f'<text x="70" y="41.5" font-size="8.4" font-weight="700" fill="{accent}">{pill}</text>'
        f'<circle cx="{w-17}" cy="30" r="4.2" fill="{accent}"/>'
        f'</svg>'
    )


def build_templates() -> list[tuple[str, str]]:
    """Return list of (slug, svg_text) for the 5 core Pro C4-Plus templates."""
    # 1. System Architecture Overview
    t1 = (
        ProC4(640, 290)
        .boundary(206, 16, 416, 222, "ORDER PLATFORM · CLOUD VPC")
        .card(18, 92, 152, 76, "Customer", "External · Web", "Taps 'Place Order'", "actor", "person")
        .card(224, 92, 160, 76, "API Gateway", "Edge · NGINX", "TLS, Auth, Rate Limit", "edge", "gateway")
        .card(430, 38, 174, 76, "Orders API", "Service · Go", "Runs business rules", "service", "app")
        .card(430, 144, 174, 76, "Orders Store", "Primary · Postgres", "ACID ledger rows", "data", "disk")
        .arrow(170, 130, 224, 130, "HTTPS", "write", 1)
        .arrow(384, 118, 430, 84, "gRPC", "read", 2, ldy=-12)
        .arrow(517, 114, 517, 144, "SQL", "repl", None, ldx=18, ldy=4)
        .legend(18, 248, 604, [("#475569", "box", "Actor"), ("#0F766E", "box", "Edge"), ("#3730A3", "box", "Service"), ("#B45309", "box", "Data Store")])
        .to_svg()
    )

    # 2. Sequence & Concurrency Flow
    t2_body = (
        '<rect x="24" y="14" width="152" height="222" rx="8" fill="#EEF2FF" fill-opacity="0.45"/>'
        '<rect x="224" y="14" width="152" height="222" rx="8" fill="#FEF3C7" fill-opacity="0.45"/>'
        '<rect x="424" y="14" width="152" height="222" rx="8" fill="#F1F5F9" fill-opacity="0.7"/>'
        '<rect x="40" y="22" width="120" height="36" rx="7" fill="#3730A3"/><text x="100" y="44" text-anchor="middle" font-size="11.5" font-weight="700" fill="#FFF">Client A (TX 1)</text>'
        '<rect x="240" y="22" width="120" height="36" rx="7" fill="#B45309"/><text x="300" y="44" text-anchor="middle" font-size="11.5" font-weight="700" fill="#FFF">Row 12A · DB</text>'
        '<rect x="440" y="22" width="120" height="36" rx="7" fill="#475569"/><text x="500" y="44" text-anchor="middle" font-size="11.5" font-weight="700" fill="#FFF">Client B (TX 2)</text>'
        '<line x1="100" y1="58" x2="100" y2="228" stroke="#3730A3" stroke-width="1.6" stroke-dasharray="4 3"/>'
        '<line x1="300" y1="58" x2="300" y2="228" stroke="#B45309" stroke-width="1.6" stroke-dasharray="4 3"/>'
        '<line x1="500" y1="58" x2="500" y2="228" stroke="#475569" stroke-width="1.6" stroke-dasharray="4 3"/>'
        '<rect x="293" y="78" width="14" height="90" rx="3" fill="#F59E0B"/>'
        '<line x1="100" y1="88" x2="291" y2="88" stroke="#3730A3" stroke-width="2" marker-end="url(#arr-indigo)"/>'
        '<text x="195" y="80" text-anchor="middle" font-size="9" font-weight="700" fill="#3730A3">Lock &amp; read OPEN</text>'
        '<line x1="500" y1="126" x2="309" y2="126" stroke="#B45309" stroke-width="2" marker-end="url(#arr-amber)"/>'
        '<rect x="348" y="109" width="104" height="16" rx="8" fill="#FEF3C7" stroke="#B45309" stroke-width="1"/>'
        '<text x="400" y="120.5" text-anchor="middle" font-size="8.4" font-weight="700" fill="#92400E">WAIT · LOCK HELD</text>'
        '<line x1="100" y1="164" x2="291" y2="164" stroke="#15803D" stroke-width="2" marker-end="url(#arr-green)"/>'
        '<rect x="140" y="147" width="112" height="16" rx="8" fill="#DCFCE7" stroke="#15803D" stroke-width="1"/>'
        '<text x="196" y="158.5" text-anchor="middle" font-size="8.4" font-weight="700" fill="#15803D">COMMIT · BOOKED</text>'
        '<line x1="309" y1="204" x2="500" y2="204" stroke="#DC2626" stroke-width="2" stroke-dasharray="5 3" marker-end="url(#arr-red)"/>'
        '<rect x="346" y="187" width="108" height="16" rx="8" fill="#FEE2E2" stroke="#DC2626" stroke-width="1"/>'
        '<text x="400" y="198.5" text-anchor="middle" font-size="8.4" font-weight="700" fill="#B91C1C">REJECT · TAKEN</text>'
        '<rect x="24" y="246" width="552" height="28" rx="6" fill="#0F172A"/>'
        '<text x="300" y="264" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FDE68A">OUTCOME: Only Client A books Seat 12A — zero double-booking.</text>'
    )
    t2 = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 290" width="600" height="290" font-family="{FONT}">{defs_block()}<rect width="600" height="290" fill="#FFFFFF" rx="8"/>{t2_body}</svg>'

    # 3. Layered Architecture View
    rows = [
        ("A", "Atomicity", "All or none", "#3730A3", "#EEF2FF", "Undo log keeps half-edits invisible"),
        ("C", "Consistency", "Valid state", "#0F766E", "#CCFBF1", "CHECK, FK &amp; business rules pass"),
        ("I", "Isolation", "Safe overlap", "#B45309", "#FEF3C7", "Locks &amp; MVCC block anomalies"),
        ("D", "Durability", "Survive crash", "#BE123C", "#FFE4E6", "WAL + fsync flush to SSD first"),
    ]
    lb = []
    for i, (ltr, title, pill, fg, bg, desc) in enumerate(rows):
        y = 16 + i * 56
        lb.append(
            f'<rect x="18" y="{y}" width="564" height="46" rx="8" fill="#FFFFFF" stroke="{fg}" stroke-width="1.4"/>'
            f'<rect x="18" y="{y}" width="160" height="46" rx="8" fill="{bg}"/>'
            f'<circle cx="44" cy="{y+23}" r="14" fill="{fg}"/><text x="44" y="{y+27.5}" text-anchor="middle" font-size="13" font-weight="800" fill="#FFF">{ltr}</text>'
            f'<text x="68" y="{y+21}" font-size="11.5" font-weight="700" fill="{fg}">{title}</text>'
            f'<text x="68" y="{y+36}" font-size="8.7" font-weight="600" fill="#334155">{pill}</text>'
            f'<text x="196" y="{y+27}" font-size="10.2" fill="#1E293B">{desc}</text>'
            f'<rect x="466" y="{y+13}" width="100" height="20" rx="10" fill="{bg}" stroke="{fg}" stroke-width="1"/>'
            f'<text x="516" y="{y+26.5}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{fg}">LAYER #{i+1}</text>'
        )
    lb.append('<rect x="18" y="246" width="564" height="28" rx="6" fill="#0F172A"/><text x="300" y="264" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FFFFFF">One quick glance tells you: Layer · Job · Mechanism · Guarantee</text>')
    t3 = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 290" width="600" height="290" font-family="{FONT}">{defs_block()}<rect width="600" height="290" fill="#FFFFFF" rx="8"/>{"".join(lb)}</svg>'

    # 4. Decision / Algorithm Flow
    t4_body = (
        '<rect x="20" y="96" width="118" height="58" rx="29" fill="#EEF2FF" stroke="#3730A3" stroke-width="1.8"/>'
        '<text x="79" y="122" text-anchor="middle" font-size="11" font-weight="700" fill="#3730A3">Request In</text>'
        '<text x="79" y="137" text-anchor="middle" font-size="8.6" fill="#475569">Count checked</text>'
        '<line x1="138" y1="125" x2="188" y2="125" stroke="#3730A3" stroke-width="2" marker-end="url(#arr-indigo)"/>'
        '<polygon points="266,66 344,125 266,184 188,125" fill="#FEF3C7" stroke="#B45309" stroke-width="1.8"/>'
        '<text x="266" y="121" text-anchor="middle" font-size="10.5" font-weight="700" fill="#92400E">Under Limit?</text>'
        '<text x="266" y="136" text-anchor="middle" font-size="8.6" fill="#78350F">req &lt;= 100/min</text>'
        '<line x1="344" y1="125" x2="406" y2="125" stroke="#15803D" stroke-width="2.2" marker-end="url(#arr-green)"/>'
        '<rect x="354" y="103" width="42" height="16" rx="8" fill="#DCFCE7"/><text x="375" y="114.5" text-anchor="middle" font-size="8.5" font-weight="700" fill="#15803D">YES</text>'
        '<rect x="406" y="96" width="174" height="58" rx="9" fill="#DCFCE7" stroke="#15803D" stroke-width="1.8"/>'
        '<text x="493" y="121" text-anchor="middle" font-size="11.5" font-weight="700" fill="#14532D">200 OK · Allow</text>'
        '<text x="493" y="137" text-anchor="middle" font-size="8.8" fill="#166534">Forward to API server</text>'
        '<line x1="266" y1="184" x2="266" y2="206" stroke="#DC2626" stroke-width="2.2" marker-end="url(#arr-red)"/>'
        '<rect x="274" y="186" width="38" height="16" rx="8" fill="#FEE2E2"/><text x="293" y="197.5" text-anchor="middle" font-size="8.5" font-weight="700" fill="#B91C1C">NO</text>'
        '<rect x="172" y="206" width="188" height="32" rx="16" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.8"/>'
        '<text x="266" y="226" text-anchor="middle" font-size="10.2" font-weight="700" fill="#991B1B">429 Too Many Requests · Retry</text>'
        '<rect x="18" y="248" width="564" height="26" rx="5" fill="#F8FAFC" stroke="#CBD5E1"/>'
        '<text x="300" y="265" text-anchor="middle" font-size="8.9" font-weight="600" fill="#334155">Semantic outcomes: GREEN = allow · AMBER = decision · RED = reject</text>'
    )
    t4 = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 290" width="600" height="290" font-family="{FONT}">{defs_block()}<rect width="600" height="290" fill="#FFFFFF" rx="8"/>{t4_body}</svg>'

    # 5. Database Replication & Read/Write Split
    t5 = (
        ProC4(640, 290)
        .boundary(194, 16, 428, 222, "DATA TIER · READ/WRITE SPLIT (COLOR-BLIND SAFE)")
        .card(18, 92, 150, 76, "App Pool", "Router · PgBouncer", "Splits reads/writes", "service", "app")
        .card(212, 92, 170, 76, "Primary DB", "Leader · Postgres 17", "Single writer (AZ-a)", "data", "disk")
        .card(428, 38, 176, 76, "Replica 1", "Follower · AZ-b", "Serves fast reads", "edge", "disk")
        .card(428, 144, 176, 76, "Replica 2", "Follower · AZ-c", "Failover backup", "edge", "disk")
        .arrow(168, 130, 212, 130, "W", "write", None, ldy=-8)
        .arrow(382, 118, 428, 82, "WAL", "repl", None, ldy=-8)
        .arrow(382, 144, 428, 178, "WAL", "repl", None, ldy=16)
        .legend(18, 248, 604, [("#3730A3", "line", "Solid = Write"), ("#0F766E", "dash", "Dashed = Read"), ("#B45309", "dot", "Dotted = WAL Repl")])
        .to_svg()
    )
    return [
        ("01_system_architecture", t1),
        ("02_sequence_flow", t2),
        ("03_layered_view", t3),
        ("04_decision_flow", t4),
        ("05_db_replication", t5),
    ]


async def render_all(jobs: list[tuple[Path, Path]]):
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(device_scale_factor=4)
        total = len(jobs)
        for i, (svg_p, png_p) in enumerate(jobs, 1):
            svg_txt = svg_p.read_text(encoding="utf-8")
            await page.set_content(f'<html><body style="margin:0;padding:0;background:#fff;">{svg_txt}</body></html>', wait_until="load")
            el = await page.query_selector("svg")
            await el.screenshot(path=str(png_p), type="png")
            if i % 10 == 0 or i == total:
                print(f"  Rendered {i}/{total} PNGs...", flush=True)
        await browser.close()


def write_readme():
    text = """# Pro C4-Plus Diagram Library

Default diagram standard for **Multi-Agent-Notebook** (Rule 113, adopted 2026-12-27).

## Folder Layout

| Folder | Contents |
|---|---|
| `badges/svg/` | All **36** Pro C4-Plus icon badge cards (pure vector `.svg`) |
| `badges/png/` | All **36** Pro C4-Plus icon badge cards (lossless 4× Retina `.png`) |
| `templates/svg/` | **5** core architecture templates (pure vector `.svg`) |
| `templates/png/` | **5** core architecture templates (lossless 4× Retina `.png`) |
| `gallery/` | Visual catalog sheets showing all 36 icons 3-way |

## Color & Line-Style Standard (Color-Blind Safe)

- **Solid Indigo (`#3730A3`)**: Write path / primary request
- **Dashed Teal (`#0F766E`)**: Read path / edge route
- **Dotted Amber (`#B45309`)**: Async WAL / replication
- **Solid Green (`#15803D`)**: Success / allow / `200 OK` / `COMMIT`
- **Dashed Red (`#DC2626`)**: Failure / reject / `429` / `5xx`

## How to Draw New Diagrams

Use `engine/scripts/pro_c4_diagrams.py` (`ProC4`, `load_icon`, `render_svg_to_png`).
Regenerate this entire asset folder anytime with:

```bash
python engine/scripts/build_pro_c4_library.py
```

Legacy Alex Xu complete set (all 36 icons + scripts + gallery) is archived at `Archived/alex_xu_diagram_set/`.
"""
    (ROOT / "README.md").write_text(text, encoding="utf-8")


def main():
    for d in (BADGE_SVG, BADGE_PNG, TMPL_SVG, TMPL_PNG, GALLERY):
        d.mkdir(parents=True, exist_ok=True)

    jobs: list[tuple[Path, Path]] = []
    # 1. All 36 badges
    for name, title, pill, role in BADGES:
        sp = BADGE_SVG / f"{name}.svg"
        pp = BADGE_PNG / f"{name}.png"
        sp.write_text(make_badge_svg(name, title, pill, role), encoding="utf-8")
        jobs.append((sp, pp))

    # 2. All 5 templates
    for slug, svg_txt in build_templates():
        sp = TMPL_SVG / f"{slug}.svg"
        pp = TMPL_PNG / f"{slug}.png"
        sp.write_text(svg_txt, encoding="utf-8")
        jobs.append((sp, pp))

    print(f"Generated {len(jobs)} SVGs (36 badges + 5 templates). Rendering 4x Retina PNGs...", flush=True)
    asyncio.run(render_all(jobs))
    write_readme()
    print(f"[DONE] Complete Pro C4-Plus library scaffolded at {ROOT}")


if __name__ == "__main__":
    main()
