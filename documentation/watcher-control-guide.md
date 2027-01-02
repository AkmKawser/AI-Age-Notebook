# Notebook Watcher Control — Complete Documentation & Reference Guide

This guide explains every **button**, **right-side panel tab**, **left-sidebar watcher**, and **Google Sheet standard** inside **Notebook Watcher Control** (`apps/Notebook Watcher Control.lnk` → `apps/watcher_gui/watcher_control_gui.py`).

---

## 1. Top Toolbar Buttons (Global Controls)

| Button / Control | What It Does | When to Use It |
|---|---|---|
| **▶ Start All (9)** | Starts all 9 background watcher daemons silently (safe to click even if some are already running). | At the start of a work session or after rebooting Windows. |
| **■ Stop All** | Cleanly stops all running background watcher processes. | Before major maintenance or when troubleshooting a watcher. |
| **🔎 Force Scan ALL (9)** | Triggers an immediate one-shot scan across all 9 watchers instead of waiting for their poll intervals. | After making manual edits in GitHub, Google Drive, or Sheets. |
| **↻ Refresh** | Reloads live PIDs, task queues, Git status, and PDF library snapshots into the UI immediately. | Anytime you want the latest counts without waiting for the 3-second auto-refresh. |
| **☑ Auto-Heal (R168)** | Automatically fixes safe, deterministic issues (e.g., dirty Git sync, stopped daemons, auto-fixable checks) without interrupting you. | Keep enabled by default. |
| **☑ Auto (3s)** | Refreshes the GUI every 3 seconds from local state files. | Uncheck only if you want the screen frozen while reading logs. |

---

## 2. Library Dashboard Buttons (`📚 PDF Book Library`)

| Button / Control | What It Does |
|---|---|
| **Stop / Start** | Stops or starts the background `PDF Book Library Watcher` daemon (`run_pdf_library_watch.ps1`, polls every 5 minutes). |
| **Scan now** | Runs a live Google Drive scan across all saved **Watched Google Drive Directories**, switches the right-side panel automatically to the **`🔎 Scan`** tab, and reports a big **green `✓ No New Book Found`** banner (if 0 new PDFs) or **amber `📚 N New Book(s) Found`** banner (if new PDFs were uploaded). |
| **Force complete** | Generates a complete integration prompt covering all 3 layers (**Master Sheet `Source Links`**, **Notes `0.1/0.2` + `_NoteSourcesDB`**, and **Interactive HTML Decks**) and copies it so an AI agent can finish every pending book end-to-end. |
| **Report** | Opens the full Markdown report (`engine/state/pdf_library_status.md`) of every tracked book, folder, and sync timestamp. |
| **Open Config** *(Watched Google Drive Directories)* | Opens `engine/state/pdf_library_watch_config.json` where all watched Google Drive folders (`3.AGENTIC AI/.BOOKS`, `SEO AEO`, `2.FRAMEWORKS & LIBRARY`) are registered. Double-clicking any row opens that Google Drive folder in your browser. |
| **Book Inventory Cards (`Artificial Intelligence`, `Development`, `Coding`)** | Clicking any subject card instantly filters the **Tracked PDF Books** table below to that subject and updates the **Sub-section** dropdown. |
| **Subject / Sub-section Dropdowns & Search** | Filter the tracked book table by Subject, Sub-section (with live book counts), or keyword search across title, author, and Drive directory. |
| **📋 Copy Dir** | Copies the full Google Drive directory path of the currently selected book row to your clipboard. |
| **Send book(s) to agent** *(Action Queue)* | Copies a targeted prompt for only the books missing Note or HTML deck integration so you can paste it into Antigravity chat. |

---

## 3. Right-Side Panel Tabs

| Tab | Purpose & Key Buttons |
|---|---|
| **📋 Tasks** | Shows all currently **Pending / Failed** watcher tasks (split into `⚙ Auto-Fix` vs `🤖 Needs AI`) and the **Completed Previous Tasks** history log (12-hour AM/PM). Includes **Filter**, **To Agent** (copies prompt), **Complete Selected**, and **Force Complete ALL**. |
| **🐙 Git Sync** | Shows live branch status, modified/untracked files, ahead/behind commit count, recent commits, and 1-click **Pull (`--rebase --autostash`)** / **Force Push** buttons. |
| **📜 Logs** | Live dark terminal console showing output from manual scans and quick-view buttons for **Autopush Log**, **Rules Log**, **Standards**, **Sheet Alerts**, **PDF Report**, and **Clear**. |
| **🔎 Scan** | Clean dedicated scan verdict screen opened automatically by **`Scan now`**. Shows the **Green / Amber** status banner, per-item **`📋 Copy Fix Prompt`** cards for any pending Note/HTML sync items, the **SCAN OUTPUT** log, and **`🧹 Clear All`** to wipe the screen back to idle. |
| **⚡ Feed** | Last 50 multi-agent repository events from `.agents_live/FEED.md` (newest at top, 12-hour AM/PM). |
| **📊 Jobs** | Background job telemetry showing last run time, duration, exit code, and 2-stage Scan vs. Job health. |

---

## 4. Every Sidebar Panel & Watcher Explained

| Sidebar Item | Script / State File | What It Monitors & Does |
|---|---|---|
| **⏳ Pending Tasks** | `engine/state/pending_tasks.json` | Manual roadmap & improvement queue (e.g., *Source Combination System*). Includes **`Open JSON`**, **`📋 Copy`**, and **`Send Task to Agent`** buttons. |
| **📚 PDF Book Library** | `engine/scripts/run_pdf_library_watch.ps1` + `sync_book_note_coverage.py` | Polls all configured Google Drive book folders every 5 min, detects new/renamed/deleted PDFs, and cross-checks every book against Master Sheet `Source Links`, written Notes (`_NoteSourcesDB`), and paired HTML Decks. |
| **🐙 GitHub Auto-Push** | `engine/scripts/watch_github_autopush.py` | Auto-commits, rebases, pulls (every 60s), and pushes repository changes to `origin/main` so Claude Code and Antigravity stay conflict-free (Rule 91). |
| **📜 Universal Rules & Chatlog Sync** | `engine/scripts/watch_universal_rules.py` + `sync_chatlog_drive.ps1` | Syncs `rules/*.md` to GitHub and automatically backs up Git-ignored `chat/chatLog.md` to Google Drive **`Chatlog (never delete)`** (Rule 174). |
| **📐 Standards & Sheet ↔ Drive Sync** | `engine/scripts/watch_standards_sync.py` + `watch_sheet_drive_sync.py` + `audit_sheet_formatting.py` | Detects changes to gold-standard docs/diagrams, flags outdated notes, monitors Master Sheet ↔ Drive deletions without auto-deleting (Rule 135/136), and guards Sheet formatting (Rule 177). |
| **⚡ Multi-Agent Live Activity** | `engine/scripts/watch_agent_activity.py` | Records commits and file edits from all active AI agents into `.agents_live/FEED.md` (Rule 117). |
| **📘 Documentation Sync** | `engine/scripts/watch_documentation.py` | Auto-generates `documentation/reference/` listing every script and file with its purpose. |
| **🗺 Architecture Diagram Watcher** | `engine/scripts/watch_architecture.py` | Redraws architecture & script-category diagrams in `architecture/` whenever repo structure or scripts change. |
| **🛡 Rules Compliance Gate** | `engine/scripts/watch_rules_gate.py` | Validates `.docx` notes and slide decks against universal rules before publishing (Rule 110). |
| **🎨 Diagram Store & Overlap** | `engine/scripts/watch_diagram_store.py` + `watch_diagram_overlap.py` | Indexes reusable SVG icons/shapes and verifies every diagram has zero overlapping text or clipped borders (Rules 114–116). |
| **📖 Documentation** | `documentation/watcher-control-guide.md` | Built-in interactive reference guide right inside the app explaining every button, tab, watcher, and Sheet standard. |

---

## 5. Google Sheet Gold Standard & Format Guard (Rules 173, 176, 177, 178)

- **Standard Tab Structure (Rule 178 — `documentation/sheet-gold-standard.md`):** Every new Master Sheet has **4 tabs total (3 Visible + 1 Hidden, ZERO `Dashboard` tab)**:
  1. **`1. Outline`** *(Visible · Frozen Row 1 + Cols A–B · `A:L` `#0E1729` Navy + `M:T` `#0E756E` Teal Source Switcher)*
  2. **`Source Links`** *(Visible · Frozen Row 1 · `A:H` `#91400D` Brown · Google Drive URLs only per Rule 176)*
  3. **`Standards Changelog`** *(Visible · Frozen Rows 1–2)*
  4. **`_NoteSourcesDB`** *(Hidden `hidden: true` — backs `Ref # ▼` formulas & PDF Book Library Watcher)*
- **Format Guard (`engine/scripts/audit_sheet_formatting.py`, Rule 177):** Audits both `ai` and `dev` Master Sheets for dark-banner bleed, `wrap_off`, missing `valign=top`, and formula errors, and auto-heals them via `--emit-fix` + `gsheets mutate raw-batch`.
