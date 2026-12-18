"""Alex Xu style diagrams for the "Step by Step Understanding" series (FoodTown food-delivery app).

Step 1 diagrams: the simplest system, and the journey of one order.
Step 2 diagrams: before/after, the request path, the TLS handshake.
Step 3 diagrams: login scramble, role grid, two gates.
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
    barrier_box,
    db_icon,
    dns_icon,
    flowchart_diamond,
    render_alex_xu_specs,
    server_icon,
    service_box,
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


# ------------------------------------------------------------ 3 (Step 2)
def fig_03_before_after():
    w, h = 1000, 400
    parts = [
        T(260, 40, "Step 1: only we can reach it", 20, 700, INK),
        T(740, 40, "Step 2: reachable by everyone, safely", 20, 700, INK),
        B(260, 200, 300, 150, ["One machine", "at our desk"], fill="#FEF2F2", stroke="#DC2626", size=18),
        pill(260, 300, 250, "No public address", "#FEE2E2", "#DC2626"),
        pill(260, 345, 250, "No encryption, no firewall", "#FEE2E2", "#DC2626"),
        B(740, 200, 300, 150, ["Cloud virtual machine", "in a data centre"], fill="#F0FDF4", stroke=GREEN, size=18),
        pill(740, 300, 290, "Public IP + name foodtown.app", "#DCFCE7", GREEN),
        pill(740, 345, 290, "HTTPS + firewall + auto restart", "#DCFCE7", GREEN),
        arrow(430, 200, 570, 200, "Move", SLATE, step=1, label_dy=-16),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 4 (Step 2)
def fig_04_request_path():
    w, h = 1000, 450
    parts = [
        user_box(90, 290, show_browser=True, show_mobile=True, label="Customer"),
        dns_icon(260, 70, "DNS", ""),
        tier_box(430, 150, 545, 250, "Cloud virtual machine (public IP)", label_pos="top"),
        B(330, 290, 120, 70, ["Firewall", "80 and 443 only"], fill="#FFFBEB", stroke="#D97706", size=14),
        B(520, 290, 130, 70, ["Web entry", "HTTPS (TLS)"], fill="#EFF6FF", stroke=BLUE, size=14),
        server_icon(720, 290, "Backend", "managed service"),
        db_icon(890, 290, "Database", "local only"),
        arrow(110, 232, 215, 105, "Where is it?", BLUE, step=1, label_dx=-20, label_dy=0),
        arrow(300, 105, 195, 232, "IP address", GREEN, dashed=True, step=2, label_dx=100, label_dy=10),
        arrow(160, 290, 268, 290, "HTTPS", BLUE, step=3, label_dy=-30),
        arrow(390, 290, 455, 290, "", SLATE),
        arrow(585, 290, 665, 290, "Inside", PURPLE, step=4, label_dy=40),
        arrow(775, 290, 840, 290, "", PURPLE),
        T(500, 435, "Only the firewall door is open to the internet; the database is not", 17, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 5 (Step 2)
def fig_05_tls_handshake():
    w, h = 1000, 420
    cx, sx = 200, 800
    parts = [
        B(cx, 50, 200, 56, "Customer's app", fill="#F0FDFA", stroke=COLORS["user_stroke"], size=17),
        B(sx, 50, 200, 56, "FoodTown server", fill="#F0FDF4", stroke=GREEN, size=17),
        f'<line x1="{cx}" y1="80" x2="{cx}" y2="390" stroke="#94A3B8" stroke-width="2" stroke-dasharray="6 6"/>',
        f'<line x1="{sx}" y1="80" x2="{sx}" y2="390" stroke="#94A3B8" stroke-width="2" stroke-dasharray="6 6"/>',
        arrow(cx, 130, sx, 130, "Hello, I speak these encryption methods", BLUE, step=1, label_dy=-16),
        arrow(sx, 200, cx, 200, "Hello + my certificate (proves I am foodtown.app)", GREEN, dashed=True, step=2, label_dy=-16),
        arrow(cx, 270, sx, 270, "Secret key, locked so only you can open it", PURPLE, step=3, label_dy=-16),
        arrow(cx, 340, sx, 340, "Now everything is encrypted both ways", SLATE, step=4, label_dy=-16),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 9 (Step 3)
RED = COLORS["arrow_red"]


def fig_09_login_scramble():
    """Concept: the database keeps only a scramble of the password, never the password."""
    w, h = 900, 620
    parts = [
        user_box(200, 85, show_browser=True, show_mobile=True, label="Customer"),
        service_box(200, 260, "Backend\nscramble + compare", w=190, h=64, stroke=GREEN),
        db_icon(200, 490, "Users table", "scramble + salt only"),
        arrow(200, 150, 200, 228, "Email + password", BLUE, step=1, label_dx=118),
        arrow(200, 292, 200, 430, "Fetch stored scramble", PURPLE, step=2, label_dx=135),
        arrow(298, 260, 500, 260, "Compare", SLATE, step=3, label_dy=-14),
        flowchart_diamond(560, 260, "Same?", rx=60, ry=36),
        B(560, 110, 130, 58, ["Signed token", "1 hour"], fill="#F0FDF4", stroke=GREEN, size=14),
        arrow(560, 224, 560, 142, "yes", GREEN, label_dx=28),
        arrow(495, 100, 292, 90, "Token", GREEN, dashed=True, step=4, label_dy=-16),
        arrow(560, 296, 560, 400, "no", RED, error_x=True, label_dx=28),
        pill(560, 440, 230, "401: wrong password", "#FEE2E2", RED),
        T(450, 585, "The database never holds a password, only its scramble", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 10 (Step 3)
def fig_10_role_grid():
    """Concept: what each role may touch, one row per role, one column per kind of data."""
    w, h = 900, 600
    cols = [(400, "Menus"), (590, "Orders"), (780, "Accounts")]
    rows = [
        (230, "Customer", "#F0FDFA", COLORS["user_stroke"], ["read", "own only", "no"]),
        (360, "Restaurant", "#F0FDF4", GREEN, ["edit own", "own only", "no"]),
        (490, "Admin", "#FAF5FF", PURPLE, ["all", "all", "all"]),
    ]
    parts = [tier_box(30, cy - 58, 840, 116, "", dashed=True) for cy, *_ in rows]
    for cx, name in cols:
        parts.append(db_icon(cx, 72, name, ""))
    for cy, name, fill, stroke, cells in rows:
        parts.append(service_box(130, cy, name, w=170, h=56, fill=fill, stroke=stroke))
        for (cx, _), c in zip(cols, cells):
            if c == "no":
                parts.append(pill(cx, cy, 130, "no", "#FEE2E2", RED))
            elif c == "all":
                parts.append(pill(cx, cy, 130, c, "#EDE9FE", PURPLE))
            else:
                parts.append(pill(cx, cy, 130, c, "#DCFCE7", GREEN))
    parts.append(T(450, 586, "Same API for everyone: the server decides by role, and by owner", 16, 700, MUTED))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 11 (Step 3)
def fig_11_two_gates():
    """Concept: two gates stand between every request and the database."""
    w, h = 900, 560
    parts = [
        tier_box(310, 120, 360, 310, "Backend", label_pos="top"),
        user_box(100, 300, show_browser=True, show_mobile=True, label="Customer"),
        barrier_box(375, 310, h=150, label=""),
        barrier_box(575, 310, h=150, label=""),
        T(375, 208, "Who are you?", 16, 700, INK),
        T(575, 208, "May you?", 16, 700, INK),
        db_icon(800, 300, "Database", ""),
        arrow(180, 300, 365, 300, "Call + token", BLUE, step=1, label_dx=-18, label_dy=-30),
        arrow(385, 300, 565, 300, "Passed", SLATE, step=2, label_dy=-30),
        arrow(585, 300, 745, 300, "Allowed", GREEN, step=3, label_dy=-30),
        arrow(375, 392, 375, 470, "", RED, error_x=True),
        arrow(575, 392, 575, 470, "", RED, error_x=True),
        pill(375, 505, 190, "401: not logged in", "#FEE2E2", RED),
        pill(575, 505, 190, "403: not allowed", "#FEE2E2", RED),
        T(450, 590, "Every request passes two gates before the database is touched", 16, 700, MUTED),
    ]
    return wrap_svg('<g transform="translate(0,-60)">' + "\n".join(parts) + "</g>", w, h, title=""), w, h


def main() -> None:
    specs = [
        ("sbs_01_one_machine.png", fig_01_one_machine()),
        ("sbs_02_order_journey.png", fig_02_order_journey()),
        ("sbs_03_before_after.png", fig_03_before_after()),
        ("sbs_04_request_path.png", fig_04_request_path()),
        ("sbs_05_tls_handshake.png", fig_05_tls_handshake()),
        ("sbs_09_login_scramble.png", fig_09_login_scramble()),
        ("sbs_10_role_grid.png", fig_10_role_grid()),
        ("sbs_11_two_gates.png", fig_11_two_gates()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
