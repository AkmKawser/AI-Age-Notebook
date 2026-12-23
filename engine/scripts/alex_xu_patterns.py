"""Composite diagram patterns in the Alex Xu book style, built on alex_xu_diagrams.py.

Each function returns an SVG fragment; put fragments inside ax.wrap_svg(). The written guide is
engine/diagram_style/ALEX_XU_STYLE.md and the picture of every shape is engine/diagram_style/gallery.png.
Run `python alex_xu_patterns.py` to redraw the gallery.
"""

from pathlib import Path

import alex_xu_diagrams as ax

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


def gallery(path: Path) -> None:
    """Draw one sample of every shape so the style can be checked by eye."""
    from playwright.sync_api import sync_playwright

    cells = [
        ("user box", ax.user_box(20, 40, 210, 100)), ("DNS", ax.dns_icon(130, 90)), ("CDN", ax.cdn_icon(130, 90)),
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
        ("dead region", area(20, 45, 100, 110, "DC1") + area(140, 45, 100, 110, "DC2", dead=True)),
    ]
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
        page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1.5)
        page.set_content("<body style='margin:0'>" + ax.wrap_svg("".join(body), w, h))
        page.screenshot(path=str(path))
        browser.close()


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "diagram_style" / "gallery.png"
    gallery(out)
    print(f"gallery written: {out}")
