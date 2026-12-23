"""Usage: python build.py <notes_module> <outdir>

A note is a dict: num, title, level, intro, history, before, name, sections,
example, commands, mistakes, questions, refs. A section is (heading, [blocks]).
Blocks: ("p", text, unpack), ("h3", text), ("table", head, rows), ("bullets", [..]),
("fig", kind, args, caption, how_to_read), ("key", text), ("code", [lines]).
"""

import importlib
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

import net_lib as N
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)


def render(page, svg, w, h, path):
    page.set_viewport_size({"width": w, "height": h})
    page.set_content(f"<body style='margin:0'>{svg}</body>")
    page.screenshot(path=str(path))
    trim(path)


def build(note, out, page):
    w = N.Writer()
    count = [0]

    def fig(kind, args, caption, how):
        count[0] += 1
        svg, fw, fh = N.KINDS[kind](*args)
        png = out / f"{note['num']}_{count[0]}.png"
        render(page, svg, fw, fh, png)
        w.image(png, fw, fh)
        w.para(f"Diagram {count[0]}: {caption}", italic=True, center=True, size=10)
        w.para(how, f"How to read Diagram {count[0]}:", fill="#E0F2FE", border="#0284C7")

    def blocks(items):
        for b in items:
            kind = b[0]
            if kind == "p":
                w.para(b[1])
                if len(b) > 2:
                    w.para(b[2])
            elif kind == "h3":
                w.heading(b[1], 3)
            elif kind == "table":
                w.table(b[1], b[2])
            elif kind == "bullets":
                w.bullets(b[1])
            elif kind == "fig":
                fig(*b[1:])
            elif kind == "key":
                w.para(b[1], "Key idea:", fill="#FFF7D9", border="#B5540A")
            elif kind == "code":
                w.code(b[1])

    def h2(text):
        h2.n += 1
        w.heading(f"{h2.n}. {text}", 2, fill="#F2F5FA", border="#475469")
    h2.n = 0

    w.heading(f"{note['num']} {note['title']}", 1, fill="#1F3B8A", center=True)
    w.para(f"Networking series | Level: {note['level']} | Read in number order")
    h2("What you will learn")
    w.para(*note["intro"][:1])
    w.table(["Section", "What it teaches"], [[s[0], s[2]] for s in note["sections"]])
    h2("History and origin")
    w.table(["Year", "What happened", "Who or which source"], note["history"])
    blocks(note["before"])
    h2("Why it has this name")
    w.table(["Word", "Why this word", "Example"], note["name"])
    for head, items, _ in note["sections"]:
        h2(head)
        blocks(items)
    h2("Real-world example")
    blocks(note["example"])
    h2("See it on your own computer")
    w.para("Run these in a terminal. That is, you can watch the idea working instead of only reading about it.")
    w.table(["Command", "What it shows"], note["commands"])
    h2("Common beginner mistakes")
    w.table(["Mistake", "What is actually true"], note["mistakes"])
    h2("Check yourself")
    w.table(["Question", "Short answer"], note["questions"])
    h2("References")
    w.bullets(note["refs"])
    path = out / f"{note['num']}.docx"
    w.doc.save(path)
    return path, count[0]


def main():
    mod = importlib.import_module(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(device_scale_factor=1.6)
        total = len(mod.NOTES)
        for i, note in enumerate(mod.NOTES, 1):
            path, figs = build(note, out, page)
            bar = "#" * int(20 * i / total)
            print(f"[{bar:-<20}] {i}/{total} {path.name} {figs} diagrams {path.stat().st_size // 1024} KB")
        browser.close()


if __name__ == "__main__":
    main()
