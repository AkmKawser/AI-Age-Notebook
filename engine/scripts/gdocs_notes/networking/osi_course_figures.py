"""The diagrams of the OSI section of the course "Introduction to Computer Networks for Non-Techies"
(Instructor Alton, Udemy), redrawn box by box for note 0.4 because the user asked for the same diagrams.
Used by note_md.py: "@course key | Title" with one data line, the name of the figure.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from alex_xu_patterns import arrow_head as head, icon, small_rack, step_circle as num  # noqa: E402

FONT = "-apple-system, 'Segoe UI', Roboto, Arial, sans-serif"  # the font of alex_xu_diagrams
ORANGE, GREEN, RED, BLUE, CREAM = "#F0943A", "#62A150", "#EC6F66", "#5FA3E0", "#FFF2CC"
STACK = [("Application Layer", ORANGE), ("Presentation Layer", ORANGE), ("Session Layer", ORANGE), ("Transport Layer", GREEN),
         ("Network Layer", RED), ("Data Link Layer", BLUE), ("Physical Layer", CREAM)]


def text(x, y, s, size=15, weight=400, anchor="middle", color="#111111"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{s}</text>'


def cell(x, y, w, h, s, fill="#FFFFFF", size=15, weight=400, stroke="#222222"):
    lines = s.split("\n")
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>'
    for i, line in enumerate(lines):
        out += text(x + w / 2, y + h / 2 + size * 0.36 + (i - (len(lines) - 1) / 2) * size * 1.15, line, size, weight)
    return out


def line(points, color="#222222", w=1.8, dash=""):
    d = " ".join(f"{x},{y}" for x, y in points)
    return f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'


def layer_chart():
    rows = [("Data", "Application Layer", "Network Process to Application", "Away", "#D5E8D4"),
            ("Data", "Presentation Layer", "Data Representation &amp; Encryption", "Pizza", "#D5E8D4"),
            ("Data", "Session Layer", "Interhost Communication", "Sausage", "#D5E8D4"),
            ("Segment", "Transport Layer", "End-to-End Connection &amp; Reliability", "Throw", "#D5E8D4"),
            ("Packet", "Network Layer", "Path Determination &amp; IP (Logical Addressing)", "Not", "#FFE6CC"),
            ("Frame", "Data Link Layer", "MAC and LLC (Physical Addressing)", "Do", "#F8CECC"),
            ("Bit", "Physical Layer", "Media, Signal, &amp; Binary Transmissions", "Please", "#EAB8B1")]
    out = '<rect x="110" y="52" width="780" height="478" rx="10" fill="#F0F0F0" stroke="#222222" stroke-width="1.4"/>'
    out += text(285, 80, "Data", 17, 700) + text(530, 80, "Layer", 17, 700)
    mid = []
    for i, (unit, name, job, word, fill) in enumerate(rows):
        y = 92 + i * 60 + (18 if i > 3 else 0)
        mid.append(y + 26)
        out += cell(230, y, 110, 52, unit, fill, 16)
        out += cell(350, y, 360, 52, "", fill) + text(530, y + 22, name, 17, 700) + text(530, y + 42, job, 14)
        out += cell(720, y, 145, 52, "", fill) + f'<text x="736" y="{y + 33}" font-size="20" fill="#111111"><tspan font-weight="700">{word[0]}</tspan>{word[1:]}</text>'
    for a, b, name in ((0, 3, "Host Layers"), (4, 6, "Media Layers")):
        out += line([(230, mid[a]), (190, mid[a]), (190, mid[b]), (230, mid[b])])
        y = (mid[a] + mid[b]) / 2
        out += f'<text x="165" y="{y}" font-size="17" font-weight="700" text-anchor="middle" fill="#111111" transform="rotate(-90 165 {y})">{name}</text>'
    return out


def encapsulation():
    ys = [82, 136, 190, 254, 314, 374, 436]
    out = ""
    for x in (20, 800):
        out += f'<rect x="{x}" y="72" width="180" height="420" rx="10" fill="#E1E1E1" stroke="#222222" stroke-width="1.4"/>' + text(x + 90, 62, "OSI Model", 17, 700)
    out += '<rect x="178" y="446" width="644" height="28" fill="#FFF2CC" stroke="#222222" stroke-width="1.4"/>' + text(500, 466, "001010100100111001010101010 Bits", 16)
    for x in (20, 800):
        for (name, fill), y in zip(STACK, ys):
            out += cell(x + 20, y, 140, 46, name.replace(" Layer", "\nLayer"), fill, 15)
    w = 84
    for i, y in enumerate(ys[:6]):
        out += cell(500, y, w, 46, "Data", ORANGE, 15)
        for k, (need, name, fill) in enumerate(((3, "Segment\nHeader", GREEN), (4, "Packet\nHeader", RED), (5, "Frame\nHeader", BLUE)), 1):
            if i >= need:
                out += cell(500 - k * w, y, w, 46, name, fill, 15)
        if i == 5:
            out += cell(500 + w, y, w, 46, "Frame\nTrailer", BLUE, 15)
    out += line([(225, 86), (225, 430)], "#333333", 7) + head(225, 445, 0, 1, s=12)
    out += line([(745, 440), (745, 100)], "#333333", 7) + head(745, 84, 0, -1, s=12)
    out += line([(240, 508), (760, 508)], "#333333", 7) + head(225, 508, -1, 0, s=12) + head(775, 508, 1, 0, s=12)
    return out


XS = [(20, 150), (232, 130), (435, 130), (638, 130), (830, 150)]


def path(marks=False):
    ys = [138, 190, 242, 294, 348, 402, 456]
    tops = [0, 5, 4, 5, 0]
    out = ""
    centres = [x + w / 2 for x, w in XS]
    icons = [("desktop", 62, "PC", 122), ("switch", 330, "Switch", 384), ("router", 274, "Router", 330), ("switch", 330, "Switch", 384), ("server", 62, "Web Server", 122)]
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 4)):
        xa, xb, ya, yb = centres[a], centres[b], icons[a][1], icons[b][1]
        out += line([(xa + (55 if a == 0 else 48), ya + (18 if a == 0 else 0)), (xb - (48 if b < 4 else 62), yb + (18 if b == 4 else 0))], "#666666", 1.4, "3 4")
    for i, ((x, w), top) in enumerate(zip(XS, tops)):
        c = centres[i]
        kind, iy, name, ty = icons[i]
        if kind == "server":
            out += small_rack(c, 36)
        else:
            out += icon(kind, c, iy, 0.9)
        out += text(c, ty, name, 16, 700)
        if i in (0, 4):
            out += line([(c, ys[0]), (c, 500)])
        else:
            out += line([(c - 28, 500), (c - 28, ys[top] - 9), (c + 28, ys[top] - 9), (c + 28, 500)])
        for (label, fill), y in list(zip(STACK, ys))[top:]:
            out += cell(x, y, w, 34, label, fill, 15)
    ends = [(centres[0], centres[1] - 28), (centres[1] + 28, centres[2] - 28), (centres[2] + 28, centres[3] - 28), (centres[3] + 28, centres[4])]
    for a, b in ends:
        out += line([(a, 490), (a, 508), (b, 508), (b, 490)])
    if marks:
        g = "#0F8F7E"
        for i, y0 in ((0, 142), (4, 142)):
            x = 8 if i == 0 else 992
            down = i == 0
            out += line([(x, 150), (x, 478)], g, 4) + (head(x, 490, 0, 1, g, 7) if down else head(x, 138, 0, -1, g, 7))
        for a, b in ends:
            out += line([(a + 6, 522), (b - 16, 522)], g, 3) + head(b - 4, 522, 1, 0, g, 7)
        for i, top in ((1, 5), (2, 4), (3, 5)):
            x, w = XS[i]
            out += f'<rect x="{x - 5}" y="{ys[top] - 5}" width="{w + 10}" height="44" rx="5" fill="none" stroke="#0B5CAD" stroke-width="3.5"/>'
        out += num(42, 118, 1) + num(217, 419, 2) + num(420, 365, 3) + num(420, 419, 4) + num(623, 419, 5) + num(975, 118, 6)
    return out


def path_marked():
    return path(True)


def page(x, y, w, h, scrambled=False):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFFFFF" stroke="#777777" stroke-width="1.4"/>'
    if not scrambled:
        return out + text(x + w / 2, y + h * 0.42, "Search page", 26, 700, color="#2E6DA4") + f'<rect x="{x + w * .15}" y="{y + h * .55}" width="{w * .7}" height="24" fill="none" stroke="#AAAAAA"/>' + text(x + w / 2, y + h * .82, "Search", 15)
    rows = ["3C 68 74 6D 6C 3E", "3C 68 31 3E 53 65", "61 72 63 68 3C 2F", "68 31 3E 3C 2F 68", "74 6D 6C 3E 0A 00"]
    return out + "".join(text(x + w / 2, y + 40 + i * 32, r, 19, color="#555555") for i, r in enumerate(rows))


def big_arrow(x1, x2, y):
    return line([(x1, y), (x2 - 16, y)], "#3B73C5", 7) + head(x2, y, 1, 0, "#3B73C5", 13)


def presentation():
    return (page(60, 170, 360, 200) + big_arrow(440, 560, 270) + page(580, 170, 360, 200, True)
            + text(240, 402, "What you and I can read", 18, 700) + text(760, 402, "What travels on the network", 18, 700))


def session():
    out = '<rect x="60" y="170" width="360" height="200" fill="#FFFFFF" stroke="#777777" stroke-width="1.4"/>'
    out += '<rect x="130" y="240" width="220" height="54" fill="#FFFFFF" stroke="#111111" stroke-width="3"/>' + text(240, 275, "Can We Talk?", 24, 700)
    return out + big_arrow(440, 560, 270) + page(580, 170, 360, 200) + text(240, 402, "The session is agreed first", 18, 700) + text(760, 402, "Then the data flows", 18, 700)


def grid(x, y, w, h, arrived):
    out = ""
    for i in range(12):
        cx, cy = x + (i % 3) * w / 3, y + (i // 3) * h / 4
        ok = i < arrived
        out += f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{w / 3:.1f}" height="{h / 4:.1f}" fill="{"#FFFFFF" if ok else "#D0D0D0"}" stroke="#666666" stroke-width="1.4"/>'
        out += text(cx + w / 6, cy + h / 8 + 7, i + 1 if ok else "", 20, 700, color="#2E6DA4") if ok else ""
    return out


def segments():
    return (grid(60, 150, 360, 240, 12) + big_arrow(440, 560, 270) + grid(580, 150, 360, 240, 5)
            + text(240, 422, "The page cut into 12 segments", 18, 700) + text(760, 422, "5 segments have arrived so far", 18, 700))


def two_laptops(middle, name, left, right):
    out = line([(260, 270), (740, 270)]) + '<rect x="420" y="215" width="160" height="110" fill="#FFFFFF"/>'
    out += icon("laptop", 190, 270, 2) + icon("laptop", 810, 270, 2) + icon(middle, 500, 265, 1.9)
    return out + text(500, 350, name, 19, 700) + text(190, 370, left, 20, 700) + text(810, 370, right, 20, 700)


def network():
    return two_laptops("cloud", "Internet", "192.168.1.18", "22.15.126.118")


def datalink():
    return two_laptops("switch", "Switch", "00:09:5B:EC:EE:F2", "10:4C:1B:00:EE:F2")


def sublayers():
    out = '<rect x="110" y="140" width="290" height="290" rx="8" fill="#8E8E8E" stroke="#222222" stroke-width="1.6"/>'
    out += text(255, 278, "Data Link", 30, 700, color="#FFFFFF") + text(255, 314, "Layer", 30, 700, color="#FFFFFF")
    for y, a, b in ((140, "Logical Link Control (LLC) Layer", "Error and Flow Control Mechanisms"), (287, "Media Access Control (MAC) Layer", "Physical Addressing and Logical Topology")):
        out += f'<rect x="415" y="{y}" width="475" height="143" rx="8" fill="#E1E1E1" stroke="#222222" stroke-width="1.6"/>' + text(652, y + 66, a, 23, 700) + text(652, y + 98, b, 19)
    return out


def presentation_arrows():
    """The layer chart with layer 6 marked, and the two ways data moves through the Data column."""
    out = layer_chart() + f'<rect x="224" y="147" width="647" height="62" rx="5" fill="none" stroke="#B5540A" stroke-width="4"/>'
    out += line([(244, 96), (244, 516)], "#D93025", 4) + head(244, 528, 0, 1, "#D93025", 9)
    out += line([(326, 528), (326, 108)], "#D93025", 4) + head(326, 96, 0, -1, "#D93025", 9)
    out += text(120, 34, "Sending goes down", 17, 700, color="#D93025") + text(440, 34, "Receiving goes up", 17, 700, color="#D93025")
    return out


FIGURES = {f.__name__: f for f in (layer_chart, presentation_arrows, encapsulation, path, path_marked, presentation, session, segments, network, datalink, sublayers)}


def draw(lines):
    return f'<g font-family="{FONT}">{FIGURES[lines[0]]()}</g>'
