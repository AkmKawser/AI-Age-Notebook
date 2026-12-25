#!/usr/bin/env python3
"""Source index: remembers every source link so a later agent or session can find it.

The data is Ingestion/source_index.csv. It is kept in Git, and this repository is public (see AGENTS.md).

  add   --type Book|Course|Random|Web --subject S --name N (--link URL | --file PATH) [--owner O]
  find  TEXT            rows that contain TEXT in any field
  list  [--subject S]
  used  ID NOTE         record that note NOTE used the source with this id
"""
import argparse
import csv
import datetime
import hashlib
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

INDEX = Path(os.environ.get("SOURCE_INDEX") or Path(__file__).resolve().parents[2] / "Ingestion" / "source_index.csv")
FIELDS = ["id", "type", "subject", "name", "link", "file_id", "owner", "local_path", "added", "used_in"]
DRIVE_HOSTS = {"drive.google.com", "docs.google.com"}


def load():
    if not INDEX.exists():
        return []
    with INDEX.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(rows):
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    tmp = INDEX.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(INDEX)


def drive_id(link):
    if urlparse(link).hostname not in DRIVE_HOSTS:
        return ""
    found = re.search(r"/(?:d|folders)/([\w-]{10,})|[?&]id=([\w-]{10,})", link)
    return (found.group(1) or found.group(2)) if found else ""


def show(rows):
    if not rows:
        print("no sources found")
    for r in rows:
        print(f"[{r['id']}] {r['type']} | {r['subject']} | {r['name']} | {r['link'] or r['local_path']}"
              + (f" | used in: {r['used_in']}" if r["used_in"] else ""))


def add(args):
    if args.type in ("Book", "Course") and not (args.link and drive_id(args.link)):
        sys.exit(f"a {args.type} needs a Google Drive link")
    if args.type == "Web" and not (args.link or "").startswith(("http://", "https://")):
        sys.exit("a Web source needs a web link")
    if args.type == "Random" and bool(args.link) == bool(args.file):
        sys.exit("a Random source needs one of --link or --file")

    file_id, local_path = "", ""
    if args.file:
        path = Path(args.file).resolve()
        if not path.is_file():
            sys.exit(f"file not found: {path}")
        with path.open("rb") as f:
            file_id = "sha256:" + hashlib.file_digest(f, "sha256").hexdigest()
        home = Path.home()
        local_path = "~/" + path.relative_to(home).as_posix() if path.is_relative_to(home) else str(path)
    else:
        file_id = drive_id(args.link)

    rows = load()
    for r in rows:
        if (file_id and r["file_id"] == file_id) or (args.link and r["link"] == args.link):
            print("already in the index:")
            show([r])
            return
    row = {"id": str(max((int(r["id"]) for r in rows), default=0) + 1), "type": args.type,
           "subject": args.subject, "name": args.name, "link": args.link or "", "file_id": file_id,
           "owner": args.owner, "local_path": local_path, "added": datetime.date.today().isoformat(), "used_in": ""}
    save(rows + [row])
    print("added:")
    show([row])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("add")
    a.add_argument("--type", required=True, choices=["Book", "Course", "Random", "Web"])
    a.add_argument("--subject", required=True)
    a.add_argument("--name", required=True)
    a.add_argument("--link")
    a.add_argument("--file")
    a.add_argument("--owner", default="")
    sub.add_parser("find").add_argument("text")
    sub.add_parser("list").add_argument("--subject")
    u = sub.add_parser("used")
    u.add_argument("id")
    u.add_argument("note")
    args = parser.parse_args()

    if args.command == "add":
        add(args)
    elif args.command == "find":
        needle = args.text.lower()
        show([r for r in load() if needle in " ".join(r.values()).lower()])
    elif args.command == "list":
        show([r for r in load() if not args.subject or r["subject"].lower() == args.subject.lower()])
    else:
        rows = load()
        row = next((r for r in rows if r["id"] == args.id), None)
        if not row:
            sys.exit(f"no source with id {args.id}")
        notes = [n for n in row["used_in"].split("; ") if n]
        if args.note not in notes:
            row["used_in"] = "; ".join(notes + [args.note])
            save(rows)
        show([row])


if __name__ == "__main__":
    main()
