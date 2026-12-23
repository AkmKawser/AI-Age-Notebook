"""Networking diagram nodes drawn with the Alex Xu primitives only (universal rules, section 3.4).

node() picks the book icon that matches the label (user, server, database, DNS, load balancer,
cache, CDN, queue) and falls back to the book's service box. Layouts live in note_md.py.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import alex_xu_diagrams as ax  # noqa: E402

S = 1.4  # the library is drawn for a smaller canvas than these 1000 px diagrams

ICON_RULES = (
    (r"\b(dns|name server|name lookup|resolver)\b", "dns"),
    (r"\bload balancer\b", "lb"),
    (r"\b(database|replica)\b", "db"),
    (r"\bservers\b", "servers"),
    (r"\bserver\b", "server"),
    (r"\bcdn\b", "cdn"),
    (r"\bcache\b", "cache"),
    (r"\bmessage queue\b", "mq"),
    (r"^(user|users|person|you|client|browser|your laptop|laptop|phone|engineer)$", "user"),
    (r"^(web browser|mobile app)$", "user"),
)


def wrap(text, chars):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + len(word) + 1 > chars:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


def icon_kind(text):
    return next((kind for pattern, kind in ICON_RULES if re.search(pattern, text, re.I)), None)


def node(cx, cy, text, w=190, h=62, color="#0D9488", fill="#FFFFFF"):
    h = max(h, 74)
    kind = icon_kind(text) if h >= 96 and len(text) <= 22 else None
    if kind:
        s = min(1.25, h / 90)
        if kind == "user":
            phone = bool(re.search(r"phone|mobile", text, re.I))
            body, s = ax.user_box(0, 0, show_browser=not phone, show_mobile=phone, label=text), min(1.0, h / 118)
        elif kind == "dns":
            body = ax.dns_icon(0, -8, "DNS", text)
        else:
            draw = {"lb": ax.load_balancer_icon, "db": ax.db_icon, "servers": ax.server_cluster_icon,
                    "server": ax.server_icon, "cdn": ax.cdn_icon, "cache": ax.cache_icon, "mq": ax.mq_icon}[kind]
            body = draw(0, -10, text)
        return f'<g transform="translate({cx},{cy}) scale({s})">{body}</g>'
    lines = wrap(text, max(8, int((w / S - 12) / 7.6)))
    body = ax.service_box(0, 0, "\n".join(lines), w / S, max(h / S, 17 * len(lines) + 18), fill, color)
    return f'<g transform="translate({cx},{cy}) scale({S})">{body}</g>'


def badge(x, y, number, color):
    return f'<g transform="translate({x},{y}) scale(1.15)">{ax.step_badge(0, 0, number, color)}</g>'


def tools(cx, top, title, points, width):
    chars = int((width / S - 40) / 7.6)
    items = []
    for point in points:
        first, *rest = wrap(point, chars)
        items += [f"• {first}", *rest]
    height = 36 + len(items) * 24
    return f'<g transform="translate({cx},{top}) scale({S})">{ax.tools_box(0, height / 2, items, title)}</g>'


def tier(x, y, w, h):
    return ax.tier_box(x, y, w, h)
