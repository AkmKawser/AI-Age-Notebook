# Multi-Agent-Notebook

> **Open-Source 6-Agent AI Knowledge Engine & Universal Learning System**
> A production-grade, source-grounded multi-agent notebook built for learning **any subject you want** — uniting **Claude Code + Google Antigravity** dual-agent orchestration, a **20-technique agentic architecture**, **9 live background watchers + Windows Desktop Mission Control**, **4K Pro C4-Plus vector diagrams**, **standalone interactive HTML slide decks**, and a **sheet-driven Source Combination System (`[B+C+U+W+R]`)** with zero hallucinated citations.

| Subject Support | Execution Modes | Live Watchers | Tracked PDF Library | Active Rules |
|---|---|---|---|---|
| **Any Subject** *(Domain-Agnostic)* | **Single-Agent** & **6-Agent Multi-Agent (`v3`)** | **9 / 9 Daemons + Desktop Mission Control** | **143 PDFs** (Live-Tracked) | **182 Universal + Subject Rules** |

### Highlights
- **Real Multi-Agent Production Architecture (`multi_agent/`):** A battle-tested **6-agent pipeline** (Orchestrator, Research & Source, Content Writer, Visual & HTML Deck Builder, Cold-Read Fresher & Rules Auditor, Cloud Publisher) with strict handoff contracts and automated retry gates.
- **Zero-Hallucination Source Combination (`Rule 181`):** Choose per-topic recipes directly in Google Sheets (`User Sources + Organizer [B+C+U+R]`, `Full Hybrid`, `Strict Source-Only`, `Web + User URLs`, `Book + Reasoning`) with yellow-highlighted `[Source: ...]` provenance badges.
- **9 Live Background Watchers + Desktop GUI (`apps/`):** Real-time Windows Mission Control (`Notebook Watcher Control`) tracking GitHub auto-push, Drive PDF book libraries, rules compliance, diagram overlap checks, Sheet ↔ Drive sync, and live multi-agent activity feeds.
- **Standalone Interactive HTML Decks (Google Drive):** Zero-dependency, single-file interactive slide decks with live simulators, clickable architecture explorers, and full keyboard navigation (stored on Google Drive only — no local `presentations/` folder in Git).
- **100% Open Source:** Fork it, plug in your own Google Drive / Sheets IDs, and build your own autonomous multi-agent second brain for any field of study.

---

## Agentic System Architecture

![Agentic System Architecture](architecture/architecture%20image/agentic_20_architecture.png)

| # | Technique | Status | Short Description |
|---:|---|---|---|
| **01** | **Context Engineering** | **● Active** | Choosing what the model sees each turn (goal, rules, relevant files, trimmed history) so quality stays high. |
| **02** | **Rules Files (`CLAUDE.md`, `AGENTS.md`)** | **● Active** | Short project rulebooks read at startup so the agent always follows exact commands and standards. |
| **03** | **Spec-First Prompting** | **◐ Partial** | Writing the goal, scope, out-of-scope, and testable acceptance checks *before* asking for code. |
| **04** | **Plan Mode Before Code** | **● Active** | Having the agent read code, propose a clear plan, and wait for approval before editing files. |
| **05** | **Subagents for Parallel Work** | **● Active** | Splitting independent subtasks across separate agent runs and merging only short summaries back. |
| **06** | **Overnight Agent Loops** | **○ Not Used** | Multi-round builds driven by `roadmap.md` + `progress.md` files with a hard stop condition. |
| **07** | **Prompt Caching** | **◐ Partial** | Putting stable instructions/docs first so repeated calls reuse the cached prefix instead of reprocessing it. |
| **08** | **Structured Outputs (JSON Schema)** | **● Active** | 4 Draft 2020-12 JSON Schemas in `multi_agent/schemas/` validated by stdlib `validate_handoff.py` on handoffs. |
| **09** | **Model Routing** | **● Active** | Explicit `fast` (`flash`), `balanced` (`inherit`), and `reasoning` (`Gemini Neon (High)`) tiers in `multi_agent/config.json`. |
| **10** | **MCP Servers** | **● Active** | Standard protocol connecting agents to external tools/data (GitHub, Drive, Sheets, Docs, browser). |
| **11** | **Agent Skills (`SKILL.md`)** | **● Active** | Reusable, single-workflow instruction folders loaded on demand only when a task matches. |
| **12** | **Evals Before Shipping** | **● Active** | Frozen 9-case golden regression suite (`multi_agent/evals/golden_cases.json`) run locally and in GitHub Actions CI. |
| **13** | **LLM-as-Judge** | **● Active** | Using a rubric-guided model (with pass/fail examples and reasoning first) to score open-ended outputs. |
| **14** | **Tracing & Observability** | **● Active** | Unified `trace_id` JSONL execution traces (`engine/state/pipeline_traces.jsonl`) via `pipeline_state.py`. |
| **15** | **Guardrails Against Prompt Injection** | **◐ Partial** | Treating untrusted text as data (not instructions), limiting tool permissions, and gating risky actions. |
| **16** | **Human-in-the-Loop Approvals** | **● Active** | Pausing before high-impact or irreversible steps (deletes, deploys, payments, sends) for human approval. |
| **17** | **Git Worktrees for Agents** | **○ Not Used** | Separate working folders/branches of the same repo so parallel agents never overwrite each other. |
| **18** | **Token Cost Per Task** | **● Active** | Per-note `tokens_in`, `tokens_out`, `tool_calls`, `retries`, and `cost_usd` tracked via `pipeline_state.py`. |
| **19** | **Fallbacks & Retries** | **● Active** | Capped backoff retries for timeouts/rate limits, falling back to a backup model only after retry limit. |
| **20** | **Local Models for Private Data** | **○ Not Used** | Running open-weight models locally (e.g., Ollama) so sensitive files never leave your machine. |

> Summary: **● Active (14)** · **◐ Partial (3)** · **○ Not Used Yet (3)** — Full playbook: [`documentation/agentic-ai-techniques.md`](documentation/agentic-ai-techniques.md) · Upgrade report: [`improvements-report.md`](documentation/Industry%20Standard%20Improvements/improvements-report.md)

---

## Table of Contents

1. [Core Architecture](#1-core-architecture)
   - [1.1 PDF Book Architecture (Extract Once, Reuse Forever)](#11-pdf-book-architecture-extract-once-reuse-forever)
   - [1.2 Long-Term Memory Architecture](#12-long-term-memory-architecture)
2. [Subjects & Cloud Master Outlines](#2-subjects--cloud-master-outlines)
3. [How a Note & Interactive HTML Deck Are Built](#3-how-a-note--interactive-html-deck-are-built)
4. [6-Agent Multi-Agent Pipeline (`multi_agent/`)](#4-6-agent-multi-agent-pipeline-multi_agent)
5. [Desktop Apps (`apps/`) & 9 Live Daemons](#5-watcher-mission-control-gui--9-live-daemons-watcher_gui)
6. [Repository Layout & Source Ingestion](#6-repository-layout--source-ingestion)
7. [Rules & Compliance Gate](#7-rules--compliance-gate)
8. [Scripts, Multi-Agent Sync & Setup](#8-scripts-multi-agent-sync--setup)
9. [Archive & Deep-Dive Docs](#9-archive--deep-dive-docs)

---

## 1. Core Architecture

![Instructions, data ingestion and publishing](architecture/architecture%20image/architecture_overview.png)

| Execution Mode | Folder | When to Use |
|---|---|---|
| **Single-Agent Mode** *(default)* | Root scripts | Fast end-to-end execution for targeted edits, audits, and quick updates |
| **Multi-Agent Mode** | [`multi_agent/`](multi_agent/) | Dedicated 6-agent specialist pipeline: Research → Writing → 4K Visuals & HTML Deck → Cold-Read & Browser Audit → Cloud Publish |

Both modes live on `main` and share the exact same rules, scripts, Google Drive folders, and Master Index Sheets. Before any task starts, the agent confirms which mode to use (**Rule 139**).

### 1.1 PDF Book Architecture (Extract Once, Reuse Forever)

```mermaid
flowchart LR
    DRIVE[("Google Drive<br/>Raw PDFs Only<br/>(Never in GitHub)")] -->|"1. Download temp<br/>(delete right after)"| EXT["extract_source_text.py<br/>+ extract_md_visuals.py"]
    EXT -->|"2. Save ONCE (text + TOC)"| CACHE[("~/.ai-age-notebook/sources/<br/>+ Drive _PDF_Extract_Cache/<br/>(Rule 165 · 27 books = 0.61 MB)")]
    EXT -->|"3. Archive figures"| ASSETS[("Google Drive<br/>Note/Assets/Images/<br/>(Rule 154)")]
    CACHE -->|"4. Millisecond BM25 search"| SEARCH["search_sources.py<br/>(SQLite FTS5)"]
    SEARCH -->|"5. Exact passages + pages"| NOTE["Cognitive 8-Block Note<br/>+ Interactive HTML Deck"]
    DRIVE -.->|"Live 5-min PDF watcher"| SHEET[("Master Sheet<br/>Source Links + _NoteSourcesDB")]
```

| Layer | Where It Lives | Reusable? | In GitHub? | Purpose |
|---|---|---|---|---|
| **Raw PDF Books** | Google Drive (`3.AGENTIC AI/.BOOKS`, **110+ PDFs**) | Yes (canonical copy, live-tracked every 5 min) | **No** | Keeps copyrighted multi-GB binaries out of the public repo |
| **Temp Download** | Local scratch (deleted immediately after extraction) | Deleted right after | **No** | Prevents duplicate GBs on local disk |
| **Text & TOC Cache** | `~/.ai-age-notebook/sources/` + **Drive `_PDF_Extract_Cache/`** (Rule 165) | **Yes — backed up on 5 TB Drive, reused forever** | **No** | Instant future search with **SQLite FTS5 (BM25)** across any machine |
| **Extracted Book Figures** | Drive `<Note>/Assets/Images/` (Rule 154) | **Yes — permanent archive** | **No** | Preserves original source figures without polluting Git |
| **Book Registry & Citations** | Master Sheet (`Source Links` + `_NoteSourcesDB`) | **Yes — live index** | Metadata only | Verified inside-book main title & author (Rule 162), Drive `createdTime` upload order, link & coverage `%` |

### 1.2 Long-Term Memory Architecture

```mermaid
flowchart TB
    STM["Short-Term (Working) Memory<br/>Active LLM Context Window<br/>(Resets on new chat / compaction)"]
    subgraph LTM["Long-Term External Memory (Survives Restarts & Shared Across Agents)"]
        EP["Episodic Memory (What & When)<br/>chat/chatLog.md (Git-ignored · Drive-only, R174)<br/>.agents_live/events.jsonl · pdf_library_events.jsonl"]
        SEM["Semantic Memory (Facts & Knowledge)<br/>Google Docs Notes · HTML Decks<br/>Master Sheets · _PDF_Extract_Cache/"]
        PROC["Procedural Memory (Rules & How-To)<br/>rules/universal_rules.md · rules-*.md<br/>AGENTS.md · multi_agent/agents/*.md"]
        STATE["Operational State (Live Snapshots)<br/>engine/state/sheet_memory.md<br/>pdf_library_snapshot.json · standards ledgers"]
    end
    LTM -->|"Load only needed slice<br/>(search_sources.py / read)"| STM
    STM -->|"Persist new facts, rules,<br/>logs & sync state"| LTM
```

| Memory Type | Cognitive Role | Stored Where | Persists Across Sessions? |
|---|---|---|---|
| **Short-Term (Working)** | Active reasoning right now | Current LLM chat context window | **No** (resets on new chat / compaction) |
| **Long-Term · Episodic** | *"What happened and when"* | `chat/chatLog.md` (**Git-ignored · Google Drive [`Chatlog (never delete)`](https://drive.google.com/drive/folders/1THPThpFC3lfHU2H-59Yo-fZPUQp7UR_T)**, Rule 174 startup gate), `.agents_live/events.jsonl`, `engine/state/pdf_library_events.jsonl` | **Yes** |
| **Long-Term · Semantic** | *"Facts, concepts & sources"* | Google Docs notes, Interactive HTML decks, Master Sheets (`Source Links` + `_NoteSourcesDB`), `_PDF_Extract_Cache/` | **Yes** |
| **Long-Term · Procedural** | *"Rules, workflows & how-to"* | [`rules/universal_rules.md`](rules/universal_rules.md), `rules/rules-*.md`, [`AGENTS.md`](AGENTS.md), `multi_agent/agents/*.md` | **Yes** |
| **Long-Term · Operational State** | *"Current live reality"* | `engine/state/sheet_memory.md`, `pdf_library_snapshot.json`, `note_standards_ledger.json`, `watcher_task_history.jsonl` | **Yes** |

---

## 2. Subjects & Cloud Master Outlines

Each subject has its own configuration in [`engine/subjects/`](engine/subjects/) (default is **Development** unless a `.note` file declares `SUBJECT: artificial-intelligence` or `SUBJECT: coding`).

| Subject | Status | Cloud Master Outline & Highlights |
|---|---|---|
| **Development** | **Active** | [Developing Index 2027](https://docs.google.com/spreadsheets/d/1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0/edit) · 3-tab Gold Standard (`Outline`, `Source Links`, hidden `_NoteSourcesDB`, **Rule 178**), `Source Mode` at Col `C` (**Rule 181**), locked 5 `Note Type` categories (**Rule 182**), and flagship **`Science of Backend Engineering`** Interactive HTML Deck |
| **Artificial Intelligence** | **Active** | [Artificial Intelligence Index 2027](https://docs.google.com/spreadsheets/d/1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM/edit) · 3-tab Gold Standard (`Outline`, `Source Links`, hidden `_NoteSourcesDB`, **Rule 178**), `110+` live-tracked PDFs (Google Drive `3.AGENTIC AI/.BOOKS`), `_PDF_Extract_Cache/`, and published `0.1` & `0.2` notes + Interactive HTML Decks |
| **Coding** | **Configured** | Settings file ready in [`engine/subjects/coding.json`](engine/subjects/coding.json) |

### 3-Part Source Tracking Architecture (Every Master Sheet)

| Component | Location | Role |
|---|---|---|
| **1. `Source Links` Tab** | Master Sheet | Master catalog of all books, courses, URLs, and random sources with verified inside-book titles, authors, Drive upload timestamps & clickable links |
| **2. `_NoteSourcesDB` Tab** | Master Sheet | Relational join table mapping every written note to its exact book/course references, chapters, and real concept coverage `%` (populated in the same turn a note is marked `Written`, **Rule 167**) |
| **3. Teal Source Switcher** | Right columns of Outline tabs | Live `Ref # ▼` dropdown + `INDEX/MATCH` formulas that dynamically display any reference's Name, Type, URL, Chapter & Coverage `%` right beside each note row |

Every Master Sheet edit is validated through `gdrive readonly export` + [`engine/scripts/audit_master_sheet.py`](engine/scripts/audit_master_sheet.py) (`0` issues required).

---

## 3. How a Note & Interactive HTML Deck Are Built

| Step | Stage | What Happens |
|---:|---|---|
| **1** | **Select Mode** | Choose **Single-Agent** (fast) or **Multi-Agent (`multi_agent/`)** (6-agent pipeline) (**Rule 139**) |
| **2** | **Provide Source** | Share a Google Drive book/course link, any website URL, or drop a file into `Ingestion/Random/` |
| **3** | **Confirm Topic** | Agent asks which subject and topic the source belongs to before using it (**Rule 128**) |
| **4** | **Index Source** | Saves verified metadata to `Source Links` (and uploads `Ingestion/Random/*` 100% to Drive per **Rule 160**) |
| **5** | **Extract (Layer 1)** | [`ingest_universal_source.py`](engine/scripts/ingest_universal_source.py) + [`extract_md_visuals.py`](engine/scripts/extract_md_visuals.py) extract ~95–100% concepts + deduplicated figures |
| **6** | **Build (Layer 2)** | [`universal_note_builder.py`](engine/scripts/universal_note_builder.py) builds the Cognitive 8-Block Portrait `.docx` (**Rules 158 & 169**) + standalone Interactive HTML Deck (**Rule 159 & Rule 166**) |
| **7** | **Audit (Layer 3)** | [`audit_source_completeness.py`](engine/scripts/audit_source_completeness.py) + **Cold-Read Fresher Audit** + **Live Browser `getBBox()` Audit (`1406×791`)** verify zero defects |
| **8** | **Publish & Sync** | Updates Google Doc & Drive HTML deck in place, archives original figures in `Assets/Images/`, wires `_NoteSourcesDB` + Teal Source Switcher (**Rule 167**), and passes `audit_master_sheet.py` |

### Finalized Gold Standards

- **Study Notes ([`documentation/note-gold-standard.md`](documentation/note-gold-standard.md)):** **Cognitive 8-Block Universal Note Architecture** (**Rule 169**, `8.5" × 11.0"` Portrait, **Rule 158**), 3-domain plug-ins (`Development`, `Coding`, `Artificial Intelligence`), Diagram-First layout with 4K Pro C4-Plus diagrams, Blue `#1D4ED8` inline definitions, newline Bold Indigo `#302E82` ordering markers, yellow-highlighted (`#FEF08A`) inline `[Source: ...]` provenance tags (**Rule 141**), ~95–100% concept capture (**Rule 142**), runnable Block 5 code/tests, **Active-Recall Check (3–5 Qs) + 1-Minute Cheat Sheet** in Block 7, and zero leaked internal rule jargon.
- **Interactive HTML Slide Decks ([`documentation/slide-gold-standard.md`](documentation/slide-gold-standard.md)):** **Rules 159 & 166** permanently replace legacy Google Slides / `.pptx`. Every note gets ONE standalone self-contained HTML deck uploaded directly to its `Slides - <Note Name>` Google Drive folder (no local `presentations/` folder in Git; zero external CDN, zero `<img>`, pure inline animated SVG + interactive controls following the **Generic `F1–F8` Blueprint** modeled on `Science of Backend Engineering`), live browser + `getBBox()` audited at `1406×791`.

---

## 4. 6-Agent Multi-Agent Pipeline (`multi_agent/`)

![Multi-Agent Notebook — 6-Agent Multi-Agent Architecture](architecture/architecture%20image/multi_agent_architecture.png)

```mermaid
flowchart TB
    USER(["User Request + Source"])
    ORCH["01 · Orchestrator (Control Plane)"]
    RES["02 · Research & Source Specialist"]
    WRT["03 · Content Writer Specialist"]
    BLD["04 · Visual & Interactive HTML Deck Builder"]
    QA["05 · Rules Gate, Cold-Read & Live Browser Auditor"]
    PUB["06 · Cloud Publisher & Sheet Manager"]
    CLOUD[("Google Drive + Master Sheet")]

    USER --> ORCH --> RES
    RES -->|"Source Brief + Citations"| WRT
    WRT -->|"9-Section Content + Visual Specs"| BLD
    BLD -->|"Portrait DOCX + 4K PNGs + HTML Deck"| QA
    QA -->|"GATE PASS (Browser + Cold-Read)"| ORCH
    QA -.->|"GATE FAIL: exact fix list"| WRT
    ORCH -->|"Approved Package"| PUB --> CLOUD
```

| # | Sub-Agent | Model Tier (`Model`) | Write | Web | Output Schema | Responsibilities |
|---|---|---|---|---|---|---|
| **01** | **Orchestrator** (`01_orchestrator.md`) | `balanced` (`inherit`) | Yes | No | — | Confirms Single vs. Multi-Agent mode, reads `sheet_memory.md`, coordinates stages `02 → 06`, manages checkpoints & retries (`max 2`) via `pipeline_state.py` |
| **02** | **Research & Source** (`02_research_source.md`) | `fast` (`flash`) | No | Yes | `research_bundle.schema.json` | Extracts PDFs/courses via cache, checks official RFCs/docs (skipped in `STRICT_SOURCE_ONLY`), supplies `source_tag` labels & concept inventory |
| **03** | **Content Writer** (`03_content_writer.md`) | `reasoning` (**`Gemini Neon (High)`**) | Yes | No | `note_draft.schema.json` | Writes standalone Zero-to-Senior Cognitive 8-Block notes (**Rules 169 & 182**) with Blue `#1D4ED8` definitions, yellow `[Source: ...]` tags, runnable code & Cheat Sheet |
| **04** | **Visual & Deck Builder** (`04_visual_deck_builder.md`) | `reasoning` (**`Gemini Neon (High)`**) | Yes | No | — | Renders 4K Pro C4-Plus PNGs, builds Portrait `.docx` (`#FEF08A` highlights), and builds the **Standalone Interactive HTML Deck (`F1–F8` Blueprint)** |
| **05** | **Rules & Browser Auditor** (`05_rules_auditor.md`) | `reasoning` (**`Gemini Neon (High)`**) | No | No | `audit_report.schema.json` | Runs `watch_rules_gate.py`, Cold-Read Fresher Audit, concept-coverage audit, AND **live browser screenshot + SVG `getBBox()` check at `1406×791`** |
| **06** | **Cloud Publisher** (`06_cloud_publisher.md`) | `fast` (`flash`) | Yes | No | `publish_receipt.schema.json` | Handles bare PowerShell `gdrive`/`gsheets` ops: in-place uploads, `Assets/Images/` archival, `_NoteSourcesDB` + Teal Source Switcher wiring (**Rule 167**), `.trash` quarantine & Sheet audit |

See [`multi_agent/MULTI_AGENT_GUIDE.md`](multi_agent/MULTI_AGENT_GUIDE.md), [`multi_agent/config.json`](multi_agent/config.json), [`multi_agent/schemas/handoff_contract.md`](multi_agent/schemas/handoff_contract.md), and [`multi_agent/evals/golden_cases.json`](multi_agent/evals/golden_cases.json).

---

## 5. Watcher Mission Control GUI & 9 Live Daemons (`watcher_gui/`)

All background automation is managed from the **Windows Taskbar Desktop App** (**`Notebook Watcher Control.lnk`** inside [`apps/`](apps/) → [`apps/watcher_gui/watcher_control_gui.py`](apps/watcher_gui/watcher_control_gui.py) with custom multi-resolution icon [`apps/watcher_gui/watcher_app.ico`](apps/watcher_gui/watcher_app.ico)) — or started headless from PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File engine\scripts\start_watchers.ps1
```

![Multi-Agent Notebook — Watcher Control Panel](architecture/architecture%20image/watcher_control_panel.png)

### Mission Control GUI Highlights (`apps/watcher_gui/watcher_control_gui.py`)

| Capability | What It Does |
|---|---|
| **Fixed Split-Pane Layout (`58%` Left / `42%` Right)** | Pixel-locked 2-column grid (verified **`0` clipping/overflow issues** at both `1920×1020` and `1280×760` / 150% DPI) — panels never shift or drift |
| **2-Stage Verification on Every Card (`🔍 Scan` + `✅ Job`)** | Separates **Step 1 (`🔍 Scan`: did it scan/watch?)** from **Step 2 (`✅ Job`: did it finish its real end-to-end job?)** — e.g., PDF Watcher's `✅ Job` turns **GREEN** only when every newly detected PDF is verified inside Artificial Intelligence Index 2027 `Source Links` |
| **Unified Rich Cards (All 9 Watchers)** | Every card has a 3-row header, a wrapped multi-line status bar (zero clipped text), and its own embedded item-by-item detail table with **dedicated vertical + horizontal scrollbars**, **independent mouse-wheel scrolling**, and preserved scroll position across 3s refreshes |
| **PDF Book Library Tracker (Card #1 — Top Priority)** | Shows **`Prev → Now (+New · -Del · Renamed)`** and a 6-column table (`# · Book Title · Author · Folder · Added to Drive · Synced At`) ordered by exact Google Drive upload time (`createdTime`) with the **newest book highlighted in green at Row `#1`** |
| **Left & Right `⚡ Force Complete` + `🤖 To Agent`** | Every individual watcher card on the left has its own **`⚡ Force Complete`** button (plus `■ Stop` / `▶ Start`, `🔍 Scan`, `↻`, `📄 Log`). On the right, **`⚡ Force Complete ALL`** clears all pending items in one click, and **`🤖 To Agent`** dispatches AI-only tasks straight to Antigravity's `ConversationService` API + `.agents_live/pending_agent_tasks.jsonl` + Clipboard |
| **12-Hour `AM/PM` Clock Everywhere** | Every timestamp across cards, tables, commits, logs, and footer uses strict 12-hour `AM/PM` format (zero 24-hour times) |
| **Right-Click Copy Everywhere (`📋` + `Ctrl+C`)** | Right-click any row in **any** watcher table, Incomplete/Completed tasks table, or log box to **`📋 Copy Row / Issue`** or **`🤖 Copy Prompt for Agent`** straight to your clipboard |
| **5 Right-Pane Inspector Tabs** | **`📋 Tasks`** (Incomplete vs. Completed tables with watcher filter & Force Complete) · **`🔍 Git Sync`** (live dirty files + `⚡ Commit & Push` + commits) · **`📜 Logs`** (dark console + 1-click log viewers) · **`⚡ Feed`** (last 50 live events) · **`📖 Jobs`** (all 9 watchers' **Script Auto-Solve vs. Needs AI Agent** breakdown) |

### All 9 Live Background Watchers

| # | Watcher Script | Step 1 · What It Scans / Watches | Step 2 · Real End-to-End Job (Turns `✅ Job` Green) |
|---:|---|---|---|
| **1** | [`watch_pdf_library.py`](engine/scripts/watch_pdf_library.py) (`run_pdf_library_watch.ps1 -Watch`) | Polls watched Google Drive PDF folders every 5 min (PDF-only, Drive `createdTime` order) | Every newly added PDF is verified inside Master Sheet **`Source Links`** with inside-book title & author (**Rule 162**) |
| **2** | [`watch_github_autopush.py`](engine/scripts/watch_github_autopush.py) | Watches local working tree & git status (respecting `.gitignore`) | Commits, rebases, and pushes to `origin/main` so `0` dirty files and `↑0 ↓0` remain |
| **3** | [`watch_universal_rules.py`](engine/scripts/watch_universal_rules.py) | Watches `rules/*.md` (GitHub) and Git-ignored `chat/` (Google Drive) | Pushes rule updates to GitHub and auto-uploads `chat/` to Drive **`Chatlog (never delete)`** (**Rule 174**) |
| **4** | [`watch_sheet_standards.py`](engine/scripts/watch_sheet_standards.py) | Scans Doc/Slide SHA8 hashes & Master Sheet ↔ Drive links every 60s | `Sheet Live Read = YES`, safe `_SearchIndex` / banner recount sync, and `0` unresolved deletion alerts (**Rule 135**) |
| **5** | [`watch_agent_activity.py`](engine/scripts/watch_agent_activity.py) | Watches repository edits & commits across Claude Code and Antigravity | Appends live events to `.agents_live/events.jsonl` & `FEED.md` (**Rule 117**) |
| **6** | [`watch_documentation.py`](engine/scripts/watch_documentation.py) | Watches project scripts and files for additions or edits | Regenerates [`documentation/reference/`](documentation/reference/INDEX.md) with `0` stale script pages |
| **7** | [`watch_architecture.py`](engine/scripts/watch_architecture.py) | Watches top-level folder structure and script categories | Redraws `architecture/architecture image/*.png` and confirms `0` missing README descriptions |
| **8** | [`watch_rules_gate.py`](engine/scripts/watch_rules_gate.py) | Watches `rules/*.md` hashes and note/deck compliance checks | Enforces **Rule 110** with `0` failed compliance gates |
| **9** | [`watch_diagrams.py`](engine/scripts/watch_diagrams.py) | Watches `engine/diagram_style/` icon store and rendered PNGs | Syncs icon store and verifies `0` text/box overlap defects |

### What Watchers Solve Automatically vs. When an AI Agent Is Needed

| Solved 100% by Watcher Scripts (No AI · `$0` · 24/7) | Handed Off to an AI Agent (`🤖 To Agent` / Right-Click Copy) |
|---|---|
| Auto-committing, rebasing & pushing repo edits & rules; auto-uploading Git-ignored `chat/` to Google Drive (**Rule 174**) | Resolving real Git merge conflicts when two agents edit the exact same lines |
| Detecting `ADDED / RENAMED / MOVED / MODIFIED / DELETED` PDFs in Drive every 5 min with exact `createdTime` order | Reading inside title/copyright pages of newly added PDFs to extract true Main Title, Author & Category for `Source Links` (**Rule 162**) |
| Regenerating `documentation/reference/*.md`, redrawing `architecture/architecture image/*.png`, computing Doc/Slide SHA8 hashes & recounting Sheet banners | Updating human-written prose in `README.md`, rewriting notes/HTML decks to pass Cold-Read / `getBBox()` audits, or fixing visual SVG overlaps |
| Logging live events & detecting Sheet ↔ Drive deletions | Approving/clearing Sheet ↔ Drive deletion alerts (**Rule 135** intentionally blocks auto-delete/auto-restore) and running live OAuth Sheet scans when background `pythonw` lacks credentials |

---

## 6. Repository Layout & Source Ingestion

> **Single `README.md` Policy:** Strictly one `README.md` lives at the repository root; subfolder guides are named after their topic (e.g., `MULTI_AGENT_GUIDE.md`, `pro-c4-overview.md`, `SCRIPTS_CATALOG.md`).

```
Multi-Agent-Notebook/
├── README.md            Single root project overview (Rule 10)
├── AGENTS.md            Master instructions for every AI agent
├── CLAUDE.md            Points Claude Code to AGENTS.md
├── requirements.txt     Core Python runtime dependencies
├── .github/workflows/   GitHub Actions CI (ci.yml: JSON check, py_compile, unit tests, golden evals)
├── .gitignore           Strictly ignores Ingestion/Random/, chat/, and .agents_live/
├── apps/                Windows Taskbar Desktop Apps (`apps-guide.md`, `.lnk` launchers, `watcher_gui/`, `docs_gui/`)
├── multi_agent/         6-agent pipeline v3 (`MULTI_AGENT_GUIDE.md`, `config.json`, `agents/01–06`, `schemas/*.schema.json`, `evals/`)
├── rules/               Universal rules (1–182) + subject-specific rules (HITL Rule-Scope Gate, Rule 164)
├── chat/                Git-ignored · Google Drive-only (`Chatlog (never delete)`, mandatory new-PC download gate, Rule 174)
├── engine/
│   ├── scripts/         Universal engine, note/diagram/HTML-deck/publishing, CI/schema/state/eval tools & 9 watchers
│   ├── state/           Live snapshots, PDF tracker state, `pipeline_runs.json`, `pipeline_traces.jsonl` & standards ledgers
│   ├── subjects/        One settings file per subject (Development, AI, Coding)
│   └── diagram_style/   Pro C4-Plus style guide (`pro_c4/pro-c4-overview.md`) and icons
├── Ingestion/           Local drop-off folder for random files (untracked; 100% uploaded to Drive per Rule 160)
├── architecture/        Architecture documents and auto-refreshed diagrams
├── documentation/       Gold standards, `Industry Standard Improvements/`, Master Index specs & auto-generated reference catalog
└── Archived/            Archived topics/, legacy Markdown notes, and older projects
```

![Folder structure](architecture/architecture%20image/folder_structure.png)

### Supported Source Inputs

![How a course or a PDF book becomes a note](architecture/architecture%20image/courses_and_books.png)

| Source Input | How It Is Shared | Handling Policy |
|---|---|---|
| **PDF Book Library** | Shared Google Drive folders (AI, Development & Coding) | Auto-tracked every 5 min by `watch_pdf_library.py`; ordered by Drive upload `createdTime`; main title + inside-book author verified (**Rule 162**); cached in Google Drive `_PDF_Extract_Cache/` (**Rule 165**) |
| **Course** | Google Drive link | Stream-extracted via `extract_source_text.py` + `extract_md_visuals.py` into `~/.ai-age-notebook/sources/` |
| **URL (Any Link)** | Any website, engineering blog, IETF RFC, GitHub repo, or Drive link | Cross-checked under 3-Tier Research Policy (**Rule 149**); skipped in `STRICT_SOURCE_ONLY` mode |
| **Random File** | Dropped in [`Ingestion/Random/`](Ingestion/Random/) | Strictly untracked in `.gitignore`; **100% uploaded** to `<Category>/Random Sources/` on Google Drive (**Rule 160**) |

---

## 7. Rules & Compliance Gate

| Rule File | Scope |
|---|---|
| [`rules/universal_rules.md`](rules/universal_rules.md) | Every subject (**Rules 1–182**) |
| [`rules/rules-coding.md`](rules/rules-coding.md) | Coding only (`Coding-Rule 1`: Cognitive 8-Block Coding plug-in) |
| [`rules/rules-development.md`](rules/rules-development.md) | Development only |
| [`rules/rules-artificial_intelligence.md`](rules/rules-artificial_intelligence.md) | Artificial Intelligence only (`AI-Rule 1`: primary PDF book library · `AI-Rule 2`: Cognitive 8-Block AI plug-in) |

Before saving any new rule, agents run the mandatory **HITL Rule-Scope Gate (Rule 164)** to confirm whether it belongs in Universal Rules or a specific subject file.

![Rule categories](architecture/architecture%20image/rule_categories.png)

No note or deck is published without passing the rules & cold-read gates (**Rule 110**):

```bash
python engine/scripts/watch_rules_gate.py check NOTE.docx --type concept
```

Locked **`Note Type` categories (Rule 182):** `Concept`, `Concept + Comparison`, `Catalog`, `Pattern`, and `Walkthrough`. *(Legacy `Case Study`, `Project`, `Step`, and `Overview` [Rule 137] are retired.)*

---

## 8. Scripts, Multi-Agent Sync & Setup

![Script categories](architecture/architecture%20image/script_categories.png)

- Full script inventory: [`engine/SCRIPTS_CATALOG.md`](engine/SCRIPTS_CATALOG.md) and [`documentation/scripts/SCRIPTS.md`](documentation/scripts/SCRIPTS.md).
- **Multi-Agent Sync (Claude Code & Google Antigravity):** Both agents read [`AGENTS.md`](AGENTS.md) and sync before/after every task (**Rule 91**):

```bash
git pull --rebase --autostash origin main
```

- **Prerequisites:** Windows (for the 9 background watchers & Taskbar Mission Control GUI), Git, Python 3.11+ (`pip install -r requirements.txt`), and authenticated `gdrive` / `gsheets` / `gdocs` plugin accounts for cloud publishing.
- **Automated Verification (CI-Mirrored Locally):**

```bash
python -m unittest discover -s engine/scripts -p "test_*.py" -v   # 34 unit tests (stdlib)
python engine/scripts/run_golden_evals.py --ci                   # 9 frozen golden evals
python engine/scripts/validate_handoff.py audit_report FILE.json # JSON Schema handoff check
python engine/scripts/pipeline_state.py status                   # resumable note checkpoints & cost
```

---

## 9. Archive & Deep-Dive Docs

- **Archive:** [`Archived/`](Archived/) preserves earlier `topics/` folders, legacy Markdown notes, and the former [Database Management System](Archived/Database-Management-System/Database_Management_System.md) project with full Git history.
- **Deep-Dive Documentation:**
  - [Project Architecture](architecture/architecture.md) · [Folder Structure](architecture/folderstructure.md) · [File Naming Conventions](architecture/filenaming.md)
  - [Industry Standard Improvements Report](documentation/Industry%20Standard%20Improvements/improvements-report.md) · [Unified Content-Type Standard](documentation/content-types-standard.md)
  - [How It Works](documentation/how-it-works.md) · [Courses & Books Guide](documentation/courses-and-books.md) · [Master Index Architecture](documentation/master-index.md) · [Google Sheet Gold Standard](documentation/sheet-gold-standard.md) · [Watcher Control Guide](documentation/watcher-control-guide.md) · [Apps Guide](apps/apps-guide.md) · [Pro C4 Overview](engine/diagram_style/pro_c4/pro-c4-overview.md) · [Diagram Style Guide](architecture/diagram_style_guide.md)
