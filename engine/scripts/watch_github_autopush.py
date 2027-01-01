"""Automatically watch the Multi-Agent-Notebook repository and push updates to GitHub.

Whenever any tracked or untracked non-ignored file changes in the repository, this
watcher waits until edits settle (QUIET_SECONDS), stages changes (excluding temporary
Office/editor lock files), generates a clean commit message, pulls with rebase, and
pushes to origin/main.

Usage:
    pythonw engine/scripts/watch_github_autopush.py          run in background
    python  engine/scripts/watch_github_autopush.py --once   sync once and exit
"""

import datetime
import msvcrt
import os
import subprocess
import sys
import time
from pathlib import Path

REPO = str(Path(__file__).resolve().parents[2])
HOME = os.path.expanduser("~")
LOG = os.path.join(HOME, "github_autopush_watcher.log")
LOCK = os.path.join(HOME, ".github_autopush_watcher.lock")

POLL_SECONDS = 5       # Check git status every 5 seconds
QUIET_SECONDS = 15     # Wait until changes settle for 15 seconds before committing
SYNC_EVERY = 60        # Pull & push every 60 seconds so Claude & Antigravity stay in sync
NO_WINDOW = 0x08000000


def log(message: str):
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as handle:
        handle.write(f"{stamp}  {message}\n")


def git(*args: str, stdin: str = None):
    return subprocess.run(
        ["git", "-C", REPO, "-c", "core.quotepath=off", *args],
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        creationflags=NO_WINDOW,
    )


def short(result) -> str:
    return (result.stdout + result.stderr).strip().replace("\n", " | ")[:300]


def ahead_count() -> int:
    result = git("rev-list", "--count", "@{u}..HEAD")
    try:
        return int(result.stdout.strip())
    except ValueError:
        return 0


def get_changes() -> list[str]:
    """Return non-temporary changed paths from git status --porcelain."""
    out = git("status", "--porcelain").stdout.splitlines()
    paths = []
    for line in out:
        if len(line) < 4:
            continue
        p = line[3:].strip().strip('"')
        if " -> " in p:  # rename entry: stage the new path
            p = p.split(" -> ", 1)[1].strip().strip('"')
        # Skip Office/Word lock files (~$...) and temp files
        base = os.path.basename(p)
        if base.startswith("~$") or base.endswith(".tmp") or base.endswith(".lock"):
            continue
        paths.append(p)
    return paths


def build_commit_message(paths: list[str]) -> str:
    """Try suggest_commit_msg.py for a descriptive commit message, with a clean fallback."""
    suggest_script = os.path.join(REPO, "engine", "scripts", "suggest_commit_msg.py")
    if os.path.exists(suggest_script):
        try:
            res = subprocess.run(
                [sys.executable, suggest_script],
                cwd=REPO,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=NO_WINDOW,
                timeout=15,
            )
            msg = res.stdout.strip()
            if res.returncode == 0 and msg and "NO_PROJECT_CHANGES" not in msg:
                return msg
        except Exception:
            pass
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"chore: auto-sync {len(paths)} updated file(s) ({stamp})"


def sync() -> bool:
    """Stage changes, commit, pull --rebase, and push to origin/main."""
    paths = get_changes()
    if paths:
        # paths go through stdin: a big move overflows the Windows command line
        git("--literal-pathspecs", "add", "-A", "--pathspec-from-file=-", "--pathspec-file-nul", stdin="\0".join(paths))
        staged = git("diff", "--cached", "--name-only").stdout.strip()
        if staged:
            msg = build_commit_message(paths)
            commit = git("commit", "-m", msg)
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
    return True


def single_instance():
    handle = open(LOCK, "w")
    try:
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        return None
    return handle


def main():
    if "--once" in sys.argv:
        ok = sync()
        print("clean" if ok else f"see log: {LOG}")
        sys.exit(0 if ok else 1)

    lock = single_instance()
    if lock is None:
        return

    log("GitHub auto-push watcher started")
    last_snapshot = tuple(get_changes())
    changed_at = time.time() if last_snapshot else None
    last_sync = time.time()
    conflict_paused = False

    while True:
        time.sleep(POLL_SECONDS)
        try:
            current_snapshot = tuple(get_changes())
        except Exception as error:  # keep running under pythonw
            log(f"ERROR reading git status (will retry): {error!r}")
            time.sleep(30)
            continue

        if current_snapshot != last_snapshot:
            last_snapshot = current_snapshot
            changed_at = time.time() if current_snapshot else None
            conflict_paused = False

        now = time.time()
        should_quiet_sync = changed_at is not None and (now - changed_at >= QUIET_SECONDS) and not conflict_paused
        should_periodic_sync = (now - last_sync >= SYNC_EVERY) and not conflict_paused

        if should_quiet_sync or should_periodic_sync:
            try:
                ok = sync()
            except Exception as error:
                log(f"ERROR during sync: {error!r}")
                ok = False
            last_sync = now
            if ok:
                last_snapshot = tuple(get_changes())
                changed_at = None
            else:
                conflict_paused = True


if __name__ == "__main__":
    main()
