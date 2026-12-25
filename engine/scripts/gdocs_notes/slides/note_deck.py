#!/usr/bin/env python3
"""
Build the animated slide deck of a note straight from its .note source (Rule 125).

    python note_deck.py <note.note> <out.pptx>

Nothing is written by hand for a new note: paragraphs, definitions, tables, code,
photos and every @diagram block become animated steps. That keeps the token cost
of a deck close to zero. A new kind of animation is added once, in scenes.py.
"""
import json
import re
import sys
from pathlib import Path

from slide_lib import (ACCENT, BG, CENTER, DIM, GOOD, INK, LAYER, LEFT, LINE, MONO, MUTED, OVAL, PANEL, RECT,
                       TEXT, WARN, Deck)
import scenes

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import subject  # noqa: E402

PHOTOS = Path.home() / ".system-design-photos"
STEPS = ["The concept in detail", "Real-life analogy", "Before you start: the basics", "The idea, precisely",
         "Building it up from zero", "Where it fits in system design", "The parts", "How it works",
         "Real-world example", "Where you will use it", "What happens inside the tools", "See it in code",
         "Error handling and testing", "Going deeper", "Origin and name", "How it breaks", "Common mistakes",
         "Close relatives", "When to use it", "Interview questions", "Check yourself", "References"]


def parse(path: Path):
    lines = path.read_text(encoding="utf-8").split("\n")
    meta, steps, i = {}, [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith(("TITLE:", "SUB:", "TYPE:", "SUBJECT:")):
            key, value = ln.split(":", 1)
            meta[key] = value.strip()
        elif ln.startswith("## "):
            steps.append([])
        elif ln.startswith("### "):
            steps[-1].append(("h3", ln[4:].strip()))
        elif ln.startswith("```"):
            j = lines.index("```", i + 1)
            steps[-1].append(("code", "\n".join(lines[i + 1:j])))
            i = j
        elif ln.startswith("@"):
            kind, _, title = re.match(r"@(\w+) (\w+) \| (.*)", ln).groups()
            data, extra = [], {}
            while i + 1 < len(lines) and lines[i + 1].startswith("  "):
                i += 1
                m = re.match(r"(bottom|how|desc|edges):\s*(.*)", lines[i].strip())
                if m:
                    extra[m[1]] = m[2]
                else:
                    data.append(lines[i].strip())
            steps[-1].append(("fig", kind, title, data, extra))
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            steps[-1].append(("table", rows[0], rows[1:]))
            continue
        elif ln.startswith("* "):
            steps[-1].append(("key", ln[2:]))
        elif ln.strip():
            steps[-1].append(("p", ln[2:] if ln.startswith("- ") else ln.strip()))
        i += 1
    return meta, steps


def sentences(text):
    return [s for s in re.split(r"(?<=[.?!])\s+(?=[A-Z=])", text.strip()) if s]


def captions(extra, count):
    """One sentence of the description per step, then what it all means."""
    desc = extra.get("desc", extra.get("how", ""))
    head, _, tail = desc.partition(" Without it:")
    parts = sentences(head)
    if len(parts) > count and count:
        parts = parts[:count - 1] + [" ".join(parts[count - 1:])]
    parts += [extra.get("how", "")] * (count - len(parts))
    return parts, ("Without it:" + tail) if tail else extra.get("how", "")


# ---- diagram kinds -------------------------------------------------------------
def chain(d, title, data, extra):
    nodes = data[0].split(" > ")
    links = [e.strip() for e in extra.get("edges", "").split(";") if e.strip()]
    n = len(nodes)
    per = n if n <= 4 else (n + 1) // 2
    w = (12.43 - 0.75 * (per - 1)) / per
    spot = []
    for i in range(n):
        row, col = divmod(i, per)
        col = per - 1 - col if row else col
        spot.append((0.45 + col * (w + 0.75), (2.55 if n <= per else 1.75 + row * 2.35)))
    caps, end = captions(extra, n)
    for k in range(n + 1):
        d.new(title, caps[k] if k < n else end)
        for i, (node, (x, y)) in enumerate(zip(nodes, spot)):
            on, now = i <= k, i == k
            d.box(x, y, w, 1.45, node, (ACCENT if now else PANEL) if on else None,
                  (INK if now else TEXT) if on else LINE, 19, now, line=ACCENT if on else LINE, dash=not on)
            if i:
                px, py = spot[i - 1]
                color = ACCENT if on else LINE
                if py == y:
                    a, b = (px + w, x) if x > px else (px, x + w)
                    d.arrow(a + 0.04, y + 0.72, b - 0.04, y + 0.72, color)
                    lx, ly = min(a, b) - 0.6, y + 1.5
                else:
                    d.arrow(x + w / 2, py + 1.49, x + w / 2, y - 0.04, color)
                    lx, ly = x + w / 2 - 2.1, py + 1.68
                if on and i - 1 < len(links):
                    d.text(lx, ly, 1.95, 0.45, links[i - 1], 13, WARN, align=CENTER)
        if k < n:
            d.dot(spot[k][0] + w / 2, spot[k][1] - 0.02, str(k + 1), WARN, 0.48)


def seq(d, title, data, extra):
    actors = data[0].split(":", 1)[1].split(";")
    messages = [re.match(r"(\d)>(\d)\s+(.*)", line).groups() for line in data[1:]]
    xs = [2.5 + i * 8.33 / max(len(actors) - 1, 1) for i in range(len(actors))]
    gap = min(0.85, 3.7 / len(messages))
    caps, end = captions(extra, len(messages))
    for k in range(len(messages) + 1):
        d.new(title, caps[k] if k < len(messages) else end)
        for x, name in zip(xs, actors):
            d.box(x - 1.2, 1.2, 2.4, 0.65, name.strip(), ACCENT, INK, 18, True)
            d.arrow(x, 1.85, x, 5.95, LINE, 1.25, head=False, dash=True)
        for i, (a, b, words) in enumerate(messages[:k + 1]):
            y, x1, x2 = 2.45 + i * gap, xs[int(a)], xs[int(b)]
            now = i == k
            d.arrow(x1, y, x2, y, WARN if now else MUTED, 3 if now else 1.75)
            d.text(min(x1, x2) + 0.4, y - 0.42, abs(x2 - x1) - 0.8, 0.38, words, 16,
                   TEXT if now else MUTED, now, CENTER)
            if now:
                d.dot(x1 + (x2 - x1) * 0.82, y, "", WARN, 0.26)


def cols(d, title, data, extra):
    columns = [(line.split(":", 1)[0], [c.strip() for c in line.split(":", 1)[1].split(";")]) for line in data]
    items = [(c, i) for c, (_, cells) in enumerate(columns) for i in range(len(cells))]
    w = (12.43 - 0.3 * (len(columns) - 1)) / len(columns)
    rh = min(0.95, 3.9 / max(len(cells) for _, cells in columns))
    caps, end = captions(extra, len(items))
    colors = [WARN, ACCENT, GOOD]
    for k, shown in enumerate(items + [None]):
        d.new(title, caps[k] if shown else end)
        for c, (head, cells) in enumerate(columns):
            x = 0.45 + c * (w + 0.3)
            d.box(x, 1.25, w, 0.7, head, colors[c % 3], INK, 20, True)
            for i, cell in enumerate(cells):
                if items.index((c, i)) <= k:
                    d.box(x, 2.1 + i * rh, w, rh - 0.1, cell, DIM if (c, i) == shown else PANEL, TEXT, 18,
                          line=colors[c % 3] if (c, i) == shown else LINE)


def layers(d, title, data, extra):
    rows = [(line.split(":", 1)[0], [c.strip() for c in line.split(":", 1)[1].split(";")]) for line in data]
    rh = min(0.9, 4.75 / len(rows))
    wide = max(len(cells) for _, cells in rows)
    label = 3.0 if wide < 3 else 2.5
    caps, end = captions(extra, len(rows))
    for k in range(len(rows) + 1):
        d.new(title, caps[k] if k < len(rows) else end)
        for i, (name, cells) in enumerate(rows):
            y, on = 1.2 + i * rh, i <= k
            number = int(name.split()[0]) if name.split()[0].isdigit() else (i % 7) + 1
            d.box(0.45, y, label, rh - 0.08, name if on else "", LAYER[number] if on else None, INK, 17, True,
                  line=None if on else LINE, dash=not on)
            w = (12.43 - label - 0.08) / len(cells)
            for j, cell in enumerate(cells):
                d.box(0.45 + label + 0.08 + j * w, y, w - 0.08, rh - 0.08, cell if on else "",
                      (DIM if i == k else PANEL) if on else None, TEXT, 17,
                      line=(LAYER[number] if i == k else None) if on else LINE, dash=not on)


def star(d, title, data, extra):
    fields = dict(line.split(":", 1) for line in data)
    leaves = [x.strip() for x in fields["leaves"].split(";")]
    spots = [(1.0, 1.4), (9.0, 1.4), (1.0, 4.6), (9.0, 4.6), (5.0, 1.1), (5.0, 5.0)]
    caps, end = captions(extra, len(leaves))
    for k in range(len(leaves) + 1):
        d.new(title, caps[k] if k < len(leaves) else end)
        for i, (leaf, (x, y)) in enumerate(zip(leaves, spots)):
            if i <= k:
                d.arrow(6.66, 3.45, x + 1.65, y + 0.5, ACCENT if i == k else LINE, head=False)
        d.box(5.16, 2.7, 3.0, 1.5, fields["center"].strip(), ACCENT, INK, 22, True, shape=OVAL)
        for i, (leaf, (x, y)) in enumerate(zip(leaves, spots)):
            if i <= k:
                d.box(x, y, 3.3, 1.0, leaf, DIM if i == k else PANEL, TEXT, 18, line=ACCENT)


def photo(d, title, data, extra):
    name = data[0]
    credit = json.loads((PHOTOS / "credits.json").read_text(encoding="utf-8"))[name]
    notes = sentences(extra.get("desc", ""))[:6]
    for k in range(len(notes) + 1):
        d.new(title, extra.get("how", ""))
        d.picture(str(PHOTOS / f"{name}.jpg"), 0.45, 1.2, 6.2, 4.4)
        d.text(0.45, 5.62, 6.2, 0.42, credit, 9, MUTED, align=CENTER)
        for i, note in enumerate(notes[:k]):
            d.box(6.9, 1.2 + i * 0.8, 5.98, 0.74, note, DIM if i == k - 1 else PANEL, TEXT, 15, align=LEFT)


KINDS = {"flow": chain, "down": chain, "seq": seq, "cols": cols, "layers": layers, "star": star, "photo": photo,
         "course": lambda d, title, data, extra: scenes.draw(d, data[0], title, captions, extra)}


# ---- text, tables, code --------------------------------------------------------
def say(d, title, items):
    """Paragraphs appear one press at a time, three to a screen."""
    pages, page, used = [], [], 0
    for item in items:
        if page and (len(page) == 3 or used + len(item) > 620):
            pages.append(page)
            page, used = [], 0
        page.append(item)
        used += len(item)
    pages.append(page)
    for page in pages:
        weights = [max(len(t), 90) for t in page]
        heights = [min(2.2 if len(page) > 1 else 4.0, 4.7 * w / sum(weights)) for w in weights]
        for k in range(len(page)):
            d.new(title)
            y = 1.3
            for i, (text, h) in enumerate(zip(page, heights)):
                if i <= k:
                    d.dot(0.78, y + h / 2, "", ACCENT if i == k else LINE, 0.26)
                    d.box(1.15, y, 11.73, h - 0.14, text, PANEL if i == k else BG, TEXT if i == k else MUTED, 22,
                          line=ACCENT if i == k else LINE, align=LEFT)
                y += h


def definition(d, title, official, meaning, simple):
    name, _, wording = official.partition(": ")
    cards = [(wording, PANEL, ACCENT, 1.25, 2.0, 22), (meaning, PANEL, LINE, 3.4, 1.4, 18),
             (simple, "14532D", GOOD, 4.95, 1.1, 22)]
    for k in range(3):
        d.new(title, name)
        for text, fill, line, y, h, size in cards[:k + 1]:
            d.box(0.9, y, 11.53, h, text, fill, TEXT, size, line=line, align=LEFT)


def table(d, title, head, rows):
    question = head[0] in ("Question",)
    if question:
        for i, (q, a) in enumerate(r[:2] for r in rows):
            for shown in (False, True):
                d.new(f"{title} ({i + 1} of {len(rows)})",
                      "Compare it with your answer." if shown else "Say your answer out loud, then press Next.")
                d.box(1.4, 1.5, 10.5, 1.7, q, PANEL, TEXT, 28, True, line=ACCENT)
                d.box(1.4, 3.8, 10.5, 1.8, a if shown else "?", "14532D" if shown else None, TEXT,
                      26 if shown else 40, line=GOOD if shown else LINE, dash=not shown)
        return
    longest = [max(len(r[c]) for r in [head] + rows) for c in range(len(head))]
    weights = [min(max(n, 9), 60) for n in longest]
    widths = [12.43 * w / sum(weights) for w in weights]
    # no column narrower than its longest word; wider columns give up the difference
    least = [max(len(w) for r in [head] + rows for w in r[c].split() or [""]) * 0.15 + 0.3 for c in range(len(head))]
    short = sum(max(m - w, 0) for w, m in zip(widths, least))
    spare = sum(max(w - m, 0) for w, m in zip(widths, least))
    widths = [m if w < m else w - short * (w - m) / spare for w, m in zip(widths, least)]
    for start in range(0, len(rows), 6):
        page = rows[start:start + 6]
        rh = min(0.95, 4.3 / len(page))
        for k in range(len(page)):
            d.new(title)
            x = 0.45
            for name, w in zip(head, widths):
                d.box(x, 1.25, w - 0.06, 0.6, name, ACCENT, INK, 17, True, shape=RECT)
                x += w
            for i, row in enumerate(page[:k + 1]):
                x = 0.45
                for j, (cell, w) in enumerate(zip(row, widths)):
                    d.box(x, 1.93 + i * rh, w - 0.06, rh - 0.07, cell, DIM if i == k else PANEL, TEXT, 18, j == 0,
                          line=ACCENT if i == k else None, shape=RECT)
                    x += w


def code(d, title, source, notes):
    lines = source.split("\n")
    ranges = []
    for note in notes:
        m = re.match(r"Lines? (\d+)(?: to (\d+))?", note)
        if m:
            ranges.append((int(m[1]), int(m[2] or m[1]), note))
    if not ranges:
        start = 0
        for i, line in enumerate(lines + [""]):
            if not line.strip():
                if i > start:
                    ranges.append((start + 1, i, notes[0] if notes else "Read the highlighted lines."))
                start = i + 1
    lh = min(0.31, 4.65 / len(lines))
    size = 15 if lh >= 0.28 else 13 if lh >= 0.23 else 11
    for first, last, why in ranges:
        d.new(title, why)
        d.box(0.45, 1.2, 12.43, lh * len(lines) + 0.2, "", "060B16", line=LINE)
        d.box(0.55, 1.29 + (first - 1) * lh, 12.23, lh * (last - first + 1), "", "1E3A5F")
        for i, line in enumerate(lines):
            d.text(0.65, 1.29 + i * lh, 12.1, lh, line or " ", size,
                   TEXT if first <= i + 1 <= last else MUTED, font=MONO)


def takeaway(d, title, text):
    d.new(title)
    d.box(1.3, 2.0, 10.73, 3.1, text, DIM, TEXT, 32, True, line=WARN)
    d.box(5.17, 1.55, 3.0, 0.75, "Key idea", WARN, INK, 20, True)


def references(d, items):
    for start in range(0, len(items), 7):
        d.new("References")
        for i, item in enumerate(items[start:start + 7]):
            d.box(0.45, 1.2 + i * 0.83, 12.43, 0.76, item, PANEL, TEXT, 14, align=LEFT)


def build(note: Path, out: Path):
    meta, steps = parse(note)
    d = Deck()
    title = meta["TITLE"]
    step_names = subject.heads(STEPS, meta.get("SUBJECT"))
    d.new(title, bg=BG, holder=(0.9, 2.0, 11.5, 2.0), size=44)
    d.text(0.9, 1.3, 11.5, 0.5, "ANIMATED LECTURE  |  Press Next to move one step", 16, ACCENT, True)
    d.text(0.9, 4.2, 11.5, 1.0, meta["SUB"], 20, MUTED)
    for k in range(4):
        d.new("The route we will take")
        for i, name in enumerate(step_names[:len(steps)]):
            col, row = divmod(i, 8 if len(steps) > 16 else 6)
            if col <= k:
                d.box(0.45 + col * 4.17, 1.25 + row * 0.6, 4.05, 0.52, f"{i + 1}. {name}",
                      DIM if col == k else PANEL, TEXT, 15, line=ACCENT if col == k else None, align=LEFT)
        if (k + 1) * 8 >= len(steps):
            break
    for n, blocks in enumerate(steps, 1):
        name = step_names[n - 1]
        if n == len(steps):
            references(d, [b[1] for b in blocks if b[0] == "p" and b[1].startswith("[")])
            continue
        d.section = ""
        d.new(name, bg=PANEL, holder=(3.2, 2.75, 9.4, 1.4), size=40)
        d.box(1.0, 2.55, 1.8, 1.8, str(n), ACCENT, INK, 48, True, shape=OVAL)
        d.section = f"{n}. {name}"
        head, i = name, 0
        while i < len(blocks):
            block = blocks[i]
            kind = block[0]
            if kind == "h3":
                head = block[1]
                number = re.search(r"\((\d)\)", head)
                d.new(head, bg=BG)
                d.box(2.4, 2.4, 8.5, 2.2, head, LAYER.get(int(number[1])) if number else ACCENT, INK, 40, True)
            elif kind == "p" and block[1].startswith(("Official definition", "Definition of")):
                definition(d, head, block[1], blocks[i + 1][1], blocks[i + 2][1])
                i += 2
            elif kind == "p":
                run = []
                while i < len(blocks) and blocks[i][0] == "p" and not blocks[i][1].startswith("Official definition"):
                    run.append(blocks[i][1])
                    i += 1
                say(d, head, run)
                continue
            elif kind == "table":
                table(d, head, block[1], block[2])
            elif kind == "key":
                takeaway(d, head, block[1])
            elif kind == "code":
                notes = []
                for later in blocks[i + 1:]:
                    if later[0] != "p":
                        break
                    notes.append(later[1])
                code(d, head, block[1], notes)
            elif kind == "fig":
                KINDS[block[1]](d, block[2], block[3], block[4])
            i += 1
    d.section = ""
    d.new("That is the whole lecture", bg=BG, holder=(0.9, 2.4, 11.5, 1.4), size=40)
    d.text(0.9, 3.9, 11.5, 1.0, "Now draw the picture from memory, then check yourself against the note.", 22, MUTED)
    return d.save(out)


if __name__ == "__main__":
    print(f"{build(Path(sys.argv[1]), Path(sys.argv[2]))} slides -> {sys.argv[2]}")
