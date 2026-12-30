"""Track Google Doc <-> Interactive HTML Deck parity, Drive sync, and Rule 159.4 top previews.

Reads paired notes from `engine/state/html_deck_sync_config.json` and writes live status to
`engine/state/html_deck_sync_snapshot.json` (using 12-hour AM/PM timestamps).

Live Google Drive / Docs metadata is fetched by `engine/scripts/run_html_deck_sync.ps1`
(via bare PowerShell `gdrive`/`gdocs` CLI) and passed in with `--meta-json`. Without
`--meta-json`, this script refreshes local HTML hashes/sizes while preserving the last
live Drive/Doc telemetry.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STATE = REPO / "engine" / "state"
CONFIG_PATH = STATE / "html_deck_sync_config.json"
SNAPSHOT_PATH = STATE / "html_deck_sync_snapshot.json"
LOG_PATH = STATE / "html_deck_sync.log"


def _fmt_12h(dt: datetime.datetime) -> str:
    return dt.strftime("%Y-%m-%d %I:%M:%S %p")


def _parse_iso(ts: str) -> datetime.datetime | None:
    if not ts:
        return None
    s = ts.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        d = datetime.datetime.fromisoformat(s)
        if d.tzinfo is not None:
            return d.astimezone().replace(tzinfo=None)
        return d
    except Exception:
        return None


def _sha12(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


def _log(msg: str) -> None:
    stamp = _fmt_12h(datetime.datetime.now())
    line = f"[{stamp}] {msg}\n"
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(line)


def run_scan(meta_json_path: str | None = None) -> dict:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    grace = int(cfg.get("grace_seconds", 300))

    prev_snap = {}
    if SNAPSHOT_PATH.exists():
        try:
            prev_snap = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8-sig"))
        except Exception:
            prev_snap = {}
    prev_by_code = {r.get("code"): r for r in prev_snap.get("pairs", [])}

    live_meta: dict[str, dict] = {}
    if meta_json_path:
        mp = Path(meta_json_path)
        if mp.exists():
            raw = json.loads(mp.read_text(encoding="utf-8-sig"))
            live_meta = raw if isinstance(raw, dict) else {}

    out_pairs: list[dict] = []
    outdated_count = 0
    drive_drift_count = 0
    preview_missing_count = 0

    for item in cfg.get("pairs", []):
        code = item.get("code", "")
        local_rel = item.get("local_html", "")
        local_path = REPO / local_rel
        prev = prev_by_code.get(code, {})
        lm = live_meta.get(code, {})

        local_exists = local_path.exists()
        local_size = local_path.stat().st_size if local_exists else 0
        local_hash = _sha12(local_path) if local_exists else ""
        local_mtime_dt = datetime.datetime.fromtimestamp(local_path.stat().st_mtime) if local_exists else None
        local_mtime_str = _fmt_12h(local_mtime_dt) if local_mtime_dt else "—"

        doc_mod_iso = lm.get("doc_modified") or prev.get("doc_modified_iso") or ""
        drive_mod_iso = lm.get("drive_modified") or prev.get("drive_modified_iso") or ""
        drive_size = int(lm.get("drive_size")) if lm.get("drive_size") not in (None, "") else int(prev.get("drive_size") or 0)
        has_live = bool(lm) or bool(prev.get("has_live"))

        doc_dt = _parse_iso(doc_mod_iso)
        drive_dt = _parse_iso(drive_mod_iso)
        doc_mod_str = _fmt_12h(doc_dt) if doc_dt else "—"
        drive_mod_str = _fmt_12h(drive_dt) if drive_dt else "—"

        # Top preview check (Rule 159.4)
        if "top_has_link" in lm and "top_has_preview" in lm:
            top_has_link = bool(lm.get("top_has_link"))
            top_has_preview = bool(lm.get("top_has_preview"))
        else:
            top_has_link = bool(prev.get("top_has_link", False))
            top_has_preview = bool(prev.get("top_has_preview", False))

        if not has_live:
            top_preview = "— Pending Live Scan"
        elif top_has_link and top_has_preview:
            top_preview = "✓ Link + Preview"
        elif top_has_link:
            top_preview = "⚠ Missing Screenshot"
            preview_missing_count += 1
        else:
            top_preview = "⚠ Missing Link + Preview"
            preview_missing_count += 1

        # Local HTML <-> Drive HTML sync
        if not local_exists:
            drive_sync = "⚠ Missing Local"
            drive_drift_count += 1
        elif not item.get("drive_html_id"):
            drive_sync = "⚠ Not Uploaded"
            drive_drift_count += 1
        elif has_live and drive_size and drive_size != local_size:
            drive_sync = "⚙ Local Differs"
            drive_drift_count += 1
        elif has_live and drive_dt and local_mtime_dt and (local_mtime_dt - drive_dt).total_seconds() > grace:
            drive_sync = "⚙ Local Newer"
            drive_drift_count += 1
        else:
            drive_sync = "✓ Synced"

        # Doc -> HTML Deck parity
        html_ref_dt = drive_dt or local_mtime_dt
        if local_mtime_dt and (html_ref_dt is None or local_mtime_dt > html_ref_dt):
            html_ref_dt = local_mtime_dt

        if not local_exists:
            parity = "⚠ Missing Deck"
            outdated_count += 1
        elif has_live and doc_dt and html_ref_dt and (doc_dt - html_ref_dt).total_seconds() > grace:
            parity = "⚠ Deck Outdated"
            outdated_count += 1
        else:
            parity = "✓ Synced"

        if "Local" in drive_sync and "Synced" in parity and "✓" in top_preview:
            solver = "⚙ Auto-Fix"
        elif "⚠" in parity or "⚠" in top_preview or "Missing" in drive_sync or "Not Uploaded" in drive_sync:
            solver = "🤖 Needs AI"
        elif "⚙" in drive_sync:
            solver = "⚙ Auto-Fix"
        else:
            solver = "✓ Done"

        out_pairs.append({
            "code": code,
            "subject": item.get("subject", ""),
            "title": item.get("title", ""),
            "doc_id": item.get("doc_id", ""),
            "local_html": local_rel,
            "drive_html_id": item.get("drive_html_id", ""),
            "drive_html_url": f"https://drive.google.com/file/d/{item.get('drive_html_id')}/view" if item.get("drive_html_id") else "",
            "local_exists": local_exists,
            "local_size": local_size,
            "local_sha12": local_hash,
            "local_mtime": local_mtime_str,
            "doc_modified_iso": doc_mod_iso,
            "doc_modified": doc_mod_str,
            "drive_modified_iso": drive_mod_iso,
            "drive_modified": drive_mod_str,
            "drive_size": drive_size,
            "has_live": has_live,
            "top_has_link": top_has_link,
            "top_has_preview": top_has_preview,
            "top_preview": top_preview,
            "drive_sync": drive_sync,
            "parity_status": parity,
            "solver": solver,
        })

    now_str = _fmt_12h(datetime.datetime.now())
    snap = {
        "updated_at": now_str,
        "account": cfg.get("account", "kawserreading@gmail.com"),
        "total_pairs": len(out_pairs),
        "synced_count": sum(1 for r in out_pairs if r["solver"] == "✓ Done"),
        "outdated_count": outdated_count,
        "drive_drift_count": drive_drift_count,
        "preview_missing_count": preview_missing_count,
        "pairs": out_pairs,
    }
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    SNAPSHOT_PATH.write_text(json.dumps(snap, indent=2, ensure_ascii=False), encoding="utf-8")
    _log(
        f"scan: pairs={len(out_pairs)} synced={snap['synced_count']} "
        f"outdated={outdated_count} drive_drift={drive_drift_count} preview_missing={preview_missing_count}"
    )
    return snap


def main() -> None:
    ap = argparse.ArgumentParser(description="HTML Deck Sync Watcher (Doc <-> HTML Deck parity & Rule 159.4 preview check).")
    ap.add_argument("--once", action="store_true", help="Run one local scan and exit.")
    ap.add_argument("--meta-json", help="Path to live Drive/Doc metadata JSON produced by run_html_deck_sync.ps1.")
    ap.add_argument("--watch", action="store_true", help="Poll local HTML changes continuously.")
    args = ap.parse_args()

    if args.watch and not args.once:
        _log("watcher started (local watch mode)")
        while True:
            try:
                run_scan()
            except Exception as exc:
                _log(f"ERROR: {exc}")
            time.sleep(60)
    else:
        snap = run_scan(args.meta_json)
        print(
            f"HTML_DECK_SYNC: pairs={snap['total_pairs']} | synced={snap['synced_count']} "
            f"| outdated={snap['outdated_count']} | drive_drift={snap['drive_drift_count']} "
            f"| preview_missing={snap['preview_missing_count']}"
        )


if __name__ == "__main__":
    main()
