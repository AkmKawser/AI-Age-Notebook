"""Lightweight Windows GUI Control Panel to view, start, stop, and monitor live status bars for all 8 repository background watchers (zero external dependencies; uses built-in tkinter)."""

from __future__ import annotations

import datetime
import json
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path

GUI_DIR = Path(__file__).resolve().parent
REPO_ROOT = GUI_DIR.parent
SCRIPTS_DIR = REPO_ROOT / "engine" / "scripts"
STATE_DIR = REPO_ROOT / "engine" / "state"
EVENTS_FILE = REPO_ROOT / ".agents_live" / "events.jsonl"
HOME_DIR = Path.home()
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

WATCHERS: list[tuple[str, str, str]] = [
    ("watch_universal_rules.py", "", "Syncs universal rules & chat log"),
    ("watch_github_autopush.py", "", "Auto-commits, rebases & pushes to GitHub"),
    ("watch_rules_gate.py", "--watch", "Guards rules compliance gate"),
    ("watch_diagrams.py", "--watch", "Syncs icon store & checks diagram overlaps"),
    ("watch_agent_activity.py", "--watch", "Logs live multi-agent activity feed"),
    ("watch_architecture.py", "--watch", "Redraws architecture diagrams on change"),
    ("watch_documentation.py", "--watch", "Regenerates documentation/reference/"),
    ("watch_sheet_standards.py", "--watch", "Tracks Doc/Slide standards & Sheet <-> Drive sync"),
]


def _fmt_mtime(path: Path) -> str:
    try:
        dt = datetime.datetime.fromtimestamp(path.stat().st_mtime)
        return dt.strftime("%H:%M:%S")
    except Exception:
        return "—"


def _tail_line(path: Path, max_bytes: int = 8192) -> str:
    """Read the last non-empty line of a potentially large log file efficiently."""
    if not path.exists():
        return ""
    try:
        size = path.stat().st_size
        with path.open("rb") as f:
            if size > max_bytes:
                f.seek(size - max_bytes)
            chunk = f.read().decode("utf-8", errors="replace")
        lines = [ln.strip() for ln in chunk.splitlines() if ln.strip()]
        return lines[-1] if lines else ""
    except Exception:
        return ""


def _read_recent_events(limit: int = 60) -> list[dict]:
    """Read tail JSONL records from .agents_live/events.jsonl."""
    if not EVENTS_FILE.exists():
        return []
    try:
        size = EVENTS_FILE.stat().st_size
        with EVENTS_FILE.open("rb") as f:
            if size > 65536:
                f.seek(size - 65536)
            chunk = f.read().decode("utf-8", errors="replace")
        out: list[dict] = []
        for ln in chunk.splitlines()[-limit:]:
            ln = ln.strip()
            if not ln:
                continue
            try:
                obj = json.loads(ln)
                if isinstance(obj, dict):
                    out.append(obj)
            except Exception:
                continue
        return out
    except Exception:
        return []


def _short(text: str, limit: int = 108) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _latest_event_matching(events: list[dict], needles: tuple[str, ...]) -> str:
    for ev in reversed(events):
        blob = json.dumps(ev, ensure_ascii=False).lower()
        if any(n in blob for n in needles):
            ts = str(ev.get("ts") or ev.get("time") or "")[-8:]
            msg = ev.get("message") or ev.get("summary") or ev.get("detail") or ""
            files = ev.get("files") or ev.get("paths") or []
            if not msg and files:
                names = [Path(str(x)).name for x in files[:3]]
                more = f" (+{len(files) - 3})" if len(files) > 3 else ""
                msg = f"Updated {', '.join(names)}{more}"
            if not msg:
                msg = str(ev.get("kind") or ev.get("type") or "Activity recorded")
            return f"{ts}  ·  {_short(msg, 94)}" if ts else _short(msg, 102)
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


def query_live_statuses() -> dict[str, tuple[str, str]]:
    """Return {script_name: (status_text, tone)} where tone is 'ok'|'info'|'warn'|'idle'."""
    statuses: dict[str, tuple[str, str]] = {}
    events = _read_recent_events()

    # 1. watch_universal_rules.py
    ur_log = HOME_DIR / "universal_rules_watcher.log"
    line = _tail_line(ur_log)
    if line:
        tone = "warn" if any(k in line.lower() for k in ("error", "fail", "conflict")) else "ok"
        statuses["watch_universal_rules.py"] = (_short(line), tone)
    else:
        statuses["watch_universal_rules.py"] = ("No sync log yet — waiting for rule or chatLog changes", "idle")

    # 2. watch_github_autopush.py
    ap_log = HOME_DIR / "github_autopush_watcher.log"
    line = _tail_line(ap_log)
    if line:
        low = line.lower()
        tone = "warn" if any(k in low for k in ("error", "fail", "conflict", "abort")) else "ok"
        statuses["watch_github_autopush.py"] = (_short(line), tone)
    else:
        statuses["watch_github_autopush.py"] = ("No autopush log yet — waiting for file edits", "idle")

    # 3. watch_rules_gate.py
    hit = _latest_event_matching(events, ("rules-gate", "rules_gate", "gate pass", "gate fail"))
    if hit:
        tone = "warn" if "fail" in hit.lower() else "ok"
        statuses["watch_rules_gate.py"] = (hit, tone)
    else:
        statuses["watch_rules_gate.py"] = ("Idle — checks every new/edited note before publish", "info")

    # 4. watch_diagrams.py
    hit = _latest_event_matching(events, ("diagram-watcher", "diagram", "svg", "overlap"))
    if hit:
        statuses["watch_diagrams.py"] = (hit, "info")
    else:
        fn, ts = _latest_file_in(REPO_ROOT / "engine" / "diagram_style")
        msg = f"{ts}  ·  Latest asset: {fn}" if fn else "Idle — watches icon store & diagram checks"
        statuses["watch_diagrams.py"] = (msg, "info" if fn else "idle")

    # 5. watch_agent_activity.py
    if events:
        ev = events[-1]
        ts = str(ev.get("ts") or ev.get("time") or "")[-8:]
        who = ev.get("agent") or ev.get("who") or "activity"
        msg = ev.get("message") or ev.get("summary") or ""
        if not msg and ev.get("files"):
            names = [Path(str(x)).name for x in ev["files"][:3]]
            msg = f"Changed {', '.join(names)}"
        txt = f"{ts}  ·  [{who}] {_short(msg or 'event logged', 80)}" if ts else _short(f"[{who}] {msg}", 100)
        statuses["watch_agent_activity.py"] = (txt, "ok")
    else:
        statuses["watch_agent_activity.py"] = ("No activity events yet", "idle")

    # 6. watch_architecture.py
    hit = _latest_event_matching(events, ("architecture-watcher", "folder_structure", "script_categories", "courses_and_books", "architecture_overview"))
    if hit:
        tone = "warn" if "please update" in hit.lower() else "info"
        statuses["watch_architecture.py"] = (hit, tone)
    else:
        fn, ts = _latest_file_in(REPO_ROOT / "architecture" / "architecture image")
        msg = f"{ts}  ·  Latest diagram: {fn}" if fn else "Idle — watches scripts & folder layout"
        statuses["watch_architecture.py"] = (msg, "info" if fn else "idle")

    # 7. watch_documentation.py
    fn, ts = _latest_file_in(REPO_ROOT / "documentation" / "reference")
    if fn:
        statuses["watch_documentation.py"] = (f"{ts}  ·  Updated documentation/reference/{fn}", "ok")
    else:
        statuses["watch_documentation.py"] = ("Idle — watches files for documentation/reference/", "idle")

    # 8. watch_sheet_standards.py
    ledger_p = STATE_DIR / "note_standards_ledger.json"
    if ledger_p.exists():
        ts = _fmt_mtime(ledger_p)
        try:
            led = json.loads(ledger_p.read_text(encoding="utf-8-sig"))
            dh = str(led.get("active_doc_hash") or led.get("doc_hash") or "")[:12]
            sh = str(led.get("active_slide_hash") or led.get("slide_hash") or "")[:12]
            if dh or sh:
                msg = f"{ts}  ·  Doc {dh or '—'}  |  Slide {sh or '—'}"
            else:
                msg = f"{ts}  ·  Ledger updated ({len(led)} key(s))"
            statuses["watch_sheet_standards.py"] = (msg, "ok")
        except Exception:
            statuses["watch_sheet_standards.py"] = (f"{ts}  ·  Ledger refreshed", "ok")
    else:
        statuses["watch_sheet_standards.py"] = ("No ledger snapshot yet", "idle")

    return statuses


def query_pdf_library_summary() -> str:
    snap = STATE_DIR / "pdf_library_snapshot.json"
    if not snap.exists():
        return "PDF Watcher: not seeded"
    try:
        d = json.loads(snap.read_text(encoding="utf-8-sig"))
        cnt = d.get("count", len(d.get("books", {})))
        ts = str(d.get("updated_at") or _fmt_mtime(snap))
        return f"PDF Library Watcher: {cnt} PDFs tracked (last scan {ts})"
    except Exception:
        return "PDF Library Watcher: active"


def query_running_watchers() -> dict[str, list[int]]:
    """Return {script_name: [pid, ...]} for all running watcher python/pythonw processes."""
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
        for script, _, _ in WATCHERS:
            if script in cmd:
                found.setdefault(script, []).append(pid)
                break
    return found


def start_watcher(script: str, args: str) -> None:
    """Launch a single watcher silently via pythonw."""
    script_path = SCRIPTS_DIR / script
    if not script_path.exists():
        return
    cmd = ["pythonw", str(script_path)]
    if args:
        cmd.extend(args.split())
    try:
        subprocess.Popen(cmd, cwd=str(REPO_ROOT), creationflags=NO_WINDOW)
    except FileNotFoundError:
        cmd[0] = sys.executable
        subprocess.Popen(cmd, cwd=str(REPO_ROOT), creationflags=NO_WINDOW)


def stop_pids(pids: list[int]) -> None:
    """Terminate the given process IDs cleanly on Windows."""
    for pid in pids:
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/F"],
            capture_output=True,
            creationflags=NO_WINDOW,
        )


TONE_COLORS = {
    "ok": ("#ECFDF5", "#059669", "#065F46"),
    "info": ("#EFF6FF", "#2563EB", "#1E3A8A"),
    "warn": ("#FFFBEB", "#D97706", "#92400E"),
    "idle": ("#F1F5F9", "#94A3B8", "#475569"),
}


class WatcherControlApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AI-Age-Notebook · Watcher Control Panel")
        self.root.geometry("1040x820")
        self.root.minsize(880, 740)
        self.root.configure(bg="#F8FAFC")

        self.running: dict[str, list[int]] = {}
        self._busy = False

        # Header
        hdr = tk.Frame(root, bg="#0F172A", padx=22, pady=15)
        hdr.pack(fill="x")
        title_col = tk.Frame(hdr, bg="#0F172A")
        title_col.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_col,
            text="Watcher Control Panel  ·  Live Status Monitor",
            font=("Segoe UI", 16, "bold"),
            fg="#FFFFFF",
            bg="#0F172A",
        ).pack(anchor="w")
        tk.Label(
            title_col,
            text="Control all 8 background watchers and see each watcher's live file/sync status bar",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#0F172A",
        ).pack(anchor="w", pady=(2, 0))

        self.badge_var = tk.StringVar(value="Checking...")
        self.badge_lbl = tk.Label(
            hdr,
            textvariable=self.badge_var,
            font=("Segoe UI", 10, "bold"),
            fg="#0F172A",
            bg="#E2E8F0",
            padx=14,
            pady=6,
        )
        self.badge_lbl.pack(side="right", pady=4)

        # Global action toolbar
        bar = tk.Frame(root, bg="#FFFFFF", padx=18, pady=10, highlightbackground="#E2E8F0", highlightthickness=1)
        bar.pack(fill="x")

        self._make_btn(bar, "▶ Start All", "#059669", "#FFFFFF", self.start_all).pack(side="left", padx=(0, 8))
        self._make_btn(bar, "■ Stop All", "#DC2626", "#FFFFFF", self.stop_all).pack(side="left", padx=(0, 8))
        self._make_btn(bar, "↻ Refresh Now", "#334155", "#FFFFFF", self.refresh_async).pack(side="left")

        self.status_var = tk.StringVar(value="Auto-refreshes every 2.5s")
        tk.Label(bar, textvariable=self.status_var, font=("Segoe UI", 9), fg="#64748B", bg="#FFFFFF").pack(side="right")

        # Watcher cards list with dedicated status bar per watcher
        list_wrap = tk.Frame(root, bg="#F8FAFC", padx=16, pady=10)
        list_wrap.pack(fill="both", expand=True)

        self.row_widgets: dict[str, dict[str, tk.Widget]] = {}
        for idx, (script, args, desc) in enumerate(WATCHERS):
            card_bg = "#FFFFFF"
            rf = tk.Frame(list_wrap, bg=card_bg, padx=12, pady=8, highlightbackground="#CBD5E1", highlightthickness=1)
            rf.pack(fill="x", pady=4)

            # Top row: indicator + name/desc + PID + button
            top = tk.Frame(rf, bg=card_bg)
            top.pack(fill="x")

            dot = tk.Label(top, text="○", font=("Segoe UI", 13, "bold"), fg="#94A3B8", bg=card_bg, width=2)
            dot.pack(side="left")

            info = tk.Frame(top, bg=card_bg)
            info.pack(side="left", fill="x", expand=True, padx=(4, 10))
            name_row = tk.Frame(info, bg=card_bg)
            name_row.pack(anchor="w", fill="x")
            tk.Label(name_row, text=script, font=("Consolas", 10, "bold"), fg="#0F172A", bg=card_bg).pack(side="left")
            tk.Label(name_row, text=f"   —   {desc}", font=("Segoe UI", 9), fg="#475569", bg=card_bg).pack(side="left")

            pid_lbl = tk.Label(top, text="—", font=("Consolas", 9), fg="#64748B", bg=card_bg, width=11, anchor="e")
            pid_lbl.pack(side="left", padx=(0, 10))

            btn = tk.Button(
                top,
                text="Start",
                font=("Segoe UI", 8, "bold"),
                width=8,
                bd=0,
                padx=10,
                pady=5,
                cursor="hand2",
                bg="#10B981",
                fg="#FFFFFF",
                activebackground="#059669",
                activeforeground="#FFFFFF",
                command=lambda s=script, a=args: self.toggle_one(s, a),
            )
            btn.pack(side="right")

            # Dedicated per-watcher status bar row
            sb_outer = tk.Frame(rf, bg="#F1F5F9", pady=0)
            sb_outer.pack(fill="x", pady=(6, 0), padx=(28, 0))

            accent = tk.Frame(sb_outer, bg="#94A3B8", width=4)
            accent.pack(side="left", fill="y")

            sb_lbl = tk.Label(
                sb_outer,
                text="Checking latest status…",
                font=("Consolas", 8),
                fg="#475569",
                bg="#F1F5F9",
                anchor="w",
                padx=8,
                pady=4,
            )
            sb_lbl.pack(side="left", fill="x", expand=True)

            self.row_widgets[script] = {
                "dot": dot,
                "pid": pid_lbl,
                "btn": btn,
                "sb_outer": sb_outer,
                "accent": accent,
                "sb_lbl": sb_lbl,
            }

        # Footer strip with repo path + PDF Library Watcher status
        ftr = tk.Frame(root, bg="#0F172A", padx=18, pady=7)
        ftr.pack(fill="x")
        tk.Label(
            ftr,
            text=f"Repo: {REPO_ROOT}",
            font=("Segoe UI", 8),
            fg="#CBD5E1",
            bg="#0F172A",
        ).pack(side="left")

        self.pdf_var = tk.StringVar(value="PDF Library Watcher: checking…")
        tk.Label(
            ftr,
            textvariable=self.pdf_var,
            font=("Consolas", 8, "bold"),
            fg="#7DD3FC",
            bg="#0F172A",
        ).pack(side="right")

        self.refresh_async()
        self.root.after(2500, self._poll_loop)

    def _make_btn(self, parent: tk.Widget, text: str, bg: str, fg: str, cmd) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 9, "bold"),
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            bd=0,
            padx=15,
            pady=6,
            cursor="hand2",
            command=cmd,
        )

    def _apply_ui(
        self,
        running: dict[str, list[int]],
        statuses: dict[str, tuple[str, str]],
        pdf_summary: str,
    ) -> None:
        self.running = running
        count = sum(1 for s, _, _ in WATCHERS if running.get(s))
        total = len(WATCHERS)
        self.badge_var.set(f"{count} / {total} Running")
        if count == 0:
            self.badge_lbl.configure(bg="#FEE2E2", fg="#991B1B")
        elif count == total:
            self.badge_lbl.configure(bg="#DCFCE7", fg="#166534")
        else:
            self.badge_lbl.configure(bg="#FEF3C7", fg="#92400E")

        for script, _, _ in WATCHERS:
            w = self.row_widgets[script]
            pids = running.get(script, [])
            text, tone = statuses.get(script, ("Waiting for activity…", "idle"))
            if pids:
                w["dot"].configure(text="●", fg="#10B981")
                w["pid"].configure(text=f"PID {pids[0]}", fg="#059669")
                w["btn"].configure(text="Stop", bg="#EF4444", activebackground="#DC2626")
            else:
                w["dot"].configure(text="○", fg="#94A3B8")
                w["pid"].configure(text="Stopped", fg="#64748B")
                w["btn"].configure(text="Start", bg="#10B981", activebackground="#059669")
                if tone == "ok":
                    tone = "idle"
                    text = f"[STOPPED]  Last: {text}"

            bg, bar_col, fg = TONE_COLORS.get(tone, TONE_COLORS["idle"])
            w["sb_outer"].configure(bg=bg)
            w["accent"].configure(bg=bar_col)
            w["sb_lbl"].configure(text=text, bg=bg, fg=fg)

        self.pdf_var.set(pdf_summary)
        self.status_var.set(f"Updated {datetime.datetime.now().strftime('%H:%M:%S')}  ·  Auto-refresh 2.5s")

    def refresh_async(self) -> None:
        if self._busy:
            return
        self._busy = True

        def work() -> None:
            res = query_running_watchers()
            st = query_live_statuses()
            pdf = query_pdf_library_summary()
            self.root.after(0, lambda: self._finish_refresh(res, st, pdf))

        threading.Thread(target=work, daemon=True).start()

    def _finish_refresh(
        self,
        res: dict[str, list[int]],
        st: dict[str, tuple[str, str]],
        pdf: str,
    ) -> None:
        self._apply_ui(res, st, pdf)
        self._busy = False

    def _poll_loop(self) -> None:
        self.refresh_async()
        self.root.after(2500, self._poll_loop)

    def start_all(self) -> None:
        self.status_var.set("Starting all watchers...")

        def work() -> None:
            current = query_running_watchers()
            for script, args, _ in WATCHERS:
                if not current.get(script):
                    start_watcher(script, args)
            self.root.after(900, lambda: (self.status_var.set("Started all watchers"), self.refresh_async()))

        threading.Thread(target=work, daemon=True).start()

    def stop_all(self) -> None:
        self.status_var.set("Stopping all watchers...")

        def work() -> None:
            current = query_running_watchers()
            all_pids = [p for pids in current.values() for p in pids]
            stop_pids(all_pids)
            self.root.after(600, lambda: (self.status_var.set(f"Stopped {len(all_pids)} process(es)"), self.refresh_async()))

        threading.Thread(target=work, daemon=True).start()

    def toggle_one(self, script: str, args: str) -> None:
        pids = self.running.get(script, [])
        if pids:
            self.status_var.set(f"Stopping {script}...")

            def work() -> None:
                stop_pids(pids)
                self.root.after(500, lambda: (self.status_var.set(f"Stopped {script}"), self.refresh_async()))

            threading.Thread(target=work, daemon=True).start()
        else:
            self.status_var.set(f"Starting {script}...")

            def work() -> None:
                start_watcher(script, args)
                self.root.after(700, lambda: (self.status_var.set(f"Started {script}"), self.refresh_async()))

            threading.Thread(target=work, daemon=True).start()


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
