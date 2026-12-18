"""Alex Xu style diagrams for the "Step by Step Understanding" series (FoodTown food-delivery app).

Step 1 diagrams: the simplest system, and the journey of one order.
Output: engine/scripts/cache/alex_xu_diagrams/sbs_*.png (2x PNG, fits Rule 49 at 411 pt wide).
"""

import asyncio
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from alex_xu_diagrams import (  # noqa: E402
    COLORS,
    FONT,
    arrow,
    db_icon,
    dns_icon,
    render_alex_xu_specs,
    server_icon,
    tier_box,
    user_box,
    wrap_svg,
)

OUT_DIR = SCRIPTS_DIR / "cache" / "alex_xu_diagrams"
INK = COLORS["ink"]
MUTED = COLORS["muted"]
BLUE = COLORS["arrow_blue"]
GREEN = COLORS["arrow_green"]
PURPLE = COLORS["arrow_purple"]
SLATE = COLORS["arrow_slate"]


def T(x, y, s, size=18, weight=700, fill=INK, anchor="middle"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family=\'{FONT}\' '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>'
    )


def B(cx, cy, w, h, lines, fill="#FFFFFF", stroke=COLORS["service_stroke"], size=16):
    if isinstance(lines, str):
        lines = [lines]
    gap = size + 5
    top = cy - (len(lines) - 1) * gap / 2 + size * 0.35
    body = "".join(T(cx, top + i * gap, ln, size, 700, INK) for i, ln in enumerate(lines))
    return (
        f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="12" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2.4"/>' + body
    )


def pill(cx, cy, w, text, fill, stroke):
    return (
        f'<rect x="{cx - w / 2}" y="{cy - 15}" width="{w}" height="30" rx="15" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>' + T(cx, cy + 6, text, 14, 700, INK)
    )


# ------------------------------------------------------------ 1
def fig_01_one_machine():
    w, h = 1000, 460
    parts = [
        user_box(120, 290, show_browser=True, show_mobile=True, label="Customer"),
        dns_icon(560, 80, "DNS", "name to address"),
        tier_box(400, 190, 570, 230, "One machine (the server)", label_pos="top"),
        server_icon(590, 305, "App program", "backend code"),
        db_icon(860, 305, "Database", "orders on disk"),
        arrow(160, 228, 500, 92, "Where is foodtown.app?", BLUE, step=1, label_dx=-70, label_dy=-26),
        arrow(500, 118, 205, 248, "Its address", GREEN, dashed=True, step=2, label_dx=60, label_dy=44),
        arrow(205, 305, 540, 305, "Order request", BLUE, step=3, label_dy=-16),
        arrow(650, 300, 800, 300, "Save order", PURPLE, step=4, label_dy=-16),
        arrow(800, 326, 650, 326, "Saved", SLATE, dashed=True, label_dy=24),
        arrow(540, 350, 205, 350, "Order confirmed", GREEN, dashed=True, step=5, label_dy=26),
        T(500, 445, "Version 1: everything lives on one machine", 18, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 2
def fig_02_order_journey():
    w, h = 1000, 400
    xs = [100, 300, 500, 700, 900]
    boxes = [
        (["Tap", "Place order"], "#F0FDFA", COLORS["user_stroke"], "Frontend", "#CCFBF1"),
        (["Find the", "server address"], "#EFF6FF", BLUE, "Networking: DNS", "#DBEAFE"),
        (["Open a", "connection"], "#EFF6FF", BLUE, "Networking + OS", "#DBEAFE"),
        (["Send", "POST /orders"], "#FAF5FF", PURPLE, "API: REST", "#EDE9FE"),
        (["Run code,", "save the order"], "#F0FDF4", GREEN, "OS + Database", "#DCFCE7"),
    ]
    parts = [T(500, 46, "The journey of one order", 22, 700, INK)]
    for i, (x, (lines, fill, stroke, tag, tagfill)) in enumerate(zip(xs, boxes)):
        parts.append(B(x, 170, 150, 110, lines, fill=fill, stroke=stroke, size=16))
        parts.append(
            f'<circle cx="{x - 62}" cy="{170 - 44}" r="14" fill="{stroke}"/>'
            + T(x - 62, 170 - 38, str(i + 1), 15, 800, "#FFFFFF")
        )
        parts.append(pill(x, 280, 168, tag, tagfill, stroke))
        if i < 4:
            parts.append(arrow(x + 76, 170, xs[i + 1] - 76, 170, "", SLATE))
    parts.append(T(500, 355, "Each step uses a topic from a different pillar", 18, 700, MUTED))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def main() -> None:
    specs = [
        ("sbs_01_one_machine.png", fig_01_one_machine()),
        ("sbs_02_order_journey.png", fig_02_order_journey()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
