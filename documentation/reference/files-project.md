# Project files (rules, documentation, architecture, chat, settings)

72 files. Written by `engine/scripts/watch_documentation.py`; do not edit.

## `(repository root)/`

Project-wide files.

| File | Purpose | Use case |
|---|---|---|
| `.gitignore` | Names the files Git must not publish | Keeps private sources and caches out of the public repository |
| `AGENTS.md` | Instructions every AI agent follows in this repository | Read at the start of each session by Claude Code, Antigravity and other agents |
| `CLAUDE.md` | Points Claude Code to AGENTS.md | Lets Claude Code load the shared instructions |
| `README.md` | The project's front page: what it is, how it is laid out, the watchers | First page a visitor reads on GitHub |
| `requirements.txt` | File: Requirements | Kept with this topic |

## `.agents/`

| File | Purpose | Use case |
|---|---|---|
| `hooks.json` | Hooks that run for Antigravity | Sends it live updates and applies the checks |

## `.claude/`

| File | Purpose | Use case |
|---|---|---|
| `settings.json` | Claude Code settings and hooks for this repository | Runs the rules gate and live updates automatically |

## `.github/workflows/`

| File | Purpose | Use case |
|---|---|---|
| `ci.yml` | File: Ci | Kept with this topic |

## `apps/`

| File | Purpose | Use case |
|---|---|---|
| `Multi-Agent Architecture and Rules Hub.lnk` | File: Multi Agent Architecture and Rules Hub | Kept with this topic |
| `Notebook Watcher Control.lnk` | File: Notebook Watcher Control | Kept with this topic |
| `apps-guide.md` | Note: Apps guide | Read for this topic |
| `create_shortcuts.ps1` | Regenerate Windows taskbar-pinnable .lnk shortcuts inside apps/ pointing straight to pythonw.exe (zero fragile VBS indirection). | Run in PowerShell |

## `apps/docs_gui/`

| File | Purpose | Use case |
|---|---|---|
| `Docs_Hub.vbs` | File: Docs Hub | Kept with this topic |
| `docs_app.ico` | File: Docs app | Kept with this topic |
| `docs_app.png` | Picture: Docs app | Figure used by the notes in this area |
| `docs_hub_gui.py` | Multi-Agent Architecture and Rules Hub — Live-reading Python Tkinter Desktop App. | Run or imported by the note tools |
| `make_docs_icon.py` | Generate crisp multi-resolution Windows app icon for Multi-Agent-Notebook Architecture & Rules Hub. | Run or imported by the note tools |

## `apps/docs_gui/__pycache__/`

| File | Purpose | Use case |
|---|---|---|
| `docs_hub_gui.cpython-314.pyc` | File: Docs hub gui.cpython 314 | Kept with this topic |

## `apps/watcher_gui/`

| File | Purpose | Use case |
|---|---|---|
| `Watcher_Control.vbs` | File: Watcher Control | Kept with this topic |
| `make_watcher_icon.py` | Generate crisp multi-resolution Windows app icon for AI-Age Watcher Control. | Run or imported by the note tools |
| `watcher_app.ico` | File: Watcher app | Kept with this topic |
| `watcher_app.png` | Picture: Watcher app | Figure used by the notes in this area |
| `watcher_control_gui.py` | Multi-Agent-Notebook Mission Control — Full-size Fixed-Pane Windows GUI with unified rich item-by-item detail tables, wrapped multi-line status bars, dedicated scrollbars, 12-hour AM/PM clock, Completed vs. Incomplete ta | Run or imported by the note tools |

## `apps/watcher_gui/__pycache__/`

| File | Purpose | Use case |
|---|---|---|
| `watcher_control_gui.cpython-314.pyc` | File: Watcher control gui.cpython 314 | Kept with this topic |

## `architecture/`

How the project is designed.

| File | Purpose | Use case |
|---|---|---|
| `architecture.md` | How the system is put together, in words | Understand the whole project |
| `diagram_style_guide.md` | How diagrams should look | Follow when drawing a diagram |
| `filenaming.md` | How new files and folders are named | Check before creating any file |
| `folderstructure.md` | The folder layout | Find where something belongs |

## `architecture/architecture image/`

How the project is designed.

| File | Purpose | Use case |
|---|---|---|
| `agentic_20_architecture.png` | Picture: Agentic 20 architecture | Shown in the README; redrawn by watch_architecture.py |
| `architecture_overview.png` | Picture: Architecture overview | Shown in the README; redrawn by watch_architecture.py |
| `courses_and_books.png` | Picture: Courses and books | Shown in the README; redrawn by watch_architecture.py |
| `folder_structure.png` | Picture: Folder structure | Shown in the README; redrawn by watch_architecture.py |
| `multi_agent_architecture.png` | Picture: Multi agent architecture | Shown in the README; redrawn by watch_architecture.py |
| `project2_wordpress_architecture.png`<br>`project2_wordpress_architecture.svg` | Picture: Project2 wordpress architecture | Shown in the README; redrawn by watch_architecture.py |
| `rule_categories.png` | Picture: Rule categories | Shown in the README; redrawn by watch_architecture.py |
| `script_categories.png` | Picture: Script categories | Shown in the README; redrawn by watch_architecture.py |
| `watcher_control_panel.png` | Picture: Watcher control panel | Shown in the README; redrawn by watch_architecture.py |

## `documentation/`

Guides about the project.

| File | Purpose | Use case |
|---|---|---|
| `agentic-ai-techniques.md` | Agentic AI Techniques Playbook (`AI Tricks · 20 / 20 COMPLETE`) | Project documentation |
| `content-types-standard.md` | Unified Content-Type Standard (Rule 182) | Project documentation |
| `content-writing-manual.md` | Content Writing Manual — Step-by-Step Master Playbook | Project documentation |
| `courses-and-books.md` | Courses and books: how they are read | Project documentation |
| `descriptions.json` | The words the documentation watcher uses for files | Edit to improve a file's description |
| `how-it-works.md` | How this project works | Understand the flow from a source to a note |
| `index-format.md` | Master Index format | Project documentation |
| `master-index.md` | Master Index: Master Outline & Document Directory | Project documentation |
| `note-gold-standard.md` | Note Writing Gold Standard — Cognitive 8-Block Universal Architecture | Project documentation |
| `sheet-gold-standard.md` | Google Sheet Gold Standard (Rules 173, 177, 178, 179, 180, 181) | Project documentation |
| `slide-gold-standard.md` | Slide Gold Standard — Interactive HTML Decks (Legacy Google Slides Reference) | Project documentation |
| `sources-and-patterns.md` | Sources & Writing Patterns Guide (Combinable Source Builder) | Project documentation |
| `standards-sync-status.md` | Standards Sync Status (Auto-Generated · Dual Doc/Slide v3) | Project documentation |
| `watcher-control-guide.md` | Notebook Watcher Control — Complete Documentation & Reference Guide | Project documentation |

## `documentation/Industry Standard Improvements/`

Guides about the project.

| File | Purpose | Use case |
|---|---|---|
| `improvements-report.md` | Industry Standard Improvements — Before vs. After Report | Project documentation |

## `documentation/scripts/`

Guides about the project.

| File | Purpose | Use case |
|---|---|---|
| `SCRIPTS.md` | Scripts | Find the script for a job |

## `multi_agent/`

| File | Purpose | Use case |
|---|---|---|
| `MULTI_AGENT_GUIDE.md` | Note: MULTI AGENT GUIDE | Read for this topic |
| `config.json` | Data or settings: Config | Read by the script of the same area |

## `multi_agent/agents/`

| File | Purpose | Use case |
|---|---|---|
| `01_orchestrator.md` | Note: 01 orchestrator | Read for this topic |
| `02_research_source.md` | Note: 02 research source | Read for this topic |
| `03_content_writer.md` | Note: 03 content writer | Read for this topic |
| `04_visual_deck_builder.md` | Note: 04 visual deck builder | Read for this topic |
| `05_rules_auditor.md` | Note: 05 rules auditor | Read for this topic |
| `06_cloud_publisher.md` | Note: 06 cloud publisher | Read for this topic |

## `multi_agent/evals/`

| File | Purpose | Use case |
|---|---|---|
| `golden_cases.json` | Data or settings: Golden cases | Read by the script of the same area |

## `multi_agent/schemas/`

| File | Purpose | Use case |
|---|---|---|
| `audit_report.schema.json` | Data or settings: Audit report.schema | Read by the script of the same area |
| `handoff_contract.md` | Note: Handoff contract | Read for this topic |
| `note_draft.schema.json` | Data or settings: Note draft.schema | Read by the script of the same area |
| `publish_receipt.schema.json` | Data or settings: Publish receipt.schema | Read by the script of the same area |
| `research_bundle.schema.json` | Data or settings: Research bundle.schema | Read by the script of the same area |

## `rules/`

The writing rules every note must pass.

| File | Purpose | Use case |
|---|---|---|
| `rules-artificial_intelligence.md` | Note: Rules artificial intelligence | Read for this topic |
| `rules-coding.md` | Note: Rules coding | Read for this topic |
| `rules-development.md` | The extra rules for System Design | Read together with the universal rules for System Design work |
| `universal_rules.md` | The rules for every subject | The single source of truth, read before writing any note |
