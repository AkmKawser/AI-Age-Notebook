"""AI-Age-Notebook Mission Control — Full-size Windows GUI to monitor, control, and manually force-sync all repository watchers (zero external dependencies; built-in tkinter + ttk)."""

from __future__ import annotations

import datetime
import json
import os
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
HOME_DIR = Path.home()
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# (friendly_name, script_filename, daemon_args, force_once_cmd, plain_description, log_or_state_path)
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
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_sheet_standards.py"), "--once"],
        "desc": "Tracks Doc/Slide standard SHA256 hashes and monitors Master Sheet <-> Drive sync.",
        "log": REPO_ROOT / "documentation" / "standards-sync-status.md",
    },
]

TONE_COLORS = {
    "ok": ("#ECFDF5", "#059669", "#065F46"),
    "info": ("#EFF6FF", "#2563EB", "#1E3A8A"),
    "warn": ("#FFFBEB", "#D97706", "#92400E"),
    "err": ("#FEF2F2", "#DC2626", "#991B1B"),
    "idle": ("#F1F5F9", "#94A3B8", "#475569"),
}


def _fmt_mtime(path: Path) -> str:
    try:
        return datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime("%H:%M:%S")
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


def _read_recent_events(limit: int = 80) -> list[dict]:
    if not EVENTS_FILE.exists():
        return []
    out: list[dict] = []
    for ln in _tail_lines(EVENTS_FILE, count=limit, max_bytes=98304):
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
        ts = datetime.datetime.fromtimestamp(raw_t).strftime("%H:%M:%S")
    else:
        ts = str(ev.get("ts") or ev.get("time") or "")[-8:]
    kind = str(ev.get("kind") or ev.get("type") or "event")
    what = str(ev.get("what") or ev.get("message") or ev.get("summary") or ev.get("detail") or "")
    who = str(ev.get("agent") or ev.get("who") or "").strip()
    body = f"[{who}] {kind}: {what}" if who else f"{kind}: {what}"
    return f"{ts}  ·  {_short(body, limit)}" if ts else _short(body, limit + 8)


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
        return (newest.name, _fmt_mtime(newest))
    except Exception:
        return ("", "")


def query_git_status() -> dict:
    """Return live git dirty files, ahead/behind counts, and recent commits."""
    def _git(*args: str) -> str:
        try:
            r = subprocess.run(
                ["git", "-C", str(REPO_ROOT), "-c", "core.quotepath=off", *args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=8,
                creationflags=NO_WINDOW,
            )
            return r.stdout.strip()
        except Exception:
            return ""

    porcelain = [ln for ln in _git("status", "--porcelain").splitlines() if ln.strip()]
    ahead = _git("rev-list", "--count", "@{u}..HEAD") or "0"
    behind = _git("rev-list", "--count", "HEAD..@{u}") or "0"
    commits = [ln for ln in _git("log", "-n", "10", "--pretty=format:%h  %ad  %s", "--date=format:%H:%M").splitlines() if ln.strip()]
    branch = _git("rev-parse", "--abbrev-ref", "HEAD") or "main"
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

    # 1. GitHub Auto-Push
    line = _tail_line(HOME_DIR / "github_autopush_watcher.log")
    if line:
        low = line.lower()
        tone = "err" if any(k in low for k in ("error", "fail", "conflict", "abort")) else "ok"
        statuses["watch_github_autopush.py"] = (_short(line), tone)
    else:
        statuses["watch_github_autopush.py"] = ("No autopush log yet — click Force Run to sync now", "idle")

    # 2. Universal Rules
    line = _tail_line(HOME_DIR / "universal_rules_watcher.log")
    if line:
        tone = "err" if any(k in line.lower() for k in ("error", "fail", "conflict")) else "ok"
        statuses["watch_universal_rules.py"] = (_short(line), tone)
    else:
        statuses["watch_universal_rules.py"] = ("No rule sync log yet — waiting for rule or chatLog changes", "idle")

    # 3. Rules Gate
    hit = _latest_event_matching(events, ("rules-gate", "rules_gate", "gate pass", "gate fail"))
    if hit:
        statuses["watch_rules_gate.py"] = (hit, "err" if "fail" in hit.lower() else "ok")
    else:
        statuses["watch_rules_gate.py"] = ("Ready — checks notes & rules compliance before publishing", "info")

    # 4. Diagrams
    hit = _latest_event_matching(events, ("diagram-watcher", "diagram", "overlap"))
    if hit:
        statuses["watch_diagrams.py"] = (hit, "info")
    else:
        fn, ts = _latest_file_in(REPO_ROOT / "engine" / "diagram_style")
        statuses["watch_diagrams.py"] = (f"{ts}  ·  Latest style asset: {fn}" if fn else "Ready — watches icon store & overlaps", "info")

    # 5. Agent Activity
    if events:
        statuses["watch_agent_activity.py"] = (_fmt_event(events[-1]), "ok")
    else:
        statuses["watch_agent_activity.py"] = ("No live activity events yet", "idle")

    # 6. Architecture
    hit = _latest_event_matching(events, ("architecture-watcher", "folder_structure", "script_categories", "courses_and_books", "architecture_overview"))
    if hit:
        statuses["watch_architecture.py"] = (hit, "warn" if "please update" in hit.lower() else "ok")
    else:
        fn, ts = _latest_file_in(REPO_ROOT / "architecture" / "architecture image")
        statuses["watch_architecture.py"] = (f"{ts}  ·  Latest diagram: {fn}" if fn else "Ready — watches scripts & folder layout", "info")

    # 7. Documentation
    fn, ts = _latest_file_in(REPO_ROOT / "documentation" / "reference")
    if fn:
        statuses["watch_documentation.py"] = (f"{ts}  ·  Regenerated documentation/reference/{fn}", "ok")
    else:
        statuses["watch_documentation.py"] = ("Ready — regenerates documentation/reference/", "idle")

    # 8. Standards & Sheet Sync
    ledger_p = STATE_DIR / "note_standards_ledger.json"
    if ledger_p.exists():
        ts = _fmt_mtime(ledger_p)
        try:
            led = json.loads(ledger_p.read_text(encoding="utf-8-sig"))
            dh = str(led.get("active_doc_hash") or led.get("doc_hash") or "")[:12]
            sh = str(led.get("active_slide_hash") or led.get("slide_hash") or "")[:12]
            msg = f"{ts}  ·  Doc {dh or '—'}  |  Slide {sh or '—'}" if (dh or sh) else f"{ts}  ·  Standards ledger updated ({len(led)} keys)"
            statuses["watch_sheet_standards.py"] = (msg, "ok")
        except Exception:
            statuses["watch_sheet_standards.py"] = (f"{ts}  ·  Standards ledger refreshed", "ok")
    else:
        statuses["watch_sheet_standards.py"] = ("No ledger snapshot yet", "idle")

    return statuses


def query_pdf_library_summary() -> tuple[str, str]:
    snap = STATE_DIR / "pdf_library_snapshot.json"
    if not snap.exists():
        return ("Not seeded yet — click Scan PDF Library", "warn")
    try:
        d = json.loads(snap.read_text(encoding="utf-8-sig"))
        cnt = d.get("count", len(d.get("books", {})))
        ts = str(d.get("updated_at") or _fmt_mtime(snap))
        return (f"{cnt} PDFs tracked (3.AGENTIC AI/.BOOKS)  ·  Last scan: {ts}", "ok")
    except Exception:
        return ("PDF snapshot readable", "info")


def query_running_watchers() -> dict[str, list[int]]:
    ps_cmd = (
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe' OR Name='pythonw.exe'\" "
        "| Where-Object { $_.CommandLine -match 'watch_[a-z_]+\\.py' } "
        "| Select-Object ProcessId, CommandLine "
        "| ConvertTo-Json -Compress"
    )
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            timeout=8,
            creationflags=NO_WINDOW,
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


def stop_pids(pids: list[int]) -> None:
    for pid in pids:
        subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, creationflags=NO_WINDOW)


class WatcherControlApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AI-Age-Notebook · Watcher Mission Control")
        self.root.geometry("1420x880")
        self.root.minsize(1120, 740)
        self.root.configure(bg="#E2E8F0")
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        self.running: dict[str, list[int]] = {}
        self._busy = False
        self.auto_refresh = tk.BooleanVar(value=True)

        self._build_header()
        self._build_toolbar()
        self._build_main_panes()
        self._build_footer()

        self._log_console("Mission Control ready. Use '⚡ Run Once' on any watcher or '⚡ Force Git Sync Now' to manually override anytime.\n")
        self.refresh_async()
        self.root.after(3000, self._poll_loop)

    # ── UI Builders ────────────────────────────────────────────────────────
    def _btn(self, parent: tk.Widget, text: str, bg: str, cmd, fg: str = "#FFFFFF", px: int = 12, py: int = 6, font_sz: int = 9, width: int = 0) -> tk.Button:
        kw = dict(
            text=text, font=("Segoe UI", font_sz, "bold"), bg=bg, fg=fg,
            activebackground=bg, activeforeground=fg, bd=0, padx=px, pady=py,
            cursor="hand2", command=cmd,
        )
        if width:
            kw["width"] = width
        return tk.Button(parent, **kw)

    def _build_header(self) -> None:
        hdr = tk.Frame(self.root, bg="#0F172A", padx=22, pady=14)
        hdr.pack(fill="x")

        left = tk.Frame(hdr, bg="#0F172A")
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text="AI-Age-Notebook  ·  Watcher Mission Control", font=("Segoe UI", 17, "bold"), fg="#FFFFFF", bg="#0F172A").pack(anchor="w")
        tk.Label(left, text="Full telemetry, live unsynced-file detector, per-watcher status bars & 1-click manual force controls", font=("Segoe UI", 10), fg="#94A3B8", bg="#0F172A").pack(anchor="w", pady=(2, 0))

        badges = tk.Frame(hdr, bg="#0F172A")
        badges.pack(side="right")

        self.git_badge_var = tk.StringVar(value="Git: Checking…")
        self.git_badge = tk.Label(badges, textvariable=self.git_badge_var, font=("Segoe UI", 10, "bold"), fg="#0F172A", bg="#E2E8F0", padx=12, pady=6)
        self.git_badge.pack(side="left", padx=(0, 8))

        self.run_badge_var = tk.StringVar(value="Watchers: …")
        self.run_badge = tk.Label(badges, textvariable=self.run_badge_var, font=("Segoe UI", 10, "bold"), fg="#0F172A", bg="#E2E8F0", padx=12, pady=6)
        self.run_badge.pack(side="left")

    def _build_toolbar(self) -> None:
        bar = tk.Frame(self.root, bg="#FFFFFF", padx=18, pady=10, highlightbackground="#CBD5E1", highlightthickness=1)
        bar.pack(fill="x")

        self._btn(bar, "▶ Start All (8)", "#059669", self.start_all).pack(side="left", padx=(0, 7))
        self._btn(bar, "■ Stop All", "#DC2626", self.stop_all).pack(side="left", padx=(0, 14))

        self._btn(bar, "⚡ Force Git Sync Now", "#1D4ED8", self.force_git_sync).pack(side="left", padx=(0, 7))
        self._btn(bar, "⚡ Force Run ALL Once", "#6D28D9", self.force_run_all_once).pack(side="left", padx=(0, 7))
        self._btn(bar, "⬇ Git Pull --Rebase", "#0F766E", self.force_git_pull).pack(side="left", padx=(0, 7))
        self._btn(bar, "📚 Scan PDF Library", "#B45309", self.force_pdf_scan).pack(side="left", padx=(0, 14))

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
        paned = tk.PanedWindow(self.root, orient="horizontal", sashwidth=7, bg="#CBD5E1", bd=0)
        paned.pack(fill="both", expand=True, padx=10, pady=10)

        # ── LEFT PANE: Scrollable Watcher Cards ────────────────────────────
        left_wrap = tk.Frame(paned, bg="#F8FAFC")
        paned.add(left_wrap, minsize=680, width=820)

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
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        left_wrap.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_wheel))
        left_wrap.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        self.row_widgets: dict[str, dict[str, tk.Widget]] = {}
        for w in WATCHERS:
            script = w["script"]
            card = tk.Frame(self.cards_frame, bg="#FFFFFF", padx=14, pady=10, highlightbackground="#CBD5E1", highlightthickness=1)
            card.pack(fill="x", pady=5)

            top = tk.Frame(card, bg="#FFFFFF")
            top.pack(fill="x")

            dot = tk.Label(top, text="○", font=("Segoe UI", 14, "bold"), fg="#94A3B8", bg="#FFFFFF", width=2)
            dot.pack(side="left")

            title_box = tk.Frame(top, bg="#FFFFFF")
            title_box.pack(side="left", fill="x", expand=True, padx=(4, 8))
            tline = tk.Frame(title_box, bg="#FFFFFF")
            tline.pack(anchor="w", fill="x")
            tk.Label(tline, text=w["title"], font=("Segoe UI", 11, "bold"), fg="#0F172A", bg="#FFFFFF").pack(side="left")
            tk.Label(tline, text=f"  ({script})", font=("Consolas", 9), fg="#64748B", bg="#FFFFFF").pack(side="left")
            tk.Label(title_box, text=w["desc"], font=("Segoe UI", 9), fg="#475569", bg="#FFFFFF", anchor="w").pack(anchor="w", pady=(1, 0))

            pid_lbl = tk.Label(top, text="Stopped", font=("Consolas", 9, "bold"), fg="#64748B", bg="#F1F5F9", padx=8, pady=3)
            pid_lbl.pack(side="left", padx=(0, 8))

            # Per-watcher manual control buttons
            btns = tk.Frame(top, bg="#FFFFFF")
            btns.pack(side="right")
            toggle_btn = self._btn(btns, "▶ Start", "#10B981", lambda cfg=w: self.toggle_one(cfg), px=9, py=4, font_sz=9, width=7)
            toggle_btn.pack(side="left", padx=2)
            self._btn(btns, "↻", "#475569", lambda cfg=w: self.restart_one(cfg), px=7, py=4, font_sz=9).pack(side="left", padx=2)
            self._btn(btns, "⚡ Run Once", "#2563EB", lambda cfg=w: self.force_run_one(cfg), px=8, py=4, font_sz=9).pack(side="left", padx=2)
            self._btn(btns, "📄 Log", "#64748B", lambda cfg=w: self.inspect_watcher_log(cfg), px=7, py=4, font_sz=9).pack(side="left", padx=2)

            # Dedicated per-watcher status bar
            sb = tk.Frame(card, bg="#F1F5F9")
            sb.pack(fill="x", pady=(8, 0), padx=(28, 0))
            accent = tk.Frame(sb, bg="#94A3B8", width=5)
            accent.pack(side="left", fill="y")
            sb_lbl = tk.Label(sb, text="Checking latest activity…", font=("Consolas", 9), fg="#475569", bg="#F1F5F9", anchor="w", padx=9, pady=5)
            sb_lbl.pack(side="left", fill="x", expand=True)

            self.row_widgets[script] = {
                "dot": dot, "pid": pid_lbl, "toggle": toggle_btn,
                "sb": sb, "accent": accent, "sb_lbl": sb_lbl,
            }

        # Card 9: On-Demand PDF Book Library Tracker
        pdf_card = tk.Frame(self.cards_frame, bg="#FFFFFF", padx=14, pady=10, highlightbackground="#F59E0B", highlightthickness=1)
        pdf_card.pack(fill="x", pady=5)
        ptop = tk.Frame(pdf_card, bg="#FFFFFF")
        ptop.pack(fill="x")
        tk.Label(ptop, text="📚", font=("Segoe UI", 12), bg="#FFFFFF", width=2).pack(side="left")
        pinfo = tk.Frame(ptop, bg="#FFFFFF")
        pinfo.pack(side="left", fill="x", expand=True, padx=(4, 8))
        tk.Label(pinfo, text="PDF Book Library Watcher  (watch_pdf_library.py · Rule 162)", font=("Segoe UI", 11, "bold"), fg="#0F172A", bg="#FFFFFF").pack(anchor="w")
        tk.Label(pinfo, text="Tracks ADDED, RENAMED, MOVED, MODIFIED & DELETED PDFs in shared Drive book folders (PDF-only).", font=("Segoe UI", 9), fg="#475569", bg="#FFFFFF").pack(anchor="w")
        self._btn(ptop, "⚡ Scan Drive PDFs", "#B45309", self.force_pdf_scan, px=10, py=5, font_sz=9).pack(side="right", padx=2)
        self._btn(ptop, "📄 Report", "#64748B", lambda: self.show_file_in_console(STATE_DIR / "pdf_library_status.md", "PDF Library Report"), px=8, py=5, font_sz=9).pack(side="right", padx=2)

        self.pdf_sb = tk.Frame(pdf_card, bg="#ECFDF5")
        self.pdf_sb.pack(fill="x", pady=(8, 0), padx=(28, 0))
        self.pdf_accent = tk.Frame(self.pdf_sb, bg="#059669", width=5)
        self.pdf_accent.pack(side="left", fill="y")
        self.pdf_lbl = tk.Label(self.pdf_sb, text="Checking PDF snapshot…", font=("Consolas", 9), fg="#065F46", bg="#ECFDF5", anchor="w", padx=9, pady=5)
        self.pdf_lbl.pack(side="left", fill="x", expand=True)

        # ── RIGHT PANE: 3-Tab Telemetry & Manual Override Inspector ────────
        right_wrap = tk.Frame(paned, bg="#FFFFFF")
        paned.add(right_wrap, minsize=460, width=560)

        self.nb = ttk.Notebook(right_wrap)
        self.nb.pack(fill="both", expand=True, padx=6, pady=6)

        # Tab 1: Pending Git & Unsynced Changes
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

        tk.Label(t_git, text="Latest 10 Commits on Repo:", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.git_log_box = tk.Text(t_git, height=12, font=("Consolas", 9), bg="#F8FAFC", fg="#0F172A", relief="solid", bd=1, padx=8, pady=6, wrap="none")
        self.git_log_box.pack(fill="both", expand=True, pady=(4, 0))

        # Tab 2: Live Command Console & Log Viewer
        t_con = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_con, text="📜 Live Output & Logs")

        cbar = tk.Frame(t_con, bg="#FFFFFF")
        cbar.pack(fill="x", pady=(0, 6))
        self._btn(cbar, "Autopush Log", "#334155", lambda: self.show_file_in_console(HOME_DIR / "github_autopush_watcher.log", "GitHub Autopush Log"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "Rules Log", "#334155", lambda: self.show_file_in_console(HOME_DIR / "universal_rules_watcher.log", "Universal Rules Log"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "Standards", "#334155", lambda: self.show_file_in_console(REPO_ROOT / "documentation" / "standards-sync-status.md", "Standards Sync Status"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "PDF Report", "#334155", lambda: self.show_file_in_console(STATE_DIR / "pdf_library_status.md", "PDF Library Status"), px=8, py=4, font_sz=8).pack(side="left", padx=2)
        self._btn(cbar, "Clear", "#94A3B8", self.clear_console, px=8, py=4, font_sz=8).pack(side="right")

        self.console = tk.Text(t_con, font=("Consolas", 9), bg="#0B1220", fg="#E2E8F0", insertbackground="#FFFFFF", relief="flat", padx=10, pady=8, wrap="word")
        csb = ttk.Scrollbar(t_con, orient="vertical", command=self.console.yview)
        self.console.configure(yscrollcommand=csb.set)
        self.console.pack(side="left", fill="both", expand=True)
        csb.pack(side="right", fill="y")

        # Tab 3: Live Activity Feed
        t_feed = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_feed, text="⚡ Live Activity Feed")
        tk.Label(t_feed, text="Last 40 Repository Events (.agents_live/events.jsonl — newest at top):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w", pady=(0, 6))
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
        self.nb.select(1)
        self.clear_console()
        if not path.exists():
            self._log_console(f"[{label}] File not found: {path}\n")
            return
        lines = _tail_lines(path, count=120, max_bytes=98304)
        self._log_console(f"=== {label} ({path}) — last {len(lines)} lines ===\n\n" + "\n".join(lines) + "\n")

    def inspect_watcher_log(self, cfg: dict) -> None:
        self.show_file_in_console(cfg["log"], f"{cfg['title']} ({cfg['script']})")

    def _run_cmd_async(self, label: str, cmd: list[str], switch_to_console: bool = True) -> None:
        if switch_to_console:
            self.nb.select(1)
        self.action_var.set(f"Running: {label}…")
        stamp = datetime.datetime.now().strftime("%H:%M:%S")
        self._log_console(f"\n[{stamp}] ▶ MANUAL FORCE: {label}\n$ {' '.join(cmd)}\n")

        def work() -> None:
            try:
                res = subprocess.run(
                    cmd, cwd=str(REPO_ROOT), capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=180, creationflags=NO_WINDOW,
                )
                out = (res.stdout or "") + (res.stderr or "")
                code = res.returncode
            except Exception as exc:
                out = f"[ERROR] {exc}\n"
                code = -1

            def done() -> None:
                self._log_console((out.strip() or "(no output)") + f"\n[EXIT {code}] {label} finished.\n")
                self.action_var.set(f"{'✓ Done' if code == 0 else '✗ Failed'}: {label}")
                self.refresh_async()

            self.root.after(0, done)

        threading.Thread(target=work, daemon=True).start()

    # ── Manual Override Actions ────────────────────────────────────────────
    def force_run_one(self, cfg: dict) -> None:
        self._run_cmd_async(f"{cfg['title']} (--once)", cfg["once_cmd"])

    def force_git_sync(self) -> None:
        self._run_cmd_async("GitHub Auto-Push (--once)", [sys.executable, str(SCRIPTS_DIR / "watch_github_autopush.py"), "--once"])

    def force_git_pull(self) -> None:
        self._run_cmd_async("Git Pull --Rebase --Autostash", ["git", "-C", str(REPO_ROOT), "pull", "--rebase", "--autostash", "origin", "main"])

    def force_pdf_scan(self) -> None:
        ps1 = SCRIPTS_DIR / "run_pdf_library_watch.ps1"
        self._run_cmd_async("PDF Library Drive Scan", ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)])

    def force_run_all_once(self) -> None:
        self.nb.select(1)
        self.action_var.set("Running ALL watchers once…")
        stamp = datetime.datetime.now().strftime("%H:%M:%S")
        self._log_console(f"\n[{stamp}] ⚡ FORCE SYNC ALL WATCHERS (ONE-SHOT SEQUENCE)\n")

        def work() -> None:
            for cfg in WATCHERS:
                self.root.after(0, lambda t=cfg["title"]: self._log_console(f"--- {t} ---\n"))
                try:
                    res = subprocess.run(
                        cfg["once_cmd"], cwd=str(REPO_ROOT), capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=90, creationflags=NO_WINDOW,
                    )
                    out = ((res.stdout or "") + (res.stderr or "")).strip()[:800] or "(ok)"
                    msg = f"{out}\n[exit {res.returncode}]\n"
                except Exception as exc:
                    msg = f"[ERR] {exc}\n"
                self.root.after(0, lambda m=msg: self._log_console(m))
            self.root.after(0, lambda: (self.action_var.set("✓ Force Sync ALL complete"), self.refresh_async()))

        threading.Thread(target=work, daemon=True).start()

    # ── Start / Stop / Restart Controls ────────────────────────────────────
    def start_all(self) -> None:
        self.action_var.set("Starting all 8 watchers…")

        def work() -> None:
            cur = query_running_watchers()
            started = 0
            for cfg in WATCHERS:
                if not cur.get(cfg["script"]):
                    start_watcher(cfg["script"], cfg["daemon_args"])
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
            pdf_info = query_pdf_library_summary()
            events = _read_recent_events(limit=40)
            self.root.after(0, lambda: self._apply_ui(running, statuses, git_info, pdf_info, events))

        threading.Thread(target=work, daemon=True).start()

    def _apply_ui(self, running: dict, statuses: dict, git_info: dict, pdf_info: tuple[str, str], events: list[dict]) -> None:
        self.running = running
        cnt = sum(1 for w in WATCHERS if running.get(w["script"]))
        tot = len(WATCHERS)
        self.run_badge_var.set(f"Watchers: {cnt} / {tot} Running")
        if cnt == 0:
            self.run_badge.configure(bg="#FEE2E2", fg="#991B1B")
        elif cnt == tot:
            self.run_badge.configure(bg="#DCFCE7", fg="#166534")
        else:
            self.run_badge.configure(bg="#FEF3C7", fg="#92400E")

        # Git badge & Tab 1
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

        # Watcher cards
        for cfg in WATCHERS:
            script = cfg["script"]
            w = self.row_widgets[script]
            pids = running.get(script, [])
            text, tone = statuses.get(script, ("Waiting for activity…", "idle"))
            if pids:
                w["dot"].configure(text="●", fg="#10B981")
                w["pid"].configure(text=f"RUNNING · PID {pids[0]}", bg="#DCFCE7", fg="#166534")
                w["toggle"].configure(text="■ Stop", bg="#EF4444", activebackground="#DC2626")
            else:
                w["dot"].configure(text="○", fg="#94A3B8")
                w["pid"].configure(text="STOPPED", bg="#F1F5F9", fg="#64748B")
                w["toggle"].configure(text="▶ Start", bg="#10B981", activebackground="#059669")
                if tone == "ok":
                    tone = "idle"
                    text = f"[STOPPED]  Last: {text}"
            bg, bar_col, fg = TONE_COLORS.get(tone, TONE_COLORS["idle"])
            w["sb"].configure(bg=bg)
            w["accent"].configure(bg=bar_col)
            w["sb_lbl"].configure(text=text, bg=bg, fg=fg)

        # PDF card
        ptxt, ptone = pdf_info
        pbg, pbar, pfg = TONE_COLORS.get(ptone, TONE_COLORS["ok"])
        self.pdf_sb.configure(bg=pbg)
        self.pdf_accent.configure(bg=pbar)
        self.pdf_lbl.configure(text=ptxt, bg=pbg, fg=pfg)

        # Tab 3 Live Feed
        self.feed_box.configure(state="normal")
        self.feed_box.delete("1.0", "end")
        if events:
            self.feed_box.insert("1.0", "\n".join(_fmt_event(e, limit=120) for e in reversed(events)))
        else:
            self.feed_box.insert("1.0", "(No events recorded in .agents_live/events.jsonl yet)")
        self.feed_box.configure(state="disabled")

        self.clock_var.set(f"Last refresh: {datetime.datetime.now().strftime('%H:%M:%S')}")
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
