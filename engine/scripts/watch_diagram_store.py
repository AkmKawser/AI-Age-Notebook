"""Watcher for the diagram store (Rule 114).

Everything drawn for a note is kept, so it is reused and never redrawn differently:
icons (engine/diagram_style/icons/*.svg), shapes and layouts (the two library files) and
whole diagrams (their source text). The index of all three is engine/diagram_style/store.json.

    python watch_diagram_store.py --once         store what is new, refresh guide, gallery and index
    python watch_diagram_store.py --watch        keep doing that while the computer is on
    python watch_diagram_store.py check          report only; exit 1 if something is not stored
    python watch_diagram_store.py find WORD ...  search the store before drawing something new
"""

import importlib
import inspect
import json
import re
import socket
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
STYLE = SCRIPTS.parent / "diagram_style"
STORE, GUIDE, GALLERY = STYLE / "icons", STYLE / "ALEX_XU_STYLE.md", STYLE / "gallery.png"
INDEX = STYLE / "store.json"
BUILDERS = SCRIPTS / "gdocs_notes" / "networking"
RETIRED = {"net_lib.py", "build.py"}  # the old renderer, no longer used by any note
RAW_SHAPE = re.compile(r"<(path|circle|polygon|ellipse)\b")
START, END = "<!-- icon-store:start -->", "<!-- icon-store:end -->"
sys.path.insert(0, str(SCRIPTS))


def library():
    import alex_xu_patterns
    return importlib.reload(alex_xu_patterns)


def svg_file(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-32 -32 64 64">{body}</svg>\n'


def loose_drawings() -> list[str]:
    """Shapes drawn inside a note builder instead of the library: they would be lost and redrawn."""
    found = []
    for f in sorted(BUILDERS.glob("*.py")):
        if f.name in RETIRED:
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8").split("\n"), 1):
            if RAW_SHAPE.search(line):
                found.append(f"{f.name}:{n} draws its own shape; move it into alex_xu_patterns.ICONS")
    return found


def unsaved(icons: dict) -> list[str]:
    return [name for name, body in icons.items()
            if not (STORE / f"{name}.svg").exists()
            or (STORE / f"{name}.svg").read_text(encoding="utf-8") != svg_file(body)]


def shapes() -> dict:
    """Every drawing function in the two libraries, with its one-line meaning."""
    found = {}
    lib = library()
    for module in (lib.ax, lib):
        for name, f in sorted(vars(module).items()):
            if inspect.isfunction(f) and f.__module__ == module.__name__ and not name.startswith("_"):
                found[f"{module.__name__}.{name}{inspect.signature(f)}"] = (inspect.getdoc(f) or "").split("\n")[0]
    return found


def diagrams() -> list[dict]:
    """Every diagram written in a note, with the text that draws it again."""
    found = []
    for f in sorted((BUILDERS / "notes").glob("*.note")):
        lines = f.read_text(encoding="utf-8").split("\n")
        for i, line in enumerate(lines):
            m = re.match(r"@(\w+) (\w+) \| (.*)", line)
            if not m:
                continue
            data = []
            for x in lines[i + 1:]:
                if not x.startswith("  "):
                    break
                if not re.match(r"\s*(how|desc):", x):
                    data.append(x.strip())
            found.append({"note": f.stem, "key": m[2], "kind": m[1], "title": m[3], "data": data})
    return found


def index_text() -> str:
    return json.dumps({"icons": sorted(library().ICONS), "shapes": shapes(), "diagrams": diagrams()},
                      indent=1, ensure_ascii=False) + "\n"


def index_is_current() -> bool:
    """Compares the content, not the order: a reload keeps the old order of the functions."""
    return INDEX.exists() and json.loads(INDEX.read_text(encoding="utf-8")) == json.loads(index_text())


def find(words: list[str]) -> None:
    data = json.loads(INDEX.read_text(encoding="utf-8"))
    hit = lambda text: all(word.lower() in text.lower() for word in words)
    print("icons:", ", ".join(n for n in data["icons"] if hit(n)) or "none")
    for name, meaning in data["shapes"].items():
        if hit(name + " " + meaning):
            print("shape:", name, "-", meaning)
    for d in data["diagrams"]:
        if hit(d["title"] + " " + " ".join(d["data"])):
            print(f"diagram: {d['note']} {d['key']} @{d['kind']} | {d['title']}")


def problems() -> list[str]:
    """Used by the rules gate."""
    return [f"icon '{n}' is not saved in the store; run watch_icons.py --once" for n in unsaved(library().ICONS)] \
        + ([] if index_is_current()
           else ["the diagram index is out of date; run watch_diagram_store.py --once"]) \
        + loose_drawings()


def sync(redraw: bool = True) -> list[str]:
    lib = library()
    STORE.mkdir(parents=True, exist_ok=True)
    changed = unsaved(lib.ICONS)
    for name in changed:
        (STORE / f"{name}.svg").write_text(svg_file(lib.ICONS[name]), encoding="utf-8")
    listing = (f"{START}\nStored icons ({len(lib.ICONS)}), each also a file in `engine/diagram_style/icons/`: "
               f"{', '.join(sorted(lib.ICONS))}.\n{END}")
    text = GUIDE.read_text(encoding="utf-8")
    new = (re.sub(f"{START}.*?{END}", lambda _: listing, text, flags=re.S) if START in text
           else text.replace("## Catalogue by chapter\n", f"{listing}\n\n## Catalogue by chapter\n"))
    if new != text:
        GUIDE.write_text(new, encoding="utf-8")
    if not index_is_current():
        INDEX.write_text(index_text(), encoding="utf-8")
    if redraw and (changed or not GALLERY.exists()):
        lib.gallery(GALLERY)
    return changed


def watch() -> None:
    lock = socket.socket()
    try:
        lock.bind(("127.0.0.1", 47813))  # one instance only
    except OSError:
        return
    seen = None
    while True:
        try:
            files = [SCRIPTS / "alex_xu_patterns.py", SCRIPTS / "alex_xu_diagrams.py", *STORE.glob("*.svg"),
                     *(BUILDERS / "notes").glob("*.note")]
            stamp = sorted((str(f), f.stat().st_mtime_ns) for f in files)
            if stamp != seen:
                time.sleep(3)  # let the edit finish
                sync()
                seen = stamp
        except Exception as e:  # a half-saved file must not stop the watcher
            (Path.home() / "watch_diagram_store.log").open("a", encoding="utf-8").write(f"{time.ctime()} {e!r}\n")
        time.sleep(5)


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if arg == "--watch":
        watch()
        return 0
    if arg == "find":
        find(sys.argv[2:])
        return 0
    if arg == "--once":
        print(f"saved: {', '.join(sync()) or 'nothing new'}")
    found = problems()
    print("\n".join(found) or "diagram store: everything saved, no loose drawings")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
