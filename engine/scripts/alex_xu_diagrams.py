"""Alex Xu (ByteByteGo) System Design Diagram Engine — Full Book Edition.

Deterministic SVG + Playwright rendering engine that clones the exact visual
style of Alex Xu's *System Design Interview* (Chapters 1-16):
- Clean #FFFFFF canvas with dashed rounded tier containers (tier_box)
- Teal-bordered User box (Web browser laptop, Mobile app phone, optional TV)
- Dark-gray DNS globe icon (dns_icon)
- Green server rack (server_icon) & 3-rack API cluster (server_cluster_icon)
- Royal-blue Load balancer rounded square (load_balancer_icon)
- 3D cylinder icons: db_icon, db_cluster_icon, nosql_icon, cache_icon,
  cache_cluster_icon, graph_db_icon
- Cloud / Object Storage Bucket (bucket_icon: S3 / Original / File storage)
- Sky-blue CDN cloud with lightning bolt (cdn_icon) & dark APNs cloud
- Teal-bordered Message Queue with 3 envelopes (mq_icon)
- Service boxes (service_box), Hexagon nodes (hex_node), Middleware barrier
  (barrier_box), Tools box (tools_box), Lock & File icons
- Consistent Hashing Ring (hash_ring)
- Sequence Diagram primitives (sequence_diagram) & Flowchart diamond/terminal
- Straight & orthogonal elbow arrows with red-X rejection, labels & step badges
"""

from __future__ import annotations

import asyncio
import math
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

from PIL import Image
from playwright.async_api import async_playwright
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

FONT = '-apple-system, Helvetica, Arial, "Segoe UI", sans-serif'

COLORS = {
    "bg": "#FFFFFF",
    "ink": "#111111",
    "muted": "#222222",
    "tier_stroke": "#55B7D9",
    "tier_fill": "none",
    "user_stroke": "#3FB0CE",
    "user_fill": "none",
    "server_fill": "#7BB33A",
    "server_stroke": "#7BB33A",
    "lb_fill": "#2E6DA4",
    "lb_stroke": "#2E6DA4",
    "db_fill": "#2E6DA4",
    "db_top": "#2E6DA4",
    "db_stroke": "#2E6DA4",
    "nosql_fill": "#2E6DA4",
    "nosql_top": "#2E6DA4",
    "nosql_stroke": "#2E6DA4",
    "cache_fill": "#2E6DA4",
    "cache_top": "#2E6DA4",
    "cache_stroke": "#1F4E79",
    "cdn_fill": "#7FD3F7",
    "cdn_stroke": "#7FD3F7",
    "mq_stroke": "#2E6DA4",
    "mq_fill": "none",
    "tools_stroke": "#7C3AED",
    "tools_fill": "#FAF5FF",
    "bucket_stroke": "#16A34A",
    "service_stroke": "#3FB0CE",
    "arrow_blue": "#2F6690",
    "arrow_green": "#1E7B1E",
    "arrow_purple": "#7C3AED",
    "arrow_slate": "#2F6690",
    "arrow_red": "#DC2626",
}


def wrap_svg(body_svg: str, w: int = 1024, h: int = 620, title: str = "") -> str:
    """Wrap SVG elements on a crisp #FFFFFF canvas with optional title."""
    title_el = (
        f'<text x="{w // 2}" y="38" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="22" font-weight="700" fill="{COLORS["ink"]}">{title}</text>'
        if title
        else ""
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}">\n'
        f'  <rect width="{w}" height="{h}" fill="{COLORS["bg"]}"/>\n'
        f'  {title_el}\n'
        f'  {body_svg}\n'
        f'</svg>'
    )


def tier_box(
    x: float,
    y: float,
    w: float,
    h: float,
    label: str = "",
    stroke: str = COLORS["tier_stroke"],
    fill: str = COLORS["tier_fill"],
    dashed: bool = True,
    label_pos: str = "bottom",
) -> str:
    """Thin dashed rounded tier (Web tier, Data tier). label_pos: bottom, top or right (outside, as in Fig 1-11)."""
    dash = 'stroke-dasharray="7 5"' if dashed else ""
    lx, ly, anchor = x + w / 2, (y + 22 if label_pos == "top" else y + h - 10), "middle"
    if label_pos == "right":
        lx, ly, anchor = x + w + 14, y + h / 2 + 5, "start"
    lbl = _text(lx, ly, label, 14.5, anchor=anchor) if label else ""
    return (f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.6" {dash}/>{lbl}</g>')


def _text(x: float, y: float, s: str, size: float = 14, color: str = "#111111", anchor: str = "middle", weight: int = 400) -> str:
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family=\'{FONT}\' font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{s}</text>')


def user_box(
    cx: float,
    cy: float,
    show_browser: bool = True,
    show_mobile: bool = True,
    show_tv: bool = False,
    label: str = "User",
) -> str:
    """Thin cyan User box, name at top left, laptop and phone drawn as black outlines."""
    slots = [k for k, on in (("tv", show_tv), ("browser", show_browser), ("mobile", show_mobile)) if on]
    w = max({3: 210, 2: 164}.get(len(slots), 112), len(label) * 8.4 + 32)
    h = 122
    x, y = cx - w / 2, cy - h / 2
    ink = COLORS["ink"]
    parts = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{COLORS["user_fill"]}" '
             f'stroke="{COLORS["user_stroke"]}" stroke-width="1.8"/>', _text(x + 14, y + 22, label, 15, anchor="start")]
    xs = [cx - 64, cx, cx + 64] if len(slots) == 3 else ([cx - 36, cx + 38] if len(slots) == 2 else [cx])
    art = {
        "browser": f'<rect x="-20" y="-15" width="40" height="26" rx="2" fill="none" stroke="{ink}" stroke-width="2.4"/>'
                   f'<path d="M-27,15 H27" stroke="{ink}" stroke-width="3.4" stroke-linecap="round"/>',
        "mobile": f'<rect x="-13" y="-21" width="26" height="41" rx="4" fill="none" stroke="{ink}" stroke-width="2.2"/>'
                  f'<path d="M-5,-16 H5 M-2,15 H2" stroke="{ink}" stroke-width="2" stroke-linecap="round"/>',
        "tv": f'<rect x="-22" y="-16" width="44" height="28" rx="3" fill="none" stroke="{ink}" stroke-width="2.4"/>'
              f'<path d="M-10,17 H10" stroke="{ink}" stroke-width="2.6"/>',
    }
    names = {"browser": "Web browser", "mobile": "Mobile app", "tv": "Smart TV"}
    for kind, sx in zip(slots, xs):
        parts.append(f'<g transform="translate({sx},{cy + 4})">{art[kind]}{_text(0, 40, names[kind], 12)}</g>')
    return "".join(parts)


def dns_icon(cx: float, cy: float, label: str = "DNS", sublabel: str = "") -> str:
    """Open line globe with a large DNS word across it."""
    c = "#555555"
    sub = _text(0, 48, sublabel, 13) if sublabel else ""
    return f'''<g transform="translate({cx},{cy})">
      <circle r="29" fill="#FFFFFF" stroke="{c}" stroke-width="3.4"/>
      <ellipse rx="13" ry="29" fill="none" stroke="{c}" stroke-width="2.4"/>
      <path d="M0,-29 V29 M-24,-16 H24 M-24,16 H24" stroke="{c}" stroke-width="2.4" fill="none"/>
      <rect x="-30" y="-10" width="60" height="20" fill="#FFFFFF"/>
      {_text(0, 7, label, 19, c, weight=700)}
      {sub}
    </g>'''


def _rack(x: float, y: float, w: float, h: float) -> str:
    bar = lambda dy: f'<rect x="{x + w * 0.2}" y="{y + dy}" width="{w * 0.6}" height="{max(2, h * 0.045)}" fill="#FFFFFF"/>'
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{COLORS["server_fill"]}"/>'
            + bar(h * 0.11) + bar(h * 0.74) + bar(h * 0.85))


def server_icon(cx: float, cy: float, label: str = "Web server", sublabel: str = "") -> str:
    """Flat green server tower with white slots."""
    sub = _text(cx, cy + 66, sublabel, 12) if sublabel else ""
    return f'<g>{_rack(cx - 20, cy - 34, 40, 68)}{_text(cx, cy + 50, label, 14)}{sub}</g>'


def server_cluster_icon(cx: float, cy: float, label: str = "API servers") -> str:
    """Three server towers in a small dashed box."""
    box = (f'<rect x="{cx - 46}" y="{cy - 36}" width="92" height="68" rx="10" fill="none" '
           f'stroke="{COLORS["tier_stroke"]}" stroke-width="1.6" stroke-dasharray="6 4"/>')
    racks = "".join(_rack(cx - 37 + i * 26, cy - 27, 22, 50) for i in range(3))
    return f'<g>{box}{racks}{_text(cx, cy + 50, label, 14)}</g>'


def load_balancer_icon(cx: float, cy: float, label: str = "Load balancer") -> str:
    """Blue tapered block with one arrow splitting into three."""
    return f'''<g transform="translate({cx},{cy})">
      <path d="M-20,-26 H20 L27,26 H-27 Z" fill="{COLORS["lb_fill"]}"/>
      <circle cy="-17" r="4" fill="#FFFFFF"/>
      <path d="M0,-15 V16 M0,0 C0,8 -13,5 -13,15 M0,0 C0,8 13,5 13,15" fill="none" stroke="#FFFFFF" stroke-width="2.6"/>
      <path d="M-4,11 L0,18 L4,11 M-17,11 L-13,18 L-9,11 M9,11 L13,18 L17,11" fill="none" stroke="#FFFFFF" stroke-width="2"/>
      {_text(0, 45, label, 14)}
    </g>'''


def _cylinder_svg(
    cx: float,
    cy: float,
    fill: str,
    top: str,
    stroke: str,
    text: str,
    label: str,
    sublabel: str = "",
) -> str:
    """Solid book cylinder with a white rim line and a large white word on the body."""
    word = _text(0, 14, text, 20 if len(text) <= 3 else 12, "#FFFFFF") if text else ""
    sub = _text(0, 66, sublabel, 12) if sublabel else ""
    return f'''<g transform="translate({cx},{cy})">
      <path d="M-25,-24 V24 C-25,34 25,34 25,24 V-24 Z" fill="{fill}"/>
      <ellipse cy="-24" rx="25" ry="9" fill="{top}"/>
      <path d="M-25,-23 C-25,-11 25,-11 25,-23" fill="none" stroke="#FFFFFF" stroke-width="2.4"/>
      {word}
      {_text(0, 50, label, 14)}
      {sub}
    </g>'''


def db_icon(cx: float, cy: float, label: str = "Database", sublabel: str = "") -> str:
    """Royal-blue 3D cylinder database icon."""
    return _cylinder_svg(
        cx, cy, COLORS["db_fill"], COLORS["db_top"], COLORS["db_stroke"], "DB", label, sublabel
    )


def nosql_icon(cx: float, cy: float, label: str = "NoSQL", sublabel: str = "") -> str:
    """Indigo 3D cylinder with { } badge for NoSQL stores."""
    return _cylinder_svg(
        cx, cy, COLORS["nosql_fill"], COLORS["nosql_top"], COLORS["nosql_stroke"], "{ }", label, sublabel
    )


def cache_icon(cx: float, cy: float, label: str = "Cache", sublabel: str = "") -> str:
    """Blue rounded square with the word CACHE at the top."""
    sub = _text(0, 66, sublabel, 12) if sublabel else ""
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-28" y="-28" width="56" height="58" rx="6" fill="{COLORS["cache_stroke"]}"/>
      <rect x="-28" y="-28" width="56" height="54" rx="6" fill="{COLORS["cache_fill"]}"/>
      {_text(0, -10, "CACHE", 13, "#FFFFFF", weight=700)}
      {_text(0, 48, label, 14)}
      {sub}
    </g>'''


def cache_cluster_icon(cx: float, cy: float, label: str = "Metadata Cache") -> str:
    """Three overlapping CACHE squares inside a thin box."""
    tiles = "".join(
        f'<g transform="translate({cx - 34 + i * 17},{cy - 30 + i * 9})"><rect width="38" height="36" rx="5" '
        f'fill="{COLORS["cache_fill"]}" stroke="#FFFFFF" stroke-width="1.5"/>'
        + (_text(19, 14, "CACHE", 9, "#FFFFFF", weight=700) if i == 2 else "") + "</g>"
        for i in range(3))
    box = (f'<rect x="{cx - 52}" y="{cy - 40}" width="104" height="72" rx="12" fill="none" '
           f'stroke="{COLORS["service_stroke"]}" stroke-width="1.6"/>')
    return f'<g>{box}{tiles}{_text(cx, cy + 50, label, 14)}</g>'


def db_cluster_icon(cx: float, cy: float, label: str = "Metadata DB") -> str:
    """Stacked 3-cylinder DB cluster inside rounded container (Fig 11-4, 14-5, 15-7)."""
    cyls = []
    for ox, oy in ((-18, -10), (0, -4), (18, 2)):
        cyls.append(
            f'<g transform="translate({ox},{oy})">'
            f'<path d="M-14,-11 V13 C-14,18 14,18 14,13 V-11 Z" fill="{COLORS["db_fill"]}" stroke="#FFFFFF" stroke-width="1.6"/>'
            f'<ellipse cx="0" cy="-11" rx="14" ry="5" fill="{COLORS["db_top"]}" stroke="#FFFFFF" stroke-width="1.6"/>'
            f'</g>'
        )
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-52" y="-42" width="104" height="78" rx="14" fill="#FFFFFF" stroke="{COLORS["user_stroke"]}" stroke-width="2"/>
      {"".join(cyls)}
      <text x="0" y="54" text-anchor="middle" font-family='{FONT}' font-size="13.5" font-weight="400" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


def graph_db_icon(cx: float, cy: float, label: str = "Graph DB") -> str:
    """White cylinder with a 3-node graph emblem inside (Fig 11-4)."""
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-48" y="-42" width="96" height="96" rx="14" fill="#FFFFFF" stroke="{COLORS["user_stroke"]}" stroke-width="2"/>
      <path d="M-22,-18 V14 C-22,22 22,22 22,14 V-18 Z" fill="#F8FAFC" stroke="#475569" stroke-width="2"/>
      <ellipse cx="0" cy="-18" rx="22" ry="7.5" fill="#E2E8F0" stroke="#475569" stroke-width="2"/>
      <line x1="-8" y1="-2" x2="8" y2="-6" stroke="#475569" stroke-width="1.6"/>
      <line x1="-8" y1="-2" x2="5" y2="10" stroke="#475569" stroke-width="1.6"/>
      <circle cx="-8" cy="-2" r="3.5" fill="#64748B"/>
      <circle cx="8" cy="-6" r="3.5" fill="#64748B"/>
      <circle cx="5" cy="10" r="3.5" fill="#64748B"/>
      <text x="0" y="42" text-anchor="middle" font-family='{FONT}' font-size="13" font-weight="400" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


def bucket_icon(cx: float, cy: float, label: str = "Cloud storage") -> str:
    """Green S3 / Object / Blob storage bucket with geometric shapes (Fig 14-5, 15-7, 15-11)."""
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-52" y="-42" width="104" height="96" rx="14" fill="#FFFFFF" stroke="{COLORS["user_stroke"]}" stroke-width="2"/>
      <path d="M-20,-18 H20 L15,16 H-15 Z" fill="#FFFFFF" stroke="{COLORS["bucket_stroke"]}" stroke-width="2.4"/>
      <path d="M-16,-18 C-16,-30 16,-30 16,-18" fill="none" stroke="{COLORS["bucket_stroke"]}" stroke-width="2.2"/>
      <polygon points="-4,-11 -11,0 3,0" fill="#FFFFFF" stroke="{COLORS["bucket_stroke"]}" stroke-width="1.8"/>
      <rect x="-8" y="3" width="8" height="8" fill="#FFFFFF" stroke="{COLORS["bucket_stroke"]}" stroke-width="1.8"/>
      <circle cx="7" cy="4" r="4.5" fill="#FFFFFF" stroke="{COLORS["bucket_stroke"]}" stroke-width="1.8"/>
      <text x="0" y="42" text-anchor="middle" font-family='{FONT}' font-size="13" font-weight="400" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


def cdn_icon(cx: float, cy: float, label: str = "CDN") -> str:
    """Pale cyan cloud with a white lightning bolt."""
    return f'''<g transform="translate({cx},{cy})">
      <path d="M-30,20 C-48,20 -48,-6 -29,-7 C-30,-26 -4,-34 6,-18 C20,-30 40,-18 34,-4 C50,-2 48,20 30,20 Z" fill="{COLORS["cdn_fill"]}"/>
      <path d="M7,-17 L-9,4 H1 L-6,18 L13,-3 H3 L11,-17 Z" fill="#FFFFFF"/>
      {_text(0, 40, label, 14)}
    </g>'''


def mq_icon(cx: float, cy: float, label: str = "Message Queue") -> str:
    """Teal-bordered Message Queue box containing 3 envelope icons."""
    envs = []
    for ox in (-34, 0, 34):
        envs.append(
            f'<g transform="translate({ox},-2)">'
            f'<rect x="-13" y="-9" width="26" height="18" rx="2.5" fill="#FFFFFF" stroke="{COLORS["mq_stroke"]}" stroke-width="2"/>'
            f'<path d="M-12,-8 L0,2 L12,-8" fill="none" stroke="{COLORS["mq_stroke"]}" stroke-width="2"/>'
            f'</g>'
        )
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-58" y="-22" width="116" height="44" rx="10" fill="{COLORS["mq_fill"]}" stroke="{COLORS["mq_stroke"]}" stroke-width="2.4"/>
      {"".join(envs)}
      <text x="0" y="40" text-anchor="middle" font-family='{FONT}' font-size="14" font-weight="400" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


def service_box(
    cx: float,
    cy: float,
    label: str,
    w: float = 136,
    h: float = 52,
    fill: str = "#FFFFFF",
    stroke: str = COLORS["service_stroke"],
    text_color: str = COLORS["ink"],
) -> str:
    """Clean rounded service node (Post Service, Fanout Service, Preprocessor, etc.)."""
    lines = label.split("\n")
    if len(lines) == 1:
        txt = (
            f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-family=\'{FONT}\' '
            f'font-size="13.5" font-weight="400" fill="{text_color}">{lines[0]}</text>'
        )
    else:
        txt = "".join(
            f'<text x="{cx}" y="{cy - 4 + idx * 17}" text-anchor="middle" font-family=\'{FONT}\' '
            f'font-size="13" font-weight="400" fill="{text_color}">{line}</text>'
            for idx, line in enumerate(lines)
        )
    return (
        f'<g>\n'
        f'  <rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="10" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>\n'
        f'  {txt}\n'
        f'</g>'
    )


def barrier_box(cx: float, cy: float, h: float = 170, label: str = "Rate limiter") -> str:
    """Tall vertical middleware barrier bar (Fig 4-2, 4-3)."""
    return (
        f'<g>\n'
        f'  <rect x="{cx - 9}" y="{cy - h / 2}" width="18" height="{h}" rx="4" '
        f'fill="#F8FAFC" stroke="{COLORS["ink"]}" stroke-width="2"/>\n'
        f'  <text x="{cx}" y="{cy + h / 2 + 22}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="14" font-weight="400" fill="{COLORS["ink"]}">{label}</text>\n'
        f'</g>'
    )


def hex_node(cx: float, cy: float, label: str, r: float = 42) -> str:
    """Teal-outlined hexagon service node (Fig 4-15)."""
    pts = " ".join(
        f"{cx + r * math.cos(math.radians(60 * k)):.1f},{cy + r * math.sin(math.radians(60 * k)):.1f}"
        for k in range(6)
    )
    lines = label.split("\n")
    txt = "".join(
        f'<text x="{cx}" y="{cy + (idx - (len(lines) - 1) / 2) * 16 + 5}" '
        f'text-anchor="middle" font-family=\'{FONT}\' font-size="13" font-weight="400" '
        f'fill="{COLORS["ink"]}">{ln}</text>'
        for idx, ln in enumerate(lines)
    )
    return f'<g><polygon points="{pts}" fill="#FFFFFF" stroke="{COLORS["user_stroke"]}" stroke-width="2.2"/>{txt}</g>'


def flowchart_diamond(cx: float, cy: float, label: str, rx: float = 58, ry: float = 34) -> str:
    """Teal-outlined decision diamond (Fig 8-5)."""
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    return (
        f'<g><polygon points="{pts}" fill="#FFFFFF" stroke="{COLORS["user_stroke"]}" stroke-width="2.2"/>'
        f'<text x="{cx}" y="{cy + 4.5}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="13" font-weight="400" fill="{COLORS["ink"]}">{label}</text></g>'
    )


def flowchart_terminal(cx: float, cy: float, label: str, r: float = 28) -> str:
    """Green-outlined start/end terminal circle (Fig 8-5)."""
    return (
        f'<g><circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="{COLORS["server_stroke"]}" stroke-width="2.4"/>'
        f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="14" font-weight="400" fill="{COLORS["ink"]}">{label}</text></g>'
    )


def tools_box(
    cx: float,
    cy: float,
    items: str | Sequence[str] = ("Logging", "Metrics", "Monitoring", "Automation"),
    title: str = "Tools",
) -> str:
    """Purple-bordered Tools box listing observability and automation items."""
    items_list = [ln.strip() for ln in items.splitlines() if ln.strip()] if isinstance(items, str) else list(items)
    max_len = max([len(title)] + [len(it) for it in items_list])
    w = max(156, max_len * 8.2 + 28)
    h = 36 + len(items_list) * 24
    x, y = cx - w / 2, cy - h / 2
    rows = [
        f'<text x="{cx}" y="{y + 48 + idx * 24}" text-anchor="middle" '
        f'font-family=\'{FONT}\' font-size="13.5" font-weight="600" '
        f'fill="{COLORS["ink"]}">{item}</text>'
        for idx, item in enumerate(items_list)
    ]
    return (
        f'<g>\n'
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" '
        f'fill="{COLORS["tools_fill"]}" stroke="{COLORS["tools_stroke"]}" stroke-width="2.4"/>\n'
        f'  <text x="{cx}" y="{y + 24}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="15" font-weight="700" fill="{COLORS["tools_stroke"]}">{title}</text>\n'
        f'  {"".join(rows)}\n'
        f'</g>'
    )


def hash_ring(
    cx: float,
    cy: float,
    radius: float = 150,
    servers: Sequence[Tuple[float, str, str]] = (
        (35, "s0", "#A78BFA"),
        (135, "s1", "#2DD4BF"),
        (225, "s2", "#F472B6"),
        (315, "s3", "#FBBF24"),
    ),
    keys: Sequence[Tuple[float, str]] = (
        (0, "k0"),
        (95, "k1"),
        (185, "k2"),
        (270, "k3"),
    ),
) -> str:
    """Consistent Hashing Ring matching Chapter 5 (Figures 5-6 through 5-12)."""
    parts = [
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{COLORS["muted"]}" stroke-width="3.5"/>'
    ]
    for deg, sname, col in servers:
        rad = math.radians(deg - 90)
        sx, sy = cx + radius * math.cos(rad), cy + radius * math.sin(rad)
        parts.append(
            f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="16" fill="{col}" stroke="#FFFFFF" stroke-width="2.5"/>'
            f'<text x="{sx:.1f}" y="{sy + 5:.1f}" text-anchor="middle" font-family=\'{FONT}\' '
            f'font-size="13" font-weight="800" fill="{COLORS["ink"]}">{sname}</text>'
        )
    for deg, kname in keys:
        rad = math.radians(deg - 90)
        kx, ky = cx + radius * math.cos(rad), cy + radius * math.sin(rad)
        parts.append(
            f'<circle cx="{kx:.1f}" cy="{ky:.1f}" r="14" fill="#FFFFFF" stroke="{COLORS["ink"]}" stroke-width="2.6"/>'
            f'<text x="{kx:.1f}" y="{ky + 4.5:.1f}" text-anchor="middle" font-family=\'{FONT}\' '
            f'font-size="12.5" font-weight="800" fill="{COLORS["ink"]}">{kname}</text>'
        )
    return "\n".join(parts)


def sequence_diagram(
    actors: Sequence[str],
    messages: Sequence[Tuple[int, int, str, str]],
    w: int = 920,
    h: int = 520,
    title: str = "",
) -> Tuple[str, int, int]:
    """Sequence diagram matching Chapter 12 (Client <-> Server lifelines)."""
    n = len(actors)
    xs = [180 + i * ((w - 360) / max(n - 1, 1)) for i in range(n)]
    top_y, bot_y = 90, h - 40
    parts = []
    for ax, name in zip(xs, actors):
        parts.append(
            f'<rect x="{ax - 62}" y="{top_y - 26}" width="124" height="40" rx="10" '
            f'fill="#F0FDFA" stroke="{COLORS["user_stroke"]}" stroke-width="2.2"/>'
            f'<text x="{ax}" y="{top_y - 1}" text-anchor="middle" font-family=\'{FONT}\' '
            f'font-size="15" font-weight="700" fill="{COLORS["ink"]}">{name}</text>'
            f'<line x1="{ax}" y1="{top_y + 14}" x2="{ax}" y2="{bot_y}" stroke="{COLORS["db_fill"]}" stroke-width="2.4"/>'
        )
    step_y = (bot_y - top_y - 50) / max(len(messages), 1)
    for idx, (src, dst, lbl, col) in enumerate(messages):
        y = top_y + 52 + idx * step_y
        if src == dst:
            pw = max(152, len(lbl) * 7.2 + 24)
            parts.append(
                f'<line x1="{xs[0] + 15}" y1="{y}" x2="{xs[-1] - 15}" y2="{y}" '
                f'stroke="{COLORS["muted"]}" stroke-width="1.8" stroke-dasharray="6 5"/>'
                f'<rect x="{w / 2 - pw / 2}" y="{y - 11}" width="{pw}" height="22" fill="#FFFFFF"/>'
                f'<text x="{w / 2}" y="{y + 4}" text-anchor="middle" font-family=\'{FONT}\' '
                f'font-size="12.5" font-weight="600" fill="{COLORS["muted"]}">{lbl}</text>'
            )
        else:
            x1 = xs[src] + (6 if dst > src else -6)
            x2 = xs[dst] + (-6 if dst > src else 6)
            parts.append(arrow(x1, y, x2, y, lbl, color=col, label_dy=-14))
    return wrap_svg("\n".join(parts), w, h, title=title), w, h



def slot_queue(cx: float, cy: float, slots: int = 6, filled: int = 0, label: str = "", vertical: bool = False) -> str:
    """Queue drawn as joined slots, filled ones in pale blue (Fig 4-7, Fig 9-7)."""
    cw, ch = (40, 13) if vertical else (15, 40)
    w, h = (cw, ch * slots) if vertical else (cw * slots, ch)
    parts = []
    for i in range(slots):
        x = cx - w / 2 + (0 if vertical else i * cw)
        y = cy - h / 2 + (i * ch if vertical else 0)
        fill = "#A9C4E8" if i >= slots - filled else "#FFFFFF"
        parts.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" fill="{fill}" stroke="#111111" stroke-width="1.3"/>')
    return "".join(parts) + (_text(cx, cy + h / 2 + 20, label, 13) if label else "")


def token_stack(cx: float, cy: float, count: int = 3, label: str = "", color: str = "#A9C4E8") -> str:
    """Small request or token squares inside a dashed holder (Fig 4-7)."""
    h = count * 22 + 14
    holder = (f'<rect x="{cx - 24}" y="{cy - h / 2}" width="48" height="{h}" rx="8" fill="none" '
              f'stroke="#555555" stroke-width="1.2" stroke-dasharray="5 4"/>')
    items = "".join(f'<rect x="{cx - 15}" y="{cy - h / 2 + 11 + i * 22}" width="30" height="16" fill="{color}"/>'
                    for i in range(count))
    return holder + items + (_text(cx, cy + h / 2 + 20, label, 13) if label else "")


def table_card(cx: float, top: float, title: str, rows: Sequence[Tuple[str, str]], w: float = 250) -> str:
    """Schema card: blue title bar, then field name on the left and type on the right (Fig 12-9)."""
    x = cx - w / 2
    parts = [f'<rect x="{x}" y="{top}" width="{w}" height="34" fill="#3B6A99"/>',
             _text(x + 14, top + 23, title, 15, "#FFFFFF", "start", 700),
             f'<rect x="{x}" y="{top + 34}" width="{w}" height="{len(rows) * 30 + 6}" fill="#F7F7F7" stroke="#DDDDDD"/>']
    for i, (name, kind) in enumerate(rows):
        y = top + 58 + i * 30
        parts.append(_text(x + 14, y, name, 14, anchor="start", weight=700 if i == 0 else 400))
        parts.append(_text(x + w - 14, y, kind, 13.5, "#666666", "end"))
    return "".join(parts)


def plain_box(cx: float, cy: float, label: str, w: float = 130, h: float = 34, color: str = "#111111") -> str:
    """Thin rounded box for algorithm steps and flow walkthroughs (Fig 4-14); "\\n" splits lines."""
    lines = label.split("\n")
    words = "".join(_text(cx, cy + 5 + (i - (len(lines) - 1) / 2) * 17, s, 13.5) for i, s in enumerate(lines))
    return (f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="7" fill="#FFFFFF" '
            f'stroke="{color}" stroke-width="1.3"/>{words}')


def tree_node(cx: float, cy: float, label: str, r: float = 20, filled: bool = False) -> str:
    """Round node for tries and trees (Chapter 13)."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{"#A9C4E8" if filled else "#FFFFFF"}" '
            f'stroke="#2F6690" stroke-width="1.6"/>' + _text(cx, cy + 5, label, 13.5))


def note_text(x: float, y: float, text: str, color: str = "#111111", size: float = 14, anchor: str = "middle") -> str:
    """Free annotation, for example the red "Counter should be: 5" of Fig 4-14, or "..." between repeats."""
    return _text(x, y, text, size, color, anchor)


def step_badge(cx: float, cy: float, num: int, color: str = COLORS["arrow_blue"]) -> str:
    """Thin outline circle with a black number, as the book prints its steps. color is ignored."""
    return (f'<g class="badge" transform="translate({cx},{cy})"><circle r="10" fill="#FFFFFF" stroke="#111111" stroke-width="1.4"/>'
            f'{_text(0, 4.5, str(num), 12.5)}</g>')


def _marker(color: str) -> str:
    head = lambda i, d, ref: (f'<marker id="{i}" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="10" '
                              f'refX="{ref}" refY="5" orient="auto"><path d="{d}" fill="{color}"/></marker>')
    return f'<defs>{head("ax_end_" + color[1:], "M0,1 L10,5 L0,9 Z", 9)}{head("ax_start_" + color[1:], "M10,1 L0,5 L10,9 Z", 1)}</defs>'


def arrow(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str = "",
    color: str = COLORS["arrow_slate"],
    dashed: bool = False,
    bidirectional: bool = False,
    step: int | None = None,
    error_x: bool = False,
    label_dx: float = 0,
    label_dy: float = -12,
) -> str:
    """Thin straight arrow, plain black label, outline step circle, optional red rejection X."""
    da = 'stroke-dasharray="7 5"' if dashed else ""
    markers = f'marker-end="url(#ax_end_{color[1:]})"'
    if bidirectional:
        markers += f' marker-start="url(#ax_start_{color[1:]})"'
    is_vertical = abs(x2 - x1) < 12
    beside = is_vertical and label_dx == 0
    mx = (x1 + x2) / 2 + (14 if beside else label_dx)
    my = (y1 + y2) / 2 + (0 if (is_vertical and label_dy == -12) else label_dy)
    ink = COLORS["arrow_red"] if color == COLORS["arrow_red"] else COLORS["ink"]
    lbl_svg = ""
    if label:
        lbl_svg = (f'<text x="{mx}" y="{my + 4.5}" text-anchor="{"start" if beside else "middle"}" font-family=\'{FONT}\' '
                   f'font-size="13.5" fill="{ink}" paint-order="stroke" stroke="#FFFFFF" stroke-width="4">{label}</text>')
    step_svg = ""
    if step is not None:
        sx = (x1 + x2) / 2 - 20 if beside else (x1 + x2) / 2 - (len(label) * 3.6 + 16 if label else 0) + label_dx
        step_svg = step_badge(sx, my if (label or beside) else my - 15, step)
    err_svg = ""
    if error_x:
        ex, ey = (x1 + x2) / 2, (y1 + y2) / 2
        err_svg = (f'<path d="M{ex - 7},{ey - 7} L{ex + 7},{ey + 7} M{ex + 7},{ey - 7} L{ex - 7},{ey + 7}" '
                   f'stroke="{COLORS["arrow_red"]}" stroke-width="3" stroke-linecap="round"/>')
    return (f'<g>{_marker(color)}<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.7" '
            f'{da} {markers}/>{lbl_svg}{step_svg}{err_svg}</g>')


def elbow_arrow(
    points: Sequence[Tuple[float, float]],
    label: str = "",
    color: str = COLORS["arrow_slate"],
    dashed: bool = False,
    label_pos: Tuple[float, float] | None = None,
) -> str:
    """Orthogonal multi-segment elbow polyline arrow (used in Fig 11-4, 14-5, 15-11)."""
    da = 'stroke-dasharray="7 5"' if dashed else ""
    mid = f"ax_end_{color[1:]}"
    pts_str = " ".join(f"{px},{py}" for px, py in points)
    lbl_svg = ""
    if label:
        lx, ly = label_pos if label_pos else (
            (points[0][0] + points[-1][0]) / 2,
            (points[0][1] + points[-1][1]) / 2 - 12,
        )
        lbl_svg = (
            f'<text x="{lx}" y="{ly + 3.5}" text-anchor="middle" '
            f'font-family=\'{FONT}\' font-size="13" font-weight="600" fill="{color}" '
            f'paint-order="stroke" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round">{label}</text>'
        )
    return f'''<g>
      <defs>
        <marker id="{mid}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto">
          <path d="M0,1 L9,5 L0,9 Z" fill="{color}"/>
        </marker>
      </defs>
      <polyline points="{pts_str}" fill="none" stroke="{color}" stroke-width="1.7" stroke-linejoin="round" {da} marker-end="url(#{mid})"/>
      {lbl_svg}
    </g>'''


def bridge_badge(
    cx: float,
    cy: float,
    direction: str,
    folder_label: str,
    detail: str = "",
    w: float = 152,
    h: float = 54,
) -> str:
    """Dashed external Cross-Topic Bridge badge (Rule 97 Tier 1: 'in' / 'out')."""
    is_in = direction.lower() == "in"
    stroke = "#0284C7" if is_in else "#7C3AED"
    fill = "#F0F9FF" if is_in else "#FAF5FF"
    tag = "← DEPENDS ON" if is_in else "FEEDS INTO →"
    x, y = cx - w / 2, cy - h / 2
    detail_svg = (
        f'<text x="{cx}" y="{y + 44}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="11" font-weight="600" fill="{COLORS["muted"]}">{detail}</text>'
        if detail
        else ""
    )
    lbl_y = y + 30 if detail else y + 36
    return (
        f'<g>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<text x="{cx}" y="{y + 15}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="9.5" font-weight="800" fill="{stroke}">{tag}</text>'
        f'<text x="{cx}" y="{lbl_y}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="12" font-weight="700" fill="{COLORS["ink"]}">{folder_label}</text>'
        f'{detail_svg}'
        f'</g>'
    )


async def render_alex_xu_specs(
    specs: Iterable[Tuple[str, Tuple[str, int, int]]], out_dir: Path
) -> None:
    """Render (filename, (svg_str, width, height)) pairs to Retina PNGs (Rule 49)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    specs_list = list(specs)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for fname, (svg_str, vw, vh) in specs_list:
            # as sharp as vector art, but under the 25 megapixel limit of Google Docs (Rule 20)
            scale = min(4.0, math.sqrt(24_000_000 / (vw * vh)))
            page = await browser.new_page(
                viewport={"width": vw, "height": vh}, device_scale_factor=scale
            )
            html = (
                "<!DOCTYPE html><html><body style='margin:0;padding:0;background:#fff;'>"
                f"{svg_str}</body></html>"
            )
            await page.set_content(html)
            raw_png = out_dir / f"_raw_{fname}"
            final_png = out_dir / fname
            await page.screenshot(path=str(raw_png), full_page=False)
            trim(raw_png)
            await page.close()

            px_h = vh * scale
            dpi = max(math.ceil(180 * scale), math.ceil(px_h * 72 / 285.0))
            with Image.open(raw_png) as im:
                im.convert("RGB").save(
                    final_png, format="PNG", dpi=(dpi, dpi), optimize=True
                )
            raw_png.unlink(missing_ok=True)
        await browser.close()
    print(
        f"Rendered {len(specs_list)} Alex Xu style PNG(s) (up to 4x, Rule 49 <=411x288pt) in {out_dir}",
        flush=True,
    )
