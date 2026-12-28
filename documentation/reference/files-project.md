# Project files (rules, documentation, architecture, chat, settings)

40 files. Written by `engine/scripts/watch_documentation.py`; do not edit.

## `(repository root)/`

Project-wide files.

| File | Purpose | Use case |
|---|---|---|
| `.gitignore` | Names the files Git must not publish | Keeps private sources and caches out of the public repository |
| `AGENTS.md` | Instructions every AI agent follows in this repository | Read at the start of each session by Claude Code, Antigravity and other agents |
| `ALEX_XU_STYLE.md` | Note: ALEX XU STYLE | Read for this topic |
| `CLAUDE.md` | Points Claude Code to AGENTS.md | Lets Claude Code load the shared instructions |
| `LICENSE` | Copyright terms: all rights reserved | States that the work may not be copied or reused |
| `README.md` | The project's front page: what it is, how it is laid out, the watchers | First page a visitor reads on GitHub |

## `.agents/`

| File | Purpose | Use case |
|---|---|---|
| `hooks.json` | Hooks that run for Antigravity | Sends it live updates and applies the checks |

## `.claude/`

| File | Purpose | Use case |
|---|---|---|
| `settings.json` | Claude Code settings and hooks for this repository | Runs the rules gate and live updates automatically |

## `Ingestion/Random/`

Where new sources are dropped.

| File | Purpose | Use case |
|---|---|---|
| `.gitkeep` | Keeps the drop folder for random source files | Put a source file in this folder; it stays out of Git |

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
| `architecture_overview.png` | Picture: Architecture overview | Shown in the README; redrawn by watch_architecture.py |
| `courses_and_books.png` | Picture: Courses and books | Shown in the README; redrawn by watch_architecture.py |
| `folder_structure.png` | Picture: Folder structure | Shown in the README; redrawn by watch_architecture.py |
| `multi_agent_architecture.png` | Picture: Multi agent architecture | Shown in the README; redrawn by watch_architecture.py |
| `rule_categories.png` | Picture: Rule categories | Shown in the README; redrawn by watch_architecture.py |
| `script_categories.png` | Picture: Script categories | Shown in the README; redrawn by watch_architecture.py |

## `chat/`

Conversation record.

| File | Purpose | Use case |
|---|---|---|
| `chatLog.md` | Running record of requests and what was done | Look up why a change was made |

## `documentation/`

Guides about the project.

| File | Purpose | Use case |
|---|---|---|
| `courses-and-books.md` | Courses and books: how they are read | Project documentation |
| `descriptions.json` | The words the documentation watcher uses for files | Edit to improve a file's description |
| `how-it-works.md` | How this project works | Understand the flow from a source to a note |
| `index-format.md` | Master Index format | Project documentation |
| `master-index.md` | Master Index: Master Outline & Document Directory | Project documentation |
| `note-gold-standard.md` | Note Writing Gold Standard (9-Section Story Format + Pro C4-Plus) | Project documentation |
| `slide-gold-standard.md` | Slide Gold Standard — Official Master Storyboard Template | Project documentation |
| `standards-sync-status.md` | Standards Sync Status (Auto-Generated · Sheet-First v2) | Project documentation |

## `documentation/scripts/`

Guides about the project.

| File | Purpose | Use case |
|---|---|---|
| `SCRIPTS.md` | Scripts | Find the script for a job |

## `multi_agent/`

| File | Purpose | Use case |
|---|---|---|
| `README.md` | Note: README | Read for this topic |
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

## `multi_agent/schemas/`

| File | Purpose | Use case |
|---|---|---|
| `handoff_contract.md` | Note: Handoff contract | Read for this topic |

## `rules/`

The writing rules every note must pass.

| File | Purpose | Use case |
|---|---|---|
| `rules-system_design.md` | The extra rules for System Design | Read together with the universal rules for System Design work |
| `universal_rules.md` | The rules for every subject | The single source of truth, read before writing any note |
