"""Alex Xu style diagrams for the "Step by Step Understanding" series (FoodTown food-delivery app).

Step 1 diagrams: the simplest system, and the journey of one order.
Step 2 diagrams: before/after, the request path, the TLS handshake.
Step 3 diagrams: login scramble, role grid, two gates.
Step 4 diagrams: scan vs index, cache-aside, speed ladder.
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
    cache_icon,
    db_icon,
    dns_icon,
    elbow_arrow,
    flowchart_diamond,
    render_alex_xu_specs,
    server_icon,
    step_badge,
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


# ------------------------------------------------------------ 12 (Step 4)
def fig_12_scan_vs_index():
    """Concept: without an index the database reads every row; with one it jumps straight to the row."""
    w, h = 900, 560
    parts = [
        tier_box(30, 50, 400, 400, "No index", stroke=RED, fill="#FFF7F7", label_pos="top"),
        tier_box(470, 50, 400, 400, "With an index", stroke=GREEN, fill="#F6FEF9", label_pos="top"),
    ]
    # left: grid of rows, all visited
    for r in range(8):
        for c in range(10):
            x, y = 62 + c * 34, 105 + r * 34
            hit = (r, c) == (5, 7)
            parts.append(
                f'<rect x="{x}" y="{y}" width="26" height="26" rx="5" fill="{"#16A34A" if hit else "#FECACA"}" '
                f'stroke="{"#15803D" if hit else RED}" stroke-width="1.8"/>'
            )
    parts.append(pill(230, 405, 330, "Reads every row: 1,000,000", "#FEE2E2", RED))
    # right: a small tree down to one row
    def node(cx, cy, fill="#DBEAFE", stroke=BLUE, wd=70):
        return f'<rect x="{cx - wd / 2}" y="{cy - 17}" width="{wd}" height="34" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    def line(x1, y1, x2, y2, col=BLUE, wd=2.2):
        return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{wd}"/>'
    xs2 = [564, 680, 796]
    xs3 = [535, 593, 651, 709, 767, 825]
    parts.append(node(680, 120))
    for x in xs2:
        parts.append(line(680, 137, x, 193))
        parts.append(node(x, 210))
    for x, px in zip(xs3, [564, 564, 680, 680, 796, 796]):
        parts.append(line(px, 227, x, 283, "#94A3B8", 1.8))
    for i, x in enumerate(xs3):
        hit = i == 3
        parts.append(node(x, 300, "#16A34A" if hit else "#E2E8F0", "#15803D" if hit else "#94A3B8", 46))
    parts.append(line(680, 227, 709, 283, GREEN, 3.4))
    parts.append(line(680, 137, 680, 193, GREEN, 3.4))
    parts.append(T(680, 345, "The index is a sorted shortcut list", 14, 600, MUTED))
    parts.append(pill(670, 405, 300, "About 4 steps", "#DCFCE7", GREEN))
    parts.append(T(450, 510, "Same question, same answer: one reads everything, one jumps", 16, 700, MUTED))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 13 (Step 4)
def fig_13_cache_aside():
    """Concept: ask the fast memory first, go to the database only on a miss, then save a copy."""
    w, h = 900, 560
    parts = [
        service_box(150, 300, "Backend", w=150, h=64, stroke=GREEN),
        cache_icon(620, 120, "Cache", "in memory"),
        db_icon(620, 440, "Database", "on disk"),
        arrow(225, 280, 560, 135, "Ask cache", BLUE, bidirectional=True, step=1, label_dx=-20, label_dy=-26),
        pill(760, 150, 150, "Hit: about 1 ms", "#DCFCE7", GREEN),
        arrow(225, 322, 560, 440, "Miss: ask database", PURPLE, bidirectional=True, step=2, label_dx=-20, label_dy=24),
        pill(780, 460, 150, "about 50 ms", "#FEF9C3", "#CA8A04"),
        elbow_arrow([(150, 268), (150, 50), (620, 50), (620, 82)], "Save a copy for 60 s", SLATE, dashed=True, label_pos=(400, 42)),
        step_badge(268, 41, 3, SLATE),
        T(450, 530, "Look in the fast place first; only a miss reaches the database", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------------------ 14 (Step 4)
def fig_14_speed_ladder():
    """Concept: each step down the ladder is about ten times slower."""
    w, h = 900, 560
    rows = [
        (150, "Cache (memory)", "1 ms", 1.0, GREEN),
        (270, "Database with an index", "5 ms", 1.7, BLUE),
        (390, "Database, no index", "800 ms", 3.9, RED),
    ]
    parts = [T(450, 60, "How long one lookup takes", 18, 700, INK)]
    for cy, name, val, units, col in rows:
        length = units * 120
        parts.append(T(40, cy + 6, name, 16, 700, INK, anchor="start"))
        parts.append(f'<rect x="300" y="{cy - 24}" width="{length}" height="48" rx="10" fill="{col}" opacity="0.85"/>')
        parts.append(T(300 + length + 14, cy + 7, val, 18, 800, col, anchor="start"))
    parts.append(T(450, 470, "Bars use a log scale: a little more length means many times slower", 14, 600, MUTED))
    parts.append(T(450, 540, "Speed comes from not doing the slow work at all", 16, 700, MUTED))
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


# ------------------------------------------------ Rule 92 pictures (software lives inside hardware)
HW = "#E2E8F0"
SW = "#DCFCE7"


def chip(cx, cy, w, text):
    return B(cx, cy, w, 44, text, fill=HW, stroke="#64748B", size=15)


def fig_15_programs_in_machine():
    """Step 1: one real machine, two programs living inside it."""
    w, h = 900, 560
    parts = [
        tier_box(110, 50, 680, 420, "", dashed=False),
        T(450, 90, "One real machine (hardware)", 20, 700, INK),
        B(290, 200, 230, 80, ["Backend", "a program"], fill=SW, stroke=GREEN, size=19),
        B(610, 200, 230, 80, ["Database", "a program"], fill=SW, stroke=GREEN, size=19),
        T(450, 300, "Programs (software): you cannot touch them", 16, 700, GREEN),
        chip(210, 400, 170, "Processor"),
        chip(450, 400, 170, "RAM"),
        chip(690, 400, 170, "Disk"),
        T(450, 450, "Parts (hardware): you can touch them", 16, 700, MUTED),
        T(450, 525, "Two programs share one computer", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_16_dns_software():
    """Step 2: DNS is a program on name servers that answers from a list."""
    w, h = 900, 560
    parts = [
        user_box(120, 280, show_browser=False, show_mobile=True, label="App"),
        tier_box(330, 90, 520, 380, "", dashed=False),
        T(590, 128, "Name servers (real computers far away)", 18, 700, INK),
        B(590, 220, 300, 70, ["DNS program", "software"], fill=SW, stroke=GREEN, size=18),
        B(590, 360, 400, 90, ["List of records", "foodtown.com = 203.0.113.10"], fill="#FFFFFF", size=16),
        arrow(590, 256, 590, 313, "Looks up", SLATE, label_dx=60, label_dy=0),
        arrow(185, 262, 438, 220, "Where is foodtown.com?", BLUE, step=1, label_dy=-24),
        arrow(438, 244, 185, 300, "203.0.113.10", GREEN, step=2, label_dy=26),
        T(450, 525, "DNS is a lookup service made of programs, not a device we own", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_17_firewall_rules():
    """Step 2: a firewall is a list of rules applied to traffic, not a box."""
    w, h = 900, 560
    parts = [
        user_box(110, 280, show_browser=True, show_mobile=True, label="Internet"),
        barrier_box(400, 280, 230, "Firewall rules"),
        tier_box(560, 150, 290, 260, "Our machine", label_pos="top"),
        B(705, 290, 200, 70, ["Backend", "program"], fill=SW, stroke=GREEN, size=18),
        arrow(170, 230, 560, 250, "Port 443 (HTTPS)", GREEN, step=1, label_dy=-22),
        arrow(170, 330, 395, 330, "Port 3306 (database)", "#DC2626", error_x=True, label_dy=26),
        T(450, 525, "The rules are settings; the provider's servers enforce them", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_18_certificate_file():
    """Step 2: a certificate is a file on disk that the web server hands over."""
    w, h = 900, 560
    parts = [
        tier_box(60, 90, 500, 380, "", dashed=False),
        T(310, 128, "Our machine", 18, 700, INK),
        B(310, 220, 300, 70, ["Web server", "program"], fill=SW, stroke=GREEN, size=18),
        db_icon(310, 390, "Disk", "holds the file"),
        B(470, 390, 150, 60, ["certificate", "file"], fill="#FEF9C3", stroke="#CA8A04", size=15),
        arrow(310, 256, 310, 336, "Reads", SLATE, step=1, label_dx=50, label_dy=0),
        user_box(780, 280, show_browser=False, show_mobile=True, label="App"),
        arrow(462, 215, 725, 270, "Hands it over", BLUE, step=2, label_dy=-22),
        T(450, 525, "A certificate is data in a file, not a device", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_19_hash_in_row():
    """Step 3: the hash is a string saved in a row on disk; the code that makes it runs once."""
    w, h = 900, 560
    parts = [
        B(120, 290, 190, 80, ["Hash code", "runs at login"], fill=SW, stroke=GREEN, size=18),
        tier_box(330, 80, 520, 400, "", dashed=False),
        T(590, 118, "Database machine, on disk", 18, 700, INK),
        T(590, 170, "users table", 17, 700, MUTED),
        B(500, 230, 200, 44, "password hash", fill=HW, stroke="#64748B", size=15),
        B(710, 230, 180, 44, "email", fill=HW, stroke="#64748B", size=15),
        B(500, 290, 200, 44, "a1f9c3...e07b", fill="#FEF9C3", stroke="#CA8A04", size=15),
        B(710, 290, 180, 44, "sam@mail.com", size=15),
        arrow(215, 290, 395, 290, "Saves", BLUE, step=1, label_dy=-26),
        T(590, 380, "The hash is just text saved in one field", 16, 700, MUTED),
        T(450, 525, "Data on disk plus a small calculation, not a separate device", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_20_token_text():
    """Step 3: a token is only text that the app keeps and sends back."""
    w, h = 900, 560
    parts = [
        B(130, 280, 190, 80, ["Backend", "program"], fill=SW, stroke=GREEN, size=18),
        B(450, 280, 250, 60, "eyJhbGci...Zx9", fill="#FEF9C3", stroke="#CA8A04", size=18),
        T(450, 238, "The token: a short piece of text", 16, 700, MUTED),
        user_box(780, 280, show_browser=False, show_mobile=True, label="Phone"),
        arrow(225, 280, 322, 280, "Creates", BLUE, step=1, label_dy=-22),
        arrow(578, 280, 725, 280, "Gives", BLUE, step=2, label_dy=-22),
        T(780, 380, "keeps it in its storage", 15, 700, MUTED),
        elbow_arrow([(780, 408), (780, 470), (130, 470), (130, 322)], "Sends it back with every call", PURPLE, dashed=True, label_pos=(560, 462)),
        step_badge(240, 470, 3, PURPLE),
        T(450, 535, "Nothing runs for a token: it is only data", 16, 700, MUTED),
    ]
    body = "\n".join(parts[:-1])
    return wrap_svg(f'<g transform="translate(0,-70)">{body}</g>' + parts[-1], w, h, title=""), w, h


def fig_21_index_on_disk():
    """Step 4: an index is a thin sorted copy stored next to the table; the database reads it first."""
    w, h = 900, 560
    parts = [
        B(140, 280, 190, 80, ["Database", "program"], fill=SW, stroke=GREEN, size=18),
        tier_box(330, 80, 520, 400, "", dashed=False),
        T(590, 118, "Disk of the database machine", 18, 700, INK),
        B(470, 250, 170, 100, ["Index", "thin, sorted"], fill="#DBEAFE", stroke=BLUE, size=17),
        B(710, 290, 190, 220, ["Table", "all the rows"], fill="#FFFFFF", size=17),
        arrow(235, 260, 385, 250, "Reads first", BLUE, step=1, label_dy=-26),
        arrow(555, 262, 612, 290, "", GREEN, step=2),
        pill(590, 440, 300, "Busiest parts also kept in RAM", "#FEF9C3", "#CA8A04"),
        T(450, 525, "An index is data stored next to the table, like a book's index", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h



# ------------------------------------------------ Steps 1-2 redraw (near-square, concept first)
def fig_22_one_machine():
    """Step 1: everything lives on one machine."""
    w, h = 900, 560
    parts = [
        user_box(120, 285, show_browser=True, show_mobile=True, label="Customer"),
        tier_box(330, 150, 520, 270, "One machine", label_pos="top"),
        server_icon(500, 290, "Backend", "program"),
        db_icon(720, 290, "Database", "program"),
        arrow(185, 285, 330, 285, "", BLUE, bidirectional=True),
        arrow(560, 290, 665, 290, "", PURPLE, bidirectional=True),
        T(450, 510, "Version 1: the backend and the database share one machine", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_23_order_journey():
    """Step 1: the five moves of one order, as a small loop of icons."""
    w, h = 900, 560
    parts = [
        user_box(130, 340, show_browser=False, show_mobile=True, label="Customer"),
        dns_icon(450, 110, "DNS", "name to address"),
        server_icon(450, 340, "Backend", "program"),
        db_icon(770, 340, "Database", "program"),
        arrow(160, 275, 390, 135, "Where is it?", BLUE, bidirectional=True, step=1, label_dy=-26),
        arrow(185, 330, 385, 330, "Tap: place order", BLUE, step=2, label_dy=-26),
        arrow(515, 330, 715, 330, "Save", PURPLE, step=3, label_dy=-26),
        arrow(715, 375, 515, 375, "Saved", SLATE, dashed=True, step=4, label_dy=26),
        elbow_arrow([(450, 410), (450, 480), (130, 480), (130, 410)], "Order confirmed", GREEN, dashed=True, label_pos=(290, 472)),
        step_badge(180, 480, 5, GREEN),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_24_before_after():
    """Step 2: from a machine only we can reach to one everybody can reach safely."""
    w, h = 900, 560
    parts = [
        T(450, 40, "Step 1: only we can reach it", 19, 700, "#B91C1C"),
        user_box(110, 140, show_browser=True, show_mobile=True, label="Customer"),
        arrow(175, 140, 380, 140, "No public address", "#DC2626", error_x=True, label_dy=-24),
        server_icon(500, 140, "Machine at our desk"),
        pill(760, 140, 190, "No encryption, no firewall", "#FEE2E2", "#DC2626"),
        '<line x1="60" y1="270" x2="840" y2="270" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        T(450, 312, "Step 2: reachable by everyone, safely", 19, 700, GREEN),
        user_box(110, 420, show_browser=True, show_mobile=True, label="Customer"),
        arrow(175, 420, 380, 420, "foodtown.app", GREEN, step=1, label_dy=-24),
        server_icon(500, 420, "Cloud machine"),
        pill(740, 375, 190, "Public IP + name", "#DCFCE7", GREEN),
        pill(740, 420, 190, "HTTPS + firewall", "#DCFCE7", GREEN),
        pill(740, 465, 190, "Restarts itself", "#DCFCE7", GREEN),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_25_request_path():
    """Step 2: name lookup, one firewall door, then the private inside."""
    w, h = 900, 560
    parts = [
        user_box(120, 360, show_browser=True, show_mobile=True, label="Customer"),
        dns_icon(450, 100, "DNS"),
        barrier_box(340, 370, 220, "Firewall"),
        tier_box(480, 190, 380, 360, "Cloud machine", label_pos="top"),
        server_icon(590, 275, "Backend"),
        db_icon(590, 450, "Database", "not reachable from outside"),
        arrow(150, 295, 395, 125, "Where is it?", BLUE, bidirectional=True, step=1, label_dy=-24),
        arrow(185, 360, 335, 360, "HTTPS", GREEN, step=2, label_dy=-24),
        arrow(345, 350, 535, 295, "", GREEN, step=3),
        arrow(590, 358, 590, 398, "", PURPLE, step=4, label_dx=44, label_dy=0),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_26_tls_handshake():
    """Step 2: four short messages turn a plain connection into an encrypted one."""
    w, h = 900, 560
    parts = [
        user_box(150, 90, show_browser=False, show_mobile=True, label="App"),
        server_icon(750, 90, "FoodTown server"),
        '<line x1="150" y1="165" x2="150" y2="520" stroke="#94A3B8" stroke-width="2.5" stroke-dasharray="8 6"/>',
        '<line x1="750" y1="165" x2="750" y2="520" stroke="#94A3B8" stroke-width="2.5" stroke-dasharray="8 6"/>',
        arrow(150, 215, 745, 215, "Hello + my methods", BLUE, step=1, label_dy=-26),
        arrow(745, 305, 155, 305, "Certificate: I am foodtown.app", GREEN, dashed=True, step=2, label_dy=-26),
        arrow(150, 395, 745, 395, "Secret key, locked for you", PURPLE, step=3, label_dy=-26),
        arrow(150, 485, 745, 485, "Now everything is encrypted", SLATE, bidirectional=True, step=4, label_dy=-26),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h



# ------------------------------------------------ Step 5 (scaling out, load balancer)
def fig_27_scale_up_out():
    """Step 5: one bigger machine has a ceiling; many ordinary machines can keep growing."""
    w, h = 900, 560
    parts = [
        T(225, 50, "Scale up", 22, 700, "#B91C1C"),
        T(675, 50, "Scale out", 22, 700, GREEN),
        '<line x1="450" y1="30" x2="450" y2="520" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        f'<g transform="translate(225,250) scale(1.9) translate(-225,-250)">{server_icon(225, 250, "", "")}</g>',
        T(225, 400, "One bigger machine", 18, 700, INK),
        pill(225, 450, 330, "A ceiling, and one failure stops all", "#FEE2E2", "#DC2626"),
        server_icon(560, 150, "Machine 1"),
        server_icon(790, 150, "Machine 2"),
        server_icon(560, 330, "Machine 3"),
        server_icon(790, 330, "Machine 4"),
        T(675, 435, "Many ordinary machines", 18, 700, INK),
        pill(675, 485, 270, "Add one more any time", "#DCFCE7", GREEN),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_28_load_balancer():
    """Step 5: customers see one address; the balancer hands each request to one of several servers."""
    w, h = 900, 560
    parts = [
        user_box(90, 280, show_browser=True, show_mobile=True, label="Customers"),
        tier_box(200, 190, 190, 180, "Own machine", label_pos="top"),
        B(295, 290, 150, 70, ["Load balancer", "program"], fill=SW, stroke=GREEN, size=16),
        server_icon(580, 110, "Backend 1"),
        server_icon(580, 280, "Backend 2"),
        server_icon(580, 450, "Backend 3"),
        db_icon(820, 280, "Database", "shared"),
        arrow(150, 280, 220, 280, "", BLUE, step=1),
        arrow(372, 270, 520, 130, "", GREEN, step=2),
        arrow(372, 290, 520, 290, "", GREEN),
        arrow(372, 310, 520, 440, "", GREEN),
        arrow(640, 130, 770, 250, "", PURPLE),
        arrow(640, 290, 765, 290, "", PURPLE),
        arrow(640, 440, 770, 320, "", PURPLE),
        T(110, 380, "One address", 15, 700, MUTED),
        T(450, 535, "Customers see one door; the work is shared behind it", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_29_health_check():
    """Step 5: the balancer spreads requests and skips a server that fails its health check."""
    w, h = 900, 560
    parts = [
        B(160, 280, 210, 90, ["Load balancer", "program"], fill=SW, stroke=GREEN, size=18),
        server_icon(620, 110, "Backend 1"),
        server_icon(620, 280, "Backend 2", "not answering"),
        server_icon(620, 450, "Backend 3"),
        arrow(265, 260, 560, 125, "Request 1", GREEN, step=1, label_dy=-26),
        arrow(265, 285, 555, 285, "Health check", "#DC2626", error_x=True, dashed=True, label_dy=-26),
        arrow(265, 305, 560, 440, "Request 2", GREEN, step=2, label_dy=26),
        pill(160, 380, 290, "Skips it until it answers again", "#FEF9C3", "#CA8A04"),
        pill(800, 280, 150, "Down", "#FEE2E2", "#DC2626"),
        T(450, 535, "Round robin takes turns; the health check removes a dead server", 16, 700, MUTED),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def fig_30_stateless():
    """Step 5: login memory kept inside one server breaks when servers share work; a shared store fixes it."""
    w, h = 900, 560
    parts = [
        T(225, 36, "Memory inside each server", 19, 700, "#B91C1C"),
        T(675, 36, "One shared store", 19, 700, GREEN),
        '<line x1="450" y1="20" x2="450" y2="540" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="8 6"/>',
        user_box(225, 120, show_browser=False, show_mobile=True, label="Sam"),
        server_icon(110, 330, "Server A"),
        server_icon(340, 330, "Server B"),
        arrow(205, 192, 125, 280, "", GREEN, step=1),
        arrow(245, 192, 325, 280, "", "#DC2626", error_x=True, step=2),
        pill(110, 440, 190, "Sam is logged in", "#DCFCE7", GREEN),
        pill(340, 440, 190, "Who is Sam?", "#FEE2E2", "#DC2626"),
        user_box(675, 120, show_browser=False, show_mobile=True, label="Sam"),
        server_icon(560, 300, "Server A"),
        server_icon(790, 300, "Server B"),
        arrow(655, 192, 575, 250, "", GREEN, step=1),
        arrow(695, 192, 775, 250, "", GREEN, step=2),
        cache_icon(675, 470, "Shared store", "Sam is logged in"),
        arrow(575, 360, 635, 430, "", PURPLE),
        arrow(775, 360, 715, 430, "", PURPLE),
    ]
    return wrap_svg("\n".join(parts), w, h, title=""), w, h


def main() -> None:
    specs = [
        ("sbs_09_login_scramble.png", fig_09_login_scramble()),
        ("sbs_10_role_grid.png", fig_10_role_grid()),
        ("sbs_11_two_gates.png", fig_11_two_gates()),
        ("sbs_12_scan_vs_index.png", fig_12_scan_vs_index()),
        ("sbs_13_cache_aside.png", fig_13_cache_aside()),
        ("sbs_14_speed_ladder.png", fig_14_speed_ladder()),
        ("sbs_15_programs_in_machine.png", fig_15_programs_in_machine()),
        ("sbs_16_dns_software.png", fig_16_dns_software()),
        ("sbs_17_firewall_rules.png", fig_17_firewall_rules()),
        ("sbs_18_certificate_file.png", fig_18_certificate_file()),
        ("sbs_19_hash_in_row.png", fig_19_hash_in_row()),
        ("sbs_20_token_text.png", fig_20_token_text()),
        ("sbs_21_index_on_disk.png", fig_21_index_on_disk()),
        ("sbs_22_one_machine.png", fig_22_one_machine()),
        ("sbs_23_order_journey.png", fig_23_order_journey()),
        ("sbs_24_before_after.png", fig_24_before_after()),
        ("sbs_25_request_path.png", fig_25_request_path()),
        ("sbs_26_tls_handshake.png", fig_26_tls_handshake()),
        ("sbs_27_scale_up_out.png", fig_27_scale_up_out()),
        ("sbs_28_load_balancer.png", fig_28_load_balancer()),
        ("sbs_29_health_check.png", fig_29_health_check()),
        ("sbs_30_stateless.png", fig_30_stateless()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
