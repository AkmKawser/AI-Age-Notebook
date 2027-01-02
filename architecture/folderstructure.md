# Canonical Folder Structure Blueprint (4-Plane Architecture · Single Branch `main`)

This document details the complete canonical filesystem topology of **Multi-Agent-Notebook** on **`main`** — hosting **Single-Agent Mode**, the **6-Agent Pipeline (`multi_agent/`)**, **Standalone Interactive HTML Decks (`presentations/`)**, **9 Live Background Watchers**, and the **Windows Taskbar Mission Control GUI (`watcher_gui/`)**. All final Docs, raw PDFs, caches, and Master Sheets live on Google Drive.

---

## 1. Repository Tree

```
Multi-Agent-Notebook/   (branch: main)
├── README.md, AGENTS.md, CLAUDE.md, LICENSE
├── .gitignore                      # Strictly ignores Ingestion/Random/, .agents_live/, and chat/ (Rule 174 Drive-only)
├── .agents/  .claude/              # Hooks and settings of the agents
├── apps/                           # ★ Plane 4: All Windows Taskbar Desktop Apps (.lnk launchers)
│   ├── Notebook Watcher Control.lnk            # Taskbar-pinnable shortcut (custom icon)
│   ├── Multi-Agent Architecture and Rules Hub.lnk # Taskbar-pinnable shortcut (custom icon)
│   ├── create_shortcuts.ps1             # Regenerate .lnk shortcuts if repo moves
│   ├── README.md                        # How to pin & use both apps
│   ├── watcher_gui/                     # Mission Control GUI (`watcher_control_gui.py`, `Watcher_Control.vbs`, `watcher_app.ico`)
│   └── docs_gui/                        # Architecture & Rules Hub (`docs_hub_gui.py`, `Docs_Hub.vbs`, `docs_app.ico`)
├── presentations/                  # ★ Standalone Interactive HTML Slide Decks (Rules 159 & 166 F1–F8)
│   ├── science-of-backend/         # Flagship 7-slide benchmark HTML deck
│   ├── agentic-ai-0-1-intro/       # Agentic AI 0.1 Interactive HTML deck
│   └── agentic-ai-0-2-workflows/   # Agentic AI 0.2 Interactive HTML deck
├── multi_agent/                    # ★ Plane 2: 6-Agent Notebook Factory (selectable via HITL, Rule 139)
│   ├── MULTI_AGENT_GUIDE.md        # Pipeline overview, diagram & agent index
│   ├── config.json                 # Agent roster, retry caps & cloud Drive/Sheet IDs
│   ├── agents/                     # One focused role prompt per specialist agent (01..06)
│   └── schemas/handoff_contract.md # Strict handoff formats
├── rules/                          # universal_rules.md (R1–R174), rules-system_design.md, rules-coding.md, rules-artificial_intelligence.md
├── engine/
│   ├── scripts/                    # Plane 3: 9 watchers, sync_book_note_coverage.py, builders & audits
│   │   ├── gdocs_notes/            # Note builders
│   │   ├── slides/                 # Slide deck builders
│   │   ├── architecture_diagrams/  # One script per architecture picture
│   │   └── cache/                  # Saved assets
│   ├── state/                      # Live snapshots, PDF library tracker, book coverage & task history
│   ├── subjects/                   # One settings file per subject (system-design, artificial-intelligence, coding)
│   ├── diagram_style/              # Icons and Pro C4-Plus style guide
│   └── SCRIPTS_CATALOG.md, scripts_catalog.csv
├── architecture/                   # 4-Plane architecture docs and auto-refreshed diagrams
├── documentation/                  # Gold standards, workflows, Master Index specs & auto-generated reference/
├── chat/chatLog.md                 # Episodic memory log (Git-ignored · auto-uploaded to Google Drive 'Chatlog (never delete)', Rule 174)
├── Ingestion/Random/               # Local drop-off folder (untracked; 100% uploaded to Drive per Rule 160)
└── Archived/                       # Old work, kept safely, not actively edited
```

## 2. Google Drive

Raw PDFs (`kawserrabbi3@gmail.com → 3.AGENTIC AI/.BOOKS`, `105` tracked PDFs), `_PDF_Extract_Cache/` (**Rule 165**), published Google Docs, HTML decks, and Master Index Sheets live on Google Drive. Drive inventory: [documentation/reference/drive.md](../documentation/reference/drive.md); naming: [filenaming.md](filenaming.md).

## 3. Every File

Purpose and use case of every file: [documentation/reference/INDEX.md](../documentation/reference/INDEX.md).
