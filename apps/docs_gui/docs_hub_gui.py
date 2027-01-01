"""Multi-Agent Notebook Content Writing Manual — Live-reading Python Tkinter Desktop App.

Reads repository documentation, rules, live JSON state snapshots, multi-agent specs,
and architecture PNG diagrams directly from disk on launch and on Reload. Matches
the slate/indigo/white visual design of watcher_gui/watcher_control_gui.py.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Callable

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

GUI_DIR = Path(__file__).resolve().parent
REPO_ROOT = GUI_DIR.parent.parent
RULES_DIR = REPO_ROOT / "rules"
ARCH_DIR = REPO_ROOT / "architecture"
ARCH_IMG_DIR = ARCH_DIR / "architecture image"
DOCS_DIR = REPO_ROOT / "documentation"
STATE_DIR = REPO_ROOT / "engine" / "state"
MULTI_AGENT_DIR = REPO_ROOT / "multi_agent"
ICON_PATH = GUI_DIR / "docs_app.ico"

# Palette — mirrors watcher_gui/watcher_control_gui.py
NAVY = "#0F172A"
NAVY_SOFT = "#1E293B"
BG_APP = "#E2E8F0"
BG_PANEL = "#FFFFFF"
BG_SUBTLE = "#F8FAFC"
BORDER = "#CBD5E1"
BORDER_LIGHT = "#E2E8F0"
TEXT_MAIN = "#0F172A"
TEXT_BODY = "#1E293B"
TEXT_MUTED = "#64748B"
INDIGO = "#1D4ED8"
INDIGO_DEEP = "#302E82"
INDIGO_CHIP_BG = "#EEF2FF"
INDIGO_CHIP_FG = "#1E3A8A"
PURPLE = "#6D28D9"
GREEN_BG = "#ECFDF5"
GREEN_FG = "#065F46"
GREEN_BORDER = "#059669"
AMBER_BG = "#FFFBEB"
AMBER_FG = "#92400E"
AMBER_BORDER = "#D97706"
BLUE_BG = "#EFF6FF"
BLUE_FG = "#1E3A8A"
BLUE_BORDER = "#2563EB"
RED_BG = "#FEF2F2"
RED_FG = "#991B1B"

# Course / SOURCE_ONLY rules referenced live
SOURCE_MODE_RULES = [149, 128, 129, 141, 142, 143, 144, 37, 83, 167]


# ── Utility Helpers ──────────────────────────────────────────────────────────

def now_12h() -> str:
    """Return current local timestamp in 12-hour AM/PM format."""
    return datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")


def fmt_mtime_12h(path: Path) -> str:
    """Return file modified time in 12-hour AM/PM format."""
    try:
        dt = datetime.datetime.fromtimestamp(path.stat().st_mtime)
        return dt.strftime("%Y-%m-%d %I:%M %p")
    except Exception:
        return "Unknown"


def fmt_size(num_bytes: int) -> str:
    """Format byte count as human-readable size."""
    val = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if val < 1024.0:
            return f"{val:.1f} {unit}" if unit != "B" else f"{int(val)} B"
        val /= 1024.0
    return f"{val:.1f} TB"


def read_text_safe(path: Path) -> str:
    """Read UTF-8 text from disk safely."""
    if not path.exists():
        return f"# Missing File\n\nCould not find:\n`{path}`\n"
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        return f"# Read Error\n\nFailed to read `{path}`:\n```\n{exc}\n```\n"


def read_json_safe(path: Path) -> dict:
    """Read JSON object safely; return empty dict on failure."""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def open_with_os(path: Path) -> None:
    """Open a file or folder in the OS default application."""
    if not path.exists():
        messagebox.showwarning("Not Found", f"Path does not exist:\n{path}")
        return
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception as exc:
        messagebox.showerror("Open Failed", f"Could not open:\n{path}\n\n{exc}")


def parse_universal_rules(md_text: str) -> list[dict]:
    """Parse `### Rule N: Title` blocks and their enclosing `## ` category from universal_rules.md."""
    rules: list[dict] = []
    current_cat = "General"
    lines = md_text.splitlines()
    rule_re = re.compile(r"^###\s+Rule\s+(\d+(?:\.\d+)?)\s*[:—–-]\s*(.+?)\s*$")
    cat_re = re.compile(r"^##\s+(.+?)\s*$")

    current_rule: dict | None = None
    buf: list[str] = []

    def flush() -> None:
        nonlocal current_rule, buf
        if current_rule is not None:
            current_rule["body"] = "\n".join(buf).strip()
            rules.append(current_rule)
        current_rule = None
        buf = []

    for line in lines:
        m_rule = rule_re.match(line)
        if m_rule:
            flush()
            current_rule = {
                "num": m_rule.group(1),
                "title": m_rule.group(2).strip(),
                "category": current_cat,
                "heading": line.strip(),
                "body": "",
            }
            buf = [line]
            continue

        m_cat = cat_re.match(line)
        if m_cat:
            flush()
            current_cat = m_cat.group(1).strip()
            continue

        if current_rule is not None:
            buf.append(line)

    flush()
    return rules


def parse_prefixed_rule(md_text: str, prefix: str) -> str:
    """Extract a `## <prefix>...` section from a markdown file."""
    lines = md_text.splitlines()
    capturing = False
    out: list[str] = []
    pat = re.compile(rf"^##+\s+{re.escape(prefix)}(?:\s|$)", re.IGNORECASE)
    for line in lines:
        if not capturing:
            if pat.match(line):
                capturing = True
                out.append(line)
        else:
            if line.startswith("## ") and not pat.match(line):
                break
            out.append(line)
    return "\n".join(out).strip()


# ── Styled Markdown Viewer ───────────────────────────────────────────────────

class MarkdownViewer(tk.Frame):
    """Rich read-only Markdown viewer built on tk.Text with styled headings, chips, code blocks, tables, search, and right-click copy."""

    def __init__(self, parent: tk.Widget, root_app: DocsHubApp | None = None) -> None:
        super().__init__(parent, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        self.root_app = root_app
        self._current_text = ""
        self._link_targets: dict[str, str] = {}
        self._link_counter = 0
        self._search_matches: list[tuple[str, str]] = []
        self._search_idx = -1

        self.text = tk.Text(
            self,
            wrap="word",
            bg=BG_PANEL,
            fg=TEXT_BODY,
            font=("Segoe UI", 10),
            relief="flat",
            borderwidth=0,
            padx=20,
            pady=14,
            spacing1=2,
            spacing3=3,
            cursor="xterm",
            selectbackground="#BFDBFE",
            selectforeground=NAVY,
        )
        self.vbar = ttk.Scrollbar(self, orient="vertical", command=self.text.yview)
        self.hbar = ttk.Scrollbar(self, orient="horizontal", command=self.text.xview)
        self.text.configure(yscrollcommand=self.vbar.set, xscrollcommand=self.hbar.set)

        self.vbar.pack(side="right", fill="y")
        self.text.pack(side="top", fill="both", expand=True)

        self._configure_tags()
        self._bind_context_menu()
        self.text.configure(state="disabled")

    def _configure_tags(self) -> None:
        t = self.text
        t.tag_configure("h1", font=("Segoe UI", 17, "bold"), foreground=NAVY, spacing1=10, spacing3=6)
        t.tag_configure("h2", font=("Segoe UI", 13, "bold"), foreground=INDIGO, spacing1=14, spacing3=4)
        t.tag_configure("h3", font=("Segoe UI", 11, "bold"), foreground=INDIGO_DEEP, spacing1=10, spacing3=3)
        t.tag_configure("h4", font=("Segoe UI", 10, "bold"), foreground="#334155", spacing1=8, spacing3=2)
        t.tag_configure("body", font=("Segoe UI", 10), foreground=TEXT_BODY, spacing1=1, spacing3=3)
        t.tag_configure("bold", font=("Segoe UI", 10, "bold"), foreground=NAVY)
        t.tag_configure("italic", font=("Segoe UI", 10, "italic"), foreground=TEXT_BODY)
        t.tag_configure("bold_italic", font=("Segoe UI", 10, "bold italic"), foreground=NAVY)
        t.tag_configure(
            "code_inline",
            font=("Consolas", 9),
            background=INDIGO_CHIP_BG,
            foreground=INDIGO_CHIP_FG,
        )
        t.tag_configure(
            "code_block",
            font=("Consolas", 9),
            background=BG_SUBTLE,
            foreground="#0F172A",
            lmargin1=14,
            lmargin2=14,
            rmargin=14,
            spacing1=1,
            spacing3=1,
        )
        t.tag_configure(
            "code_lang",
            font=("Segoe UI", 8, "bold"),
            background="#E2E8F0",
            foreground="#475569",
            lmargin1=14,
            lmargin2=14,
            spacing1=6,
            spacing3=1,
        )
        t.tag_configure(
            "quote",
            font=("Segoe UI", 10, "italic"),
            foreground="#334155",
            background="#F1F5F9",
            lmargin1=18,
            lmargin2=18,
            rmargin=16,
            spacing1=2,
            spacing3=2,
        )
        t.tag_configure("bullet", font=("Segoe UI", 10), foreground=TEXT_BODY, lmargin1=14, lmargin2=28, spacing1=1, spacing3=2)
        t.tag_configure("bullet_sub", font=("Segoe UI", 10), foreground=TEXT_BODY, lmargin1=30, lmargin2=44, spacing1=1, spacing3=2)
        t.tag_configure("hr", font=("Segoe UI", 6), foreground="#CBD5E1", spacing1=6, spacing3=6)
        t.tag_configure("table_hdr", font=("Consolas", 9, "bold"), background="#EEF2FF", foreground=NAVY, lmargin1=8, lmargin2=8, spacing1=2, spacing3=2)
        t.tag_configure("table_row", font=("Consolas", 9), background="#FFFFFF", foreground=TEXT_BODY, lmargin1=8, lmargin2=8, spacing1=1, spacing3=1)
        t.tag_configure("table_row_alt", font=("Consolas", 9), background="#F8FAFC", foreground=TEXT_BODY, lmargin1=8, lmargin2=8, spacing1=1, spacing3=1)
        t.tag_configure("table_sep", font=("Consolas", 8), foreground="#94A3B8", lmargin1=8, lmargin2=8)
        t.tag_configure("search_hit", background="#FEF08A", foreground=NAVY)
        t.tag_configure("search_active", background="#FDBA74", foreground=NAVY)
        t.tag_configure("meta_note", font=("Segoe UI", 9, "italic"), foreground=TEXT_MUTED)

    def _bind_context_menu(self) -> None:
        menu = tk.Menu(self.text, tearoff=0, bg=BG_PANEL, fg=TEXT_MAIN, activebackground="#DBEAFE", activeforeground=NAVY)
        menu.add_command(label="Copy Selected", command=self.copy_selected)
        menu.add_command(label="Copy All", command=self.copy_all)
        menu.add_separator()
        menu.add_command(label="Select All", command=self.select_all)

        def show_menu(event: tk.Event) -> None:
            menu.tk_popup(event.x_root, event.y_root)

        self.text.bind("<Button-3>", show_menu)
        self.text.bind("<Control-c>", lambda _e: (self.copy_selected(), "break")[1])
        self.text.bind("<Control-C>", lambda _e: (self.copy_selected(), "break")[1])

    def copy_selected(self) -> None:
        try:
            sel = self.text.get("sel.first", "sel.last")
        except tk.TclError:
            return
        self.clipboard_clear()
        self.clipboard_append(sel)

    def copy_all(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self._current_text)

    def select_all(self) -> None:
        self.text.tag_add("sel", "1.0", "end-1c")

    def _insert_inline(self, line: str, base_tags: tuple[str, ...] = ("body",)) -> None:
        """Render bold, italic, inline code, and markdown links on a single line."""
        token_re = re.compile(
            r"(`[^`]+`)"
            r"|(\*\*\*[^*]+\*\*\*)"
            r"|(\*\*[^*]+\*\*)"
            r"|(\*[^*\n]+\*)"
            r"|(\[[^\]]+\]\([^)]+\))"
        )
        pos = 0
        for m in token_re.finditer(line):
            if m.start() > pos:
                self.text.insert("end", line[pos:m.start()], base_tags)
            tok = m.group(0)
            if tok.startswith("`") and tok.endswith("`"):
                self.text.insert("end", f" {tok[1:-1]} ", base_tags + ("code_inline",))
            elif tok.startswith("***") and tok.endswith("***"):
                self.text.insert("end", tok[3:-3], base_tags + ("bold_italic",))
            elif tok.startswith("**") and tok.endswith("**"):
                self.text.insert("end", tok[2:-2], base_tags + ("bold",))
            elif tok.startswith("*") and tok.endswith("*"):
                self.text.insert("end", tok[1:-1], base_tags + ("italic",))
            elif tok.startswith("["):
                lm = re.match(r"^\[([^\]]+)\]\(([^)]+)\)$", tok)
                if lm:
                    label, target = lm.group(1), lm.group(2)
                    self._link_counter += 1
                    tag = f"link_{self._link_counter}"
                    self._link_targets[tag] = target
                    self.text.tag_configure(tag, foreground=INDIGO, underline=True)
                    self.text.tag_bind(tag, "<Button-1>", lambda _e, tgt=target: self._open_link(tgt))
                    self.text.tag_bind(tag, "<Enter>", lambda _e: self.text.configure(cursor="hand2"))
                    self.text.tag_bind(tag, "<Leave>", lambda _e: self.text.configure(cursor="xterm"))
                    self.text.insert("end", label, base_tags + (tag,))
                else:
                    self.text.insert("end", tok, base_tags)
            pos = m.end()
        if pos < len(line):
            self.text.insert("end", line[pos:], base_tags)

    def _open_link(self, target: str) -> None:
        if target.startswith(("http://", "https://")):
            webbrowser.open(target)
            return
        clean = target.split("#", 1)[0]
        candidate = (REPO_ROOT / clean).resolve()
        if not candidate.exists():
            candidate = (RULES_DIR / clean).resolve()
        if candidate.exists():
            open_with_os(candidate)

    def set_markdown(self, md_text: str) -> None:
        self._current_text = md_text
        self._link_targets.clear()
        self._link_counter = 0
        self._search_matches.clear()
        self._search_idx = -1

        self.text.configure(state="normal")
        self.text.delete("1.0", "end")

        lines = md_text.splitlines()
        i = 0
        n = len(lines)
        in_code = False

        while i < n:
            line = lines[i]
            stripped = line.strip()

            # Fenced code block
            if stripped.startswith("```"):
                if not in_code:
                    lang = stripped[3:].strip()
                    label = f"  {lang.upper()}  " if lang else "  CODE  "
                    self.text.insert("end", label + "\n", ("code_lang",))
                    in_code = True
                else:
                    self.text.insert("end", "\n", ("body",))
                    in_code = False
                i += 1
                continue

            if in_code:
                self.text.insert("end", "  " + line + "\n", ("code_block",))
                i += 1
                continue

            # Blank line
            if not stripped:
                self.text.insert("end", "\n", ("body",))
                i += 1
                continue

            # Horizontal rule
            if re.match(r"^([-*_])\1{2,}$", stripped):
                self.text.insert("end", "─" * 92 + "\n", ("hr",))
                i += 1
                continue

            # Markdown table block
            if stripped.startswith("|") and stripped.endswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
                table_lines: list[str] = []
                while i < n and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                    table_lines.append(lines[i].strip())
                    i += 1
                self._render_table(table_lines)
                continue

            # Headings
            if line.startswith("# "):
                self.text.insert("end", line[2:].strip() + "\n", ("h1",))
                self.text.insert("end", "━" * 78 + "\n", ("hr",))
                i += 1
                continue
            if line.startswith("## "):
                self.text.insert("end", line[3:].strip() + "\n", ("h2",))
                i += 1
                continue
            if line.startswith("### "):
                self.text.insert("end", line[4:].strip() + "\n", ("h3",))
                i += 1
                continue
            if line.startswith("#### "):
                self.text.insert("end", line[5:].strip() + "\n", ("h4",))
                i += 1
                continue

            # Blockquote
            if stripped.startswith("> "):
                self._insert_inline("│ " + stripped[2:], ("quote",))
                self.text.insert("end", "\n", ("quote",))
                i += 1
                continue

            # Bullet / numbered list
            m_ul = re.match(r"^(\s*)([-*•])\s+(.*)$", line)
            if m_ul:
                indent = len(m_ul.group(1))
                tag = "bullet_sub" if indent >= 2 else "bullet"
                marker = "◦ " if indent >= 2 else "• "
                self.text.insert("end", marker, (tag,))
                self._insert_inline(m_ul.group(3), (tag,))
                self.text.insert("end", "\n", (tag,))
                i += 1
                continue

            m_ol = re.match(r"^(\s*)(\d+\.)\s+(.*)$", line)
            if m_ol:
                indent = len(m_ol.group(1))
                tag = "bullet_sub" if indent >= 2 else "bullet"
                self.text.insert("end", f"{m_ol.group(2)} ", (tag, "bold"))
                self._insert_inline(m_ol.group(3), (tag,))
                self.text.insert("end", "\n", (tag,))
                i += 1
                continue

            # Normal paragraph
            self._insert_inline(line, ("body",))
            self.text.insert("end", "\n", ("body",))
            i += 1

        self.text.configure(state="disabled")
        self.text.yview_moveto(0.0)

    def _render_table(self, table_lines: list[str]) -> None:
        if len(table_lines) < 2:
            return

        def split_row(r: str) -> list[str]:
            cells = [c.strip() for c in r.strip("|").split("|")]
            return [re.sub(r"\*\*|`|\*", "", c) for c in cells]

        rows = [split_row(table_lines[0])]
        for raw in table_lines[2:]:
            rows.append(split_row(raw))

        num_cols = max(len(r) for r in rows)
        widths = [0] * num_cols
        for r in rows:
            for idx, cell in enumerate(r):
                widths[idx] = min(max(widths[idx], len(cell)), 48)

        def fmt_row(r: list[str]) -> str:
            padded = []
            for idx in range(num_cols):
                val = r[idx] if idx < len(r) else ""
                if len(val) > 48:
                    val = val[:45] + "…"
                padded.append(val.ljust(widths[idx]))
            return "  " + "  │  ".join(padded) + "  "

        self.text.insert("end", fmt_row(rows[0]) + "\n", ("table_hdr",))
        sep = "  " + "──┼──".join("─" * w for w in widths) + "  "
        self.text.insert("end", sep + "\n", ("table_sep",))
        for r_idx, r in enumerate(rows[1:]):
            tag = "table_row" if r_idx % 2 == 0 else "table_row_alt"
            self.text.insert("end", fmt_row(r) + "\n", (tag,))
        self.text.insert("end", "\n", ("body",))

    def highlight_search(self, query: str) -> int:
        self.text.tag_remove("search_hit", "1.0", "end")
        self.text.tag_remove("search_active", "1.0", "end")
        self._search_matches.clear()
        self._search_idx = -1

        q = query.strip()
        if not q:
            return 0

        start = "1.0"
        while True:
            pos = self.text.search(q, start, stopindex="end", nocase=True)
            if not pos:
                break
            end = f"{pos}+{len(q)}c"
            self.text.tag_add("search_hit", pos, end)
            self._search_matches.append((pos, end))
            start = end

        if self._search_matches:
            self.next_match()
        return len(self._search_matches)

    def next_match(self) -> None:
        if not self._search_matches:
            return
        self.text.tag_remove("search_active", "1.0", "end")
        self._search_idx = (self._search_idx + 1) % len(self._search_matches)
        pos, end = self._search_matches[self._search_idx]
        self.text.tag_add("search_active", pos, end)
        self.text.see(pos)


# ── Main Application ─────────────────────────────────────────────────────────

class DocsHubApp:
    """Main Tkinter window for Multi-Agent Notebook Content Writing Manual."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Multi-Agent Notebook Content Writing Manual")
        self.root.geometry("1360x840")
        self.root.minsize(1050, 660)
        self.root.configure(bg=BG_APP)

        try:
            if ICON_PATH.exists():
                self.root.iconbitmap(str(ICON_PATH))
        except Exception:
            pass

        # Live data stores
        self.universal_rules_raw = ""
        self.universal_rules: list[dict] = []
        self.rules_by_num: dict[str, dict] = {}
        self.pdf_snap: dict = {}
        self.coverage_snap: dict = {}
        self.html_snap: dict = {}
        self.current_file_path: Path | None = None
        self.current_diagram_path: Path | None = None
        self._current_photo: ImageTk.PhotoImage | None = None
        self._tab_viewers: dict[str, MarkdownViewer] = {}
        self._tab_active_file: dict[str, Path | None] = {}

        # StringVars for live pills & status
        self.rules_pill_var = tk.StringVar(value="… Rules")
        self.domains_pill_var = tk.StringVar(value="3 Domains")
        self.pdf_pill_var = tk.StringVar(value="Live PDFs: …")
        self.html_pill_var = tk.StringVar(value="HTML Sync: …")
        self.status_var = tk.StringVar(value="Loading live repository files…")
        self.search_var = tk.StringVar()
        self.rule_filter_var = tk.StringVar()
        self.loaded_at_var = tk.StringVar(value="Last loaded: —")

        self._configure_styles()
        self._build_header()
        self._build_toolbar()
        self._build_notebook()
        self._build_statusbar()

        self.reload_all()

    def _configure_styles(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TNotebook", background=BG_APP, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 9, "bold"), padding=(11, 7), background="#E2E8F0", foreground=TEXT_MAIN)
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_PANEL), ("active", "#CBD5E1")],
            foreground=[("selected", INDIGO), ("active", NAVY)],
        )
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=24, background=BG_PANEL, fieldbackground=BG_PANEL, foreground=TEXT_MAIN)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#E2E8F0", foreground=NAVY)
        style.configure("TPanedwindow", background=BG_APP)

    def _btn(self, parent: tk.Widget, text: str, bg: str, cmd: Callable, fg: str = "#FFFFFF", px: int = 10, py: int = 5, font_sz: int = 9) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            font=("Segoe UI", font_sz, "bold"),
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=px,
            pady=py,
            cursor="hand2",
            command=cmd,
        )

    def _build_header(self) -> None:
        hdr = tk.Frame(self.root, bg=NAVY, padx=18, pady=11)
        hdr.pack(fill="x")

        left = tk.Frame(hdr, bg=NAVY)
        left.pack(side="left", fill="x", expand=True)
        tk.Label(
            left,
            text="Multi-Agent Notebook Content Writing Manual",
            font=("Segoe UI", 15, "bold"),
            fg="#FFFFFF",
            bg=NAVY,
        ).pack(anchor="w")
        tk.Label(
            left,
            textvariable=self.loaded_at_var,
            font=("Segoe UI", 9),
            fg="#94A3B8",
            bg=NAVY,
        ).pack(anchor="w", pady=(1, 0))

        pills = tk.Frame(hdr, bg=NAVY)
        pills.pack(side="right")

        p1 = tk.Label(pills, textvariable=self.rules_pill_var, font=("Segoe UI", 9, "bold"), fg=INDIGO_CHIP_FG, bg=INDIGO_CHIP_BG, padx=10, pady=5, cursor="hand2")
        p1.pack(side="left", padx=(0, 6))
        p1.bind("<Button-1>", lambda _e: self.notebook.select(self.tab_rules))

        p2 = tk.Label(pills, textvariable=self.domains_pill_var, font=("Segoe UI", 9, "bold"), fg="#5B21B6", bg="#EDE9FE", padx=10, pady=5, cursor="hand2")
        p2.pack(side="left")
        p2.bind("<Button-1>", lambda _e: self.notebook.select(self.tab_domains))

    def _build_toolbar(self) -> None:
        bar = tk.Frame(self.root, bg=BG_PANEL, padx=14, pady=8, highlightbackground=BORDER, highlightthickness=1)
        bar.pack(fill="x")

        tk.Label(bar, text="Search:", font=("Segoe UI", 9, "bold"), fg=TEXT_MAIN, bg=BG_PANEL).pack(side="left", padx=(0, 6))
        entry = tk.Entry(
            bar,
            textvariable=self.search_var,
            font=("Segoe UI", 9),
            bg=BG_SUBTLE,
            fg=TEXT_MAIN,
            relief="solid",
            bd=1,
            width=30,
        )
        entry.pack(side="left", ipady=3, padx=(0, 6))
        entry.bind("<Return>", lambda _e: self.search_current_doc())

        self._btn(bar, "Find in Doc", INDIGO, self.search_current_doc, px=10, py=5).pack(side="left", padx=(0, 5))
        self._btn(bar, "Next", "#475569", self.search_next_in_doc, px=8, py=5).pack(side="left", padx=(0, 5))
        self._btn(bar, "Search ALL Docs & Rules", PURPLE, self.search_all_docs, px=10, py=5).pack(side="left", padx=(0, 12))

        right = tk.Frame(bar, bg=BG_PANEL)
        right.pack(side="right")
        self._btn(right, "↻ Reload", "#059669", self.reload_all, px=10, py=5).pack(side="left", padx=(0, 5))
        self._btn(right, "📋 Copy All", "#334155", self.copy_current_all, px=10, py=5).pack(side="left", padx=(0, 5))
        self._btn(right, "↗ Open File", "#1D4ED8", self.open_current_file, px=10, py=5).pack(side="left", padx=(0, 5))
        self._btn(right, "📂 Open Repo", "#0F172A", lambda: open_with_os(REPO_ROOT), px=10, py=5).pack(side="left")

    def _build_notebook(self) -> None:
        wrap = tk.Frame(self.root, bg=BG_APP, padx=10, pady=8)
        wrap.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(wrap)
        self.notebook.pack(fill="both", expand=True)
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        self.tab_writing = self._make_split_doc_tab("writing", "📝 Content Writing")
        self.tab_rules = self._make_rules_tab()
        self.tab_domains = self._make_split_doc_tab("domains", "🧩 Dedicated Rules")

    def _build_statusbar(self) -> None:
        sb = tk.Frame(self.root, bg=NAVY_SOFT, padx=14, pady=5)
        sb.pack(fill="x")
        tk.Label(sb, textvariable=self.status_var, font=("Segoe UI", 8), fg="#E2E8F0", bg=NAVY_SOFT, anchor="w").pack(side="left", fill="x", expand=True)
        tk.Label(sb, text="Right-click anywhere to Copy · Ctrl+C supported · Live disk read", font=("Segoe UI", 8), fg="#94A3B8", bg=NAVY_SOFT).pack(side="right")

    def _make_split_doc_tab(self, key: str, title: str) -> tk.Frame:
        frame = tk.Frame(self.notebook, bg=BG_PANEL, padx=8, pady=8)
        self.notebook.add(frame, text=title)

        if key == "writing":
            self._build_source_builder(frame)

        paned = ttk.PanedWindow(frame, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left = tk.Frame(paned, bg=BG_SUBTLE, width=290, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(left, text="DOCUMENTS", font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg=BG_SUBTLE, anchor="w", padx=10, pady=7).pack(fill="x")
        lb_wrap = tk.Frame(left, bg=BG_PANEL)
        lb_wrap.pack(fill="both", expand=True)
        sb = ttk.Scrollbar(lb_wrap, orient="vertical")
        lb = tk.Listbox(
            lb_wrap,
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXT_MAIN,
            selectbackground="#DBEAFE",
            selectforeground=NAVY,
            activestyle="none",
            relief="flat",
            bd=0,
            exportselection=False,
            yscrollcommand=sb.set,
        )
        sb.configure(command=lb.yview)
        sb.pack(side="right", fill="y")
        lb.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        paned.add(left, weight=0)

        right = tk.Frame(paned, bg=BG_PANEL)
        viewer = MarkdownViewer(right, root_app=self)
        viewer.pack(fill="both", expand=True)
        paned.add(right, weight=1)

        setattr(self, f"_lb_{key}", lb)
        setattr(self, f"_items_{key}", [])
        self._tab_viewers[key] = viewer
        self._tab_active_file[key] = None

        lb.bind("<<ListboxSelect>>", lambda _e, k=key: self._on_doc_select(k))
        return frame

    def _build_source_builder(self, parent: tk.Frame) -> None:
        """Interactive graphical button-based Source Combination Builder (incl. Model's Own Reasoning)."""
        card = tk.Frame(parent, bg="#F8FAFC", padx=10, pady=8, highlightbackground="#C7D2FE", highlightthickness=2)
        card.pack(fill="x", pady=(0, 8))

        # Top row: Title + Mode Badge + One-Click Presets
        top = tk.Frame(card, bg="#F8FAFC")
        top.pack(fill="x")
        tk.Label(top, text="🎛 SOURCE COMBINATION BUILDER", font=("Segoe UI", 9, "bold"), fg=NAVY, bg="#F8FAFC").pack(side="left")
        self._sb_mode_badge = tk.Label(top, text="", font=("Segoe UI", 8, "bold"), padx=9, pady=2)
        self._sb_mode_badge.pack(side="left", padx=(8, 12))

        presets = tk.Frame(top, bg="#F8FAFC")
        presets.pack(side="right")
        tk.Label(presets, text="Presets:", font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg="#F8FAFC").pack(side="left", padx=(0, 4))
        for plabel, pkeys in [
            ("📘 Book Only", ("books",)),
            ("🎓 Course Only", ("courses",)),
            ("📚 Book + Course", ("books", "courses")),
            ("🚀 All + Reasoning", ("books", "courses", "random", "web", "reasoning")),
        ]:
            self._btn(presets, plabel, "#475569", lambda ks=pkeys: self._apply_source_preset(ks), px=7, py=2, font_sz=8).pack(side="left", padx=(0, 3))

        # Row 2: 5 Clickable Graphical Toggle Buttons (Mix & Match ANY combo!)
        btn_row = tk.Frame(card, bg="#F8FAFC")
        btn_row.pack(fill="x", pady=(6, 5))

        self._sb_defs = [
            ("books", "📘 PDF Books", "Yellow [Source: ...]", "#1D4ED8", "#DBEAFE"),
            ("courses", "🎓 Courses", "Yellow [Source: ...]", "#0F766E", "#CCFBF1"),
            ("random", "📎 Random Files", "Ingestion/Random/", "#B45309", "#FEF3C7"),
            ("web", "🌐 Web / RFCs / GitHub", "Tier 1 + Tier 2 [1]", "#6D28D9", "#EDE9FE"),
            ("reasoning", "🧠 Model's Own Reasoning", "Analogies & synthesis", "#BE123C", "#FFE4E6"),
        ]
        self._sb_state: dict[str, bool] = {k: True for k, *_ in self._sb_defs}
        self._sb_btns: dict[str, tk.Button] = {}
        for idx, (skey, slabel, ssub, _fg, _bg) in enumerate(self._sb_defs):
            btn_row.columnconfigure(idx, weight=1)
            b = tk.Button(
                btn_row,
                text=f"{slabel}\n{ssub}",
                font=("Segoe UI", 8, "bold"),
                relief="solid",
                bd=1,
                padx=6,
                pady=4,
                cursor="hand2",
                command=lambda k=skey: self._toggle_source_btn(k),
            )
            b.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 5, 0))
            self._sb_btns[skey] = b

        # Row 3: Live Generated Prompt Strip + Copy Button
        prow = tk.Frame(card, bg="#EEF2FF", padx=8, pady=5, highlightbackground="#C7D2FE", highlightthickness=1)
        prow.pack(fill="x")
        self._sb_prompt_var = tk.StringVar(value="")
        tk.Label(prow, textvariable=self._sb_prompt_var, font=("Consolas", 8), fg=INDIGO_DEEP, bg="#EEF2FF", anchor="w", justify="left").pack(side="left", fill="x", expand=True)
        self._btn(prow, "📋 Copy Prompt", INDIGO, self._copy_source_prompt, px=9, py=3, font_sz=8).pack(side="right", padx=(8, 0))

        self._render_source_builder()

    def _toggle_source_btn(self, key: str) -> None:
        self._sb_state[key] = not self._sb_state[key]
        if not any(self._sb_state.values()):
            self._sb_state[key] = True  # always keep at least 1 active
        self._render_source_builder()

    def _apply_source_preset(self, keys: tuple[str, ...]) -> None:
        for k in self._sb_state:
            self._sb_state[k] = k in keys
        self._render_source_builder()

    def _render_source_builder(self) -> None:
        active = [k for k, v in self._sb_state.items() if v]
        for skey, slabel, ssub, fg_on, bg_on in self._sb_defs:
            on = self._sb_state[skey]
            btn = self._sb_btns[skey]
            if on:
                btn.configure(text=f"✓ {slabel}\n{ssub}", bg=bg_on, fg=fg_on, activebackground=bg_on, activeforeground=fg_on)
            else:
                btn.configure(text=f"○ {slabel}\n(OFF)", bg="#FFFFFF", fg="#94A3B8", activebackground="#F1F5F9", activeforeground="#64748B")

        names = {
            "books": "PDF Books",
            "courses": "Courses",
            "random": "Ingestion/Random Files",
            "web": "External Web/RFCs/GitHub (Tier 1+2)",
            "reasoning": "Model's Own Reasoning",
        }
        has_web = self._sb_state["web"]
        has_reas = self._sb_state["reasoning"]
        if not has_web and not has_reas:
            mode_txt, mbg, mfg = "STRICT SOURCE_ONLY (Closed)", "#FEF3C7", "#92400E"
        elif not has_web and has_reas:
            mode_txt, mbg, mfg = "USER SOURCES + REASONING", "#DBEAFE", "#1E40AF"
        elif has_web and has_reas:
            mode_txt, mbg, mfg = "FULL RESEARCH + REASONING", "#DCFCE7", "#166534"
        else:
            mode_txt, mbg, mfg = "FULL RESEARCH (Grounded Only)", "#EDE9FE", "#5B21B6"
        self._sb_mode_badge.configure(text=mode_txt, bg=mbg, fg=mfg)

        on_list = " + ".join(names[k] for k in active)
        off_list = [names[k] for k in self._sb_state if not self._sb_state[k]]
        block_clause = f" Do NOT use: {', '.join(off_list)}." if off_list else ""
        self._sb_prompt_var.set(f'Prompt: "Write this note using ONLY: {on_list}.{block_clause}"')

    def _copy_source_prompt(self) -> None:
        raw = self._sb_prompt_var.get().removeprefix('Prompt: "').removesuffix('"')
        self.root.clipboard_clear()
        self.root.clipboard_append(raw)
        self.status_var.set(f"✓ Copied Source Combination prompt: {raw}")

    def _make_rules_tab(self) -> tk.Frame:
        frame = tk.Frame(self.notebook, bg=BG_PANEL, padx=8, pady=8)
        self.notebook.add(frame, text="📜 Universal Rules")

        paned = ttk.PanedWindow(frame, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left = tk.Frame(paned, bg=BG_SUBTLE, width=360, highlightbackground=BORDER, highlightthickness=1)
        hdr = tk.Frame(left, bg=BG_SUBTLE, padx=8, pady=6)
        hdr.pack(fill="x")
        tk.Label(hdr, text="UNIVERSAL RULES · BY CATEGORY (LIVE)", font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg=BG_SUBTLE).pack(anchor="w")
        f_entry = tk.Entry(hdr, textvariable=self.rule_filter_var, font=("Segoe UI", 9), bg=BG_PANEL, fg=TEXT_MAIN, relief="solid", bd=1)
        f_entry.pack(fill="x", pady=(4, 4), ipady=2)
        self.rule_filter_var.trace_add("write", lambda *_a: self._populate_rules_list())

        self._rule_cat_var = tk.StringVar(value="All")
        cat_wrap = tk.Frame(hdr, bg=BG_SUBTLE)
        cat_wrap.pack(fill="x", pady=(2, 0))
        self._cat_btns: dict[str, tk.Button] = {}
        cats = ["All", "Writing & Voice", "Diagrams", "Slides / HTML", "Books & Sources", "Sheets & Sync"]
        for i, cname in enumerate(cats):
            row, col = divmod(i, 3)
            b = tk.Button(
                cat_wrap,
                text=cname,
                font=("Segoe UI", 7, "bold"),
                relief="flat",
                bd=0,
                padx=5,
                pady=3,
                cursor="hand2",
                command=lambda c=cname: self._set_rule_cat(c),
            )
            b.grid(row=row, column=col, sticky="ew", padx=1, pady=1)
            cat_wrap.columnconfigure(col, weight=1)
            self._cat_btns[cname] = b
        self._style_cat_btns()

        lb_wrap = tk.Frame(left, bg=BG_PANEL)
        lb_wrap.pack(fill="both", expand=True)
        sb = ttk.Scrollbar(lb_wrap, orient="vertical")
        self._lb_rules = tk.Listbox(
            lb_wrap,
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXT_MAIN,
            selectbackground="#DBEAFE",
            selectforeground=NAVY,
            activestyle="none",
            relief="flat",
            bd=0,
            exportselection=False,
            yscrollcommand=sb.set,
        )
        sb.configure(command=self._lb_rules.yview)
        sb.pack(side="right", fill="y")
        self._lb_rules.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        self._lb_rules.bind("<<ListboxSelect>>", self._on_rule_select)
        self._filtered_rules: list[dict] = []
        paned.add(left, weight=0)

        right = tk.Frame(paned, bg=BG_PANEL)
        self._rule_meta_var = tk.StringVar(value="Select a rule from the live index.")
        tk.Label(right, textvariable=self._rule_meta_var, font=("Segoe UI", 9, "bold"), fg=INDIGO_DEEP, bg=INDIGO_CHIP_BG, anchor="w", padx=12, pady=6).pack(fill="x", pady=(0, 6))
        viewer = MarkdownViewer(right, root_app=self)
        viewer.pack(fill="both", expand=True)
        self._tab_viewers["rules"] = viewer
        self._tab_active_file["rules"] = RULES_DIR / "universal_rules.md"
        paned.add(right, weight=1)
        return frame

    def _make_pdfs_tab(self) -> tk.Frame:
        frame = tk.Frame(self.notebook, bg=BG_PANEL, padx=8, pady=8)
        self.notebook.add(frame, text="📚 PDF Books")

        # Live KPI summary strip
        self._pdf_kpi_frame = tk.Frame(frame, bg=BG_SUBTLE, padx=10, pady=8, highlightbackground=BORDER, highlightthickness=1)
        self._pdf_kpi_frame.pack(fill="x", pady=(0, 8))

        paned = ttk.PanedWindow(frame, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left = tk.Frame(paned, bg=BG_SUBTLE, width=300, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(left, text="PDF & CACHE SECTIONS", font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg=BG_SUBTLE, anchor="w", padx=10, pady=7).pack(fill="x")
        lb_wrap = tk.Frame(left, bg=BG_PANEL)
        lb_wrap.pack(fill="both", expand=True)
        sb = ttk.Scrollbar(lb_wrap, orient="vertical")
        self._lb_pdfs = tk.Listbox(
            lb_wrap,
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXT_MAIN,
            selectbackground="#DBEAFE",
            selectforeground=NAVY,
            activestyle="none",
            relief="flat",
            bd=0,
            exportselection=False,
            yscrollcommand=sb.set,
        )
        sb.configure(command=self._lb_pdfs.yview)
        sb.pack(side="right", fill="y")
        self._lb_pdfs.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        self._lb_pdfs.bind("<<ListboxSelect>>", lambda _e: self._on_doc_select("pdfs"))
        self._items_pdfs: list[dict] = []
        paned.add(left, weight=0)

        right = tk.Frame(paned, bg=BG_PANEL)
        viewer = MarkdownViewer(right, root_app=self)
        viewer.pack(fill="both", expand=True)
        self._tab_viewers["pdfs"] = viewer
        self._tab_active_file["pdfs"] = STATE_DIR / "pdf_library_snapshot.json"
        paned.add(right, weight=1)
        return frame

    def _make_courses_tab(self) -> tk.Frame:
        frame = tk.Frame(self.notebook, bg=BG_PANEL, padx=8, pady=8)
        self.notebook.add(frame, text="🎓 Courses & SOURCE_ONLY")

        # Side-by-side comparison cards
        cards = tk.Frame(frame, bg=BG_PANEL)
        cards.pack(fill="x", pady=(0, 8))
        cards.columnconfigure(0, weight=1)
        cards.columnconfigure(1, weight=1)

        left_card = tk.Frame(cards, bg=AMBER_BG, highlightbackground=AMBER_BORDER, highlightthickness=1, padx=12, pady=10)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        tk.Label(left_card, text="🔒  SOURCE_ONLY (Closed-Book Mode)", font=("Segoe UI", 11, "bold"), fg=AMBER_FG, bg=AMBER_BG, anchor="w").pack(fill="x")
        tk.Label(
            left_card,
            text=(
                "• Triggered when user says 'no external research' / 'only from this source'\n"
                "• ZERO search_web · ZERO Tier 2 blogs, GitHub, or outside facts\n"
                "• Format, simplify & visualize ONLY user-provided source(s) (Blue #1D4ED8 inline defs)\n"
                "• Yellow #FEF08A [Source: ...] inline tags · Ref #1 = 100% in _NoteSourcesDB"
            ),
            font=("Segoe UI", 9),
            fg="#78350F",
            bg=AMBER_BG,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

        right_card = tk.Frame(cards, bg=BLUE_BG, highlightbackground=BLUE_BORDER, highlightthickness=1, padx=12, pady=10)
        right_card.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        tk.Label(right_card, text="🌐  FULL_RESEARCH Mode (Default)", font=("Segoe UI", 11, "bold"), fg=BLUE_FG, bg=BLUE_BG, anchor="w").pack(fill="x")
        tk.Label(
            right_card,
            text=(
                "• Tier 1 truth first: user sources (95–100% capture, Rule 142) + RFCs/MDN/official docs\n"
                "• Tier 2 authorized: Cloudflare/Stripe/Netflix blogs, ByteByteGo, curated GitHub repos\n"
                "• Tier 3 blocked as sole source: random SEO farms & AI-rehashed listicles\n"
                "• Extract & adapt source images (Rule 143) + interactive animations (Rule 144)"
            ),
            font=("Segoe UI", 9),
            fg="#1E3A8A",
            bg=BLUE_BG,
            justify="left",
            anchor="w",
        ).pack(fill="x", pady=(4, 0))

        paned = ttk.PanedWindow(frame, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left = tk.Frame(paned, bg=BG_SUBTLE, width=310, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(left, text="LIVE SOURCE RULES", font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg=BG_SUBTLE, anchor="w", padx=10, pady=7).pack(fill="x")
        lb_wrap = tk.Frame(left, bg=BG_PANEL)
        lb_wrap.pack(fill="both", expand=True)
        sb = ttk.Scrollbar(lb_wrap, orient="vertical")
        self._lb_courses = tk.Listbox(
            lb_wrap,
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXT_MAIN,
            selectbackground="#DBEAFE",
            selectforeground=NAVY,
            activestyle="none",
            relief="flat",
            bd=0,
            exportselection=False,
            yscrollcommand=sb.set,
        )
        sb.configure(command=self._lb_courses.yview)
        sb.pack(side="right", fill="y")
        self._lb_courses.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        self._lb_courses.bind("<<ListboxSelect>>", lambda _e: self._on_doc_select("courses"))
        self._items_courses: list[dict] = []
        paned.add(left, weight=0)

        right = tk.Frame(paned, bg=BG_PANEL)
        viewer = MarkdownViewer(right, root_app=self)
        viewer.pack(fill="both", expand=True)
        self._tab_viewers["courses"] = viewer
        self._tab_active_file["courses"] = RULES_DIR / "universal_rules.md"
        paned.add(right, weight=1)
        return frame

    def _make_diagrams_tab(self) -> tk.Frame:
        frame = tk.Frame(self.notebook, bg=BG_PANEL, padx=8, pady=8)
        self.notebook.add(frame, text="🖼 Diagrams")

        paned = ttk.PanedWindow(frame, orient="horizontal")
        paned.pack(fill="both", expand=True)

        left = tk.Frame(paned, bg=BG_SUBTLE, width=290, highlightbackground=BORDER, highlightthickness=1)
        tk.Label(left, text="ARCHITECTURE PNG GALLERY", font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg=BG_SUBTLE, anchor="w", padx=10, pady=7).pack(fill="x")
        lb_wrap = tk.Frame(left, bg=BG_PANEL)
        lb_wrap.pack(fill="both", expand=True)
        sb = ttk.Scrollbar(lb_wrap, orient="vertical")
        self._lb_diagrams = tk.Listbox(
            lb_wrap,
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXT_MAIN,
            selectbackground="#DBEAFE",
            selectforeground=NAVY,
            activestyle="none",
            relief="flat",
            bd=0,
            exportselection=False,
            yscrollcommand=sb.set,
        )
        sb.configure(command=self._lb_diagrams.yview)
        sb.pack(side="right", fill="y")
        self._lb_diagrams.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        self._lb_diagrams.bind("<<ListboxSelect>>", self._on_diagram_select)
        self._diagram_files: list[Path] = []
        paned.add(left, weight=0)

        right = tk.Frame(paned, bg=BG_PANEL, highlightbackground=BORDER, highlightthickness=1)
        top_bar = tk.Frame(right, bg=BG_SUBTLE, padx=12, pady=7)
        top_bar.pack(fill="x")
        self._diagram_meta_var = tk.StringVar(value="Select a diagram PNG to preview.")
        tk.Label(top_bar, textvariable=self._diagram_meta_var, font=("Segoe UI", 9, "bold"), fg=TEXT_MAIN, bg=BG_SUBTLE, anchor="w").pack(side="left", fill="x", expand=True)
        self._btn(top_bar, "↗ Open Full Image", INDIGO, self.open_current_diagram, px=10, py=4).pack(side="right")

        self._diagram_canvas = tk.Label(right, bg="#F1F5F9", text="Select an image from the left gallery.", font=("Segoe UI", 10), fg=TEXT_MUTED)
        self._diagram_canvas.pack(fill="both", expand=True, padx=10, pady=10)
        self._diagram_canvas.bind("<Configure>", lambda _e: self._render_current_diagram())

        paned.add(right, weight=1)
        return frame

    # ── Live Reload & Population ─────────────────────────────────────────────

    def reload_all(self) -> None:
        """Read every markdown file, rule index, JSON snapshot, and diagram list fresh from disk."""
        self.universal_rules_raw = read_text_safe(RULES_DIR / "universal_rules.md")
        self.universal_rules = parse_universal_rules(self.universal_rules_raw)
        self.rules_by_num = {r["num"]: r for r in self.universal_rules}

        self.pdf_snap = read_json_safe(STATE_DIR / "pdf_library_snapshot.json")
        self.coverage_snap = read_json_safe(STATE_DIR / "book_note_coverage.json")
        self.html_snap = read_json_safe(STATE_DIR / "html_deck_sync_snapshot.json")

        # Update header pills
        self.rules_pill_var.set(f"📜 {len(self.universal_rules)} Rules")
        domain_files = [
            RULES_DIR / "rules-system_design.md",
            RULES_DIR / "rules-coding.md",
            RULES_DIR / "rules-artificial_intelligence.md",
        ]
        existing_domains = sum(1 for p in domain_files if p.exists())
        self.domains_pill_var.set(f"🧩 {existing_domains} Domains")

        pdf_count = self.pdf_snap.get("count") or len(self.pdf_snap.get("books", {}))
        self.pdf_pill_var.set(f"📚 Live PDFs: {pdf_count}")

        synced = self.html_snap.get("synced_count", 0)
        total_pairs = self.html_snap.get("total_pairs", 0)
        self.html_pill_var.set(f"🎞 HTML Sync: {synced}/{total_pairs}")

        self.loaded_at_var.set(
            f"Live disk read  ·  Last loaded: {now_12h()}  ·  Repo: {REPO_ROOT.name}"
        )

        # Populate ONLY the 3 focused tabs: Content Writing, Universal Rules, Dedicated Rules
        writing_items = [
            {"label": "🟢 1. Allowed Sources & Patterns (Start Here)", "path": DOCS_DIR / "sources-and-patterns.md"},
            {"label": "📘 2. Step-by-Step Content Writing Manual", "path": DOCS_DIR / "content-writing-manual.md"},
            {"label": "⚡ 3. Quick Ref: Rule 169 & Rule 170", "content": self._build_writing_quick_ref(), "path": RULES_DIR / "universal_rules.md"},
            {"label": "note-gold-standard.md", "path": DOCS_DIR / "note-gold-standard.md"},
            {"label": "slide-gold-standard.md", "path": DOCS_DIR / "slide-gold-standard.md"},
        ]
        course_items = self._build_course_items()
        if course_items:
            writing_items.append(course_items[0])
        self._load_doc_tab("writing", writing_items)

        self._populate_rules_list()

        self._load_doc_tab("domains", [
            {"label": "Development / System Design (rules-system_design.md)", "path": RULES_DIR / "rules-system_design.md"},
            {"label": "Coding (rules-coding.md)", "path": RULES_DIR / "rules-coding.md"},
            {"label": "Artificial Intelligence (rules-artificial_intelligence.md)", "path": RULES_DIR / "rules-artificial_intelligence.md"},
        ])

        self.status_var.set(f"Reloaded live from disk at {now_12h()} · {len(self.universal_rules)} universal rules · 3 dedicated domain rule files")

    def _build_writing_quick_ref(self) -> str:
        r169 = self.rules_by_num.get("169", {}).get("body", "_Rule 169 not found in universal_rules.md._")
        r170 = self.rules_by_num.get("170", {}).get("body", "_Rule 170 not found in universal_rules.md._")
        return (
            "# Content Writing Quick Reference — Rule 169 & Rule 170\n\n"
            "Synthesized **live** from `rules/universal_rules.md` on every load & reload.\n\n"
            "## Cognitive 8-Block Summary (Zoom In · Zoom Out · Stress-Test · Lock In)\n\n"
            "| Block | Name | Purpose |\n"
            "|---|---|---|\n"
            "| Block 0 | Quick Anchor | Title banner, HTML deck link, 2× Slide 1 preview, Topic Sentence, Summary, TL;DR (3 Things) |\n"
            "| Block 1 | The Pain & Analogy | What broke before, everyday metaphor, core definition, domain context |\n"
            "| Block 2 | Big-Picture Map | Ecosystem diagram, 4-Layer Map, Do Not Confuse, verbatim definitions |\n"
            "| Block 3 | First-Principles Buildup | Level 0 → Level 1 → Level 2 → Scale |\n"
            "| Block 4 | Inside the Black Box | Named parts, trace, Pause & Guess, mechanism diagrams |\n"
            "| Block 5 | Worked Example & Code | Runnable Consolas code box, line-by-line walkthrough, test check |\n"
            "| Block 6 | Limits & Failures | Symptom / Mistake → Why It Breaks → Fast Fix |\n"
            "| Block 7 | Decision Map & Synthesis | Close relatives, When NOT to Use, Active-Recall Check, 1-Min Cheat Sheet |\n"
            "| Block 8 | Sources & Provenance | Clean numbered refs matching live `_NoteSourcesDB` |\n\n"
            "---\n\n"
            "## Live Text from `rules/universal_rules.md`\n\n"
            f"{r169}\n\n"
            "---\n\n"
            f"{r170}\n"
        )

    def _populate_pdf_kpis(self) -> None:
        for child in self._pdf_kpi_frame.winfo_children():
            child.destroy()

        pdf_count = self.pdf_snap.get("count") or len(self.pdf_snap.get("books", {}))
        last_scan = self.pdf_snap.get("updated_at") or "—"
        synced = self.html_snap.get("synced_count", 0)
        outdated = self.html_snap.get("outdated_count", 0)
        total_pairs = self.html_snap.get("total_pairs", 0)
        missing_books = self.coverage_snap.get("missing_count", 0)
        html_missing = self.coverage_snap.get("html_missing_count", 0)

        cards = [
            ("Total PDF Books", str(pdf_count), BLUE_BG, BLUE_FG, BLUE_BORDER),
            ("Last Library Scan (12h)", str(last_scan), BG_PANEL, TEXT_MAIN, BORDER),
            ("HTML Decks Synced", f"{synced} / {total_pairs}", GREEN_BG, GREEN_FG, GREEN_BORDER),
            ("Pending / Outdated Decks", str(outdated), AMBER_BG if outdated else GREEN_BG, AMBER_FG if outdated else GREEN_FG, AMBER_BORDER if outdated else GREEN_BORDER),
            ("Missing Coverage (Books / HTML)", f"{missing_books} / {html_missing}", RED_BG if (missing_books or html_missing) else GREEN_BG, RED_FG if (missing_books or html_missing) else GREEN_FG, BORDER),
        ]
        for idx, (label, val, bg, fg, bd) in enumerate(cards):
            self._pdf_kpi_frame.columnconfigure(idx, weight=1)
            card = tk.Frame(self._pdf_kpi_frame, bg=bg, highlightbackground=bd, highlightthickness=1, padx=10, pady=7)
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 6, 0))
            tk.Label(card, text=label, font=("Segoe UI", 8, "bold"), fg=TEXT_MUTED, bg=bg, anchor="w").pack(fill="x")
            tk.Label(card, text=val, font=("Segoe UI", 12, "bold"), fg=fg, bg=bg, anchor="w").pack(fill="x", pady=(2, 0))

    def _build_pdf_items(self) -> list[dict]:
        pdf_count = self.pdf_snap.get("count") or len(self.pdf_snap.get("books", {}))
        last_scan = self.pdf_snap.get("updated_at") or "—"
        books_dict: dict = self.pdf_snap.get("books", {})
        by_subject: dict[str, int] = {}
        by_dir: dict[str, int] = {}
        for info in books_dict.values():
            subj = info.get("subject", "Unknown")
            rdir = info.get("rel_dir", "Root")
            by_subject[subj] = by_subject.get(subj, 0) + 1
            by_dir[rdir] = by_dir.get(rdir, 0) + 1

        subj_rows = "\n".join(f"| {k} | {v} |" for k, v in sorted(by_subject.items())) or "| — | 0 |"
        dir_rows = "\n".join(f"| `{k}` | {v} |" for k, v in sorted(by_dir.items(), key=lambda x: -x[1])[:20]) or "| — | 0 |"

        summary_md = (
            "# PDF Library Live Summary\n\n"
            f"- **Total Indexed PDFs:** **{pdf_count}**\n"
            f"- **Last Library Scan (12h):** `{last_scan}`\n"
            f"- **Coverage Snapshot Updated:** `{self.coverage_snap.get('updated_at', '—')}`\n"
            f"- **HTML Deck Sync Updated:** `{self.html_snap.get('updated_at', '—')}`\n"
            f"- **HTML Decks:** **{self.html_snap.get('synced_count', 0)} synced** / **{self.html_snap.get('outdated_count', 0)} outdated** (Total pairs: **{self.html_snap.get('total_pairs', 0)}**)\n"
            f"- **Missing Book Coverage:** `{self.coverage_snap.get('missing_count', 0)}` · **Missing HTML Coverage:** `{self.coverage_snap.get('html_missing_count', 0)}`\n\n"
            "## Books by Subject\n\n| Subject | PDF Count |\n|---|---|\n" + subj_rows + "\n\n"
            "## Top Folders in Snapshot\n\n| Folder (`rel_dir`) | PDF Count |\n|---|---|\n" + dir_rows + "\n"
        )

        pairs = self.html_snap.get("pairs", [])
        pair_rows = "\n".join(
            f"| {p.get('code', '')} | {p.get('title', '')} | {p.get('drive_sync', '')} | {p.get('parity_status', '')} | {p.get('local_mtime', '')} |"
            for p in pairs
        ) or "| — | No pairs found | — | — | — |"
        html_md = (
            "# HTML Deck Sync & Parity (Live Snapshot)\n\n"
            f"Updated: `{self.html_snap.get('updated_at', '—')}` · Account: `{self.html_snap.get('account', '—')}`\n\n"
            "| Code | Title | Drive Sync | Parity Status | Local Modified (12h) |\n"
            "|---|---|---|---|---|\n" + pair_rows + "\n"
        )

        ai_rules_md = read_text_safe(RULES_DIR / "rules-artificial_intelligence.md")
        ai_rule_1 = parse_prefixed_rule(ai_rules_md, "AI-Rule 1:") or "_AI-Rule 1 not found in rules/rules-artificial_intelligence.md._"
        r162 = self.rules_by_num.get("162", {}).get("body", "_Rule 162 not found._")
        r165 = self.rules_by_num.get("165", {}).get("body", "_Rule 165 not found._")

        return [
            {"label": "📊 Live Library Summary", "content": summary_md, "path": STATE_DIR / "pdf_library_snapshot.json"},
            {"label": "🎞 HTML Deck Parity Table", "content": html_md, "path": STATE_DIR / "html_deck_sync_snapshot.json"},
            {"label": "AI-Rule 1 — Primary Book Library", "content": ai_rule_1, "path": RULES_DIR / "rules-artificial_intelligence.md"},
            {"label": "Rule 162 — Proper Title & Watcher", "content": r162, "path": RULES_DIR / "universal_rules.md"},
            {"label": "Rule 165 — 5 TB _PDF_Extract_Cache/", "content": r165, "path": RULES_DIR / "universal_rules.md"},
        ]

    def _build_course_items(self) -> list[dict]:
        items: list[dict] = []
        overview_lines = [
            "# Courses & SOURCE_ONLY Rule Index (Live)",
            "",
            "Click any rule in the left list to read its exact full markdown text from `rules/universal_rules.md`.",
            "",
            "| Rule | Title | Category |",
            "|---|---|---|",
        ]
        for num in SOURCE_MODE_RULES:
            r = self.rules_by_num.get(str(num))
            if r:
                overview_lines.append(f"| Rule {r['num']} | {r['title']} | {r['category']} |")
        items.append({
            "label": "📌 All Source & Mode Rules Overview",
            "content": "\n".join(overview_lines) + "\n",
            "path": RULES_DIR / "universal_rules.md",
        })
        for num in SOURCE_MODE_RULES:
            r = self.rules_by_num.get(str(num))
            if r:
                items.append({
                    "label": f"Rule {r['num']} — {r['title']}",
                    "content": f"# Rule {r['num']} — {r['title']}\n\n**Category:** {r['category']}\n\n---\n\n{r['body']}\n",
                    "path": RULES_DIR / "universal_rules.md",
                })
        return items

    def _load_doc_tab(self, key: str, items: list[dict]) -> None:
        lb: tk.Listbox = getattr(self, f"_lb_{key}")
        setattr(self, f"_items_{key}", items)
        prev_idx = lb.curselection()[0] if lb.curselection() else 0
        lb.delete(0, "end")
        for it in items:
            lb.insert("end", it["label"])
        if items:
            sel = min(prev_idx, len(items) - 1)
            lb.selection_set(sel)
            lb.see(sel)
            self._show_doc_item(key, items[sel])

    def _on_doc_select(self, key: str) -> None:
        lb: tk.Listbox = getattr(self, f"_lb_{key}")
        items: list[dict] = getattr(self, f"_items_{key}")
        sel = lb.curselection()
        if not sel:
            return
        idx = sel[0]
        if 0 <= idx < len(items):
            self._show_doc_item(key, items[idx])

    def _show_doc_item(self, key: str, item: dict) -> None:
        viewer = self._tab_viewers[key]
        if "content" in item:
            text = item["content"]
            path = item.get("path")
        else:
            path = item.get("path")
            text = read_text_safe(path) if isinstance(path, Path) else ""
        viewer.set_markdown(text)
        self._tab_active_file[key] = path if isinstance(path, Path) else None
        if self._current_tab_key() == key:
            self.current_file_path = self._tab_active_file[key]
        if path:
            self.status_var.set(f"Viewing: {item['label']}  ·  {path}")

    def _set_rule_cat(self, cat: str) -> None:
        self._rule_cat_var.set(cat)
        self._style_cat_btns()
        self._populate_rules_list()

    def _style_cat_btns(self) -> None:
        cur = self._rule_cat_var.get()
        for cname, btn in getattr(self, "_cat_btns", {}).items():
            if cname == cur:
                btn.configure(bg=INDIGO, fg="#FFFFFF", activebackground=INDIGO, activeforeground="#FFFFFF")
            else:
                btn.configure(bg="#E2E8F0", fg=TEXT_MAIN, activebackground="#CBD5E1", activeforeground=NAVY)

    @staticmethod
    def _classify_rule_group(r: dict) -> str:
        blob = f"{r.get('title', '')} {r.get('category', '')} {r.get('body', '')[:300]}".lower()
        if any(k in blob for k in ("slide", "html deck", "presentation", "rule 159", "rule 166", "rule 170")):
            return "Slides / HTML"
        if any(k in blob for k in ("diagram", "svg", "image", "chart", "figure", "crop", "overlap", "icon", "photo", "nano banana", "4k")):
            return "Diagrams"
        if any(k in blob for k in ("book", "pdf", "source", "course", "ingestion", "source_only", "citation", "author", "reference", "extract")):
            return "Books & Sources"
        if any(k in blob for k in ("sheet", "drive", "sync", "watcher", "trash", "git", "autopush", "standards", "ledger", "dropdown", "auto-heal")):
            return "Sheets & Sync"
        return "Writing & Voice"

    def _populate_rules_list(self) -> None:
        q = self.rule_filter_var.get().strip().lower()
        cat = getattr(self, "_rule_cat_var", None)
        sel_cat = cat.get() if cat else "All"
        self._lb_rules.delete(0, "end")
        self._filtered_rules = []

        if not q and sel_cat == "All":
            self._lb_rules.insert("end", "📄 [View Full universal_rules.md]")
            self._filtered_rules.append({"_full": True})

        for r in self.universal_rules:
            grp = self._classify_rule_group(r)
            if sel_cat != "All" and grp != sel_cat:
                continue
            label = f"Rule {r['num']} — {r['title']}"
            if q and (q not in label.lower() and q not in r["body"].lower() and q not in r["category"].lower()):
                continue
            self._lb_rules.insert("end", f"[{grp}]  {label}")
            self._filtered_rules.append(r)

        if self._filtered_rules:
            self._lb_rules.selection_set(0)
            self._on_rule_select(None)

    def _on_rule_select(self, _event: tk.Event | None) -> None:
        sel = self._lb_rules.curselection()
        if not sel:
            return
        idx = sel[0]
        if not (0 <= idx < len(self._filtered_rules)):
            return
        r = self._filtered_rules[idx]
        viewer = self._tab_viewers["rules"]
        if r.get("_full"):
            self._rule_meta_var.set(f"Full File: rules/universal_rules.md  ·  {len(self.universal_rules)} parsed rules")
            viewer.set_markdown(self.universal_rules_raw)
        else:
            self._rule_meta_var.set(f"Rule {r['num']}  ·  Category: {r['category']}  ·  Modified: {fmt_mtime_12h(RULES_DIR / 'universal_rules.md')}")
            md = f"# Rule {r['num']} — {r['title']}\n\n**Category:** {r['category']}\n\n---\n\n{r['body']}\n"
            viewer.set_markdown(md)
        self._tab_active_file["rules"] = RULES_DIR / "universal_rules.md"
        if self._current_tab_key() == "rules":
            self.current_file_path = RULES_DIR / "universal_rules.md"

    def _populate_diagrams_list(self) -> None:
        self._lb_diagrams.delete(0, "end")
        self._diagram_files = sorted(ARCH_IMG_DIR.glob("*.png")) if ARCH_IMG_DIR.exists() else []
        for p in self._diagram_files:
            self._lb_diagrams.insert("end", p.name)
        if self._diagram_files:
            self._lb_diagrams.selection_set(0)
            self._on_diagram_select(None)
        else:
            self._diagram_meta_var.set(f"No PNG files found in {ARCH_IMG_DIR}")
            self._diagram_canvas.configure(image="", text="No diagrams found.")

    def _on_diagram_select(self, _event: tk.Event | None) -> None:
        sel = self._lb_diagrams.curselection()
        if not sel:
            return
        idx = sel[0]
        if 0 <= idx < len(self._diagram_files):
            self.current_diagram_path = self._diagram_files[idx]
            self.current_file_path = self.current_diagram_path
            self._render_current_diagram()

    def _render_current_diagram(self) -> None:
        p = self.current_diagram_path
        if not p or not p.exists():
            return
        if not HAS_PIL:
            self._diagram_canvas.configure(image="", text="Pillow (PIL) is not installed. Click 'Open Full Image' to view.")
            return
        try:
            img = Image.open(p)
            orig_w, orig_h = img.size
            cw = max(self._diagram_canvas.winfo_width() - 24, 320)
            ch = max(self._diagram_canvas.winfo_height() - 24, 240)
            scale = min(cw / orig_w, ch / orig_h, 1.0)
            new_w = max(1, int(orig_w * scale))
            new_h = max(1, int(orig_h * scale))
            resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(resized)
            self._current_photo = photo  # retain strong reference to prevent GC
            self._diagram_canvas.configure(image=photo, text="")
            self._diagram_meta_var.set(
                f"{p.name}  ·  {orig_w}×{orig_h} px  ·  {fmt_size(p.stat().st_size)}  ·  Modified: {fmt_mtime_12h(p)}"
            )
        except Exception as exc:
            self._diagram_canvas.configure(image="", text=f"Failed to render image:\n{exc}")

    # ── Navigation & Actions ─────────────────────────────────────────────────

    def _current_tab_key(self) -> str:
        sel = self.notebook.select()
        mapping = {
            str(self.tab_writing): "writing",
            str(self.tab_rules): "rules",
            str(self.tab_domains): "domains",
        }
        return mapping.get(sel, "writing")

    def _on_tab_changed(self, _event: tk.Event) -> None:
        key = self._current_tab_key()
        if key == "diagrams":
            self.current_file_path = self.current_diagram_path
        else:
            self.current_file_path = self._tab_active_file.get(key)

    def _active_viewer(self) -> MarkdownViewer | None:
        return self._tab_viewers.get(self._current_tab_key())

    def search_current_doc(self) -> None:
        viewer = self._active_viewer()
        if viewer is None:
            self.status_var.set("Switch to a text/rules tab to search inside the current document.")
            return
        q = self.search_var.get().strip()
        hits = viewer.highlight_search(q)
        self.status_var.set(f"Found {hits} match(es) for '{q}' in current view." if q else "Search cleared.")

    def search_next_in_doc(self) -> None:
        viewer = self._active_viewer()
        if viewer is None:
            return
        viewer.next_match()

    def search_all_docs(self) -> None:
        q = self.search_var.get().strip()
        if not q:
            messagebox.showinfo("Search ALL Docs & Rules", "Enter a keyword in the Search bar first.")
            return
        ql = q.lower()
        results: list[str] = [f"# Global Search Results for `{q}`", ""]
        hit_count = 0

        # Search individual rules
        rule_hits = [
            r for r in self.universal_rules
            if ql in r["title"].lower() or ql in r["body"].lower()
        ]
        if rule_hits:
            results.append(f"## Universal Rules ({len(rule_hits)} matching rule(s))")
            results.append("")
            for r in rule_hits[:40]:
                hit_count += 1
                snippet = self._extract_snippet(r["body"], q)
                results.append(f"- **Rule {r['num']} — {r['title']}** *({r['category']})*: {snippet}")
            results.append("")

        # Search key markdown docs
        doc_paths = [
            ARCH_DIR / "architecture.md",
            ARCH_DIR / "folderstructure.md",
            ARCH_DIR / "diagram_style_guide.md",
            ARCH_DIR / "filenaming.md",
            REPO_ROOT / "README.md",
            DOCS_DIR / "note-gold-standard.md",
            DOCS_DIR / "slide-gold-standard.md",
            RULES_DIR / "rules-system_design.md",
            RULES_DIR / "rules-coding.md",
            RULES_DIR / "rules-artificial_intelligence.md",
        ]
        if (MULTI_AGENT_DIR / "README.md").exists():
            doc_paths.append(MULTI_AGENT_DIR / "README.md")
        if (MULTI_AGENT_DIR / "agents").exists():
            doc_paths.extend(sorted((MULTI_AGENT_DIR / "agents").glob("*.md")))

        file_hits: list[str] = []
        for p in doc_paths:
            if not p.exists():
                continue
            txt = read_text_safe(p)
            if ql in txt.lower():
                hit_count += 1
                rel = p.relative_to(REPO_ROOT).as_posix()
                snippet = self._extract_snippet(txt, q)
                file_hits.append(f"- **`{rel}`**: {snippet}")

        if file_hits:
            results.append(f"## Documentation & Domain Files ({len(file_hits)} matching file(s))")
            results.append("")
            results.extend(file_hits)
            results.append("")

        if hit_count == 0:
            results.append(f"No matches found for **`{q}`** across docs and rules.")

        # Display in a crisp popup viewer window
        win = tk.Toplevel(self.root)
        win.title(f"Search Results: {q}")
        win.geometry("920x620")
        win.configure(bg=BG_APP)
        viewer = MarkdownViewer(win, root_app=self)
        viewer.pack(fill="both", expand=True, padx=10, pady=10)
        viewer.set_markdown("\n".join(results))
        viewer.highlight_search(q)
        self.status_var.set(f"Global search for '{q}' returned {hit_count} matching rule(s)/file(s).")

    @staticmethod
    def _extract_snippet(text: str, query: str, radius: int = 85) -> str:
        idx = text.lower().find(query.lower())
        if idx < 0:
            return ""
        start = max(0, idx - radius)
        end = min(len(text), idx + len(query) + radius)
        snip = text[start:end].replace("\n", " ").replace("\r", " ")
        snip = re.sub(r"\s+", " ", snip).strip()
        if start > 0:
            snip = "…" + snip
        if end < len(text):
            snip = snip + "…"
        return snip

    def copy_current_all(self) -> None:
        viewer = self._active_viewer()
        if viewer is not None:
            viewer.copy_all()
            self.status_var.set("Copied entire current document/rule to clipboard.")
        elif self.current_diagram_path:
            self.root.clipboard_clear()
            self.root.clipboard_append(str(self.current_diagram_path))
            self.status_var.set("Copied diagram path to clipboard.")

    def open_current_file(self) -> None:
        if self.current_file_path:
            open_with_os(self.current_file_path)
        else:
            open_with_os(REPO_ROOT)

    def open_current_diagram(self) -> None:
        if self.current_diagram_path:
            open_with_os(self.current_diagram_path)


def main() -> None:
    root = tk.Tk()
    DocsHubApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
