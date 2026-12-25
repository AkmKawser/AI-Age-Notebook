"""Keeps the file documentation in step with the project folder and the Drive folder.

    python watch_documentation.py --watch     keep doing that while the computer is on
    python watch_documentation.py             write once

Writes documentation/reference/: every file with its purpose and use case.
The words come from the file itself (script docstring, note or page title) or from the rules in
documentation/descriptions.json. A file neither explains is listed in NEEDS-DESCRIPTION.md.

The Drive folder is read through Google Drive for desktop. Add the account that owns it there,
or put the folder's path in ~/.ai-age-notebook/drive_folder.txt. No Google key is used.
"""
import ast
import fnmatch
import json
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "documentation" / "reference"
RULES = REPO / "documentation" / "descriptions.json"
INDEX_DOCS = REPO / "topics" / "system-design"
DRIVE_SETTING = Path.home() / ".ai-age-notebook" / "drive_folder.txt"
LOG = Path.home() / "watch_documentation.log"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LIVE = "Source: live listing of the Drive folder."
PAGES = {"project": "Project files (rules, documentation, architecture, chat, settings)",
         "engine": "Engine (scripts, note sources, diagram style)",
         "topics": "Topics (the notes themselves)",
         "archived": "Archived (old work, kept for reference)"}


def repo_files() -> list:
    """Tracked and new files; ignored ones (private sources) are never listed."""
    out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                         cwd=REPO, capture_output=True, check=True, creationflags=NO_WINDOW).stdout
    names = out.decode("utf-8", "replace").split("\0")
    return sorted(n for n in names if n and (REPO / n).is_file() and not n.startswith("documentation/reference/"))


def own_words(path: Path) -> str:
    """What a file says about itself: docstring, TITLE line or first heading."""
    try:
        if path.suffix == ".py":
            doc = ast.get_docstring(ast.parse(path.read_text(encoding="utf-8-sig"))) or ""
            return " ".join(doc.split("\n\n")[0].split())
        if path.suffix in (".md", ".note", ".must", ".cover", ".ps1", ".gs"):
            for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines()[:30]:
                m = re.match(r"(TITLE:|# |// )\s*(.+)", line.strip())
                if m:
                    return m.group(2).strip()
    except (OSError, SyntaxError, ValueError):
        pass
    return ""


def cell(text: str) -> str:
    text = re.sub(r"\S+@\S+\.\w+|https?://(drive|docs)\.google\.com\S*", "(removed)", text)
    return text.replace("|", "/").replace("<", "&lt;")[:220]


def describe(name: str, rules: dict) -> tuple:
    """(purpose, use case). The first matching rule wins; a file's own words sharpen the purpose."""
    for pattern, purpose, use in rules["files"]:
        if fnmatch.fnmatchcase(name, pattern):
            if "{own}" in purpose:
                own = own_words(REPO / name)
                if not own:
                    continue
                purpose = purpose.replace("{own}", own)
            return purpose.replace("{stem}", Path(name).stem), use
    return "", ""


def folder_note(folder: str, rules: dict) -> str:
    return next((text for pattern, text in rules["folders"] if fnmatch.fnmatchcase(folder, pattern)), "")


def page_of(name: str) -> str:
    top = name.split("/")[0]
    return {"engine": "engine", "topics": "topics", "Archived": "archived"}.get(top, "project")


def project_pages(rules: dict) -> tuple:
    folders, missing, counts = {}, [], dict.fromkeys(PAGES, 0)
    for name in repo_files():
        purpose, use = describe(name, rules)
        if not purpose:
            missing.append(name)
        folder, _, leaf = name.rpartition("/")
        page = page_of(name)
        counts[page] += 1
        # files that share a purpose and use share one row
        folders.setdefault(page, {}).setdefault(folder, {}).setdefault((purpose, use), []).append(leaf)
    pages = {}
    for page, title in PAGES.items():
        lines = [f"# {title}", "", f"{counts[page]} files. Written by `engine/scripts/watch_documentation.py`; do not edit."]
        for folder in sorted(folders.get(page, {})):
            lines += ["", f"## `{folder or '(repository root)'}/`", ""]
            note = folder_note(folder, rules)
            if note:
                lines += [note, ""]
            lines += ["| File | Purpose | Use case |", "|---|---|---|"]
            for (purpose, use), leaves in sorted(folders[page][folder].items(), key=lambda item: item[1][0]):
                files = "<br>".join(f"`{leaf}`" for leaf in leaves)
                lines.append(f"| {files} | {cell(purpose) or 'Not described yet'} | {cell(use) or '-'} |")
        pages[f"files-{page}.md"] = "\n".join(lines) + "\n"
    pages["NEEDS-DESCRIPTION.md"] = "\n".join(
        ["# Files that still need a description", "",
         "Add a rule to `documentation/descriptions.json`, or give the file a docstring or title.", ""]
        + ([f"- `{n}`" for n in missing] or ["None. Every file is described."])) + "\n"
    return pages, counts, len(missing)


def drive_root():
    if DRIVE_SETTING.is_file():
        path = Path(DRIVE_SETTING.read_text(encoding="utf-8").strip())
        return path if path.is_dir() else None
    bases = [Path("C:/GDrive Folders")] + [Path(f"{d}:/") for d in "GHIJ"]
    for base in (b for b in bases if b.is_dir()):
        for pattern in ("My Drive/The Notebook", "My Drive/*/The Notebook",
                        "*/My Drive/The Notebook", "*/My Drive/*/The Notebook"):
            found = next((p for p in base.glob(pattern) if p.is_dir()), None)
            if found:
                return found
    return None


def drive_kind(path: Path) -> tuple:
    """(purpose, use case) from the naming convention in architecture/filenaming.md."""
    name = path.stem if path.is_file() else path.name
    topic = re.sub(r"^(Slides - |Case Study \d+ - |Project \d+ - |[\d.]+ )", "", name)
    if path.is_dir():
        if name.startswith("Slides - "):
            return f"Slide decks for the note {name[9:]}", "Revise the note as slides"
        if name.startswith("Case Study "):
            return f"Folder of the case study on {topic}", "Practise this system design question"
        if name.startswith("Project "):
            return f"Folder of the hands-on project {topic}", "Build it to practise the topic"
        return f"Folder for {topic}", "Holds the notes of this topic"
    if "Template" in name:
        return f"{name}: the method or comparison used for case studies", "Start any new case study from it"
    if name.startswith("Master Index"):
        return "Master Index: outline, source links and case studies", "Find any document and its status"
    if " - Overview" in name:
        return "Overview of its folder", "Read first, before the folder's notes"
    if path.suffix == ".gslides":
        return f"Slide deck: {topic}", "Revise one section"
    if path.suffix == ".gsheet":
        return f"Spreadsheet: {topic}", "Track or compare"
    if "Case Study" in name:
        return f"Case study note: {topic}", "Interview practice"
    return f"Note: {topic}", "Study this topic"


def index_snapshot() -> list:
    """Without the Drive folder, list what the Master Index copy in the repository records."""
    try:
        import docx
        path = next(p for p in INDEX_DOCS.glob("*Master Outline*.docx"))
        table = docx.Document(str(path)).tables[0]
    except (ImportError, StopIteration, OSError):
        return []
    lines = ["## Documents recorded in the Master Index", "",
             "| # | Folder | Document | Purpose | Status | Added on |", "|---|---|---|---|---|---|"]
    for row in table.rows[1:]:
        c = [x.text.strip() for x in row.cells]
        if len(c) >= 7 and c[0] != c[1]:
            folder = " / ".join(x for x in c[1:2] + c[2:3] if x)
            lines.append("| " + " | ".join(cell(v) for v in (c[0], folder, c[3], f"{c[4]} note", c[5], c[6])) + " |")
    return lines


def drive_page() -> str:
    head = ["# Google Drive: The Notebook", "", "Written by `engine/scripts/watch_documentation.py`; do not edit.", ""]
    root = drive_root()
    if root:
        lines = head + [LIVE, ""]
        folders = [root] + sorted(p for p in root.rglob("*") if p.is_dir() and ".trash" not in p.parts)
        for folder in folders:
            label = "/".join((root.name, *folder.relative_to(root).parts))
            purpose, use = drive_kind(folder) if folder != root else ("The project's Drive folder", "Holds every note")
            lines += [f"## `{label}/`", "", f"{cell(purpose)}. {use}.", ""]
            files = sorted(p for p in folder.iterdir() if p.is_file() and p.name.lower() != "desktop.ini")
            if files:
                lines += ["| File | Purpose | Use case |", "|---|---|---|"]
                lines += [f"| `{cell(f.name)}` | {cell(p)} | {u} |" for f in files for p, u in [drive_kind(f)]]
                lines.append("")
        return "\n".join(lines) + "\n"
    old = OUT / "drive.md"
    if old.is_file() and LIVE in old.read_text(encoding="utf-8"):
        return old.read_text(encoding="utf-8")  # keep the last live listing while Drive is away
    return "\n".join(head + [
        "**Not watching Drive yet.** The Drive folder is not on this computer. Add the account that owns it in "
        "Google Drive for desktop; the watcher then lists every folder and file by itself. Until then this page "
        "shows what the Master Index records.", ""] + index_snapshot()) + "\n"


def write_all() -> str:
    rules = json.loads(RULES.read_text(encoding="utf-8"))
    pages, counts, missing = project_pages(rules)
    pages["drive.md"] = drive_page()
    pages["README-reference.md"] = "\n".join(
        ["# File reference", "", "Every file in the project and the Drive folder, with its purpose and use case.",
         "", "| Page | Files |", "|---|---|"]
        + [f"| [{PAGES[p]}](files-{p}.md) | {counts[p]} |" for p in PAGES]
        + [f"| [Google Drive](drive.md) | {'live' if LIVE in pages['drive.md'] else 'from the Master Index'} |",
           f"| [Files needing a description](NEEDS-DESCRIPTION.md) | {missing} |"]) + "\n"
    pages["README-reference.md"] = pages["README-reference.md"]
    OUT.mkdir(parents=True, exist_ok=True)
    changed = 0
    for name, text in pages.items():
        target = OUT / ("INDEX.md" if name == "README-reference.md" else name)
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            target.write_text(text, encoding="utf-8", newline="\n")
            changed += 1
    return f"{sum(counts.values())} files, {missing} without a description, {changed} page(s) rewritten"


def watch() -> None:
    lock = socket.socket()
    try:
        lock.bind(("127.0.0.1", 47822))  # one instance only
    except OSError:
        return
    while True:
        try:
            result = write_all()
            if " 0 page(s)" not in result:
                with LOG.open("a", encoding="utf-8") as log:
                    log.write(f"{time.strftime('%F %T')} {result}\n")
        except Exception as error:  # a watcher must outlive one bad file
            with LOG.open("a", encoding="utf-8") as log:
                log.write(f"{time.strftime('%F %T')} {type(error).__name__}: {error}\n")
        time.sleep(30)


if __name__ == "__main__":
    if "--watch" in sys.argv:
        watch()
    else:
        print(write_all())
