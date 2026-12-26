"""Draws the one-page "Move, Rest, Decide" map: one request's path on top, the three jobs and their tools below.

Usage: python engine/scripts/draw_move_rest_decide_map.py
Writes engine/scripts/cache/alex_xu_diagrams/move_rest_decide_map.png for pasting into a note.
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

import alex_xu_diagrams as ax
import alex_xu_patterns as pat
from watch_diagram_overlap import approve, check, trim

OUT = Path(__file__).parent / "cache" / "alex_xu_diagrams" / "move_rest_decide_map.png"
W, H = 1200, 960
BLUE, GREEN, ORANGE, RED, INK, GREY = "#1D4ED8", "#15803D", "#C2410C", "#DC2626", "#0F172A", "#475569"


def t(x, y, s, size=18, color=INK, weight=700):
    return ax._text(x, y, s, size, color, weight=weight)


def pill(cx, cy, n, text, color, w):
    """A numbered coloured label for one step of the path."""
    return (f'<rect x="{cx - w / 2}" y="{cy - 19}" width="{w}" height="38" rx="19" fill="{color}"/>'
            f'<circle cx="{cx - w / 2 + 19}" cy="{cy}" r="13" fill="#FFFFFF"/>'
            + t(cx - w / 2 + 19, cy + 6, str(n), 17, color) + t(cx + 15, cy + 6, text, 17, "#FFFFFF"))


def fan_out(cx, cy):
    """One sender, three receivers."""
    out = "".join(f'<path d="M{cx - 16},{cy} L{cx + 17},{cy + d}" stroke="#2E6DA4" stroke-width="3.5"/>' for d in (-22, 0, 22))
    out += f'<circle cx="{cx - 19}" cy="{cy}" r="11" fill="#2E6DA4"/>'
    return out + "".join(f'<circle cx="{cx + 21}" cy="{cy + d}" r="8" fill="#2E6DA4"/>' for d in (-22, 0, 22))


def panel(x, color, tint, name, question, items):
    out = (f'<rect x="{x}" y="535" width="370" height="405" rx="20" fill="{tint}" stroke="{color}" stroke-width="2"/>'
           f'<path d="M{x},617 V555 q0,-20 20,-20 h330 q20,0 20,20 v62 z" fill="{color}"/>'
           + t(x + 185, 572, name, 30, "#FFFFFF", 800) + t(x + 185, 601, question, 17, "#FFFFFF", 400))
    for i, (icon, label) in enumerate(items):
        cx, cy = x + 100 + (i % 2) * 170, 690 + (i // 2) * 150
        out += f'<circle cx="{cx}" cy="{cy}" r="46" fill="#FFFFFF" stroke="{color}" stroke-width="1.5"/>'
        out += pat.icon(icon, cx, cy) if icon in pat.ICONS else icon
        out += t(cx, cy + 75, label, 17)
    return out


def request_path():
    out = f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>'
    out += t(600, 46, "A backend does three things with data", 34, INK, 800)
    out += t(600, 78, "It moves it, it rests it, and it decides about it", 19, GREY, 400)

    out += pat.icon("phone", 110, 215, 1.7) + t(110, 292, "Your app")
    out += ax.barrier_box(600, 215, h=150, label="")
    out += t(690, 160, "Rule check", 18)
    out += ax.server_cluster_icon(1070, 215, "") + t(1070, 292, "Your service")
    out += ax.db_icon(600, 420, "") + t(725, 415, "Stored data") + t(725, 438, "what we remember", 15, GREY, 400)

    out += ax.arrow(170, 190, 565, 190, color=BLUE) + pill(350, 156, 1, "Move: a request", BLUE, 215)
    out += ax.arrow(586, 302, 586, 375, color=GREEN) + ax.arrow(614, 375, 614, 302, color=GREEN)
    out += pill(435, 338, 2, "Rest: read, then save", GREEN, 250)
    out += pill(600, 114, 3, "Decide: allow or refuse?", ORANGE, 270)
    out += ax.arrow(636, 215, 1005, 215, color=BLUE) + pill(830, 181, 4, "yes: move it on", BLUE, 205)
    out += ax.arrow(565, 242, 170, 242, color=RED) + t(350, 272, "no: refuse, say why", 17, RED)

    return out


def columns():
    out = ""
    mq = ax.mq_icon(0, 0, "")
    at = lambda svg, x, y, s=0.8: f'<g transform="translate({x},{y}) scale({s})">{svg}</g>'
    out += panel(25, BLUE, "#EFF6FF", "MOVE", "How do two parties talk?", [
        ("app", "Request and response"), ("wifi", "Streaming"),
        (fan_out(125, 840), "Publish and subscribe"), (at(mq, 295, 840, 0.52), "Queue")])
    out += panel(415, GREEN, "#F0FDF4", "REST", "Where is it kept and found?", [
        (at(ax.db_icon(0, 0, ""), 515, 690), "Database"), ("search", "Index"),
        (at(ax.cache_icon(0, 0, ""), 515, 840), "Cache"), ("document", "File storage")])
    out += panel(805, ORANGE, "#FFF7ED", "DECIDE", "What should happen to it?", [
        ("clock", "Rate limit"), ("ok", "Input validation"),
        ("lock", "Login check"), ("building", "Business rule")])
    return out


def drawing():
    divider = '<line x1="40" y1="505" x2="1160" y2="505" stroke="#CBD5E1" stroke-width="2" stroke-dasharray="7 7"/>'
    return request_path() + divider + columns()


def main():
    body = drawing()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=3.2)
        page.set_content(f"<body style='margin:0'>{ax.wrap_svg(body, W, H)}</body>")
        found = check(page)
        page.screenshot(path=str(OUT))
        trim(OUT)
        browser.close()
    approve(found, OUT, "move_rest_decide_map")
    print(OUT)


if __name__ == "__main__":
    main()
