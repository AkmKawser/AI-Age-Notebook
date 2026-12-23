"""Diagram checker and watcher (Rule 115). No diagram is published before it has been measured.

After a diagram is drawn, the browser measures it again: no label under a step circle or an icon,
no label on another label, no line or border through a label, nothing cut by the canvas edge. A picture that passes is written into a
ledger, and the rules gate (watch_rules_gate.py) refuses any note holding a drawing that is not there.

    python watch_diagram_overlap.py --once            check the diagrams of every networking note
    python watch_diagram_overlap.py --watch           do that again whenever a drawing source changes
    python watch_diagram_overlap.py check A.note ...  check only these note sources
    python watch_diagram_overlap.py docx NOTE.docx    were all pictures in this file checked?

The ledger and the watcher report are in ~/.system-design-gate (outside the repository).
"""

import hashlib
import json
import re
import socket
import subprocess
import sys
import time
import zipfile
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
BUILDERS = SCRIPTS / "gdocs_notes" / "networking"
HOME = Path.home() / ".system-design-gate"
LEDGER, REPORT = HOME / "diagrams.json", HOME / "diagram_overlap.log"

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


# the inked area of every label, shaved so that a box edge the letters merely touch is not counted
LABELS_JS = """() => [...document.querySelectorAll('svg text')]
  .filter(t => !t.closest('.ic, .badge') && t.textContent.trim())
  .map(t => { const r = t.getBoundingClientRect(), c = r.height * 0.24;
    return [r.left + 1, r.top + c, r.right - 1, r.bottom - c, t.textContent]; })"""


def crossed(page) -> list[str]:
    """Labels with a line, arrow or box border running through them.

    The text is hidden and the picture taken again: whatever is still visible where a label was,
    apart from its flat background, is drawn across that label. A line hidden behind a label's own
    background plate is not visible, so it is not reported.
    """
    import io

    from PIL import Image

    labels = page.evaluate(LABELS_JS)
    hide = page.add_style_tag(content="svg text, svg text * { visibility: hidden !important }")
    shot = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
    hide.evaluate("e => e.remove()")
    scale = shot.width / page.viewport_size["width"]
    out = []
    for left, top, right, bottom, text in labels:
        box = (max(0, round(left * scale)), max(0, round(top * scale)),
               min(shot.width, round(right * scale)), min(shot.height, round(bottom * scale)))
        if box[2] - box[0] < 2 or box[3] - box[1] < 2:
            continue
        colours = shot.crop(box).getcolors(maxcolors=1 << 24)  # [(how many, colour), ...]
        base = max(colours)[1]
        odd = sum(n for n, px in colours if max(abs(a - b) for a, b in zip(px, base)) > 48)
        if odd >= 0.6 * (box[3] - box[1]):  # at least a thin stroke from one side to the other
            out.append(f'line or border crosses "{text}"')
    return out


def check(page):
    return page.evaluate(JS) + crossed(page)


BLANK_LIMIT = 0.025  # widest white border allowed on any side, as a share of the picture width


def ink_box(image):
    """(left, top, right, bottom) of everything that is not white, or None for an empty picture."""
    from PIL import Image, ImageChops

    rgb = image.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "white")).convert("L")
    return diff.point(lambda v: 255 if v > 8 else 0).getbbox()


def blank_border(data) -> str:
    """Rule 116: the picture must be as big as what is drawn in it."""
    from PIL import Image

    image = Image.open(data)
    box = ink_box(image)
    if not box:
        return "the picture is empty"
    w, h = image.size
    widest = max(box[0], box[1], w - box[2], h - box[3])
    return f"{widest}px of blank border in a {w}x{h} picture" if widest > BLANK_LIMIT * w else ""


def trim(path) -> None:
    """Rule 116: cut the white border off a saved picture, keeping its saved resolution."""
    from PIL import Image

    with Image.open(path) as image:
        box = ink_box(image)
        if not box:
            return
        pad = round((box[2] - box[0]) * 0.012)
        out = image.crop((max(0, box[0] - pad), max(0, box[1] - pad),
                          min(image.width, box[2] + pad), min(image.height, box[3] + pad)))
        dpi = image.info.get("dpi")
    out.save(path, **({"dpi": dpi} if dpi else {}))


def untrimmed() -> list[str]:
    """Scripts that screenshot a picture and never crop it. Used by the rules gate."""
    return [f"Rule 116: {f.relative_to(SCRIPTS).as_posix()} takes a screenshot but never calls trim() or crop()"
            for f in sorted(SCRIPTS.rglob("*.py"))
            if f.name != Path(__file__).name
            and ".screenshot(" in (text := f.read_text(encoding="utf-8", errors="replace"))
            and not re.search(r"(?<!\.)\btrim\(|(?<!\.)\bcrop\(page|\bink_box\b", text)]


def crop(page, body_svg: str, path: Path, pixels_wide: int = 3840):
    """Screenshot only what is drawn. Returns the (width, height) of that area in drawing units.

    The page already shows the drawing on its full canvas. It is measured, then drawn again with
    the viewBox set to the inked area, so the picture stays sharp and has no empty bands.
    """
    import io

    from PIL import Image

    full = Image.open(io.BytesIO(page.screenshot()))
    scale = full.width / page.viewport_size["width"]
    left, top, right, bottom = (v / scale for v in ink_box(full))
    pad = (right - left) * 0.012
    left, top, right, bottom = left - pad, top - pad, right + pad, bottom + pad
    w, h = right - left, bottom - top
    ratio = page.evaluate("() => window.devicePixelRatio")
    css_w = pixels_wide / ratio
    css_h = css_w * h / w
    page.set_viewport_size({"width": round(css_w), "height": max(1, round(css_h))})
    page.evaluate("""([box, w, h]) => { const s = document.querySelector('svg');
        s.setAttribute('viewBox', box); s.setAttribute('width', w); s.setAttribute('height', h); }""",
                  [f"{left} {top} {w} {h}", css_w, css_h])
    page.screenshot(path=str(path))
    return w, h


def version() -> str:
    """A changed checker cancels every earlier pass."""
    return hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()[:12]


def ledger() -> dict:
    try:
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def approve(found: list, png: Path, name: str) -> None:
    """Call with the result of check() once the picture file is final. Raises on any defect."""
    if png.suffix.lower() == ".png" and (border := blank_border(png)):
        found = [*found, border]
    if found:
        raise AssertionError(f"Rule 115: diagram {name} failed the check: {found}")
    data = ledger()
    data[hashlib.sha256(png.read_bytes()).hexdigest()] = version()
    HOME.mkdir(exist_ok=True)
    LEDGER.write_text(json.dumps(data), encoding="utf-8")


def verify_docx(path: Path) -> list[str]:
    """Used by the rules gate: every PNG must have passed the current checker and carry no blank border."""
    import io

    passed, now = ledger(), version()
    with zipfile.ZipFile(path) as z:
        bad = [n.split("/")[-1] for n in z.namelist()
               if n.startswith("word/media/") and n.lower().endswith(".png")
               and passed.get(hashlib.sha256(z.read(n)).hexdigest()) != now]
        wide = [f"{n.split('/')[-1]}: {b}" for n in z.namelist()
                if n.startswith("word/media/") and n.lower().endswith((".png", ".jpg", ".jpeg"))
                and (b := blank_border(io.BytesIO(z.read(n))))]
    out = [f"Rule 115: {len(bad)} drawing(s) never passed the diagram check ({', '.join(bad[:5])}); "
           "build the note again so each diagram is measured"] if bad else []
    return out + ([f"Rule 116: {len(wide)} picture(s) bigger than their content ({'; '.join(wide[:3])})"] if wide else [])


def run(notes: list[Path]) -> int:
    from playwright.sync_api import sync_playwright

    sys.path[:0] = [str(BUILDERS), str(SCRIPTS)]
    import note_0_0_1
    import note_md
    from alex_xu_diagrams import wrap_svg

    mods = [("0.0.1", note_0_0_1)] + [(f.stem, note_md.parse(f)) for f in notes]
    bad = total = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1000, "height": 540}, device_scale_factor=3.84)  # as the builder
        for name, mod in mods:
            for k, (key, spec) in enumerate(mod.DIAGRAMS.items(), 1):
                page.set_content(f"<body style='margin:0'>{wrap_svg(spec[0], 1000, 540)}</body>")
                found = check(page)
                total += 1
                bad += bool(found)
                for line in found:
                    print(f"{name} #{k} {key}: {line}")
    for line in untrimmed():
        print(line)
        bad += 1
    print(f"[{'#' * 20}] {total} diagrams checked, {bad} with defects")
    return 1 if bad else 0


def watch() -> None:
    lock = socket.socket()
    try:
        lock.bind(("127.0.0.1", 47814))  # one instance only
    except OSError:
        return
    seen = None
    while True:
        try:
            files = [*SCRIPTS.glob("alex_xu_*.py"), Path(__file__), *BUILDERS.glob("*.py"),
                     *(BUILDERS / "notes").glob("*.note")]
            stamp = sorted((str(f), f.stat().st_mtime_ns) for f in files)
            if stamp != seen:
                time.sleep(3)  # let the edit finish
                # a new process, so the changed source is what gets measured
                done = subprocess.run([sys.executable, __file__, "--once"], capture_output=True, text=True,
                                      encoding="utf-8", errors="replace",
                                      creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                HOME.mkdir(exist_ok=True)
                REPORT.write_text(f"{time.ctime()} exit {done.returncode}\n{done.stdout}{done.stderr}", encoding="utf-8")
                seen = stamp
        except OSError:
            pass  # file busy during a git pull; try again
        time.sleep(5)


def main() -> int:
    args = sys.argv[1:] or ["--once"]
    sys.stdout and sys.stdout.reconfigure(errors="replace")
    if args[0] == "--watch":
        watch()
        return 0
    if args[0] == "docx":
        found = verify_docx(Path(args[1]))
        print("\n".join(found) or "every drawing in the file passed the check")
        return 1 if found else 0
    if args[0] == "check":
        return run([Path(f) for f in args[1:]])
    return run(sorted((BUILDERS / "notes").glob("*.note")))


if __name__ == "__main__":
    sys.exit(main())
