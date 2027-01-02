"""Keep rules/*.md synced with GitHub (Rule 61) and Git-ignored chat/ synced to Google Drive (Rule 174).

Whichever tool edits rules/*.md (Claude Code, Gemini, Antigravity, an editor), this
watcher notices the change, waits until the files have been quiet for a few seconds,
then commits ONLY those rules files, pulls with rebase, and pushes to origin/main.

Separately, chat/ is Git-ignored (never pushed to GitHub) and automatically uploaded
to Google Drive folder 'Chatlog (never delete)' (1THPThpFC3lfHU2H-59Yo-fZPUQp7UR_T)
via engine/scripts/sync_chatlog_drive.py --upload whenever any file in chat/ changes.

Usage:
    pythonw watch_universal_rules.py          run the watcher (background)
    python  watch_universal_rules.py --once   sync one time and exit
"""
import datetime
import msvcrt
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[2])  # this repository, wherever it is cloned
FILES = [
    "rules/universal_rules.md",
    "rules/rules-system_design.md",
    "rules/rules-artificial_intelligence.md",
    "rules/rules-coding.md",
]
CHAT_DIR = os.path.join(REPO, "chat")
CHAT_SYNC_PS1 = os.path.join(REPO, "engine", "scripts", "sync_chatlog_drive.ps1")
HOME = os.path.expanduser("~")
LOG = os.path.join(HOME, "universal_rules_watcher.log")
LOCK = os.path.join(HOME, ".universal_rules_watcher.lock")

POLL_SECONDS = 3        # how often the file time is checked
QUIET_SECONDS = 10      # wait until the file has not changed for this long
SYNC_EVERY = 300        # also pull and push every 5 minutes
NO_WINDOW = 0x08000000


def log(message):
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as handle:
        handle.write(f"{stamp}  {message}\n")


def git(*args):
    return subprocess.run(
        ["git", "-C", REPO, *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=NO_WINDOW,
    )


def short(result):
    return (result.stdout + result.stderr).strip().replace("\n", " | ")[:300]


def ahead_count():
    result = git("rev-list", "--count", "@{u}..HEAD")
    try:
        return int(result.stdout.strip())
    except ValueError:
        return 0


def sync():
    """Commit the rules file if it changed, pull with rebase, push. True when clean."""
    changed = git("status", "--porcelain", "--", *FILES).stdout.strip()
    if changed:
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        git("add", "--", *FILES)
        commit = git(
            "commit",
            "-m",
            f"auto-sync: update universal rules ({stamp})",
            "--",
            *FILES,
        )
        log(f"commit rc={commit.returncode} {short(commit)}")
        if commit.returncode != 0:
            return False

    pull = git("pull", "--rebase", "--autostash", "origin", "main")
    if pull.returncode != 0:
        git("rebase", "--abort")
        log(f"PULL FAILED (conflict?), nothing pushed: {short(pull)}")
        return False

    if ahead_count() > 0:
        push = git("push", "origin", "main")
        if push.returncode != 0:
            log(f"PUSH FAILED: {short(push)}")
            return False
        log(f"pushed: {git('log', '--oneline', '-1').stdout.strip()}")
    else:
        # Log clean recovery when --once runs or when recovering from an earlier PULL/PUSH FAILED line
        need_log = "--once" in sys.argv
        if not need_log and os.path.exists(LOG):
            try:
                with open(LOG, "r", encoding="utf-8", errors="replace") as f:
                    last_ln = [l.strip() for l in f if l.strip()][-1].lower()
                if "fail" in last_ln or "error" in last_ln:
                    need_log = True
            except Exception:
                pass
        if need_log:
            log(f"synced: clean ({git('log', '--oneline', '-1').stdout.strip()})")
    return True


def chat_modified_time():
    newest = 0.0
    if os.path.isdir(CHAT_DIR):
        for entry in os.scandir(CHAT_DIR):
            if entry.is_file():
                try:
                    newest = max(newest, entry.stat().st_mtime)
                except OSError:
                    pass
    return newest


def sync_chatlog_drive():
    """Upload Git-ignored chat/ files to Google Drive 'Chatlog (never delete)' (Rule 174)."""
    if not os.path.isdir(CHAT_DIR):
        return False
    res = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", CHAT_SYNC_PS1, "-Upload"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=NO_WINDOW,
    )
    log(f"chat-drive-sync rc={res.returncode} {short(res)}")
    return res.returncode == 0


def modified_time():
    newest = 0
    for name in FILES:
        try:
            newest = max(newest, os.path.getmtime(os.path.join(REPO, name)))
        except OSError:
            pass
    return newest


def single_instance():
    handle = open(LOCK, "w")
    try:
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        return None
    return handle


def main():
    if "--once" in sys.argv:
        ok_rules = sync()
        ok_chat = sync_chatlog_drive()
        print("clean" if (ok_rules and ok_chat) else "see log: " + LOG)
        return
    lock = single_instance()
    if lock is None:
        return
    log("watcher started")
    last_seen = modified_time()
    last_chat_seen = chat_modified_time()
    changed_at = None
    chat_changed_at = None
    blocked = False
    last_sync = 0.0
    sync()
    sync_chatlog_drive()
    last_sync = time.time()
    while True:
        time.sleep(POLL_SECONDS)
        try:
            seen = modified_time()
            if seen != last_seen:
                last_seen = seen
                changed_at = time.time()
                blocked = False
            chat_seen = chat_modified_time()
            if chat_seen != last_chat_seen:
                last_chat_seen = chat_seen
                chat_changed_at = time.time()
            now = time.time()
            if changed_at is not None and now - changed_at >= QUIET_SECONDS and not blocked:
                blocked = not sync()
                changed_at = None
                last_sync = now
            elif now - last_sync >= SYNC_EVERY and not blocked:
                blocked = not sync()
                last_sync = now
            if chat_changed_at is not None and now - chat_changed_at >= QUIET_SECONDS:
                sync_chatlog_drive()
                chat_changed_at = None
        except Exception as error:  # never let the watcher die silently under pythonw
            log(f"ERROR (will retry): {error!r}")
            time.sleep(30)


if __name__ == "__main__":
    main()
