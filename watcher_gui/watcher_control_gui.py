"""AI-Age-Notebook Mission Control — Full-size Windows GUI to monitor, control, audit completed vs. incomplete tasks, track PDF book diffs (Title/Author/Folder), and manually force-scan all 9 repository watchers (12-hour AM/PM clock; zero external dependencies)."""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

GUI_DIR = Path(__file__).resolve().parent
REPO_ROOT = GUI_DIR.parent
SCRIPTS_DIR = REPO_ROOT / "engine" / "scripts"
STATE_DIR = REPO_ROOT / "engine" / "state"
EVENTS_FILE = REPO_ROOT / ".agents_live" / "events.jsonl"
TASK_HISTORY_FILE = STATE_DIR / "watcher_task_history.jsonl"
HOME_DIR = Path.home()
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

WATCHERS: list[dict] = [
    {
        "title": "GitHub Auto-Push",
        "script": "watch_github_autopush.py",
        "daemon_args": [],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_github_autopush.py"), "--once"],
        "desc": "Auto-commits, rebases, and pushes every tracked/non-ignored repo edit to origin/main.",
        "log": HOME_DIR / "github_autopush_watcher.log",
    },
    {
        "title": "Universal Rules & Chat Sync",
        "script": "watch_universal_rules.py",
        "daemon_args": [],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_universal_rules.py"), "--once"],
        "desc": "Keeps universal_rules.md, subject rules, and chat/chatLog.md synced across agents.",
        "log": HOME_DIR / "universal_rules_watcher.log",
    },
    {
        "title": "Rules Compliance Gate",
        "script": "watch_rules_gate.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_rules_gate.py"), "--once"],
        "desc": "Tracks rule hashes and verifies notes/decks against mandatory rules before publish.",
        "log": EVENTS_FILE,
    },
    {
        "title": "Diagram Store & Overlap Check",
        "script": "watch_diagrams.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_diagrams.py"), "--once"],
        "desc": "Syncs diagram icon store and checks rendered diagrams for text/box overlaps.",
        "log": EVENTS_FILE,
    },
    {
        "title": "Multi-Agent Live Activity",
        "script": "watch_agent_activity.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_agent_activity.py"), "inbox", "--agent", "user"],
        "desc": "Records file additions, edits, and commits into .agents_live/events.jsonl & FEED.md.",
        "log": REPO_ROOT / ".agents_live" / "FEED.md",
    },
    {
        "title": "Architecture Diagram Watcher",
        "script": "watch_architecture.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_architecture.py"), "--once"],
        "desc": "Redraws architecture/architecture image/*.png and flags missing folders/scripts.",
        "log": EVENTS_FILE,
    },
    {
        "title": "Documentation Reference Sync",
        "script": "watch_documentation.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_documentation.py")],
        "desc": "Regenerates documentation/reference/ pages whenever repo files or scripts change.",
        "log": REPO_ROOT / "documentation" / "reference" / "INDEX.md",
    },
    {
        "title": "Standards & Sheet <-> Drive Sync",
        "script": "watch_sheet_standards.py",
        "daemon_args": ["--watch"],
        "once_cmd": [
            "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
            f"$env:AGY_ACCOUNT='kawserreading@gmail.com'; python \"{SCRIPTS_DIR / 'watch_sheet_standards.py'}\" --once",
        ],
        "desc": "Tracks Doc/Slide standard SHA256 hashes and monitors Master Sheet <-> Drive sync.",
        "log": REPO_ROOT / "documentation" / "standards-sync-status.md",
    },
]

PDF_WATCHER_TITLE = "PDF Book Library Watcher"
PDF_WATCHER_SCRIPT = "watch_pdf_library.py"
ALL_WATCHER_TITLES = [w["title"] for w in WATCHERS] + [PDF_WATCHER_TITLE]
TITLE_TO_CFG = {w["title"]: w for w in WATCHERS}

TONE_COLORS = {
    "ok": ("#ECFDF5", "#059669", "#065F46"),
    "info": ("#EFF6FF", "#2563EB", "#1E3A8A"),
    "warn": ("#FFFBEB", "#D97706", "#92400E"),
    "err": ("#FEF2F2", "#DC2626", "#991B1B"),
    "idle": ("#F1F5F9", "#94A3B8", "#475569"),
}


# ── Strict 12-Hour AM/PM Clock Helpers (Zero 24-Hour Timestamps) ───────────
def _now_12h_full() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")


def _now_12h_time() -> str:
    return datetime.datetime.now().strftime("%I:%M:%S %p")


def _to_12h(raw: str, time_only: bool = False) -> str:
    """Convert any 24h timestamp string into 12-hour AM/PM format cleanly."""
    s = str(raw or "").strip()
    if not s or s == "—":
        return "—"
    if re.search(r"\b(AM|PM)\b", s, re.I):
        if time_only:
            m = re.search(r"(\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM))", s, re.I)
            return m.group(1).upper() if m else s
        return s
    fmts = (
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%dT%H:%M:%S",
        "%H:%M:%S",
        "%H:%M",
    )
    cleaned = s.replace("Z", "").split(".")[0]
    for fmt in fmts:
        try:
            dt = datetime.datetime.strptime(cleaned, fmt)
            if time_only or fmt in ("%H:%M:%S", "%H:%M"):
                return dt.strftime("%I:%M:%S %p" if "S" in fmt else "%I:%M %p")
            return dt.strftime("%Y-%m-%d %I:%M:%S %p" if "S" in fmt else "%Y-%m-%d %I:%M %p")
        except ValueError:
            continue
    return s


def _sort_key_ts(ts_str: str) -> float:
    """Parse 12h or 24h timestamp into epoch float for reliable newest-first sorting."""
    s = str(ts_str or "").strip()
    for fmt in (
        "%Y-%m-%d %I:%M:%S %p",
        "%Y-%m-%d %I:%M %p",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
    ):
        try:
            return datetime.datetime.strptime(s, fmt).timestamp()
        except ValueError:
            continue
    return 0.0


def _fmt_mtime(path: Path) -> str:
    try:
        return datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d %I:%M:%S %p")
    except Exception:
        return "—"


def _fmt_mtime_short(path: Path) -> str:
    try:
        return datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime("%I:%M:%S %p")
    except Exception:
        return "—"


def _tail_lines(path: Path, count: int = 80, max_bytes: int = 65536) -> list[str]:
    if not path.exists():
        return []
    try:
        size = path.stat().st_size
        with path.open("rb") as f:
            if size > max_bytes:
                f.seek(size - max_bytes)
            chunk = f.read().decode("utf-8", errors="replace")
        lines = [ln.rstrip() for ln in chunk.splitlines() if ln.strip()]
        return lines[-count:]
    except Exception:
        return []


def _tail_line(path: Path) -> str:
    lines = _tail_lines(path, count=1, max_bytes=8192)
    return lines[-1] if lines else ""


def _read_recent_events(limit: int = 120) -> list[dict]:
    if not EVENTS_FILE.exists():
        return []
    out: list[dict] = []
    for ln in _tail_lines(EVENTS_FILE, count=limit, max_bytes=131072):
        try:
            obj = json.loads(ln)
            if isinstance(obj, dict):
                out.append(obj)
        except Exception:
            continue
    return out


def _append_manual_task_record(watcher: str, status: str, summary: str) -> None:
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        rec = {
            "ts": _now_12h_full(),
            "watcher": watcher,
            "status": status,
            "task": _short(summary, 180),
        }
        with TASK_HISTORY_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def _read_manual_task_records(limit: int = 60) -> list[dict]:
    if not TASK_HISTORY_FILE.exists():
        return []
    out: list[dict] = []
    for ln in _tail_lines(TASK_HISTORY_FILE, count=limit, max_bytes=65536):
        try:
            obj = json.loads(ln)
            if isinstance(obj, dict):
                out.append(obj)
        except Exception:
            continue
    return out


def _short(text: str, limit: int = 115) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _fmt_event(ev: dict, limit: int = 100) -> str:
    raw_t = ev.get("t")
    if isinstance(raw_t, (int, float)):
        ts = datetime.datetime.fromtimestamp(raw_t).strftime("%I:%M:%S %p")
    else:
        ts = _to_12h(str(ev.get("ts") or ev.get("time") or ""), time_only=True)
    kind = str(ev.get("kind") or ev.get("type") or "event")
    what = str(ev.get("what") or ev.get("message") or ev.get("summary") or ev.get("detail") or "")
    who = str(ev.get("agent") or ev.get("who") or "").strip()
    body = f"[{who}] {kind}: {what}" if who else f"{kind}: {what}"
    return f"{ts}  ·  {_short(body, limit)}" if ts and ts != "—" else _short(body, limit + 8)


def _event_ts_full(ev: dict) -> str:
    raw_t = ev.get("t")
    if isinstance(raw_t, (int, float)):
        return datetime.datetime.fromtimestamp(raw_t).strftime("%Y-%m-%d %I:%M:%S %p")
    return _to_12h(str(ev.get("ts") or ev.get("time") or ""))


def _latest_event_matching(events: list[dict], needles: tuple[str, ...]) -> str:
    for ev in reversed(events):
        blob = json.dumps(ev, ensure_ascii=False).lower()
        if any(n in blob for n in needles):
            return _fmt_event(ev)
    return ""


def _latest_file_in(folder: Path) -> tuple[str, str]:
    try:
        files = [p for p in folder.iterdir() if p.is_file()]
        if not files:
            return ("", "")
        newest = max(files, key=lambda p: p.stat().st_mtime)
        return (newest.name, _fmt_mtime_short(newest))
    except Exception:
        return ("", "")


def _parse_log_ts_and_body(line: str) -> tuple[str, str]:
    m = re.match(r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+(.*)$", line.strip())
    if m:
        return _to_12h(m.group(1)), m.group(2).strip()
    return ("", line.strip())


def _format_log_line_12h(line: str) -> str:
    ts, body = _parse_log_ts_and_body(line)
    return f"{_to_12h(ts, time_only=True)}  ·  {body}" if ts else line


def query_git_status() -> dict:
    """Return live git dirty files, ahead/behind counts, and recent commits (12h AM/PM)."""
    def _git(*args: str) -> str:
        try:
            r = subprocess.run(
                ["git", "-C", str(REPO_ROOT), "-c", "core.quotepath=off", *args],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=8, creationflags=NO_WINDOW,
            )
            return r.stdout
        except Exception:
            return ""

    porcelain = [ln.rstrip() for ln in _git("status", "--porcelain").splitlines() if ln.strip()]
    ahead = _git("rev-list", "--count", "@{u}..HEAD").strip() or "0"
    behind = _git("rev-list", "--count", "HEAD..@{u}").strip() or "0"
    raw_commits = [ln.strip() for ln in _git("log", "-n", "12", "--pretty=format:%h|%ad|%s", "--date=format:%Y-%m-%d %H:%M").splitlines() if ln.strip()]
    commits = []
    for c in raw_commits:
        parts = c.split("|", 2)
        if len(parts) == 3:
            commits.append(f"{parts[0]}  {_to_12h(parts[1], time_only=True):<10}  {parts[2]}")
        else:
            commits.append(c)
    branch = _git("rev-parse", "--abbrev-ref", "HEAD").strip() or "main"
    return {
        "branch": branch,
        "dirty": porcelain,
        "ahead": int(ahead) if ahead.isdigit() else 0,
        "behind": int(behind) if behind.isdigit() else 0,
        "commits": commits,
    }


def query_live_statuses() -> dict[str, tuple[str, str]]:
    statuses: dict[str, tuple[str, str]] = {}
    events = _read_recent_events()

    line = _tail_line(HOME_DIR / "github_autopush_watcher.log")
    if line:
        low = line.lower()
        tone = "err" if any(k in low for k in ("error", "fail", "conflict", "abort")) else "ok"
        statuses["watch_github_autopush.py"] = (_short(_format_log_line_12h(line)), tone)
    else:
        statuses["watch_github_autopush.py"] = ("No autopush log yet — click Force Scan to sync now", "idle")

    line = _tail_line(HOME_DIR / "universal_rules_watcher.log")
    if line:
        tone = "err" if any(k in line.lower() for k in ("error", "fail", "conflict")) else "ok"
        statuses["watch_universal_rules.py"] = (_short(_format_log_line_12h(line)), tone)
    else:
        statuses["watch_universal_rules.py"] = ("No rule sync log yet — waiting for rule or chatLog changes", "idle")

    hit = _latest_event_matching(events, ("rules-gate", "rules_gate", "gate pass", "gate fail"))
    if hit:
        statuses["watch_rules_gate.py"] = (hit, "err" if "fail" in hit.lower() else "ok")
    else:
        statuses["watch_rules_gate.py"] = ("Ready — checks notes & rules compliance before publishing", "info")

    hit = _latest_event_matching(events, ("diagram-watcher", "diagram", "overlap"))
    if hit:
        statuses["watch_diagrams.py"] = (hit, "info")
    else:
        fn, ts = _latest_file_in(REPO_ROOT / "engine" / "diagram_style")
        statuses["watch_diagrams.py"] = (f"{ts}  ·  Latest style asset: {fn}" if fn else "Ready — watches icon store & overlaps", "info")

    if events:
        statuses["watch_agent_activity.py"] = (_fmt_event(events[-1]), "ok")
    else:
        statuses["watch_agent_activity.py"] = ("No live activity events yet", "idle")

    hit = _latest_event_matching(events, ("architecture-watcher", "folder_structure", "script_categories", "courses_and_books", "architecture_overview"))
    if hit:
        statuses["watch_architecture.py"] = (hit, "warn" if "please update" in hit.lower() else "ok")
    else:
        fn, ts = _latest_file_in(REPO_ROOT / "architecture" / "architecture image")
        statuses["watch_architecture.py"] = (f"{ts}  ·  Latest diagram: {fn}" if fn else "Ready — watches scripts & folder layout", "info")

    fn, ts = _latest_file_in(REPO_ROOT / "documentation" / "reference")
    if fn:
        statuses["watch_documentation.py"] = (f"{ts}  ·  Regenerated documentation/reference/{fn}", "ok")
    else:
        statuses["watch_documentation.py"] = ("Ready — regenerates documentation/reference/", "idle")

    ledger_p = STATE_DIR / "note_standards_ledger.json"
    std_md = REPO_ROOT / "documentation" / "standards-sync-status.md"
    if ledger_p.exists():
        ts = _fmt_mtime_short(ledger_p)
        offline_note = ""
        if std_md.exists():
            try:
                if "Sheet Live Read:** `False`" in std_md.read_text(encoding="utf-8-sig", errors="replace"):
                    offline_note = "  ⚠ Offline scan — click Force Scan"
            except Exception:
                pass
        try:
            led = json.loads(ledger_p.read_text(encoding="utf-8-sig"))
            dh = str(led.get("active_doc_hash") or led.get("doc_hash") or "")[:12]
            sh = str(led.get("active_slide_hash") or led.get("slide_hash") or "")[:12]
            msg = f"Last scan: {ts}  ·  Doc {dh or '—'} | Slide {sh or '—'}{offline_note}"
            statuses["watch_sheet_standards.py"] = (msg, "warn" if offline_note else "ok")
        except Exception:
            statuses["watch_sheet_standards.py"] = (f"Last scan: {ts}  ·  Standards ledger refreshed{offline_note}", "warn" if offline_note else "ok")
    else:
        statuses["watch_sheet_standards.py"] = ("No ledger snapshot yet — click Force Scan", "idle")

    return statuses


def query_pdf_library_details() -> dict:
    """Return full PDF tracker telemetry: prev -> now count, +new/-del diff, 12h AM/PM time, and recent added books (Title, Author, Folder)."""
    snap = STATE_DIR / "pdf_library_snapshot.json"
    cfg = STATE_DIR / "pdf_library_watch_config.json"
    label = "3.AGENTIC AI/.BOOKS"
    acct = "kawserrabbi3@gmail.com"
    if cfg.exists():
        try:
            f0 = json.loads(cfg.read_text(encoding="utf-8-sig")).get("folders", [{}])[0]
            label = f0.get("label", label)
            acct = f0.get("account", acct)
        except Exception:
            pass
    if not snap.exists():
        return {
            "summary": f"Not scanned yet ({acct} → {label}) — click Force Scan",
            "tone": "warn",
            "recent_added": [],
            "count": 0,
            "prev_count": 0,
            "added": 0,
        }
    try:
        d = json.loads(snap.read_text(encoding="utf-8-sig"))
        cnt = int(d.get("count", len(d.get("books", {}))))
        chg = d.get("last_change_summary") or {}
        prev_cnt = int(chg.get("prev_count", d.get("prev_count", cnt)))
        added = int(chg.get("added", d.get("last_scan_diff", {}).get("ADDED", 0)))
        deleted = int(chg.get("deleted", d.get("last_scan_diff", {}).get("DELETED", 0)))
        renamed = int(chg.get("renamed", d.get("last_scan_diff", {}).get("RENAMED", 0)))
        ts = _to_12h(str(d.get("updated_at") or _fmt_mtime(snap)))
        recent_added = list(d.get("recent_added_books", []))
        summary = (
            f"Prev: {prev_cnt} → Now: {cnt}  (+{added} New · -{deleted} Del · {renamed} Renamed)  ·  "
            f"Last scan: {ts}  ·  {acct} → {label}"
        )
        return {
            "summary": summary,
            "tone": "ok" if added >= 0 else "info",
            "recent_added": recent_added,
            "count": cnt,
            "prev_count": prev_cnt,
            "added": added,
            "updated_at": ts,
            "acct": acct,
            "label": label,
        }
    except Exception:
        return {
            "summary": f"PDF snapshot readable ({acct} → {label})",
            "tone": "info",
            "recent_added": [],
            "count": 0,
            "prev_count": 0,
            "added": 0,
        }


def query_task_audit(running: dict[str, list[int]], git_info: dict, events: list[dict], pdf_details: dict) -> dict:
    """Build live Incomplete vs. Completed task lists across all 9 watchers (12-hour AM/PM clock)."""
    incomplete: list[dict] = []
    completed: list[dict] = []
    now_str = _now_12h_full()

    def add_inc(status: str, watcher: str, task: str, ts: str = "") -> None:
        incomplete.append({"status": status, "watcher": watcher, "task": _short(task, 145), "ts": _to_12h(ts) if ts else now_str})

    def add_done(watcher: str, task: str, ts: str) -> None:
        completed.append({"watcher": watcher, "task": _short(task, 145), "ts": _to_12h(ts) if ts else now_str})

    # 1. GitHub Auto-Push
    gh_title = "GitHub Auto-Push"
    dirty = git_info.get("dirty", [])
    ahead = git_info.get("ahead", 0)
    behind = git_info.get("behind", 0)
    if dirty:
        sample = ", ".join(ln[3:] if len(ln) > 3 else ln for ln in dirty[:3])
        extra = f" (+{len(dirty) - 3} more)" if len(dirty) > 3 else ""
        add_inc("PENDING", gh_title, f"{len(dirty)} unsynced file(s) not yet pushed: {sample}{extra}")
    if ahead > 0:
        add_inc("PENDING", gh_title, f"{ahead} local commit(s) ahead of origin/main — not pushed yet")
    if behind > 0:
        add_inc("PENDING", gh_title, f"{behind} remote commit(s) behind origin/main — pull needed")

    gh_lines = _tail_lines(HOME_DIR / "github_autopush_watcher.log", count=60, max_bytes=65536)
    last_gh_fail: tuple[float, str, str] | None = None
    last_gh_push_t = 0.0
    for ln in gh_lines:
        ts, body = _parse_log_ts_and_body(ln)
        t_val = _sort_key_ts(ts)
        low = body.lower()
        if low.startswith("pushed:"):
            last_gh_push_t = max(last_gh_push_t, t_val)
            add_done(gh_title, f"Pushed to GitHub: {body[7:].strip()}", ts)
        elif any(k in low for k in ("pull failed", "push failed", "error", "conflict", "abort")):
            last_gh_fail = (t_val, ts, body)
    if last_gh_fail and last_gh_fail[0] > last_gh_push_t:
        add_inc("FAILED", gh_title, f"Last sync failed: {last_gh_fail[2]}", last_gh_fail[1])

    # 2. Universal Rules & Chat Sync
    ur_title = "Universal Rules & Chat Sync"
    dirty_rules = [ln[3:] for ln in dirty if any(p in ln for p in ("rules/", "chat/chatLog.md"))]
    if dirty_rules:
        add_inc("PENDING", ur_title, f"Unsynced rule/chat file(s): {', '.join(dirty_rules[:3])}")

    ur_lines = _tail_lines(HOME_DIR / "universal_rules_watcher.log", count=50, max_bytes=65536)
    last_ur_fail: tuple[float, str, str] | None = None
    last_ur_push_t = 0.0
    for ln in ur_lines:
        ts, body = _parse_log_ts_and_body(ln)
        t_val = _sort_key_ts(ts)
        low = body.lower()
        if low.startswith("pushed:"):
            last_ur_push_t = max(last_ur_push_t, t_val)
            add_done(ur_title, f"Synced rules/chat: {body[7:].strip()}", ts)
        elif any(k in low for k in ("pull failed", "push failed", "error", "conflict")):
            last_ur_fail = (t_val, ts, body)
    if last_ur_fail and last_ur_fail[0] > last_ur_push_t:
        add_inc("FAILED", ur_title, f"Last rules/chat pull failed: {last_ur_fail[2]}", last_ur_fail[1])

    # 3. Events feed (Rules Gate, Diagrams, Architecture, Activity, Docs)
    for ev in events:
        ts = _event_ts_full(ev)
        blob = json.dumps(ev, ensure_ascii=False).lower()
        kind = str(ev.get("kind") or "")
        what = str(ev.get("what") or "")
        if any(k in blob for k in ("rules-gate", "rules_gate", "gate pass", "gate fail")):
            if "fail" in blob:
                add_inc("FAILED", "Rules Compliance Gate", f"Gate check failed: {what}", ts)
            else:
                add_done("Rules Compliance Gate", f"Rule check passed: {what}", ts)
        elif any(k in blob for k in ("diagram-watcher", "diagram_style", "overlap")):
            if any(k in blob for k in ("overlap", "defect", "fail")):
                add_inc("ALERT", "Diagram Store & Overlap Check", f"Diagram defect flagged: {what}", ts)
            else:
                add_done("Diagram Store & Overlap Check", f"Diagram checked/synced: {what}", ts)
        elif any(k in blob for k in ("architecture-watcher", "folder_structure", "script_categories", "courses_and_books", "architecture_overview")):
            if "please update" in blob or "missing" in blob:
                add_inc("ALERT", "Architecture Diagram Watcher", f"Doc wording update needed: {what}", ts)
            else:
                add_done("Architecture Diagram Watcher", f"Redrew architecture visual: {what}", ts)
        elif kind == "commit":
            add_done("Multi-Agent Live Activity", f"Logged commit: {what}", ts)
        elif kind == "changed" and "documentation/reference/" in what:
            add_done("Documentation Reference Sync", f"Regenerated {what}", ts)

    # 4. Documentation Reference Sync freshness
    doc_index = REPO_ROOT / "documentation" / "reference" / "INDEX.md"
    if doc_index.exists():
        add_done("Documentation Reference Sync", "Reference index up to date (documentation/reference/INDEX.md)", _fmt_mtime(doc_index))
        dirty_scripts = [ln[3:] for ln in dirty if ln.strip().endswith(".py")]
        if dirty_scripts:
            add_inc("PENDING", "Documentation Reference Sync", f"Script edit pending reference doc refresh: {', '.join(dirty_scripts[:2])}")
    else:
        add_inc("PENDING", "Documentation Reference Sync", "documentation/reference/INDEX.md has not been generated yet")

    # 5. Architecture images
    arch_dir = REPO_ROOT / "architecture" / "architecture image"
    if arch_dir.exists():
        imgs = sorted([p for p in arch_dir.iterdir() if p.suffix.lower() == ".png"], key=lambda p: p.stat().st_mtime, reverse=True)
        for p in imgs[:4]:
            add_done("Architecture Diagram Watcher", f"Architecture diagram rendered: {p.name}", _fmt_mtime(p))

    # 6. Standards & Sheet <-> Drive Sync
    std_title = "Standards & Sheet <-> Drive Sync"
    std_md = REPO_ROOT / "documentation" / "standards-sync-status.md"
    if std_md.exists():
        txt = std_md.read_text(encoding="utf-8-sig", errors="replace")
        scan_m = re.search(r"Last Scan:\*\*\s*`([^`]+)`", txt)
        scan_ts = _to_12h(scan_m.group(1)) if scan_m else _fmt_mtime(std_md)
        if "Sheet Live Read:** `False`" in txt:
            add_inc("ALERT", std_title, "Standards scan ran offline (Sheet Live Read = False) — click Force Scan", scan_ts)
        else:
            add_done(std_title, f"Verified live Sheet standards sync ({scan_ts})", scan_ts)
        needs_upd = re.findall(r"\|\s*`?([0-9]+\.[0-9]+[^|]*)`?\s*\|[^|\n]*Needs Update", txt)
        if needs_upd:
            add_inc("PENDING", std_title, f"{len(needs_upd)} note(s) flagged 'Needs Update' in standards-sync-status.md", scan_ts)
        else:
            add_done(std_title, "Standards fingerprint ledger refreshed (note_standards_ledger.json)", _fmt_mtime(STATE_DIR / "note_standards_ledger.json") if (STATE_DIR / "note_standards_ledger.json").exists() else scan_ts)

    alerts_md = STATE_DIR / "sheet_drive_sync_alerts.md"
    if alerts_md.exists():
        atxt = alerts_md.read_text(encoding="utf-8-sig", errors="replace")
        approvals = re.findall(r"\[APPROVAL NEEDED[^\]]*\]", atxt)
        if approvals:
            add_inc("ALERT", std_title, f"{len(approvals)} unresolved Sheet <-> Drive deletion approval alert(s) in sheet_drive_sync_alerts.md", _fmt_mtime(alerts_md))

    # 7. PDF Book Library Watcher — include every newly tracked book with Title, Author & Folder
    if pdf_details.get("count", 0) > 0:
        pts = pdf_details.get("updated_at") or now_str
        add_done(
            PDF_WATCHER_TITLE,
            f"Scanned {pdf_details.get('label')}: Prev {pdf_details.get('prev_count')} → Now {pdf_details.get('count')} (+{pdf_details.get('added')} New)",
            pts,
        )
        for nb in pdf_details.get("recent_added", [])[:20]:
            add_done(
                PDF_WATCHER_TITLE,
                f"[NEW BOOK] {nb.get('title')} — {nb.get('author')}  [{nb.get('folder') or '/'}]",
                nb.get("added_at") or pts,
            )
    else:
        add_inc("PENDING", PDF_WATCHER_TITLE, "PDF Book Library not scanned yet — click Force Scan")

    # 8. Stopped Background Watchers
    for cfg in WATCHERS:
        if not running.get(cfg["script"]):
            add_inc("STOPPED", cfg["title"], f"Watcher daemon is STOPPED ({cfg['script']}) — click Start to resume")
    if not running.get(PDF_WATCHER_SCRIPT):
        add_inc("STOPPED", PDF_WATCHER_TITLE, "PDF Book Library Daemon is STOPPED — click Start to auto-poll every 5 min")

    # 9. Persistent Manual Runs From GUI
    for rec in _read_manual_task_records(limit=50):
        wname = str(rec.get("watcher") or "Manual Action")
        st = str(rec.get("status") or "DONE")
        ts = _to_12h(str(rec.get("ts") or ""))
        task = str(rec.get("task") or "")
        if st == "FAILED":
            add_inc("FAILED", wname, f"[Manual Scan] {task}", ts)
        else:
            add_done(wname, f"[Manual Scan] {task}", ts)

    seen_done: set[tuple[str, str, str]] = set()
    uniq_done: list[dict] = []
    for item in sorted(completed, key=lambda x: _sort_key_ts(x["ts"]), reverse=True):
        key = (item["ts"], item["watcher"], item["task"])
        if key not in seen_done:
            seen_done.add(key)
            uniq_done.append(item)
    uniq_done = uniq_done[:140]

    sev = {"FAILED": 0, "PENDING": 1, "ALERT": 2, "STOPPED": 3}
    incomplete.sort(key=lambda x: (sev.get(x["status"], 9), x["watcher"]))

    counts: dict[str, dict[str, int]] = {t: {"done": 0, "pending": 0} for t in ALL_WATCHER_TITLES}
    for x in incomplete:
        if x["watcher"] in counts:
            counts[x["watcher"]]["pending"] += 1
    for x in uniq_done:
        if x["watcher"] in counts:
            counts[x["watcher"]]["done"] += 1

    return {"incomplete": incomplete, "completed": uniq_done, "counts": counts}


def query_running_watchers() -> dict[str, list[int]]:
    ps_cmd = (
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe' OR Name='pythonw.exe' OR Name='powershell.exe'\" "
        "| Where-Object { $_.CommandLine -match 'watch_[a-z_]+\\.py' -or $_.CommandLine -like '*run_pdf_library_watch.ps1*-Watch*' } "
        "| Select-Object ProcessId, CommandLine "
        "| ConvertTo-Json -Compress"
    )
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True, text=True, timeout=8, creationflags=NO_WINDOW,
        )
        raw = res.stdout.strip()
        if not raw:
            return {}
        data = json.loads(raw)
        if isinstance(data, dict):
            data = [data]
    except Exception:
        return {}

    found: dict[str, list[int]] = {}
    for item in data:
        cmd = str(item.get("CommandLine") or "")
        pid = int(item.get("ProcessId") or 0)
        if not pid:
            continue
        if "run_pdf_library_watch.ps1" in cmd and "-Watch" in cmd:
            found.setdefault(PDF_WATCHER_SCRIPT, []).append(pid)
            continue
        for w in WATCHERS:
            if w["script"] in cmd:
                found.setdefault(w["script"], []).append(pid)
                break
    return found


def start_watcher(script: str, args: list[str]) -> None:
    script_path = SCRIPTS_DIR / script
    if not script_path.exists():
        return
    cmd = ["pythonw", str(script_path), *args]
    try:
        subprocess.Popen(cmd, cwd=str(REPO_ROOT), creationflags=NO_WINDOW)
    except FileNotFoundError:
        cmd[0] = sys.executable
        subprocess.Popen(cmd, cwd=str(REPO_ROOT), creationflags=NO_WINDOW)


def start_pdf_daemon() -> None:
    ps1 = SCRIPTS_DIR / "run_pdf_library_watch.ps1"
    if not ps1.exists():
        return
    subprocess.Popen(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", str(ps1), "-Watch"],
        cwd=str(REPO_ROOT),
        creationflags=NO_WINDOW,
    )


def stop_pids(pids: list[int]) -> None:
    for pid in pids:
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, creationflags=NO_WINDOW)


class WatcherControlApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AI-Age-Notebook · Watcher Mission Control")
        self.root.geometry("1500x920")
        self.root.minsize(1200, 760)
        self.root.configure(bg="#E2E8F0")
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        self.running: dict[str, list[int]] = {}
        self.last_audit: dict = {"incomplete": [], "completed": [], "counts": {}}
        self._last_pdf_sig: tuple | None = None
        self._busy = False
        self.auto_refresh = tk.BooleanVar(value=True)
        self.task_filter = tk.StringVar(value="All Watchers")

        self._configure_ttk_styles()
        self._build_header()
        self._build_toolbar()
        self._build_main_panes()
        self._build_footer()

        self._log_console("Mission Control ready (12-hour AM/PM clock). Every watcher has ONE clear Start/Stop toggle + a '🔍 Force Scan' button.\n")
        self.refresh_async()
        self.root.after(3000, self._poll_loop)

    def _configure_ttk_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=24, background="#FFFFFF", fieldbackground="#FFFFFF")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#E2E8F0", foreground="#0F172A")
        style.configure("TNotebook.Tab", font=("Segoe UI", 9, "bold"), padding=(12, 6))

    def _btn(self, parent: tk.Widget, text: str, bg: str, cmd, fg: str = "#FFFFFF", px: int = 11, py: int = 6, font_sz: int = 9, width: int = 0) -> tk.Button:
        kw = dict(
            text=text, font=("Segoe UI", font_sz, "bold"), bg=bg, fg=fg,
            activebackground=bg, activeforeground=fg, bd=0, padx=px, pady=py,
            cursor="hand2", command=cmd,
        )
        if width:
            kw["width"] = width
        return tk.Button(parent, **kw)

    def _build_header(self) -> None:
        hdr = tk.Frame(self.root, bg="#0F172A", padx=22, pady=13)
        hdr.pack(fill="x")

        left = tk.Frame(hdr, bg="#0F172A")
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text="AI-Age-Notebook  ·  Watcher Mission Control", font=("Segoe UI", 17, "bold"), fg="#FFFFFF", bg="#0F172A").pack(anchor="w")
        tk.Label(left, text="Live 12-hour AM/PM telemetry · Completed vs. Incomplete tasks · PDF Book Diff (Title, Author, Folder) · Force Scan on every watcher", font=("Segoe UI", 10), fg="#94A3B8", bg="#0F172A").pack(anchor="w", pady=(2, 0))

        badges = tk.Frame(hdr, bg="#0F172A")
        badges.pack(side="right")

        self.tasks_badge_var = tk.StringVar(value="Tasks: Checking…")
        self.tasks_badge = tk.Label(badges, textvariable=self.tasks_badge_var, font=("Segoe UI", 10, "bold"), fg="#0F172A", bg="#E2E8F0", padx=12, pady=6, cursor="hand2")
        self.tasks_badge.pack(side="left", padx=(0, 8))
        self.tasks_badge.bind("<Button-1>", lambda e: self.nb.select(0))

        self.git_badge_var = tk.StringVar(value="Git: Checking…")
        self.git_badge = tk.Label(badges, textvariable=self.git_badge_var, font=("Segoe UI", 10, "bold"), fg="#0F172A", bg="#E2E8F0", padx=12, pady=6, cursor="hand2")
        self.git_badge.pack(side="left", padx=(0, 8))
        self.git_badge.bind("<Button-1>", lambda e: self.nb.select(1))

        self.run_badge_var = tk.StringVar(value="Watchers: …")
        self.run_badge = tk.Label(badges, textvariable=self.run_badge_var, font=("Segoe UI", 10, "bold"), fg="#0F172A", bg="#E2E8F0", padx=12, pady=6)
        self.run_badge.pack(side="left")

    def _build_toolbar(self) -> None:
        bar = tk.Frame(self.root, bg="#FFFFFF", padx=18, pady=9, highlightbackground="#CBD5E1", highlightthickness=1)
        bar.pack(fill="x")

        self._btn(bar, "▶ Start All (9)", "#059669", self.start_all).pack(side="left", padx=(0, 6))
        self._btn(bar, "■ Stop All", "#DC2626", self.stop_all).pack(side="left", padx=(0, 12))

        self._btn(bar, "⚡ Force Git Sync", "#1D4ED8", self.force_git_sync).pack(side="left", padx=(0, 6))
        self._btn(bar, "🔍 Force Scan ALL (9)", "#6D28D9", self.force_run_all_once).pack(side="left", padx=(0, 6))
        self._btn(bar, "⬇ Git Pull --Rebase", "#0F766E", self.force_git_pull).pack(side="left", padx=(0, 6))
        self._btn(bar, "📚 Scan PDF Books", "#B45309", self.force_pdf_scan).pack(side="left", padx=(0, 12))

        self._btn(bar, "↻ Refresh", "#334155", self.refresh_async).pack(side="left")

        right = tk.Frame(bar, bg="#FFFFFF")
        right.pack(side="right")
        tk.Checkbutton(
            right, text="Auto-Refresh (3s)", variable=self.auto_refresh,
            font=("Segoe UI", 9), bg="#FFFFFF", fg="#334155", activebackground="#FFFFFF",
        ).pack(side="left", padx=(0, 10))
        self.action_var = tk.StringVar(value="Idle")
        tk.Label(right, textvariable=self.action_var, font=("Segoe UI", 9, "bold"), fg="#1D4ED8", bg="#EFF6FF", padx=10, pady=4).pack(side="left")

    def _build_main_panes(self) -> None:
        # 100% FIXED 2-column split (56% Left | 2px divider | 44% Right) — never shifts or drags
        main_grid = tk.Frame(self.root, bg="#CBD5E1")
        main_grid.pack(fill="both", expand=True, padx=10, pady=10)
        main_grid.grid_rowconfigure(0, weight=1)
        main_grid.grid_columnconfigure(0, weight=56, uniform="mainpane")
        main_grid.grid_columnconfigure(1, weight=0, minsize=4)
        main_grid.grid_columnconfigure(2, weight=44, uniform="mainpane")

        # ── LEFT PANE (Fixed 56%): Scrollable Watcher Cards (All 9) ────────
        left_wrap = tk.Frame(main_grid, bg="#F8FAFC")
        left_wrap.grid(row=0, column=0, sticky="nsew")
        left_wrap.pack_propagate(False)

        # Fixed vertical divider line
        tk.Frame(main_grid, bg="#94A3B8", width=4).grid(row=0, column=1, sticky="ns")

        canvas = tk.Canvas(left_wrap, bg="#F8FAFC", highlightthickness=0)
        vsb = ttk.Scrollbar(left_wrap, orient="vertical", command=canvas.yview)
        self.cards_frame = tk.Frame(canvas, bg="#F8FAFC", padx=8, pady=6)
        self.cards_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win_id = canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win_id, width=e.width))
        canvas.configure(yscrollcommand=vsb.set)
        canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        def _on_wheel(event):
            w = self.root.winfo_containing(event.x_root, event.y_root)
            cur = w
            while cur is not None:
                if cur is self.pdf_books_tree or cur is self.pdf_tbl_wrap:
                    self.pdf_books_tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
                    return "break"
                cur = getattr(cur, "master", None)
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        left_wrap.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_wheel))
        left_wrap.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        # ── CARD 1 (TOP PRIORITY): PDF Book Library Watcher with Full Diff + New Books Table ──
        pdf_card = tk.Frame(self.cards_frame, bg="#FFFFFF", padx=13, pady=11, highlightbackground="#D97706", highlightthickness=2)
        pdf_card.pack(fill="x", pady=(4, 8))
        ptop = tk.Frame(pdf_card, bg="#FFFFFF")
        ptop.pack(fill="x")

        self.pdf_dot = tk.Label(ptop, text="○", font=("Segoe UI", 14, "bold"), fg="#94A3B8", bg="#FFFFFF", width=2)
        self.pdf_dot.pack(side="left")

        pinfo = tk.Frame(ptop, bg="#FFFFFF")
        pinfo.pack(side="left", fill="x", expand=True, padx=(4, 6))
        tk.Label(pinfo, text=f"📚 {PDF_WATCHER_TITLE}  (watch_pdf_library.py · Rule 162)", font=("Segoe UI", 11, "bold"), fg="#0F172A", bg="#FFFFFF").pack(anchor="w")
        tk.Label(pinfo, text="Auto-polls Drive every 5 min · Tracks Prev → Now count, New Books, Titles, Authors & Folders (PDF-only).", font=("Segoe UI", 9), fg="#475569", bg="#FFFFFF").pack(anchor="w")

        self.pdf_pill = tk.Label(ptop, text="…", font=("Segoe UI", 8, "bold"), fg="#065F46", bg="#ECFDF5", padx=7, pady=3, cursor="hand2")
        self.pdf_pill.pack(side="left", padx=(0, 6))
        self.pdf_pill.bind("<Button-1>", lambda e: self.focus_watcher_tasks(PDF_WATCHER_TITLE))

        self.pdf_state_lbl = tk.Label(ptop, text="○ STOPPED", font=("Consolas", 8, "bold"), fg="#64748B", bg="#F1F5F9", padx=8, pady=3)
        self.pdf_state_lbl.pack(side="left", padx=(0, 6))

        pbtns = tk.Frame(ptop, bg="#FFFFFF")
        pbtns.pack(side="right")
        self.pdf_toggle_btn = self._btn(pbtns, "▶ Start", "#059669", self.toggle_pdf_daemon, px=9, py=4, font_sz=8, width=8)
        self.pdf_toggle_btn.pack(side="left", padx=2)
        self._btn(pbtns, "🔍 Force Scan", "#B45309", self.force_pdf_scan, px=9, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(pbtns, "📄 Report", "#64748B", lambda: self.show_file_in_console(STATE_DIR / "pdf_library_status.md", "PDF Library Report"), px=7, py=4, font_sz=8).pack(side="left", padx=2)

        # Rich Diff Status Bar (Prev -> Now + New count + 12h AM/PM Last Scan)
        self.pdf_sb = tk.Frame(pdf_card, bg="#ECFDF5")
        self.pdf_sb.pack(fill="x", pady=(8, 0), padx=(28, 0))
        self.pdf_accent = tk.Frame(self.pdf_sb, bg="#059669", width=5)
        self.pdf_accent.pack(side="left", fill="y")
        self.pdf_lbl = tk.Label(self.pdf_sb, text="Checking PDF snapshot…", font=("Consolas", 9, "bold"), fg="#065F46", bg="#ECFDF5", anchor="w", padx=9, pady=6)
        self.pdf_lbl.pack(side="left", fill="x", expand=True)

        # Embedded New Books Table inside PDF Card: # | Title | Author | Folder | Added to Drive | Synced At
        new_hdr = tk.Frame(pdf_card, bg="#FFFBEB", padx=8, pady=4)
        new_hdr.pack(fill="x", pady=(6, 0), padx=(28, 0))
        self.pdf_new_hdr_var = tk.StringVar(value="Newly Added PDF Books (Ordered by Google Drive Upload Time — Latest at Bottom)")
        tk.Label(new_hdr, textvariable=self.pdf_new_hdr_var, font=("Segoe UI", 9, "bold"), fg="#92400E", bg="#FFFBEB").pack(side="left")

        self.pdf_tbl_wrap = tk.Frame(pdf_card, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1)
        self.pdf_tbl_wrap.pack(fill="x", pady=(2, 0), padx=(28, 0))
        self.pdf_tbl_wrap.grid_columnconfigure(0, weight=1)
        self.pdf_tbl_wrap.grid_rowconfigure(0, weight=1)

        self.pdf_books_tree = ttk.Treeview(
            self.pdf_tbl_wrap,
            columns=("ord", "title", "author", "folder", "drive_at", "synced_at"),
            show="headings",
            height=7,
        )
        self.pdf_books_tree.heading("ord", text="#")
        self.pdf_books_tree.heading("title", text="Book Title")
        self.pdf_books_tree.heading("author", text="Author")
        self.pdf_books_tree.heading("folder", text="Folder")
        self.pdf_books_tree.heading("drive_at", text="Added to Drive (12h)")
        self.pdf_books_tree.heading("synced_at", text="Synced At (12h)")
        self.pdf_books_tree.column("ord", width=34, minwidth=30, stretch=False, anchor="center")
        self.pdf_books_tree.column("title", width=230, minwidth=150, stretch=True)
        self.pdf_books_tree.column("author", width=155, minwidth=110, stretch=True)
        self.pdf_books_tree.column("folder", width=120, minwidth=80, stretch=False)
        self.pdf_books_tree.column("drive_at", width=155, minwidth=135, stretch=False)
        self.pdf_books_tree.column("synced_at", width=155, minwidth=135, stretch=False)
        self.pdf_books_tree.tag_configure("latest", background="#DCFCE7", foreground="#065F46")
        self.pdf_books_tree.tag_configure("normal", background="#FFFFFF", foreground="#0F172A")

        p_vsb = ttk.Scrollbar(self.pdf_tbl_wrap, orient="vertical", command=self.pdf_books_tree.yview)
        p_hsb = ttk.Scrollbar(self.pdf_tbl_wrap, orient="horizontal", command=self.pdf_books_tree.xview)
        self.pdf_books_tree.configure(yscrollcommand=p_vsb.set, xscrollcommand=p_hsb.set)
        self.pdf_books_tree.grid(row=0, column=0, sticky="nsew")
        p_vsb.grid(row=0, column=1, sticky="ns")
        p_hsb.grid(row=1, column=0, sticky="ew")

        # ── CARDS 2–9: All 8 Repository Watchers (Unified Start/Stop Toggle + Force Scan) ──
        self.row_widgets: dict[str, dict[str, tk.Widget]] = {}
        for w in WATCHERS:
            script = w["script"]
            title = w["title"]
            card = tk.Frame(self.cards_frame, bg="#FFFFFF", padx=13, pady=10, highlightbackground="#CBD5E1", highlightthickness=1)
            card.pack(fill="x", pady=4)

            top = tk.Frame(card, bg="#FFFFFF")
            top.pack(fill="x")

            dot = tk.Label(top, text="○", font=("Segoe UI", 14, "bold"), fg="#94A3B8", bg="#FFFFFF", width=2)
            dot.pack(side="left")

            title_box = tk.Frame(top, bg="#FFFFFF")
            title_box.pack(side="left", fill="x", expand=True, padx=(4, 6))
            tline = tk.Frame(title_box, bg="#FFFFFF")
            tline.pack(anchor="w", fill="x")
            tk.Label(tline, text=title, font=("Segoe UI", 11, "bold"), fg="#0F172A", bg="#FFFFFF").pack(side="left")
            tk.Label(tline, text=f"  ({script})", font=("Consolas", 9), fg="#64748B", bg="#FFFFFF").pack(side="left")
            tk.Label(title_box, text=w["desc"], font=("Segoe UI", 9), fg="#475569", bg="#FFFFFF", anchor="w").pack(anchor="w", pady=(1, 0))

            task_pill = tk.Label(top, text="…", font=("Segoe UI", 8, "bold"), fg="#475569", bg="#F1F5F9", padx=7, pady=3, cursor="hand2")
            task_pill.pack(side="left", padx=(0, 6))
            task_pill.bind("<Button-1>", lambda e, t=title: self.focus_watcher_tasks(t))

            state_lbl = tk.Label(top, text="○ STOPPED", font=("Consolas", 8, "bold"), fg="#64748B", bg="#F1F5F9", padx=8, pady=3)
            state_lbl.pack(side="left", padx=(0, 6))

            # ONE single Start/Stop daemon toggle + Force Scan Now + Restart + Log
            btns = tk.Frame(top, bg="#FFFFFF")
            btns.pack(side="right")
            toggle_btn = self._btn(btns, "▶ Start", "#059669", lambda cfg=w: self.toggle_one(cfg), px=9, py=4, font_sz=8, width=8)
            toggle_btn.pack(side="left", padx=2)
            self._btn(btns, "🔍 Force Scan", "#2563EB", lambda cfg=w: self.force_run_one(cfg), px=8, py=4, font_sz=8).pack(side="left", padx=2)
            self._btn(btns, "↻", "#475569", lambda cfg=w: self.restart_one(cfg), px=6, py=4, font_sz=8).pack(side="left", padx=2)
            self._btn(btns, "📄 Log", "#64748B", lambda cfg=w: self.inspect_watcher_log(cfg), px=6, py=4, font_sz=8).pack(side="left", padx=2)

            sb = tk.Frame(card, bg="#F1F5F9")
            sb.pack(fill="x", pady=(8, 0), padx=(28, 0))
            accent = tk.Frame(sb, bg="#94A3B8", width=5)
            accent.pack(side="left", fill="y")
            sb_lbl = tk.Label(sb, text="Checking latest activity…", font=("Consolas", 9), fg="#475569", bg="#F1F5F9", anchor="w", padx=9, pady=5)
            sb_lbl.pack(side="left", fill="x", expand=True)

            self.row_widgets[script] = {
                "dot": dot, "state": state_lbl, "toggle": toggle_btn, "pill": task_pill,
                "sb": sb, "accent": accent, "sb_lbl": sb_lbl,
            }

        # ── RIGHT PANE (Fixed 44%): 4-Tab Telemetry & Tasks Inspector ──────
        right_wrap = tk.Frame(main_grid, bg="#FFFFFF")
        right_wrap.grid(row=0, column=2, sticky="nsew")
        right_wrap.pack_propagate(False)

        self.nb = ttk.Notebook(right_wrap)
        self.nb.pack(fill="both", expand=True, padx=6, pady=6)

        # TAB 1: Completed vs. Incomplete Watcher Tasks
        t_tasks = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=8)
        self.nb.add(t_tasks, text="📋 Tasks (Pending & Done)")

        fbar = tk.Frame(t_tasks, bg="#F8FAFC", padx=8, pady=6, highlightbackground="#E2E8F0", highlightthickness=1)
        fbar.pack(fill="x", pady=(0, 8))
        tk.Label(fbar, text="Filter Watcher:", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#F8FAFC").pack(side="left")
        filter_cb = ttk.Combobox(
            fbar, textvariable=self.task_filter, state="readonly", width=28,
            values=["All Watchers", *ALL_WATCHER_TITLES],
        )
        filter_cb.pack(side="left", padx=(6, 10))
        filter_cb.bind("<<ComboboxSelected>>", lambda e: self._render_task_tables())
        self._btn(fbar, "Show All", "#475569", lambda: (self.task_filter.set("All Watchers"), self._render_task_tables()), px=8, py=3, font_sz=8).pack(side="left")
        self._btn(fbar, "🔍 Fix / Force Selected", "#DC2626", self.force_selected_incomplete_task, px=10, py=4, font_sz=8).pack(side="right")

        # Fixed vertical split inside Tasks Tab (44% Incomplete / 56% Completed)
        vsplit = tk.Frame(t_tasks, bg="#FFFFFF")
        vsplit.pack(fill="both", expand=True)
        vsplit.grid_columnconfigure(0, weight=1)
        vsplit.grid_rowconfigure(0, weight=44, uniform="taskpane")
        vsplit.grid_rowconfigure(1, weight=0, minsize=6)
        vsplit.grid_rowconfigure(2, weight=56, uniform="taskpane")

        inc_frame = tk.Frame(vsplit, bg="#FFFFFF")
        inc_frame.grid(row=0, column=0, sticky="nsew")
        inc_frame.pack_propagate(False)
        inc_hdr = tk.Frame(inc_frame, bg="#FEF2F2", padx=10, pady=6, highlightbackground="#FECACA", highlightthickness=1)
        inc_hdr.pack(fill="x")
        self.inc_hdr_var = tk.StringVar(value="❌ Incomplete / Pending / Failed Watcher Tasks (0)")
        tk.Label(inc_hdr, textvariable=self.inc_hdr_var, font=("Segoe UI", 10, "bold"), fg="#991B1B", bg="#FEF2F2").pack(side="left")

        inc_wrap = tk.Frame(inc_frame, bg="#FFFFFF")
        inc_wrap.pack(fill="both", expand=True, pady=(4, 0))
        self.inc_tree = ttk.Treeview(inc_wrap, columns=("status", "watcher", "task", "ts"), show="headings", selectmode="browse")
        self.inc_tree.heading("status", text="Status")
        self.inc_tree.heading("watcher", text="Watcher")
        self.inc_tree.heading("task", text="What Is Incomplete / Action Needed")
        self.inc_tree.heading("ts", text="Detected (12h)")
        self.inc_tree.column("status", width=74, minwidth=68, stretch=False)
        self.inc_tree.column("watcher", width=155, minwidth=115, stretch=False)
        self.inc_tree.column("task", width=290, minwidth=160, stretch=True)
        self.inc_tree.column("ts", width=155, minwidth=130, stretch=False)
        self.inc_tree.tag_configure("FAILED", background="#FEE2E2", foreground="#991B1B")
        self.inc_tree.tag_configure("PENDING", background="#FEF3C7", foreground="#92400E")
        self.inc_tree.tag_configure("ALERT", background="#FFEDD5", foreground="#9A3412")
        self.inc_tree.tag_configure("STOPPED", background="#F1F5F9", foreground="#475569")
        self.inc_tree.tag_configure("CLEAN", background="#ECFDF5", foreground="#065F46")
        inc_sb = ttk.Scrollbar(inc_wrap, orient="vertical", command=self.inc_tree.yview)
        self.inc_tree.configure(yscrollcommand=inc_sb.set)
        self.inc_tree.pack(side="left", fill="both", expand=True)
        inc_sb.pack(side="right", fill="y")

        done_frame = tk.Frame(vsplit, bg="#FFFFFF")
        done_frame.grid(row=2, column=0, sticky="nsew")
        done_frame.pack_propagate(False)
        done_hdr = tk.Frame(done_frame, bg="#ECFDF5", padx=10, pady=6, highlightbackground="#A7F3D0", highlightthickness=1)
        done_hdr.pack(fill="x", pady=(4, 0))
        self.done_hdr_var = tk.StringVar(value="✅ Completed Previous Watcher Tasks (0)")
        tk.Label(done_hdr, textvariable=self.done_hdr_var, font=("Segoe UI", 10, "bold"), fg="#065F46", bg="#ECFDF5").pack(side="left")

        done_wrap = tk.Frame(done_frame, bg="#FFFFFF")
        done_wrap.pack(fill="both", expand=True, pady=(4, 0))
        self.done_tree = ttk.Treeview(done_wrap, columns=("ts", "watcher", "task"), show="headings", selectmode="browse")
        self.done_tree.heading("ts", text="Completed At (12h)")
        self.done_tree.heading("watcher", text="Watcher")
        self.done_tree.heading("task", text="Completed Task")
        self.done_tree.column("ts", width=155, minwidth=130, stretch=False)
        self.done_tree.column("watcher", width=165, minwidth=120, stretch=False)
        self.done_tree.column("task", width=330, minwidth=180, stretch=True)
        self.done_tree.tag_configure("even", background="#FFFFFF", foreground="#0F172A")
        self.done_tree.tag_configure("odd", background="#F8FAFC", foreground="#0F172A")
        done_sb = ttk.Scrollbar(done_wrap, orient="vertical", command=self.done_tree.yview)
        self.done_tree.configure(yscrollcommand=done_sb.set)
        self.done_tree.pack(side="left", fill="both", expand=True)
        done_sb.pack(side="right", fill="y")

        # TAB 2: Pending Git & Unsynced Changes
        t_git = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_git, text="🔍 Unsynced / Git Status")

        gbar = tk.Frame(t_git, bg="#FFFFFF")
        gbar.pack(fill="x", pady=(0, 8))
        self.git_summary_var = tk.StringVar(value="Checking repository…")
        tk.Label(gbar, textvariable=self.git_summary_var, font=("Segoe UI", 10, "bold"), fg="#0F172A", bg="#FFFFFF").pack(side="left")
        self._btn(gbar, "⚡ Force Commit & Push", "#1D4ED8", self.force_git_sync, px=10, py=4, font_sz=9).pack(side="right")

        tk.Label(t_git, text="Modified / Untracked / Unsynced Files (git status --porcelain):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.git_dirty_box = tk.Text(t_git, height=13, font=("Consolas", 9), bg="#0B1220", fg="#FDE68A", insertbackground="#FFFFFF", relief="flat", padx=10, pady=8, wrap="none")
        self.git_dirty_box.pack(fill="both", expand=True, pady=(4, 10))

        tk.Label(t_git, text="Latest 12 Commits on Repo (12-hour AM/PM):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.git_log_box = tk.Text(t_git, height=12, font=("Consolas", 9), bg="#F8FAFC", fg="#0F172A", relief="solid", bd=1, padx=8, pady=6, wrap="none")
        self.git_log_box.pack(fill="both", expand=True, pady=(4, 0))

        # TAB 3: Live Command Console & Log Viewer
        t_con = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_con, text="📜 Live Output & Logs")

        cbar = tk.Frame(t_con, bg="#FFFFFF")
        cbar.pack(fill="x", pady=(0, 6))
        self._btn(cbar, "Autopush Log", "#334155", lambda: self.show_file_in_console(HOME_DIR / "github_autopush_watcher.log", "GitHub Autopush Log"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "Rules Log", "#334155", lambda: self.show_file_in_console(HOME_DIR / "universal_rules_watcher.log", "Universal Rules Log"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "Standards", "#334155", lambda: self.show_file_in_console(REPO_ROOT / "documentation" / "standards-sync-status.md", "Standards Sync Status"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "Sheet Alerts", "#334155", lambda: self.show_file_in_console(STATE_DIR / "sheet_drive_sync_alerts.md", "Sheet <-> Drive Deletion Alerts"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "PDF Report", "#334155", lambda: self.show_file_in_console(STATE_DIR / "pdf_library_status.md", "PDF Library Status"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "Clear", "#94A3B8", self.clear_console, px=8, py=4, font_sz=8).pack(side="right")

        self.console = tk.Text(t_con, font=("Consolas", 9), bg="#0B1220", fg="#E2E8F0", insertbackground="#FFFFFF", relief="flat", padx=10, pady=8, wrap="word")
        csb = ttk.Scrollbar(t_con, orient="vertical", command=self.console.yview)
        self.console.configure(yscrollcommand=csb.set)
        self.console.pack(side="left", fill="both", expand=True)
        csb.pack(side="right", fill="y")

        # TAB 4: Live Activity Feed
        t_feed = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_feed, text="⚡ Live Activity Feed")
        tk.Label(t_feed, text="Last 50 Repository Events (12-hour AM/PM — newest at top):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w", pady=(0, 6))
        self.feed_box = tk.Text(t_feed, font=("Consolas", 9), bg="#0F172A", fg="#A7F3D0", relief="flat", padx=10, pady=8, wrap="word")
        fsb = ttk.Scrollbar(t_feed, orient="vertical", command=self.feed_box.yview)
        self.feed_box.configure(yscrollcommand=fsb.set)
        self.feed_box.pack(side="left", fill="both", expand=True)
        fsb.pack(side="right", fill="y")

    def _build_footer(self) -> None:
        ftr = tk.Frame(self.root, bg="#0F172A", padx=18, pady=7)
        ftr.pack(fill="x")
        tk.Label(ftr, text=f"Repo: {REPO_ROOT}", font=("Segoe UI", 9), fg="#CBD5E1", bg="#0F172A").pack(side="left")
        self._btn(ftr, "📂 Open Repo Folder", "#1E293B", lambda: os.startfile(str(REPO_ROOT)), px=10, py=3, font_sz=8).pack(side="right", padx=(8, 0))
        self.clock_var = tk.StringVar(value="Last refresh: —")
        tk.Label(ftr, textvariable=self.clock_var, font=("Consolas", 9), fg="#7DD3FC", bg="#0F172A").pack(side="right")

    # ── Task Filter & Fix Helpers ──────────────────────────────────────────
    def focus_watcher_tasks(self, watcher_title: str) -> None:
        self.task_filter.set(watcher_title)
        self.nb.select(0)
        self._render_task_tables()

    def _render_task_tables(self) -> None:
        filt = self.task_filter.get()
        inc_all = self.last_audit.get("incomplete", [])
        done_all = self.last_audit.get("completed", [])

        inc = inc_all if filt == "All Watchers" else [x for x in inc_all if x["watcher"] == filt]
        done = done_all if filt == "All Watchers" else [x for x in done_all if x["watcher"] == filt]

        scope = "" if filt == "All Watchers" else f"  ·  Filter: {filt}"
        self.inc_hdr_var.set(f"❌ Incomplete / Pending / Failed Watcher Tasks ({len(inc)}){scope}")
        self.done_hdr_var.set(f"✅ Completed Previous Watcher Tasks ({len(done)}){scope}")

        for item in self.inc_tree.get_children():
            self.inc_tree.delete(item)
        if inc:
            for x in inc:
                self.inc_tree.insert("", "end", values=(x["status"], x["watcher"], x["task"], x["ts"]), tags=(x["status"],))
        else:
            self.inc_tree.insert("", "end", values=("OK", filt, "✓ All tasks completed — no failures, pending syncs, or stopped watchers!", "—"), tags=("CLEAN",))

        for item in self.done_tree.get_children():
            self.done_tree.delete(item)
        if done:
            for idx, x in enumerate(done):
                tag = "even" if idx % 2 == 0 else "odd"
                self.done_tree.insert("", "end", values=(x["ts"], x["watcher"], x["task"]), tags=(tag,))
        else:
            self.done_tree.insert("", "end", values=("—", filt, "No completed tasks logged for this filter yet."), tags=("even",))

    def force_selected_incomplete_task(self) -> None:
        sel = self.inc_tree.selection()
        if not sel:
            self.action_var.set("Select a row in Incomplete Tasks first")
            return
        vals = self.inc_tree.item(sel[0], "values")
        if not vals or vals[0] == "OK":
            return
        status, watcher_title = vals[0], vals[1]
        if watcher_title == PDF_WATCHER_TITLE:
            if status == "STOPPED":
                self.toggle_pdf_daemon()
            else:
                self.force_pdf_scan()
            return
        cfg = TITLE_TO_CFG.get(watcher_title)
        if not cfg:
            self.force_git_sync()
            return
        if status == "STOPPED":
            self.toggle_one(cfg)
        elif watcher_title == "Standards & Sheet <-> Drive Sync" and "approval alert" in str(vals[2]).lower():
            self.show_file_in_console(STATE_DIR / "sheet_drive_sync_alerts.md", "Sheet <-> Drive Deletion Approval Alerts")
        else:
            self.force_run_one(cfg)

    # ── Console & Inspector Helpers ────────────────────────────────────────
    def _log_console(self, text: str) -> None:
        self.console.configure(state="normal")
        self.console.insert("end", text)
        self.console.see("end")
        self.console.configure(state="disabled")

    def clear_console(self) -> None:
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")

    def show_file_in_console(self, path: Path, label: str) -> None:
        self.nb.select(2)
        self.clear_console()
        if not path.exists():
            self._log_console(f"[{label}] File not found: {path}\n")
            return
        lines = _tail_lines(path, count=140, max_bytes=98304)
        self._log_console(f"=== {label} ({path}) — last {len(lines)} lines ===\n\n" + "\n".join(lines) + "\n")

    def inspect_watcher_log(self, cfg: dict) -> None:
        self.show_file_in_console(cfg["log"], f"{cfg['title']} ({cfg['script']})")

    def _run_cmd_async(self, watcher_title: str, label: str, cmd: list[str], switch_to_console: bool = True) -> None:
        if switch_to_console:
            self.nb.select(2)
        self.action_var.set(f"Scanning: {label}…")
        stamp = _now_12h_time()
        self._log_console(f"\n[{stamp}] 🔍 MANUAL FORCE SCAN: {label}\n")

        def work() -> None:
            try:
                res = subprocess.run(
                    cmd, cwd=str(REPO_ROOT), capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=240, creationflags=NO_WINDOW,
                )
                out = (res.stdout or "") + (res.stderr or "")
                code = res.returncode
            except Exception as exc:
                out = f"[ERROR] {exc}\n"
                code = -1

            summary_line = (out.strip().splitlines()[-1] if out.strip() else "Completed with exit 0")
            _append_manual_task_record(watcher_title, "DONE" if code == 0 else "FAILED", f"{label}: {summary_line}")

            def done() -> None:
                self._log_console((out.strip() or "(no output)") + f"\n[EXIT {code}] {label} finished at {_now_12h_time()}.\n")
                self.action_var.set(f"{'✓ Done' if code == 0 else '✗ Failed'}: {label}")
                self.refresh_async()

            self.root.after(0, done)

        threading.Thread(target=work, daemon=True).start()

    # ── Manual Force-Scan Actions ──────────────────────────────────────────
    def force_run_one(self, cfg: dict) -> None:
        self._run_cmd_async(cfg["title"], f"{cfg['title']} (Force Scan)", cfg["once_cmd"])

    def force_git_sync(self) -> None:
        self._run_cmd_async("GitHub Auto-Push", "GitHub Auto-Push (Force Sync)", [sys.executable, str(SCRIPTS_DIR / "watch_github_autopush.py"), "--once"])

    def force_git_pull(self) -> None:
        self._run_cmd_async("GitHub Auto-Push", "Git Pull --Rebase --Autostash", ["git", "-C", str(REPO_ROOT), "pull", "--rebase", "--autostash", "origin", "main"])

    def force_pdf_scan(self) -> None:
        ps1 = SCRIPTS_DIR / "run_pdf_library_watch.ps1"
        self._run_cmd_async(PDF_WATCHER_TITLE, "PDF Book Library Drive Scan", ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)])

    def force_run_all_once(self) -> None:
        self.nb.select(2)
        self.action_var.set("Force scanning ALL 9 watchers…")
        stamp = _now_12h_time()
        self._log_console(f"\n[{stamp}] 🔍 FORCE SCAN ALL 9 WATCHERS (ONE-SHOT SEQUENCE)\n")

        def work() -> None:
            for cfg in WATCHERS:
                self.root.after(0, lambda t=cfg["title"]: self._log_console(f"--- {t} ---\n"))
                try:
                    res = subprocess.run(
                        cfg["once_cmd"], cwd=str(REPO_ROOT), capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=120, creationflags=NO_WINDOW,
                    )
                    out = ((res.stdout or "") + (res.stderr or "")).strip()[:800] or "(ok)"
                    code = res.returncode
                    msg = f"{out}\n[exit {code}]\n"
                except Exception as exc:
                    out = str(exc)
                    code = -1
                    msg = f"[ERR] {exc}\n"
                _append_manual_task_record(cfg["title"], "DONE" if code == 0 else "FAILED", f"Force ALL: {out.splitlines()[-1] if out.splitlines() else 'ok'}")
                self.root.after(0, lambda m=msg: self._log_console(m))
            # Also scan PDF library as #9
            self.root.after(0, lambda: self._log_console(f"--- {PDF_WATCHER_TITLE} ---\n"))
            ps1 = SCRIPTS_DIR / "run_pdf_library_watch.ps1"
            try:
                res = subprocess.run(
                    ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)],
                    cwd=str(REPO_ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace",
                    timeout=180, creationflags=NO_WINDOW,
                )
                out = ((res.stdout or "") + (res.stderr or "")).strip()[:800] or "(ok)"
                code = res.returncode
            except Exception as exc:
                out = str(exc)
                code = -1
            _append_manual_task_record(PDF_WATCHER_TITLE, "DONE" if code == 0 else "FAILED", f"Force ALL: {out.splitlines()[-1] if out.splitlines() else 'ok'}")
            self.root.after(0, lambda m=f"{out}\n[exit {code}]\n": self._log_console(m))
            self.root.after(0, lambda: (self.action_var.set("✓ Force Scan ALL (9) complete"), self.refresh_async()))

        threading.Thread(target=work, daemon=True).start()

    # ── Start / Stop / Restart Controls ────────────────────────────────────
    def start_all(self) -> None:
        self.action_var.set("Starting all 9 watchers…")

        def work() -> None:
            cur = query_running_watchers()
            started = 0
            for cfg in WATCHERS:
                if not cur.get(cfg["script"]):
                    start_watcher(cfg["script"], cfg["daemon_args"])
                    started += 1
            if not cur.get(PDF_WATCHER_SCRIPT):
                start_pdf_daemon()
                started += 1
            self.root.after(900, lambda: (self.action_var.set(f"✓ Started {started} watcher(s)"), self.refresh_async()))

        threading.Thread(target=work, daemon=True).start()

    def stop_all(self) -> None:
        self.action_var.set("Stopping all watchers…")

        def work() -> None:
            cur = query_running_watchers()
            all_pids = [p for pids in cur.values() for p in pids]
            stop_pids(all_pids)
            self.root.after(600, lambda: (self.action_var.set(f"■ Stopped {len(all_pids)} process(es)"), self.refresh_async()))

        threading.Thread(target=work, daemon=True).start()

    def toggle_pdf_daemon(self) -> None:
        pids = self.running.get(PDF_WATCHER_SCRIPT, [])
        if pids:
            self.action_var.set("Stopping PDF Library Watcher…")
            def work() -> None:
                stop_pids(pids)
                self.root.after(500, lambda: (self.action_var.set("■ Stopped PDF Library Watcher"), self.refresh_async()))
            threading.Thread(target=work, daemon=True).start()
        else:
            self.action_var.set("Starting PDF Library Watcher…")
            def work() -> None:
                start_pdf_daemon()
                self.root.after(700, lambda: (self.action_var.set("▶ Started PDF Library Watcher"), self.refresh_async()))
            threading.Thread(target=work, daemon=True).start()

    def toggle_one(self, cfg: dict) -> None:
        script = cfg["script"]
        pids = self.running.get(script, [])
        if pids:
            self.action_var.set(f"Stopping {cfg['title']}…")
            def work() -> None:
                stop_pids(pids)
                self.root.after(500, lambda: (self.action_var.set(f"■ Stopped {cfg['title']}"), self.refresh_async()))
            threading.Thread(target=work, daemon=True).start()
        else:
            self.action_var.set(f"Starting {cfg['title']}…")
            def work() -> None:
                start_watcher(script, cfg["daemon_args"])
                self.root.after(700, lambda: (self.action_var.set(f"▶ Started {cfg['title']}"), self.refresh_async()))
            threading.Thread(target=work, daemon=True).start()

    def restart_one(self, cfg: dict) -> None:
        script = cfg["script"]
        pids = self.running.get(script, [])
        self.action_var.set(f"Restarting {cfg['title']}…")
        def work() -> None:
            if pids:
                stop_pids(pids)
            start_watcher(script, cfg["daemon_args"])
            self.root.after(800, lambda: (self.action_var.set(f"↻ Restarted {cfg['title']}"), self.refresh_async()))
        threading.Thread(target=work, daemon=True).start()

    # ── Live Telemetry Refresh Loop ────────────────────────────────────────
    def refresh_async(self) -> None:
        if self._busy:
            return
        self._busy = True

        def work() -> None:
            running = query_running_watchers()
            statuses = query_live_statuses()
            git_info = query_git_status()
            pdf_details = query_pdf_library_details()
            events = _read_recent_events(limit=120)
            audit = query_task_audit(running, git_info, events, pdf_details)
            self.root.after(0, lambda: self._apply_ui(running, statuses, git_info, pdf_details, events, audit))

        threading.Thread(target=work, daemon=True).start()

    def _apply_ui(self, running: dict, statuses: dict, git_info: dict, pdf_details: dict, events: list[dict], audit: dict) -> None:
        self.running = running
        self.last_audit = audit

        cnt = sum(1 for w in WATCHERS if running.get(w["script"])) + (1 if running.get(PDF_WATCHER_SCRIPT) else 0)
        tot = len(WATCHERS) + 1
        self.run_badge_var.set(f"Watchers: {cnt} / {tot} Running")
        if cnt == 0:
            self.run_badge.configure(bg="#FEE2E2", fg="#991B1B")
        elif cnt == tot:
            self.run_badge.configure(bg="#DCFCE7", fg="#166534")
        else:
            self.run_badge.configure(bg="#FEF3C7", fg="#92400E")

        n_inc = len(audit["incomplete"])
        n_done = len(audit["completed"])
        if n_inc > 0:
            has_fail = any(x["status"] == "FAILED" for x in audit["incomplete"])
            self.tasks_badge_var.set(f"⚠ {n_inc} Incomplete · ✓ {n_done} Done")
            self.tasks_badge.configure(bg="#FEE2E2" if has_fail else "#FEF3C7", fg="#991B1B" if has_fail else "#92400E")
        else:
            self.tasks_badge_var.set(f"✓ 0 Incomplete · {n_done} Done")
            self.tasks_badge.configure(bg="#DCFCE7", fg="#166534")

        dirty = git_info["dirty"]
        ahead, behind = git_info["ahead"], git_info["behind"]
        if dirty or ahead or behind:
            self.git_badge_var.set(f"⚠ Git: {len(dirty)} dirty · ↑{ahead} ↓{behind}")
            self.git_badge.configure(bg="#FEF3C7", fg="#92400E")
            self.git_summary_var.set(f"Branch: {git_info['branch']}  ·  {len(dirty)} unsynced file(s)  ·  ↑{ahead} ahead  ↓{behind} behind")
        else:
            self.git_badge_var.set(f"✓ Git: {git_info['branch']} Synced")
            self.git_badge.configure(bg="#DCFCE7", fg="#166534")
            self.git_summary_var.set(f"Branch: {git_info['branch']}  ·  Working tree 100% clean & synced")

        self.git_dirty_box.configure(state="normal")
        self.git_dirty_box.delete("1.0", "end")
        if dirty:
            self.git_dirty_box.insert("1.0", "\n".join(dirty))
        else:
            self.git_dirty_box.insert("1.0", "✓ No modified or untracked files pending sync.")
        self.git_dirty_box.configure(state="disabled")

        self.git_log_box.configure(state="normal")
        self.git_log_box.delete("1.0", "end")
        self.git_log_box.insert("1.0", "\n".join(git_info["commits"]) or "(no commits)")
        self.git_log_box.configure(state="disabled")

        # Update Card 1: PDF Book Library Watcher (Diff + Title/Author/Folder table)
        counts = audit["counts"]
        pdf_pids = running.get(PDF_WATCHER_SCRIPT, [])
        if pdf_pids:
            self.pdf_dot.configure(text="●", fg="#059669")
            self.pdf_state_lbl.configure(text=f"● RUNNING (PID {pdf_pids[0]})", bg="#DCFCE7", fg="#166534")
            self.pdf_toggle_btn.configure(text="■ Stop", bg="#DC2626", activebackground="#B91C1C")
        else:
            self.pdf_dot.configure(text="○", fg="#94A3B8")
            self.pdf_state_lbl.configure(text="○ STOPPED", bg="#F1F5F9", fg="#64748B")
            self.pdf_toggle_btn.configure(text="▶ Start", bg="#059669", activebackground="#047857")

        pbg, pbar, pfg = TONE_COLORS.get(pdf_details.get("tone", "ok"), TONE_COLORS["ok"])
        self.pdf_sb.configure(bg=pbg)
        self.pdf_accent.configure(bg=pbar)
        self.pdf_lbl.configure(text=pdf_details["summary"], bg=pbg, fg=pfg)

        recent_books = list(pdf_details.get("recent_added", []))
        recent_books.sort(key=lambda x: str(x.get("createdTime") or x.get("drive_added_at") or ""))
        self.pdf_new_hdr_var.set(f"Newly Added PDF Books ({len(recent_books)} · Ordered by Google Drive Upload Time — Latest at Bottom)")
        pdf_sig = tuple((nb.get("id"), nb.get("drive_added_at"), nb.get("synced_at")) for nb in recent_books)
        if pdf_sig != self._last_pdf_sig:
            self._last_pdf_sig = pdf_sig
            for item in self.pdf_books_tree.get_children():
                self.pdf_books_tree.delete(item)
            if recent_books:
                last_iid = None
                for idx, nb in enumerate(recent_books, 1):
                    tag = "latest" if idx == len(recent_books) else "normal"
                    drive_at = _to_12h(nb.get("drive_added_at") or "")
                    synced_at = _to_12h(nb.get("synced_at") or nb.get("added_at") or "")
                    last_iid = self.pdf_books_tree.insert(
                        "", "end",
                        values=(idx, nb.get("title", "—"), nb.get("author", "—"), nb.get("folder") or "/", drive_at, synced_at),
                        tags=(tag,),
                    )
                if last_iid:
                    self.pdf_books_tree.see(last_iid)
            else:
                self.pdf_books_tree.insert("", "end", values=("—", "No newly added books recorded yet", "—", "—", "—", "—"), tags=("normal",))

        pc = counts.get(PDF_WATCHER_TITLE, {"done": 0, "pending": 0})
        if pc["pending"] > 0:
            self.pdf_pill.configure(text=f"⚠ {pc['pending']} pending · ✓ {pc['done']}", bg="#FEF3C7", fg="#92400E")
        else:
            self.pdf_pill.configure(text=f"✓ {pc['done']} done", bg="#ECFDF5", fg="#065F46")

        # Update Cards 2–9: All 8 Python Watchers
        for cfg in WATCHERS:
            script = cfg["script"]
            title = cfg["title"]
            w = self.row_widgets[script]
            pids = running.get(script, [])
            text, tone = statuses.get(script, ("Waiting for activity…", "idle"))

            c_info = counts.get(title, {"done": 0, "pending": 0})
            if c_info["pending"] > 0:
                w["pill"].configure(text=f"⚠ {c_info['pending']} pending · ✓ {c_info['done']}", bg="#FEF3C7", fg="#92400E")
            else:
                w["pill"].configure(text=f"✓ {c_info['done']} done", bg="#ECFDF5", fg="#065F46")

            if pids:
                w["dot"].configure(text="●", fg="#059669")
                w["state"].configure(text=f"● RUNNING (PID {pids[0]})", bg="#DCFCE7", fg="#166534")
                w["toggle"].configure(text="■ Stop", bg="#DC2626", activebackground="#B91C1C")
            else:
                w["dot"].configure(text="○", fg="#94A3B8")
                w["state"].configure(text="○ STOPPED", bg="#F1F5F9", fg="#64748B")
                w["toggle"].configure(text="▶ Start", bg="#059669", activebackground="#047857")
                if tone == "ok":
                    tone = "idle"
                    text = f"[STOPPED]  Last: {text}"
            bg, bar_col, fg = TONE_COLORS.get(tone, TONE_COLORS["idle"])
            w["sb"].configure(bg=bg)
            w["accent"].configure(bg=bar_col)
            w["sb_lbl"].configure(text=text, bg=bg, fg=fg)

        self._render_task_tables()

        self.feed_box.configure(state="normal")
        self.feed_box.delete("1.0", "end")
        if events:
            self.feed_box.insert("1.0", "\n".join(_fmt_event(e, limit=120) for e in reversed(events[-50:])))
        else:
            self.feed_box.insert("1.0", "(No events recorded in .agents_live/events.jsonl yet)")
        self.feed_box.configure(state="disabled")

        self.clock_var.set(f"Last refresh: {_now_12h_time()}")
        self._busy = False

    def _poll_loop(self) -> None:
        if self.auto_refresh.get():
            self.refresh_async()
        self.root.after(3000, self._poll_loop)


def main() -> None:
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("AIAgeNotebook.WatcherControl")
        except Exception:
            pass
    root = tk.Tk()
    icon_path = GUI_DIR / "watcher_app.ico"
    if icon_path.exists():
        try:
            root.iconbitmap(default=str(icon_path))
        except Exception:
            pass
    WatcherControlApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
