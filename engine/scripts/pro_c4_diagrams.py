"""Pro C4-Plus diagram builder — the default vector diagram library for Multi-Agent-Notebook (Rule 113).

Combines the clarity of C4 architecture notation (Modeling Software Architecture, Packt Ch. 3-4)
with crisp rounded cards, real vector SVG icons from engine/diagram_style/icons/, semantic
role pills, color-blind-safe line styles (solid/dashed/dotted), numbered step badges,
outcome banners, and compact legends.

Renders pure lossless SVG and 4x Retina PNG via Playwright.

Usage:
    from pro_c4_diagrams import ProC4, render_svg_to_png
"""
import asyncio
import re
from pathlib import Path

ICON_DIR = Path(__file__).resolve().parents[1] / "diagram_style" / "icons"
FONT = "Segoe UI, Arial, Helvetica, sans-serif"

# Semantic color palette (consistent across every note)
PALETTE = {
    "actor":   ("#475569", "#F1F5F9"),  # External user / client / browser
    "edge":    ("#0F766E", "#CCFBF1"),  # API Gateway, Load Balancer, CDN
    "service": ("#3730A3", "#EEF2FF"),  # Backend service, worker, API
    "data":    ("#B45309", "#FEF3C7"),  # Database, WAL, persistent storage
    "cache":   ("#0D9488", "#CCFBF1"),  # Redis, Memcached, memory layer
    "queue":   ("#7C3AED", "#F3E8FF"),  # Kafka, SQS, event stream
    "sec":     ("#15803D", "#DCFCE7"),  # Auth, TLS, lock, allow/OK
    "err":     ("#DC2626", "#FEE2E2"),  # Failure, reject, 429/5xx, WAF
    "info":    ("#0284C7", "#E0F2FE"),  # Network, cloud, lookup
    "warn":    ("#D97706", "#FEF3C7"),  # Decision, retry, latency
}

LINE_STYLES = {
    "write": ("#3730A3", "", "arr-indigo"),      # Solid indigo
    "read":  ("#0F766E", "6 3", "arr-teal"),     # Dashed teal
    "repl":  ("#B45309", "2 3", "arr-amber"),    # Dotted amber
    "ok":    ("#15803D", "", "arr-green"),       # Solid green
    "err":   ("#DC2626", "5 3", "arr-red"),      # Dashed red
    "flow":  ("#475569", "", "arr-slate"),       # Solid slate
}


def load_icon(name: str, size: float = 24.0) -> str:
    """Load a real vector SVG icon from engine/diagram_style/icons/<name>.svg centered at (0,0)."""
    p = ICON_DIR / f"{name}.svg"
    if not p.exists():
        return f'<circle cx="0" cy="0" r="{size*0.35:.1f}" fill="#94A3B8"/>'
    raw = p.read_text(encoding="utf-8", errors="replace")
    vb = re.search(r'viewBox="([^"]+)"', raw)
    inner = re.sub(r'^[\s\S]*?<svg[^>]*>', '', raw)
    inner = re.sub(r'</svg>\s*$', '', inner)
    if vb:
        vx, vy, vw, vh = [float(x) for x in vb.group(1).split()]
        scale = min(size / max(vw, 1.0), size / max(vh, 1.0))
        cx, cy = vx + vw / 2.0, vy + vh / 2.0
        return f'<g transform="scale({scale:.4f}) translate({-cx:.2f},{-cy:.2f})">{inner}</g>'
    return inner


def defs_block() -> str:
    markers = [
        ("arr-slate", "#475569"), ("arr-indigo", "#3730A3"), ("arr-teal", "#0F766E"),
        ("arr-amber", "#B45309"), ("arr-red", "#DC2626"), ("arr-green", "#15803D"),
    ]
    out = ['<defs>']
    for mid, col in markers:
        out.append(
            f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" '
            f'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
            f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{col}"/></marker>'
        )
    out.append('</defs>')
    return "".join(out)


class ProC4:
    """Composable SVG builder for Pro C4-Plus diagrams."""

    def __init__(self, width: int = 760, height: int = 380, bg: str = "#FFFFFF"):
        self.w = width
        self.h = height
        self.bg = bg
        self.layers: list[str] = []

    def boundary(self, x: float, y: float, w: float, h: float, label: str) -> "ProC4":
        self.layers.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
            f'fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.3" stroke-dasharray="6 4"/>'
            f'<text x="{x+14}" y="{y+18}" font-size="9.5" font-weight="700" fill="#475569">{label}</text>'
        )
        return self

    def card(self, x: float, y: float, w: float, h: float, title: str, pill: str,
             desc: str, role: str = "service", icon: str = "app") -> "ProC4":
        accent, soft = PALETTE.get(role, PALETTE["service"])
        pill_w = min(w - 56, max(56, int(len(pill) * 5.2) + 12))
        self.layers.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#FFFFFF" stroke="{accent}" stroke-width="1.6"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="6" rx="3" fill="{accent}"/>'
            f'<rect x="{x+10}" y="{y+14}" width="32" height="32" rx="7" fill="{soft}" stroke="{accent}" stroke-width="1"/>'
            f'<g transform="translate({x+26},{y+30})">{load_icon(icon, 21)}</g>'
            f'<text x="{x+49}" y="{y+26}" font-size="11.8" font-weight="700" fill="#0F172A">{title}</text>'
            f'<rect x="{x+49}" y="{y+31}" width="{pill_w}" height="14" rx="4" fill="{soft}"/>'
            f'<text x="{x+54}" y="{y+41}" font-size="8.1" font-weight="700" fill="{accent}">{pill}</text>'
            f'<text x="{x+11}" y="{y+h-12}" font-size="9.2" fill="#475569">{desc}</text>'
        )
        return self

    def arrow(self, x1: float, y1: float, x2: float, y2: float, label: str = "",
              kind: str = "write", step: int | None = None, ldx: float = 0, ldy: float = -8) -> "ProC4":
        color, dash, marker = LINE_STYLES.get(kind, LINE_STYLES["flow"])
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        self.layers.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
            f'stroke-width="2"{dash_attr} marker-end="url(#{marker})"/>'
        )
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        if label:
            self.layers.append(
                f'<text x="{mx+ldx}" y="{my+ldy}" text-anchor="middle" font-size="8.4" '
                f'font-weight="700" fill="{color}" paint-order="stroke" stroke="#FFFFFF" stroke-width="3">{label}</text>'
            )
        if step is not None:
            self.layers.append(
                f'<circle cx="{mx+ldx}" cy="{my+14}" r="9.5" fill="{color}"/>'
                f'<text x="{mx+ldx}" y="{my+17.5}" text-anchor="middle" font-size="9.5" '
                f'font-weight="700" fill="#FFFFFF">{step}</text>'
            )
        return self

    def legend(self, x: float, y: float, w: float, items: list[tuple[str, str, str]]) -> "ProC4":
        """items: list of (color, 'box'|'line'|'dash'|'dot', label)."""
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="30" rx="6" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>',
            f'<text x="{x+10}" y="{y+19}" font-size="9" font-weight="700" fill="#334155">LEGEND:</text>',
        ]
        cur = x + 64
        step = (w - 72) / max(1, len(items))
        for color, kind, label in items:
            if kind == "box":
                out.append(f'<rect x="{cur}" y="{y+9}" width="12" height="12" rx="2" fill="{color}"/>')
            elif kind == "line":
                out.append(f'<line x1="{cur}" y1="{y+15}" x2="{cur+16}" y2="{y+15}" stroke="{color}" stroke-width="2.2"/>')
            elif kind == "dash":
                out.append(f'<line x1="{cur}" y1="{y+15}" x2="{cur+16}" y2="{y+15}" stroke="{color}" stroke-width="2.2" stroke-dasharray="4 3"/>')
            elif kind == "dot":
                out.append(f'<line x1="{cur}" y1="{y+15}" x2="{cur+16}" y2="{y+15}" stroke="{color}" stroke-width="2.2" stroke-dasharray="2 3"/>')
            out.append(f'<text x="{cur+20}" y="{y+18.5}" font-size="9" fill="#334155">{label}</text>')
            cur += step
        self.layers.append("".join(out))
        return self

    def outcome_bar(self, x: float, y: float, w: float, text: str) -> "ProC4":
        self.layers.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="6" fill="#0F172A"/>'
            f'<text x="{x+w/2}" y="{y+18}" text-anchor="middle" font-size="9.5" '
            f'font-weight="700" fill="#FDE68A">{text}</text>'
        )
        return self

    def to_svg(self) -> str:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" font-family="{FONT}">'
            f'{defs_block()}<rect width="{self.w}" height="{self.h}" fill="{self.bg}" rx="8"/>'
            + "".join(self.layers)
            + '</svg>'
        )

    def save_svg(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.to_svg(), encoding="utf-8")
        return p


async def _render_async(svg_path: Path, png_path: Path, scale: int = 4) -> None:
    from playwright.async_api import async_playwright
    svg_txt = svg_path.read_text(encoding="utf-8")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(device_scale_factor=scale)
        await page.set_content(
            f'<html><body style="margin:0;padding:0;background:#fff;">{svg_txt}</body></html>',
            wait_until="load",
        )
        el = await page.query_selector("svg")
        await el.screenshot(path=str(png_path), type="png")
        await browser.close()


def auto_crop_png(png_path: str | Path, pad: int = 10) -> Path:
    """Rule 116: tightly crop empty white background around rendered diagram content."""
    from PIL import Image, ImageChops
    p = Path(png_path)
    img = Image.open(p).convert("RGB")
    bg = Image.new("RGB", img.size, (255, 255, 255))
    diff = ImageChops.difference(img, bg)
    bbox = diff.getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - pad)
        t = max(0, t - pad)
        r = min(img.width, r + pad)
        b = min(img.height, b + pad)
        img.crop((l, t, r, b)).save(p)
    return p


def render_svg_to_png(svg_path: str | Path, png_path: str | Path, scale: int = 4, crop: bool = True) -> Path:
    """Render a vector SVG to a lossless high-DPI PNG via Playwright, auto-cropped per Rule 116."""
    sp, pp = Path(svg_path), Path(png_path)
    pp.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(_render_async(sp, pp, scale))
    if crop:
        auto_crop_png(pp)
    return pp
