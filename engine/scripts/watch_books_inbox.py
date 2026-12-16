#!/usr/bin/env python3
"""
engine/scripts/watch_books_inbox.py
Watches System-Design/Ingestion/{Books,Courses,Random}/ for newly added files.
- --check [--json]: Instant check used automatically by the agent to trigger HITL.
- --watch [--interval 3] [--gui]: Continuous folder watcher across all 3 Ingestion channels.
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import route_books as rb


def scan_inbox() -> list[tuple[str, Path]]:
    return rb.list_inbox_items()


def check_once(as_json: bool = False) -> int:
    items = scan_inbox()
    targets_by_channel = {
        ch: [str(t.relative_to(rb.ROOT)) for t in rb.list_channel_targets(ch)]
        for ch in rb.CHANNELS
    }
    if as_json:
        payload = {
            "hitl_required": bool(items),
            "inbox_items": [{"channel": ch, "name": p.name} for ch, p in items],
            "targets": targets_by_channel,
        }
        print(json.dumps(payload, indent=2))
    else:
        if not items:
            print("Ingestion/{Books,Courses,Random}/ is empty. No HITL needed.")
        else:
            print(f"HITL_REQUIRED: Found {len(items)} unrouted item(s) in Ingestion/:")
            for ch, p in items:
                print(f"  - [{ch}] {p.name}")
    return 2 if items else 0


def gui_pick_and_route(channel: str, item_path: Path, targets: list[Path]):
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.title(f"Route [{channel}]: {item_path.name}")
    root.geometry("700x440")
    root.attributes("-topmost", True)

    tk.Label(root, text=f"New item in Ingestion/{channel}/: {item_path.name}", font=("Segoe UI", 11, "bold"), pady=8).pack()
    tk.Label(root, text="Select the destination topic folder:", font=("Segoe UI", 10)).pack()

    lb = tk.Listbox(root, font=("Consolas", 10), height=16, width=84)
    for i, t in enumerate(targets, 1):
        lb.insert(tk.END, f"{i:2d}. {t.relative_to(rb.ROOT)}")
    lb.pack(padx=12, pady=8, fill=tk.BOTH, expand=True)

    chosen = {"idx": None}

    def on_route():
        sel = lb.curselection()
        if sel:
            chosen["idx"] = sel[0] + 1
            root.destroy()

    ttk.Button(root, text="Route to Selected Topic", command=on_route).pack(pady=8)
    root.mainloop()

    if chosen["idx"] is not None:
        slug = rb.sanitize_slug(item_path.stem, 25)
        dest_dir = targets[chosen["idx"] - 1] / slug
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_name = rb.sanitize_filename(item_path.name, 30) if item_path.is_file() else item_path.name
        dest_path = dest_dir / dest_name
        item_path.replace(dest_path)
        print(f"ROUTED: Ingestion/{channel}/{item_path.name} -> {dest_path.relative_to(rb.ROOT)}", flush=True)


def watch_loop(interval: float, use_gui: bool):
    print(f"Watching {rb.INGESTION_INBOX}/{{Books,Courses,Random}} every {interval}s... (Ctrl+C to stop)", flush=True)
    seen = set()
    while True:
        items = scan_inbox()
        for ch, p in items:
            key = f"{ch}/{p.name}"
            if key not in seen:
                seen.add(key)
                targets = rb.list_channel_targets(ch)
                print(f"\n[HITL_REQUIRED] New item in Ingestion/{ch}/: {p.name}", flush=True)
                if use_gui:
                    gui_pick_and_route(ch, p, targets)
                else:
                    for i, t in enumerate(targets, 1):
                        print(f"  {i:2d}. {t.relative_to(rb.ROOT)}", flush=True)
                    print(f"Run: python engine/scripts/route_books.py --channel {ch} --file \"{p.name}\" --target-idx <N>", flush=True)
        seen = {f"{ch}/{p.name}" for ch, p in items}
        time.sleep(interval)


def main():
    ap = argparse.ArgumentParser(description="Auto-detect new items in System-Design/Ingestion/{Books,Courses,Random}/ and trigger HITL")
    ap.add_argument("--check", action="store_true", help="Check Ingestion/ once and exit 2 if HITL is required")
    ap.add_argument("--json", action="store_true", help="Output JSON (with --check)")
    ap.add_argument("--watch", action="store_true", help="Continuously watch Ingestion/ channels")
    ap.add_argument("--interval", type=float, default=3.0, help="Polling interval in seconds (with --watch)")
    ap.add_argument("--gui", action="store_true", help="Open native Windows topic-picker dialog when an item arrives")
    args = ap.parse_args()

    if args.watch:
        watch_loop(args.interval, args.gui)
    else:
        sys.exit(check_once(as_json=args.json))


if __name__ == "__main__":
    main()
