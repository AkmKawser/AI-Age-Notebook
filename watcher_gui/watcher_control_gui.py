"""Lightweight Windows GUI Control Panel to view, start, and stop all 8 repository background watchers (zero external dependencies; uses built-in tkinter)."""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path

GUI_DIR = Path(__file__).resolve().parent
REPO_ROOT = GUI_DIR.parent
SCRIPTS_DIR = REPO_ROOT / "engine" / "scripts"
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


class WatcherControlApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("AI-Age-Notebook · Watcher Control Panel")
        self.root.geometry("720x700")
        self.root.minsize(640, 660)
        self.root.configure(bg="#F8FAFC")

        self.running: dict[str, list[int]] = {}
        self._busy = False

        # Header
        hdr = tk.Frame(root, bg="#0F172A", padx=18, pady=14)
        hdr.pack(fill="x")
        title_col = tk.Frame(hdr, bg="#0F172A")
        title_col.pack(side="left", fill="x", expand=True)
        tk.Label(
            title_col,
            text="Watcher Control Panel",
            font=("Segoe UI", 15, "bold"),
            fg="#FFFFFF",
            bg="#0F172A",
        ).pack(anchor="w")
        tk.Label(
            title_col,
            text="Turn all 8 background watchers ON or OFF with one click",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#0F172A",
        ).pack(anchor="w")

        self.badge_var = tk.StringVar(value="Checking...")
        self.badge_lbl = tk.Label(
            hdr,
            textvariable=self.badge_var,
            font=("Segoe UI", 10, "bold"),
            fg="#0F172A",
            bg="#E2E8F0",
            padx=12,
            pady=5,
        )
        self.badge_lbl.pack(side="right", pady=4)

        # Global action toolbar
        bar = tk.Frame(root, bg="#FFFFFF", padx=16, pady=10, highlightbackground="#E2E8F0", highlightthickness=1)
        bar.pack(fill="x")

        self._make_btn(bar, "▶ Start All", "#059669", "#FFFFFF", self.start_all).pack(side="left", padx=(0, 8))
        self._make_btn(bar, "■ Stop All", "#DC2626", "#FFFFFF", self.stop_all).pack(side="left", padx=(0, 8))
        self._make_btn(bar, "↻ Refresh", "#334155", "#FFFFFF", self.refresh_async).pack(side="left")

        self.status_var = tk.StringVar(value="Auto-refreshes every 2.5s")
        tk.Label(bar, textvariable=self.status_var, font=("Segoe UI", 9), fg="#64748B", bg="#FFFFFF").pack(side="right")

        # Watcher rows list
        list_wrap = tk.Frame(root, bg="#F8FAFC", padx=14, pady=10)
        list_wrap.pack(fill="both", expand=True)

        self.row_widgets: dict[str, dict[str, tk.Widget]] = {}
        for idx, (script, args, desc) in enumerate(WATCHERS):
            row_bg = "#FFFFFF" if idx % 2 == 0 else "#F1F5F9"
            rf = tk.Frame(list_wrap, bg=row_bg, padx=10, pady=6, highlightbackground="#E2E8F0", highlightthickness=1)
            rf.pack(fill="x", pady=2)

            dot = tk.Label(rf, text="○", font=("Segoe UI", 12, "bold"), fg="#94A3B8", bg=row_bg, width=2)
            dot.pack(side="left")

            info = tk.Frame(rf, bg=row_bg)
            info.pack(side="left", fill="x", expand=True, padx=(4, 8))
            tk.Label(info, text=script, font=("Consolas", 9, "bold"), fg="#0F172A", bg=row_bg, anchor="w").pack(anchor="w")
            tk.Label(info, text=desc, font=("Segoe UI", 8), fg="#475569", bg=row_bg, anchor="w").pack(anchor="w")

            pid_lbl = tk.Label(rf, text="—", font=("Consolas", 8), fg="#64748B", bg=row_bg, width=10, anchor="e")
            pid_lbl.pack(side="left", padx=(0, 10))

            btn = tk.Button(
                rf,
                text="Start",
                font=("Segoe UI", 8, "bold"),
                width=7,
                bd=0,
                padx=8,
                pady=4,
                cursor="hand2",
                bg="#10B981",
                fg="#FFFFFF",
                activebackground="#059669",
                activeforeground="#FFFFFF",
                command=lambda s=script, a=args: self.toggle_one(s, a),
            )
            btn.pack(side="right")

            self.row_widgets[script] = {"dot": dot, "pid": pid_lbl, "btn": btn}

        # Footer
        ftr = tk.Frame(root, bg="#F8FAFC", padx=16, pady=6)
        ftr.pack(fill="x")
        tk.Label(
            ftr,
            text=f"Repo: {REPO_ROOT}",
            font=("Segoe UI", 8),
            fg="#64748B",
            bg="#F8FAFC",
        ).pack(side="left")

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
            padx=14,
            pady=6,
            cursor="hand2",
            command=cmd,
        )

    def _apply_ui(self, running: dict[str, list[int]]) -> None:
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
            if pids:
                w["dot"].configure(text="●", fg="#10B981")
                w["pid"].configure(text=f"PID {pids[0]}")
                w["btn"].configure(text="Stop", bg="#EF4444", activebackground="#DC2626")
            else:
                w["dot"].configure(text="○", fg="#94A3B8")
                w["pid"].configure(text="Stopped")
                w["btn"].configure(text="Start", bg="#10B981", activebackground="#059669")

    def refresh_async(self) -> None:
        if self._busy:
            return
        self._busy = True

        def work() -> None:
            res = query_running_watchers()
            self.root.after(0, lambda: self._finish_refresh(res))

        threading.Thread(target=work, daemon=True).start()

    def _finish_refresh(self, res: dict[str, list[int]]) -> None:
        self._apply_ui(res)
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
