"""Multi-Agent-Notebook Mission Control — Full-size Fixed-Pane Windows GUI with unified rich item-by-item detail tables, wrapped multi-line status bars, dedicated scrollbars, 12-hour AM/PM clock, Completed vs. Incomplete task tracking, and Force Scan controls across all 9 watchers."""

from __future__ import annotations

import datetime
import json
import os
import re
import subprocess
import sys
import threading
import tkinter as tk
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import ttk

GUI_DIR = Path(__file__).resolve().parent
REPO_ROOT = GUI_DIR.parent.parent
SCRIPTS_DIR = REPO_ROOT / "engine" / "scripts"
STATE_DIR = REPO_ROOT / "engine" / "state"
EVENTS_FILE = REPO_ROOT / ".agents_live" / "events.jsonl"
AGENT_QUEUE_FILE = REPO_ROOT / ".agents_live" / "pending_agent_tasks.jsonl"
TASK_HISTORY_FILE = STATE_DIR / "watcher_task_history.jsonl"
HOME_DIR = Path.home()
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

WATCHERS: list[dict] = [
    {
        "title": "GitHub Auto-Push",
        "icon": "🚀",
        "script": "watch_github_autopush.py",
        "daemon_args": [],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_github_autopush.py"), "--once"],
        "desc": "Auto-commits, rebases, and pushes every tracked/non-ignored repo edit to origin/main.",
        "log": HOME_DIR / "github_autopush_watcher.log",
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Status", 66, False, "center"),
            ("solver", "Fix By", 80, False, "center"),
            ("item", "Commit / Action", 195, True, "w"),
            ("detail", "Details / Summary", 165, True, "w"),
            ("ts", "Time (12h)", 142, False, "w"),
        ),
    },
    {
        "title": "Universal Rules & Chat Sync",
        "icon": "📜",
        "script": "watch_universal_rules.py",
        "daemon_args": [],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_universal_rules.py"), "--once"],
        "desc": "Keeps universal_rules.md, subject rules, and chat/chatLog.md synced across agents.",
        "log": HOME_DIR / "universal_rules_watcher.log",
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Status", 66, False, "center"),
            ("solver", "Fix By", 80, False, "center"),
            ("item", "Sync Action", 195, True, "w"),
            ("detail", "Details", 165, True, "w"),
            ("ts", "Time (12h)", 142, False, "w"),
        ),
    },
    {
        "title": "Standards & Sheet <-> Drive Sync",
        "icon": "📊",
        "script": "watch_sheet_standards.py",
        "daemon_args": ["--watch"],
        "once_cmd": [
            "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
            f"$env:AGY_ACCOUNT='kawserreading@gmail.com'; python \"{SCRIPTS_DIR / 'watch_sheet_standards.py'}\" --once; & \"{SCRIPTS_DIR / 'run_html_deck_sync.ps1'}\" -Once",
        ],
        "desc": "Tracks Doc/Slide standard SHA256 hashes, Doc <-> HTML Deck parity, Rule 159.4 previews, and Master Sheet <-> Drive sync.",
        "log": REPO_ROOT / "documentation" / "standards-sync-status.md",
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Track", 68, False, "center"),
            ("solver", "Fix By", 82, False, "center"),
            ("item", "Component / Alert", 205, True, "w"),
            ("detail", "SHA8 / Status Detail", 155, True, "w"),
            ("ts", "Scanned At (12h)", 142, False, "w"),
        ),
    },
    {
        "title": "Multi-Agent Live Activity",
        "icon": "⚡",
        "script": "watch_agent_activity.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_agent_activity.py"), "inbox", "--agent", "user"],
        "desc": "Records file additions, edits, and commits into .agents_live/events.jsonl & FEED.md.",
        "log": REPO_ROOT / ".agents_live" / "FEED.md",
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Kind", 68, False, "center"),
            ("solver", "Fix By", 74, False, "center"),
            ("item", "File / Commit / Event", 240, True, "w"),
            ("detail", "Agent", 95, False, "w"),
            ("ts", "Time (12h)", 142, False, "w"),
        ),
    },
    {
        "title": "Documentation Reference Sync",
        "icon": "📖",
        "script": "watch_documentation.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_documentation.py")],
        "desc": "Regenerates documentation/reference/ pages whenever repo files or scripts change.",
        "log": REPO_ROOT / "documentation" / "reference" / "INDEX.md",
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Status", 66, False, "center"),
            ("solver", "Fix By", 76, False, "center"),
            ("item", "Reference Page", 220, True, "w"),
            ("detail", "Size", 88, False, "w"),
            ("ts", "Updated At (12h)", 142, False, "w"),
        ),
    },
    {
        "title": "Architecture Diagram Watcher",
        "icon": "🏗️",
        "script": "watch_architecture.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_architecture.py"), "--once"],
        "desc": "Redraws architecture/architecture image/*.png and flags missing folders/scripts.",
        "log": EVENTS_FILE,
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Status", 68, False, "center"),
            ("solver", "Fix By", 80, False, "center"),
            ("item", "Diagram / Notice", 220, True, "w"),
            ("detail", "Size / Info", 120, True, "w"),
            ("ts", "Updated At (12h)", 142, False, "w"),
        ),
    },
    {
        "title": "Rules Compliance Gate",
        "icon": "🛡️",
        "script": "watch_rules_gate.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_rules_gate.py"), "--once"],
        "desc": "Tracks rule hashes and verifies notes/decks against mandatory rules before publish.",
        "log": EVENTS_FILE,
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Status", 68, False, "center"),
            ("solver", "Fix By", 80, False, "center"),
            ("item", "Rule File / Gate Check", 220, True, "w"),
            ("detail", "Details", 120, True, "w"),
            ("ts", "Modified / Checked (12h)", 145, False, "w"),
        ),
    },
    {
        "title": "Diagram Store & Overlap Check",
        "icon": "🎨",
        "script": "watch_diagrams.py",
        "daemon_args": ["--watch"],
        "once_cmd": [sys.executable, str(SCRIPTS_DIR / "watch_diagrams.py"), "--once"],
        "desc": "Syncs diagram icon store and checks rendered diagrams for text/box overlaps.",
        "log": EVENTS_FILE,
        "cols": (
            ("ord", "#", 28, False, "center"),
            ("status", "Status", 68, False, "center"),
            ("solver", "Fix By", 80, False, "center"),
            ("item", "Style Asset / Check", 220, True, "w"),
            ("detail", "Size / Info", 120, True, "w"),
            ("ts", "Updated At (12h)", 142, False, "w"),
        ),
    },
]

PDF_WATCHER_TITLE = "PDF Book Library Watcher"
PDF_WATCHER_SCRIPT = "watch_pdf_library.py"

SUBJECT_SUBSECTIONS: dict[str, list[str]] = {
    "All": ["All"],
    "Artificial Intelligence": [
        "All",
        "Agentic AI",
        "Agentic AI / Claude Code",
        "Agentic AI / Loop Engineering",
        "Agentic AI / GraphRAG",
        "Agentic AI / RAG & Retrieval",
        "Agentic AI / Domain-Driven Design",
        "Agentic AI / Skills",
        "Agentic AI / Browser Automation",
        "Agentic AI / Harness Engineering",
        "Agentic AI / Voice & Multimodal",
        "Generative AI",
        "AI Engineering",
    ],
    "Development": [
        "All",
        "Science of Backend Engineering",
        "Backend Communication Patterns",
        "Backend Execution Patterns",
        "Backend Protocols",
        "Contracts",
        "Operating Systems",
        "Networking",
        "Databases",
        "Security & IAM",
        "Cybersecurity",
        "Software Architecture & Principles",
        "System Requirements & SLA",
        "Application Frameworks",
        "Testing & Load Testing",
        "SDLC",
        "CI/CD & Deployment",
        "DevOps & SRE",
        "Cloud Computing, Docker & Kubernetes",
        "High-Level Design",
        "SEO & AEO",
    ],
    "Coding": [
        "All",
        "DSA",
        "Languages",
        "Problem Solving",
    ],
}


ROOT_DRIVE_PREFIX: dict[str, list[str]] = {
    "3.AGENTIC AI/.BOOKS": ["My Drive", "3.AGENTIC AI", ".BOOKS"],
    "SEO AEO": ["My Drive", "3.BOOKS", "SEO AEO"],
    "2.FRAMEWORKS & LIBRARY": ["My Drive", "1.SYS ARCH or DESIGN", "3.BOOKS", "2.FRAMEWORKS & LIBRARY"],
}


def _strip_count_label(label: str) -> str:
    """Strip trailing ' (N)' count suffix from dropdown display text."""
    return re.sub(r"\s*\(\d+\)\s*$", "", str(label or "")).strip() or "All"


def _build_drive_dir_display(root_label: str, rel_dir: str) -> str:
    """Return the last 4-5 Google Drive directory levels for a tracked PDF book."""
    base = list(ROOT_DRIVE_PREFIX.get(root_label, ["My Drive", root_label or "Books"]))
    rel = str(rel_dir or "").strip().strip("/\\")
    if rel and rel != "/":
        base.extend([p.strip() for p in rel.replace("\\", "/").split("/") if p.strip()])
    tail = base[-5:]
    prefix = "… / " if len(base) > 5 else ""
    return prefix + " / ".join(tail)


def _infer_book_subject_subsection(nb: dict) -> tuple[str, str]:
    """Return (subject, subsection) for any tracked PDF book entry."""
    subj = str(nb.get("subject") or "").strip()
    sub = str(nb.get("subsection") or "").strip()
    cat = str(nb.get("category") or nb.get("top_category") or "").strip()
    folder = str(nb.get("folder") or nb.get("rel_dir") or "").strip()
    root_lbl = str(nb.get("root_label") or "").strip()
    title = str(nb.get("title") or nb.get("name") or "").strip()

    if not subj:
        low_all = f"{root_lbl} {cat} {folder} {title}".lower()
        if root_lbl in ("SEO AEO", "2.FRAMEWORKS & LIBRARY") or any(k in low_all for k in ("seo", "aeo", "framework", "django", "laravel", "flask", "spring", "fluent web", "backend", "system design", "hld")):
            subj = "Development"
        elif any(k in low_all for k in ("dsa", "leetcode", "coding")):
            subj = "Coding"
        else:
            subj = "Artificial Intelligence"

    if not sub:
        if cat:
            sub = cat
        elif subj == "Development":
            low_f = f"{root_lbl} {folder} {title}".lower()
            if "seo" in low_f or "answer engine" in low_f:
                sub = "SEO & AEO"
            else:
                sub = "Application Frameworks"
        elif subj == "Artificial Intelligence":
            fl = folder.lower()
            if "claude" in fl:
                sub = "Agentic AI / Claude Code"
            elif "mcp" in fl:
                sub = "Agentic AI / MCP"
            elif "eval" in fl:
                sub = "Agentic AI / Evals"
            elif "loop" in fl:
                sub = "Agentic AI / Loop Engineering"
            elif "skill" in fl:
                sub = "Agentic AI / Skills"
            elif "automation" in fl:
                sub = "Agentic AI / Browser Automation"
            elif "rag" in fl:
                sub = "Agentic AI / RAG & Retrieval"
            elif "generative" in fl or "llm" in fl:
                sub = "Generative AI"
            elif "ai engineering" in fl or "context" in fl or "prompt" in fl:
                sub = "AI Engineering"
            else:
                sub = "Agentic AI"
        else:
            sub = "General"
    return subj, sub
ALL_WATCHER_TITLES = [PDF_WATCHER_TITLE] + [w["title"] for w in WATCHERS]
TITLE_TO_CFG = {w["title"]: w for w in WATCHERS}

WATCHER_JOBS: list[dict] = [
    {
        "title": PDF_WATCHER_TITLE,
        "script": PDF_WATCHER_SCRIPT,
        "tasks": [
            "1. [Script Auto] Poll kawserrabbi3@gmail.com → 3.AGENTIC AI/.BOOKS every 5 minutes (PDF-only, keyed by immutable Drive File ID).",
            "2. [Script Auto] Recursively scan all subfolders while skipping non-PDF files and companion code folders.",
            "3. [Script Auto] Detect ADDED, RENAMED, MOVED, MODIFIED, and DELETED PDFs using exact Google Drive upload time (createdTime).",
            "4. [Script Auto] Record Prev → Now counts (+New, -Deleted, Renamed) into engine/state/pdf_library_snapshot.json and pdf_library_status.md.",
            "5. [Script Auto] Append every PDF change event into engine/state/pdf_library_events.jsonl and .agents_live/events.jsonl.",
            "6. [Script Auto] Never auto-delete, rename, or restore any Google Drive PDF (Rule 135 safety lock).",
            "7. [Needs AI] Read inside title/copyright pages of newly added PDFs to extract verified Main Title, Author, Publisher & Pages (Rule 162).",
            "8. [Needs AI] Append verified new books to the Artificial Intelligence Index 2027 'Source Links' tab in exact Drive upload order (turns ✅ Job badge GREEN).",
        ],
    },
    {
        "title": "GitHub Auto-Push",
        "script": "watch_github_autopush.py",
        "tasks": [
            "1. [Script Auto] Continuously monitor the local repository working tree for added, modified, or deleted files.",
            "2. [Script Auto] Wait until edits settle so half-written files are never committed mid-edit.",
            "3. [Script Auto] Strictly respect .gitignore (never stage or push Ingestion/Random/ or .agents_live/).",
            "4. [Script Auto] Auto-stage and auto-commit all tracked/non-ignored changes with descriptive commit messages.",
            "5. [Script Auto] Pull remote changes from origin/main every 60 seconds using git pull --rebase --autostash.",
            "6. [Script Auto] Push committed changes to origin/main cleanly so 0 dirty files and ↑0 ↓0 remain (turns ✅ Job badge GREEN).",
            "7. [Needs AI] Resolve real Git merge conflicts if two agents edit the exact same lines simultaneously.",
        ],
    },
    {
        "title": "Universal Rules & Chat Sync",
        "script": "watch_universal_rules.py",
        "tasks": [
            "1. [Script Auto] Monitor rules/universal_rules.md, rules/rules-system_design.md, rules/rules-artificial_intelligence.md, and chat/chatLog.md.",
            "2. [Script Auto] Wait 10 quiet seconds after any edit before syncing.",
            "3. [Script Auto] Stage and commit ONLY the rules and chat log files (never touches unrelated files).",
            "4. [Script Auto] Pull/rebase remote rule & chat updates from origin/main every 5 minutes.",
            "5. [Script Auto] Push rule & chat commits to origin/main and log clean recovery into universal_rules_watcher.log (turns ✅ Job badge GREEN).",
            "6. [Needs AI] Resolve conflicting edits if two agents modify the exact same rule number at the same time.",
        ],
    },
    {
        "title": "Standards & Sheet <-> Drive Sync",
        "script": "watch_sheet_standards.py",
        "tasks": [
            "1. [Script Auto] Compute SHA256/SHA8 fingerprints for all Doc & Slide gold-standard files every 60 seconds.",
            "2. [Script Auto] Update engine/state/note_standards_ledger.json and documentation/standards-sync-status.md.",
            "3. [Script Auto] Export the live System Design Master Sheet (.xlsx) and flag any older notes as Needs Update.",
            "4. [Script Auto] Rebuild _SearchIndex whenever topics are added, renamed, or removed.",
            "5. [Script Auto] Recount section banner labels (▸ ... · N topics) whenever row counts drift.",
            "6. [Script Auto] Log non-deletion metadata changes (Note Type, Status, Standards Sync) into engine/state/sheet_memory.md.",
            "7. [Script Auto] Detect Sheet ↔ Drive deletions without ever auto-deleting or auto-restoring (Rule 135), writing alerts to sheet_drive_sync_alerts.md.",
            "8. [Needs AI] Run authenticated live OAuth Sheet scan if background pythonw lacks Antigravity credentials (turns Sheet Live Read = YES).",
            "9. [Needs AI] Review and resolve Sheet ↔ Drive deletion approval alerts with the user (Rule 135 & Rule 136 .trash quarantine).",
            "10. [Needs AI] Upgrade any notes/decks flagged Needs Update to match the current active standard.",
            "11. [Script Auto] Compare paired Google Doc vs. Interactive HTML Deck modifiedTime, local <-> Drive HTML sync, and Rule 159.4 top previews (run_html_deck_sync.ps1).",
            "12. [Needs AI] Update any HTML deck flagged Deck Outdated whenever its paired Google Doc changed more recently, then refresh Slide 1 preview.",
        ],
    },
    {
        "title": "Multi-Agent Live Activity",
        "script": "watch_agent_activity.py",
        "tasks": [
            "1. [Script Auto] Watch the repository continuously for file additions, edits, and Git commits.",
            "2. [Script Auto] Append structured event records (timestamp, kind, file/commit, agent) to .agents_live/events.jsonl.",
            "3. [Script Auto] Regenerate human-readable .agents_live/FEED.md so Claude Code and Antigravity see live changes via PreInvocation hooks (Rule 117).",
            "4. [Script Auto] Keep .agents_live/ strictly local (gitignored, never pushed to public GitHub).",
            "5. [Script Auto] Serve Mission Control's Live Activity Feed and Completed Tasks timeline (turns ✅ Job badge GREEN while running).",
        ],
    },
    {
        "title": "Documentation Reference Sync",
        "script": "watch_documentation.py",
        "tasks": [
            "1. [Script Auto] Monitor every repository folder, script, and documentation file for additions or edits.",
            "2. [Script Auto] Parse Python script docstrings and documentation/descriptions.json rules.",
            "3. [Script Auto] Automatically regenerate documentation/reference/INDEX.md and files-*.md catalog pages.",
            "4. [Script Auto] Verify zero scripts are left without a description (turns ✅ Job badge GREEN when 0 dirty .py files await refresh).",
            "5. [Needs AI] Add a docstring to a new script or add a new file-type rule in documentation/descriptions.json if flagged.",
        ],
    },
    {
        "title": "Architecture Diagram Watcher",
        "script": "watch_architecture.py",
        "tasks": [
            "1. [Script Auto] Monitor repository top-level folders, scripts, and rule categories for structural changes.",
            "2. [Script Auto] Automatically redraw PNG diagrams in architecture/architecture image/ (folder_structure, script_categories, rule_categories, etc.).",
            "3. [Script Auto] Audit README.md and architecture/*.md to detect any newly added folders or scripts missing from documentation.",
            "4. [Script Auto] Emit an alert into .agents_live/events.jsonl if documentation prose needs updating.",
            "5. [Needs AI] Update human-written descriptions in README.md or architecture/*.md when a new folder or script category is flagged.",
        ],
    },
    {
        "title": "Rules Compliance Gate",
        "script": "watch_rules_gate.py",
        "tasks": [
            "1. [Script Auto] Watch all rules/*.md files and track active rule hashes and total rule count.",
            "2. [Script Auto] Provide automated compliance checks (watch_rules_gate.py check NOTE.docx --type ...) before publishing (Rule 110).",
            "3. [Script Auto] Detect newly added universal rules that need automated gate checks.",
            "4. [Script Auto] Log gate PASS/FAIL verdicts to .agents_live/events.jsonl (turns ✅ Job badge GREEN when 0 failures exist).",
            "5. [Needs AI] Fix any failed Cold-Read Fresher Audit, missing inline definition, or rule violation inside a note or HTML deck.",
        ],
    },
    {
        "title": "Diagram Store & Overlap Check",
        "script": "watch_diagrams.py",
        "tasks": [
            "1. [Script Auto] Watch engine/diagram_style/ assets and keep the diagram icon store synchronized.",
            "2. [Script Auto] Scan rendered diagram outputs mathematically for text/box bounding-box overlaps.",
            "3. [Script Auto] Log overlap defects or clean verification results into .agents_live/events.jsonl (turns ✅ Job badge GREEN when 0 overlaps exist).",
            "4. [Needs AI] Adjust SVG/diagram layout coordinates, spacing, or typography when a visual overlap defect is detected.",
        ],
    },
]
JOB_BY_TITLE = {j["title"]: j for j in WATCHER_JOBS}

TONE_COLORS = {
    "ok": ("#ECFDF5", "#059669", "#065F46"),
    "info": ("#EFF6FF", "#2563EB", "#1E3A8A"),
    "warn": ("#FFFBEB", "#D97706", "#92400E"),
    "err": ("#FEF2F2", "#DC2626", "#991B1B"),
    "idle": ("#F1F5F9", "#94A3B8", "#475569"),
}


# ── Strict 12-Hour AM/PM Clock Helpers ─────────────────────────────────────
def _now_12h_full() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")


def _now_12h_time() -> str:
    return datetime.datetime.now().strftime("%I:%M:%S %p")


def _to_12h(raw: str, time_only: bool = False) -> str:
    s = str(raw or "").strip()
    if not s or s == "—":
        return "—"
    if re.search(r"\b(AM|PM)\b", s, re.I):
        if time_only:
            m = re.search(r"(\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM))", s, re.I)
            return m.group(1).upper() if m else s
        return s
    fmts = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%H:%M:%S", "%H:%M")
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
    s = str(ts_str or "").strip()
    for fmt in ("%Y-%m-%d %I:%M:%S %p", "%Y-%m-%d %I:%M %p", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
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


def _fmt_size(path: Path) -> str:
    try:
        sz = path.stat().st_size
        if sz >= 1024 * 1024:
            return f"{sz / (1024 * 1024):.1f} MB"
        if sz >= 1024:
            return f"{sz / 1024:.1f} KB"
        return f"{sz} B"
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
        return [ln.rstrip() for ln in chunk.splitlines() if ln.strip()][-count:]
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
        rec = {"ts": _now_12h_full(), "watcher": watcher, "status": status, "task": _short(summary, 180)}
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


def _short(text: str, limit: int = 120) -> str:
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


def _parse_log_ts_and_body(line: str) -> tuple[str, str]:
    m = re.match(r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+(.*)$", line.strip())
    if m:
        return _to_12h(m.group(1)), m.group(2).strip()
    return ("", line.strip())


def _format_log_line_12h(line: str) -> str:
    ts, body = _parse_log_ts_and_body(line)
    return f"Last event ({_to_12h(ts, time_only=True)}): {body}" if ts else line


def query_git_status() -> dict:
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


def query_pdf_library_details() -> dict:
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
        return {"summary": f"Not scanned yet ({acct} → {label}) — click Force Scan", "tone": "warn", "recent_added": [], "count": 0, "prev_count": 0, "added": 0}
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
        recent_by_id = {str(nb.get("id") or ""): nb for nb in recent_added if nb.get("id")}
        raw_books = d.get("books") or {}
        all_books: list[dict] = []
        seen_ids: set[str] = set()
        # 1. Include all recent_added first (preserving newest-upload order & rich status)
        for nb in recent_added:
            bid = str(nb.get("id") or "")
            raw = raw_books.get(bid, {}) if isinstance(raw_books, dict) else {}
            merged = dict(nb)
            r_lbl = str(merged.get("root_label") or raw.get("root_label") or ("SEO AEO" if "seo" in str(merged.get("category", "")).lower() else "3.AGENTIC AI/.BOOKS"))
            rel_d = str(raw.get("rel_dir") if raw else (merged.get("folder") or ""))
            if rel_d == "/":
                rel_d = ""
            merged["root_label"] = r_lbl
            merged["rel_dir"] = rel_d
            merged["drive_dir"] = _build_drive_dir_display(r_lbl, rel_d)
            b_subj, b_sub = _infer_book_subject_subsection(merged)
            merged["subject"] = b_subj
            merged["subsection"] = b_sub
            all_books.append(merged)
            if bid:
                seen_ids.add(bid)
        # 2. Include every remaining tracked PDF from snapshot["books"] so ALL 142 books are visible & counted!
        if isinstance(raw_books, dict):
            for bid, raw in raw_books.items():
                if bid in seen_ids:
                    continue
                r_lbl = str(raw.get("root_label") or "3.AGENTIC AI/.BOOKS")
                rel_d = str(raw.get("rel_dir") or "")
                clean_title = re.sub(r"\.pdf$", "", str(raw.get("name") or ""), flags=re.I).replace("_", " ").strip()
                item = {
                    "id": bid,
                    "title": clean_title or str(raw.get("name") or "—"),
                    "author": "—",
                    "root_label": r_lbl,
                    "rel_dir": rel_d,
                    "folder": rel_d or "/",
                    "drive_dir": _build_drive_dir_display(r_lbl, rel_d),
                    "subject": raw.get("subject") or "",
                    "subsection": raw.get("subsection") or "",
                    "in_sheet": True,
                    "note_sync_status": "✓ Tracked",
                    "html_sync_status": "—",
                    "drive_added_at": str(raw.get("createdTime") or raw.get("modifiedTime") or ""),
                    "synced_at": ts,
                }
                b_subj, b_sub = _infer_book_subject_subsection(item)
                item["subject"] = b_subj
                item["subsection"] = b_sub
                all_books.append(item)

        # Clean 3-line aligned summary with explicit Previous & Latest scan date/time (12h AM/PM)
        subj_totals: dict[str, int] = {}
        for b in all_books:
            subj_totals[b["subject"]] = subj_totals.get(b["subject"], 0) + 1
        subj_str = " · ".join(f"{k}: {v}" for k, v in sorted(subj_totals.items()))
        prev_ts_raw = str(d.get("prev_scan_at") or chg.get("at") or "")
        prev_ts = _to_12h(prev_ts_raw) if prev_ts_raw else "Initial baseline"
        summary = (
            f"Previous scan ({prev_ts}):  {prev_cnt} PDFs\n"
            f"Latest scan   ({ts}):  {len(all_books)} PDFs   ({subj_str})\n"
            f"Changes:  +{added} New · -{deleted} Deleted · {renamed} Renamed"
        )
        return {
            "summary": summary, "tone": "ok", "recent_added": recent_added, "all_books": all_books,
            "count": len(all_books), "prev_count": prev_cnt, "added": added,
            "updated_at": ts, "acct": acct, "label": label,
        }
    except Exception:
        return {"summary": f"PDF snapshot readable ({acct} → {label})", "tone": "info", "recent_added": [], "count": 0, "prev_count": 0, "added": 0}


def query_watcher_cards_data(git_info: dict, events: list[dict]) -> dict[str, dict]:
    """Return BOTH wrapped status bar text AND detailed item-by-item table rows for every Python watcher."""
    out: dict[str, dict] = {}

    # 1. GitHub Auto-Push
    gh_lines = _tail_lines(HOME_DIR / "github_autopush_watcher.log", count=25, max_bytes=32768)
    gh_rows: list[tuple[str, tuple]] = []
    for idx, ln in enumerate(gh_lines, 1):
        ts, body = _parse_log_ts_and_body(ln)
        low = body.lower()
        if low.startswith("pushed:"):
            st, solver, tag, item, det = "PUSHED", "✓ Done", "ok", body[7:].strip(), "Synced to origin/main"
        elif low.startswith("commit "):
            st, solver, tag, item, det = "COMMIT", "✓ Done", "normal", body.split("|")[0].strip(), (body.split("|", 1)[1].strip() if "|" in body else "")
        elif any(k in low for k in ("fail", "error", "conflict")):
            solver = "🤖 Needs AI" if "conflict" in low and "cannot rebase" not in low else "⚙ Auto-Fix"
            st, tag, item, det = "FAILED", "err", body[:70], body[70:160]
        else:
            st, solver, tag, item, det = "INFO", "✓ Auto", "normal", body[:75], ""
        gh_rows.append((tag, (idx, st, solver, _short(item, 68), _short(det, 58), ts or "—")))
    dirty_n = len(git_info.get("dirty", []))
    last_gh = _format_log_line_12h(gh_lines[-1]) if gh_lines else "No autopush activity yet"
    gh_tone = "err" if gh_lines and any(k in gh_lines[-1].lower() for k in ("fail", "error", "conflict")) else ("warn" if dirty_n else "ok")
    out["watch_github_autopush.py"] = {
        "summary": f"Branch: {git_info['branch']}  ·  Dirty files: {dirty_n}  ·  ↑{git_info['ahead']} ahead · ↓{git_info['behind']} behind\n{_short(last_gh, 130)}",
        "tone": gh_tone,
        "hdr": f"Recent Auto-Push History ({len(gh_rows)} events · Oldest → Latest at Bottom)",
        "rows": gh_rows,
    }

    # 2. Universal Rules & Chat Sync
    ur_lines = _tail_lines(HOME_DIR / "universal_rules_watcher.log", count=25, max_bytes=32768)
    ur_rows: list[tuple[str, tuple]] = []
    for idx, ln in enumerate(ur_lines, 1):
        ts, body = _parse_log_ts_and_body(ln)
        low = body.lower()
        if low.startswith("pushed:") or low.startswith("synced:"):
            st, solver, tag, item, det = "SYNCED", "✓ Done", "ok", body.split(":", 1)[1].strip(), "Rules & chatLog synced"
        elif any(k in low for k in ("fail", "error", "conflict")):
            st, solver, tag, item, det = "FAILED", "⚙ Auto-Fix", "err", body[:65], body[65:155]
        elif low.startswith("commit "):
            st, solver, tag, item, det = "COMMIT", "✓ Done", "normal", body.split("|")[0].strip(), (body.split("|", 1)[1].strip() if "|" in body else "")
        else:
            st, solver, tag, item, det = "INFO", "✓ Auto", "normal", body[:75], ""
        ur_rows.append((tag, (idx, st, solver, _short(item, 68), _short(det, 58), ts or "—")))
    last_ur = _format_log_line_12h(ur_lines[-1]) if ur_lines else "Waiting for rules/*.md or chat/chatLog.md edits"
    ur_tone = "err" if ur_lines and any(k in ur_lines[-1].lower() for k in ("fail", "error", "conflict")) else "ok"
    out["watch_universal_rules.py"] = {
        "summary": f"Watching: rules/universal_rules.md · rules/rules-*.md · chat/chatLog.md\n{_short(last_ur, 130)}",
        "tone": ur_tone,
        "hdr": f"Rules & Chat Sync History ({len(ur_rows)} events · Oldest → Latest at Bottom)",
        "rows": ur_rows,
    }

    # 3. Standards & Sheet <-> Drive Sync
    std_rows: list[tuple[str, tuple]] = []
    std_md = REPO_ROOT / "documentation" / "standards-sync-status.md"
    ledger_p = STATE_DIR / "note_standards_ledger.json"
    alerts_md = STATE_DIR / "sheet_drive_sync_alerts.md"
    live_read = True
    doc_h = slide_h = "—"
    last_scan_12 = _fmt_mtime(ledger_p) if ledger_p.exists() else "—"
    if std_md.exists():
        txt = std_md.read_text(encoding="utf-8-sig", errors="replace")
        live_read = "Sheet Live Read:** `False`" not in txt
        m_doc = re.search(r"Doc Hash:\*\*\s*`([^`]+)`", txt)
        m_sld = re.search(r"Slide Hash:\*\*\s*`([^`]+)`", txt)
        m_scn = re.search(r"Last Scan:\*\*\s*`([^`]+)`", txt)
        if m_doc:
            doc_h = m_doc.group(1)
        if m_sld:
            slide_h = m_sld.group(1)
        if m_scn:
            last_scan_12 = _to_12h(m_scn.group(1))
        for m in re.finditer(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*`([^`]+)`\s*\|\s*`([0-9a-f]{6,12})`\s*\|$", txt, re.M):
            std_rows.append(("normal", (len(std_rows) + 1, m.group(1).strip(), "✓ Auto", m.group(2).strip(), f"SHA8: {m.group(4)} ({m.group(3)})", last_scan_12)))
    if alerts_md.exists():
        atxt = alerts_md.read_text(encoding="utf-8-sig", errors="replace")
        al_cnt = len(re.findall(r"\[APPROVAL NEEDED[^\]]*\]", atxt))
        if al_cnt:
            std_rows.append(("warn", (len(std_rows) + 1, "ALERT", "🤖 Needs AI", f"{al_cnt} Sheet <-> Drive deletion approval alert(s)", "Rule 135 — ask user/AI to review", _fmt_mtime(alerts_md))))
    if not live_read:
        std_rows.append(("err", (len(std_rows) + 1, "OFFLINE", "🤖 Needs AI", "Sheet Live Read = False (background token missing)", "Run live OAuth scan via Agent", last_scan_12)))
    deck_snap_path = STATE_DIR / "html_deck_sync_snapshot.json"
    deck_summary = ""
    if deck_snap_path.exists():
        try:
            ds = json.loads(deck_snap_path.read_text(encoding="utf-8-sig"))
            for pr in ds.get("pairs", []):
                par = str(pr.get("parity_status") or "—")
                slv = str(pr.get("solver") or "✓ Done")
                dsync = str(pr.get("drive_sync") or "—")
                tprev = str(pr.get("top_preview") or "—")
                tag = "ok" if par.startswith("✓") and dsync.startswith("✓") and tprev.startswith("✓") else ("warn" if "⚙" in slv else "err")
                std_rows.append((tag, (len(std_rows) + 1, f"HTML {par}", slv, f"{pr.get('code', '')} — {pr.get('title', '')}", f"Drive: {dsync} · {tprev}", f"Doc: {_short(pr.get('doc_modified', '—'), 19)}")))
            deck_summary = f"  ·  HTML Decks: {ds.get('synced_count', 0)}/{ds.get('total_pairs', 0)} Synced ({ds.get('outdated_count', 0)} Outdated)"
        except Exception:
            deck_summary = ""
    out["watch_sheet_standards.py"] = {
        "summary": f"Doc Hash: {doc_h}  ·  Slide Hash: {slide_h}  ·  Sheet Live Read: {'YES ✓' if live_read else 'OFFLINE ⚠ (Needs AI OAuth)'}{deck_summary}\nLast scan: {last_scan_12}",
        "tone": "ok" if (live_read and "0 Outdated" in deck_summary) else "warn",
        "hdr": f"Tracked Standards, Sheet Alerts & HTML Deck Parity ({len(std_rows)} items)",
        "rows": std_rows,
    }

    # 4. Multi-Agent Live Activity
    act_rows: list[tuple[str, tuple]] = []
    for idx, ev in enumerate(events[-25:], 1):
        kind = str(ev.get("kind") or "event").upper()
        what = str(ev.get("what") or "")
        who = str(ev.get("agent") or "auto")
        ts = _event_ts_full(ev)
        tag = "ok" if kind == "COMMIT" else "normal"
        solver = "🤖 Agent" if kind == "AGENT_TASK" else "✓ Auto"
        act_rows.append((tag, (idx, kind, solver, _short(what, 72), who, ts)))
    last_act = _fmt_event(events[-1]) if events else "No live events recorded yet"
    out["watch_agent_activity.py"] = {
        "summary": f"Total recent events loaded: {len(events)}  ·  Tracking file edits, commits & agent messages\nLatest: {_short(last_act, 125)}",
        "tone": "ok" if events else "idle",
        "hdr": f"Recent Live Activity Events ({len(act_rows)} · Oldest → Latest at Bottom)",
        "rows": act_rows,
    }

    # 5. Documentation Reference Sync
    doc_dir = REPO_ROOT / "documentation" / "reference"
    doc_files = sorted([p for p in doc_dir.iterdir() if p.is_file()], key=lambda p: p.stat().st_mtime) if doc_dir.exists() else []
    doc_rows = [("normal", (idx, "SYNCED", "✓ Auto", p.name, _fmt_size(p), _fmt_mtime(p))) for idx, p in enumerate(doc_files, 1)]
    newest_doc = doc_files[-1] if doc_files else None
    out["watch_documentation.py"] = {
        "summary": f"Generated Reference Pages: {len(doc_files)} file(s) in documentation/reference/\nLast updated: {newest_doc.name + ' at ' + _fmt_mtime(newest_doc) if newest_doc else '—'}",
        "tone": "ok" if doc_files else "idle",
        "hdr": f"Generated Reference Pages ({len(doc_rows)} · Oldest → Most Recent at Bottom)",
        "rows": doc_rows,
    }

    # 6. Architecture Diagram Watcher
    arch_dir = REPO_ROOT / "architecture" / "architecture image"
    arch_files = sorted([p for p in arch_dir.iterdir() if p.is_file()], key=lambda p: p.stat().st_mtime) if arch_dir.exists() else []
    arch_rows: list[tuple[str, tuple]] = [("normal", (idx, "RENDERED", "✓ Auto", p.name, _fmt_size(p), _fmt_mtime(p))) for idx, p in enumerate(arch_files, 1)]
    for ev in events[-30:]:
        blob = json.dumps(ev, ensure_ascii=False).lower()
        if "architecture-watcher" in blob and ("please update" in blob or "missing" in blob):
            arch_rows.append(("warn", (len(arch_rows) + 1, "ALERT", "🤖 Needs AI", _short(str(ev.get("what") or ""), 65), "Needs README/doc wording edit", _event_ts_full(ev))))
    newest_arch = arch_files[-1] if arch_files else None
    out["watch_architecture.py"] = {
        "summary": f"Architecture Diagrams: {len(arch_files)} rendered image(s) in architecture/architecture image/\nLatest render: {newest_arch.name + ' at ' + _fmt_mtime(newest_arch) if newest_arch else '—'}",
        "tone": "ok" if arch_files else "info",
        "hdr": f"Architecture Diagrams & Alerts ({len(arch_rows)} items)",
        "rows": arch_rows,
    }

    # 7. Rules Compliance Gate
    rules_dir = REPO_ROOT / "rules"
    rule_files = sorted([p for p in rules_dir.glob("*.md")], key=lambda p: p.stat().st_mtime) if rules_dir.exists() else []
    rg_rows: list[tuple[str, tuple]] = [("normal", (idx, "TRACKED", "✓ Auto", f"rules/{p.name}", _fmt_size(p), _fmt_mtime(p))) for idx, p in enumerate(rule_files, 1)]
    for ev in events[-40:]:
        blob = json.dumps(ev, ensure_ascii=False).lower()
        if any(k in blob for k in ("rules-gate", "rules_gate", "gate pass", "gate fail")):
            is_fail = "fail" in blob
            rg_rows.append(("err" if is_fail else "ok", (len(rg_rows) + 1, "FAIL" if is_fail else "PASS", "🤖 Needs AI" if is_fail else "✓ Done", _short(str(ev.get("what") or ""), 65), "Rules Gate Audit", _event_ts_full(ev))))
    newest_rf = rule_files[-1] if rule_files else None
    out["watch_rules_gate.py"] = {
        "summary": f"Tracked Rule Files: {len(rule_files)}  ·  Enforces Rule 110 before every note/deck publish\nLatest rule edit: {newest_rf.name + ' at ' + _fmt_mtime(newest_rf) if newest_rf else '—'}",
        "tone": "ok" if rule_files else "info",
        "hdr": f"Tracked Rule Files & Gate Audits ({len(rg_rows)} items)",
        "rows": rg_rows,
    }

    # 8. Diagram Store & Overlap Check
    style_dir = REPO_ROOT / "engine" / "diagram_style"
    style_files = sorted([p for p in style_dir.iterdir() if p.is_file()], key=lambda p: p.stat().st_mtime) if style_dir.exists() else []
    dg_rows: list[tuple[str, tuple]] = [("normal", (idx, "ASSET", "✓ Auto", p.name, _fmt_size(p), _fmt_mtime(p))) for idx, p in enumerate(style_files[-15:], 1)]
    for ev in events[-40:]:
        blob = json.dumps(ev, ensure_ascii=False).lower()
        if any(k in blob for k in ("diagram-watcher", "overlap", "diagram_style")):
            is_err = any(k in blob for k in ("overlap", "defect", "fail"))
            dg_rows.append(("err" if is_err else "ok", (len(dg_rows) + 1, "ALERT" if is_err else "CHECKED", "🤖 Needs AI" if is_err else "✓ Done", _short(str(ev.get("what") or ""), 65), "Overlap / Store Check", _event_ts_full(ev))))
    newest_dg = style_files[-1] if style_files else None
    out["watch_diagrams.py"] = {
        "summary": f"Style Assets Tracked: {len(style_files)} in engine/diagram_style/  ·  Watches icon store & overlap checks\nLatest asset: {newest_dg.name + ' at ' + _fmt_mtime(newest_dg) if newest_dg else '—'}",
        "tone": "info",
        "hdr": f"Diagram Store Assets & Overlap Checks ({len(dg_rows)} items)",
        "rows": dg_rows,
    }

    return out


def query_task_audit(running: dict[str, list[int]], git_info: dict, events: list[dict], pdf_details: dict) -> dict:
    incomplete: list[dict] = []
    completed: list[dict] = []
    now_str = _now_12h_full()

    def add_inc(status: str, watcher: str, task: str, ts: str = "") -> None:
        low = task.lower()
        needs_ai = any(k in low for k in (
            "approval alert", "offline", "sheet live read = false", "wording update",
            "not yet added", "not yet integrated", "gate check failed", "overlap", "needs update",
        ))
        solver = "🤖 Needs AI" if needs_ai else "⚙ Auto-Fix"
        incomplete.append({"status": status, "solver": solver, "watcher": watcher, "task": _short(task, 145), "ts": _to_12h(ts) if ts else now_str})

    def add_done(watcher: str, task: str, ts: str) -> None:
        completed.append({"watcher": watcher, "task": _short(task, 145), "ts": _to_12h(ts) if ts else now_str})

    # 1. GitHub Auto-Push
    gh_title = "GitHub Auto-Push"
    dirty = git_info.get("dirty", [])
    ahead, behind = git_info.get("ahead", 0), git_info.get("behind", 0)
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
        if low.startswith("pushed:") or low.startswith("synced:"):
            last_ur_push_t = max(last_ur_push_t, t_val)
            add_done(ur_title, f"Synced rules/chat: {body.split(':', 1)[1].strip()}", ts)
        elif any(k in low for k in ("pull failed", "push failed", "error", "conflict")):
            last_ur_fail = (t_val, ts, body)
    if last_ur_fail and last_ur_fail[0] > last_ur_push_t:
        add_inc("FAILED", ur_title, f"Last rules/chat pull failed: {last_ur_fail[2]}", last_ur_fail[1])

    # 3. Events feed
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

    # 4. Documentation Reference Sync
    doc_index = REPO_ROOT / "documentation" / "reference" / "INDEX.md"
    if doc_index.exists():
        add_done("Documentation Reference Sync", "Reference index up to date (documentation/reference/INDEX.md)", _fmt_mtime(doc_index))
        dirty_scripts = [ln[3:] for ln in dirty if ln.strip().endswith(".py")]
        if dirty_scripts:
            add_inc("PENDING", "Documentation Reference Sync", f"Script edit pending reference doc refresh: {', '.join(dirty_scripts[:2])}")
    else:
        add_inc("PENDING", "Documentation Reference Sync", "documentation/reference/INDEX.md not generated yet")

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
    deck_snap_a = STATE_DIR / "html_deck_sync_snapshot.json"
    if deck_snap_a.exists():
        try:
            ds_a = json.loads(deck_snap_a.read_text(encoding="utf-8-sig"))
            for pr in ds_a.get("pairs", []):
                if str(pr.get("parity_status") or "").startswith("⚠"):
                    add_inc("PENDING", std_title, f"{pr.get('code')} HTML deck outdated (Doc modified {pr.get('doc_modified')} > Deck {pr.get('drive_modified') or pr.get('local_mtime')})", ds_a.get("updated_at") or now_str)
                elif str(pr.get("top_preview") or "").startswith("⚠"):
                    add_inc("PENDING", std_title, f"{pr.get('code')} missing Rule 159.4 top link/preview screenshot in Google Doc", ds_a.get("updated_at") or now_str)
                elif str(pr.get("drive_sync") or "").startswith("⚙"):
                    add_inc("PENDING", std_title, f"{pr.get('code')} local HTML differs from Google Drive copy — re-upload in place", ds_a.get("updated_at") or now_str)
                else:
                    add_done(std_title, f"✓ {pr.get('code')} Doc ↔ HTML Deck synced + Rule 159.4 preview verified", ds_a.get("updated_at") or now_str)
        except Exception:
            pass

    # 7. PDF Book Library Watcher (separate Book -> Note content items from watcher/system fixes!)
    book_note_pending: list[dict] = []
    if pdf_details.get("count", 0) > 0:
        pts = pdf_details.get("updated_at") or now_str
        add_done(
            PDF_WATCHER_TITLE,
            f"Scanned {pdf_details.get('label')}: Prev {pdf_details.get('prev_count')} → Now {pdf_details.get('count')} (+{pdf_details.get('added')} New)",
            pts,
        )
        unsynced_sheet = [nb for nb in pdf_details.get("recent_added", []) if nb.get("in_sheet") is False]
        if unsynced_sheet:
            sample_titles = ", ".join(nb.get("title", "?") for nb in unsynced_sheet[:3])
            add_inc(
                "PENDING",
                PDF_WATCHER_TITLE,
                f"{len(unsynced_sheet)} newly detected PDF(s) NOT yet added to Artificial Intelligence Index 2027 Source Links: {sample_titles}",
                pts,
            )
        missing_books = sorted(
            [
                nb for nb in pdf_details.get("recent_added", [])
                if nb.get("missing_from_notes") or nb.get("html_missing_from_notes")
            ],
            key=lambda x: str(x.get("createdTime") or x.get("drive_added_at") or ""),
            reverse=True,
        )
        for idx_bn, nb in enumerate(missing_books, 1):
            parts = []
            if nb.get("missing_from_notes"):
                parts.append(f"Note: {', '.join(nb['missing_from_notes'])}")
            if nb.get("html_missing_from_notes"):
                parts.append(f"HTML: {', '.join(nb['html_missing_from_notes'])}")
            st_lbl = " · ".join(parts)
            b_subj, b_sub = _infer_book_subject_subsection(nb)
            book_note_pending.append({
                "ord": idx_bn,
                "subject": b_subj,
                "subsection": b_sub,
                "title": nb.get("title", "—"),
                "author": nb.get("author", "—"),
                "category": nb.get("category") or nb.get("top_category") or b_sub,
                "missing": st_lbl,
                "drive_at": _to_12h(nb.get("drive_added_at") or ""),
            })
        for nb in pdf_details.get("recent_added", [])[:20]:
            tag_lbl = "[IN SHEET]" if nb.get("in_sheet", True) else "[NOT IN SHEET]"
            add_done(
                PDF_WATCHER_TITLE,
                f"{tag_lbl} {nb.get('title')} — {nb.get('author')}  [{nb.get('folder') or '/'}]",
                nb.get("drive_added_at") or nb.get("synced_at") or pts,
            )
    else:
        add_inc("PENDING", PDF_WATCHER_TITLE, "PDF Book Library not scanned yet — click Force Scan")

    # 8. Stopped Background Watchers
    for cfg in WATCHERS:
        if not running.get(cfg["script"]):
            add_inc("STOPPED", cfg["title"], f"Watcher daemon is STOPPED ({cfg['script']}) — click Start to resume")
    if not running.get(PDF_WATCHER_SCRIPT):
        add_inc("STOPPED", PDF_WATCHER_TITLE, "PDF Book Library Daemon is STOPPED — click Start to auto-poll every 5 min")

    # 9. Persistent Manual Runs (auto-clear older FAILED entries superseded by a newer success!)
    manual_recs = _read_manual_task_records(limit=50)
    latest_ok_key: dict[str, tuple] = {}
    for rec in manual_recs:
        wname = str(rec.get("watcher") or "Manual Action")
        if str(rec.get("status") or "DONE") != "FAILED":
            sk = _sort_key_ts(_to_12h(str(rec.get("ts") or "")))
            if wname not in latest_ok_key or sk > latest_ok_key[wname]:
                latest_ok_key[wname] = sk
    if pdf_details.get("count", 0) > 0 and pdf_details.get("updated_at"):
        pdf_sk = _sort_key_ts(_to_12h(str(pdf_details.get("updated_at") or "")))
        if PDF_WATCHER_TITLE not in latest_ok_key or pdf_sk > latest_ok_key[PDF_WATCHER_TITLE]:
            latest_ok_key[PDF_WATCHER_TITLE] = pdf_sk
    for rec in manual_recs:
        wname = str(rec.get("watcher") or "Manual Action")
        st = str(rec.get("status") or "DONE")
        ts = _to_12h(str(rec.get("ts") or ""))
        task = str(rec.get("task") or "")
        if st == "FAILED":
            # Skip historical FAILED manual scan if a newer scan/run for this watcher succeeded
            ok_sk = latest_ok_key.get(wname)
            if ok_sk is not None and _sort_key_ts(ts) < ok_sk:
                continue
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

    return {"incomplete": incomplete, "book_note_pending": book_note_pending, "completed": uniq_done, "counts": counts}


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
        self.root.title("Notebook Watcher Control")
        self.root.geometry("1500x920")
        self.root.minsize(1200, 760)
        self.root.configure(bg="#E2E8F0")
        try:
            self.root.state("zoomed")
        except Exception:
            pass

        self.running: dict[str, list[int]] = {}
        self.last_audit: dict = {"incomplete": [], "completed": [], "counts": {}}
        self._tree_sigs: dict[str, tuple] = {}
        self._inner_trees: list[tuple[tk.Widget, ttk.Treeview]] = []
        self._busy = False
        self.auto_refresh = tk.BooleanVar(value=True)
        self.auto_heal = tk.BooleanVar(value=True)  # Rule 168: auto-fix script-fixable issues
        self._user_stopped: set[str] = set()
        self._last_heal_at: dict[str, float] = {}
        self.task_filter = tk.StringVar(value="All Watchers")

        self._configure_ttk_styles()
        self._build_header()
        self._build_toolbar()
        self._build_main_panes()
        self._select_panel(PDF_WATCHER_SCRIPT)
        self._build_footer()

        self._log_console("Mission Control ready (12-hour AM/PM clock). Every watcher card shows a wrapped multi-line status bar + full item-by-item detail table.\n")
        self.refresh_async()
        self.root.after(3000, self._poll_loop)

    def _configure_ttk_styles(self) -> None:
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=23, background="#FFFFFF", fieldbackground="#FFFFFF")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#E2E8F0", foreground="#0F172A")
        style.configure("TNotebook.Tab", font=("Segoe UI", 9, "bold"), padding=(9, 6))

    def _btn(self, parent: tk.Widget, text: str, bg: str, cmd, fg: str = "#FFFFFF", px: int = 11, py: int = 6, font_sz: int = 9, width: int = 0) -> tk.Button:
        kw = dict(
            text=text, font=("Segoe UI", font_sz, "bold"), bg=bg, fg=fg,
            activebackground=bg, activeforeground=fg, bd=0, padx=px, pady=py,
            cursor="hand2", command=cmd,
        )
        if width:
            kw["width"] = width
        return tk.Button(parent, **kw)

    def _make_stage_badges(self, parent: tk.Widget) -> tuple[tk.Label, tk.Label]:
        """2-stage verification strip: Step 1 (Scan/Detect) + Step 2 (Real End-to-End Job Done)."""
        row = tk.Frame(parent, bg="#FFFFFF")
        row.pack(fill="x", pady=(6, 0), padx=(24, 0))
        scan_b = tk.Label(row, text="🔍 Scan: Checking…", font=("Segoe UI", 8, "bold"), fg="#475569", bg="#F1F5F9", padx=9, pady=3)
        scan_b.pack(side="left", padx=(0, 8))
        job_b = tk.Label(row, text="✅ Job: Checking…", font=("Segoe UI", 8, "bold"), fg="#475569", bg="#F1F5F9", padx=9, pady=3)
        job_b.pack(side="left")
        return scan_b, job_b

    def _make_wrapped_status_bar(self, parent: tk.Widget, init_text: str, bg: str = "#F1F5F9", accent_col: str = "#94A3B8", fg: str = "#475569", bold: bool = False) -> tuple[tk.Frame, tk.Frame, tk.Label]:
        sb = tk.Frame(parent, bg=bg)
        sb.pack(fill="x", pady=(8, 0), padx=(24, 0))
        accent = tk.Frame(sb, bg=accent_col, width=5)
        accent.pack(side="left", fill="y")
        font_spec = ("Consolas", 9, "bold") if bold else ("Consolas", 9)
        lbl = tk.Label(sb, text=init_text, font=font_spec, fg=fg, bg=bg, anchor="w", justify="left", padx=10, pady=8)
        lbl.pack(side="left", fill="x", expand=True)
        # Dynamic wraplength ensures ZERO horizontal clipping on any screen width!
        sb.bind("<Configure>", lambda e, l=lbl: l.configure(wraplength=max(260, e.width - 30)))
        return sb, accent, lbl

    def _make_scrollable_tree(self, parent: tk.Widget, cols: tuple, height: int = 5) -> tuple[tk.Frame, ttk.Treeview]:
        wrap = tk.Frame(parent, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1)
        wrap.pack(fill="x", pady=(2, 0), padx=(24, 0))
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        col_ids = [c[0] for c in cols]
        tree = ttk.Treeview(wrap, columns=col_ids, show="headings", height=height)
        for cid, heading, width, _stretch, anchor in cols:
            full_w = max(width, 180) if cid in ("title", "author", "item", "detail", "folder", "task") else width
            tree.heading(cid, text=heading)
            tree.column(cid, width=full_w, minwidth=full_w, stretch=False, anchor=anchor)

        tree.tag_configure("latest", background="#DCFCE7", foreground="#065F46")
        tree.tag_configure("ok", background="#ECFDF5", foreground="#065F46")
        tree.tag_configure("warn", background="#FEF3C7", foreground="#92400E")
        tree.tag_configure("err", background="#FEE2E2", foreground="#991B1B")
        tree.tag_configure("normal", background="#FFFFFF", foreground="#0F172A")

        vsb = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        self._inner_trees.append((wrap, tree))
        tree.bind("<Shift-MouseWheel>", lambda e, t=tree: (t.xview_scroll(int(-1 * (e.delta / 120)), "units"), "break")[1])
        self._bind_tree_copy_menu(tree)
        return wrap, tree

    def _copy_text(self, text: str, label: str = "Copied to clipboard") -> None:
        if not text:
            return
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.root.update()
            self.action_var.set(f"📋 {label}")
        except Exception:
            pass

    def _bind_tree_copy_menu(self, tree: ttk.Treeview, is_incomplete: bool = False) -> None:
        """Universal Right-Click Copy + Ctrl+C on any Treeview table."""
        def _selected_text(as_prompt: bool = False) -> str:
            sel = tree.selection()
            if not sel:
                return ""
            vals = [str(v) for v in tree.item(sel[0], "values")]
            if as_prompt:
                if is_incomplete and len(vals) >= 5:
                    return (
                        f"[Watcher Mission Control — Issue to Fix]\n"
                        f"Watcher: {vals[2]}\nStatus: {vals[0]} | Fix By: {vals[1]} (detected {vals[4]})\n"
                        f"Issue: {vals[3]}\n\nPlease resolve and verify this issue."
                    )
                return f"[Watcher Mission Control — Item]\n" + " | ".join(vals) + "\n\nPlease inspect and resolve this item if needed."
            return " | ".join(vals)

        def _show_menu(event) -> None:
            row_id = tree.identify_row(event.y)
            if row_id:
                tree.selection_set(row_id)
            if not tree.selection():
                return
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="📋 Copy Row / Issue", command=lambda: self._copy_text(_selected_text(False), "Copied row!"))
            menu.add_command(label="🤖 Copy Prompt for Agent", command=lambda: self._copy_text(_selected_text(True), "Copied Agent prompt!"))
            if is_incomplete:
                menu.add_separator()
                menu.add_command(label="⚡ Force Complete This Task", command=self.force_selected_incomplete_task)
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()

        tree.bind("<Button-3>", _show_menu)
        tree.bind("<Control-c>", lambda e: self._copy_text(_selected_text(False), "Copied row!"))

    def _bind_text_copy_menu(self, box: tk.Text) -> None:
        """Universal Right-Click Copy menu on any read-only Text console/box."""
        def _copy_sel() -> None:
            try:
                txt = box.get("sel.first", "sel.last")
            except Exception:
                txt = box.get("1.0", "end-1c").strip()
            self._copy_text(txt, "Copied text!")

        def _show_menu(event) -> None:
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="📋 Copy Selected Text", command=_copy_sel)
            menu.add_command(label="📋 Copy All Text", command=lambda: self._copy_text(box.get("1.0", "end-1c").strip(), "Copied all!"))
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()

        box.bind("<Button-3>", _show_menu)

    def _build_header(self) -> None:
        hdr = tk.Frame(self.root, bg="#0F172A", padx=18, pady=11)
        hdr.pack(fill="x")

        left = tk.Frame(hdr, bg="#0F172A")
        left.pack(side="left", fill="x", expand=True)
        tk.Label(left, text="Notebook Watcher Control", font=("Segoe UI", 15, "bold"), fg="#FFFFFF", bg="#0F172A").pack(anchor="w")
        sub_lbl = tk.Label(left, text="12h AM/PM telemetry · 2-Stage Scan & Job verification · Detail tables on all 9 watchers · Force Complete", font=("Segoe UI", 9), fg="#94A3B8", bg="#0F172A", anchor="w", justify="left")
        sub_lbl.pack(anchor="w", fill="x", pady=(2, 0))
        left.bind("<Configure>", lambda e, l=sub_lbl: l.configure(wraplength=max(240, e.width - 12)))

        badges = tk.Frame(hdr, bg="#0F172A")
        badges.pack(side="right")

        self.tasks_badge_var = tk.StringVar(value="Tasks: …")
        self.tasks_badge = tk.Label(badges, textvariable=self.tasks_badge_var, font=("Segoe UI", 9, "bold"), fg="#0F172A", bg="#E2E8F0", padx=10, pady=5, cursor="hand2")
        self.tasks_badge.pack(side="left", padx=(0, 6))
        self.tasks_badge.bind("<Button-1>", lambda e: (self._select_panel("audit"), self.nb.select(0)))

        self.git_badge_var = tk.StringVar(value="Git: …")
        self.git_badge = tk.Label(badges, textvariable=self.git_badge_var, font=("Segoe UI", 9, "bold"), fg="#0F172A", bg="#E2E8F0", padx=10, pady=5, cursor="hand2")
        self.git_badge.pack(side="left", padx=(0, 6))
        self.git_badge.bind("<Button-1>", lambda e: (self._select_panel("audit"), self.nb.select(1)))

        self.run_badge_var = tk.StringVar(value="Watchers: …")
        self.run_badge = tk.Label(badges, textvariable=self.run_badge_var, font=("Segoe UI", 9, "bold"), fg="#0F172A", bg="#E2E8F0", padx=10, pady=5)
        self.run_badge.pack(side="left")

    def _build_toolbar(self) -> None:
        bar = tk.Frame(self.root, bg="#FFFFFF", padx=14, pady=8, highlightbackground="#CBD5E1", highlightthickness=1)
        bar.pack(fill="x")

        self._btn(bar, "▶ Start All (9)", "#059669", self.start_all, px=10, py=5, font_sz=9).pack(side="left", padx=(0, 6))
        self._btn(bar, "■ Stop All", "#DC2626", self.stop_all, px=10, py=5, font_sz=9).pack(side="left", padx=(0, 12))
        self._btn(bar, "🔍 Force Scan ALL (9)", "#6D28D9", self.force_run_all_once, px=10, py=5, font_sz=9).pack(side="left", padx=(0, 6))
        self._btn(bar, "↻ Refresh", "#334155", self.refresh_async, px=10, py=5, font_sz=9).pack(side="left")

        right = tk.Frame(bar, bg="#FFFFFF")
        right.pack(side="right")
        tk.Checkbutton(
            right, text="Auto-Heal (R168)", variable=self.auto_heal,
            font=("Segoe UI", 8, "bold"), bg="#FFFFFF", fg="#047857", activebackground="#FFFFFF",
        ).pack(side="left", padx=(0, 6))
        tk.Checkbutton(
            right, text="Auto (3s)", variable=self.auto_refresh,
            font=("Segoe UI", 8), bg="#FFFFFF", fg="#334155", activebackground="#FFFFFF",
        ).pack(side="left", padx=(0, 6))
        self.action_var = tk.StringVar(value="Idle")
        tk.Label(right, textvariable=self.action_var, font=("Segoe UI", 8, "bold"), fg="#1D4ED8", bg="#EFF6FF", padx=8, pady=4).pack(side="left")

    def _make_nav_item(self, parent: tk.Widget, key: str, icon: str, label: str) -> None:
        row = tk.Frame(parent, bg="#0F172A", padx=10, pady=7, cursor="hand2")
        row.pack(fill="x", padx=6, pady=1)
        dot = tk.Label(row, text="●", font=("Segoe UI", 9, "bold"), fg="#64748B", bg="#0F172A", width=2)
        dot.pack(side="left")
        lbl = tk.Label(row, text=f"{icon}  {label}", font=("Segoe UI", 9), fg="#E2E8F0", bg="#0F172A", anchor="w")
        lbl.pack(side="left", fill="x", expand=True)
        badge = tk.Label(row, text="", font=("Segoe UI", 7, "bold"), fg="#CBD5E1", bg="#1E293B", padx=5, pady=1)
        badge.pack(side="right", padx=(4, 0))
        for w in (row, dot, lbl, badge):
            w.bind("<Button-1>", lambda _e, k=key: self._select_panel(k))
        self._nav_items[key] = {"row": row, "dot": dot, "lbl": lbl, "badge": badge}

    def _select_panel(self, key: str) -> None:
        """Show ONLY the selected single panel at full width & height on the right stage."""
        if key not in self._panels:
            return
        self._active_panel = key
        for k, frame in self._panels.items():
            if k == key:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()
        for k, nav in self._nav_items.items():
            is_sel = (k == key)
            bg = "#312E81" if is_sel else "#0F172A"
            fg = "#FFFFFF" if is_sel else "#CBD5E1"
            nav["row"].configure(bg=bg)
            nav["dot"].configure(bg=bg)
            nav["lbl"].configure(bg=bg, fg=fg, font=("Segoe UI", 9, "bold" if is_sel else "normal"))
            nav["badge"].configure(bg="#4F46E5" if is_sel else "#1E293B", fg="#FFFFFF" if is_sel else "#CBD5E1")
        if hasattr(self, "_stage_canvas"):
            self._stage_canvas.yview_moveto(0)

    def _update_nav_badge(self, key: str, dot_col: str, badge_txt: str, badge_bg: str = "#1E293B", badge_fg: str = "#CBD5E1") -> None:
        nav = getattr(self, "_nav_items", {}).get(key)
        if not nav:
            return
        is_sel = (getattr(self, "_active_panel", None) == key)
        nav["dot"].configure(fg=dot_col)
        nav["badge"].configure(
            text=badge_txt,
            bg=("#4F46E5" if is_sel and badge_bg == "#1E293B" else badge_bg),
            fg=("#FFFFFF" if is_sel and badge_bg == "#1E293B" else badge_fg),
        )

    def _build_main_panes(self) -> None:
        # Modern Sidebar + Single-Panel Stage Layout
        shell = tk.Frame(self.root, bg="#E2E8F0")
        shell.pack(fill="both", expand=True)

        # Left Navigation Sidebar (238px fixed dark navy)
        sidebar = tk.Frame(shell, bg="#0F172A", width=238)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        self._nav_items: dict[str, dict] = {}
        self._panels: dict[str, tk.Frame] = {}
        self._active_panel = "pending_tasks"

        tk.Label(sidebar, text="PANELS & WATCHERS", font=("Segoe UI", 7, "bold"), fg="#64748B", bg="#0F172A", anchor="w", padx=16, pady=8).pack(fill="x", pady=(6, 0))
        self._make_nav_item(sidebar, "pending_tasks", "⏳", "Pending Tasks")
        self._make_nav_item(sidebar, PDF_WATCHER_SCRIPT, "📚", "PDF Book Library")

        tk.Frame(sidebar, bg="#1E293B", height=1).pack(fill="x", padx=14, pady=6)
        tk.Label(sidebar, text="BACKGROUND DAEMONS", font=("Segoe UI", 7, "bold"), fg="#64748B", bg="#0F172A", anchor="w", padx=16, pady=4).pack(fill="x")
        for w in WATCHERS:
            short_title = w["title"].replace(" Reference Sync", " Sync").replace(" <-> ", " ↔ ")
            if len(short_title) > 20:
                short_title = short_title[:19] + "…"
            self._make_nav_item(sidebar, w["script"], w["icon"], short_title)

        tk.Frame(sidebar, bg="#1E293B", height=1).pack(fill="x", padx=14, pady=6)
        tk.Label(sidebar, text="HELP & REFERENCE", font=("Segoe UI", 7, "bold"), fg="#64748B", bg="#0F172A", anchor="w", padx=16, pady=4).pack(fill="x")
        self._make_nav_item(sidebar, "documentation", "📖", "Documentation")

        # Fixed Exact Ratio Split (Left Sidebar 238px | Center 60% | 4px Divider | Right Docked 40%)
        content_grid = tk.Frame(shell, bg="#CBD5E1")
        content_grid.pack(side="left", fill="both", expand=True)
        content_grid.grid_rowconfigure(0, weight=1)
        content_grid.grid_columnconfigure(0, weight=60, uniform="mainratio")
        content_grid.grid_columnconfigure(1, weight=0, minsize=4)
        content_grid.grid_columnconfigure(2, weight=40, uniform="mainratio")

        stage_outer = tk.Frame(content_grid, bg="#F1F5F9")
        stage_outer.grid(row=0, column=0, sticky="nsew")
        stage_outer.pack_propagate(False)
        tk.Frame(content_grid, bg="#94A3B8", width=4).grid(row=0, column=1, sticky="ns")
        self._content_grid = content_grid

        canvas = tk.Canvas(stage_outer, bg="#F1F5F9", highlightthickness=0)
        vsb = ttk.Scrollbar(stage_outer, orient="vertical", command=canvas.yview)
        self._stage_canvas = canvas
        self.cards_frame = tk.Frame(canvas, bg="#F1F5F9", padx=16, pady=12)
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
                for wrap_w, tree_w in self._inner_trees:
                    if cur is tree_w or cur is wrap_w:
                        tree_w.yview_scroll(int(-1 * (event.delta / 120)), "units")
                        return "break"
                cur = getattr(cur, "master", None)
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        stage_outer.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_wheel))
        stage_outer.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        # ── PANEL 1: Standalone Pending Tasks ──
        pt_card = tk.Frame(self.cards_frame, bg="#FFFFFF", padx=16, pady=14, highlightbackground="#CBD5E1", highlightthickness=1)
        self._panels["pending_tasks"] = pt_card

        pt_top = tk.Frame(pt_card, bg="#FFFFFF")
        pt_top.pack(fill="x")
        tk.Label(pt_top, text="●", font=("Segoe UI", 13, "bold"), fg="#0F172A", bg="#FFFFFF", width=2).pack(side="left")
        tk.Label(pt_top, text="⏳ Pending Tasks", font=("Segoe UI", 11, "bold"), fg="#0F172A", bg="#FFFFFF").pack(side="left", padx=(2, 6))
        self.pt_hdr_var = tk.StringVar(value="0 Pending · 0 Total")
        tk.Label(pt_top, textvariable=self.pt_hdr_var, font=("Segoe UI", 8, "bold"), fg="#991B1B", bg="#FEE2E2", padx=8, pady=3).pack(side="right")

        pt_desc = tk.Label(
            pt_card,
            text="Manual roadmap & improvement tasks backed by engine/state/pending_tasks.json.",
            font=("Segoe UI", 9), fg="#475569", bg="#FFFFFF", anchor="w", justify="left",
        )
        pt_desc.pack(fill="x", padx=(24, 0), pady=(2, 0))
        pt_card.bind("<Configure>", lambda e, l=pt_desc: l.configure(wraplength=max(260, e.width - 52)))

        pt_ctrl = tk.Frame(pt_card, bg="#FFFFFF")
        pt_ctrl.pack(fill="x", padx=(24, 0), pady=(6, 4))
        self._btn(pt_ctrl, "🤖 Send Task to Agent", "#4F46E5", self.send_pending_task_to_agent, px=8, py=3, font_sz=8).pack(side="right")
        self._btn(pt_ctrl, "📋 Copy Prompt", "#0D9488", self.copy_pending_task_prompt, px=8, py=3, font_sz=8).pack(side="right", padx=(0, 4))
        self._btn(pt_ctrl, "📄 Open JSON", "#64748B", lambda: os.startfile(str(STATE_DIR / "pending_tasks.json")), px=7, py=3, font_sz=8).pack(side="right", padx=(0, 4))

        # Wrapped multi-line grid table so 100% of Title & Reason text is always visible (zero truncation)
        self.pt_table_wrap = tk.Frame(pt_card, bg="#E2E8F0", bd=0, highlightbackground="#CBD5E1", highlightthickness=1)
        self.pt_table_wrap.pack(fill="x", padx=(24, 0), pady=(2, 2))
        self._pt_wrap_labels: list[tk.Label] = []
        pt_card.bind("<Configure>", lambda e: self._update_pt_wrap(e.width), add="+")

        # ── PANEL 2: Library Dashboard (Exact Match to User's Modern Pastel Card Design) ──
        pdf_card = tk.Frame(self.cards_frame, bg="#F2F5FA", padx=4, pady=2)
        self._panels[PDF_WATCHER_SCRIPT] = pdf_card

        # Workspace Hero Intro (Left: Title | Right: Quick-Open Master Sheets & Docs Bar)
        intro = tk.Frame(pdf_card, bg="#F2F5FA")
        intro.pack(fill="x", pady=(0, 12))
        intro_left = tk.Frame(intro, bg="#F2F5FA")
        intro_left.pack(side="left", fill="x", expand=True)
        tk.Label(intro_left, text="LIBRARY WORKSPACE", font=("Segoe UI", 8, "bold"), fg="#60718B", bg="#F2F5FA").pack(anchor="w")
        tk.Label(intro_left, text="Library Dashboard", font=("Segoe UI", 24, "bold"), fg="#18253B", bg="#F2F5FA").pack(anchor="w", pady=(1, 2))
        tk.Label(intro_left, text="Monitor Drive books, sync status and pending updates.", font=("Segoe UI", 10), fg="#61718A", bg="#F2F5FA").pack(anchor="w")

        intro_right = tk.Frame(intro, bg="#FFFFFF", padx=12, pady=10, highlightbackground="#DCE3ED", highlightthickness=1)
        intro_right.pack(side="right", anchor="s", pady=(4, 2))
        tk.Label(intro_right, text="QUICK OPEN MASTER SHEETS (📌 USER URLs)", font=("Segoe UI", 7, "bold"), fg="#60718B", bg="#FFFFFF").pack(anchor="w", pady=(0, 6))
        q_btns = tk.Frame(intro_right, bg="#FFFFFF")
        q_btns.pack(anchor="w")
        tk.Button(
            q_btns,
            text="📊 AI Index 2027 ↗",
            command=lambda: webbrowser.open("https://docs.google.com/spreadsheets/d/1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM/edit"),
            bg="#EEF2FF", fg="#3730A3", activebackground="#E0E7FF", activeforeground="#1E1B4B",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=5, cursor="hand2",
            highlightbackground="#C7D2FE", highlightthickness=1,
        ).pack(side="left", padx=(0, 6))
        tk.Button(
            q_btns,
            text="📊 Development Index ↗",
            command=lambda: webbrowser.open("https://docs.google.com/spreadsheets/d/1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0/edit"),
            bg="#ECFDF5", fg="#065F46", activebackground="#D1FAE5", activeforeground="#064E3B",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=5, cursor="hand2",
            highlightbackground="#A7F3D0", highlightthickness=1,
        ).pack(side="left", padx=(0, 6))
        tk.Button(
            q_btns,
            text="📖 Docs",
            command=lambda: self._select_panel("documentation"),
            bg="#F1F5F9", fg="#334155", activebackground="#E2E8F0", activeforeground="#0F172A",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=9, pady=5, cursor="hand2",
            highlightbackground="#CBD5E1", highlightthickness=1,
        ).pack(side="left")

        # Section 0 (TOP — Right below Library Dashboard header!): Watched Google Drive Directories Panel
        dir_card = tk.Frame(pdf_card, bg="#FFFFFF", padx=18, pady=12, highlightbackground="#DCE3ED", highlightthickness=1)
        dir_card.pack(fill="x", pady=(0, 12))
        dir_head = tk.Frame(dir_card, bg="#FFFFFF")
        dir_head.pack(fill="x", pady=(0, 6))
        dir_tcol = tk.Frame(dir_head, bg="#FFFFFF")
        dir_tcol.pack(side="left")
        tk.Label(dir_tcol, text="SAVED SCAN TARGETS", font=("Segoe UI", 8, "bold"), fg="#60718B", bg="#FFFFFF").pack(anchor="w")
        self.pdf_dirs_hdr_var = tk.StringVar(value="Watched Google Drive Directories (0)")
        tk.Label(dir_tcol, textvariable=self.pdf_dirs_hdr_var, font=("Segoe UI", 13, "bold"), fg="#18253B", bg="#FFFFFF").pack(anchor="w")
        self._btn(dir_head, "Open Config", "#475569", lambda: os.startfile(str(STATE_DIR / "pdf_library_watch_config.json")), px=10, py=4, font_sz=8).pack(side="right")

        dir_cols = (
            ("ord", "#", 34, False, "center"),
            ("subject", "Subject", 165, False, "w"),
            ("subsection", "Sub-Section", 185, False, "w"),
            ("label", "Folder Name", 195, False, "w"),
            ("pdfs", "PDFs", 65, False, "center"),
            ("url", "Google Drive Folder URL (double-click to open)", 430, False, "w"),
        )
        dir_tw, self.pdf_dirs_tree = self._make_scrollable_tree(dir_card, dir_cols, height=4)
        dir_tw.pack_configure(padx=0)
        self.pdf_dirs_tree.bind("<Double-1>", self._open_selected_watched_dir)

        # Section 1: Watcher status card
        ws_card = tk.Frame(pdf_card, bg="#FFFFFF", padx=18, pady=14, highlightbackground="#DCE3ED", highlightthickness=1)
        ws_card.pack(fill="x", pady=(0, 12))

        ws_head = tk.Frame(ws_card, bg="#FFFFFF")
        ws_head.pack(fill="x")
        ws_title_col = tk.Frame(ws_head, bg="#FFFFFF")
        ws_title_col.pack(side="left")
        tk.Label(ws_title_col, text="SYSTEM OVERVIEW", font=("Segoe UI", 8, "bold"), fg="#60718B", bg="#FFFFFF").pack(anchor="w")
        ws_t_row = tk.Frame(ws_title_col, bg="#FFFFFF")
        ws_t_row.pack(anchor="w")
        self.pdf_dot = tk.Label(ws_t_row, text="●", font=("Segoe UI", 11, "bold"), fg="#94A3B8", bg="#FFFFFF")
        self.pdf_dot.pack(side="left", padx=(0, 5))
        tk.Label(ws_t_row, text="Watcher status", font=("Segoe UI", 15, "bold"), fg="#18253B", bg="#FFFFFF").pack(side="left")
        self.pdf_state_lbl = tk.Label(ws_t_row, text="○ STOPPED", font=("Segoe UI", 8, "bold"), fg="#64748B", bg="#F1F5F9", padx=8, pady=3)
        self.pdf_state_lbl.pack(side="left", padx=(10, 0))

        pbtns = tk.Frame(ws_head, bg="#FFFFFF")
        pbtns.pack(side="right", pady=4)
        self.pdf_toggle_btn = tk.Button(
            pbtns, text="Stop", command=self.toggle_pdf_daemon,
            bg="#FCE8E8", fg="#A5222D", activebackground="#F9D6D6", activeforeground="#7F1D1D",
            relief="flat", bd=0, padx=14, pady=6, font=("Segoe UI", 9, "bold"), cursor="hand2",
        )
        self.pdf_toggle_btn.pack(side="left", padx=3)
        self._btn(pbtns, "Scan now", "#315DD8", self.force_pdf_scan, px=14, py=6, font_sz=9).pack(side="left", padx=3)
        self._btn(pbtns, "Force complete", "#087C68", lambda: self.force_complete_watcher(PDF_WATCHER_TITLE), px=14, py=6, font_sz=9).pack(side="left", padx=3)
        self._btn(pbtns, "Report", "#253853", lambda: self.show_file_in_console(STATE_DIR / "pdf_library_status.md", "PDF Library Report"), px=14, py=6, font_sz=9).pack(side="left", padx=3)

        pills_row = tk.Frame(ws_card, bg="#FFFFFF")
        pills_row.pack(fill="x", pady=(10, 4))
        self.pdf_pill = tk.Label(pills_row, text="…", font=("Segoe UI", 9, "bold"), fg="#116749", bg="#E5F6EE", padx=10, pady=3, cursor="hand2")
        self.pdf_pill.pack(side="left", padx=(0, 8))
        self.pdf_pill.bind("<Button-1>", lambda e: self.focus_watcher_tasks(PDF_WATCHER_TITLE))
        self.pdf_scan_badge = tk.Label(pills_row, text="Scan: …", font=("Segoe UI", 9, "bold"), fg="#116749", bg="#E5F6EE", padx=10, pady=3)
        self.pdf_scan_badge.pack(side="left", padx=(0, 8))
        self.pdf_job_badge = tk.Label(pills_row, text="Job: …", font=("Segoe UI", 9, "bold"), fg="#945000", bg="#FFF0D8", padx=10, pady=3)
        self.pdf_job_badge.pack(side="left", padx=(0, 8))
        tk.Label(pills_row, text="Auto-poll interval · 5 min", font=("Segoe UI", 9), fg="#5E7088", bg="#FFFFFF").pack(side="left", padx=(4, 0))

        self.pdf_sb = tk.Frame(ws_card, bg="#F8FAFC")
        self.pdf_sb.pack(fill="x", pady=(6, 0))
        self.pdf_accent = tk.Frame(self.pdf_sb, bg="#087C68", width=4)
        self.pdf_accent.pack(side="left", fill="y")
        self.pdf_lbl = tk.Label(self.pdf_sb, text="Checking PDF snapshot…", font=("Segoe UI", 9), fg="#33455E", bg="#F8FAFC", anchor="w", justify="left", padx=10, pady=5)
        self.pdf_lbl.pack(side="left", fill="x", expand=True)
        ws_card.bind("<Configure>", lambda e, l=self.pdf_lbl: l.configure(wraplength=max(260, e.width - 70)), add="+")

        # Section 2: Book Inventory (3 Pastel Subject Cards!)
        inv_card = tk.Frame(pdf_card, bg="#FFFFFF", padx=18, pady=14, highlightbackground="#DCE3ED", highlightthickness=1)
        inv_card.pack(fill="x", pady=(0, 12))

        inv_head = tk.Frame(inv_card, bg="#FFFFFF")
        inv_head.pack(fill="x", pady=(0, 10))
        inv_title_col = tk.Frame(inv_head, bg="#FFFFFF")
        inv_title_col.pack(side="left")
        tk.Label(inv_title_col, text="BROWSE BY SUBJECT", font=("Segoe UI", 8, "bold"), fg="#60718B", bg="#FFFFFF").pack(anchor="w")
        tk.Label(inv_title_col, text="Book Inventory", font=("Segoe UI", 15, "bold"), fg="#18253B", bg="#FFFFFF").pack(anchor="w")
        self.pdf_total_pill_var = tk.StringVar(value="0 total books")
        tk.Label(inv_head, textvariable=self.pdf_total_pill_var, font=("Segoe UI", 9, "bold"), fg="#44546D", bg="#EDF1F7", padx=12, pady=5).pack(side="right")

        cards_grid = tk.Frame(inv_card, bg="#FFFFFF")
        cards_grid.pack(fill="x")
        for ci in range(3):
            cards_grid.grid_columnconfigure(ci, weight=1, uniform="subjcards")

        self._subj_cards: dict[str, dict] = {}
        card_defs = [
            ("Artificial Intelligence", "AI", "#F0EAFF", "#D7C6FC", "#5931A8"),
            ("Development", "▣", "#E3F5ED", "#B3DFCC", "#11694C"),
            ("Coding", "</>", "#E7EFFF", "#C2D4FB", "#2856A4"),
        ]
        for ci, (s_name, sym, bg_c, brd_c, ink_c) in enumerate(card_defs):
            padx = (0, 8) if ci == 0 else ((8, 0) if ci == 2 else (4, 4))
            cf = tk.Frame(cards_grid, bg=bg_c, padx=16, pady=14, highlightbackground=brd_c, highlightthickness=2, cursor="hand2")
            cf.grid(row=0, column=ci, sticky="nsew", padx=padx)
            sym_lbl = tk.Label(cf, text=sym, font=("Segoe UI", 11, "bold"), fg=ink_c, bg="#FFFFFF", width=4, pady=4, cursor="hand2")
            sym_lbl.pack(anchor="w")
            ttl_lbl = tk.Label(cf, text=s_name, font=("Segoe UI", 14, "bold"), fg=ink_c, bg=bg_c, anchor="w", cursor="hand2")
            ttl_lbl.pack(anchor="w", pady=(8, 2))
            cnt_var = tk.StringVar(value="0 books →")
            cnt_lbl = tk.Label(cf, textvariable=cnt_var, font=("Segoe UI", 10, "bold"), fg=ink_c, bg=bg_c, anchor="w", cursor="hand2")
            cnt_lbl.pack(anchor="w")
            for w_el in (cf, sym_lbl, ttl_lbl, cnt_lbl):
                w_el.bind("<Button-1>", lambda _e, sn=s_name: self._toggle_subject_card(sn))
            self._subj_cards[s_name] = {"frame": cf, "border": brd_c, "ink": ink_c, "cnt_var": cnt_var}

        # Section 3: Global monitor banner (soft warm amber #FFF8E9)
        self.gm_bar = tk.Frame(pdf_card, bg="#FFF8E9", padx=18, pady=12, highlightbackground="#F0D39A", highlightthickness=1)
        self.gm_bar.pack(fill="x", pady=(0, 12))
        gm_left = tk.Frame(self.gm_bar, bg="#FFF8E9")
        gm_left.pack(side="left", fill="x", expand=True)
        self.gm_eyebrow = tk.Label(gm_left, text="GLOBAL MONITOR", font=("Segoe UI", 8, "bold"), fg="#945000", bg="#FFF8E9")
        self.gm_eyebrow.pack(anchor="w")
        self.gm_var = tk.StringVar(value="Checking watched directories across AI, Development & Coding…")
        self.gm_lbl = tk.Label(gm_left, textvariable=self.gm_var, font=("Segoe UI", 10, "bold"), fg="#854900", bg="#FFF8E9", anchor="w", justify="left")
        self.gm_lbl.pack(anchor="w", fill="x", pady=(2, 0))
        self.gm_jump_target: tuple[str, str] = ("All", "All")
        self.gm_jump_btn = tk.Button(
            self.gm_bar, text="View pending ↓", command=self._jump_to_global_alert,
            bg="#FFE6B2", fg="#784300", activebackground="#FCD589", relief="flat", bd=0,
            padx=14, pady=7, font=("Segoe UI", 9, "bold"), cursor="hand2",
        )
        self.gm_jump_btn.pack(side="right", padx=(12, 0))
        pdf_card.bind("<Configure>", lambda e, l=self.gm_lbl: l.configure(wraplength=max(260, e.width - 210)), add="+")

        # Section 4: Tracked PDF Books (Subject + Sub-section + Search bar + Table)
        trk_card = tk.Frame(pdf_card, bg="#FFFFFF", padx=18, pady=14, highlightbackground="#DCE3ED", highlightthickness=1)
        trk_card.pack(fill="x", pady=(0, 12))

        tk.Label(trk_card, text="LIBRARY RECORDS", font=("Segoe UI", 8, "bold"), fg="#60718B", bg="#FFFFFF").pack(anchor="w")
        self.pdf_new_hdr_var = tk.StringVar(value="Tracked PDF Books")
        tk.Label(trk_card, textvariable=self.pdf_new_hdr_var, font=("Segoe UI", 15, "bold"), fg="#18253B", bg="#FFFFFF").pack(anchor="w")
        self.pdf_filter_count_var = tk.StringVar(value="Showing: All")
        tk.Label(trk_card, textvariable=self.pdf_filter_count_var, font=("Segoe UI", 9), fg="#61718A", bg="#FFFFFF").pack(anchor="w", pady=(1, 8))

        fbar = tk.Frame(trk_card, bg="#FFFFFF")
        fbar.pack(fill="x", pady=(0, 8))
        f_subj = tk.Frame(fbar, bg="#FFFFFF")
        f_subj.pack(side="left", padx=(0, 12))
        tk.Label(f_subj, text="Subject", font=("Segoe UI", 8, "bold"), fg="#53637B", bg="#FFFFFF").pack(anchor="w")
        self.pdf_subj_var = tk.StringVar(value="All")
        self.pdf_subj_cb = ttk.Combobox(
            f_subj, textvariable=self.pdf_subj_var, state="readonly", width=24,
            values=list(SUBJECT_SUBSECTIONS.keys()), font=("Segoe UI", 9),
        )
        self.pdf_subj_cb.pack(anchor="w", pady=(2, 0))
        self.pdf_subj_cb.bind("<<ComboboxSelected>>", self._on_pdf_subject_changed)

        f_sub = tk.Frame(fbar, bg="#FFFFFF")
        f_sub.pack(side="left", padx=(0, 12))
        tk.Label(f_sub, text="Sub-section", font=("Segoe UI", 8, "bold"), fg="#53637B", bg="#FFFFFF").pack(anchor="w")
        self.pdf_subsec_var = tk.StringVar(value="All")
        self.pdf_subsec_cb = ttk.Combobox(
            f_sub, textvariable=self.pdf_subsec_var, state="readonly", width=32,
            values=["All"], font=("Segoe UI", 9),
        )
        self.pdf_subsec_cb.pack(anchor="w", pady=(2, 0))
        self.pdf_subsec_cb.bind("<<ComboboxSelected>>", lambda _e=None: self._render_pdf_filtered_tables())

        f_search = tk.Frame(fbar, bg="#FFFFFF")
        f_search.pack(side="right")
        tk.Label(f_search, text="Search", font=("Segoe UI", 8, "bold"), fg="#53637B", bg="#FFFFFF").pack(anchor="w")
        self.pdf_search_var = tk.StringVar(value="")
        search_ent = tk.Entry(
            f_search, textvariable=self.pdf_search_var, width=28, font=("Segoe UI", 9),
            bg="#FFFFFF", fg="#23334C", relief="solid", bd=1, highlightthickness=0,
        )
        search_ent.pack(anchor="w", pady=(2, 0), ipady=4)
        self.pdf_search_var.trace_add("write", lambda *_a: self._render_pdf_filtered_tables())

        self.pdf_counts_var = tk.StringVar(value="")
        self.pdf_counts_lbl = tk.Label(trk_card, textvariable=self.pdf_counts_var, font=("Segoe UI", 8), fg="#5E7088", bg="#FFFFFF", anchor="w", justify="left")
        self.pdf_counts_lbl.pack(fill="x", pady=(0, 6))
        trk_card.bind("<Configure>", lambda e, l=self.pdf_counts_lbl: l.configure(wraplength=max(260, e.width - 40)), add="+")

        self._last_pdf_recent_books: list[dict] = []
        self._last_pdf_all_books: list[dict] = []

        pdf_cols = (
            ("ord", "#", 36, False, "center"),
            ("note_sync", "Note sync", 190, False, "w"),
            ("html_sync", "HTML sync", 190, False, "w"),
            ("title", "Book title", 330, False, "w"),
            ("author", "Author", 190, False, "w"),
            ("folder", "Drive directory", 470, False, "w"),
            ("drive_at", "Added to Drive", 160, False, "w"),
            ("synced_at", "Synced at", 160, False, "w"),
        )
        pdf_tw, self.pdf_books_tree = self._make_scrollable_tree(trk_card, pdf_cols, height=9)
        pdf_tw.pack_configure(padx=0)

        # Full unwrapped Selected-Row Directory Bar (click any row to see 100% of title + Drive directory!)
        sel_bar = tk.Frame(trk_card, bg="#F8FAFC", padx=12, pady=7, highlightbackground="#DCE3ED", highlightthickness=1)
        sel_bar.pack(fill="x", pady=(6, 0))
        self.pdf_sel_var = tk.StringVar(value="Tip: Click any row above to view its full title & Drive directory here (or drag the scrollbar / hold Shift + MouseWheel).")
        sel_lbl = tk.Label(sel_bar, textvariable=self.pdf_sel_var, font=("Segoe UI", 8), fg="#33455E", bg="#F8FAFC", anchor="w", justify="left")
        sel_lbl.pack(side="left", fill="x", expand=True)
        self._selected_pdf_dir = ""
        self._btn(sel_bar, "📋 Copy Dir", "#475569", lambda: self._copy_text(self._selected_pdf_dir, "Copied Drive directory!"), px=8, py=2, font_sz=8).pack(side="right", padx=(8, 0))
        trk_card.bind("<Configure>", lambda e, l=sel_lbl: l.configure(wraplength=max(260, e.width - 150)), add="+")
        self.pdf_books_tree.bind("<<TreeviewSelect>>", self._on_pdf_book_select)

        # Section 5: Action Queue — Book -> Note & HTML Updates (Lavender header #F6F1FF)
        bn_card = tk.Frame(pdf_card, bg="#FFFFFF", highlightbackground="#DCE3ED", highlightthickness=1)
        bn_card.pack(fill="x", pady=(0, 12))

        bn_hdr = tk.Frame(bn_card, bg="#F6F1FF", padx=18, pady=12)
        bn_hdr.pack(fill="x")
        bn_left = tk.Frame(bn_hdr, bg="#F6F1FF")
        bn_left.pack(side="left")
        tk.Label(bn_left, text="ACTION QUEUE", font=("Segoe UI", 8, "bold"), fg="#6030AA", bg="#F6F1FF").pack(anchor="w")
        self.bn_hdr_var = tk.StringVar(value="Book → Note & HTML Updates (0)")
        tk.Label(bn_left, textvariable=self.bn_hdr_var, font=("Segoe UI", 14, "bold"), fg="#18253B", bg="#F6F1FF").pack(anchor="w")
        tk.Label(bn_left, text="Showing ONLY books missing integration in existing written Notes or paired HTML Decks.", font=("Segoe UI", 9), fg="#61718A", bg="#F6F1FF").pack(anchor="w")
        self._btn(bn_hdr, "Send book(s) to agent", "#315DD8", self.send_missing_book_to_agent, px=14, py=7, font_sz=9).pack(side="right")

        bn_cols = (
            ("ord", "#", 36, False, "center"),
            ("missing", "Status", 165, False, "center"),
            ("title", "Book title", 340, False, "w"),
            ("author", "Author", 230, False, "w"),
            ("category", "Category", 180, False, "w"),
            ("drive_at", "Added to Drive", 165, False, "w"),
        )
        bn_body = tk.Frame(bn_card, bg="#FFFFFF", padx=18, pady=12)
        bn_body.pack(fill="x")
        bn_tw, self.bn_tree = self._make_scrollable_tree(bn_body, bn_cols, height=5)
        bn_tw.pack_configure(padx=0)
        self.bn_tree.tag_configure("missing", background="#FFFBEB", foreground="#92400E")
        self.bn_tree.tag_configure("clean", background="#ECFDF5", foreground="#065F46")

        # ── CARDS 2–9: Unified 2-Row Header + Wrapped Bar + Detail Table (Zero Clipped Buttons!) ──
        self.row_widgets: dict[str, dict] = {}
        for w in WATCHERS:
            script = w["script"]
            title = w["title"]
            card = tk.Frame(self.cards_frame, bg="#FFFFFF", padx=16, pady=14, highlightbackground="#CBD5E1", highlightthickness=1)
            self._panels[script] = card

            # Row 1: Dot + Title + Script on Left | State Pill + Task Pill on Right
            top = tk.Frame(card, bg="#FFFFFF")
            top.pack(fill="x")
            dot = tk.Label(top, text="○", font=("Segoe UI", 13, "bold"), fg="#94A3B8", bg="#FFFFFF", width=2)
            dot.pack(side="left")
            tk.Label(top, text=f"{w['icon']} {title}", font=("Segoe UI", 11, "bold"), fg="#0F172A", bg="#FFFFFF").pack(side="left", padx=(2, 6))

            state_lbl = tk.Label(top, text="○ STOPPED", font=("Consolas", 8, "bold"), fg="#64748B", bg="#F1F5F9", padx=8, pady=3)
            state_lbl.pack(side="right")
            task_pill = tk.Label(top, text="…", font=("Segoe UI", 8, "bold"), fg="#475569", bg="#F1F5F9", padx=7, pady=3, cursor="hand2")
            task_pill.pack(side="right", padx=(0, 6))
            task_pill.bind("<Button-1>", lambda e, t=title: self.focus_watcher_tasks(t))

            # Row 2: Wrapped Description
            desc_lbl = tk.Label(card, text=w["desc"], font=("Segoe UI", 9), fg="#475569", bg="#FFFFFF", anchor="w", justify="left")
            desc_lbl.pack(fill="x", padx=(24, 0), pady=(2, 0))
            card.bind("<Configure>", lambda e, l=desc_lbl: l.configure(wraplength=max(260, e.width - 52)))

            # Row 3: 2-Stage Scan/Job Badges (Left) + Full Unclipped Action Buttons (Right)
            ctrl = tk.Frame(card, bg="#FFFFFF")
            ctrl.pack(fill="x", padx=(24, 0), pady=(6, 0))
            scan_badge = tk.Label(ctrl, text="🔍 Scan: …", font=("Segoe UI", 8, "bold"), fg="#475569", bg="#F1F5F9", padx=8, pady=3)
            scan_badge.pack(side="left", padx=(0, 6))
            job_badge = tk.Label(ctrl, text="✅ Job: …", font=("Segoe UI", 8, "bold"), fg="#475569", bg="#F1F5F9", padx=8, pady=3)
            job_badge.pack(side="left")

            btns = tk.Frame(ctrl, bg="#FFFFFF")
            btns.pack(side="right")
            toggle_btn = self._btn(btns, "▶ Start", "#059669", lambda cfg=w: self.toggle_one(cfg), px=7, py=3, font_sz=8)
            toggle_btn.pack(side="left", padx=2)
            self._btn(btns, "🔍 Scan", "#2563EB", lambda cfg=w: self.force_run_one(cfg), px=7, py=3, font_sz=8).pack(side="left", padx=2)
            self._btn(btns, "⚡ Force Complete", "#0D9488", lambda t=title: self.force_complete_watcher(t), px=7, py=3, font_sz=8).pack(side="left", padx=2)
            self._btn(btns, "↻", "#475569", lambda cfg=w: self.restart_one(cfg), px=5, py=3, font_sz=8).pack(side="left", padx=2)
            self._btn(btns, "📄 Log", "#64748B", lambda cfg=w: self.inspect_watcher_log(cfg), px=5, py=3, font_sz=8).pack(side="left", padx=2)

            sb, accent, sb_lbl = self._make_wrapped_status_bar(card, "Checking latest activity…", bold=True)

            sub_hdr = tk.Frame(card, bg="#F8FAFC", padx=8, pady=4, highlightbackground="#E2E8F0", highlightthickness=1)
            sub_hdr.pack(fill="x", pady=(6, 0), padx=(24, 0))
            sub_hdr_var = tk.StringVar(value=f"{title} — Live Item-by-Item Details")
            tk.Label(sub_hdr, textvariable=sub_hdr_var, font=("Segoe UI", 9, "bold"), fg="#334155", bg="#F8FAFC").pack(side="left")

            _, detail_tree = self._make_scrollable_tree(card, w["cols"], height=4)

            self.row_widgets[script] = {
                "dot": dot, "state": state_lbl, "toggle": toggle_btn, "pill": task_pill,
                "scan_b": scan_badge, "job_b": job_badge,
                "sb": sb, "accent": accent, "sb_lbl": sb_lbl,
                "hdr_var": sub_hdr_var, "tree": detail_tree,
            }

        # ── PANEL: 📖 DOCUMENTATION (Bottom Sidebar Tab) ──────────────────────
        doc_card = tk.Frame(self.cards_frame, bg="#F6F7FB")
        self._panels["documentation"] = doc_card

        doc_hdr = tk.Frame(doc_card, bg="#F6F7FB")
        doc_hdr.pack(fill="x", pady=(0, 10))
        tk.Label(doc_hdr, text="HELP & REFERENCE", font=("Segoe UI", 8, "bold"), fg="#4F46E5", bg="#F6F7FB").pack(anchor="w")
        doc_title_row = tk.Frame(doc_hdr, bg="#F6F7FB")
        doc_title_row.pack(fill="x")
        tk.Label(doc_title_row, text="📖 Documentation & Control Guide", font=("Segoe UI", 18, "bold"), fg="#0F172A", bg="#F6F7FB").pack(side="left")
        self._btn(
            doc_title_row, "📐 Sheet Gold Standard", "#0E756E",
            lambda: self._open_file(REPO_ROOT / "documentation" / "sheet-gold-standard.md"),
            px=10, py=4, font_sz=8,
        ).pack(side="right", padx=(6, 0))
        self._btn(
            doc_title_row, "📄 Open Full Guide (MD)", "#334155",
            lambda: self._open_file(REPO_ROOT / "documentation" / "watcher-control-guide.md"),
            px=10, py=4, font_sz=8,
        ).pack(side="right")
        tk.Label(
            doc_hdr,
            text="What every button, right-side tab, background watcher, and Google Sheet standard does.",
            font=("Segoe UI", 9), fg="#64748B", bg="#F6F7FB",
        ).pack(anchor="w", pady=(2, 0))

        DOC_SECTIONS = [
            ("Top Toolbar Buttons (Global Controls)", "#EFF6FF", "#93C5FD", "#1E3A8A", [
                ("▶ Start All (9)", "Starts all 9 background watcher daemons silently (safe to click anytime)."),
                ("■ Stop All", "Cleanly stops all running background watcher processes."),
                ("🔎 Force Scan ALL (9)", "Runs an immediate one-shot scan across all 9 watchers instead of waiting for timers."),
                ("↻ Refresh", "Reloads live PIDs, pending queues, Git status, and PDF book snapshots immediately."),
                ("☑ Auto-Heal (R168)", "Automatically fixes safe deterministic issues (dirty Git sync, stopped daemons, auto-fix checks)."),
                ("☑ Auto (3s)", "Auto-refreshes the UI every 3 seconds from local state files."),
            ]),
            ("Library Dashboard Buttons (📚 PDF Book Library)", "#F0FDF4", "#86EFAC", "#166534", [
                ("Scan now", "Scans all saved Google Drive directories, switches right panel to 🔎 Scan, and shows green '✓ No New Book Found' or amber '📚 N New Book(s) Found'."),
                ("Force complete", "Builds a complete integration prompt covering all 3 layers (Master Sheet Source Links, Notes + _NoteSourcesDB, and HTML Decks) for the AI agent."),
                ("Stop / Start", "Stops or starts the 5-minute background PDF Book Library Drive polling daemon."),
                ("Report", "Opens engine/state/pdf_library_status.md with the full tracked PDF book list."),
                ("Open Config", "Opens engine/state/pdf_library_watch_config.json (watched Drive folders). Double-click any folder row to open it in Google Drive."),
                ("Book Inventory Cards", "Click Artificial Intelligence, Development, or Coding to instantly filter the book table and Sub-section dropdown."),
                ("📋 Copy Dir", "Copies the full Google Drive directory path of the selected book row."),
                ("Send book(s) to agent", "Copies a targeted prompt for only the books missing Note or HTML deck updates."),
            ]),
            ("Right-Side Docked Tabs (Tasks, Git, Logs, Scan, Feed, Jobs)", "#FAF5FF", "#D8B4FE", "#581C87", [
                ("📋 Tasks", "Shows Pending / Failed watcher tasks (Auto-Fix vs Needs AI) + Completed history. Use To Agent / Complete Selected / Force Complete ALL."),
                ("🐙 Git Sync", "Shows branch, dirty files, ahead/behind counts, recent commits, plus 1-click Pull and Force Push."),
                ("📜 Logs", "Dark terminal log viewer with quick-view buttons for Autopush, Rules, Standards, Sheet Alerts, PDF Report, and Clear."),
                ("🔎 Scan", "Dedicated clean scan verdict screen opened by 'Scan now' with Green/Amber banner, per-item '📋 Copy Fix Prompt' buttons, and '🧹 Clear All'."),
                ("⚡ Feed", "Last 50 multi-agent repository events from .agents_live/FEED.md (12-hour AM/PM)."),
                ("📊 Jobs", "Background job telemetry (last run time, exit code, and 2-stage Scan vs Job status)."),
            ]),
            ("Every Sidebar Watcher & Panel", "#FFFBEB", "#FCD34D", "#92400E", [
                ("⏳ Pending Tasks", "Manual roadmap & improvement queue backed by engine/state/pending_tasks.json (with 📋 Copy & Send Task to Agent)."),
                ("📚 PDF Book Library", "Polls watched Google Drive folders every 5 min and cross-checks books against Source Links, Notes (_NoteSourcesDB), and HTML Decks."),
                ("🐙 GitHub Auto-Push", "Auto-commits, rebases, pulls (every 60s), and pushes changes to origin/main (Rule 91)."),
                ("📜 Universal Rules & Chatlog", "Syncs rules/*.md to GitHub and backs up Git-ignored chat/chatLog.md to Google Drive 'Chatlog (never delete)' (Rule 174)."),
                ("📐 Standards & Sheet ↔ Drive", "Tracks gold-standard drift, monitors Sheet ↔ Drive deletions without auto-deleting (Rule 135/136), and guards Sheet formatting (Rule 177)."),
                ("⚡ Multi-Agent Live Activity", "Logs commits and file changes from all AI agents into .agents_live/FEED.md (Rule 117)."),
                ("📘 Documentation Sync", "Auto-generates documentation/reference/ listing every script and file."),
                ("🗺 Architecture Diagram", "Redraws architecture/ diagrams whenever repo structure or scripts change."),
                ("🛡 Rules Compliance Gate", "Validates .docx notes and slide decks against universal rules before publishing (Rule 110)."),
                ("🎨 Diagram Store & Overlap", "Indexes reusable SVG icons/shapes and checks every diagram for overlapping text or clipped borders (Rules 114–116)."),
            ]),
            ("Google Sheet Gold Standard & Format Guard (Rules 173, 176, 177, 178)", "#ECFEFF", "#67E8F9", "#155E75", [
                ("3 Tabs Total (Rule 178)", "Every new Master Sheet has 2 Visible tabs (1. Outline, Source Links) + 1 Hidden tab (_NoteSourcesDB). ZERO Dashboard or Standards Changelog tabs."),
                ("1. Outline Format", "Frozen Row 1 + Cols A–B; A:L Dark Navy (#0E1729) header; M:T Teal (#0E756E) Source Switcher; ▸ Banners (#0E1729 + Gold #FBD34D); Topic rows Arial 9pt v=top wrap=ON."),
                ("Source Links & _NoteSourcesDB", "Source Links A:H (#91400D Brown header, Google Drive URLs only per Rule 176). _NoteSourcesDB A:L (#334054 Slate, always hidden, powers Ref # ▼ switcher & Watcher)."),
                ("Format Guard (Rule 177)", "Run engine/scripts/audit_sheet_formatting.py --xlsx <file> --sheet ai|dev after any row insert/append until 0 issues found (--emit-fix auto-heals)."),
            ]),
        ]

        for sec_title, s_bg, s_brd, s_fg, items in DOC_SECTIONS:
            box = tk.Frame(doc_card, bg="#FFFFFF", padx=14, pady=12, highlightbackground="#E2E8F0", highlightthickness=1)
            box.pack(fill="x", pady=(0, 10))
            pill = tk.Frame(box, bg=s_bg, padx=10, pady=5, highlightbackground=s_brd, highlightthickness=1)
            pill.pack(fill="x", pady=(0, 8))
            tk.Label(pill, text=sec_title, font=("Segoe UI", 10, "bold"), fg=s_fg, bg=s_bg, anchor="w").pack(anchor="w")
            for k, desc in items:
                r = tk.Frame(box, bg="#FFFFFF")
                r.pack(fill="x", pady=3)
                tk.Label(r, text=k, font=("Segoe UI", 9, "bold"), fg="#0F172A", bg="#F8FAFC", width=26, anchor="w", padx=8, pady=3).pack(side="left", anchor="n")
                lbl_d = tk.Label(r, text=desc, font=("Segoe UI", 9), fg="#334155", bg="#FFFFFF", anchor="w", justify="left", wraplength=480)
                lbl_d.pack(side="left", fill="x", expand=True, padx=(10, 0))
                box.bind("<Configure>", lambda e, l=lbl_d: l.configure(wraplength=max(240, e.width - 240)), add="+")

        # ── PANEL: 📖 DOCUMENTATION (Bottom Sidebar Tab) ──────────────────────
        doc_card = tk.Frame(self.cards_frame, bg="#F6F7FB")
        self._panels["documentation"] = doc_card

        doc_hdr = tk.Frame(doc_card, bg="#F6F7FB")
        doc_hdr.pack(fill="x", pady=(0, 10))
        tk.Label(doc_hdr, text="HELP & REFERENCE", font=("Segoe UI", 8, "bold"), fg="#4F46E5", bg="#F6F7FB").pack(anchor="w")
        doc_title_row = tk.Frame(doc_hdr, bg="#F6F7FB")
        doc_title_row.pack(fill="x")
        tk.Label(doc_title_row, text="📖 Documentation & Control Guide", font=("Segoe UI", 18, "bold"), fg="#0F172A", bg="#F6F7FB").pack(side="left")
        self._btn(
            doc_title_row, "📐 Sheet Gold Standard", "#0E756E",
            lambda: self._open_file(REPO_ROOT / "documentation" / "sheet-gold-standard.md"),
            px=10, py=4, font_sz=8,
        ).pack(side="right", padx=(6, 0))
        self._btn(
            doc_title_row, "📄 Open Full Guide (MD)", "#334155",
            lambda: self._open_file(REPO_ROOT / "documentation" / "watcher-control-guide.md"),
            px=10, py=4, font_sz=8,
        ).pack(side="right")
        tk.Label(
            doc_hdr,
            text="What every button, right-side tab, background watcher, and Google Sheet standard does.",
            font=("Segoe UI", 9), fg="#64748B", bg="#F6F7FB",
        ).pack(anchor="w", pady=(2, 0))

        DOC_SECTIONS = [
            ("Top Toolbar Buttons (Global Controls)", "#EFF6FF", "#93C5FD", "#1E3A8A", [
                ("▶ Start All (9)", "Starts all 9 background watcher daemons silently (safe to click anytime)."),
                ("■ Stop All", "Cleanly stops all running background watcher processes."),
                ("🔎 Force Scan ALL (9)", "Runs an immediate one-shot scan across all 9 watchers instead of waiting for timers."),
                ("↻ Refresh", "Reloads live PIDs, pending queues, Git status, and PDF book snapshots immediately."),
                ("☑ Auto-Heal (R168)", "Automatically fixes safe deterministic issues (dirty Git sync, stopped daemons, auto-fix checks)."),
                ("☑ Auto (3s)", "Auto-refreshes the UI every 3 seconds from local state files."),
            ]),
            ("Library Dashboard Buttons (📚 PDF Book Library)", "#F0FDF4", "#86EFAC", "#166534", [
                ("Scan now", "Scans all saved Google Drive directories, switches right panel to 🔎 Scan, and shows green '✓ No New Book Found' or amber '📚 N New Book(s) Found'."),
                ("Force complete", "Builds a complete integration prompt covering all 3 layers (Master Sheet Source Links, Notes + _NoteSourcesDB, and HTML Decks) for the AI agent."),
                ("Stop / Start", "Stops or starts the 5-minute background PDF Book Library Drive polling daemon."),
                ("Report", "Opens engine/state/pdf_library_status.md with the full tracked PDF book list."),
                ("Open Config", "Opens engine/state/pdf_library_watch_config.json (watched Drive folders). Double-click any folder row to open it in Google Drive."),
                ("Book Inventory Cards", "Click Artificial Intelligence, Development, or Coding to instantly filter the book table and Sub-section dropdown."),
                ("📋 Copy Dir", "Copies the full Google Drive directory path of the selected book row."),
                ("Send book(s) to agent", "Copies a targeted prompt for only the books missing Note or HTML deck updates."),
            ]),
            ("Right-Side Docked Tabs (Tasks, Git, Logs, Scan, Feed, Jobs)", "#FAF5FF", "#D8B4FE", "#581C87", [
                ("📋 Tasks", "Shows Pending / Failed watcher tasks (Auto-Fix vs Needs AI) + Completed history. Use To Agent / Complete Selected / Force Complete ALL."),
                ("🐙 Git Sync", "Shows branch, dirty files, ahead/behind counts, recent commits, plus 1-click Pull and Force Push."),
                ("📜 Logs", "Dark terminal log viewer with quick-view buttons for Autopush, Rules, Standards, Sheet Alerts, PDF Report, and Clear."),
                ("🔎 Scan", "Dedicated clean scan verdict screen opened by 'Scan now' with Green/Amber banner, per-item '📋 Copy Fix Prompt' buttons, and '🧹 Clear All'."),
                ("⚡ Feed", "Last 50 multi-agent repository events from .agents_live/FEED.md (12-hour AM/PM)."),
                ("📊 Jobs", "Background job telemetry (last run time, exit code, and 2-stage Scan vs Job status)."),
            ]),
            ("Every Sidebar Watcher & Panel", "#FFFBEB", "#FCD34D", "#92400E", [
                ("⏳ Pending Tasks", "Manual roadmap & improvement queue backed by engine/state/pending_tasks.json (with 📋 Copy & Send Task to Agent)."),
                ("📚 PDF Book Library", "Polls watched Google Drive folders every 5 min and cross-checks books against Source Links, Notes (_NoteSourcesDB), and HTML Decks."),
                ("🐙 GitHub Auto-Push", "Auto-commits, rebases, pulls (every 60s), and pushes changes to origin/main (Rule 91)."),
                ("📜 Universal Rules & Chatlog", "Syncs rules/*.md to GitHub and backs up Git-ignored chat/chatLog.md to Google Drive 'Chatlog (never delete)' (Rule 174)."),
                ("📐 Standards & Sheet ↔ Drive", "Tracks gold-standard drift, monitors Sheet ↔ Drive deletions without auto-deleting (Rule 135/136), and guards Sheet formatting (Rule 177)."),
                ("⚡ Multi-Agent Live Activity", "Logs commits and file changes from all AI agents into .agents_live/FEED.md (Rule 117)."),
                ("📘 Documentation Sync", "Auto-generates documentation/reference/ listing every script and file."),
                ("🗺 Architecture Diagram", "Redraws architecture/ diagrams whenever repo structure or scripts change."),
                ("🛡 Rules Compliance Gate", "Validates .docx notes and slide decks against universal rules before publishing (Rule 110)."),
                ("🎨 Diagram Store & Overlap", "Indexes reusable SVG icons/shapes and checks every diagram for overlapping text or clipped borders (Rules 114–116)."),
            ]),
            ("Google Sheet Gold Standard & Format Guard (Rules 173, 176, 177, 178)", "#ECFEFF", "#67E8F9", "#155E75", [
                ("3 Tabs Total (Rule 178)", "Every new Master Sheet has 2 Visible tabs (1. Outline, Source Links) + 1 Hidden tab (_NoteSourcesDB). ZERO Dashboard or Standards Changelog tabs."),
                ("1. Outline Format", "Frozen Row 1 + Cols A–B; A:L Dark Navy (#0E1729) header; M:T Teal (#0E756E) Source Switcher; ▸ Banners (#0E1729 + Gold #FBD34D); Topic rows Arial 9pt v=top wrap=ON."),
                ("Source Links & _NoteSourcesDB", "Source Links A:H (#91400D Brown header, Google Drive URLs only per Rule 176). _NoteSourcesDB A:L (#334054 Slate, always hidden, powers Ref # ▼ switcher & Watcher)."),
                ("Format Guard (Rule 177)", "Run engine/scripts/audit_sheet_formatting.py --xlsx <file> --sheet ai|dev after any row insert/append until 0 issues found (--emit-fix auto-heals)."),
            ]),
        ]

        for sec_title, s_bg, s_brd, s_fg, items in DOC_SECTIONS:
            box = tk.Frame(doc_card, bg="#FFFFFF", padx=14, pady=12, highlightbackground="#E2E8F0", highlightthickness=1)
            box.pack(fill="x", pady=(0, 10))
            pill = tk.Frame(box, bg=s_bg, padx=10, pady=5, highlightbackground=s_brd, highlightthickness=1)
            pill.pack(fill="x", pady=(0, 8))
            tk.Label(pill, text=sec_title, font=("Segoe UI", 10, "bold"), fg=s_fg, bg=s_bg, anchor="w").pack(anchor="w")
            for k, desc in items:
                r = tk.Frame(box, bg="#FFFFFF")
                r.pack(fill="x", pady=3)
                tk.Label(r, text=k, font=("Segoe UI", 9, "bold"), fg="#0F172A", bg="#F8FAFC", width=26, anchor="w", padx=8, pady=3).pack(side="left", anchor="n")
                lbl_d = tk.Label(r, text=desc, font=("Segoe UI", 9), fg="#334155", bg="#FFFFFF", anchor="w", justify="left", wraplength=480)
                lbl_d.pack(side="left", fill="x", expand=True, padx=(10, 0))
                box.bind("<Configure>", lambda e, l=lbl_d: l.configure(wraplength=max(240, e.width - 240)), add="+")

        # ── RIGHT DOCKED PANEL (Locked 40% Ratio): Tasks, Git & Console ──────
        right_wrap = tk.Frame(self._content_grid, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1)
        right_wrap.grid(row=0, column=2, sticky="nsew")
        right_wrap.pack_propagate(False)

        self.nb = ttk.Notebook(right_wrap)
        self.nb.pack(fill="both", expand=True, padx=6, pady=6)

        # TAB 1: Completed vs. Incomplete Watcher Tasks (Crisp short tab label so all 5 tabs ALWAYS fit!)
        t_tasks = tk.Frame(self.nb, bg="#FFFFFF", padx=8, pady=8)
        self.nb.add(t_tasks, text="📋 Tasks")

        fbar = tk.Frame(t_tasks, bg="#F8FAFC", padx=8, pady=5, highlightbackground="#E2E8F0", highlightthickness=1)
        fbar.pack(fill="x", pady=(0, 6))
        tk.Label(fbar, text="Filter:", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#F8FAFC").pack(side="left")
        filter_cb = ttk.Combobox(
            fbar, textvariable=self.task_filter, state="readonly", width=24,
            values=["All Watchers", *ALL_WATCHER_TITLES],
        )
        filter_cb.pack(side="left", padx=(6, 8))
        filter_cb.bind("<<ComboboxSelected>>", lambda e: self._render_task_tables())
        self._btn(fbar, "Show All", "#475569", lambda: (self.task_filter.set("All Watchers"), self._render_task_tables()), px=7, py=3, font_sz=8).pack(side="left")

        # Dedicated Pending-Task Force Complete Action Bar right above Incomplete Table (Individual + ALL)
        act_bar = tk.Frame(t_tasks, bg="#FFF7ED", padx=8, pady=5, highlightbackground="#FDBA74", highlightthickness=1)
        act_bar.pack(fill="x", pady=(0, 6))
        tk.Label(act_bar, text="Pending:", font=("Segoe UI", 9, "bold"), fg="#9A3412", bg="#FFF7ED").pack(side="left")
        self._btn(act_bar, "⚡ Force Complete ALL", "#DC2626", self.force_complete_all_pending, px=8, py=4, font_sz=8).pack(side="right", padx=(5, 0))
        self._btn(act_bar, "⚡ Complete Selected", "#059669", self.force_selected_incomplete_task, px=8, py=4, font_sz=8).pack(side="right", padx=(5, 0))
        self._btn(act_bar, "🤖 To Agent", "#7C3AED", self.send_selected_task_to_agent, px=8, py=4, font_sz=8).pack(side="right")

        vsplit = tk.Frame(t_tasks, bg="#FFFFFF")
        vsplit.pack(fill="both", expand=True)
        vsplit.grid_columnconfigure(0, weight=1)
        vsplit.grid_rowconfigure(0, weight=44, uniform="taskpane")
        vsplit.grid_rowconfigure(1, weight=0, minsize=6)
        vsplit.grid_rowconfigure(2, weight=56, uniform="taskpane")

        # BOX 1: Operational Watcher / System Fixes (NO book-to-note items mixed in!)
        inc_frame = tk.Frame(vsplit, bg="#FFFFFF")
        inc_frame.grid(row=0, column=0, sticky="nsew")
        inc_frame.pack_propagate(False)
        inc_hdr = tk.Frame(inc_frame, bg="#FEF2F2", padx=8, pady=5, highlightbackground="#FECACA", highlightthickness=1)
        inc_hdr.pack(fill="x")
        self.inc_hdr_var = tk.StringVar(value="❌ Watcher & System Pending / Failed Fixes (0)")
        tk.Label(inc_hdr, textvariable=self.inc_hdr_var, font=("Segoe UI", 9, "bold"), fg="#991B1B", bg="#FEF2F2").pack(side="left")

        inc_wrap = tk.Frame(inc_frame, bg="#FFFFFF")
        inc_wrap.pack(fill="both", expand=True, pady=(3, 0))
        inc_wrap.grid_columnconfigure(0, weight=1)
        inc_wrap.grid_rowconfigure(0, weight=1)
        self.inc_tree = ttk.Treeview(inc_wrap, columns=("status", "solver", "watcher", "task", "ts"), show="headings", selectmode="browse")
        self.inc_tree.heading("status", text="Status")
        self.inc_tree.heading("solver", text="Fix By")
        self.inc_tree.heading("watcher", text="Watcher")
        self.inc_tree.heading("task", text="Watcher / System Issue")
        self.inc_tree.heading("ts", text="Detected (12h)")
        self.inc_tree.column("status", width=72, minwidth=72, stretch=False)
        self.inc_tree.column("solver", width=92, minwidth=92, stretch=False, anchor="center")
        self.inc_tree.column("watcher", width=190, minwidth=190, stretch=False)
        self.inc_tree.column("task", width=520, minwidth=520, stretch=False)
        self.inc_tree.column("ts", width=155, minwidth=155, stretch=False)
        self.inc_tree.tag_configure("FAILED", background="#FEE2E2", foreground="#991B1B")
        self.inc_tree.tag_configure("PENDING", background="#FEF3C7", foreground="#92400E")
        self.inc_tree.tag_configure("ALERT", background="#FFEDD5", foreground="#9A3412")
        self.inc_tree.tag_configure("STOPPED", background="#F1F5F9", foreground="#475569")
        self.inc_tree.tag_configure("CLEAN", background="#ECFDF5", foreground="#065F46")
        inc_vsb = ttk.Scrollbar(inc_wrap, orient="vertical", command=self.inc_tree.yview)
        inc_hsb = ttk.Scrollbar(inc_wrap, orient="horizontal", command=self.inc_tree.xview)
        self.inc_tree.configure(yscrollcommand=inc_vsb.set, xscrollcommand=inc_hsb.set)
        self.inc_tree.grid(row=0, column=0, sticky="nsew")
        inc_vsb.grid(row=0, column=1, sticky="ns")
        inc_hsb.grid(row=1, column=0, sticky="ew")
        self.inc_tree.bind("<Shift-MouseWheel>", lambda e, t=self.inc_tree: (t.xview_scroll(int(-1 * (e.delta / 120)), "units"), "break")[1])
        self._bind_tree_copy_menu(self.inc_tree, is_incomplete=True)

        # BOX 2: Completed Previous Tasks
        done_frame = tk.Frame(vsplit, bg="#FFFFFF")
        done_frame.grid(row=2, column=0, sticky="nsew")
        done_frame.pack_propagate(False)
        done_hdr = tk.Frame(done_frame, bg="#ECFDF5", padx=8, pady=5, highlightbackground="#A7F3D0", highlightthickness=1)
        done_hdr.pack(fill="x", pady=(3, 0))
        self.done_hdr_var = tk.StringVar(value="✅ Completed Previous Tasks (0)")
        tk.Label(done_hdr, textvariable=self.done_hdr_var, font=("Segoe UI", 9, "bold"), fg="#065F46", bg="#ECFDF5").pack(side="left")

        done_wrap = tk.Frame(done_frame, bg="#FFFFFF")
        done_wrap.pack(fill="both", expand=True, pady=(3, 0))
        done_wrap.grid_columnconfigure(0, weight=1)
        done_wrap.grid_rowconfigure(0, weight=1)
        self.done_tree = ttk.Treeview(done_wrap, columns=("ts", "watcher", "task"), show="headings", selectmode="browse")
        self.done_tree.heading("ts", text="Completed At (12h)")
        self.done_tree.heading("watcher", text="Watcher")
        self.done_tree.heading("task", text="Completed Task")
        self.done_tree.column("ts", width=155, minwidth=155, stretch=False)
        self.done_tree.column("watcher", width=200, minwidth=200, stretch=False)
        self.done_tree.column("task", width=560, minwidth=560, stretch=False)
        self.done_tree.tag_configure("even", background="#FFFFFF", foreground="#0F172A")
        self.done_tree.tag_configure("odd", background="#F8FAFC", foreground="#0F172A")
        done_vsb = ttk.Scrollbar(done_wrap, orient="vertical", command=self.done_tree.yview)
        done_hsb = ttk.Scrollbar(done_wrap, orient="horizontal", command=self.done_tree.xview)
        self.done_tree.configure(yscrollcommand=done_vsb.set, xscrollcommand=done_hsb.set)
        self.done_tree.grid(row=0, column=0, sticky="nsew")
        done_vsb.grid(row=0, column=1, sticky="ns")
        done_hsb.grid(row=1, column=0, sticky="ew")
        self.done_tree.bind("<Shift-MouseWheel>", lambda e, t=self.done_tree: (t.xview_scroll(int(-1 * (e.delta / 120)), "units"), "break")[1])
        self._bind_tree_copy_menu(self.done_tree)

        # TAB 2: Pending Git & Unsynced Changes
        t_git = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_git, text="🔍 Git Sync")

        gbar = tk.Frame(t_git, bg="#FFFFFF")
        gbar.pack(fill="x", pady=(0, 8))
        self._btn(gbar, "⚡ Commit & Push", "#1D4ED8", self.force_git_sync, px=9, py=4, font_sz=8).pack(side="right")
        self.git_summary_var = tk.StringVar(value="Checking repository…")
        tk.Label(gbar, textvariable=self.git_summary_var, font=("Segoe UI", 9, "bold"), fg="#0F172A", bg="#FFFFFF", anchor="w").pack(side="left", fill="x", expand=True)

        tk.Label(t_git, text="Modified / Untracked / Unsynced Files (git status --porcelain):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.git_dirty_box = tk.Text(t_git, height=13, font=("Consolas", 9), bg="#0B1220", fg="#FDE68A", insertbackground="#FFFFFF", relief="flat", padx=10, pady=8, wrap="none")
        self.git_dirty_box.pack(fill="both", expand=True, pady=(4, 10))
        self._bind_text_copy_menu(self.git_dirty_box)

        tk.Label(t_git, text="Latest 12 Commits on Repo (12-hour AM/PM):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w")
        self.git_log_box = tk.Text(t_git, height=12, font=("Consolas", 9), bg="#F8FAFC", fg="#0F172A", relief="solid", bd=1, padx=8, pady=6, wrap="none")
        self.git_log_box.pack(fill="both", expand=True, pady=(4, 0))
        self._bind_text_copy_menu(self.git_log_box)

        # TAB 3: Live Command Console & Log Viewer
        t_con = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_con, text="📜 Logs")

        cbar = tk.Frame(t_con, bg="#FFFFFF")
        cbar.pack(fill="x", pady=(0, 6))
        self._btn(cbar, "Autopush", "#334155", lambda: self.show_file_in_console(HOME_DIR / "github_autopush_watcher.log", "GitHub Autopush Log"), px=5, py=4, font_sz=8).pack(side="left", padx=1)
        self._btn(cbar, "Rules", "#334155", lambda: self.show_file_in_console(HOME_DIR / "universal_rules_watcher.log", "Universal Rules Log"), px=5, py=4, font_sz=8).pack(side="left", padx=1)
        self._btn(cbar, "Standards", "#334155", lambda: self.show_file_in_console(REPO_ROOT / "documentation" / "standards-sync-status.md", "Standards Sync Status"), px=5, py=4, font_sz=8).pack(side="left", padx=1)
        self._btn(cbar, "Alerts", "#334155", lambda: self.show_file_in_console(STATE_DIR / "sheet_drive_sync_alerts.md", "Sheet <-> Drive Deletion Alerts"), px=5, py=4, font_sz=8).pack(side="left", padx=1)
        self._btn(cbar, "PDF Report", "#334155", lambda: self.show_file_in_console(STATE_DIR / "pdf_library_status.md", "PDF Library Status"), px=5, py=4, font_sz=8).pack(side="left", padx=1)
        self._btn(cbar, "Clear", "#94A3B8", self.clear_console, px=6, py=4, font_sz=8).pack(side="right")

        self.console = tk.Text(t_con, font=("Consolas", 9), bg="#0B1220", fg="#E2E8F0", insertbackground="#FFFFFF", relief="flat", padx=10, pady=8, wrap="word")
        csb = ttk.Scrollbar(t_con, orient="vertical", command=self.console.yview)
        self.console.configure(yscrollcommand=csb.set)
        self.console.pack(side="left", fill="both", expand=True)
        csb.pack(side="right", fill="y")
        self._bind_text_copy_menu(self.console)

        # TAB 6 (Clean Dedicated PDF Scan Status Panel — opened automatically by "Scan now"!)
        t_scan = tk.Frame(self.nb, bg="#FFFFFF", padx=14, pady=14)
        self._scan_tab = t_scan
        self.nb.add(t_scan, text="🔎 Scan")

        self.scan_banner = tk.Frame(t_scan, bg="#EFF6FF", padx=16, pady=16, highlightbackground="#93C5FD", highlightthickness=2)
        self.scan_banner.pack(fill="x", pady=(0, 10))
        self.scan_banner_title = tk.Label(self.scan_banner, text="Ready to scan", font=("Segoe UI", 16, "bold"), fg="#1E3A8A", bg="#EFF6FF", anchor="w")
        self.scan_banner_title.pack(anchor="w")
        self.scan_banner_sub = tk.Label(self.scan_banner, text="Click 'Scan now' to check all watched Google Drive directories for new books.", font=("Segoe UI", 9), fg="#1E40AF", bg="#EFF6FF", anchor="w", justify="left")
        self.scan_banner_sub.pack(anchor="w", pady=(4, 0))
        t_scan.bind("<Configure>", lambda e, l=self.scan_banner_sub: l.configure(wraplength=max(200, e.width - 70)))

        # Per-item Fix Action Strip (shows individual Copy Fix Prompt button for each pending item!)
        self.scan_fixes_wrap = tk.Frame(t_scan, bg="#FFFFFF")
        self.scan_fixes_wrap.pack(fill="x", pady=(0, 8))

        scan_hdr_row = tk.Frame(t_scan, bg="#FFFFFF")
        scan_hdr_row.pack(fill="x", pady=(2, 4))
        tk.Label(scan_hdr_row, text="SCAN OUTPUT", font=("Segoe UI", 8, "bold"), fg="#64748B", bg="#FFFFFF").pack(side="left")
        tk.Button(
            scan_hdr_row,
            text="🧹 Clear All",
            command=self._clear_scan_panel,
            bg="#F1F5F9",
            fg="#334155",
            activebackground="#E2E8F0",
            activeforeground="#0F172A",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            padx=10,
            pady=2,
            cursor="hand2",
        ).pack(side="right")
        self.scan_output_box = tk.Text(t_scan, font=("Segoe UI", 10), bg="#F8FAFC", fg="#0F172A", relief="solid", bd=1, padx=12, pady=10, wrap="word", state="disabled")
        scan_sb = ttk.Scrollbar(t_scan, orient="vertical", command=self.scan_output_box.yview)
        self.scan_output_box.configure(yscrollcommand=scan_sb.set)
        self.scan_output_box.pack(side="left", fill="both", expand=True)
        scan_sb.pack(side="right", fill="y")
        self._bind_text_copy_menu(self.scan_output_box)

        # TAB 4: Live Activity Feed
        t_feed = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=10)
        self.nb.add(t_feed, text="⚡ Feed")
        tk.Label(t_feed, text="Last 50 Repository Events (12-hour AM/PM — newest at top):", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#FFFFFF").pack(anchor="w", pady=(0, 6))
        self.feed_box = tk.Text(t_feed, font=("Consolas", 9), bg="#0F172A", fg="#A7F3D0", relief="flat", padx=10, pady=8, wrap="word")
        fsb = ttk.Scrollbar(t_feed, orient="vertical", command=self.feed_box.yview)
        self.feed_box.configure(yscrollcommand=fsb.set)
        self.feed_box.pack(side="left", fill="both", expand=True)
        fsb.pack(side="right", fill="y")
        self._bind_text_copy_menu(self.feed_box)

        # TAB 5: Watcher Jobs & Duties Guide (Fixed 46% compact table / 54% wrapped detail viewer — zero horizontal clipping)
        t_jobs = tk.Frame(self.nb, bg="#FFFFFF", padx=10, pady=8)
        self.nb.add(t_jobs, text="📖 Jobs")

        j_title = tk.Label(
            t_jobs,
            text="All 9 Watchers — Click any watcher below to read its exact Scan & Real Job checklist:",
            font=("Segoe UI", 9, "bold"), fg="#0F172A", bg="#FFFFFF", anchor="w", justify="left",
        )
        j_title.pack(fill="x", pady=(0, 6))
        t_jobs.bind("<Configure>", lambda e, l=j_title: l.configure(wraplength=max(260, e.width - 28)))

        jsplit = tk.Frame(t_jobs, bg="#FFFFFF")
        jsplit.pack(fill="both", expand=True)
        jsplit.grid_columnconfigure(0, weight=1)
        jsplit.grid_rowconfigure(0, weight=46, uniform="jobpane")
        jsplit.grid_rowconfigure(1, weight=0, minsize=6)
        jsplit.grid_rowconfigure(2, weight=54, uniform="jobpane")

        jwrap = tk.Frame(jsplit, bg="#FFFFFF", highlightbackground="#CBD5E1", highlightthickness=1)
        jwrap.grid(row=0, column=0, sticky="nsew")
        jwrap.pack_propagate(False)
        self.jobs_tree = ttk.Treeview(jwrap, columns=("watcher", "scan_st", "job_st"), show="headings", selectmode="browse")
        self.jobs_tree.heading("watcher", text="Watcher (Click for Full Job Details)")
        self.jobs_tree.heading("scan_st", text="1. Scan")
        self.jobs_tree.heading("job_st", text="2. Job Done?")
        self.jobs_tree.column("watcher", width=240, minwidth=150, stretch=True)
        self.jobs_tree.column("scan_st", width=92, minwidth=80, stretch=False, anchor="center")
        self.jobs_tree.column("job_st", width=110, minwidth=92, stretch=False, anchor="center")
        self.jobs_tree.tag_configure("all_ok", background="#ECFDF5", foreground="#065F46")
        self.jobs_tree.tag_configure("job_pending", background="#FEF3C7", foreground="#92400E")
        self.jobs_tree.tag_configure("stopped", background="#F1F5F9", foreground="#475569")
        jsb = ttk.Scrollbar(jwrap, orient="vertical", command=self.jobs_tree.yview)
        self.jobs_tree.configure(yscrollcommand=jsb.set)
        self.jobs_tree.pack(side="left", fill="both", expand=True)
        jsb.pack(side="right", fill="y")
        self.jobs_tree.bind("<<TreeviewSelect>>", self._on_job_row_select)
        self._bind_tree_copy_menu(self.jobs_tree)

        jdet_frame = tk.Frame(jsplit, bg="#FFFFFF")
        jdet_frame.grid(row=2, column=0, sticky="nsew")
        jdet_frame.pack_propagate(False)
        tk.Label(jdet_frame, text="Selected Watcher — All Tasks (1, 2, 3… · [Script Auto] vs. [Needs AI]):", font=("Segoe UI", 9, "bold"), fg="#1E3A8A", bg="#EFF6FF", anchor="w", padx=8, pady=5).pack(fill="x")
        jbox_wrap = tk.Frame(jdet_frame, bg="#FFFFFF")
        jbox_wrap.pack(fill="both", expand=True, pady=(3, 0))
        self.job_detail_box = tk.Text(jbox_wrap, font=("Segoe UI", 9), bg="#F8FAFC", fg="#0F172A", relief="solid", bd=1, padx=10, pady=8, wrap="word")
        self.job_detail_box.tag_configure("auto_tag", foreground="#047857", font=("Segoe UI", 9, "bold"))
        self.job_detail_box.tag_configure("ai_tag", foreground="#6D28D9", font=("Segoe UI", 9, "bold"))
        self.job_detail_box.tag_configure("hdr", foreground="#0F172A", font=("Segoe UI", 10, "bold"))
        jbox_sb = ttk.Scrollbar(jbox_wrap, orient="vertical", command=self.job_detail_box.yview)
        self.job_detail_box.configure(yscrollcommand=jbox_sb.set)
        self.job_detail_box.pack(side="left", fill="both", expand=True)
        jbox_sb.pack(side="right", fill="y")
        self._bind_text_copy_menu(self.job_detail_box)
        self._show_job_detail(PDF_WATCHER_TITLE)

    def _build_footer(self) -> None:
        ftr = tk.Frame(self.root, bg="#0F172A", padx=18, pady=7)
        ftr.pack(fill="x")
        tk.Label(ftr, text=f"Repo: {REPO_ROOT}", font=("Segoe UI", 9), fg="#CBD5E1", bg="#0F172A").pack(side="left")
        self._btn(ftr, "📂 Open Repo Folder", "#1E293B", lambda: os.startfile(str(REPO_ROOT)), px=10, py=3, font_sz=8).pack(side="right", padx=(8, 0))
        self.clock_var = tk.StringVar(value="Last refresh: —")
        tk.Label(ftr, textvariable=self.clock_var, font=("Consolas", 9), fg="#7DD3FC", bg="#0F172A").pack(side="right")

    def _show_job_detail(self, title: str) -> None:
        info = JOB_BY_TITLE.get(title)
        if not info:
            return
        self.job_detail_box.configure(state="normal")
        self.job_detail_box.delete("1.0", "end")
        self.job_detail_box.insert("end", f"{info['title']}  ({info['script']})  —  {len(info['tasks'])} Total Tasks\n", "hdr")
        self.job_detail_box.insert("end", "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n")
        for t in info["tasks"]:
            if "[Script Auto]" in t:
                pre, post = t.split("[Script Auto]", 1)
                self.job_detail_box.insert("end", pre)
                self.job_detail_box.insert("end", "[Script Auto]", "auto_tag")
                self.job_detail_box.insert("end", post + "\n\n")
            elif "[Needs AI]" in t:
                pre, post = t.split("[Needs AI]", 1)
                self.job_detail_box.insert("end", pre)
                self.job_detail_box.insert("end", "[Needs AI]", "ai_tag")
                self.job_detail_box.insert("end", post + "\n\n")
            else:
                self.job_detail_box.insert("end", t + "\n\n")
        self.job_detail_box.configure(state="disabled")

    def _on_job_row_select(self, _event=None) -> None:
        sel = self.jobs_tree.selection()
        if not sel:
            return
        vals = self.jobs_tree.item(sel[0], "values")
        if vals:
            self._show_job_detail(vals[0])

    # ── Task Filter & Fix Helpers ──────────────────────────────────────────
    def focus_watcher_tasks(self, watcher_title: str) -> None:
        self.task_filter.set(watcher_title)
        self._select_panel("audit")
        self.nb.select(0)
        self._render_task_tables()

    def send_missing_book_to_agent(self) -> None:
        """Dispatch the selected missing Book -> Note update (or all missing books) directly to Antigravity."""
        sel = self.bn_tree.selection()
        if sel:
            vals = self.bn_tree.item(sel[0], "values")
            if not vals or vals[0] == "✓":
                self.action_var.set("✓ All books are already integrated into notes")
                return
            task_desc = f"Integrate book '{vals[2]}' ({vals[3]}, {vals[4]}) into written note(s): {vals[1]} and log in _NoteSourcesDB (Rule 167)."
        else:
            bnp = self.last_audit.get("book_note_pending", [])
            if not bnp:
                self.action_var.set("✓ No books pending note integration")
                return
            sample = "; ".join(f"{b['title']} (missing {b['missing']})" for b in bnp[:5])
            extra = f" (+{len(bnp)-5} more)" if len(bnp) > 5 else ""
            task_desc = f"Integrate {len(bnp)} newly added PDF book(s) into their related written notes & _NoteSourcesDB: {sample}{extra}"
        self.nb.select(2)
        self._log_console(f"\n[{_now_12h_time()}] 📚🤖 BOOK → NOTE UPDATE SENT TO AGENT:\n  {task_desc}\n")
        self._dispatch_prompt_to_agent(PDF_WATCHER_TITLE, "PENDING", task_desc, _now_12h_full())

    def _format_pending_task_prompt(self, t: dict) -> str:
        tid = t.get("id", "?")
        title = str(t.get("title") or "Untitled Task")
        obj = str(t.get("objective") or "").strip()
        why = str(t.get("why") or "").strip()
        added = _to_12h(str(t.get("added_on") or ""))
        lines = [
            f"Please implement Pending Task #{tid}: {title}",
        ]
        if obj:
            lines.append(f"Objective: {obj}")
        if why and why != obj:
            lines.append(f"Reason / Why: {why}")
        if added:
            lines.append(f"Added On: {added}")
        lines.append("After completing and verifying it, mark Task #" + str(tid) + " as DONE in engine/state/pending_tasks.json.")
        return "\n".join(lines)

    def copy_pending_task_prompt(self, task: dict | None = None) -> None:
        if task is None:
            pfile = STATE_DIR / "pending_tasks.json"
            if not pfile.exists():
                self.action_var.set("No pending_tasks.json found")
                return
            data = json.loads(pfile.read_text(encoding="utf-8-sig"))
            pend = [t for t in data.get("tasks", []) if str(t.get("status", "")).upper() == "PENDING"]
            if not pend:
                self.action_var.set("✓ Zero Pending Tasks to copy!")
                return
            prompt = "\n\n---\n\n".join(self._format_pending_task_prompt(t) for t in pend)
            label = f"{len(pend)} pending task(s)"
        else:
            prompt = self._format_pending_task_prompt(task)
            label = f"Task #{task.get('id')} ({task.get('title')})"
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt)
            self.root.update_idletasks()
            self.action_var.set(f"📋 Copied {label} to clipboard — paste straight into prompt!")
        except Exception as exc:
            self.action_var.set(f"Clipboard copy failed: {exc}")

    def send_pending_task_to_agent(self) -> None:
        pfile = STATE_DIR / "pending_tasks.json"
        if not pfile.exists():
            self.action_var.set("No pending_tasks.json found")
            return
        data = json.loads(pfile.read_text(encoding="utf-8-sig"))
        pend = [t for t in data.get("tasks", []) if str(t.get("status", "")).upper() == "PENDING"]
        if not pend:
            self.action_var.set("✓ Zero Pending Tasks!")
            return
        t = pend[0]
        task_desc = f"[Pending Task #{t.get('id')}] {t.get('title')} — Reason: {t.get('why') or t.get('objective')}"
        self.nb.select(2)
        self._log_console(f"\n[{_now_12h_time()}] ⏳🤖 PENDING TASK SENT TO AGENT:\n  {task_desc}\n")
        self._dispatch_prompt_to_agent("Pending Tasks", "PENDING", task_desc, _now_12h_full())

    def _update_pt_wrap(self, card_w: int) -> None:
        avail = max(240, card_w - 310)
        t_w = max(120, int(avail * 0.34))
        r_w = max(160, int(avail * 0.66))
        for idx, lbl in enumerate(getattr(self, "_pt_wrap_labels", [])):
            if lbl.winfo_exists():
                lbl.configure(wraplength=t_w if idx % 2 == 0 else r_w)

    def _render_pending_tasks_card(self) -> None:
        if not hasattr(self, "pt_table_wrap"):
            return
        pfile = STATE_DIR / "pending_tasks.json"
        tasks: list[dict] = []
        if pfile.exists():
            try:
                tasks = list(json.loads(pfile.read_text(encoding="utf-8-sig")).get("tasks", []))
            except Exception:
                tasks = []
        sig = json.dumps(tasks, sort_keys=True, ensure_ascii=False)
        if getattr(self, "_pt_last_sig", None) == sig:
            return
        self._pt_last_sig = sig

        for child in self.pt_table_wrap.winfo_children():
            child.destroy()
        self._pt_wrap_labels = []

        pend_cnt = sum(1 for t in tasks if str(t.get("status", "")).upper() == "PENDING")
        self.pt_hdr_var.set(f"{pend_cnt} Pending · {len(tasks)} Total")
        self._update_nav_badge(
            "pending_tasks",
            "#EF4444" if pend_cnt > 0 else "#10B981",
            f"{pend_cnt}" if pend_cnt > 0 else "✓",
            "#991B1B" if pend_cnt > 0 else "#065F46",
            "#FFFFFF",
        )

        headers = [("#", 4, "center"), ("Title", 28, "w"), ("Reason", 48, "w"), ("Added On", 18, "center"), ("Status", 9, "center"), ("Copy", 8, "center")]
        for col, (htxt, minw, anc) in enumerate(headers):
            weight = 2 if col == 1 else (4 if col == 2 else 0)
            self.pt_table_wrap.columnconfigure(col, weight=weight)
            tk.Label(
                self.pt_table_wrap, text=htxt, font=("Segoe UI", 8, "bold"),
                bg="#F1F5F9", fg="#334155", anchor=anc, padx=8, pady=5,
            ).grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 1, 0), pady=(0, 1))

        if not tasks:
            tk.Label(
                self.pt_table_wrap, text="No pending tasks.", font=("Segoe UI", 9),
                bg="#FFFFFF", fg="#64748B", padx=10, pady=10, anchor="w",
            ).grid(row=1, column=0, columnspan=6, sticky="nsew")
            return

        for r_idx, t in enumerate(tasks, 1):
            st = str(t.get("status", "PENDING")).upper()
            bg = "#FEF2F2" if st == "PENDING" else "#ECFDF5"
            fg = "#991B1B" if st == "PENDING" else "#065F46"
            reason = str(t.get("why") or t.get("objective") or "—")
            added = _to_12h(str(t.get("added_on", "—")))

            tk.Label(self.pt_table_wrap, text=str(t.get("id", r_idx)), font=("Segoe UI", 9, "bold"), bg=bg, fg=fg, padx=6, pady=7, anchor="n").grid(row=r_idx, column=0, sticky="nsew", pady=(0, 1))
            t_lbl = tk.Label(self.pt_table_wrap, text=str(t.get("title", "—")), font=("Segoe UI", 9, "bold"), bg=bg, fg="#0F172A", padx=8, pady=7, anchor="nw", justify="left", wraplength=180)
            t_lbl.grid(row=r_idx, column=1, sticky="nsew", padx=(1, 0), pady=(0, 1))
            r_lbl = tk.Label(self.pt_table_wrap, text=reason, font=("Segoe UI", 9), bg=bg, fg="#334155", padx=8, pady=7, anchor="nw", justify="left", wraplength=340)
            r_lbl.grid(row=r_idx, column=2, sticky="nsew", padx=(1, 0), pady=(0, 1))
            tk.Label(self.pt_table_wrap, text=added, font=("Segoe UI", 8), bg=bg, fg="#475569", padx=6, pady=7, anchor="n").grid(row=r_idx, column=3, sticky="nsew", padx=(1, 0), pady=(0, 1))
            tk.Label(self.pt_table_wrap, text=st, font=("Segoe UI", 8, "bold"), bg=bg, fg=fg, padx=6, pady=7, anchor="n").grid(row=r_idx, column=4, sticky="nsew", padx=(1, 0), pady=(0, 1))
            copy_cell = tk.Frame(self.pt_table_wrap, bg=bg, padx=6, pady=5)
            copy_cell.grid(row=r_idx, column=5, sticky="nsew", padx=(1, 0), pady=(0, 1))
            self._btn(copy_cell, "📋 Copy", "#0D9488", lambda task=t: self.copy_pending_task_prompt(task), px=6, py=2, font_sz=8).pack(anchor="n")
            self._pt_wrap_labels.extend([t_lbl, r_lbl])
        self._update_pt_wrap(max(620, self.pt_table_wrap.winfo_width() + 48))

    def _render_task_tables(self) -> None:
        self._render_pending_tasks_card()
        filt = self.task_filter.get()
        inc_all = self.last_audit.get("incomplete", [])
        bn_all = self.last_audit.get("book_note_pending", [])
        done_all = self.last_audit.get("completed", [])

        inc = inc_all if filt == "All Watchers" else [x for x in inc_all if x["watcher"] == filt]
        done = done_all if filt == "All Watchers" else [x for x in done_all if x["watcher"] == filt]

        scope = "" if filt == "All Watchers" else f"  ·  Filter: {filt}"
        self.inc_hdr_var.set(f"❌ Watcher & System Pending / Failed Fixes ({len(inc)}){scope}")
        self.done_hdr_var.set(f"✅ Completed Previous Tasks ({len(done)}){scope}")

        for item in self.inc_tree.get_children():
            self.inc_tree.delete(item)
        if inc:
            for x in inc:
                self.inc_tree.insert("", "end", values=(x["status"], x["solver"], x["watcher"], x["task"], x["ts"]), tags=(x["status"],))
        else:
            self.inc_tree.insert("", "end", values=("OK", "✓ Done", filt, "✓ Zero watcher/system fixes pending!", "—"), tags=("CLEAN",))

        self._render_bn_filtered_table()

        for item in self.done_tree.get_children():
            self.done_tree.delete(item)
        if done:
            for idx, x in enumerate(done):
                tag = "even" if idx % 2 == 0 else "odd"
                self.done_tree.insert("", "end", values=(x["ts"], x["watcher"], x["task"]), tags=(tag,))
        else:
            self.done_tree.insert("", "end", values=("—", filt, "No completed tasks logged for this filter yet."), tags=("even",))

    def _refresh_pdf_dropdown_counts(self) -> None:
        """Populate Subject and Sub-Section dropdowns with exact live book counts from all tracked PDFs."""
        books = self._last_pdf_all_books or self._last_pdf_recent_books
        cur_subj = _strip_count_label(self.pdf_subj_var.get())
        cur_sub = _strip_count_label(self.pdf_subsec_var.get())

        subj_counts: dict[str, int] = {"All": len(books)}
        for s in SUBJECT_SUBSECTIONS:
            if s != "All":
                subj_counts[s] = 0
        for b in books:
            bs = b.get("subject") or _infer_book_subject_subsection(b)[0]
            subj_counts[bs] = subj_counts.get(bs, 0) + 1

        subj_vals = [f"{s} ({subj_counts.get(s, 0)})" for s in SUBJECT_SUBSECTIONS]
        self.pdf_subj_cb.configure(values=subj_vals)
        matched_subj = next((v for v in subj_vals if _strip_count_label(v) == cur_subj), subj_vals[0])
        self.pdf_subj_var.set(matched_subj)

        # Build Sub-Section counts under selected Subject
        sel_subj = _strip_count_label(matched_subj)
        sub_pool = [b for b in books if sel_subj == "All" or (b.get("subject") or _infer_book_subject_subsection(b)[0]) == sel_subj]
        sub_counts: dict[str, int] = {"All": len(sub_pool)}
        base_opts = list(SUBJECT_SUBSECTIONS.get(sel_subj, ["All"]))
        for b in sub_pool:
            bsub = b.get("subsection") or _infer_book_subject_subsection(b)[1]
            sub_counts[bsub] = sub_counts.get(bsub, 0) + 1
            if bsub and bsub not in base_opts:
                base_opts.append(bsub)

        sub_vals = []
        for opt in base_opts:
            if opt == "All":
                cnt = sub_counts["All"]
            else:
                cnt = sum(
                    1 for b in sub_pool
                    if (b.get("subsection") or _infer_book_subject_subsection(b)[1]).lower() == opt.lower()
                    or opt.lower() in (b.get("subsection") or _infer_book_subject_subsection(b)[1]).lower()
                )
            sub_vals.append(f"{opt} ({cnt})")
        self.pdf_subsec_cb.configure(values=sub_vals)
        matched_sub = next((v for v in sub_vals if _strip_count_label(v) == cur_sub), sub_vals[0])
        self.pdf_subsec_var.set(matched_sub)

        # Update the 3 Pastel Subject Cards + Total Pill
        if hasattr(self, "pdf_total_pill_var"):
            self.pdf_total_pill_var.set(f"{len(books)} total books")
        for s_name, cinfo in getattr(self, "_subj_cards", {}).items():
            cinfo["cnt_var"].set(f"{subj_counts.get(s_name, 0)} books →")
            is_active = (sel_subj == s_name)
            cinfo["frame"].configure(
                highlightbackground=cinfo["ink"] if is_active else cinfo["border"],
                highlightthickness=3 if is_active else 2,
            )

        # Update the live Domain / Sub-Section Book Count History Strip
        if sel_subj == "All":
            parts = [f"{s}: {subj_counts.get(s, 0)}" for s in SUBJECT_SUBSECTIONS if s != "All"]
            self.pdf_counts_var.set(f"📊 Book Inventory ({len(books)} total)  —  " + "  ·  ".join(parts))
        else:
            non_zero = [(k, v) for k, v in sorted(sub_counts.items(), key=lambda kv: (-kv[1], kv[0])) if k != "All" and v > 0]
            breakdown = "  ·  ".join(f"{k}: {v}" for k, v in non_zero[:8])
            extra = f"  (+{len(non_zero) - 8} more)" if len(non_zero) > 8 else ""
            self.pdf_counts_var.set(
                f"📊 {sel_subj} ({len(sub_pool)} books)  —  {breakdown or 'No books yet'}{extra}"
            )

    def _open_selected_watched_dir(self, _event=None) -> None:
        sel = self.pdf_dirs_tree.selection()
        if not sel:
            return
        vals = self.pdf_dirs_tree.item(sel[0], "values")
        if len(vals) >= 6 and str(vals[5]).startswith("http"):
            import webbrowser
            webbrowser.open(str(vals[5]))

    def _render_watched_dirs_panel(self) -> None:
        """Populate the Watched Google Drive Directories panel directly from pdf_library_watch_config.json."""
        if not hasattr(self, "pdf_dirs_tree"):
            return
        cfg_path = STATE_DIR / "pdf_library_watch_config.json"
        folders: list[dict] = []
        if cfg_path.exists():
            try:
                folders = list(json.loads(cfg_path.read_text(encoding="utf-8-sig")).get("folders", []))
            except Exception:
                folders = []
        all_b = self._last_pdf_all_books or []
        counts_by_root: dict[str, int] = {}
        for b in all_b:
            rl = str(b.get("root_label") or "")
            counts_by_root[rl] = counts_by_root.get(rl, 0) + 1

        self.pdf_dirs_hdr_var.set(f"Watched Google Drive Directories ({len(folders)})")
        rows = []
        for idx, f in enumerate(folders, 1):
            fid = str(f.get("id") or "")
            lbl = str(f.get("label") or fid)
            subj = str(f.get("subject") or "—")
            sub = str(f.get("subsection") or "—")
            url = f"https://drive.google.com/drive/folders/{fid}" if fid else "—"
            cnt = counts_by_root.get(lbl, 0)
            rows.append(("ok" if cnt > 0 else "normal", (idx, subj, sub, lbl, cnt, url)))
        if not rows:
            rows.append(("normal", ("—", "—", "—", "No watched folders configured", 0, "—")))
        self._update_tree_if_changed("pdf_watched_dirs", self.pdf_dirs_tree, rows, scroll_to_end=False)

    def _on_pdf_book_select(self, _event=None) -> None:
        sel = self.pdf_books_tree.selection()
        if not sel:
            return
        vals = self.pdf_books_tree.item(sel[0], "values")
        if len(vals) >= 6:
            title, author, ddir = str(vals[3]), str(vals[4]), str(vals[5])
            self._selected_pdf_dir = ddir
            self.pdf_sel_var.set(f"📘 {title}   |   Author: {author}   |   Drive Directory: {ddir}")

    def _toggle_subject_card(self, subject_name: str) -> None:
        """Click one of the 3 pastel Subject cards to toggle filtering to that subject."""
        cur = _strip_count_label(self.pdf_subj_var.get())
        target = "All" if cur == subject_name else subject_name
        self.pdf_subj_var.set(target)
        self.pdf_subsec_var.set("All")
        self._refresh_pdf_dropdown_counts()
        self._render_pdf_filtered_tables()

    def _on_pdf_subject_changed(self, _event=None) -> None:
        """Layer 1 -> Layer 2 cascade: repopulate Sub-Section dropdown with exact counts when Subject changes."""
        self.pdf_subsec_var.set("All")
        self._refresh_pdf_dropdown_counts()
        self._render_pdf_filtered_tables()

    def _jump_to_global_alert(self) -> None:
        """1-click jump from the Global Monitor banner straight to the alerted Subject -> Sub-Section."""
        subj, sub = self.gm_jump_target
        if subj in SUBJECT_SUBSECTIONS:
            self.pdf_subj_var.set(subj)
            self._refresh_pdf_dropdown_counts()
            for v in list(self.pdf_subsec_cb.cget("values")):
                if _strip_count_label(v).lower() == sub.lower():
                    self.pdf_subsec_var.set(v)
                    break
        self._render_pdf_filtered_tables()

    def _matches_pdf_filter(self, subj: str, sub: str) -> bool:
        sel_subj = _strip_count_label(self.pdf_subj_var.get())
        sel_sub = _strip_count_label(self.pdf_subsec_var.get())
        if sel_subj != "All" and subj != sel_subj:
            return False
        if sel_sub != "All":
            if sub.lower() == sel_sub.lower():
                return True
            if sel_sub.lower() in sub.lower():
                return True
            return False
        return True

    def _update_global_monitor_bar(self, recent_books: list[dict], pdf_details: dict) -> None:
        """Global directory checker across AI, Development & Coding: alerts on any new/unsynced books or folders."""
        alerts_by_bucket: dict[tuple[str, str], list[str]] = {}
        for nb in recent_books:
            if nb.get("in_sheet") is False or nb.get("missing_from_notes") or nb.get("html_missing_from_notes"):
                b_subj, b_sub = _infer_book_subject_subsection(nb)
                alerts_by_bucket.setdefault((b_subj, b_sub), []).append(str(nb.get("title") or "New Book"))

        if alerts_by_bucket:
            ranked = sorted(alerts_by_bucket.items(), key=lambda kv: (0 if kv[0][0] == "Development" else 1, -len(kv[1])))
            top_bucket, top_titles = ranked[0]
            self.gm_jump_target = top_bucket
            parts = [f"{len(titles)} in {s} → {sub}" for (s, sub), titles in ranked[:3]]
            extra = f" (+{len(ranked) - 3} more)" if len(ranked) > 3 else ""
            sample = ", ".join(top_titles[:2]) + ("…" if len(top_titles) > 2 else "")
            self.gm_var.set(f"🔔 Global Monitor: New/pending books detected — {'  ·  '.join(parts)}{extra}  ({sample})")
            self.gm_bar.configure(bg="#FFFBEB", highlightbackground="#F59E0B")
            self.gm_lbl.configure(bg="#FFFBEB", fg="#92400E")
            self.gm_jump_btn.configure(text="↪ Jump", bg="#D97706")
            if not self.gm_jump_btn.winfo_ismapped():
                self.gm_jump_btn.pack(side="right", padx=(10, 0))
        else:
            self.gm_jump_target = ("All", "All")
            self.gm_var.set(f"✓ Global Monitor: All watched directories (AI, Development & Coding) are synced ({pdf_details.get('count', 0)} PDFs tracked)")
            self.gm_bar.configure(bg="#ECFDF5", highlightbackground="#10B981")
            self.gm_lbl.configure(bg="#ECFDF5", fg="#065F46")
            if self.gm_jump_btn.winfo_ismapped():
                self.gm_jump_btn.pack_forget()

    def _render_bn_filtered_table(self) -> None:
        """Render Sub-Table B (Book -> Note & HTML Content Updates Pending) honoring the active 2-layer dropdowns."""
        bn_all = self.last_audit.get("book_note_pending", [])
        bn_filt = [b for b in bn_all if self._matches_pdf_filter(b.get("subject", "Artificial Intelligence"), b.get("subsection", b.get("category", "")))]
        sel_subj = _strip_count_label(self.pdf_subj_var.get())
        sel_sub = _strip_count_label(self.pdf_subsec_var.get())
        scope = "" if (sel_subj == "All" and sel_sub == "All") else f"  ·  {sel_subj}" + (f" → {sel_sub}" if sel_sub != "All" else "")
        self.bn_hdr_var.set(f"📚 Book → Note & HTML Content Updates Pending ({len(bn_filt)}){scope}")
        for item in self.bn_tree.get_children():
            self.bn_tree.delete(item)
        if bn_filt:
            for idx, b in enumerate(bn_filt, 1):
                self.bn_tree.insert("", "end", values=(idx, b["missing"], b["title"], b["author"], b["category"], b["drive_at"]), tags=("missing",))
        else:
            msg = "All applicable books in this section are synced!" if scope else "All applicable books are synced to written notes!"
            self.bn_tree.insert("", "end", values=("✓", "All Done", msg, "—", "—", "—"), tags=("clean",))

    def _render_pdf_filtered_tables(self) -> None:
        """Render Sub-Table A (ALL tracked PDFs with Drive Directory path) + Sub-Table B together."""
        books = self._last_pdf_all_books or self._last_pdf_recent_books
        q = self.pdf_search_var.get().strip().lower() if hasattr(self, "pdf_search_var") else ""
        filtered = []
        for nb in books:
            b_subj, b_sub = _infer_book_subject_subsection(nb)
            if not self._matches_pdf_filter(b_subj, b_sub):
                continue
            if q and q not in f"{nb.get('title', '')} {nb.get('author', '')} {nb.get('drive_dir', '')}".lower():
                continue
            filtered.append(nb)

        sel_subj = _strip_count_label(self.pdf_subj_var.get())
        sel_sub = _strip_count_label(self.pdf_subsec_var.get())
        scope_txt = "All Subjects" if sel_subj == "All" else (f"{sel_subj} → {sel_sub}" if sel_sub != "All" else sel_subj)
        self.pdf_filter_count_var.set(f"Showing: {len(filtered)} book(s) ({scope_txt})")
        self.pdf_new_hdr_var.set(f"Tracked PDF Books ({len(filtered)} shown · {scope_txt} · Note Sync + HTML Sync + Drive Directory)")

        pdf_rows = []
        for idx, nb in enumerate(filtered, 1):
            html_cell = nb.get("html_sync_status") or "—"
            if nb.get("in_sheet") is False:
                st_cell, row_tag = "🤖 Not in Sheet", "err"
            else:
                st_cell = nb.get("note_sync_status") or "✓ Tracked"
                if st_cell.startswith("⚠") or html_cell.startswith("⚠"):
                    row_tag = "warn"
                elif st_cell.startswith("✓") and (html_cell.startswith("✓") or html_cell == "—"):
                    row_tag = "ok"
                else:
                    row_tag = "latest" if idx == 1 else "normal"
            drive_dir = nb.get("drive_dir") or _build_drive_dir_display(
                str(nb.get("root_label") or ""), str(nb.get("rel_dir") or nb.get("folder") or "")
            )
            pdf_rows.append((
                row_tag,
                (
                    idx,
                    st_cell,
                    html_cell,
                    nb.get("title", "—"),
                    nb.get("author", "—"),
                    drive_dir,
                    _to_12h(nb.get("drive_added_at") or ""),
                    _to_12h(nb.get("synced_at") or nb.get("added_at") or ""),
                ),
            ))
        if not pdf_rows:
            pdf_rows.append(("normal", ("—", "—", "—", f"No tracked books yet in {scope_txt}", "—", "—", "—", "—")))
        self._update_tree_if_changed(f"{PDF_WATCHER_SCRIPT}:{scope_txt}:{len(filtered)}", self.pdf_books_tree, pdf_rows, scroll_to_end=False)
        self._render_bn_filtered_table()

    def _dispatch_prompt_to_agent(self, watcher_title: str, status: str, task_desc: str, detected: str) -> None:
        """Shared helper to send any pending task to Antigravity API + .agents_live queue + clipboard."""
        prompt = (
            f"[Watcher Mission Control — Force Complete Task]\n"
            f"Watcher: {watcher_title}\n"
            f"Status: {status} (detected {detected})\n"
            f"Task to complete: {task_desc}\n\n"
            f"Please resolve and verify this pending watcher task completely, then confirm it is cleared."
        )
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(prompt)
            self.root.update()
        except Exception:
            pass

        stamp = _now_12h_full()
        try:
            AGENT_QUEUE_FILE.parent.mkdir(parents=True, exist_ok=True)
            with AGENT_QUEUE_FILE.open("a", encoding="utf-8") as qf:
                qf.write(json.dumps({
                    "ts": stamp, "status": status, "watcher": watcher_title,
                    "task": task_desc, "prompt": prompt, "state": "DISPATCHED",
                }, ensure_ascii=False) + "\n")
            with EVENTS_FILE.open("a", encoding="utf-8") as ef:
                ef.write(json.dumps({
                    "t": datetime.datetime.now().timestamp(),
                    "kind": "agent_task",
                    "what": f"[FORCE COMPLETE REQUEST] ({watcher_title}) {task_desc}",
                    "agent": "mission-control-gui",
                    "session": "",
                }, ensure_ascii=False) + "\n")
        except Exception:
            pass

        ls_addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
        csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
        proj_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()

        def dispatch() -> None:
            live_msg = ""
            if ls_addr and csrf:
                try:
                    payload: dict = {
                        "title": f"Force Complete: {watcher_title}",
                        "tags": ["mission-control", "watcher-fix"],
                        "prompt": [{"text": prompt}],
                    }
                    if proj_id:
                        payload["projectId"] = proj_id
                    req = urllib.request.Request(
                        f"http://{ls_addr}/product.v1.ConversationService/CreateConversation",
                        data=json.dumps(payload).encode("utf-8"),
                        headers={
                            "Content-Type": "application/json",
                            "Connect-Protocol-Version": "1",
                            "x-antigravity-csrf-token": csrf,
                        },
                        method="POST",
                    )
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        body = json.loads(resp.read().decode("utf-8", errors="replace"))
                        cid = (body.get("conversation") or {}).get("conversationId", "started")
                        live_msg = f"✓ Live Antigravity Agent conversation started ({cid})!\n"
                except Exception as exc:
                    live_msg = f"ℹ Live API unavailable ({exc}); queued in .agents_live & copied to clipboard.\n"
            else:
                live_msg = (
                    "✓ Queued in .agents_live/pending_agent_tasks.jsonl (visible to active agents)\n"
                    "✓ Prompt copied to Clipboard — press Ctrl+V in your Antigravity chat!\n"
                )
            _append_manual_task_record(watcher_title, "DONE", f"Sent to Agent: {task_desc}")
            try:
                self.root.after(0, lambda: (
                    self._log_console(live_msg),
                    self.action_var.set(f"🤖 Sent {watcher_title} to Agent"),
                    self.refresh_async(),
                ))
            except Exception:
                pass

        threading.Thread(target=dispatch, daemon=True).start()

    def force_complete_watcher(self, watcher_title: str) -> None:
        """Per-card LEFT-SIDE Force Complete: starts daemon if stopped, executes recovery scan, and dispatches any AI-only pending item to Agent."""
        self.nb.select(2)
        self.action_var.set(f"⚡ Force Completing: {watcher_title}…")
        self._log_console(f"\n[{_now_12h_time()}] ⚡ INDIVIDUAL FORCE COMPLETE: {watcher_title}\n")

        pending_for_w = [x for x in self.last_audit.get("incomplete", []) if x["watcher"] == watcher_title]

        if watcher_title == PDF_WATCHER_TITLE:
            if not self.running.get(PDF_WATCHER_SCRIPT):
                start_pdf_daemon()
                self._log_console("  ▶ Started PDF Book Library background daemon.\n")
            # Filter-aware Force Complete: covers ALL 3 missing layers inside the active Subject -> Sub-Section!
            #   1) Not in Sheet (Source Links)
            #   2) Missing in written Google Doc Notes (+ _NoteSourcesDB)
            #   3) Missing in paired HTML Decks
            sel_subj = _strip_count_label(self.pdf_subj_var.get())
            sel_sub = _strip_count_label(self.pdf_subsec_var.get())
            books_pool = self._last_pdf_all_books or self._last_pdf_recent_books
            in_scope = [nb for nb in books_pool if self._matches_pdf_filter(*_infer_book_subject_subsection(nb))]
            missing_sheet = [nb for nb in in_scope if nb.get("in_sheet") is False]
            missing_notes = [nb for nb in in_scope if nb.get("missing_from_notes")]
            missing_html = [nb for nb in in_scope if nb.get("html_missing_from_notes")]

            if missing_sheet or missing_notes or missing_html:
                sheet_name = "Development Index" if sel_subj == "Development" else ("Coding Master Sheet" if sel_subj == "Coding" else "Master Sheet")
                scope_lbl = "All Subjects" if sel_subj == "All" else (f"{sel_subj} → {sel_sub}" if sel_sub != "All" else sel_subj)
                parts = []
                if missing_sheet:
                    s_names = ", ".join(str(nb.get("title") or "?") for nb in missing_sheet[:5])
                    extra = f" (+{len(missing_sheet) - 5} more)" if len(missing_sheet) > 5 else ""
                    parts.append(f"1) Add {len(missing_sheet)} PDF(s) to {sheet_name} Source Links (Rule 162 verified title/author & Drive URLs per Rule 176): {s_names}{extra}")
                if missing_notes:
                    n_names = ", ".join(f"{nb.get('title', '?')} (missing {', '.join(nb['missing_from_notes'])})" for nb in missing_notes[:5])
                    extra = f" (+{len(missing_notes) - 5} more)" if len(missing_notes) > 5 else ""
                    parts.append(f"2) Integrate {len(missing_notes)} book(s) into written Google Doc Note(s) & _NoteSourcesDB: {n_names}{extra}")
                if missing_html:
                    h_names = ", ".join(f"{nb.get('title', '?')} (missing HTML {', '.join(nb['html_missing_from_notes'])})" for nb in missing_html[:5])
                    extra = f" (+{len(missing_html) - 5} more)" if len(missing_html) > 5 else ""
                    parts.append(f"3) Update paired HTML Deck(s) for {len(missing_html)} book(s): {h_names}{extra}")
                task_txt = f"[{scope_lbl}] Force Complete ALL pending book syncs:\n" + "\n".join(parts)
                self._dispatch_prompt_to_agent(PDF_WATCHER_TITLE, "PENDING", task_txt, _now_12h_full())
            else:
                self._log_console("  ✓ All books in the selected scope are synced to Sheet, Notes, and HTML Decks — running verification scan…\n")
                self.force_pdf_scan()
            return

        cfg = TITLE_TO_CFG.get(watcher_title)
        if not cfg:
            self.force_git_sync()
            return

        if not self.running.get(cfg["script"]):
            start_watcher(cfg["script"], cfg["daemon_args"])
            self._log_console(f"  ▶ Started {cfg['script']} daemon.\n")

        if watcher_title in ("GitHub Auto-Push", "Universal Rules & Chat Sync"):
            cmd = [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                f"git -C \"{REPO_ROOT}\" pull --rebase --autostash origin main; python \"{SCRIPTS_DIR / cfg['script']}\" --once",
            ]
            self._run_cmd_async(watcher_title, f"Force Complete ({watcher_title})", cmd)
            return

        # Run local recovery command first, and if an AI-only alert exists, also dispatch it to Agent
        ai_alerts = [
            x for x in pending_for_w
            if any(k in x["task"].lower() for k in ("approval alert", "wording update", "gate check failed", "overlap"))
        ]
        if ai_alerts:
            self._dispatch_prompt_to_agent(watcher_title, ai_alerts[0]["status"], ai_alerts[0]["task"], ai_alerts[0]["ts"])
        self._run_cmd_async(watcher_title, f"Force Complete ({watcher_title})", cfg["once_cmd"])

    def force_complete_all_pending(self) -> None:
        """RIGHT-SIDE Force Complete ALL: resolves every currently pending/incomplete task across all 9 watchers in one click."""
        inc = list(self.last_audit.get("incomplete", []))
        if not inc:
            self.action_var.set("✓ Zero pending tasks — everything is complete!")
            return
        self.nb.select(2)
        self.action_var.set(f"⚡ Force Completing ALL ({len(inc)} pending)…")
        self._log_console(f"\n[{_now_12h_time()}] ⚡ FORCE COMPLETE ALL PENDING TASKS ({len(inc)} item(s))\n")

        def work() -> None:
            handled_watchers: set[str] = set()
            ai_items: list[dict] = []
            for item in inc:
                wtitle = item["watcher"]
                status = item["status"]
                tdesc = item["task"]
                if status == "STOPPED":
                    if wtitle == PDF_WATCHER_TITLE:
                        start_pdf_daemon()
                    elif wtitle in TITLE_TO_CFG:
                        c = TITLE_TO_CFG[wtitle]
                        start_watcher(c["script"], c["daemon_args"])
                    self.root.after(0, lambda wt=wtitle: self._log_console(f"  ▶ Started stopped daemon: {wt}\n"))
                    _append_manual_task_record(wtitle, "DONE", "Force Complete ALL: Started daemon")
                    continue
                if any(k in tdesc.lower() for k in ("approval alert", "wording update", "not yet added", "gate check failed")):
                    ai_items.append(item)
                    continue
                if wtitle in handled_watchers:
                    continue
                handled_watchers.add(wtitle)
                if wtitle == PDF_WATCHER_TITLE:
                    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPTS_DIR / "run_pdf_library_watch.ps1")]
                elif wtitle in ("GitHub Auto-Push", "Universal Rules & Chat Sync"):
                    c = TITLE_TO_CFG[wtitle]
                    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", f"git -C \"{REPO_ROOT}\" pull --rebase --autostash origin main; python \"{SCRIPTS_DIR / c['script']}\" --once"]
                elif wtitle in TITLE_TO_CFG:
                    cmd = TITLE_TO_CFG[wtitle]["once_cmd"]
                else:
                    continue
                self.root.after(0, lambda wt=wtitle: self._log_console(f"  ⚡ Running recovery for {wt}…\n"))
                try:
                    res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=150, creationflags=NO_WINDOW)
                    out = ((res.stdout or "") + (res.stderr or "")).strip()[:500] or "(ok)"
                    code = res.returncode
                except Exception as exc:
                    out = str(exc)
                    code = -1
                _append_manual_task_record(wtitle, "DONE" if code == 0 else "FAILED", f"Force Complete ALL: {out.splitlines()[-1] if out.splitlines() else 'ok'}")
                self.root.after(0, lambda m=f"    [exit {code}] {out.splitlines()[-1] if out.splitlines() else 'ok'}\n": self._log_console(m))

            if ai_items:
                summary_blob = " | ".join(f"[{x['watcher']}] {x['task']}" for x in ai_items)
                self.root.after(0, lambda sb=summary_blob: self._dispatch_prompt_to_agent("All Pending AI Tasks", "PENDING", sb, _now_12h_full()))

            try:
                self.root.after(0, lambda: (
                    self._log_console(f"✓ Force Complete ALL finished at {_now_12h_time()}.\n"),
                    self.action_var.set("✓ Force Complete ALL done"),
                    self.refresh_async(),
                ))
            except Exception:
                pass

        threading.Thread(target=work, daemon=True).start()

    def force_selected_incomplete_task(self) -> None:
        sel = self.inc_tree.selection()
        if not sel:
            children = self.inc_tree.get_children()
            if not children:
                self.action_var.set("No pending tasks to complete")
                return
            sel = (children[0],)
            self.inc_tree.selection_set(sel[0])
        vals = self.inc_tree.item(sel[0], "values")
        if not vals or vals[0] == "OK":
            self.action_var.set("✓ All tasks are already complete")
            return
        self.force_complete_watcher(vals[2])

    def send_selected_task_to_agent(self) -> None:
        """Dispatch the selected pending task directly to Antigravity + queue in .agents_live + copy prompt to clipboard."""
        sel = self.inc_tree.selection()
        if not sel:
            children = self.inc_tree.get_children()
            if not children:
                self.action_var.set("No pending tasks to send")
                return
            sel = (children[0],)
            self.inc_tree.selection_set(sel[0])
        vals = self.inc_tree.item(sel[0], "values")
        if not vals or vals[0] == "OK":
            self.action_var.set("✓ No incomplete tasks to send to agent")
            return
        status, _solver, watcher_title, task_desc, detected = vals[0], vals[1], vals[2], str(vals[3]), str(vals[4])
        self.nb.select(2)
        self._log_console(f"\n[{_now_12h_time()}] 🤖 FORCE COMPLETE VIA AGENT: {watcher_title}\n  Task: {task_desc}\n")
        self._dispatch_prompt_to_agent(watcher_title, status, task_desc, detected)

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
            self._select_panel("audit")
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

            try:
                self.root.after(0, done)
            except Exception:
                pass

        threading.Thread(target=work, daemon=True).start()

    # ── Manual Force-Scan Actions ──────────────────────────────────────────
    def force_run_one(self, cfg: dict) -> None:
        self._run_cmd_async(cfg["title"], f"{cfg['title']} (Force Scan)", cfg["once_cmd"])

    def force_git_sync(self) -> None:
        self._run_cmd_async("GitHub Auto-Push", "GitHub Auto-Push (Force Sync)", [sys.executable, str(SCRIPTS_DIR / "watch_github_autopush.py"), "--once"])

    def force_git_pull(self) -> None:
        cmd = [
            "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
            f"git -C \"{REPO_ROOT}\" pull --rebase --autostash origin main; if ($LASTEXITCODE -ne 0) {{ Start-Sleep -Seconds 2; git -C \"{REPO_ROOT}\" pull --rebase --autostash origin main }}",
        ]
        self._run_cmd_async("GitHub Auto-Push", "Git Pull --Rebase --Autostash", cmd)

    def _clear_scan_panel(self) -> None:
        """Reset the Scan tab banner, clear any pending fix cards, and wipe the Scan Output box."""
        if not hasattr(self, "_scan_tab"):
            return
        self.scan_banner.configure(bg="#F8FAFC", highlightbackground="#CBD5E1")
        self.scan_banner_title.configure(text="Ready to scan", bg="#F8FAFC", fg="#334155")
        self.scan_banner_sub.configure(
            text="Cleared. Click 'Scan now' to check all watched Google Drive directories for new books.",
            bg="#F8FAFC",
            fg="#64748B",
        )
        if hasattr(self, "scan_fixes_wrap"):
            for ch in self.scan_fixes_wrap.winfo_children():
                ch.destroy()
        self.scan_output_box.configure(state="normal")
        self.scan_output_box.delete("1.0", "end")
        self.scan_output_box.configure(state="disabled")
        if hasattr(self, "toast_var"):
            self.toast_var.set("Cleared Scan output panel.")

    def _set_scan_panel(self, state: str, title: str, subtitle: str, body_lines: list[str], fix_items: list[tuple[str, str]] | None = None) -> None:
        """Update the dedicated clean Scan Status tab with per-item Copy Fix buttons."""
        if not hasattr(self, "_scan_tab"):
            return
        palette = {
            "scanning": ("#EFF6FF", "#93C5FD", "#1E3A8A", "#1E40AF"),
            "clean": ("#DCFCE7", "#4ADE80", "#166534", "#15803D"),
            "found": ("#FEF3C7", "#F59E0B", "#92400E", "#B45309"),
        }
        bg, brd, fg_t, fg_s = palette.get(state, palette["scanning"])
        self.scan_banner.configure(bg=bg, highlightbackground=brd)
        self.scan_banner_title.configure(text=title, bg=bg, fg=fg_t)
        self.scan_banner_sub.configure(text=subtitle, bg=bg, fg=fg_s)

        # Render per-item Copy Fix Prompt buttons (if any pending Note/HTML/Sheet items exist)
        if hasattr(self, "scan_fixes_wrap"):
            for ch in self.scan_fixes_wrap.winfo_children():
                ch.destroy()
            if fix_items:
                tk.Label(self.scan_fixes_wrap, text="PENDING SYNC FIXES (1-CLICK COPY)", font=("Segoe UI", 8, "bold"), fg="#6D28D9", bg="#FFFFFF").pack(anchor="w", pady=(0, 4))
                for label_txt, prompt_txt in fix_items:
                    row = tk.Frame(self.scan_fixes_wrap, bg="#F5F3FF", padx=10, pady=6, highlightbackground="#DDD6FE", highlightthickness=1)
                    row.pack(fill="x", pady=2)
                    tk.Label(row, text=label_txt, font=("Segoe UI", 9, "bold"), fg="#4C1D95", bg="#F5F3FF", anchor="w", justify="left").pack(side="left", fill="x", expand=True)
                    self._btn(row, "📋 Copy Fix Prompt", "#6D28D9", lambda p=prompt_txt, l=label_txt: self._copy_text(p, f"Copied fix prompt: {l[:36]}"), px=8, py=3, font_sz=8).pack(side="right", padx=(8, 0))

        self.scan_output_box.configure(state="normal")
        self.scan_output_box.delete("1.0", "end")
        self.scan_output_box.insert("1.0", "\n".join(body_lines))
        self.scan_output_box.configure(state="disabled")
        self.nb.select(self._scan_tab)

    def _render_scan_result_from_snapshot(self, folders: list[dict], stamp: str) -> None:
        """Render clean final scan verdict: GREEN 'No New Book Found' vs AMBER 'New Book(s) Found', plus separate per-item fix buttons."""
        pdf_now = query_pdf_library_details()
        pool = pdf_now.get("all_books") or pdf_now.get("recent_added") or []
        new_books = [nb for nb in pool if nb.get("in_sheet") is False]
        sync_issues = [nb for nb in pool if nb.get("missing_from_notes") or nb.get("html_missing_from_notes")]

        dir_lines = [
            f"Completed at: {stamp}",
            f"Checked {len(folders)} watched Google Drive director(ies):",
            "",
        ]
        for idx, f in enumerate(folders, 1):
            dir_lines.append(f"  {idx}. [{f.get('subject', '?')} → {f.get('subsection', '?')}]  {f.get('label', '?')}")

        fix_items: list[tuple[str, str]] = []
        for nb in new_books:
            t = str(nb.get("title") or "New Book")
            subj, sub = _infer_book_subject_subsection(nb)
            fix_items.append((
                f"New Book: {t} ({subj} → {sub})",
                f"Inspect newly detected PDF '{t}' in {subj} → {sub}, verify its inside-book title & author (Rule 162), and add it to Source Links with its Google Drive URL (Rule 176).",
            ))
        for nb in sync_issues:
            t = str(nb.get("title") or "Book")
            parts = []
            if nb.get("missing_from_notes"):
                parts.append(f"Missing Note: {', '.join(nb['missing_from_notes'])}")
            if nb.get("html_missing_from_notes"):
                parts.append(f"Missing HTML: {', '.join(nb['html_missing_from_notes'])}")
            tag_str = " · ".join(parts)
            fix_items.append((
                f"{t} — {tag_str}",
                f"Fix this exact sync item: integrate '{t}' for {tag_str}, then re-verify so it clears from PDF Book Library Watcher.",
            ))

        out_lines = list(dir_lines) + ["", "──────────────────────────────", ""]
        if new_books:
            out_lines.append(f"New books detected in Google Drive ({len(new_books)}):")
            for i, nb in enumerate(new_books, 1):
                out_lines.append(f"  {i}. {nb.get('title', '—')}")
            out_lines.append("")
            out_lines.append(f"Total tracked PDFs: {pdf_now.get('count', 0)}  |  Last Drive scan: {pdf_now.get('updated_at', '—')}")
            self._set_scan_panel(
                "found",
                f"📚 {len(new_books)} New Book(s) Found",
                "New PDF(s) detected in your watched Google Drive directories.",
                out_lines,
                fix_items=fix_items,
            )
        else:
            out_lines.append("✓ No new books found in Google Drive.")
            if sync_issues:
                out_lines.append(f"ℹ {len(sync_issues)} existing book(s) still need Note/HTML sync (use the Copy Fix button above).")
            out_lines.append(f"Total tracked PDFs: {pdf_now.get('count', 0)}  |  Last Drive scan: {pdf_now.get('updated_at', '—')}")
            self._set_scan_panel(
                "clean",
                "✓ No New Book Found",
                f"All {len(folders)} watched Google Drive directories checked ({pdf_now.get('count', 0)} PDFs tracked).",
                out_lines,
                fix_items=fix_items,
            )

    def force_pdf_scan(self) -> None:
        import shutil
        stamp = _now_12h_time()
        cfg_path = STATE_DIR / "pdf_library_watch_config.json"
        folders: list[dict] = []
        if cfg_path.exists():
            try:
                folders = list(json.loads(cfg_path.read_text(encoding="utf-8-sig")).get("folders", []))
            except Exception:
                folders = []

        # Step 1: Switch immediately to clean Scan tab & show "Scanning now…"
        checking_lines = [
            f"Started at: {stamp}",
            f"Scanning {len(folders)} watched Google Drive director(ies)…",
            "",
        ]
        for idx, f in enumerate(folders, 1):
            checking_lines.append(f"  {idx}. [{f.get('subject', '?')} → {f.get('subsection', '?')}]  {f.get('label', '?')}")
        self._set_scan_panel(
            "scanning",
            "🔍 Scanning now…",
            "Checking your watched Google Drive folders for new books.",
            checking_lines,
            fix_items=[],
        )
        self.root.update_idletasks()

        # Check for gdrive on PATH or in Antigravity's standalone plugin_bin
        plugin_gdrive = HOME_DIR / ".gemini" / "antigravity" / "plugin_bin" / "gdrive" / "gdrive.exe"
        has_gdrive = bool(shutil.which("gdrive") or plugin_gdrive.exists())
        if not has_gdrive:
            self._render_scan_result_from_snapshot(folders, _now_12h_time())
            return

        # Run live Drive scan in background thread, then render clean green/amber verdict!
        def _bg_scan() -> None:
            ps1 = SCRIPTS_DIR / "run_pdf_library_watch.ps1"
            try:
                subprocess.run(
                    ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)],
                    cwd=str(REPO_ROOT), capture_output=True, text=True,
                    encoding="utf-8", errors="replace", timeout=180, creationflags=NO_WINDOW,
                )
            except Exception:
                pass
            self.root.after(0, lambda: (self._render_scan_result_from_snapshot(folders, _now_12h_time()), self.refresh_async()))

        threading.Thread(target=_bg_scan, daemon=True).start()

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
        self._user_stopped.clear()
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
        self._user_stopped.update(w["script"] for w in WATCHERS)
        self._user_stopped.add(PDF_WATCHER_SCRIPT)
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
            self._user_stopped.add(PDF_WATCHER_SCRIPT)
            self.action_var.set("Stopping PDF Library Watcher…")
            def work() -> None:
                stop_pids(pids)
                self.root.after(500, lambda: (self.action_var.set("■ Stopped PDF Library Watcher"), self.refresh_async()))
            threading.Thread(target=work, daemon=True).start()
        else:
            self._user_stopped.discard(PDF_WATCHER_SCRIPT)
            self.action_var.set("Starting PDF Library Watcher…")
            def work() -> None:
                start_pdf_daemon()
                self.root.after(700, lambda: (self.action_var.set("▶ Started PDF Library Watcher"), self.refresh_async()))
            threading.Thread(target=work, daemon=True).start()

    def toggle_one(self, cfg: dict) -> None:
        script = cfg["script"]
        pids = self.running.get(script, [])
        if pids:
            self._user_stopped.add(script)
            self.action_var.set(f"Stopping {cfg['title']}…")
            def work() -> None:
                stop_pids(pids)
                self.root.after(500, lambda: (self.action_var.set(f"■ Stopped {cfg['title']}"), self.refresh_async()))
            threading.Thread(target=work, daemon=True).start()
        else:
            self._user_stopped.discard(script)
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
            git_info = query_git_status()
            events = _read_recent_events(limit=120)
            pdf_details = query_pdf_library_details()
            cards_data = query_watcher_cards_data(git_info, events)
            audit = query_task_audit(running, git_info, events, pdf_details)
            try:
                self.root.after(0, lambda: self._apply_ui(running, cards_data, git_info, pdf_details, events, audit))
            except Exception:
                pass

        threading.Thread(target=work, daemon=True).start()

    def _update_tree_if_changed(self, key: str, tree: ttk.Treeview, tagged_rows: list[tuple[str, tuple]], scroll_to_end: bool = True) -> None:
        sig = tuple(r[1] for r in tagged_rows)
        if sig == self._tree_sigs.get(key):
            return
        self._tree_sigs[key] = sig
        for item in tree.get_children():
            tree.delete(item)
        if not tagged_rows:
            tree.insert("", "end", values=("—", "IDLE", "No recent items recorded yet", "", "—"), tags=("normal",))
            return
        last_iid = None
        for idx, (tag, vals) in enumerate(tagged_rows):
            row_tag = "latest" if (scroll_to_end and idx == len(tagged_rows) - 1 and tag == "normal") else tag
            last_iid = tree.insert("", "end", values=vals, tags=(row_tag,))
        if scroll_to_end and last_iid:
            tree.see(last_iid)

    def _apply_ui(self, running: dict, cards_data: dict, git_info: dict, pdf_details: dict, events: list[dict], audit: dict) -> None:
        self.running = running
        self.last_audit = audit

        cnt = sum(1 for w in WATCHERS if running.get(w["script"])) + (1 if running.get(PDF_WATCHER_SCRIPT) else 0)
        tot = len(WATCHERS) + 1
        self.run_badge_var.set(f"Watchers: {cnt} / {tot} Running")
        self.run_badge.configure(
            bg="#DCFCE7" if cnt == tot else ("#FEE2E2" if cnt == 0 else "#FEF3C7"),
            fg="#166534" if cnt == tot else ("#991B1B" if cnt == 0 else "#92400E"),
        )

        n_inc = len(audit["incomplete"])
        n_ai = sum(1 for x in audit["incomplete"] if x.get("solver") == "🤖 Needs AI")
        n_done = len(audit["completed"])
        if n_ai > 0:
            self.tasks_badge_var.set(f"🤖 {n_ai} Needs AI · ⚠ {n_inc} Total · ✓ {n_done}")
            self.tasks_badge.configure(bg="#EDE9FE", fg="#5B21B6")
        elif n_inc > 0:
            self.tasks_badge_var.set(f"⚙ {n_inc} Auto-Healing · ✓ {n_done} Done")
            self.tasks_badge.configure(bg="#FEF3C7", fg="#92400E")
        else:
            self.tasks_badge_var.set(f"✓ 0 Pending · {n_done} Done")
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
        self.git_dirty_box.insert("1.0", "\n".join(dirty) if dirty else "✓ No modified or untracked files pending sync.")
        self.git_dirty_box.configure(state="disabled")

        self.git_log_box.configure(state="normal")
        self.git_log_box.delete("1.0", "end")
        self.git_log_box.insert("1.0", "\n".join(git_info["commits"]) or "(no commits)")
        self.git_log_box.configure(state="disabled")

        # Update Card 1: PDF Book Library Watcher
        counts = audit["counts"]
        pdf_pids = running.get(PDF_WATCHER_SCRIPT, [])
        if pdf_pids:
            self.pdf_dot.configure(text="●", fg="#059669")
            self.pdf_state_lbl.configure(text=f"● RUNNING (PID {pdf_pids[0]})", bg="#DCFCE7", fg="#166534")
            self.pdf_toggle_btn.configure(text="Stop", bg="#FCE8E8", fg="#A5222D", activebackground="#F9D6D6", activeforeground="#7F1D1D")
        else:
            self.pdf_dot.configure(text="○", fg="#94A3B8")
            self.pdf_state_lbl.configure(text="○ STOPPED", bg="#F1F5F9", fg="#64748B")
            self.pdf_toggle_btn.configure(text="Start", bg="#E5F6EE", fg="#116749", activebackground="#CBEEDB", activeforeground="#064E3B")

        pbg, pbar, pfg = TONE_COLORS.get(pdf_details.get("tone", "ok"), TONE_COLORS["ok"])
        self.pdf_sb.configure(bg=pbg)
        self.pdf_accent.configure(bg=pbar)
        self.pdf_lbl.configure(text=pdf_details["summary"], bg=pbg, fg=pfg)

        recent_books = list(pdf_details.get("recent_added", []))
        recent_books.sort(key=lambda x: str(x.get("createdTime") or x.get("drive_added_at") or ""), reverse=True)
        unsynced_pdfs = [nb for nb in recent_books if nb.get("in_sheet") is False]
        missing_note_pdfs = [nb for nb in recent_books if nb.get("missing_from_notes")]
        missing_html_pdfs = [nb for nb in recent_books if nb.get("html_missing_from_notes")]

        # 2-Stage Badges for Card 1 (PDF Book Library Watcher)
        pdf_scanned_ok = pdf_details.get("count", 0) > 0
        pdf_job_ok = pdf_scanned_ok and len(unsynced_pdfs) == 0 and len(missing_note_pdfs) == 0 and len(missing_html_pdfs) == 0
        self.pdf_scan_badge.configure(
            text=f"🔍 Scan: {'✓ ' + str(pdf_details.get('count', 0)) + ' PDFs' if pdf_scanned_ok else '⚠ Pending'}",
            bg="#DCFCE7" if pdf_scanned_ok else "#FEF3C7",
            fg="#166534" if pdf_scanned_ok else "#92400E",
        )
        if unsynced_pdfs:
            job_txt = f"⚠ Job: {len(unsynced_pdfs)} Not in Sheet"
        elif missing_note_pdfs:
            codes = sorted({c for nb in missing_note_pdfs for c in nb.get("missing_from_notes", [])})
            job_txt = f"🤖 {len(missing_note_pdfs)} Missing Note: {', '.join(codes)}"
        elif missing_html_pdfs:
            codes = sorted({c for nb in missing_html_pdfs for c in nb.get("html_missing_from_notes", [])})
            job_txt = f"🤖 {len(missing_html_pdfs)} Missing HTML: {', '.join(codes)}"
        else:
            job_txt = "✅ Job: ✓ Notes + HTML Synced"
        self.pdf_job_badge.configure(
            text=job_txt,
            bg="#DCFCE7" if pdf_job_ok else ("#EDE9FE" if (missing_note_pdfs or missing_html_pdfs) and not unsynced_pdfs else "#FEF3C7"),
            fg="#166534" if pdf_job_ok else ("#5B21B6" if (missing_note_pdfs or missing_html_pdfs) and not unsynced_pdfs else "#92400E"),
        )

        self._last_pdf_recent_books = list(recent_books)
        self._last_pdf_all_books = list(pdf_details.get("all_books") or recent_books)
        self._render_watched_dirs_panel()
        self._refresh_pdf_dropdown_counts()
        self._update_global_monitor_bar(recent_books, pdf_details)
        self._render_pdf_filtered_tables()

        pc = counts.get(PDF_WATCHER_TITLE, {"done": 0, "pending": 0})
        if pc["pending"] > 0:
            self.pdf_pill.configure(text=f"⚠ {pc['pending']} pending · ✓ {pc['done']}", bg="#FEF3C7", fg="#92400E")
            self._update_nav_badge(PDF_WATCHER_SCRIPT, "#10B981" if running.get(PDF_WATCHER_SCRIPT) else "#64748B", str(pc["pending"]), "#D97706", "#FFFFFF")
        else:
            self.pdf_pill.configure(text=f"✓ {pc['done']} done", bg="#ECFDF5", fg="#065F46")
            self._update_nav_badge(PDF_WATCHER_SCRIPT, "#10B981" if running.get(PDF_WATCHER_SCRIPT) else "#64748B", str(pdf_details.get("count", 0)))

        job_summary_rows: list[tuple[str, tuple]] = [
            (
                "all_ok" if (pdf_scanned_ok and pdf_job_ok) else "job_pending",
                (PDF_WATCHER_TITLE, "✓ Scanned" if pdf_scanned_ok else "⚠ Pending", "✓ In Sheet" if pdf_job_ok else f"⚠ {len(unsynced_pdfs)} Pending"),
            )
        ]

        # Update Cards 2–9: All 8 Python Watchers (2-stage Scan/Job badges + wrapped bar + table!)
        for cfg in WATCHERS:
            script = cfg["script"]
            title = cfg["title"]
            w = self.row_widgets[script]
            pids = running.get(script, [])
            cdata = cards_data.get(script, {"summary": "Waiting for activity…", "tone": "idle", "hdr": title, "rows": []})
            text, tone = cdata["summary"], cdata["tone"]

            c_info = counts.get(title, {"done": 0, "pending": 0})
            if c_info["pending"] > 0:
                w["pill"].configure(text=f"⚠ {c_info['pending']} pending · ✓ {c_info['done']}", bg="#FEF3C7", fg="#92400E")
                self._update_nav_badge(script, "#10B981" if running.get(script) else "#64748B", str(c_info["pending"]), "#D97706", "#FFFFFF")
            else:
                w["pill"].configure(text=f"✓ {c_info['done']} done", bg="#ECFDF5", fg="#065F46")
                self._update_nav_badge(script, "#10B981" if running.get(script) else "#64748B", "✓")

            scan_ok = bool(pids)
            job_ok = scan_ok and (c_info["pending"] == 0)
            w["scan_b"].configure(
                text="🔍 Scan: ✓ Active" if scan_ok else "🔍 Scan: ○ Stopped",
                bg="#DCFCE7" if scan_ok else "#F1F5F9",
                fg="#166534" if scan_ok else "#64748B",
            )
            w["job_b"].configure(
                text="✅ Job: ✓ All Done" if job_ok else (f"⚠ Job: {c_info['pending']} Pending" if scan_ok else "⚠ Job: Paused (Stopped)"),
                bg="#DCFCE7" if job_ok else ("#FEF3C7" if scan_ok else "#FEE2E2"),
                fg="#166534" if job_ok else ("#92400E" if scan_ok else "#991B1B"),
            )
            job_summary_rows.append((
                "all_ok" if job_ok else ("job_pending" if scan_ok else "stopped"),
                (title, "✓ Active" if scan_ok else "○ Stopped", "✓ Done" if job_ok else f"⚠ {c_info['pending']} Pending"),
            ))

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
                    text = f"[STOPPED]\n{text}"

            bg, bar_col, fg = TONE_COLORS.get(tone, TONE_COLORS["idle"])
            w["sb"].configure(bg=bg)
            w["accent"].configure(bg=bar_col)
            w["sb_lbl"].configure(text=text, bg=bg, fg=fg)
            w["hdr_var"].set(cdata["hdr"])
            self._update_tree_if_changed(script, w["tree"], cdata["rows"], scroll_to_end=True)

        # Refresh Tab 5: Watcher Jobs & Duties Guide (preserve selection!)
        jobs_sig = tuple(r[1] for r in job_summary_rows)
        if jobs_sig != self._tree_sigs.get("__jobs__"):
            self._tree_sigs["__jobs__"] = jobs_sig
            for item in self.jobs_tree.get_children():
                self.jobs_tree.delete(item)
            for tag, vals in job_summary_rows:
                self.jobs_tree.insert("", "end", values=vals, tags=(tag,))

        self._render_task_tables()

        self.feed_box.configure(state="normal")
        self.feed_box.delete("1.0", "end")
        self.feed_box.insert("1.0", "\n".join(_fmt_event(e, limit=120) for e in reversed(events[-50:])) if events else "(No events recorded yet)")
        self.feed_box.configure(state="disabled")

        self.clock_var.set(f"Last refresh: {_now_12h_time()}")
        self._busy = False
        if self.auto_heal.get():
            self._run_rule168_auto_heal(audit["incomplete"])

    def _run_rule168_auto_heal(self, incomplete: list[dict]) -> None:
        """Rule 168: Automatically fix deterministic '⚙ Auto-Fix' issues on a safe 60s cooldown (never touches '🤖 Needs AI' or user-stopped daemons)."""
        now_t = datetime.datetime.now().timestamp()
        for item in incomplete:
            if item.get("solver") != "⚙ Auto-Fix":
                continue
            wtitle = item["watcher"]
            status = item["status"]
            # Respect explicit user Stop clicks
            script_key = PDF_WATCHER_SCRIPT if wtitle == PDF_WATCHER_TITLE else TITLE_TO_CFG.get(wtitle, {}).get("script", "")
            if status == "STOPPED" and script_key in self._user_stopped:
                continue
            if now_t - self._last_heal_at.get(wtitle, 0.0) < 60.0:
                continue
            self._last_heal_at[wtitle] = now_t
            if status == "STOPPED":
                if wtitle == PDF_WATCHER_TITLE:
                    start_pdf_daemon()
                elif wtitle in TITLE_TO_CFG:
                    c = TITLE_TO_CFG[wtitle]
                    start_watcher(c["script"], c["daemon_args"])
                self._log_console(f"\n[{_now_12h_time()}] ⚙ [Rule 168 AUTO-HEAL] Restarted stopped watcher: {wtitle}\n")
                _append_manual_task_record(wtitle, "DONE", "[Rule 168 Auto-Heal] Restarted daemon")
                return
            if wtitle in ("GitHub Auto-Push", "Universal Rules & Chat Sync"):
                c = TITLE_TO_CFG[wtitle]
                cmd = [
                    "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
                    f"git -C \"{REPO_ROOT}\" pull --rebase --autostash origin main; python \"{SCRIPTS_DIR / c['script']}\" --once",
                ]
                self._run_cmd_async(wtitle, f"[Rule 168 Auto-Heal] {wtitle}", cmd, switch_to_console=False)
                return
            if wtitle == "Documentation Reference Sync":
                self._run_cmd_async(wtitle, "[Rule 168 Auto-Heal] Documentation Reference Sync", TITLE_TO_CFG[wtitle]["once_cmd"], switch_to_console=False)
                return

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
