#!/usr/bin/env python3
"""
engine/scripts/route_books.py
Scans System-Design/Books/ for newly uploaded random books, lists all valid
topics/**/Data_Ingestion/Books targets for HITL selection, and routes the chosen
book into its target Data_Ingestion/Books/<short_slug>/ folder (Rule 16).
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
BOOKS_INBOX = ROOT / "Books"
TOPICS_DIR = ROOT / "topics"


def list_inbox_books() -> list[Path]:
    if not BOOKS_INBOX.exists():
        return []
    return sorted(
        p for p in BOOKS_INBOX.iterdir()
        if p.is_file() and not p.name.startswith(".")
    )


def list_book_targets() -> list[Path]:
    return sorted(p for p in TOPICS_DIR.rglob("Books") if p.is_dir() and p.parent.name == "Data_Ingestion")


def sanitize_slug(name: str, max_len: int = 25) -> str:
    s = re.sub(r"[^A-Za-z0-9_]+", "_", name).strip("_")
    return s[:max_len] or "Book"


def sanitize_pdf_name(name: str, max_len: int = 30) -> str:
    p = Path(name)
    stem = re.sub(r"[^A-Za-z0-9_]+", "_", p.stem).strip("_")
    ext = p.suffix.lower() or ".pdf"
    max_stem = max(1, max_len - len(ext))
    return f"{stem[:max_stem]}{ext}"


def main():
    ap = argparse.ArgumentParser(description="Route books from System-Design/Books/ into topics/**/Data_Ingestion/Books/")
    ap.add_argument("--list", action="store_true", help="List inbox books and valid topic destinations")
    ap.add_argument("--file", help="Filename inside System-Design/Books/ to route")
    ap.add_argument("--target-idx", type=int, help="1-based index of target Books folder from --list")
    ap.add_argument("--slug", help="Short folder slug (<=25 chars, Rule 16)")
    args = ap.parse_args()

    inbox = list_inbox_books()
    targets = list_book_targets()

    if args.list or (not args.file):
        print(f"=== INBOX: {BOOKS_INBOX} ({len(inbox)} file(s)) ===")
        for f in inbox:
            print(f"  - {f.name}")
        print(f"\n=== VALID TOPIC DESTINATIONS ({len(targets)}) ===")
        for i, t in enumerate(targets, 1):
            print(f"  {i:2d}. {t.relative_to(ROOT)}")
        return

    src = BOOKS_INBOX / args.file
    if not src.exists():
        print(f"ERROR: Not found in Books/: {src}", file=sys.stderr)
        sys.exit(1)
    if args.target_idx is None or not (1 <= args.target_idx <= len(targets)):
        print(f"ERROR: --target-idx must be between 1 and {len(targets)}", file=sys.stderr)
        sys.exit(1)

    dest_books = targets[args.target_idx - 1]
    slug = sanitize_slug(args.slug or src.stem, 25)
    clean_file = sanitize_pdf_name(src.name, 30)
    dest_dir = dest_books / slug
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / clean_file
    shutil.move(str(src), str(dest_path))
    print(f"ROUTED: {src.relative_to(ROOT)} -> {dest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
