# Canonical Folder Structure Blueprint (4-Plane Architecture · Single Branch `main`)

This document details the complete canonical filesystem topology of **AI-Age-Notebook** on **`main`** — hosting **Single-Agent Mode**, the **6-Agent Pipeline (`multi_agent/`)**, **Standalone Interactive HTML Decks (`presentations/`)**, **9 Live Background Watchers**, and the **Windows Taskbar Mission Control GUI (`watcher_gui/`)**. All final Docs, raw PDFs, caches, and Master Sheets live on Google Drive.

---

## 1. Repository Tree

```
AI-Age-Notebook/   (branch: main)
├── README.md, AGENTS.md, CLAUDE.md, LICENSE
├── .gitignore                      # Strictly ignores ONLY Ingestion/Random/ and .agents_live/
├── .agents/  .claude/              # Hooks and settings of the agents
├── watcher_gui/                    # ★ Plane 4: Windows Taskbar Mission Control Desktop App
│   ├── watcher_control_gui.py      # Fixed 58/42 GUI, 9 rich cards, Card 1B (Planned Books), Rule 168 Auto-Heal
│   ├── watcher_app.ico / .png      # Multi-resolution custom app icon (16–256 px)
│   └── make_watcher_icon.py        # Icon generator script
├── docs_gui/                       # ★ Plane 4: Architecture & Rules Hub Desktop App
│   ├── docs_hub_gui.py             # Desktop hub for browsing architecture docs & rules
│   ├── Docs_Hub.vbs                # Silent Windows taskbar launcher (zero console popup)
│   ├── docs_app.ico / .png         # Multi-resolution custom app icon (16–256 px)
│   └── make_docs_icon.py           # Icon generator script
├── presentations/                  # ★ Standalone Interactive HTML Slide Decks (Rules 159 & 166 F1–F8)
│   ├── science-of-backend/         # Flagship 7-slide benchmark HTML deck
│   ├── agentic-ai-0-1-intro/       # Agentic AI 0.1 Interactive HTML deck
│   └── agentic-ai-0-2-workflows/   # Agentic AI 0.2 Interactive HTML deck
├── multi_agent/                    # ★ Plane 2: 6-Agent Notebook Factory (selectable via HITL, Rule 139)
│   ├── MULTI_AGENT_GUIDE.md        # Pipeline overview, diagram & agent index
│   ├── config.json                 # Agent roster, retry caps & cloud Drive/Sheet IDs
│   ├── agents/                     # One focused role prompt per specialist agent (01..06)
│   └── schemas/handoff_contract.md # Strict handoff formats
├── rules/                          # universal_rules.md (R1–R168), rules-system_design.md, rules-artificial_intelligence.md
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
├── chat/chatLog.md                 # Episodic long-term memory log
├── Ingestion/Random/               # Local drop-off folder (untracked; 100% uploaded to Drive per Rule 160)
└── Archived/                       # Old work, kept safely, not actively edited
```

## 2. Google Drive

Raw PDFs (`kawserrabbi3@gmail.com → 3.AGENTIC AI/.BOOKS`, `105` tracked PDFs), `_PDF_Extract_Cache/` (**Rule 165**), published Google Docs, HTML decks, and Master Index Sheets live on Google Drive. Drive inventory: [documentation/reference/drive.md](../documentation/reference/drive.md); naming: [filenaming.md](filenaming.md).

## 3. Every File

Purpose and use case of every file: [documentation/reference/INDEX.md](../documentation/reference/INDEX.md).
