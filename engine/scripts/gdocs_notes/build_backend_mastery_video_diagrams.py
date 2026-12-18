"""Alex Xu style diagrams for the note on the video "Become PRO at Backend and System Design".

Ten diagrams, 2x Retina PNGs, each sized so that it fits Rule 49 (<= 411 x 288 pt)
when placed 411 pt wide. Output goes to engine/scripts/cache/alex_xu_diagrams/.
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
    elbow_arrow,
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
RED = COLORS["arrow_red"]


def T(x, y, s, size=18, weight=700, fill=INK, anchor="middle"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family=\'{FONT}\' '
        f'font-size="{size}" font-weight="{weight}" fill="{fill}">{s}</text>'
    )


def LINES(x, y, lines, size=17, weight=700, fill=INK, gap=None, anchor="middle"):
    gap = gap or size + 6
    return "".join(
        T(x, y + i * gap, ln, size, weight, fill, anchor) for i, ln in enumerate(lines)
    )


def B(cx, cy, w, h, lines, fill="#FFFFFF", stroke=COLORS["service_stroke"], size=17, color=INK):
    if isinstance(lines, str):
        lines = [lines]
    gap = size + 5
    top = cy - (len(lines) - 1) * gap / 2 + size * 0.35
    return (
        f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="12" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2.4"/>'
        + LINES(cx, top, lines, size, 700, color, gap)
    )


def client(cx, cy, label="C", fill="#F0FDFA", stroke=COLORS["user_stroke"]):
    return (
        f'<circle cx="{cx}" cy="{cy}" r="19" fill="{fill}" stroke="{stroke}" stroke-width="2.4"/>'
        + T(cx, cy + 6, label, 16, 800, stroke)
    )


# ---------------------------------------------------------------- 1
def fig_01_everything_is_data():
    w, h = 1000, 440
    parts = [
        user_box(120, 235, show_browser=True, show_mobile=True, label="Client"),
        server_icon(500, 235, "Backend server", "validate + process"),
        db_icon(870, 235, "Database", "saves on disk"),
        arrow(205, 205, 425, 205, "Request = data", BLUE, step=1, label_dy=-18),
        arrow(425, 270, 205, 270, "Response = data", GREEN, step=4, label_dy=24),
        arrow(580, 205, 795, 205, "Save = data", PURPLE, step=3, label_dy=-18),
        arrow(795, 270, 580, 270, "Query back = data", SLATE, label_dy=24),
        T(500, 172, "2  Check and clean the data", 18, 700, MUTED),
        T(500, 395, "Same data, moving from place to place", 19, 700, INK),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Everything in a backend is data on the move"), w, h


# ---------------------------------------------------------------- 2
def fig_02_server_loop():
    w, h = 1000, 440
    parts = [
        tier_box(60, 70, 880, 310, "while (true)  :  the server never stops", label_pos="top"),
        B(220, 205, 230, 100, ["Wait and listen", "for a request"], fill="#F0FDFA"),
        B(500, 205, 230, 100, ["Handle it:", "validate, process, store"], fill="#EFF6FF", stroke=BLUE),
        B(780, 205, 230, 100, ["Send the", "response"], fill="#F0FDF4", stroke=GREEN),
        arrow(337, 205, 383, 205, "", BLUE),
        arrow(617, 205, 663, 205, "", BLUE),
        elbow_arrow(
            [(780, 255), (780, 330), (220, 330), (220, 255)],
            "then loop again",
            SLATE,
            label_pos=(500, 330),
        ),
        T(500, 412, "A server is a loop that keeps asking: has a request arrived?", 19, 700, INK),
    ]
    return wrap_svg("\n".join(parts), w, h, title="What a server really is"), w, h


# ---------------------------------------------------------------- 3
def fig_03_rate_limiter_counter():
    w, h = 1000, 440
    parts = [
        tier_box(40, 70, 920, 290, "Rate limiter = a counter per client, per second", label_pos="top"),
        T(500, 130, "Limit: 10 requests per second", 20, 800, INK),
    ]
    x0, gap = 100, 70
    for i in range(12):
        cx = x0 + i * gap
        if i < 10:
            parts.append(B(cx, 215, 54, 54, str(i + 1), fill="#DCFCE7", stroke=GREEN, size=18))
        else:
            parts.append(B(cx, 215, 54, 54, str(i + 1), fill="#FEE2E2", stroke=RED, size=18, color=RED))
    parts += [
        T(x0 + 4.5 * gap, 290, "Allowed: passed on to the server", 18, 700, GREEN),
        T(x0 + 10.5 * gap, 290, "Over the limit:", 18, 700, RED),
        T(x0 + 10.5 * gap, 314, "rejected", 18, 700, RED),
        T(500, 405, "The counter resets every second. Request 11 is turned away at the door.", 18, 700, INK),
    ]
    return wrap_svg("\n".join(parts), w, h, title="Rate limiting is just a counter"), w, h


# ---------------------------------------------------------------- 4
def _panel(ox, oy, title):
    return (
        f'<rect x="{ox}" y="{oy}" width="470" height="270" rx="14" fill="#F8FAFC" '
        f'stroke="{COLORS["tier_stroke"]}" stroke-width="2" stroke-dasharray="8 6"/>'
        + T(ox + 235, oy + 30, title, 18, 800, INK)
    )


def fig_04_barber_stages():
    w, h = 1000, 640
    p = []
    # stage 1
    ox, oy = 20, 60
    p += [_panel(ox, oy, "Stage 1: one barber, no waiting room")]
    p += [client(ox + 60, oy + 110, "C1"), client(ox + 60, oy + 160, "C2"), client(ox + 60, oy + 210, "C3")]
    p += [B(ox + 360, oy + 150, 150, 80, ["Server", "(busy)"], fill="#DCFCE7", stroke=COLORS["server_stroke"])]
    p += [arrow(ox + 82, oy + 110, ox + 285, oy + 135, "", BLUE)]
    p += [arrow(ox + 82, oy + 160, ox + 285, oy + 155, "", RED, error_x=True)]
    p += [arrow(ox + 82, oy + 210, ox + 285, oy + 175, "", RED, error_x=True)]
    p += [T(ox + 235, oy + 250, "Extra requests are dropped", 16, 700, RED)]
    # stage 2
    ox, oy = 510, 60
    p += [_panel(ox, oy, "Stage 2: a limit at the door")]
    p += [client(ox + 55, oy + 110, "C1"), client(ox + 55, oy + 160, "C2"), client(ox + 55, oy + 210, "C3")]
    p += [barrier_box(ox + 200, oy + 160, h=140, label="")]
    p += [T(ox + 200, oy + 250, "Rate limiter", 16, 700, INK)]
    p += [B(ox + 385, oy + 160, 120, 70, ["Server"], fill="#DCFCE7", stroke=COLORS["server_stroke"])]
    p += [arrow(ox + 78, oy + 110, ox + 188, oy + 125, "", BLUE)]
    p += [arrow(ox + 78, oy + 160, ox + 188, oy + 160, "", BLUE)]
    p += [arrow(ox + 78, oy + 210, ox + 188, oy + 195, "", RED, error_x=True)]
    p += [arrow(ox + 212, oy + 160, ox + 322, oy + 160, "", BLUE)]
    # stage 3
    ox, oy = 20, 350
    p += [_panel(ox, oy, "Stage 3: a waiting room (queue)")]
    p += [client(ox + 55, oy + 110, "C1"), client(ox + 55, oy + 160, "C2"), client(ox + 55, oy + 210, "C3")]
    for i in range(4):
        p.append(B(ox + 160 + i * 42, oy + 160, 38, 56, str(i + 1), fill="#F0FDFA", stroke=COLORS["mq_stroke"], size=15))
    p += [T(ox + 220, oy + 215, "Queue: first in, first out", 15, 700, COLORS["mq_stroke"])]
    p += [B(ox + 415, oy + 160, 90, 70, ["Server"], fill="#DCFCE7", stroke=COLORS["server_stroke"])]
    p += [arrow(ox + 78, oy + 110, ox + 124, oy + 145, "", BLUE)]
    p += [arrow(ox + 78, oy + 160, ox + 124, oy + 160, "", BLUE)]
    p += [arrow(ox + 78, oy + 210, ox + 124, oy + 175, "", BLUE)]
    p += [arrow(ox + 315, oy + 160, ox + 366, oy + 160, "", BLUE)]
    # stage 4
    ox, oy = 510, 350
    p += [_panel(ox, oy, "Stage 4: more barbers (servers)")]
    for i in range(4):
        p.append(B(ox + 60 + i * 40, oy + 150, 36, 56, str(i + 1), fill="#F0FDFA", stroke=COLORS["mq_stroke"], size=15))
    p += [T(ox + 112, oy + 205, "Queue", 15, 700, COLORS["mq_stroke"])]
    for j, yy in enumerate((105, 155, 205)):
        p.append(B(ox + 385, oy + yy, 110, 40, [f"Server {j + 1}"], fill="#DCFCE7", stroke=COLORS["server_stroke"], size=15))
        p.append(arrow(ox + 215, oy + 150, ox + 328, oy + yy, "", BLUE))
    p += [T(ox + 235, oy + 252, "Three requests handled at the same time", 16, 700, GREEN)]
    return wrap_svg("\n".join(p), w, h, title="The barber shop story: how a server system grows"), w, h


# ---------------------------------------------------------------- 5
def fig_05_route_changes():
    w, h = 1000, 560
    p = [
        tier_box(30, 60, 940, 150, "Before: data goes straight to the server", label_pos="top"),
        user_box(110, 140, show_browser=True, show_mobile=False, label="Client"),
        B(420, 140, 150, 70, ["Server"], fill="#DCFCE7", stroke=COLORS["server_stroke"]),
        B(800, 140, 150, 70, ["Database"], fill="#EFF6FF", stroke=BLUE),
        arrow(165, 140, 342, 140, "", BLUE),
        arrow(498, 140, 722, 140, "", BLUE),
        tier_box(30, 245, 940, 290, "After: the data takes a longer route", label_pos="top"),
        user_box(110, 380, show_browser=True, show_mobile=False, label="Client"),
        B(255, 380, 28, 130, [], fill="#F8FAFC", stroke=INK),
        T(255, 468, "Rate limiter", 15, 700, INK),
    ]
    for i in range(4):
        p.append(B(380 + i * 38, 380, 34, 56, str(i + 1), fill="#F0FDFA", stroke=COLORS["mq_stroke"], size=14))
    p.append(T(418, 432, "Queue", 15, 700, COLORS["mq_stroke"]))
    for j, yy in enumerate((320, 380, 440)):
        p.append(B(640, yy, 120, 44, [f"Server {j + 1}"], fill="#DCFCE7", stroke=COLORS["server_stroke"], size=15))
        p.append(arrow(540, 380, 578, yy, "", BLUE))
        p.append(arrow(702, yy, 808, yy, "", BLUE))
    p += [
        B(870, 380, 120, 170, ["Database"], fill="#EFF6FF", stroke=BLUE, size=16),
        arrow(165, 380, 238, 380, "", BLUE),
        arrow(272, 380, 355, 380, "", BLUE),
        T(500, 520, "The data is the same. Only its route changed.", 18, 700, INK),
    ]
    return wrap_svg("\n".join(p), w, h, title="Same data, different route"), w, h


# ---------------------------------------------------------------- 6
def fig_06_phone_book():
    w, h = 1000, 560
    names = ["Ravi", "Piyush", "Sam", "Anu", "Zoya", "Kiran", "Meera", "Dev"]
    p = [
        tier_box(30, 60, 940, 215, "Unsorted: look at page after page", label_pos="top"),
    ]
    for i, n in enumerate(names):
        x = 100 + i * 108
        p.append(B(x, 160, 90, 76, [f"Page {i + 1}", n], fill="#FFFFFF", stroke=SLATE, size=15))
    p += [
        arrow(100, 238, 860, 238, "scan every page until you find Piyush", RED, label_dy=-14),
        T(500, 266, "Best case: page 1. Worst case: the last page (1000 pages).", 17, 700, MUTED),
        tier_box(30, 295, 940, 250, "Sorted by name: open the middle, then jump", label_pos="top"),
    ]
    ranges = ["A-C", "D-F", "G-I", "J-L", "M-O", "P-R", "S-U", "V-Z"]
    for i, r in enumerate(ranges):
        x = 100 + i * 108
        hit = i == 5
        mid = i == 4
        fill = "#DCFCE7" if hit else ("#FEF9C3" if mid else "#FFFFFF")
        stroke = GREEN if hit else (COLORS["arrow_purple"] if mid else SLATE)
        p.append(B(x, 400, 90, 76, [f"Page {i + 1}", r], fill=fill, stroke=stroke, size=15))
    p += [
        T(532, 352, "1  open the middle page (M-O)", 17, 800, PURPLE),
        elbow_arrow([(532, 448), (532, 474), (640, 474), (640, 448)], "", BLUE),
        T(500, 508, "2  P comes after O, so go forward one page and scan it", 17, 700, BLUE),
        T(500, 534, "1000 pages become 1 or 2 pages to look at (binary search idea)", 17, 700, GREEN),
    ]
    return wrap_svg("\n".join(p), w, h, title="The telephone directory: structure makes search fast"), w, h


# ---------------------------------------------------------------- 7
def fig_07_index_choice():
    w, h = 1000, 520
    rows = [
        (125, ["Find Piyush's number"], ["Index sorted by NAME"], ["Fast:", "jump straight to Piyush"], GREEN, "#DCFCE7"),
        (265, ["Who owns 98xxx?", "(like Truecaller)"], ["Index sorted by NUMBER"], ["Fast:", "jump straight to the number"], GREEN, "#DCFCE7"),
        (405, ["Find Piyush's number"], ["Only an index sorted", "by NUMBER exists"], ["Useless:", "you still scan everything"], RED, "#FEE2E2"),
    ]
    p = []
    for cy, q, idx, res, col, fill in rows:
        p.append(B(150, cy, 280, 80, q if isinstance(q, list) else [q], fill="#FFFFFF", stroke=SLATE, size=16))
        p.append(arrow(292, cy, 352, cy, "", BLUE))
        p.append(B(500, cy, 290, 80, idx if isinstance(idx, list) else [idx], fill="#FAF5FF", stroke=COLORS["tools_stroke"], size=16))
        p.append(arrow(647, cy, 707, cy, "", BLUE, error_x=(col == RED)))
        p.append(B(850, cy, 280, 80, res, fill=fill, stroke=col, size=15, color=INK))
    p.append(T(500, 482, "An index only helps the question it is sorted for. Build one per question you ask.", 17, 700, INK))
    return wrap_svg("\n".join(p), w, h, title="Pick the index to match the question"), w, h


# ---------------------------------------------------------------- 8
def _axes(ox, oy, w=285, h=210, label=""):
    return (
        f'<line x1="{ox}" y1="{oy + h}" x2="{ox + w}" y2="{oy + h}" stroke="{INK}" stroke-width="2"/>'
        f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy + h}" stroke="{INK}" stroke-width="2"/>'
        + T(ox - 6, oy + 4, "traffic", 13, 600, MUTED, "end")
        + T(ox + w - 2, oy + h + 22, "time", 13, 600, MUTED, "end")
    )


def _curve(points, color):
    pts = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3.2" stroke-linejoin="round"/>'


def fig_08_traffic_patterns():
    w, h = 1000, 470
    p = []
    # YouTube
    ox, oy = 70, 110
    p += [T(ox + 140, 80, "YouTube", 20, 800, INK), _axes(ox, oy)]
    yt = [(0, 190), (40, 185), (70, 120), (85, 190), (140, 180), (165, 60), (180, 185), (230, 175), (255, 150), (275, 190)]
    p += [_curve([(ox + x, oy + y) for x, y in yt], RED)]
    p += [T(ox + 70, oy + 100, "?", 22, 800, RED), T(ox + 165, oy + 45, "?", 22, 800, RED)]
    p += [LINES(ox + 140, 372, ["Spikes at unknown times:", "any creator, any event"], 16, 700, RED, 21)]
    # Netflix
    ox = 380
    p += [T(ox + 140, 80, "Netflix", 20, 800, INK), _axes(ox, oy)]
    nf = [(0, 175), (80, 175), (110, 175), (118, 40), (150, 80), (190, 125), (230, 160), (275, 175)]
    p += [_curve([(ox + x, oy + y) for x, y in nf], BLUE)]
    p += [f'<line x1="{ox + 114}" y1="{oy}" x2="{ox + 114}" y2="{oy + 210}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="6 5"/>']
    p += [T(ox + 114, oy - 8, "release time is known", 13, 700, MUTED)]
    p += [LINES(ox + 140, 372, ["Planned spike, then it fades:", "warm up servers and caches first"], 16, 700, BLUE, 21)]
    # Hotstar
    ox = 690
    p += [T(ox + 140, 80, "Hotstar", 20, 800, INK), _axes(ox, oy)]
    hs = [(0, 180), (60, 180), (85, 70), (110, 40), (130, 85), (150, 35), (170, 120), (185, 170), (200, 60), (225, 30), (245, 90), (260, 185), (280, 185)]
    p += [_curve([(ox + x, oy + y) for x, y in hs], GREEN)]
    p += [f'<rect x="{ox + 80}" y="{oy}" width="180" height="210" fill="{GREEN}" opacity="0.07"/>']
    p += [T(ox + 170, oy - 8, "live match: 4 to 5 hours", 13, 700, MUTED)]
    p += [T(ox + 185, oy + 200, "rain", 13, 700, MUTED)]
    p += [LINES(ox + 140, 372, ["Known window, unknown size:", "wickets and rain move the curve"], 16, 700, GREEN, 21)]
    p += [T(500, 440, "All three stream video, yet each needs a different design.", 19, 700, INK)]
    return wrap_svg("\n".join(p), w, h, title="Same kind of product, different traffic"), w, h


# ---------------------------------------------------------------- 9
def fig_09_learning_loop():
    w, h = 1000, 520
    p = [
        B(150, 130, 240, 80, ["Build something", "small"], fill="#F0FDFA", stroke=COLORS["user_stroke"]),
        B(430, 130, 240, 80, ["Users and data", "grow"], fill="#EFF6FF", stroke=BLUE),
        B(430, 350, 240, 80, ["Something breaks:", "a bottleneck"], fill="#FEE2E2", stroke=RED),
        B(150, 350, 240, 80, ["Fix it with an idea", "you have learned"], fill="#DCFCE7", stroke=GREEN),
        arrow(272, 130, 308, 130, "", SLATE),
        arrow(430, 172, 430, 308, "", SLATE),
        arrow(308, 350, 272, 350, "", SLATE),
        arrow(150, 308, 150, 172, "", SLATE),
        T(290, 245, "repeat", 18, 800, MUTED),
        T(290, 268, "again and again", 16, 700, MUTED),
    ]
    rows = [
        (140, ["One server is the bottleneck", "add more servers (scale out)"]),
        (250, ["The database is the bottleneck", "shard it; add read replicas for analytics"]),
        (360, ["Services are tied together", "use events: pub/sub, event-driven, CQRS"]),
    ]
    for cy, ls in rows:
        p.append(B(790, cy, 340, 90, ls, fill="#FFFFFF", stroke=SLATE, size=15))
    p += [T(790, 78, "What breaks, and what you add", 17, 800, INK)]
    p += [T(500, 470, "Your system tells you WHEN. What you read tells you WHAT. Your budget tells you HOW.", 17, 700, INK)]
    return wrap_svg("\n".join(p), w, h, title="Learn by building, breaking and fixing"), w, h


# ---------------------------------------------------------------- 10
def fig_10_summary_map():
    w, h = 1000, 560
    c = (500, 280)
    nodes = [
        (170, 130, ["1  Everything is data", "know how it moves"], BLUE),
        (830, 130, ["2  Learn database design", "structure and indexes"], PURPLE),
        (170, 430, ["3  Do not memorise", "system design"], RED),
        (830, 430, ["4  Take inspiration,", "then fit your own case"], COLORS["user_stroke"]),
        (500, 495, ["5  Learn by building", "and breaking"], GREEN),
    ]
    p = [
        f'<ellipse cx="{c[0]}" cy="{c[1]}" rx="150" ry="62" fill="#F8FAFC" stroke="{INK}" stroke-width="2.6"/>',
        LINES(c[0], c[1] - 6, ["Become strong at", "backend and system design"], 18, 800, INK, 24),
    ]
    for x, y, ls, col in nodes:
        p.append(B(x, y, 290, 76, ls, fill="#FFFFFF", stroke=col, size=16))
    p += [
        arrow(400, 250, 300, 160, "", SLATE),
        arrow(600, 250, 700, 160, "", SLATE),
        arrow(400, 312, 300, 400, "", SLATE),
        arrow(600, 312, 700, 400, "", SLATE),
        arrow(500, 342, 500, 455, "", SLATE),
    ]
    return wrap_svg("\n".join(p), w, h, title="The five points of the video"), w, h


def main() -> None:
    specs = [
        ("vid_01_everything_is_data.png", fig_01_everything_is_data()),
        ("vid_02_server_loop.png", fig_02_server_loop()),
        ("vid_03_rate_limiter_counter.png", fig_03_rate_limiter_counter()),
        ("vid_04_barber_stages.png", fig_04_barber_stages()),
        ("vid_05_route_changes.png", fig_05_route_changes()),
        ("vid_06_phone_book.png", fig_06_phone_book()),
        ("vid_07_index_choice.png", fig_07_index_choice()),
        ("vid_08_traffic_patterns.png", fig_08_traffic_patterns()),
        ("vid_09_learning_loop.png", fig_09_learning_loop()),
        ("vid_10_summary_map.png", fig_10_summary_map()),
    ]
    asyncio.run(render_alex_xu_specs(specs, OUT_DIR))


if __name__ == "__main__":
    main()
