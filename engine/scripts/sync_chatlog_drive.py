"""Sync the local Git-ignored chat/ folder with Google Drive 'Chatlog (never delete)' (Rule 174).

Keeps chat/ completely out of GitHub while automatically backing up every file in chat/
to Google Drive folder 1THPThpFC3lfHU2H-59Yo-fZPUQp7UR_T (kawserreading@gmail.com), and
allows one-command restoration onto any new PC.

Usage:
    python engine/scripts/sync_chatlog_drive.py --upload     Upload/update all local chat/ files to Google Drive
    python engine/scripts/sync_chatlog_drive.py --download   Download all Drive chatlog files into local chat/
    python engine/scripts/sync_chatlog_drive.py --check      Verify local chat/chatLog.md exists (exit 1 if missing)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CHAT_DIR = REPO_ROOT / "chat"
CHAT_LOG = CHAT_DIR / "chatLog.md"
DRIVE_FOLDER_ID = "1THPThpFC3lfHU2H-59Yo-fZPUQp7UR_T"
DRIVE_FOLDER_URL = f"https://drive.google.com/drive/folders/{DRIVE_FOLDER_ID}"
DRIVE_ACCOUNT = "kawserreading@gmail.com"
STATE_FILE = REPO_ROOT / "engine" / "state" / "chatlog_drive_sync.json"
NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def _run_gdrive(args: list[str], retries: int = 4) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["AGY_ACCOUNT"] = DRIVE_ACCOUNT
    delays = [10, 20, 40, 60]
    last_res = None
    for attempt in range(retries + 1):
        res = subprocess.run(
            ["gdrive", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            creationflags=NO_WINDOW,
        )
        last_res = res
        combined = (res.stdout + " " + res.stderr).lower()
        if res.returncode == 0:
            return res
        if any(k in combined for k in ("rate_limit", "ratelimitexceeded", "403", "429")) and attempt < retries:
            time.sleep(delays[min(attempt, len(delays) - 1)])
            continue
        return res
    return last_res


def _list_remote_files() -> dict[str, dict]:
    res = _run_gdrive(["readonly", "ls", DRIVE_FOLDER_ID, "--max", "100", "--json"])
    if res.returncode != 0:
        raise RuntimeError(f"gdrive ls failed: {(res.stdout + res.stderr).strip()[:300]}")
    txt = res.stdout.strip()
    if not txt:
        return {}
    parsed = json.loads(txt)
    items = parsed if isinstance(parsed, list) else parsed.get("files", [])
    return {it["name"]: it for it in items if it.get("mimeType") != "application/vnd.google-apps.folder"}


def cmd_check() -> int:
    if CHAT_LOG.exists() and CHAT_LOG.stat().st_size > 0:
        print(f"OK: local chatlog present ({CHAT_LOG}, {CHAT_LOG.stat().st_size} bytes)")
        return 0
    print(
        "MISSING LOCAL CHATLOG (Rule 174 MANDATORY STOP):\n"
        f"  Expected: {CHAT_LOG}\n"
        f"  Google Drive folder: Chatlog (never delete) ({DRIVE_FOLDER_URL})\n"
        "  Run: python engine/scripts/sync_chatlog_drive.py --download"
    )
    return 1


def cmd_upload() -> int:
    if not shutil.which("gdrive"):
        print("ERROR: 'gdrive' CLI not found on PATH.", file=sys.stderr)
        return 2
    if not CHAT_DIR.exists():
        print(f"ERROR: local chat/ directory not found ({CHAT_DIR}).", file=sys.stderr)
        return 1
    local_files = sorted(p for p in CHAT_DIR.iterdir() if p.is_file())
    if not local_files:
        print("No files inside chat/ to upload.")
        return 0
    remote = _list_remote_files()
    synced = {}
    for fp in local_files:
        existing = remote.get(fp.name)
        if existing:
            res = _run_gdrive(["mutate", "update", existing["id"], str(fp)])
            action = "UPDATED"
            fid = existing["id"]
        else:
            res = _run_gdrive(["mutate", "upload", str(fp), "--parent", DRIVE_FOLDER_ID])
            action = "UPLOADED"
            fid = ""
            for token in (res.stdout + " " + res.stderr).split():
                if len(token) >= 20 and token.replace("-", "").replace("_", "").isalnum():
                    fid = token
                    break
        if res.returncode != 0:
            print(f"FAILED {action} {fp.name}: {(res.stdout + res.stderr).strip()[:300]}", file=sys.stderr)
            return 1
        print(f"{action}: {fp.name} ({fp.stat().st_size} bytes) -> Drive {DRIVE_FOLDER_ID}")
        synced[fp.name] = {"id": fid, "size": fp.stat().st_size, "mtime": fp.stat().st_mtime}
        time.sleep(1.5)

    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(
        json.dumps(
            {
                "updated_at": time.strftime("%Y-%m-%d %I:%M:%S %p"),
                "drive_folder_id": DRIVE_FOLDER_ID,
                "account": DRIVE_ACCOUNT,
                "files": synced,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    return 0


def cmd_download() -> int:
    if not shutil.which("gdrive"):
        print("ERROR: 'gdrive' CLI not found on PATH.", file=sys.stderr)
        return 2
    CHAT_DIR.mkdir(parents=True, exist_ok=True)
    remote = _list_remote_files()
    if not remote:
        print(f"WARNING: Google Drive folder {DRIVE_FOLDER_ID} has no files to download.")
        return 1
    for name, info in sorted(remote.items()):
        dest = CHAT_DIR / name
        res = _run_gdrive(["readonly", "download", info["id"], "--out", str(dest)])
        if res.returncode != 0:
            print(f"FAILED download {name}: {(res.stdout + res.stderr).strip()[:300]}", file=sys.stderr)
            return 1
        print(f"DOWNLOADED: {name} -> {dest} ({dest.stat().st_size} bytes)")
        time.sleep(1.5)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync Git-ignored chat/ folder with Google Drive 'Chatlog (never delete)'")
    grp = ap.add_mutually_exclusive_group(required=True)
    grp.add_argument("--upload", action="store_true", help="Upload/update local chat/ files to Google Drive")
    grp.add_argument("--download", action="store_true", help="Download Drive chatlog files into local chat/")
    grp.add_argument("--check", action="store_true", help="Verify local chat/chatLog.md exists")
    args = ap.parse_args()
    if args.check:
        return cmd_check()
    if args.upload:
        return cmd_upload()
    return cmd_download()


if __name__ == "__main__":
    raise SystemExit(main())
