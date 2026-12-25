"""Keeps the architecture pictures and the README in step with the project.

    python watch_architecture.py --watch     keep doing that while the computer is on
    python watch_architecture.py --once      redraw what changed, then report
    python watch_architecture.py check       report only; exit 1 if something is missing

A picture is redrawn when its source (or a file its numbers come from) changes.
Words are never written by this script: what README.md or the folder picture is missing
is reported, and announced to the agents, who write it.
"""
import csv
import hashlib
import json
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "engine" / "scripts"
DRAWERS = SCRIPTS / "architecture_diagrams"
CATALOG = REPO / "engine" / "scripts_catalog.csv"
STATE = REPO / ".agents_live" / "architecture_state.json"
LOG = Path.home() / "watch_architecture.log"
EXTRA_INPUTS = {"script_categories": [CATALOG]}
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def log(message: str) -> None:
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{time.ctime()} {message}\n")


def fingerprint(drawer: Path) -> str:
    digest = hashlib.sha256()
    for path in [drawer, DRAWERS / "copyright_mark.py", *EXTRA_INPUTS.get(drawer.stem, [])]:
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


def redraw() -> list[str]:
    """Run every drawing script whose inputs changed. A failed one is tried again next time."""
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    drawn = []
    for drawer in sorted(DRAWERS.glob("*.py")):
        if drawer.stem == "copyright_mark":
            continue
        mark = fingerprint(drawer)
        if state.get(drawer.stem) == mark:
            continue
        python = Path(sys.executable).with_name("python.exe")
        run = subprocess.run([str(python if python.exists() else sys.executable), str(drawer)], cwd=REPO,
                             capture_output=True, text=True, errors="replace", creationflags=NO_WINDOW)
        if run.returncode:
            log(f"{drawer.name} failed: {run.stderr.strip()[-500:]}")
            continue
        state[drawer.stem] = mark
        drawn.append(drawer.stem)
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(state, indent=1), encoding="utf-8")
    return drawn


def tracked_folders() -> list[str]:
    run = subprocess.run(["git", "ls-tree", "-d", "--name-only", "HEAD"], cwd=REPO,
                         capture_output=True, text=True, creationflags=NO_WINDOW)
    return [name for name in run.stdout.split() if not name.startswith(".")]


def missing() -> list[str]:
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    folders = (DRAWERS / "folder_structure.py").read_text(encoding="utf-8")
    problems = []
    for name in tracked_folders():
        if f"{name}/" not in readme:
            problems.append(f"README.md does not show the folder {name}/")
        if f'"{name}/"' not in folders:
            problems.append(f"folder_structure.py does not draw the folder {name}/")
    for picture in (REPO / "architecture" / "architecture image").glob("*.png"):
        if picture.name not in readme:
            problems.append(f"README.md does not show the picture {picture.name}")
    starter = (SCRIPTS / "start_watchers.ps1").read_text(encoding="utf-8")
    # names, as set in architecture/filenaming.md
    for name in re.findall(r"scripts\\([\w-]+\.py)", starter):
        if not name.startswith("watch_"):
            problems.append(f"background watcher {name} is not named watch_<what>.py")
    for watcher in sorted(set(re.findall(r"watch_\w+\.py", starter))):
        if watcher not in readme:
            problems.append(f"README.md does not list the watcher {watcher}")
    with CATALOG.open(encoding="utf-8-sig") as f:
        listed = {row["path"] for row in csv.DictReader(f)}
    for path in SCRIPTS.rglob("*"):
        rel = path.relative_to(REPO).as_posix()
        if path.suffix in {".py", ".ps1", ".gs"} and "cache" not in path.parts and "__pycache__" not in path.parts and rel not in listed:
            problems.append(f"the script catalog does not list {rel}")
        if path.suffix in {".py", ".ps1"} and "cache" not in path.parts and not re.fullmatch(r"[a-z0-9_]+", path.stem):
            problems.append(f"{rel} is not named in lowercase snake_case")
    return sorted(problems)


def announce(text: str) -> None:
    subprocess.run([sys.executable, str(SCRIPTS / "watch_agent_activity.py"), "say", "--agent", "architecture-watcher", text],
                   cwd=REPO, capture_output=True, creationflags=NO_WINDOW)


def once(previous: list[str]) -> list[str]:
    drawn = redraw()
    if drawn:
        log(f"redrawn: {', '.join(drawn)}")
        announce(f"redrew {', '.join(drawn)}; check that README.md and architecture/ still describe them")
    problems = missing()
    new = [p for p in problems if p not in previous]
    if new:
        log("; ".join(new))
        announce("please update: " + "; ".join(new[:5]))
    return problems


def watch() -> None:
    lock = socket.socket()
    try:
        lock.bind(("127.0.0.1", 47821))  # one instance only
    except OSError:
        return
    log("watcher started")
    seen: list[str] = []
    while True:
        try:
            seen = once(seen)
        except Exception as error:  # a background watcher must not die on one bad file
            log(repr(error))
        time.sleep(30)


def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else "--once"
    if command == "--watch":
        watch()
        return
    if command == "--once":
        print("redrawn:", ", ".join(redraw()) or "nothing")
    problems = missing()
    print("\n".join(problems) or "README, folder picture and catalog are complete.")
    if command == "check" and problems:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
