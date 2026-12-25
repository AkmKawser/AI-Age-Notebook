"""Render 10 bespoke Alex Xu style conceptual diagrams for
14. Cloud Computing / 0.5 Domain, DNS & Web Hosting (22-step study note).
Saves to engine/scripts/cache/alex_xu_diagrams/dh_01.png .. dh_10.png
and commits/pushes to origin/main for reliable raw.githubusercontent.com embedding.
"""

import asyncio
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(r"C:\Users\USER\Documents\.MYGITHUB\AI-Age-Notebook\engine\scripts")
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (
    COLORS,
    arrow,
    cache_icon,
    cdn_icon,
    db_cluster_icon,
    db_icon,
    dns_icon,
    elbow_arrow,
    load_balancer_icon,
    server_cluster_icon,
    server_icon,
    service_box,
    tier_box,
    tools_box,
    user_box,
    wrap_svg,
)
from playwright.async_api import async_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

OUT_DIR = SCRIPTS_DIR / "cache" / "alex_xu_diagrams"


def d01_zero_to_scale():
    """Step 1: Concept Buildup from 1 VPS to Global Edge & Multi-Region."""
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        service_box(160, 142, "1. Shared / Single VPS\nIP: 203.0.113.10", w=200, h=60),
        arrow(265, 142, 360, 142, "10x", COLORS["arrow_blue"], step=1),
        service_box(465, 142, "2. Domain + DNS + PaaS\napp.example.com -> LB", w=210, h=60),
        arrow(575, 142, 665, 142, "100x", COLORS["arrow_green"], step=2),
        cdn_icon(760, 142, "3. Edge CDN + Multi-AZ"),
        arrow(465, 178, 465, 250, "DNS Records", COLORS["arrow_purple"], label_dx=54, label_dy=0),
        tools_box(465, 290, ["A · AAAA · CNAME · MX · TXT · TTL"], title="Domain Layer"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 1: From Raw IP Address to Domain, DNS & Global Hosting"), w, h


def d02_concept_in_detail():
    """Step 2: Two separate parts — Domain/DNS (Name -> IP) + Hosting (Where Code Lives)."""
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 412, 304, ""),
        tier_box(484, 52, 412, 304, ""),
        tools_box(230, 128, ["Registrar (Namecheap · Cloudflare)", "Nameservers (NS) & Zone File"], title="DOMAIN & DNS"),
        dns_icon(230, 258, "DNS"),
        arrow(230, 178, 230, 212, "resolves", COLORS["arrow_blue"], label_dx=42, label_dy=0),
        arrow(280, 258, 560, 258, "returns IP / CNAME", COLORS["arrow_green"], step=1),
        tools_box(690, 128, ["Shared · VPS · PaaS · Cloud", "Static (S3+CDN) · Containers"], title="WEB HOSTING"),
        server_cluster_icon(690, 258, "Live Origin Host"),
        arrow(690, 178, 690, 212, "runs app", COLORS["arrow_purple"], label_dx=40, label_dy=0),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 2: How Domain/DNS and Web Hosting Fit Together"), w, h


def d03_real_world_example():
    """Step 3: User visits https://myshop.com from a phone."""
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        user_box(130, 176, show_browser=True, show_mobile=True, label="User Opens myshop.com"),
        arrow(245, 176, 330, 176, "1. DNS", COLORS["arrow_blue"], step=1),
        dns_icon(400, 176, "Route53 / CF"),
        arrow(465, 176, 545, 176, "2. HTTPS", COLORS["arrow_green"], step=2),
        cdn_icon(615, 176, "Edge / TLS"),
        arrow(680, 176, 755, 176, "3. Proxy", COLORS["arrow_purple"], step=3),
        server_cluster_icon(815, 176, "Host Origin"),
        tools_box(460, 290, ["Static HTML/JS/Images from CDN  ·  Dynamic API from VPS / Cloud"], title="Response Split"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 3: Real-World Action — Opening https://myshop.com"), w, h


def d04_problem_it_solves():
    """Step 8: Raw IP nightmare vs Domain + Hosting separation."""
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 412, 304, ""),
        tier_box(484, 52, 412, 304, ""),
        user_box(130, 162, show_browser=False, show_mobile=True, label="Users"),
        arrow(220, 162, 310, 162, "203.0.113.9?", COLORS["arrow_red"], error_x=True),
        server_icon(360, 162, "Old IP", "Dead"),
        tools_box(230, 286, ["Users must memorize raw IPs", "Moving servers breaks every link"], title="WITHOUT DOMAIN & DNS"),
        user_box(585, 162, show_browser=False, show_mobile=True, label="Users"),
        arrow(670, 162, 745, 162, "myshop.com", COLORS["arrow_green"]),
        dns_icon(805, 162, "DNS"),
        tools_box(690, 286, ["Change A/CNAME record once", "Zero broken bookmarks or apps"], title="WITH DOMAIN & DNS"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 4: The Problem Domain, DNS & Flexible Hosting Solve"), w, h


def d05_real_life_analogy():
    """Step 9: Street Name, City Directory & Building Rent."""
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        service_box(160, 180, "Domain Name\n= Brand / Shop Sign", w=200, h=68),
        arrow(265, 180, 345, 180, "listed in", COLORS["arrow_blue"], step=1),
        service_box(460, 180, "DNS Zone\n= Phonebook / GPS", w=200, h=68),
        arrow(565, 180, 645, 180, "points to", COLORS["arrow_green"], step=2),
        service_box(760, 180, "Web Hosting\n= Rented Shop Space", w=200, h=68),
        tools_box(460, 292, ["Shared = Kiosk  ·  VPS = Apartment  ·  Dedicated = Whole Building  ·  Cloud = Elastic Mall"], title="Hosting Analogy"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 5: Real-Life Analogy — Sign, Phonebook & Rented Space"), w, h


def d06_parts_cooperate():
    """Step 12: Full DNS resolution hierarchy (Stub -> Resolver -> Root -> TLD -> Auth)."""
    w, h = 920, 420
    parts = [
        tier_box(24, 52, 872, 346, ""),
        user_box(125, 152, show_browser=False, show_mobile=True, label="Browser Stub"),
        arrow(220, 152, 310, 152, "1. query", COLORS["arrow_blue"]),
        cache_icon(380, 152, "Recursive", "ISP / 1.1.1.1"),
        arrow(450, 152, 545, 152, "2. .com?", COLORS["arrow_slate"]),
        dns_icon(610, 152, "Root (.)"),
        arrow(610, 204, 610, 270, "3. ask TLD", COLORS["arrow_purple"], label_dx=52, label_dy=0),
        dns_icon(610, 322, "TLD"),
        arrow(545, 322, 445, 322, "4. ask NS", COLORS["arrow_green"]),
        dns_icon(380, 322, "Auth NS"),
        arrow(315, 322, 220, 210, "5. A record IP", COLORS["arrow_blue"], label_dx=-42, label_dy=10),
        tools_box(800, 236, ["TTL caches IP", "at Browser &", "Recursive", "Resolver"], title="Fast Cache"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 6: How DNS Parts Cooperate (Recursive Lookup)"), w, h


def d07_inside_tools():
    """Step 13: Inside a modern hosting node (TLS -> Reverse Proxy -> App -> DB)."""
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        user_box(130, 180, show_browser=True, show_mobile=False, label="HTTPS :443"),
        arrow(235, 180, 320, 180, "TLS", COLORS["arrow_blue"], step=1),
        load_balancer_icon(390, 180, "Nginx / Caddy"),
        arrow(455, 180, 540, 180, "proxy_pass", COLORS["arrow_green"], step=2),
        server_icon(610, 180, "App Process", "Port 8000"),
        arrow(675, 180, 750, 180, "SQL", COLORS["arrow_purple"], step=3),
        db_icon(810, 180, "Postgres", "Private"),
        tools_box(460, 290, ["Certbot / Let's Encrypt auto-renews TLS certs every 60 days"], title="Auto TLS"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 7: Inside a Web Host (TLS Termination & Reverse Proxy)"), w, h


def d08_see_it_in_code():
    """Step 14: Zone file records wired to hosting endpoints."""
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        tools_box(210, 182, ["A     @       203.0.113.10", "CNAME www     myshop.com", "MX    @       mail.zoho.com", "TXT   @       v=spf1 include..."], title="DNS Zone File"),
        arrow(355, 145, 550, 125, "A record", COLORS["arrow_blue"]),
        arrow(355, 182, 550, 182, "CNAME", COLORS["arrow_green"]),
        arrow(355, 222, 550, 245, "MX / TXT", COLORS["arrow_purple"]),
        server_icon(640, 120, "VPS / LB IP"),
        cdn_icon(640, 182, "CDN / PaaS"),
        tools_box(760, 250, ["Email Delivery", "SPF · DKIM · DMARC"], title="Mail Auth"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 8: Wiring DNS Zone File Records to Hosting Targets"), w, h


def d09_error_handling():
    """Step 15: Troubleshooting Domain, DNS & Hosting failures."""
    w, h = 920, 380
    parts = [
        tier_box(24, 52, 872, 304, ""),
        user_box(130, 150, show_browser=False, show_mobile=True, label="Client Request"),
        arrow(225, 150, 315, 150, "1", COLORS["arrow_blue"]),
        dns_icon(380, 150, "DNS Lookup"),
        arrow(380, 202, 380, 276, "NXDOMAIN / TTL", COLORS["arrow_red"], error_x=True, label_dx=68, label_dy=0),
        tools_box(380, 318, ["Check NS, dig, A/CNAME"], title="Fix 1"),
        arrow(445, 150, 540, 150, "2", COLORS["arrow_green"]),
        load_balancer_icon(610, 150, "TLS & Proxy"),
        arrow(610, 202, 610, 276, "502 / Cert Exp", COLORS["arrow_red"], error_x=True, label_dx=68, label_dy=0),
        tools_box(610, 318, ["Check port, firewall, SSL"], title="Fix 2"),
        arrow(675, 150, 760, 150, "200 OK", COLORS["arrow_green"]),
        server_icon(820, 150, "App Live"),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 9: Diagnosing DNS, TLS & Hosting Errors Fast"), w, h


def d10_going_deeper():
    """Step 16: Zero-downtime migration (TTL lowering + Blue/Green DNS switch)."""
    w, h = 920, 360
    parts = [
        tier_box(24, 52, 872, 286, ""),
        service_box(155, 165, "1. Lower TTL\n86400s -> 60s", w=180, h=64),
        arrow(250, 165, 345, 165, "wait 24h", COLORS["arrow_blue"], step=1),
        service_box(450, 165, "2. Stand Up New Host\nVerify via /etc/hosts", w=200, h=64),
        arrow(555, 165, 650, 165, "cutover", COLORS["arrow_green"], step=2),
        service_box(760, 165, "3. Update A/CNAME\nRaise TTL back", w=190, h=64),
        elbow_arrow([(760, 202), (760, 276), (155, 276), (155, 202)], "", COLORS["arrow_purple"], dashed=True),
        f'<text x="458" y="266" text-anchor="middle" font-family=\'-apple-system, "Segoe UI", Helvetica, Arial, sans-serif\' font-size="13" font-weight="700" fill="{COLORS["arrow_purple"]}">keep old host warm for 48h (instant rollback)</text>',
    ]
    return wrap_svg("\n".join(parts), w, h, title="Diagram 10: Zero-Downtime Hosting Migration With TTL Strategy"), w, h


SPECS = {
    "dh_01.png": d01_zero_to_scale,
    "dh_02.png": d02_concept_in_detail,
    "dh_03.png": d03_real_world_example,
    "dh_04.png": d04_problem_it_solves,
    "dh_05.png": d05_real_life_analogy,
    "dh_06.png": d06_parts_cooperate,
    "dh_07.png": d07_inside_tools,
    "dh_08.png": d08_see_it_in_code,
    "dh_09.png": d09_error_handling,
    "dh_10.png": d10_going_deeper,
}


async def render_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        for fname, fn in SPECS.items():
            svg, w, h = fn()
            page = await browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            await page.set_content(f"<html><body style='margin:0;background:#fff;'>{svg}</body></html>")
            await page.locator("svg").screenshot(path=str(OUT_DIR / fname))
            trim(OUT_DIR / fname)
            await page.close()
            print(f"Rendered {fname} ({w}x{h})", flush=True)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(render_all())
    subprocess.run("git add engine/scripts/cache/alex_xu_diagrams/dh_*.png", shell=True, check=True)
    subprocess.run('git commit -m "Render 10 Alex Xu diagrams for 0.5 Domain, DNS & Web Hosting"', shell=True)
    subprocess.run("git push origin main", shell=True)
    print("[Done] Rendered & pushed dh_01..dh_10 PNGs")
