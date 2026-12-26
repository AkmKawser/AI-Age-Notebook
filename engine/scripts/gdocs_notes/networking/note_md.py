"""Turns a plain-text .note file into a 22-step note (.docx) and runs the rules gate.

Usage: python note_md.py <outdir> notes/0.0.2.note [more.note ...]

Format: "TITLE:", "SUB:", optionally "SUBJECT: <key>" (see subject.py), then "## N" step markers ("## N Heading" for your own heading). One line = one paragraph.
  |a|b|c|        table rows (first is the header)
  ### Name       sub-heading (one per named part in step 7, Rule 120)
  - item         list item
  * text         Key idea box
  ``` ... ```    code box (python blocks starting "# name.py" are syntax-checked)
  @kind key | Diagram title        then indented lines:  data lines, "bottom:", "how:", "desc:"
     flow    nodes "A > B > C"; optional "edges: x; y; z"      (left to right, snakes after 4)
    graph   "nodes: A; B; C" and "links: 1-2; 2-3"  (ring, mesh)
     down    same as flow, top to bottom
     seq     "actors: A; B; C" then lines "0>1 label"
     (cols is refused: rows of text are a table, Rule 134)
     layers  lines "Label: box; box; box"
     star    "center: X" and "leaves: a; b; c"
     course  one line: a figure name from osi_course_figures.py (redrawn course diagrams)
     limiter no data lines: the full rate limiter architecture
     moverest no data lines: one request as move, rest and decide
     maptop, mapcols  no data lines: the two halves of the Move, Rest, Decide map
     photo   one line: the name of a real photo in ~/.system-design-photos (Rule 111)
"""

import base64
import json
import math
import re
import sys
import types
from pathlib import Path

HERE = Path(__file__).parent
PHOTOS = Path.home() / ".system-design-photos"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
import full_lib  # noqa: E402
import subject  # noqa: E402
import osi_course_figures  # noqa: E402
import alex_xu_patterns as pat  # noqa: E402
import draw_move_rest_decide_map as mrd_map  # noqa: E402
import watch_rules_gate as gate  # noqa: E402
from alex_nodes import badge, column, tier, wrap  # noqa: E402
from note_0_0_1 import arr, box, note, text_width  # noqa: E402

HEADS = ["The problem it solves", "Real-life analogy", "Before you start: the basics", "The concept in detail",
         "Concept Buildup: From Zero to Scale", "Where it fits in system design", "The parts", "How the parts cooperate",
         "Real-world example", "Where you will use it", "What happens inside the tools", "See it in code",
         "Error handling and testing", "Going deeper", "Origin and why it has this name", "How it breaks at 3 AM",
         "Common beginner mistakes", "Close relatives", "When to use it and trade-offs",
         "Questions an interviewer may ask", "Check yourself", "References"]
CASE_HEADS = ["Problem Statement & Scope", "FR, NFR & SLA Targets", "Back-of-the-Envelope Capacity Math",
              "Core APIs & Data Schema", "High-Level Architecture Diagram", "Deep Dives & Key Bottlenecks",
              "Failure Modes & Scaling Ladder (10× → 100×)", "Interview Follow-Ups & References"]  # Rule 107
# the book draws every box the same way: thin cyan outline on white
COL = [("#3FB0CE", "#FFFFFF")] * 5

def flow(lines, vertical=False):
    names = [n.strip() for n in lines[0].split(" > ")]
    edges = [e.strip() for e in lines[1][6:].split(";")] if len(lines) > 1 and lines[1].startswith("edges:") else []
    n, out, pos = len(names), "", []
    if vertical:
        step = min(100, 440 // n)
        for i, t in enumerate(names):
            pos.append((500, 108 + i * step))
            out += box(500, 108 + i * step, t, 600, min(74, step - 24), *COL[i % 5])
        for i in range(n - 1):
            h = min(74, step - 24)
            out += arr(500, pos[i][1] + h / 2, 500, pos[i + 1][1] - h / 2, edges[i] if i < len(edges) else "", i + 1, label_dx=20, color="#2F6690")
        return out
    per = n if n <= 5 else 4
    rows = (n + per - 1) // per
    gap = (60 if n > 4 else 90) if edges else 46
    w = min(230, (980 - gap * (per - 1)) // per)
    left = (1000 - (w * per + gap * (per - 1))) / 2 + w / 2
    for i, t in enumerate(names):
        r, c = divmod(i, per)
        c = per - 1 - c if r % 2 else c
        x, y = left + c * (w + gap), 300 - (rows - 1) * 95 + r * 190
        pos.append((x, y))
        out += box(x, y, t, w, 110, *COL[i % 5])
    for i in range(n - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        label = edges[i] if i < len(edges) else ""
        if y1 == y2:
            d = 1 if x2 > x1 else -1
            out += arr(x1 + d * (w / 2 + 3), y1, x2 - d * (w / 2 + 3), y2, label, i + 1, label_dy=-68 if label else None, color="#2F6690")
        else:
            out += arr(x1, y1 + 58, x2, y2 - 58, label, i + 1, label_dx=20, color="#2F6690")
    return out


def seq(lines):
    actors = [a.strip() for a in lines[0][7:].split(";")]
    msgs = [re.match(r"(\d+)>(\d+)\s+(.*)", m).groups() for m in lines[1:]]
    n = len(actors)
    xs = [130 + i * 740 / max(1, n - 1) for i in range(n)]
    gap = min(70, 350 // len(msgs))
    out = ""
    end = 185 + (len(msgs) - 1) * gap + 24  # the lifelines stop just under the last message (Rule 116)
    for i, a in enumerate(actors):
        out += f'<line x1="{xs[i]}" y1="152" x2="{xs[i]}" y2="{end}" stroke="#2F6690" stroke-width="1.6"/>'
        out += box(xs[i], 100, a, min(230, 700 // n + 30), 96, *COL[i % 5])
    for k, (a, b, label) in enumerate(msgs):
        y, a, b = 185 + k * gap, int(a), int(b)
        color = "#2F6690" if b > a else "#16A34A"
        half = text_width(label, 18) / 2
        mid = xs[a] if a == b else (xs[a] + xs[b]) / 2
        mid = min(max(mid, half + 40), 990 - half)  # keep the label and its step circle inside the canvas
        if a != b:
            out += arr(xs[a], y, xs[b], y, color=color)
        ty = y - 4 if a == b else y - 9
        # a plate behind the label, so that no lifeline runs through the words
        out += f'<rect x="{mid - half - 4}" y="{ty - 18}" width="{2 * half + 8}" height="23" fill="#FFFFFF"/>'
        out += note(mid, ty, label, 18, color, 700) + badge(mid - half - 17, ty - 6, k + 1, color)
    return out


def cols(lines):
    raise SystemExit("Rule 134: @cols draws text in boxes. Write it as a table (|a|b|) and draw a real diagram.")


def layers(lines):
    data = [(h.strip(), [p.strip() for p in rest.split(";")]) for h, rest in (ln.split(":", 1) for ln in lines)]
    out, step = "", min(112, 440 // len(data))
    for i, (label, cells) in enumerate(data):
        y = 70 + step / 2 + i * step
        out += tier(8, y - step / 2 + 4, 984, step - 8)
        names = wrap(label, 16)
        out += "".join(note(105, y + 6 + (j - (len(names) - 1) / 2) * 22, s, 19, "#111111", 700) for j, s in enumerate(names))
        w = (780 - 12 * (len(cells) - 1)) / len(cells)
        for j, cell in enumerate(cells):
            out += box(210 + j * (w + 12) + w / 2, y, cell, w, min(step - 14, 74) if step < 96 else step - 12, *COL[i % 5])
    return out


def reach(text, w, h):
    """Half width and half height of what a star cell really shows (icon plus name)."""
    wide = max(text_width(line, 19) for line in wrap(text, max(9, int(w / 9.4)))[:3])
    return min(w, max(wide, 70)) / 2 + 10, h / 2 + 6


def spoke(a, b, half_a, half_b):
    """A line from a to b that starts and ends outside both cells."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    cut = lambda half: min(half[0] / abs(dx) if dx else 9, half[1] / abs(dy) if dy else 9)
    start, end = cut(half_a), 1 - cut(half_b)
    if end - start < 0.08:
        return ""
    return (f'<line x1="{a[0] + dx * start:.0f}" y1="{a[1] + dy * start:.0f}" x2="{a[0] + dx * end:.0f}" '
            f'y2="{a[1] + dy * end:.0f}" stroke="#2F6690" stroke-width="1.8"/>')


def star(lines):
    center, leaves = lines[0].split(":", 1)[1].strip(), [p.strip() for p in lines[1].split(":", 1)[1].split(";")]
    spots = {3: [(160, 150), (840, 150), (500, 465)], 4: [(160, 150), (840, 150), (160, 445), (840, 445)],
             5: [(500, 108), (850, 235), (730, 455), (270, 455), (150, 235)],
             6: [(170, 130), (830, 130), (860, 305), (830, 465), (170, 465), (140, 305)]}[len(leaves)]
    out = "".join(spoke((500, 300), (x, y), reach(center, 240, 124), reach(t, 220, 108)) for (x, y), t in zip(spots, leaves))
    out += box(500, 300, center, 240, 124)
    for (x, y), t in zip(spots, leaves):
        out += box(x, y, t, 220, 108)
    return out


def graph(lines):
    """Nodes set round a circle and joined as listed: a ring, a mesh, a partial mesh."""
    names = [p.strip() for p in lines[0].split(":", 1)[1].split(";")]
    start = -135 if len(names) == 4 else -90
    spots = [(500 + 340 * math.cos(math.radians(start + i * 360 / len(names))),
              300 + 195 * math.sin(math.radians(start + i * 360 / len(names)))) for i in range(len(names))]
    out = ""
    for link in lines[1].split(":", 1)[1].split(";"):
        a, b = (int(x) - 1 for x in link.split("-"))
        out += spoke(spots[a], spots[b], reach(names[a], 200, 100), reach(names[b], 200, 100))
    return out + "".join(box(x, y, t, 200, 100) for (x, y), t in zip(spots, names))


def photo(lines):
    data = base64.b64encode((PHOTOS / f"{lines[0]}.jpg").read_bytes()).decode()
    return f'<image href="data:image/jpeg;base64,{data}" x="20" y="56" width="960" height="472" preserveAspectRatio="xMidYMid meet"/>'


KINDS = {"course": osi_course_figures.draw, "photo": photo, "flow": flow, "down": lambda ls: flow(ls, ls[0].count(" > ") < 4), "seq": seq, "cols": cols, "layers": layers, "star": star, "graph": graph,
         "limiter": lambda _: pat.rate_limiter_architecture(),
         "moverest": lambda _: pat.move_rest_decide(),
         "maptop": lambda _: f'<g transform="translate(0,20) scale(0.8333)">{mrd_map.request_path()}</g>',
         "mapcols": lambda _: f'<g transform="translate(0,-380) scale(0.8333)">{mrd_map.columns()}</g>'}


def parse(path: Path):
    lines = path.read_text(encoding="utf-8").split("\n")
    meta, steps, diagrams, blocks, i = {}, [], {}, None, 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith(("TITLE:", "SUB:", "TYPE:", "SUBJECT:")):
            k, v = ln.split(":", 1)
            meta[k] = v.strip()
        elif ln.startswith("## "):
            num, _, own = ln[3:].strip().partition(" ")  # "## 2 My heading" names its own section
            n = int(num)
            assert n == len(steps) + 1, f"{path.name}: step {n} out of order"
            blocks = []
            heads = CASE_HEADS if meta.get("TYPE") == "case-study" else subject.heads(HEADS, meta.get("SUBJECT"))
            steps.append((f"{n}. {own or heads[n - 1]}", blocks))
        elif ln.startswith("### "):
            blocks.append(("h3", ln[4:].strip()))
        elif ln.startswith("```"):
            j = lines.index("```", i + 1)
            code = "\n".join(lines[i + 1:j])
            if re.match(r"# \w+\.py", code):
                compile(code, path.name, "exec")
            blocks.append(("code", code))
            i = j
        elif ln.startswith("@"):
            kind, key, title = re.match(r"@(\w+) (\w+) \| (.*)", ln).groups()
            data, extra = [], {}
            while i + 1 < len(lines) and lines[i + 1].startswith("  "):
                i += 1
                item = lines[i].strip()
                m = re.match(r"(bottom|how|desc):\s*(.*)", item)
                if m:
                    extra[m[1]] = m[2]
                else:
                    data.append(item)
            body = KINDS[kind](data)
            if kind == "flow" and data[0].count(" > ") > 4 and "left to right" in extra.get("how", ""):  # it turns after four
                extra["how"] = "Follow the numbers: the first row goes from left to right, and the second row comes back from right to left."
            if "bottom" in extra:
                body += note(500, 528, extra["bottom"], 20, "#1E293B", 700)
            credit = []
            if kind == "photo":
                credit = [json.loads((PHOTOS / "credits.json").read_text(encoding="utf-8"))[data[0]]]
            diagrams[key] = (body, title, extra["how"], extra["desc"], *credit)
            blocks.append(("fig", key))
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            assert len({len(r) for r in rows}) == 1, f"{path.name}: ragged table {rows[0]}"
            blocks.append(("table", rows[0], rows[1:]))
            continue
        elif ln.startswith("- "):
            blocks.append(("list", [ln[2:]]))
        elif ln.startswith("* "):
            blocks.append(("key", ln[2:]))
        elif ln.strip():
            blocks.append(ln.strip())
        i += 1
    name = re.sub(r'[\\/:*?"<>|]', "", meta["TITLE"].split(":")[0]).strip()
    return types.SimpleNamespace(KIND=meta.get("TYPE", "concept"), TITLE=meta["TITLE"], SUBTITLE=meta["SUB"], FILE=f"{name}.docx", DIAGRAMS=diagrams, STEPS=steps)


def main():
    out = Path(sys.argv[1])
    files = [Path(f) for f in sys.argv[2:]]
    for k, f in enumerate(files, 1):
        mod = parse(f)
        marks = f.read_text(encoding="utf-8").count("==") // 2
        assert marks >= 8, f"{f.name}: only {marks} yellow highlights (Rule 58 needs 8 to 12)"
        path = full_lib.build(mod, out / f.stem)
        ok = gate.run_check(path, mod.KIND) == 0
        print(f"[{'#' * (20 * k // len(files)):-<20}] {k}/{len(files)} {path}")
        if ok:
            print(f"UPLOAD sha256:{gate.file_hash(path)}:{path.as_posix()}")


if __name__ == "__main__":
    main()
