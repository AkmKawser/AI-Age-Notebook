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

FONT = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'

COLORS = {
    "bg": "#FFFFFF",
    "ink": "#1E293B",
    "muted": "#475569",
    "tier_stroke": "#64748B",
    "tier_fill": "#F8FAFC",
    "user_stroke": "#0D9488",
    "user_fill": "#F0FDFA",
    "server_fill": "#4ADE80",
    "server_stroke": "#15803D",
    "lb_fill": "#3B82F6",
    "lb_stroke": "#1D4ED8",
    "db_fill": "#3B82F6",
    "db_top": "#60A5FA",
    "db_stroke": "#1D4ED8",
    "nosql_fill": "#6366F1",
    "nosql_top": "#818CF8",
    "nosql_stroke": "#4338CA",
    "cache_fill": "#10B981",
    "cache_top": "#34D399",
    "cache_stroke": "#047857",
    "cdn_fill": "#38BDF8",
    "cdn_stroke": "#0284C7",
    "mq_stroke": "#0D9488",
    "mq_fill": "#F0FDFA",
    "tools_stroke": "#7C3AED",
    "tools_fill": "#FAF5FF",
    "bucket_stroke": "#16A34A",
    "service_stroke": "#0D9488",
    "arrow_blue": "#2563EB",
    "arrow_green": "#16A34A",
    "arrow_purple": "#7C3AED",
    "arrow_slate": "#475569",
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
    """Dashed rounded container for Web tier, Data tier, DC1 US-East, etc."""
    dash = 'stroke-dasharray="8 6"' if dashed else ""
    ly = y + 26 if label_pos == "top" else y + h - 14
    lbl = (
        f'<text x="{x + w / 2}" y="{ly}" text-anchor="middle" '
        f'font-family=\'{FONT}\' font-size="15.5" font-weight="600" '
        f'fill="{COLORS["muted"]}">{label}</text>'
        if label
        else ""
    )
    return (
        f'<g>\n'
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2.2" {dash}/>\n'
        f'  {lbl}\n'
        f'</g>'
    )


def user_box(
    cx: float,
    cy: float,
    show_browser: bool = True,
    show_mobile: bool = True,
    show_tv: bool = False,
    label: str = "User",
) -> str:
    """Teal-bordered User container with TV, Web browser, and Mobile app icons."""
    count = int(show_browser) + int(show_mobile) + int(show_tv)
    base_w = 210 if count == 3 else (156 if count == 2 else 112)
    w = max(base_w, len(label) * 9.6 + 32)
    h = 128
    x, y = cx - w / 2, cy - h / 2
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" '
        f'fill="{COLORS["user_fill"]}" stroke="{COLORS["user_stroke"]}" stroke-width="2.4"/>',
        f'<text x="{cx}" y="{y + 24}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="16" font-weight="700" fill="{COLORS["ink"]}">{label}</text>',
    ]
    slots: List[str] = []
    if show_tv:
        slots.append("tv")
    if show_browser:
        slots.append("browser")
    if show_mobile:
        slots.append("mobile")

    xs = (
        [cx - 62, cx, cx + 64]
        if len(slots) == 3
        else ([cx - 34, cx + 36] if len(slots) == 2 else [cx])
    )
    for kind, sx in zip(slots, xs):
        if kind == "tv":
            parts.append(f'''<g transform="translate({sx},{cy + 6})">
              <rect x="-22" y="-17" width="44" height="29" rx="4" fill="#FFFFFF" stroke="{COLORS["ink"]}" stroke-width="2.4"/>
              <text x="0" y="2" text-anchor="middle" font-family='{FONT}' font-size="13" font-weight="800" fill="{COLORS["ink"]}">TV</text>
              <line x1="-10" y1="16" x2="10" y2="16" stroke="{COLORS["ink"]}" stroke-width="2.6" stroke-linecap="round"/>
              <text x="0" y="34" text-anchor="middle" font-family='{FONT}' font-size="11" font-weight="600" fill="{COLORS["muted"]}">Smart TV</text>
            </g>''')
        elif kind == "browser":
            parts.append(f'''<g transform="translate({sx},{cy + 6})">
              <rect x="-22" y="-16" width="44" height="28" rx="3" fill="#FFFFFF" stroke="{COLORS["ink"]}" stroke-width="2.4"/>
              <line x1="-26" y1="15" x2="26" y2="15" stroke="{COLORS["ink"]}" stroke-width="3" stroke-linecap="round"/>
              <text x="0" y="34" text-anchor="middle" font-family='{FONT}' font-size="11" font-weight="600" fill="{COLORS["muted"]}">Web browser</text>
            </g>''')
        elif kind == "mobile":
            parts.append(f'''<g transform="translate({sx},{cy + 6})">
              <rect x="-13" y="-20" width="26" height="40" rx="4" fill="#FFFFFF" stroke="{COLORS["ink"]}" stroke-width="2.4"/>
              <circle cx="0" cy="14" r="2" fill="{COLORS["ink"]}"/>
              <line x1="-5" y1="-15" x2="5" y2="-15" stroke="{COLORS["ink"]}" stroke-width="1.8" stroke-linecap="round"/>
              <text x="0" y="34" text-anchor="middle" font-family='{FONT}' font-size="11" font-weight="600" fill="{COLORS["muted"]}">Mobile app</text>
            </g>''')
    return "\n".join(parts)


def dns_icon(cx: float, cy: float, label: str = "DNS", sublabel: str = "") -> str:
    """Dark-gray globe icon with horizontal DNS band and optional sublabel."""
    sub = (
        f'<text x="0" y="48" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="13.5" font-weight="700" fill="{COLORS["ink"]}">{sublabel}</text>'
        if sublabel
        else ""
    )
    return f'''<g transform="translate({cx},{cy})">
      <circle cx="0" cy="0" r="30" fill="#475569" stroke="#1E293B" stroke-width="2.2"/>
      <ellipse cx="0" cy="0" rx="14" ry="30" fill="none" stroke="#94A3B8" stroke-width="1.6"/>
      <line x1="-29" y1="-11" x2="29" y2="-11" stroke="#94A3B8" stroke-width="1.5"/>
      <line x1="-29" y1="11" x2="29" y2="11" stroke="#94A3B8" stroke-width="1.5"/>
      <rect x="-26" y="-10" width="52" height="20" rx="4" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.8"/>
      <text x="0" y="5" text-anchor="middle" font-family='{FONT}' font-size="13" font-weight="800" fill="#1E293B">{label}</text>
      {sub}
    </g>'''


def server_icon(cx: float, cy: float, label: str = "Web server", sublabel: str = "") -> str:
    """Bright-green vertical server rack icon with horizontal white LED bars."""
    sub = (
        f'<text x="0" y="66" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="12" font-weight="500" fill="{COLORS["muted"]}">{sublabel}</text>'
        if sublabel
        else ""
    )
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-24" y="-34" width="48" height="68" rx="6" fill="{COLORS["server_fill"]}" stroke="{COLORS["server_stroke"]}" stroke-width="2.4"/>
      <rect x="-16" y="-24" width="32" height="7" rx="2" fill="#FFFFFF"/>
      <rect x="-16" y="-10" width="32" height="7" rx="2" fill="#FFFFFF"/>
      <rect x="-16" y="4" width="32" height="7" rx="2" fill="#FFFFFF"/>
      <circle cx="0" cy="22" r="3.5" fill="#FFFFFF"/>
      <text x="0" y="50" text-anchor="middle" font-family='{FONT}' font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
      {sub}
    </g>'''


def server_cluster_icon(cx: float, cy: float, label: str = "API servers") -> str:
    """Three overlapping green server racks inside a dashed rounded box (Fig 4-2, 14-5, 15-7)."""
    racks = []
    for ox, oy in ((-18, -8), (18, -8), (0, 2)):
        racks.append(
            f'<g transform="translate({ox},{oy})">'
            f'<rect x="-13" y="-22" width="26" height="44" rx="4" fill="{COLORS["server_fill"]}" stroke="#FFFFFF" stroke-width="2"/>'
            f'<rect x="-8" y="-15" width="16" height="4.5" rx="1.5" fill="#FFFFFF"/>'
            f'<rect x="-8" y="-6" width="16" height="4.5" rx="1.5" fill="#FFFFFF"/>'
            f'<rect x="-8" y="3" width="16" height="4.5" rx="1.5" fill="#FFFFFF"/>'
            f'</g>'
        )
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-48" y="-42" width="96" height="78" rx="14" fill="#FFFFFF" stroke="{COLORS["user_stroke"]}" stroke-width="2" stroke-dasharray="6 5"/>
      {"".join(racks)}
      <text x="0" y="54" text-anchor="middle" font-family='{FONT}' font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


def load_balancer_icon(cx: float, cy: float, label: str = "Load balancer") -> str:
    """Solid royal-blue rounded square with diverging white arrows."""
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-28" y="-28" width="56" height="56" rx="10" fill="{COLORS["lb_fill"]}" stroke="{COLORS["lb_stroke"]}" stroke-width="2.4"/>
      <line x1="-18" y1="0" x2="2" y2="0" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>
      <path d="M2,0 L16,-13 M16,-13 L9,-13 M16,-13 L16,-6" fill="none" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M2,0 L16,0 M16,0 L11,-4 M16,0 L11,4" fill="none" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M2,0 L16,13 M16,13 L9,13 M16,13 L16,6" fill="none" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      <text x="0" y="46" text-anchor="middle" font-family='{FONT}' font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


def _cylinder_svg(
    cx: float,
    cy: float,
    fill: str,
    top_fill: str,
    stroke: str,
    badge: str = "",
    label: str = "",
    sublabel: str = "",
) -> str:
    badge_el = (
        f'<text x="0" y="10" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="13.5" font-weight="800" fill="#FFFFFF">{badge}</text>'
        if badge
        else ""
    )
    sub = (
        f'<text x="0" y="64" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="12" font-weight="500" fill="{COLORS["muted"]}">{sublabel}</text>'
        if sublabel
        else ""
    )
    return f'''<g transform="translate({cx},{cy})">
      <path d="M-28,-22 V22 C-28,31 28,31 28,22 V-22 Z" fill="{fill}" stroke="{stroke}" stroke-width="2.4"/>
      <ellipse cx="0" cy="-22" rx="28" ry="10" fill="{top_fill}" stroke="{stroke}" stroke-width="2.4"/>
      <path d="M-28,-6 C-28,3 28,3 28,-6" fill="none" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="2"/>
      <path d="M-28,9 C-28,18 28,18 28,9" fill="none" stroke="#FFFFFF" stroke-opacity="0.55" stroke-width="2"/>
      {badge_el}
      <text x="0" y="48" text-anchor="middle" font-family='{FONT}' font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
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
    """Emerald 3D cylinder with CACHE badge."""
    return _cylinder_svg(
        cx, cy, COLORS["cache_fill"], COLORS["cache_top"], COLORS["cache_stroke"], "CACHE", label, sublabel
    )


def cache_cluster_icon(cx: float, cy: float, label: str = "Metadata Cache") -> str:
    """Stacked 3-cylinder CACHE cluster inside rounded container (Fig 11-4, 14-5)."""
    cyls = []
    for ox, oy in ((-18, -14), (0, -4), (18, 6)):
        cyls.append(
            f'<g transform="translate({ox},{oy})">'
            f'<path d="M-16,-11 V11 C-16,16 16,16 16,11 V-11 Z" fill="#1D4ED8" stroke="#FFFFFF" stroke-width="1.6"/>'
            f'<ellipse cx="0" cy="-11" rx="16" ry="5.5" fill="#3B82F6" stroke="#FFFFFF" stroke-width="1.6"/>'
            f'<text x="0" y="5" text-anchor="middle" font-family=\'{FONT}\' font-size="8.5" font-weight="800" fill="#FFFFFF">CACHE</text>'
            f'</g>'
        )
    return f'''<g transform="translate({cx},{cy})">
      <rect x="-52" y="-42" width="104" height="78" rx="14" fill="#FFFFFF" stroke="{COLORS["user_stroke"]}" stroke-width="2"/>
      {"".join(cyls)}
      <text x="0" y="54" text-anchor="middle" font-family='{FONT}' font-size="13.5" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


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
      <text x="0" y="54" text-anchor="middle" font-family='{FONT}' font-size="13.5" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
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
      <text x="0" y="42" text-anchor="middle" font-family='{FONT}' font-size="13" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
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
      <text x="0" y="42" text-anchor="middle" font-family='{FONT}' font-size="13" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
    </g>'''


def cdn_icon(cx: float, cy: float, label: str = "CDN") -> str:
    """Sky-blue cloud icon with white lightning bolt."""
    return f'''<g transform="translate({cx},{cy})">
      <path d="M-26,14 H28 C37,14 42,7 42,0 C42,-8 35,-14 27,-14 C25,-26 14,-34 1,-34 C-12,-34 -22,-25 -24,-13 C-33,-12 -40,-5 -40,3 C-40,10 -34,14 -26,14 Z"
            fill="{COLORS["cdn_fill"]}" stroke="{COLORS["cdn_stroke"]}" stroke-width="2.4"/>
      <polygon points="2,-20 -9,-1 0,-1 -4,11 10,-6 1,-6" fill="#FFFFFF"/>
      <text x="0" y="34" text-anchor="middle" font-family='{FONT}' font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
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
      <text x="0" y="40" text-anchor="middle" font-family='{FONT}' font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text>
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
            f'font-size="13.5" font-weight="700" fill="{text_color}">{lines[0]}</text>'
        )
    else:
        txt = "".join(
            f'<text x="{cx}" y="{cy - 4 + idx * 17}" text-anchor="middle" font-family=\'{FONT}\' '
            f'font-size="13" font-weight="700" fill="{text_color}">{line}</text>'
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
        f'font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text>\n'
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
        f'text-anchor="middle" font-family=\'{FONT}\' font-size="13" font-weight="600" '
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
        f'font-size="13" font-weight="700" fill="{COLORS["ink"]}">{label}</text></g>'
    )


def flowchart_terminal(cx: float, cy: float, label: str, r: float = 28) -> str:
    """Green-outlined start/end terminal circle (Fig 8-5)."""
    return (
        f'<g><circle cx="{cx}" cy="{cy}" r="{r}" fill="#FFFFFF" stroke="{COLORS["server_stroke"]}" stroke-width="2.4"/>'
        f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="14" font-weight="700" fill="{COLORS["ink"]}">{label}</text></g>'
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


def step_badge(cx: float, cy: float, num: int, color: str = COLORS["arrow_blue"]) -> str:
    """Circled step number matching Alex Xu's ① ② ③ ④ callouts."""
    return (
        f'<g transform="translate({cx},{cy})">'
        f'<circle cx="0" cy="0" r="12" fill="{color}"/>'
        f'<text x="0" y="4.5" text-anchor="middle" font-family=\'{FONT}\' '
        f'font-size="13" font-weight="800" fill="#FFFFFF">{num}</text>'
        f'</g>'
    )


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
    """Color-coded straight arrow with label pill, step badge, or red rejection X."""
    da = 'stroke-dasharray="7 5"' if dashed else ""
    mid = f"ax_end_{color[1:]}"
    mstart = f"ax_start_{color[1:]}"
    markers = f'marker-end="url(#{mid})"'
    if bidirectional:
        markers += f' marker-start="url(#{mstart})"'
    is_vertical = abs(x2 - x1) < 12
    mx = (x1 + x2) / 2 + (14 if (is_vertical and label_dx == 0) else label_dx)
    my = (y1 + y2) / 2 + (0 if (is_vertical and label_dy == -12) else label_dy)
    anchor = "start" if (is_vertical and label_dx == 0) else "middle"

    lbl_svg = ""
    if label:
        lbl_svg = (
            f'<text x="{mx}" y="{my + 3.5}" text-anchor="{anchor}" '
            f'font-family=\'{FONT}\' font-size="13" font-weight="600" fill="{color}" '
            f'paint-order="stroke" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round">{label}</text>'
        )

    step_svg = ""
    if step is not None:
        if is_vertical and label_dx == 0:
            sx = (x1 + x2) / 2 - 22
        else:
            sx = (x1 + x2) / 2 - (len(label) * 3.8 + 20 if label else 0) + label_dx
        step_svg = step_badge(sx, my - 1, step, color=color)

    err_svg = ""
    if error_x:
        ex, ey = (x1 + x2) / 2, (y1 + y2) / 2
        err_svg = (
            f'<path d="M{ex - 7},{ey - 7} L{ex + 7},{ey + 7} M{ex + 7},{ey - 7} L{ex - 7},{ey + 7}" '
            f'stroke="{COLORS["arrow_red"]}" stroke-width="3.5" stroke-linecap="round"/>'
        )

    return f'''<g>
      <defs>
        <marker id="{mid}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto">
          <path d="M0,1 L9,5 L0,9 Z" fill="{color}"/>
        </marker>
        <marker id="{mstart}" markerWidth="10" markerHeight="10" refX="1" refY="5" orient="auto">
          <path d="M9,1 L0,5 L9,9 Z" fill="{color}"/>
        </marker>
      </defs>
      <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.5" {da} {markers}/>
      {lbl_svg}
      {step_svg}
      {err_svg}
    </g>'''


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
      <polyline points="{pts_str}" fill="none" stroke="{color}" stroke-width="2.5" stroke-linejoin="round" {da} marker-end="url(#{mid})"/>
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
            page = await browser.new_page(
                viewport={"width": vw, "height": vh}, device_scale_factor=2
            )
            html = (
                "<!DOCTYPE html><html><body style='margin:0;padding:0;background:#fff;'>"
                f"{svg_str}</body></html>"
            )
            await page.set_content(html)
            raw_png = out_dir / f"_raw_{fname}"
            final_png = out_dir / fname
            await page.screenshot(path=str(raw_png), full_page=False)
            await page.close()

            px_h = vh * 2
            dpi = max(360, math.ceil(px_h * 72 / 285.0))
            with Image.open(raw_png) as im:
                im.convert("RGB").save(
                    final_png, format="PNG", dpi=(dpi, dpi), optimize=True
                )
            raw_png.unlink(missing_ok=True)
        await browser.close()
    print(
        f"Rendered {len(specs_list)} Alex Xu style PNG(s) (2x Retina, Rule 49 <=411x288pt) in {out_dir}",
        flush=True,
    )
