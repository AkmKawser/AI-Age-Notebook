#!/usr/bin/env python3
"""
engine/scripts/watch_books_inbox.py
Watches System-Design/Books/ for newly added PDFs/books.
- --check [--json]: Instant check used automatically by the agent to trigger HITL.
- --watch [--interval 3]: Continuous folder watcher; when a new PDF appears,
  prints HITL_REQUIRED and optionally opens a native Windows topic-picker dialog (--gui).
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import route_books as rb

BOOK_EXTS = {".pdf", ".epub", ".mobi", ".djvu"}


def scan_inbox() -> list[Path]:
    return [p for p in rb.list_inbox_books() if p.suffix.lower() in BOOK_EXTS]


def check_once(as_json: bool = False) -> int:
    books = scan_inbox()
    targets = rb.list_book_targets()
    if as_json:
        payload = {
            "hitl_required": bool(books),
            "inbox_books": [str(b.name) for b in books],
            "targets": [str(t.relative_to(rb.ROOT)) for t in targets],
        }
        print(json.dumps(payload, indent=2))
    else:
        if not books:
            print("Books/ inbox is empty. No HITL needed.")
        else:
            print(f"HITL_REQUIRED: Found {len(books)} unrouted book(s) in Books/:")
            for b in books:
                print(f"  - {b.name}")
            print("Valid destinations:")
            for i, t in enumerate(targets, 1):
                print(f"  {i:2d}. {t.relative_to(rb.ROOT)}")
    return 2 if books else 0


def gui_pick_and_route(book_path: Path, targets: list[Path]):
    import tkinter as tk
    from tkinter import ttk, simpledialog

    root = tk.Tk()
    root.title(f"Route Book: {book_path.name}")
    root.geometry("680x440")
    root.attributes("-topmost", True)

    tk.Label(root, text=f"New book detected in Books/: {book_path.name}", font=("Segoe UI", 11, "bold"), pady=8).pack()
    tk.Label(root, text="Select the destination topic folder (Rule 16):", font=("Segoe UI", 10)).pack()

    lb = tk.Listbox(root, font=("Consolas", 10), height=16, width=82)
    for i, t in enumerate(targets, 1):
        lb.insert(tk.END, f"{i:2d}. {t.relative_to(rb.ROOT)}")
    lb.pack(padx=12, pady=8, fill=tk.BOTH, expand=True)

    chosen = {"idx": None}

    def on_route():
        sel = lb.curselection()
        if sel:
            chosen["idx"] = sel[0] + 1
            root.destroy()

    ttk.Button(root, text="Route Book to Selected Topic", command=on_route).pack(pady=8)
    root.mainloop()

    if chosen["idx"] is not None:
        slug = rb.sanitize_slug(book_path.stem, 25)
        dest_dir = targets[chosen["idx"] - 1] / slug
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / rb.sanitize_pdf_name(book_path.name, 30)
        book_path.replace(dest_path)
        print(f"ROUTED: {book_path.name} -> {dest_path.relative_to(rb.ROOT)}", flush=True)


def watch_loop(interval: float, use_gui: bool):
    print(f"Watching {rb.BOOKS_INBOX} every {interval}s for new PDFs... (Ctrl+C to stop)", flush=True)
    seen = set()
    while True:
        books = scan_inbox()
        targets = rb.list_book_targets()
        for b in books:
            if b.name not in seen:
                seen.add(b.name)
                print(f"\n[HITL_REQUIRED] New book detected in Books/: {b.name}", flush=True)
                if use_gui:
                    gui_pick_and_route(b, targets)
                else:
                    for i, t in enumerate(targets, 1):
                        print(f"  {i:2d}. {t.relative_to(rb.ROOT)}", flush=True)
                    print(f"Run: python engine/scripts/route_books.py --file \"{b.name}\" --target-idx <N>", flush=True)
        seen = {b.name for b in books}
        time.sleep(interval)


def main():
    ap = argparse.ArgumentParser(description="Auto-detect new books in System-Design/Books/ and trigger HITL")
    ap.add_argument("--check", action="store_true", help="Check Books/ once and exit 2 if HITL is required")
    ap.add_argument("--json", action="store_true", help="Output JSON (with --check)")
    ap.add_argument("--watch", action="store_true", help="Continuously watch Books/ for new PDFs")
    ap.add_argument("--interval", type=float, default=3.0, help="Polling interval in seconds (with --watch)")
    ap.add_argument("--gui", action="store_true", help="Open native Windows topic-picker dialog when a PDF arrives")
    args = ap.parse_args()

    if args.watch:
        watch_loop(args.interval, args.gui)
    else:
        sys.exit(check_once(as_json=args.json))


if __name__ == "__main__":
    main()
