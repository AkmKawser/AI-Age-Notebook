"""Diagram checker and watcher (Rule 115). No diagram is published before it has been measured.

After a diagram is drawn, the browser measures it again: no label under a step circle or an icon,
no label on another label, nothing cut by the canvas edge. A picture that passes is written into a
ledger, and the rules gate (watch_rules_gate.py) refuses any note holding a drawing that is not there.

    python watch_diagram_overlap.py --once            check the diagrams of every networking note
    python watch_diagram_overlap.py --watch           do that again whenever a drawing source changes
    python watch_diagram_overlap.py check A.note ...  check only these note sources
    python watch_diagram_overlap.py docx NOTE.docx    were all pictures in this file checked?

The ledger and the watcher report are in ~/.system-design-gate (outside the repository).
"""

import hashlib
import json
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


def check(page):
    return page.evaluate(JS)


def version() -> str:
    """A changed checker cancels every earlier pass."""
    return hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()[:12]


def ledger() -> dict:
    try:
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def approve(page, png: Path, name: str) -> None:
    """Call with the drawing still on the page, after its picture file is final. Raises on any defect."""
    found = check(page)
    if found:
        raise AssertionError(f"Rule 115: diagram {name} failed the check: {found}")
    data = ledger()
    data[hashlib.sha256(png.read_bytes()).hexdigest()] = version()
    HOME.mkdir(exist_ok=True)
    LEDGER.write_text(json.dumps(data), encoding="utf-8")


def verify_docx(path: Path) -> list[str]:
    """Used by the rules gate: every PNG in the file must have passed the current checker."""
    passed, now = ledger(), version()
    with zipfile.ZipFile(path) as z:
        bad = [n.split("/")[-1] for n in z.namelist()
               if n.startswith("word/media/") and n.lower().endswith(".png")
               and passed.get(hashlib.sha256(z.read(n)).hexdigest()) != now]
    return [f"Rule 115: {len(bad)} drawing(s) never passed the diagram check ({', '.join(bad[:5])}); "
            "build the note again so each diagram is measured"] if bad else []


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
