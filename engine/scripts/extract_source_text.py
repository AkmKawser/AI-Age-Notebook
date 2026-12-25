"""Keep a small text copy of a course or book, so its big originals can stay online.

    python extract_source_text.py "FOLDER"                      make or refresh the text copy
    python extract_source_text.py "BOOK.pdf"                    the same for one file
    python extract_source_text.py "FOLDER" --search tlb fork    where each term appears
    python extract_source_text.py "FOLDER" --pictures "DMA"     save the pictures of matching lectures

The copy is kept in .ai-age-notebook/sources/ in your user folder, outside the repository,
because source material is not ours to publish. A file is read again only if it changed.
outline.md in the copy lists every file with its size and headings.
"""
import argparse
import base64
import json
import logging
import re
import sys
import time
from pathlib import Path

CACHE = Path.home() / ".ai-age-notebook" / "sources"
TEXT_TYPES = {".md", ".txt", ".srt", ".vtt"}
TYPES = TEXT_TYPES | {".pdf", ".docx"}
PICTURE = re.compile(r"data:image/(png|jpeg|jpg|gif|webp|svg\+xml);base64,([A-Za-z0-9+/=]+)")
DATA = re.compile(r"data:image/[^)\"'\s>]+|[A-Za-z0-9+/=]{300,}")


def clean(line: str) -> str:
    """A line without the pictures stored inside it."""
    return DATA.sub("", line) if len(line) > 300 else line


def source_files(folder: Path) -> list[Path]:
    """The files to copy. A '..._Full' file repeats the others, so it is left out."""
    if folder.is_file():  # one file was asked for by name
        return [folder]
    return sorted(p for p in folder.rglob("*")
                  if p.is_file() and p.suffix.lower() in TYPES and not p.stem.lower().endswith("_full"))


def read_text(path: Path) -> str:
    kind = path.suffix.lower()
    if kind in TEXT_TYPES:
        with path.open(encoding="utf-8", errors="replace") as f:
            return "".join(clean(line) for line in f)
    if kind == ".pdf":
        from pypdf import PdfReader
        logging.getLogger("pypdf").setLevel(logging.ERROR)
        return "\n".join(f"## Page {n}\n{page.extract_text() or ''}" for n, page in enumerate(PdfReader(path).pages, 1))
    from docx import Document
    return "\n".join(p.text for p in Document(str(path)).paragraphs)


def copy_name(folder: Path, path: Path) -> str:
    return path.relative_to(folder.parent if path == folder else folder).as_posix() + ".txt"


def extract(folder: Path, cache: Path) -> dict:
    cache.mkdir(parents=True, exist_ok=True)
    manifest = cache / "manifest.json"
    seen = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    files = source_files(folder)
    start, failed = time.time(), []
    for i, path in enumerate(files, 1):
        name, info = copy_name(folder, path), path.stat()
        mark = [info.st_size, int(info.st_mtime)]
        dest = cache / "text" / name
        if seen.get(name) != mark or not dest.exists():
            try:
                text = read_text(path)
            except Exception as error:  # one unreadable file must not stop the rest
                failed.append(f"{name}: {error}")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8", errors="replace")  # some PDFs hold half emoji characters
            seen[name] = mark
            manifest.write_text(json.dumps(seen, indent=1), encoding="utf-8")
        spent = time.time() - start
        print(f"[{'#' * (20 * i // len(files)):-<20}] {i}/{len(files)} ETA {spent / i * (len(files) - i):.0f}s",
              flush=True)
    write_outline(cache)
    for line in failed:
        print("could not read", line)
    return seen


def write_outline(cache: Path) -> None:
    lines = []
    for path in sorted((cache / "text").rglob("*.txt")):
        text = path.read_text(encoding="utf-8")
        heads = [m.strip() for m in re.findall(r"^#{1,4} +(.+)$", text, re.M) if not m.startswith(("Slide ", "Page "))]
        lines.append(f"- {path.relative_to(cache / 'text').as_posix()[:-4]} ({len(text.split())} words)")
        lines += [f"    - {h}" for h in heads[:12]]
    (cache / "outline.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def search(cache: Path, terms: list[str]) -> dict[str, list[tuple[str, int]]]:
    texts = {p.relative_to(cache / "text").as_posix()[:-4]: p.read_text(encoding="utf-8").lower()
             for p in (cache / "text").rglob("*.txt")}
    found = {}
    for term in terms:
        pattern = re.compile(r"\b" + re.escape(term.lower()))
        hits = [(name, len(pattern.findall(text))) for name, text in texts.items()]
        found[term] = sorted((h for h in hits if h[1]), key=lambda h: -h[1])
    return found


def pictures(folder: Path, cache: Path, match: str) -> int:
    """Save the pictures stored inside the lectures whose name contains `match`."""
    count = 0
    for path in source_files(folder):
        if path.suffix.lower() != ".md" or match.lower() not in path.stem.lower():
            continue
        out = cache / "pictures" / path.stem
        out.mkdir(parents=True, exist_ok=True)
        number = 0
        with path.open(encoding="utf-8", errors="replace") as f:
            for line in f:
                for kind, data in PICTURE.findall(line):
                    number += 1
                    suffix = {"jpeg": "jpg", "svg+xml": "svg"}.get(kind, kind)
                    (out / f"{number:03}.{suffix}").write_bytes(base64.b64decode(data))
        print(f"{number} pictures: {out}")
        count += number
    return count


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Keep a small text copy of a course or book.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--search", nargs="+")
    parser.add_argument("--pictures", metavar="LECTURE")
    args = parser.parse_args()
    one_file = args.folder.suffix.lower() in TYPES
    cache = CACHE / (args.folder.stem if one_file else args.folder.name)
    if args.folder.is_file() and not one_file:
        raise SystemExit(f"Cannot read {args.folder.name}. It reads: {' '.join(sorted(TYPES))}")
    if args.folder.exists():
        if args.pictures:
            if not pictures(args.folder, cache, args.pictures):
                print("No stored pictures in a lecture with that name.")
            return
        extract(args.folder, cache)
    elif args.pictures or not (cache / "text").exists():
        raise SystemExit(f"Not found: {args.folder}")
    if args.search:
        for term, hits in search(cache, args.search).items():
            total = sum(n for _, n in hits)
            print(f"{term}: {total}" + "".join(f"\n    {n:>4}  {name}" for name, n in hits[:3]))
    else:
        size = sum(p.stat().st_size for p in (cache / "text").rglob("*.txt"))
        print(f"Text copy: {cache} ({size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
