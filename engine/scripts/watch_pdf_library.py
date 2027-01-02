"""Track PDF books inside shared Google Drive folders (added, renamed, moved, modified, deleted).

Monitors every Google Drive folder listed in `engine/state/pdf_library_watch_config.json`.
Tracks PDF files ONLY (keyed by immutable Drive File ID so renames and folder moves are
distinguished accurately from deletes and adds). Never modifies, deletes, or restores any
Drive file (Rule 135).

Outputs:
  - engine/state/pdf_library_snapshot.json   Latest full snapshot of tracked PDF books
  - engine/state/pdf_library_events.jsonl    Append-only log of ADDED/RENAMED/MOVED/MODIFIED/DELETED
  - engine/state/pdf_library_status.md       Human-readable status report & change summary

Usage:
  python engine/scripts/watch_pdf_library.py --once
  python engine/scripts/watch_pdf_library.py --add-folder <DRIVE_FOLDER_ID> --label "Name" --subject "AI"
  python engine/scripts/watch_pdf_library.py --interval 300
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STATE = REPO / "engine" / "state"
CONFIG_PATH = STATE / "pdf_library_watch_config.json"
SNAPSHOT_PATH = STATE / "pdf_library_snapshot.json"
EVENTS_PATH = STATE / "pdf_library_events.jsonl"
STATUS_PATH = STATE / "pdf_library_status.md"
NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def now_iso() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")


def load_json(path: Path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8-sig"))
        except Exception:
            return default
    return default


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def gdrive_ls(folder_id: str, account: str = "kawserreading@gmail.com") -> list[dict]:
    """List one Drive folder via bare gdrive CLI with pacing and 403 backoff."""
    env = os.environ.copy()
    if account:
        env["AGY_ACCOUNT"] = account
    cmd = ["gdrive", "readonly", "ls", folder_id, "--max", "200", "--json"]
    for attempt in range(4):
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            creationflags=NO_WINDOW,
        )
        if res.returncode == 0:
            raw = (res.stdout or "").strip()
            if not raw:
                return []
            parsed = json.loads(raw)
            if isinstance(parsed, list):
                return parsed
            if isinstance(parsed, dict) and isinstance(parsed.get("files"), list):
                return parsed["files"]
            return []
        err = (res.stderr or res.stdout or "")
        if "no credentials" in err.lower():
            raise RuntimeError(
                "gdrive CLI has no active credentials in this shell. "
                "Run inside Antigravity PowerShell or sign in via gdrive plugin."
            )
        wait = 15 * (2 ** attempt)
        print(f"  [retry {attempt+1}] {folder_id} waiting {wait}s: {err.strip()[:120]}", flush=True)
        time.sleep(wait)
    raise RuntimeError(f"Failed to list Drive folder {folder_id} after retries.")


def scan_pdf_folder(root_id: str, root_label: str, subject: str, account: str) -> dict[str, dict]:
    """Recursively list PDF files ONLY inside one Drive folder."""
    found: dict[str, dict] = {}

    def walk(fid: str, rel: str):
        items = gdrive_ls(fid, account=account)
        time.sleep(1.0)
        for it in items:
            name = it.get("name", "")
            mime = it.get("mimeType", "")
            item_id = it.get("id", "")
            if mime == "application/vnd.google-apps.folder":
                sub = f"{rel}/{name}" if rel else name
                walk(item_id, sub)
                continue
            if mime == "application/pdf" or name.lower().endswith(".pdf"):
                found[item_id] = {
                    "id": item_id,
                    "name": name,
                    "rel_dir": rel,
                    "root_id": root_id,
                    "root_label": root_label,
                    "subject": subject,
                    "size": str(it.get("size", "")),
                    "modifiedTime": it.get("modifiedTime", ""),
                }

    walk(root_id, "")
    return found


def diff_snapshots(old_books: dict[str, dict], new_books: dict[str, dict], stamp: str) -> list[dict]:
    """Compare previous and current PDF snapshots keyed by immutable Drive File ID."""
    events = []
    old_ids = set(old_books.keys())
    new_ids = set(new_books.keys())

    for fid in sorted(new_ids - old_ids):
        b = new_books[fid]
        events.append({"ts": stamp, "event": "ADDED", "id": fid, "name": b["name"], "rel_dir": b["rel_dir"], "root": b["root_label"]})

    for fid in sorted(old_ids - new_ids):
        b = old_books[fid]
        events.append({"ts": stamp, "event": "DELETED", "id": fid, "name": b["name"], "rel_dir": b["rel_dir"], "root": b["root_label"]})

    for fid in sorted(old_ids & new_ids):
        o, n = old_books[fid], new_books[fid]
        if o.get("name") != n.get("name"):
            events.append({"ts": stamp, "event": "RENAMED", "id": fid, "old_name": o.get("name"), "new_name": n.get("name"), "rel_dir": n["rel_dir"], "root": n["root_label"]})
        if o.get("rel_dir") != n.get("rel_dir"):
            events.append({"ts": stamp, "event": "MOVED", "id": fid, "name": n["name"], "old_dir": o.get("rel_dir"), "new_dir": n.get("rel_dir"), "root": n["root_label"]})
        if o.get("size") != n.get("size") or (o.get("modifiedTime") and n.get("modifiedTime") and o.get("modifiedTime") != n.get("modifiedTime")):
            events.append({"ts": stamp, "event": "MODIFIED", "id": fid, "name": n["name"], "old_size": o.get("size"), "new_size": n.get("size"), "root": n["root_label"]})

    return events


def write_status_md(cfg: dict, books: dict[str, dict], events: list[dict], stamp: str):
    counts = {"ADDED": 0, "RENAMED": 0, "MOVED": 0, "MODIFIED": 0, "DELETED": 0}
    for e in events:
        counts[e["event"]] = counts.get(e["event"], 0) + 1

    lines = [
        "# PDF Book Library Watch Status",
        "",
        f"- **Last scan:** `{stamp}`",
        f"- **Total tracked PDFs:** **{len(books)}**",
        f"- **Changes this scan:** Added `{counts['ADDED']}` · Renamed `{counts['RENAMED']}` · Moved `{counts['MOVED']}` · Modified `{counts['MODIFIED']}` · Deleted `{counts['DELETED']}`",
        "",
        "## Watched Folders",
        "",
        "| Label | Account | Subject | Drive Folder ID |",
        "|---|---|---|---|",
    ]
    for f in cfg.get("folders", []):
        lines.append(f"| `{f['label']}` | `{f.get('account', 'kawserrabbi3@gmail.com')}` | {f.get('subject', '—')} | `{f['id']}` |")

    lines += ["", "## Recent Events (Last 30)", ""]
    recent = []
    if EVENTS_PATH.exists():
        raw_lines = [l for l in EVENTS_PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
        for l in raw_lines[-30:]:
            try:
                recent.append(json.loads(l))
            except Exception:
                pass
    if not recent:
        lines.append("_No changes recorded yet since baseline snapshot._")
    else:
        for e in reversed(recent):
            ev = e["event"]
            if ev == "RENAMED":
                lines.append(f"- `{e['ts']}` **RENAMED** (`{e['root']}`): `{e['old_name']}` → `{e['new_name']}`")
            elif ev == "MOVED":
                lines.append(f"- `{e['ts']}` **MOVED** (`{e['root']}`): `{e['name']}` (`{e['old_dir'] or '/'}` → `{e['new_dir'] or '/'}`)")
            else:
                lines.append(f"- `{e['ts']}` **{ev}** (`{e['root']}`): `{e.get('rel_dir') or '/'}/{e['name']}` (`{e['id']}`)")

    lines += ["", f"## Full Tracked PDF List ({len(books)})", "", "| Folder | PDF Filename | Size | Drive ID |", "|---|---|---|---|"]
    for b in sorted(books.values(), key=lambda x: (x["root_label"], x["rel_dir"], x["name"].lower())):
        try:
            mb = f"{int(b['size']) / (1024 * 1024):.1f} MB"
        except Exception:
            mb = b.get("size", "")
        lines.append(f"| `{b['root_label']}/{b['rel_dir']}` | `{b['name']}` | {mb} | `{b['id']}` |")

    STATUS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _iso_utc_to_local_12h(iso_str: str) -> str:
    s = str(iso_str or "").strip()
    if not s:
        return ""
    try:
        dt = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        if dt.tzinfo is not None:
            dt = dt.astimezone()
        return dt.strftime("%Y-%m-%d %I:%M:%S %p")
    except Exception:
        return s


def _clean_title_from_filename(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"^\[BEST\]\s*", "", stem, flags=re.I)
    return stem.replace("_", " ").replace("-", " ").strip()


def run_from_json(json_path: str):
    """Ingest a pre-scanned PowerShell JSON list (PDFs only), diff, and update status files."""
    cfg = load_json(CONFIG_PATH, {"folders": [], "poll_seconds": 300, "pdf_only": True})
    old_snap = load_json(SNAPSHOT_PATH, {"books": {}})
    old_books = old_snap.get("books", {})
    is_baseline = not SNAPSHOT_PATH.exists()

    raw = json.loads(Path(json_path).read_text(encoding="utf-8-sig"))
    items = raw if isinstance(raw, list) else raw.get("books", [])
    default_folder = cfg["folders"][0] if cfg.get("folders") else {"id": "", "label": "Unknown", "subject": ""}
    new_books: dict[str, dict] = {}
    for it in items:
        name = it.get("name", "")
        if it.get("is_folder") or not name.lower().endswith(".pdf"):
            continue
        fid = it["id"]
        prev_b = old_books.get(fid, {})
        new_books[fid] = {
            "id": fid,
            "name": name,
            "title": it.get("title") or prev_b.get("title") or _clean_title_from_filename(name),
            "author": it.get("author") or prev_b.get("author") or "—",
            "rel_dir": it.get("rel_dir", "") or "",
            "root_id": it.get("root_id", default_folder["id"]),
            "root_label": it.get("root_label", default_folder["label"]),
            "account": it.get("account", default_folder.get("account", "kawserrabbi3@gmail.com")),
            "subject": it.get("subject", default_folder.get("subject", "")),
            "size": str(it.get("size", "")),
            "createdTime": it.get("createdTime") or prev_b.get("createdTime") or "",
            "modifiedTime": it.get("modifiedTime", ""),
        }

    stamp = now_iso()
    events = [] if is_baseline else diff_snapshots(old_books, new_books, stamp)
    counts = {"ADDED": 0, "RENAMED": 0, "MOVED": 0, "MODIFIED": 0, "DELETED": 0}
    for e in events:
        counts[e["event"]] = counts.get(e["event"], 0) + 1

    # Preserve last non-zero batch diff & newly added books so UI never goes blank on quiet polls
    prev_count = len(old_books) if not is_baseline else old_snap.get("prev_count", len(new_books))
    recent_added = list(old_snap.get("recent_added_books", []))
    if events:
        EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        with EVENTS_PATH.open("a", encoding="utf-8") as ef:
            for e in events:
                ef.write(json.dumps(e, ensure_ascii=False) + "\n")
        live_events = REPO / ".agents_live" / "events.jsonl"
        try:
            live_events.parent.mkdir(parents=True, exist_ok=True)
            with live_events.open("a", encoding="utf-8") as lf:
                for e in events:
                    lf.write(json.dumps({
                        "t": time.time(),
                        "kind": "pdf_library",
                        "what": f"{e['event']} ({e.get('root','')}): {e.get('name') or e.get('new_name','')}",
                        "agent": "pdf-library-watcher",
                        "session": "",
                    }, ensure_ascii=False) + "\n")
        except Exception:
            pass
        newly_added_now = []
        for e in events:
            if e["event"] == "ADDED":
                nb = new_books.get(e["id"], {})
                ct_iso = nb.get("createdTime") or nb.get("modifiedTime") or ""
                newly_added_now.append({
                    "id": e["id"],
                    "title": nb.get("title") or _clean_title_from_filename(e["name"]),
                    "author": nb.get("author") or "—",
                    "folder": nb.get("rel_dir") or "/",
                    "filename": e["name"],
                    "createdTime": ct_iso,
                    "drive_added_at": _iso_utc_to_local_12h(ct_iso) or stamp,
                    "synced_at": stamp,
                    "added_at": stamp,
                    "in_sheet": False,
                })
        if newly_added_now:
            merged = [x for x in recent_added if x.get("id") not in {n["id"] for n in newly_added_now}] + newly_added_now
            merged.sort(key=lambda x: str(x.get("createdTime") or x.get("drive_added_at") or ""))
            recent_added = merged[-40:]

    last_change_summary = old_snap.get("last_change_summary", {})
    if events:
        last_change_summary = {
            "at": stamp,
            "prev_count": prev_count,
            "new_count": len(new_books),
            "added": counts["ADDED"],
            "deleted": counts["DELETED"],
            "renamed": counts["RENAMED"],
            "moved": counts["MOVED"],
            "modified": counts["MODIFIED"],
        }

    prev_scan_at = str(old_snap.get("updated_at") or stamp)
    save_json(SNAPSHOT_PATH, {
        "updated_at": stamp,
        "prev_scan_at": prev_scan_at,
        "prev_count": prev_count,
        "count": len(new_books),
        "last_scan_diff": counts,
        "last_change_summary": last_change_summary,
        "recent_added_books": recent_added,
        "books": new_books,
    })
    write_status_md(cfg, new_books, events, stamp)
    label = "Baseline created" if is_baseline else "Scan complete"
    print(f"{label}: {len(new_books)} PDFs tracked (prev {prev_count}, +{counts['ADDED']} new, -{counts['DELETED']} deleted) -> {STATUS_PATH}", flush=True)
    for e in events:
        print("  ", e, flush=True)


def run_once(account: str = "kawserreading@gmail.com"):
    cfg = load_json(CONFIG_PATH, {"folders": [], "poll_seconds": 300, "pdf_only": True})
    old_snap = load_json(SNAPSHOT_PATH, {"books": {}})
    old_books = old_snap.get("books", {})
    is_baseline = not SNAPSHOT_PATH.exists()

    new_books: dict[str, dict] = {}
    for f in cfg.get("folders", []):
        print(f"Scanning {f['label']} ({f['id']}) [PDF only]...", flush=True)
        scanned = scan_pdf_folder(f["id"], f["label"], f.get("subject", ""), account=account)
        new_books.update(scanned)

    stamp = now_iso()
    events = [] if is_baseline else diff_snapshots(old_books, new_books, stamp)

    if events:
        EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)
        with EVENTS_PATH.open("a", encoding="utf-8") as ef:
            for e in events:
                ef.write(json.dumps(e, ensure_ascii=False) + "\n")

    save_json(SNAPSHOT_PATH, {"updated_at": stamp, "count": len(new_books), "books": new_books})
    write_status_md(cfg, new_books, events, stamp)

    if is_baseline:
        print(f"Baseline created: {len(new_books)} PDFs tracked -> {STATUS_PATH}", flush=True)
    else:
        print(f"Scan complete: {len(new_books)} PDFs tracked, {len(events)} change(s) -> {STATUS_PATH}", flush=True)
        for e in events:
            print("  ", e, flush=True)


def main():
    ap = argparse.ArgumentParser(description="Watch shared Google Drive folders for PDF book changes.")
    ap.add_argument("--once", action="store_true", help="Run a single scan and exit.")
    ap.add_argument("--import-json", help="Diff and update state from a PowerShell-scanned JSON file (PDFs only).")
    ap.add_argument("--interval", type=int, default=0, help="Polling interval in seconds (overrides config).")
    ap.add_argument("--add-folder", help="Add a Drive folder ID to watch config.")
    ap.add_argument("--label", default="", help="Human label for --add-folder.")
    ap.add_argument("--subject", default="", help="Subject for --add-folder.")
    ap.add_argument("--account", default="kawserreading@gmail.com", help="AGY_ACCOUNT for gdrive CLI.")
    args = ap.parse_args()

    if args.add_folder:
        cfg = load_json(CONFIG_PATH, {"folders": [], "poll_seconds": 300, "pdf_only": True})
        if not any(f["id"] == args.add_folder for f in cfg["folders"]):
            cfg["folders"].append({"id": args.add_folder, "label": args.label or args.add_folder, "subject": args.subject})
            save_json(CONFIG_PATH, cfg)
            print(f"Added folder: {args.label or args.add_folder} ({args.add_folder})")
        else:
            print("Folder already configured.")
        if not args.once and not args.interval:
            return

    if args.import_json:
        run_from_json(args.import_json)
        return

    if args.once:
        run_once(account=args.account)
        return

    cfg = load_json(CONFIG_PATH, {"poll_seconds": 300})
    interval = args.interval or int(cfg.get("poll_seconds", 300))
    print(f"Watching PDF libraries every {interval}s. Ctrl+C to stop.", flush=True)
    while True:
        try:
            run_once(account=args.account)
        except Exception as exc:
            print(f"[ERROR] {exc}", flush=True)
        time.sleep(interval)


if __name__ == "__main__":
    main()
