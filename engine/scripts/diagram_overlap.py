"""Measures a rendered diagram for clipped or covered text (Rule 34).

check(page) takes a Playwright page that already shows one SVG and returns a list of defects:
a label under a step circle or an icon, two labels on each other, or anything cut by the canvas edge.
Run `python diagram_overlap.py NOTE.note ...` to check the diagrams of networking note sources.
"""

import sys
from pathlib import Path

JS = """() => {
  const svg = document.querySelector('svg'), W = svg.viewBox.baseVal.width, H = svg.viewBox.baseVal.height;
  const rect = e => e.getBoundingClientRect();
  const hit = (a, b, t) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > t &&
                           Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > t;
  const marks = [...svg.querySelectorAll('.ic, .badge')];
  const texts = [...svg.querySelectorAll('text')].filter(t => !t.closest('.ic, .badge') && t.textContent.trim());
  // a text box is taller than its ink, so shave the line spacing off before comparing
  const ink = t => { const r = rect(t), c = r.height * 0.18;
    return {left: r.left, right: r.right, top: r.top + c, bottom: r.bottom - c}; };
  const out = [];
  for (const t of texts) {
    const r = ink(t);
    for (const m of marks) if (hit(r, rect(m), 1.5)) out.push(m.getAttribute('class') + ' covers "' + t.textContent + '"');
    if (r.left < 0 || r.right > W || r.top < 0 || r.bottom > H) out.push('cut at edge: "' + t.textContent + '"');
  }
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++)
    if (hit(ink(texts[i]), ink(texts[j]), 2)) out.push('"' + texts[i].textContent + '" on "' + texts[j].textContent + '"');
  for (const m of marks) { const r = rect(m);
    if (r.left < -0.5 || r.right > W + 0.5 || r.top < -0.5 || r.bottom > H + 0.5) out.push(m.getAttribute('class') + ' cut at edge'); }
  return out;
}"""


def check(page):
    return page.evaluate(JS)


def main():
    from playwright.sync_api import sync_playwright

    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here / "gdocs_notes" / "networking"))
    import note_0_0_1
    import note_md
    from alex_xu_diagrams import wrap_svg

    mods = [("0.0.1", note_0_0_1)] + [(Path(f).stem, note_md.parse(Path(f))) for f in sys.argv[1:]]
    bad = total = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1000, "height": 540})
        for name, mod in mods:
            for k, (key, spec) in enumerate(mod.DIAGRAMS.items(), 1):
                page.set_content(f"<body style='margin:0'>{wrap_svg(spec[0], 1000, 540)}</body>")
                found = check(page)
                total += 1
                bad += bool(found)
                for line in found:
                    print(f"{name} #{k} {key}: {line}")
    print(f"[{'#' * 20}] {total} diagrams checked, {bad} with defects")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
