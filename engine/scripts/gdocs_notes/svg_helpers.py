FONT = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'


def svg_wrap(title: str, body_svg: str, w: int = 1120, h: int = 740) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" fill="#FFFFFF"/>
  <text x="{w//2}" y="46" text-anchor="middle" font-family='{FONT}' font-size="25" font-weight="700" fill="#1F3B8A">{title}</text>
  {body_svg}
</svg>'''


def card(x, y, w, h, title, subtitle="", fill="#F2F5FA", stroke="#475469", title_color="#1F3B8A", icon_svg="", title_size=19, sub_size=14, top_title=False):
    if top_title:
        ty = y + 36
    elif icon_svg:
        ty = y + h // 2 + 12
    else:
        ty = y + h // 2 - (10 if subtitle else 0) + 5
    sub = f'<text x="{x + w//2}" y="{ty + 25}" text-anchor="middle" font-family=\'{FONT}\' font-size="{sub_size}" fill="#475469">{subtitle}</text>' if subtitle else ""
    return f'''<g>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>
      {icon_svg}
      <text x="{x + w//2}" y="{ty}" text-anchor="middle" font-family='{FONT}' font-size="{title_size}" font-weight="700" fill="{title_color}">{title}</text>
      {sub}
    </g>'''


def arrow(x1, y1, x2, y2, label="", color="#475469", dashed=False, label_dy=-10):
    da = 'stroke-dasharray="7 5"' if dashed else ""
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2 + label_dy
    mid = f"ah_{color[1:]}"
    lbl = ""
    if label:
        bw = max(len(label) * 9 + 18, 56)
        lbl = f'<rect x="{mx - bw//2}" y="{my - 14}" width="{bw}" height="24" rx="4" fill="#FFFFFF" opacity="0.95"/><text x="{mx}" y="{my + 3}" text-anchor="middle" font-family=\'{FONT}\' font-size="14" font-weight="600" fill="{color}">{label}</text>'
    return f'''<g>
      <defs><marker id="{mid}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,1 L9,5 L0,9 Z" fill="{color}"/></marker></defs>
      <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2.5" {da} marker-end="url(#{mid})"/>
      {lbl}
    </g>'''


def icon_person(x, y, color="#1F3B8A"):
    return f'''<g transform="translate({x},{y})">
      <circle cx="0" cy="-12" r="9" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <path d="M-15,14 C-15,2 15,2 15,14 Z" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
    </g>'''


def icon_shield(x, y, color="#0F756E"):
    return f'''<g transform="translate({x},{y})">
      <path d="M0,-16 L14,-10 V2 C14,11 0,17 0,17 C0,17 -14,11 -14,2 V-10 Z" fill="{color}" opacity="0.16" stroke="{color}" stroke-width="2"/>
      <path d="M-5,1 L-1,5 L7,-4" fill="none" stroke="{color}" stroke-width="2.3" stroke-linecap="round"/>
    </g>'''


def icon_key(x, y, color="#B5540A"):
    return f'''<g transform="translate({x},{y})">
      <circle cx="-7" cy="0" r="7" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <line x1="0" y1="0" x2="15" y2="0" stroke="{color}" stroke-width="2.5"/>
      <line x1="10" y1="0" x2="10" y2="6" stroke="{color}" stroke-width="2.5"/>
      <line x1="14" y1="0" x2="14" y2="5" stroke="{color}" stroke-width="2.5"/>
    </g>'''


def icon_lock(x, y, color="#475469"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-11" y="-4" width="22" height="16" rx="3" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <path d="M-6,-4 V-10 A6,6 0 0,1 6,-10 V-4" fill="none" stroke="{color}" stroke-width="2"/>
    </g>'''


def icon_server(x, y, color="#302E82"):
    return f'''<g transform="translate({x},{y})">
      <rect x="-15" y="-14" width="30" height="11" rx="3" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <rect x="-15" y="2" width="30" height="11" rx="3" fill="{color}" opacity="0.18" stroke="{color}" stroke-width="2"/>
      <circle cx="-8" cy="-8.5" r="2" fill="{color}"/>
      <circle cx="-8" cy="7.5" r="2" fill="{color}"/>
    </g>'''
