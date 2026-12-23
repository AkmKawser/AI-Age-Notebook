import asyncio
import math
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

FONT = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'

PALETTE = {
    "amber":   {"fill": "#FEF3C7", "stroke": "#B45309"},
    "teal":    {"fill": "#CCFBF1", "stroke": "#0F766E"},
    "blue":    {"fill": "#DBEAFE", "stroke": "#1D4ED8"},
    "green":   {"fill": "#DCFCE7", "stroke": "#15803D"},
    "purple":  {"fill": "#F3E8FF", "stroke": "#7E22CE"},
    "crimson": {"fill": "#FFE4E6", "stroke": "#BE123C"},
    "slate":   {"fill": "#F1F5F9", "stroke": "#475569"},
}


def _icon_svg(name: str, cx: float, cy: float, color: str) -> str:
    """Bold solid silhouette vector icons filling ~60% of a 144x144 squircle tile."""
    icons = {
        "person": f'''
          <circle cx="0" cy="-22" r="17" fill="{color}"/>
          <path d="M-32,34 C-32,4 32,4 32,34 Z" fill="{color}"/>''',
        "browser": f'''
          <rect x="-38" y="-28" width="76" height="56" rx="8" fill="none" stroke="{color}" stroke-width="6.5"/>
          <path d="M-38,-14 H38" stroke="{color}" stroke-width="6.5"/>
          <rect x="-38" y="-28" width="76" height="15" rx="6" fill="{color}"/>
          <circle cx="-26" cy="-20.5" r="3" fill="#FFFFFF"/>
          <circle cx="-15" cy="-20.5" r="3" fill="#FFFFFF"/>
          <circle cx="-4" cy="-20.5" r="3" fill="#FFFFFF"/>
          <rect x="-24" y="-3" width="32" height="7" rx="3" fill="{color}" opacity="0.55"/>''',
        "door": f'''
          <rect x="-22" y="-34" width="38" height="68" rx="3" fill="{color}"/>
          <circle cx="8" cy="2" r="4.5" fill="#FFFFFF"/>
          <rect x="10" y="-2" width="18" height="4.5" rx="2" fill="{color}"/>''',
        "gamepad": f'''
          <rect x="-38" y="-20" width="76" height="40" rx="20" fill="{color}"/>
          <rect x="-26" y="-4" width="18" height="8" rx="2" fill="#FFFFFF"/>
          <rect x="-21" y="-9" width="8" height="18" rx="2" fill="#FFFFFF"/>
          <circle cx="14" cy="-5" r="5" fill="#FFFFFF"/>
          <circle cx="25" cy="5" r="5" fill="#FFFFFF"/>''',
        "database": f'''
          <ellipse cx="0" cy="-24" rx="30" ry="11" fill="{color}"/>
          <path d="M-30,-20 V-6 C-30,1 30,1 30,-6 V-20 C30,-13 -30,-13 -30,-20 Z" fill="{color}"/>
          <path d="M-30,-2 V12 C-30,19 30,19 30,12 V-2 C30,5 -30,5 -30,-2 Z" fill="{color}"/>
          <path d="M-30,16 V26 C-30,33 30,33 30,26 V16 C30,23 -30,23 -30,16 Z" fill="{color}"/>''',
        "monitor": f'''
          <rect x="-36" y="-30" width="72" height="48" rx="6" fill="none" stroke="{color}" stroke-width="6.5"/>
          <rect x="-24" y="-18" width="26" height="6" rx="2" fill="{color}"/>
          <rect x="-24" y="-7" width="44" height="5" rx="2" fill="{color}" opacity="0.45"/>
          <rect x="-24" y="3" width="34" height="5" rx="2" fill="{color}" opacity="0.45"/>
          <rect x="-5" y="18" width="10" height="13" fill="{color}"/>
          <rect x="-22" y="28" width="44" height="6" rx="3" fill="{color}"/>''',
        "key": f'''
          <circle cx="-17" cy="0" r="18" fill="none" stroke="{color}" stroke-width="7.5"/>
          <rect x="0" y="-4" width="38" height="8" rx="3" fill="{color}"/>
          <rect x="18" y="2" width="7" height="14" rx="2" fill="{color}"/>
          <rect x="30" y="2" width="7" height="11" rx="2" fill="{color}"/>''',
        "shield": f'''
          <path d="M0,-36 L30,-24 V4 C30,22 0,36 0,36 C0,36 -30,22 -30,4 V-24 Z" fill="{color}"/>
          <path d="M-12,2 L-3,11 L15,-9" fill="none" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>''',
        "shield_x": f'''
          <path d="M0,-36 L30,-24 V4 C30,22 0,36 0,36 C0,36 -30,22 -30,4 V-24 Z" fill="{color}"/>
          <path d="M-11,-9 L11,13 M11,-9 L-11,13" fill="none" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round"/>''',
        "lock": f'''
          <path d="M-17,-6 V-18 A17,17 0 0,1 17,-18 V-6" fill="none" stroke="{color}" stroke-width="7.5"/>
          <rect x="-27" y="-6" width="54" height="40" rx="8" fill="{color}"/>
          <circle cx="0" cy="11" r="5.5" fill="#FFFFFF"/>
          <rect x="-2.5" y="13" width="5" height="11" rx="2" fill="#FFFFFF"/>''',
        "idcard": f'''
          <rect x="-38" y="-26" width="76" height="52" rx="8" fill="{color}"/>
          <circle cx="-16" cy="-5" r="9" fill="#FFFFFF"/>
          <path d="M-29,17 C-29,6 -3,6 -3,17 Z" fill="#FFFFFF"/>
          <rect x="4" y="-11" width="24" height="6" rx="2" fill="#FFFFFF"/>
          <rect x="4" y="1" width="24" height="6" rx="2" fill="#FFFFFF" opacity="0.75"/>
          <rect x="4" y="12" width="16" height="5" rx="2" fill="#FFFFFF" opacity="0.55"/>''',
        "face": f'''
          <path d="M-30,-16 V-28 H-18 M18,-28 H30 V-16 M-30,16 V28 H-18 M18,28 H30 V16" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="-11" cy="-6" r="4.5" fill="{color}"/>
          <circle cx="11" cy="-6" r="4.5" fill="{color}"/>
          <path d="M-12,11 Q0,21 12,11" fill="none" stroke="{color}" stroke-width="5.5" stroke-linecap="round"/>''',
        "phone": f'''
          <rect x="-22" y="-36" width="44" height="72" rx="8" fill="none" stroke="{color}" stroke-width="6.5"/>
          <rect x="-15" y="-24" width="30" height="42" rx="2" fill="{color}" opacity="0.18"/>
          <circle cx="0" cy="27" r="3.8" fill="{color}"/>''',
        "server": f'''
          <rect x="-34" y="-30" width="68" height="24" rx="6" fill="{color}"/>
          <rect x="-34" y="4" width="68" height="24" rx="6" fill="{color}"/>
          <circle cx="-20" cy="-18" r="4.5" fill="#FFFFFF"/>
          <circle cx="-20" cy="16" r="4.5" fill="#FFFFFF"/>
          <rect x="-6" y="-21" width="28" height="6" rx="2" fill="#FFFFFF" opacity="0.75"/>
          <rect x="-6" y="13" width="28" height="6" rx="2" fill="#FFFFFF" opacity="0.75"/>''',
        "bug": f'''
          <circle cx="0" cy="-24" r="10" fill="{color}"/>
          <ellipse cx="0" cy="4" rx="18" ry="22" fill="{color}"/>
          <line x1="0" y1="-15" x2="0" y2="25" stroke="#FFFFFF" stroke-width="3.5"/>
          <path d="M-17,-6 L-33,-16 M-18,4 L-35,4 M-17,14 L-33,24 M17,-6 L33,-16 M18,4 L35,4 M17,14 L33,24" stroke="{color}" stroke-width="5.5" stroke-linecap="round"/>''',
        "tangle": f'''
          <path d="M-28,6 C-34,-20 26,-26 26,0 C26,24 -24,28 -24,6 C-24,-10 18,-12 28,12" fill="none" stroke="{color}" stroke-width="7.5" stroke-linecap="round"/>''',
        "flask": f'''
          <path d="M-12,-32 H12 M-8,-32 V-10 L-30,24 C-32,28 -29,33 -24,33 H24 C29,33 32,28 30,24 L8,-10 V-32" fill="{color}" stroke="{color}" stroke-width="5" stroke-linejoin="round"/>
          <rect x="-15" y="-35" width="30" height="7" rx="3" fill="{color}"/>''',
        "tag": f'''
          <path d="M-28,-28 H2 L34,4 L4,34 L-28,2 Z" fill="{color}"/>
          <circle cx="-13" cy="-13" r="6" fill="#FFFFFF"/>''',
        "grid": f'''
          <rect x="-32" y="-26" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="-9" y="-26" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="14" y="-26" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="-32" y="-7" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="-9" y="-7" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="14" y="-7" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="-32" y="12" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="-9" y="12" width="19" height="14" rx="2.5" fill="{color}"/>
          <rect x="14" y="12" width="19" height="14" rx="2.5" fill="{color}"/>''',
        "clock": f'''
          <circle cx="0" cy="0" r="32" fill="{color}"/>
          <path d="M0,-18 V2 L14,10" fill="none" stroke="#FFFFFF" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round"/>''',
        "book": f'''
          <path d="M-32,-26 H-4 C2,-26 4,-20 4,-20 V26 C4,26 0,21 -8,21 H-32 Z" fill="{color}"/>
          <path d="M32,-26 H4 C-2,-26 -4,-20 -4,-20 V26 C-4,26 0,21 8,21 H32 Z" fill="{color}" opacity="0.82"/>
          <line x1="0" y1="-22" x2="0" y2="25" stroke="#FFFFFF" stroke-width="4"/>''',
        "cloud": f'''
          <path d="M-22,22 H24 A16,16 0 0,0 26,-10 A22,22 0 0,0 -16,-14 A18,18 0 0,0 -22,22 Z" fill="{color}"/>''',
        "warning": f'''
          <path d="M0,-34 L34,28 H-34 Z" fill="{color}" stroke="{color}" stroke-width="5" stroke-linejoin="round"/>
          <rect x="-3.5" y="-12" width="7" height="20" rx="3" fill="#FFFFFF"/>
          <circle cx="0" cy="17" r="4.5" fill="#FFFFFF"/>''',
        "mail": f'''
          <rect x="-36" y="-24" width="72" height="48" rx="7" fill="{color}"/>
          <path d="M-32,-20 L0,6 L32,-20" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>''',
        "fingerprint": f'''
          <path d="M-24,8 C-24,-18 24,-18 24,8" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round"/>
          <path d="M-14,18 C-14,-6 14,-6 14,14" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round"/>
          <path d="M-32,-2 C-32,-32 32,-32 32,-2" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round"/>
          <path d="M-3,26 C-3,4 4,4 4,22" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round"/>''',
        "globe": f'''
          <circle cx="0" cy="0" r="32" fill="none" stroke="{color}" stroke-width="6.5"/>
          <ellipse cx="0" cy="0" rx="14" ry="32" fill="none" stroke="{color}" stroke-width="5.5"/>
          <line x1="-32" y1="0" x2="32" y2="0" stroke="{color}" stroke-width="5.5"/>
          <path d="M-26,-16 H26 M-26,16 H26" stroke="{color}" stroke-width="4.5"/>''',
        "cert": f'''
          <rect x="-32" y="-30" width="64" height="46" rx="6" fill="{color}"/>
          <rect x="-20" y="-18" width="40" height="6" rx="2" fill="#FFFFFF"/>
          <rect x="-20" y="-6" width="26" height="5" rx="2" fill="#FFFFFF" opacity="0.75"/>
          <circle cx="16" cy="14" r="14" fill="{color}" stroke="#FFFFFF" stroke-width="4"/>
          <path d="M10,24 L10,36 L16,31 L22,36 L22,24" fill="{color}"/>''',
        "bot": f'''
          <line x1="0" y1="-34" x2="0" y2="-22" stroke="{color}" stroke-width="6" stroke-linecap="round"/>
          <circle cx="0" cy="-35" r="5" fill="{color}"/>
          <rect x="-32" y="-22" width="64" height="48" rx="12" fill="{color}"/>
          <circle cx="-13" cy="-2" r="6.5" fill="#FFFFFF"/>
          <circle cx="13" cy="-2" r="6.5" fill="#FFFFFF"/>
          <rect x="-14" y="12" width="28" height="5" rx="2.5" fill="#FFFFFF"/>''',
        "ticket": f'''
          <path d="M-36,-22 H36 V-8 A8,8 0 0,0 36,8 V22 H-36 V8 A8,8 0 0,0 -36,-8 Z" fill="{color}"/>
          <line x1="-8" y1="-16" x2="-8" y2="16" stroke="#FFFFFF" stroke-width="4" stroke-dasharray="5 5"/>
          <rect x="4" y="-8" width="20" height="5" rx="2" fill="#FFFFFF"/>
          <rect x="4" y="3" width="14" height="5" rx="2" fill="#FFFFFF" opacity="0.75"/>''',
    }
    body = icons.get(name, icons["shield"])
    return f'<g transform="translate({cx},{cy})">{body}</g>'


def tile(cx: float, cy: float, icon: str, color_key: str, title: str, subtitle: str = "", size: float = 136) -> str:
    pal = PALETTE.get(color_key, PALETTE["blue"])
    half = size / 2
    rx = size * 0.23
    title_y = cy + half + 32
    sub_svg = (
        f'<text x="{cx}" y="{title_y + 24}" text-anchor="middle" font-family=\'{FONT}\' font-size="18" fill="#334155">{subtitle}</text>'
        if subtitle else ""
    )
    return f'''<g>
      <rect x="{cx - half}" y="{cy - half}" width="{size}" height="{size}" rx="{rx}" fill="{pal['fill']}" stroke="{pal['stroke']}" stroke-width="4.2"/>
      {_icon_svg(icon, cx, cy, pal['stroke'])}
      <text x="{cx}" y="{title_y}" text-anchor="middle" font-family=\'{FONT}\' font-size="22" font-weight="700" fill="{pal['stroke']}">{title}</text>
      {sub_svg}
    </g>'''


def step_badge(x: float, y: float, num: int) -> str:
    return f'''<g>
      <circle cx="{x}" cy="{y}" r="16" fill="#1E293B"/>
      <text x="{x}" y="{y + 6}" text-anchor="middle" font-family=\'{FONT}\' font-size="16" font-weight="700" fill="#FFFFFF">{num}</text>
    </g>'''


def straight_arrow(x1: float, y1: float, x2: float, y2: float, label: str = "", step: int = 0, color: str = "#1E293B", dashed: bool = False, label_side: str = "below") -> str:
    mid = f"ah_{color[1:]}"
    da = 'stroke-dasharray="14 8"' if dashed else ""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    badge_svg = ""
    lbl_svg = ""
    is_vert = abs(x2 - x1) < 20
    if is_vert:
        if label_side == "left":
            if step:
                badge_svg = step_badge(mx + 28, my, step)
            if label:
                lbl_svg = f'<text x="{mx - 20}" y="{my + 6}" text-anchor="end" font-family=\'{FONT}\' font-size="18" fill="#1E293B">{label}</text>'
        else:
            if step:
                badge_svg = step_badge(mx - 28, my, step)
            if label:
                lbl_svg = f'<text x="{mx + 18}" y="{my + 6}" text-anchor="start" font-family=\'{FONT}\' font-size="18" fill="#1E293B">{label}</text>'
    else:
        if step:
            badge_svg = step_badge(mx, my - 30, step)
        if label:
            ly = my + (30 if label_side == "below" else -22)
            lbl_svg = f'<text x="{mx}" y="{ly}" text-anchor="middle" font-family=\'{FONT}\' font-size="18" fill="#1E293B" paint-order="stroke" stroke="#FFFFFF" stroke-width="9" stroke-linejoin="round">{label}</text>'
    return f'''<g>
      <defs><marker id="{mid}" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="14" refX="14" refY="7" orient="auto"><path d="M0,1 L16,7 L0,13 Z" fill="{color}"/></marker></defs>
      <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="4.2" {da} marker-end="url(#{mid})"/>
      {badge_svg}
      {lbl_svg}
    </g>'''


def curved_return_arrow(x_start: float, y_start: float, x_end: float, y_end: float, bulge_y: float, label: str = "", step: int = 0, color: str = "#1E293B") -> str:
    mid = f"ah_{color[1:]}"
    mx = (x_start + x_end) / 2
    path_d = f"M{x_start},{y_start} C{x_start},{bulge_y} {x_end},{bulge_y} {x_end},{y_end}"
    # Approximate midpoint y on cubic bezier with symmetric control points: 0.25*y0 + 0.75*bulge_y
    mid_y = 0.25 * ((y_start + y_end) / 2) + 0.75 * bulge_y
    lbl_svg = f'<text x="{mx}" y="{mid_y - 26}" text-anchor="middle" font-family=\'{FONT}\' font-size="18" fill="#1E293B">{label}</text>' if label else ""
    badge_svg = step_badge(mx, mid_y, step) if step else ""
    return f'''<g>
      <defs><marker id="{mid}" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="14" refX="14" refY="7" orient="auto"><path d="M0,1 L16,7 L0,13 Z" fill="{color}"/></marker></defs>
      <path d="{path_d}" fill="none" stroke="{color}" stroke-width="4.2" marker-end="url(#{mid})"/>
      {lbl_svg}
      {badge_svg}
    </g>'''


def wrap_svg(body: str, w: int, h: int) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="#FFFFFF"/>
  {body}
</svg>'''


# ==============================================================================
# 5 CANONICAL CLAUDE ICON-TILE ARCHETYPES
# ==============================================================================

def arch_linear(nodes, edge_labels=None, return_loop=None, numbered=True):
    """3 or 4 icon tiles in one crisp row, optional curved return arrow underneath (like mvc_concept & mvvm_analogy)."""
    n = len(nodes)
    w = 1024
    h = 468 if return_loop else 325
    xs = [150, 512, 874] if n == 3 else [118, 380, 644, 906]
    cy = 148
    parts = []
    for i, nd in enumerate(nodes):
        parts.append(tile(xs[i], cy, nd[0], nd[1], nd[2], nd[3] if len(nd) > 3 else ""))
    edge_labels = edge_labels or [""] * (n - 1)
    for i in range(n - 1):
        x1 = xs[i] + 78
        x2 = xs[i + 1] - 80
        parts.append(straight_arrow(x1, cy, x2, cy, label=edge_labels[i], step=(i + 1 if numbered else 0)))
    if return_loop:
        ret_lbl, ret_step = return_loop
        parts.append(curved_return_arrow(xs[-1] - 10, cy + 150, xs[0] + 10, cy + 150, bulge_y=444, label=ret_lbl, step=ret_step))
    return wrap_svg("\n".join(parts), w, h), w, h


def arch_fanout(left_node, right_nodes, edge_labels=None, problem=False):
    """1 tile on left fanning out to 2 or 3 stacked tiles on right (like mvc_story & mvc_parts)."""
    n = len(right_nodes)
    w = 1024
    if n == 2:
        h = 540
        ys = [135, 385]
        ly = 260
    else:
        h = 710
        ys = [120, 345, 570]
        ly = 345
    lx, rx = 185, 830
    color = "#BE123C" if problem else "#1E293B"
    parts = [tile(lx, ly, left_node[0], left_node[1], left_node[2], left_node[3] if len(left_node) > 3 else "")]
    edge_labels = edge_labels or [""] * n
    for i, nd in enumerate(right_nodes):
        parts.append(tile(rx, ys[i], nd[0], nd[1], nd[2], nd[3] if len(nd) > 3 else ""))
        dy_off = (i - (n - 1) / 2) * 24
        parts.append(straight_arrow(lx + 78, ly + dy_off, rx - 82, ys[i], label=edge_labels[i], color=color, dashed=problem))
    return wrap_svg("\n".join(parts), w, h), w, h


def arch_l_turn(top_nodes, bottom_nodes, step_labels, drop_col: int = 3):
    """2-row L/U-turn sequence: top 1->2->3, vertical drop 4 (from drop_col=3 by default, no dead-end), bottom return 5."""
    w, h = 1024, 568
    xs = [118, 380, 644, 906]
    ty, by = 115, 420
    parts = []
    for i, nd in enumerate(top_nodes):
        parts.append(tile(xs[i], ty, nd[0], nd[1], nd[2], nd[3] if len(nd) > 3 else "", size=128))
    for i in range(len(top_nodes) - 1):
        parts.append(straight_arrow(xs[i] + 74, ty, xs[i + 1] - 76, ty, label=step_labels[i], step=i + 1))

    # Bottom tiles positioned under drop_col and drop_col-1 (right-to-left return, zero dead-end)
    b_right = bottom_nodes[0]
    b_left = bottom_nodes[1]
    c_r = xs[drop_col]
    c_l = xs[drop_col - 1]
    parts.append(tile(c_r, by, b_right[0], b_right[1], b_right[2], b_right[3] if len(b_right) > 3 else "", size=128))
    parts.append(tile(c_l, by, b_left[0], b_left[1], b_left[2], b_left[3] if len(b_left) > 3 else "", size=128))
    # Step 4: drop from top[drop_col] down to bottom_right
    v_side = "left" if drop_col == 3 else "right"
    parts.append(straight_arrow(c_r, ty + 140, c_r, by - 76, label=step_labels[3], step=4, label_side=v_side))
    # Step 5: return from bottom_right left to bottom_left
    parts.append(straight_arrow(c_r - 74, by, c_l + 76, by, label=step_labels[4], step=5))
    return wrap_svg("\n".join(parts), w, h), w, h


def arch_before_after(before_left, before_right, after_left, after_right, before_lbl="", after_lbl=""):
    """Clean 2-row Before (dashed crimson or custom) vs After (solid green/slate) icon contrast without giant boxes."""
    w, h = 1024, 560
    parts = []
    # Top row = Before (default crimson if 3-tuple, or custom color if 4-tuple)
    bl = (before_left[0], "crimson", before_left[1], before_left[2]) if len(before_left) == 3 else before_left
    br = (before_right[0], "crimson", before_right[1], before_right[2]) if len(before_right) == 3 else before_right
    top_is_crimson = bl[1] == "crimson" and br[1] == "crimson"
    top_arrow_col = "#BE123C" if top_is_crimson else "#1E293B"
    parts.append(tile(220, 125, bl[0], bl[1], bl[2], bl[3], size=128))
    parts.append(tile(790, 125, br[0], br[1], br[2], br[3], size=128))
    parts.append(straight_arrow(294, 125, 712, 125, label=before_lbl, color=top_arrow_col, dashed=top_is_crimson))
    # Subtle divider line
    parts.append('<line x1="90" y1="278" x2="934" y2="278" stroke="#E2E8F0" stroke-width="2.5" stroke-dasharray="8 8"/>')
    # Bottom row = After (safe teal/green)
    parts.append(tile(220, 395, after_left[0], after_left[1], after_left[2], after_left[3], size=128))
    parts.append(tile(790, 395, after_right[0], after_right[1], after_right[2], after_right[3], size=128))
    parts.append(straight_arrow(294, 395, 712, 395, label=after_lbl, color="#15803D"))
    return wrap_svg("\n".join(parts), w, h), w, h


def arch_grid4(nodes, edge_labels=None):
    """Connected 2x2 clockwise U-flow (1 -> 2 -> 3 -> 4) so no icon tile ever floats without arrows."""
    w, h = 1024, 568
    # Clockwise path: TL (0) -> TR (1) -> BR (2) -> BL (3)
    tl, tr, br, bl = (240, 118), (784, 118), (784, 420), (240, 420)
    coords = [tl, tr, br, bl]
    parts = []
    for (cx, cy), nd in zip(coords, nodes):
        parts.append(tile(cx, cy, nd[0], nd[1], nd[2], nd[3] if len(nd) > 3 else "", size=128))
    lbls = edge_labels or ["", "", ""]
    # Arrow 1: TL -> TR
    parts.append(straight_arrow(tl[0] + 76, tl[1], tr[0] - 78, tr[1], label=lbls[0], step=1))
    # Arrow 2: TR -> BR (vertical drop cleanly below TR subtitle)
    parts.append(straight_arrow(tr[0], tr[1] + 140, br[0], br[1] - 76, label=lbls[1], step=2, label_side="left"))
    # Arrow 3: BR -> BL (bottom return arrow)
    parts.append(straight_arrow(br[0] - 76, br[1], bl[0] + 78, bl[1], label=lbls[2], step=3))
    return wrap_svg("\n".join(parts), w, h), w, h


async def render_icon_tile_specs(specs, out_dir: Path):
    """Render list of (filename, (svg_str, vw, vh)) at 2x (2048px wide) with Rule 49 DPI enforcement."""
    out_dir.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        for fname, (svg_str, vw, vh) in specs:
            page = await browser.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=2)
            html = f"<!DOCTYPE html><html><body style='margin:0;padding:0;background:#fff;'>{svg_str}</body></html>"
            await page.set_content(html)
            raw_png = out_dir / f"_raw_{fname}"
            final_png = out_dir / fname
            await page.screenshot(path=str(raw_png), full_page=False)
            trim(raw_png)
            await page.close()
            # Rule 49: embedded size <= 411pt wide x 288pt high!
            # At 2x scale, px_w = vw*2 (2048), px_h = vh*2.
            # dpi = max(360, ceil(px_h * 72 / 285)) guarantees width <= 409.6pt and height <= 285pt!
            px_w, px_h = vw * 2, vh * 2
            dpi = max(360, math.ceil(px_h * 72 / 285.0))
            with Image.open(raw_png) as im:
                im.convert("RGB").save(final_png, format="PNG", dpi=(dpi, dpi), optimize=True)
            raw_png.unlink(missing_ok=True)
        await browser.close()
    print(f"Rendered {len(specs)} Claude Icon-Tile PNGs (2048px wide, Rule 49 <=410x285pt) in {out_dir}", flush=True)
