"""Watcher for the diagram icon store (Rule 114).

Every icon that is ever drawn must be kept so it is reused and never redrawn differently.

    python watch_icons.py --once     save new icons, refresh the guide and gallery, report problems
    python watch_icons.py --watch    keep doing that while the computer is on
    python watch_icons.py check      report only; exit 1 if something is not stored

The store is engine/diagram_style/icons/<name>.svg. alex_xu_patterns loads every file in it, so an
icon survives even if its drawing code is later removed.
"""

import importlib
import re
import socket
import sys
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
STYLE = SCRIPTS.parent / "diagram_style"
STORE, GUIDE, GALLERY = STYLE / "icons", STYLE / "ALEX_XU_STYLE.md", STYLE / "gallery.png"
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


def problems() -> list[str]:
    """Used by the rules gate."""
    return [f"icon '{n}' is not saved in the store; run watch_icons.py --once" for n in unsaved(library().ICONS)] \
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
            files = [SCRIPTS / "alex_xu_patterns.py", *STORE.glob("*.svg")]
            stamp = sorted((str(f), f.stat().st_mtime_ns) for f in files)
            if stamp != seen:
                time.sleep(3)  # let the edit finish
                sync()
                seen = stamp
        except Exception as e:  # a half-saved file must not stop the watcher
            (Path.home() / "watch_icons.log").open("a", encoding="utf-8").write(f"{time.ctime()} {e!r}\n")
        time.sleep(5)


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if arg == "--watch":
        watch()
        return 0
    if arg == "--once":
        print(f"saved: {', '.join(sync()) or 'nothing new'}")
    found = problems()
    print("\n".join(found) or "icon store: all icons saved, no loose drawings")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
