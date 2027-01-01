#!/usr/bin/env python3
"""
engine/scripts/route_books.py
Scans Multi-Agent-Notebook/Ingestion/Random/ for newly uploaded files,
lists valid topics/**/Data_Ingestion/<Channel> targets for HITL selection, and
routes the chosen file into its target Data_Ingestion/<Channel>/<short_slug>/ folder.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
INGESTION_INBOX = ROOT / "Ingestion"
CHANNELS = ("Books", "Courses", "Random")
INBOX_CHANNELS = ("Random",)  # books and courses arrive as Drive links (Rule 128)
TOPICS_DIR = ROOT / "topics"


def list_inbox_items(channel: str | None = None) -> list[tuple[str, Path]]:
    chans = (channel,) if channel else INBOX_CHANNELS
    items = []
    for ch in chans:
        d = INGESTION_INBOX / ch
        if d.exists():
            for p in sorted(d.iterdir()):
                if not p.name.startswith(".") and p.name != "README.md":
                    items.append((ch, p))
    return items


def list_channel_targets(channel: str = "Books") -> list[Path]:
    return sorted(p for p in TOPICS_DIR.rglob(channel) if p.is_dir() and p.parent.name == "Data_Ingestion")


def list_book_targets() -> list[Path]:
    return list_channel_targets("Books")


def list_inbox_books() -> list[Path]:
    return [p for _, p in list_inbox_items("Books") if p.is_file()]


def sanitize_slug(name: str, max_len: int = 25) -> str:
    s = re.sub(r"[^A-Za-z0-9_]+", "_", name).strip("_")
    return s[:max_len] or "Item"


def sanitize_filename(name: str, max_len: int = 30) -> str:
    p = Path(name)
    stem = re.sub(r"[^A-Za-z0-9_]+", "_", p.stem).strip("_")
    ext = p.suffix.lower()
    max_stem = max(1, max_len - len(ext))
    return f"{stem[:max_stem]}{ext}"


def sanitize_pdf_name(name: str, max_len: int = 30) -> str:
    return sanitize_filename(name, max_len)


def main():
    ap = argparse.ArgumentParser(description="Route items from Multi-Agent-Notebook/Ingestion/<Channel>/ into topics/**/Data_Ingestion/<Channel>/")
    ap.add_argument("--list", action="store_true", help="List inbox items and valid topic destinations")
    ap.add_argument("--channel", choices=INBOX_CHANNELS, default="Random", help="Ingestion channel (Random)")
    ap.add_argument("--file", help="Filename or folder inside Multi-Agent-Notebook/Ingestion/<Channel>/ to route")
    ap.add_argument("--target-idx", type=int, help="1-based index of target folder from --list")
    ap.add_argument("--slug", help="Short folder slug (<=25 chars, Rule 16)")
    args = ap.parse_args()

    if args.list or (not args.file):
        all_items = list_inbox_items()
        print(f"=== INGESTION INBOX: {INGESTION_INBOX} ({len(all_items)} item(s)) ===")
        for ch, p in all_items:
            print(f"  - [{ch}] {p.name}")
        targets = list_channel_targets(args.channel)
        print(f"\n=== VALID {args.channel.upper()} DESTINATIONS ({len(targets)}) ===")
        for i, t in enumerate(targets, 1):
            print(f"  {i:2d}. {t.relative_to(ROOT)}")
        return

    src = INGESTION_INBOX / args.channel / args.file
    if not src.exists():
        print(f"ERROR: Not found in Ingestion/{args.channel}/: {src}", file=sys.stderr)
        sys.exit(1)
    targets = list_channel_targets(args.channel)
    if args.target_idx is None or not (1 <= args.target_idx <= len(targets)):
        print(f"ERROR: --target-idx must be between 1 and {len(targets)}", file=sys.stderr)
        sys.exit(1)

    dest_parent = targets[args.target_idx - 1]
    slug = sanitize_slug(args.slug or src.stem, 25)
    dest_dir = dest_parent / slug
    dest_dir.mkdir(parents=True, exist_ok=True)
    if src.is_file():
        clean_name = sanitize_filename(src.name, 30)
        dest_path = dest_dir / clean_name
    else:
        dest_path = dest_dir / src.name
    shutil.move(str(src), str(dest_path))
    print(f"ROUTED: {src.relative_to(ROOT)} -> {dest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
