"""Composite diagram patterns in the Alex Xu book style, built on alex_xu_diagrams.py.

Each function returns an SVG fragment; put fragments inside ax.wrap_svg(). The written guide is
engine/diagram_style/ALEX_XU_STYLE.md and the picture of every shape is engine/diagram_style/gallery.png.
Run `python alex_xu_patterns.py` to redraw the gallery.
"""

from pathlib import Path

import alex_xu_diagrams as ax
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

CYAN, BLUE, RED, GREEN, PURPLE = "#3FB0CE", "#2F6690", "#C62828", "#1E7B1E", "#7B2FBE"
HIGHLIGHT = "#0A84FF"
SERVER_GREEN = "#7BB33A"


def box(cx, cy, label, w=130, h=40, current=False, color=CYAN):
    """The book's ordinary component: white, thin cyan edge. current=True is the highlighted stage (solid blue)."""
    fill, ink = (HIGHLIGHT, "#FFFFFF") if current else ("#FFFFFF", "#111111")
    lines = label.split("\n")
    text = "".join(ax._text(cx, cy + 4.5 + (i - (len(lines) - 1) / 2) * 16, s, 13.5, ink) for i, s in enumerate(lines))
    return (f'<g><rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="8" fill="{fill}" '
            f'stroke="{color}" stroke-width="1.6"/>{text}</g>')


def pipeline(x, cy, stages, current=None, gap=160):
    """A row of stages; the same figure is repeated with one stage highlighted each time it is explained."""
    out = []
    for i, name in enumerate(stages):
        cx = x + i * gap
        out.append(box(cx, cy, name, w=128, h=46, current=(i == current)))
        if i:
            out.append(ax.arrow(cx - gap + 64, cy, cx - 64, cy, color=BLUE))
    return "".join(out)


def tinted(svg, color):
    """Recolour a server icon: the book uses purple for chat servers and orange for upload modules."""
    return svg.replace(SERVER_GREEN, color)


def area(x, y, w, h, label="", dead=False):
    """Data centre or region: pale grey, dashed cyan edge. dead=True fades it (outage)."""
    return (f'<g opacity="{0.35 if dead else 1}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#E9EBEC" '
            f'stroke="{CYAN}" stroke-width="1.4" stroke-dasharray="6 5"/>'
            f'{ax._text(x + 16, y + 22, label, 13, anchor="start")}</g>')


def mark(cx, cy, ok=True, r=8):
    """Green tick or red cross beside an allowed or rejected step."""
    d = (f"M{cx - r},{cy} L{cx - r / 3},{cy + r * .7} L{cx + r},{cy - r * .7}" if ok else
         f"M{cx - r},{cy - r} L{cx + r},{cy + r} M{cx + r},{cy - r} L{cx - r},{cy + r}")
    return f'<path d="{d}" fill="none" stroke="{GREEN if ok else RED}" stroke-width="3.5" stroke-linecap="round"/>'


def actor(cx, cy, label):
    """Stick figure, used for two users changing the same thing."""
    return (f'<g stroke="#111111" stroke-width="1.4" fill="none"><circle cx="{cx}" cy="{cy - 20}" r="7"/>'
            f'<path d="M{cx},{cy - 13} V{cy + 6} M{cx - 11},{cy - 6} H{cx + 11} M{cx},{cy + 6} L{cx - 9},{cy + 20} '
            f'M{cx},{cy + 6} L{cx + 9},{cy + 20}"/></g>{ax._text(cx, cy + 36, label, 13)}')


def bit_fields(x, y, fields):
    """Binary layout with one colour per field, a bracket and the field name under it."""
    colors = ["#111111", GREEN, "#C2185B", "#C9B400", "#1531C9"]
    out, cx = [], x
    for i, (name, bits) in enumerate(fields):
        w = max(len(bits) * 8.6, len(name) * 7.4) + 8
        c = colors[i % len(colors)]
        out.append(f'<text x="{cx + w / 2}" y="{y}" text-anchor="middle" font-family="Consolas, monospace" '
                   f'font-size="14" font-weight="700" fill="{c}">{bits}</text>'
                   f'<path d="M{cx + 3},{y + 8} v6 h{w - 6} v-6" fill="none" stroke="{BLUE}" stroke-width="1.2"/>'
                   + ax._text(cx + w / 2, y + 32, name, 12))
        cx += w
    return "".join(out)


def activation_sequence(x, y, actors, messages, gap=170, step_h=38):
    """Sequence diagram: boxed actors, dashed lifelines, thin activation bars, numbered messages.

    messages: (from_index, to_index, text, is_reply)
    """
    height = 50 + step_h * len(messages)
    out, pos = [], {i: x + i * gap for i in range(len(actors))}
    for i, name in enumerate(actors):
        out.append(f'<line x1="{pos[i]}" y1="{y + 20}" x2="{pos[i]}" y2="{y + height}" stroke="#555555" '
                   f'stroke-width="1" stroke-dasharray="4 4"/>' + box(pos[i], y, name, w=120, h=36, color="#333333"))
    for n, (a, b, text, reply) in enumerate(messages, 1):
        my = y + 50 + (n - 1) * step_h
        for k in (a, b):
            out.append(f'<rect x="{pos[k] - 4}" y="{my - 8}" width="8" height="16" fill="#FFFFFF" stroke="#333333"/>')
        sign = 1 if pos[b] > pos[a] else -1
        out.append(ax.arrow(pos[a] + 4 * sign, my, pos[b] - 4 * sign, my, label=f"{n}. {text}",
                            color="#333333", dashed=reply, label_dy=-10))
    return "".join(out)


def versus(x, y, w, h, left_title, right_title):
    """Frame of a side-by-side comparison; draw the two pictures inside each half."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="28" fill="none" stroke="{CYAN}" stroke-dasharray="6 5"/>'
            f'{ax._text(x + w * .22, y + 28, left_title, 15, "#1565C0", weight=700)}'
            f'{ax._text(x + w * .76, y + 28, right_title, 15, "#1565C0", weight=700)}'
            f'{ax._text(x + w * .47, y + h / 2, "vs", 16, weight=700)}')


# ---------------------------------------------------------------- flat icons (same style as the book's)
# Every icon is centred on (0, 0), about 56 wide and 52 high, one solid colour with white details.
# The caller writes the name below or beside it.
_B, _G, _INK, _CY = "#2E6DA4", "#7BB33A", "#111111", "#3FB0CE"


def _w(d, sw=2.6, color="#FFFFFF"):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def _r(x, y, w, h, fill=_B, rx=4, stroke="none", sw=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def _c(cx, cy, r, fill="#FFFFFF", stroke="none", sw=0):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def _cloud(fill):
    return f'<path d="M-20,18 a13,13 0 0 1 -2,-26 a17,17 0 0 1 31,-8 a13,13 0 0 1 18,10 a12,12 0 0 1 -4,24 Z" fill="{fill}"/>'


def _page():
    return f'<path d="M-18,-26 H8 L20,-14 V26 H-18 Z" fill="{_B}"/><path d="M8,-26 V-14 H20 Z" fill="#A9C4E8"/>'


def _lock():
    return (_w("M-12,-4 V-13 a12,12 0 0 1 24,0 V-4", 5.5, _B) + _r(-20, -5, 40, 31)
            + _c(0, 8, 4.5) + _w("M0,9 V17", 3))


ICONS = {
    "router": _c(0, 0, 27, _B) + _w("M-15,0 H-4 M-9,-5 L-4,0 L-9,5 M15,0 H4 M9,-5 L4,0 L9,5 "
                                    "M0,-4 V-16 M-5,-11 L0,-16 L5,-11 M0,4 V16 M-5,11 L0,16 L5,11"),
    "switch": _r(-28, -18, 56, 36) + _w("M-17,-7 H16 M9,-13 L16,-7 L9,-1 M17,8 H-16 M-9,2 L-16,8 L-9,14"),
    "hub": _r(-28, -14, 56, 28) + "".join(_r(-21 + i * 12, -4, 7, 8, "#FFFFFF", 1) for i in range(4)),
    "firewall": _r(-27, -23, 54, 46) + _w("M-27,-8 H27 M-27,8 H27 M-9,-23 V-8 M11,-23 V-8 M0,-8 V8 M-18,-8 V8 "
                                          "M18,-8 V8 M-9,8 V23 M11,8 V23", 2),
    "cloud": _cloud("#7FD3F7"),
    "gateway": _r(-24, -24, 48, 50) + _w("M-11,26 V-4 a11,11 0 0 1 22,0 V26", 3) + _c(5, 9, 2.6),
    "laptop": _r(-22, -19, 44, 29, "none", 2, _INK, 2.6) + _w("M-30,17 H30", 4, _INK),
    "phone": _r(-14, -26, 28, 52, "none", 5, _INK, 2.6) + _w("M-5,-19 H5 M-2,19 H2", 2.4, _INK),
    "desktop": _r(-26, -23, 52, 34, "none", 3, _INK, 2.6) + _w("M0,11 V22 M-13,23 H13", 3, _INK),
    "person": _c(0, -16, 9, _B) + f'<path d="M-19,25 v-8 a19,19 0 0 1 38,0 v8 Z" fill="{_B}"/>',
    "wifi": _c(0, 16, 5, _B) + _w("M-10,5 Q0,-4 10,5 M-18,-5 Q0,-21 18,-5 M-26,-15 Q0,-38 26,-15", 4, _B),
    "cable": _w("M-14,0 C-4,-20 4,20 14,0", 4, _B) + _r(-29, -8, 15, 16) + _r(14, -8, 15, 16),
    "card": _r(-28, -17, 52, 32, _G, 3) + _r(-18, -9, 17, 15, "#FFFFFF", 1) + _w("M6,-8 H17 M6,0 H17", 2.4)
            + _w("M27,-22 V22", 4, _INK) + _w("M-20,19 V23 M-12,19 V23 M-4,19 V23 M4,19 V23", 3, _G),
    "chip": _r(-19, -19, 38, 38) + _r(-8, -8, 16, 16, "#FFFFFF", 2)
            + _w("".join(f"M{d},-26 V-20 M{d},20 V26 M-26,{d} H-20 M20,{d} H26 " for d in (-10, 0, 10)), 3, _B),
    "lock": _lock(),
    "key": _c(-13, 0, 13, "none", _B, 7) + _w("M0,0 H27 M18,0 V11 M27,0 V9", 6, _B),
    "certificate": _page() + _w("M-11,-13 H3 M-11,-4 H13 M-11,4 H1", 2.4) + _c(7, 14, 8, "#FFFFFF") + _c(7, 14, 4, _B),
    "document": _page() + _w("M-10,-12 H2 M-10,-2 H12 M-10,8 H12 M-10,17 H6", 2.6),
    "table": _r(-27, -22, 54, 44) + _w("M-27,-8 H27 M-27,7 H27 M-9,-8 V22 M9,-8 V22", 2),
    "packet": _r(-27, -18, 54, 36) + _w("M-25,-15 L0,4 L25,-15", 3),
    "clock": _c(0, 0, 26, _B) + _w("M0,-15 V0 L11,8", 3.6) + _c(0, 0, 3),
    "port": _r(-24, -24, 48, 48) + _c(-9, -3, 4.5) + _c(9, -3, 4.5) + _r(-5, 8, 10, 9, "#FFFFFF", 1),
    "app": _r(-28, -22, 56, 44, "#FFFFFF", 5, _B, 3) + _r(-28, -22, 56, 11, _B, 3)
           + _r(-20, -3, 17, 17, _B, 2) + _w("M3,0 H19 M3,7 H19 M3,13 H13", 2.4, _B),
    "code": _r(-28, -22, 56, 44) + _w("M-9,-9 L-18,0 L-9,9 M9,-9 L18,0 L9,9 M4,-12 L-4,12", 3),
    "gear": _w("".join(f"M0,0 L{x},{y} " for x, y in ((0, -26), (18, -18), (26, 0), (18, 18), (0, 26), (-18, 18),
                                                      (-26, 0), (-18, -18))), 8, _B) + _c(0, 0, 19, _B) + _c(0, 0, 7),
    "search": _c(-6, -6, 17, "#FFFFFF", _B, 6) + _w("M7,7 L23,23", 8, _B),
    "warning": '<path d="M0,-26 L28,23 H-28 Z" fill="#C62828"/>' + _w("M0,-8 V7", 4.6) + _c(0, 16, 3),
    "ok": _c(0, 0, 25, "#1E7B1E") + _w("M-12,1 L-4,9 L12,-8", 5),
    "chart": _r(-23, 2, 12, 22, _B, 1) + _r(-6, -10, 12, 34, _B, 1) + _r(11, -24, 12, 48, _B, 1)
             + _w("M-28,25 H28", 3, _INK),
    "building": _r(-19, -26, 38, 52, _B, 2) + "".join(_r(x, y, 8, 7, "#FFFFFF", 1) for x in (-12, 4)
                                                      for y in (-19, -7, 5)) + _r(-5, 16, 10, 10, "#FFFFFF", 1),
    "question": _c(0, 0, 25, _B) + _w("M-8,-8 a8,8 0 1 1 11,8 q-3,1.5 -3,6", 4.4) + _c(0, 15, 3),
    "retry": _w("M20,-6 A21,21 0 0 0 -18,-11 M-20,6 A21,21 0 0 0 18,11", 5.5, _B)
             + f'<path d="M-25,-17 L-22,0 L-6,-9 Z M25,17 L22,0 L6,9 Z" fill="{_B}"/>',
    "bits": _r(-28, -16, 56, 32)
            + '<text x="0" y="6" text-anchor="middle" font-family="Consolas, monospace" font-size="17" '
              'font-weight="700" fill="#FFFFFF">0110</text>',
    "layers": "".join(f'<path d="M0,{y - 10} L27,{y} L0,{y + 10} L-27,{y} Z" fill="{c}" stroke="#FFFFFF" '
                      f'stroke-width="1.5"/>' for y, c in ((12, "#1F4E79"), (0, _B), (-12, "#7FA8D9"))),
    "wave": _w("M-28,0 q7,-24 14,0 t14,0 t14,0 t14,0", 4, _B),
    "disk": _r(-25, -24, 50, 48) + _r(-13, -24, 26, 16, "#FFFFFF", 1) + _c(0, 10, 9),
}


# every icon ever saved is loaded back, so it can be reused even if its code above is removed (Rule 114)
for _f in sorted((Path(__file__).resolve().parents[1] / "diagram_style" / "icons").glob("*.svg")):
    ICONS.setdefault(_f.stem, _f.read_text(encoding="utf-8").split(">", 1)[1].rsplit("</svg>", 1)[0])


def icon(kind, cx, cy, scale=1.0):
    """One flat icon from ICONS, centred on (cx, cy)."""
    return f'<g class="ic" transform="translate({cx},{cy}) scale({scale})">{ICONS[kind]}</g>'


def rate_limiter_architecture():
    """The whole rate limiter: request path, shared counters, the refused answer and how a rule arrives."""
    def t(x, y, s, size=18, weight=700):
        return ax._text(x, y, s, size, weight=weight)

    def a(x1, y1, x2, y2, label="", step=None, dashed=False, at=None):
        out = ax.arrow(x1, y1, x2, y2, color="#2F6690", dashed=dashed)
        if label:
            x, y = at
            out += t(x, y, label, 16, 400)
        if step:
            out += ax.step_badge((x1 + x2) / 2, (y1 + y2) / 2, step, "#2F6690")
        return out

    out = icon("laptop", 70, 232) + icon("phone", 70, 284) + t(70, 196, "Clients")
    out += ax.load_balancer_icon(215, 258, "") + t(215, 312, "Load balancer", 16)
    out += ax.server_cluster_icon(420, 258, "") + t(278, 168, "50 API gateways") + t(278, 190, "leases, blocked list, rules", 15, 400)
    out += ax.cache_cluster_icon(420, 92, "") + t(575, 82, "Redis, 16 shards") + t(575, 104, "shared counters", 15, 400)
    out += ax.server_cluster_icon(720, 258, "") + t(720, 318, "Your services")
    out += icon("chart", 880, 110) + t(880, 162, "Metrics and alerts", 16)
    out += a(105, 258, 180, 258, step=1) + a(250, 258, 358, 258, step=2)
    out += a(420, 214, 420, 130, "take one token", 3, at=(492, 177))
    out += a(480, 258, 658, 258, "allowed", 4, at=(569, 242))
    out += ax.arrow(482, 222, 848, 116, color="#2F6690", dashed=True) + t(728, 182, "counts and logs", 16, 400)
    red = ax.COLORS["arrow_red"]
    out += ax.elbow_arrow([(355, 290), (335, 290), (335, 362), (70, 362), (70, 318)], color=red)
    out += t(200, 386, "429 too many requests, retry later", 16, 400)
    out += ax.mq_icon(420, 450, "") + t(420, 510, "Change messages", 16)
    out += ax.db_icon(610, 450, "") + t(610, 510, "PostgreSQL rules", 16)
    out += ax.server_icon(770, 450, "") + t(770, 510, "Admin API", 16)
    out += icon("person", 915, 450) + t(915, 510, "Engineer", 16)
    out += a(885, 450, 808, 450, dashed=True) + a(736, 450, 650, 450, dashed=True) + a(570, 450, 482, 450, dashed=True)
    out += a(420, 414, 420, 300, "new rules", dashed=True, at=(472, 360))
    return out


def move_rest_decide():
    """One request seen as data that moves, data that rests and a decision (the rate limiter's three jobs)."""
    def t(x, y, s, size=18, weight=700, color="#111111"):
        return ax._text(x, y, s, size, color, weight=weight)

    red = ax.COLORS["arrow_red"]
    out = icon("phone", 100, 230, 1.6) + t(100, 302, "Your app")
    out += ax.barrier_box(470, 230, h=170, label="Rate limiter")
    out += ax.server_cluster_icon(860, 230, "") + t(860, 302, "API server")
    out += ax.db_icon(470, 475, "") + t(605, 468, "Counter store") + t(605, 492, "how many so far", 16, 400)
    out += ax.arrow(150, 200, 436, 200, color="#2F6690") + ax.step_badge(185, 200, 1) + t(300, 186, "Move: a request", 17, 400)
    out += ax.arrow(470, 355, 470, 430, color="#2F6690") + ax.step_badge(445, 392, 2)
    out += t(330, 398, "Rest: read the count", 17, 400)
    out += ax.step_badge(470, 108, 3) + t(470, 84, "Decide: under the limit?", 17, 400)
    out += ax.arrow(504, 230, 802, 230, color="#2F6690") + ax.step_badge(540, 230, 4) + t(668, 214, "yes: move it on", 17, 400)
    out += ax.arrow(436, 262, 150, 262, color=red) + t(300, 286, "no: 429, try later", 17, 400)
    return out


def comparison_column(cx, top, width, height, icon_svg, heading, points):
    """One side of a comparison: dashed cyan group, icon, bold heading lines, then short point lines.

    heading is a list of lines; points is a list of lists of lines. icon_svg is centred at (cx, top + 44).
    """
    out = (f'<rect x="{cx - width / 2}" y="{top}" width="{width}" height="{height}" rx="22" fill="none" '
           f'stroke="{CYAN}" stroke-width="1.6" stroke-dasharray="7 5"/>') + icon_svg
    out += "".join(ax._text(cx, top + 94 + i * 23, s, 20, weight=700) for i, s in enumerate(heading))
    y = top + 102 + 23 * len(heading)
    for lines in points:
        for line in lines:
            out += ax._text(cx, y, line, 17)
            y += 22
        y += 8
    return out


def spokes(centre, spots, cut=82):
    """Thin lines of a centre-and-parts figure; each line stops short of both icons."""
    out = ""
    for x, y in spots:
        dx, dy = x - centre[0], y - centre[1]
        k = cut / max(1.0, (dx * dx + dy * dy) ** 0.5)
        out += (f'<line x1="{centre[0] + dx * k:.0f}" y1="{centre[1] + dy * k:.0f}" x2="{x - dx * k:.0f}" '
                f'y2="{y - dy * k:.0f}" stroke="{BLUE}" stroke-width="1.8"/>')
    return out


def arrow_head(x, y, dx, dy, color="#333333", s=9):
    """A solid head whose tip is at x, y and which points along dx, dy (left, right, up or down)."""
    if dx:
        pts = f"{x},{y} {x - dx * s * 1.6},{y - s} {x - dx * s * 1.6},{y + s}"
    else:
        pts = f"{x},{y} {x - s},{y - dy * s * 1.6} {x + s},{y - dy * s * 1.6}"
    return f'<polygon points="{pts}" fill="{color}"/>'


def step_circle(x, y, n, color="#0F8F7E"):
    """A filled circle with a step number."""
    return (f'<circle cx="{x}" cy="{y}" r="13" fill="{color}"/>'
            f'<text x="{x}" y="{y + 5.5}" font-size="15" font-weight="700" text-anchor="middle" fill="#FFFFFF">{n}</text>')


def small_rack(cx, top):
    """A small green server of four units, for a picture with little room."""
    return "".join(f'<rect x="{cx - 24}" y="{top + k * 17}" width="48" height="14" rx="3" fill="#7BB33A"/>'
                   f'<circle cx="{cx + 15}" cy="{top + 7 + k * 17}" r="2.6" fill="#FFFFFF"/>' for k in range(4))


def gallery(path: Path) -> None:
    """Draw one sample of every shape so the style can be checked by eye."""
    from playwright.sync_api import sync_playwright

    cells = [
        ("user box", ax.user_box(130, 100)), ("DNS", ax.dns_icon(130, 90)), ("CDN", ax.cdn_icon(130, 90)),
        ("load balancer", ax.load_balancer_icon(110, 90)), ("server", ax.server_icon(130, 90)),
        ("server group", ax.server_cluster_icon(130, 90)), ("tinted server", tinted(ax.server_icon(130, 90, "Chat server"), PURPLE)),
        ("database", ax.db_icon(130, 90)), ("NoSQL", ax.nosql_icon(130, 90)), ("DB group", ax.db_cluster_icon(130, 90)),
        ("cache", ax.cache_icon(130, 90)), ("cache group", ax.cache_cluster_icon(130, 90)), ("graph DB", ax.graph_db_icon(130, 90)),
        ("object storage", ax.bucket_icon(130, 90)), ("message queue", ax.mq_icon(130, 90)),
        ("component", box(130, 90, "Fanout Service")), ("current stage", box(130, 90, "Task workers", current=True)),
        ("gatekeeper bar", ax.barrier_box(130, 100, h=130)), ("middleware", ax.hex_node(130, 90, "Limiter")),
        ("decision", ax.flowchart_diamond(130, 90, "in DB?")), ("slot queue", ax.slot_queue(130, 90, 6, 3, "queue")),
        ("tokens", ax.token_stack(130, 90, 3, "tokens")), ("table card", ax.table_card(130, 45, "url", [("PK", "id"), ("", "longURL")], w=170)),
        ("tree node", ax.tree_node(130, 90, "be", filled=True)), ("tick and cross", mark(100, 90) + mark(160, 90, False)),
        ("users", actor(90, 80, "User 1") + actor(170, 80, "User 2")),
        ("solid arrow heads", arrow_head(80, 90, -1, 0) + arrow_head(180, 90, 1, 0) + arrow_head(130, 60, 0, -1) + arrow_head(130, 120, 0, 1)),
        ("step circle", step_circle(130, 90, 1)), ("small server", small_rack(130, 60)),
        ("dead region", area(20, 45, 100, 110, "DC1") + area(140, 45, 100, 110, "DC2", dead=True)),
    ] + [(f"icon: {k}", icon(k, 130, 95, 1.3)) for k in ICONS]
    wide = [
        ("pipeline with current stage", pipeline(90, 80, ["Preprocessor", "DAG scheduler", "Resource\nmanager", "Task workers"], 1)),
        ("activation sequence", activation_sequence(90, 55, ["Client", "API servers", "Metadata DB"],
                                                    [(0, 1, "get changes", False), (1, 2, "get changes", False), (2, 1, "return", True)])),
        ("bit fields", bit_fields(40, 90, [("sign", "0"), ("timestamp", "0010001010"), ("datacenter", "01010"),
                                           ("machine", "01100"), ("sequence", "000000000000")])),
        ("versus", versus(20, 30, 610, 180, "Vertical", "Horizontal") + ax.server_icon(150, 120, "") +
         ax.server_icon(440, 120, "") + ax.server_icon(530, 120, "")),
    ]
    body, cols, cw, ch = [], 5, 260, 200
    for i, (name, svg) in enumerate(cells):
        x, y = (i % cols) * cw, (i // cols) * ch
        body.append(f'<g transform="translate({x},{y})">{ax._text(130, 20, name, 12, "#888888")}{svg}</g>')
    top = ((len(cells) + cols - 1) // cols) * ch
    for i, (name, svg) in enumerate(wide):
        x, y = (i % 2) * 650, top + (i // 2) * 250
        body.append(f'<g transform="translate({x},{y})">{ax._text(325, 18, name, 12, "#888888")}{svg}</g>')
    w, h = cols * cw, top + 2 * 250
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=min(4.0, (24_000_000 / (w * h)) ** 0.5))
        page.set_content("<body style='margin:0'>" + ax.wrap_svg("".join(body), w, h))
        page.screenshot(path=str(path))
        trim(path)
        browser.close()


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "diagram_style" / "gallery.png"
    gallery(out)
    print(f"gallery written: {out}")
