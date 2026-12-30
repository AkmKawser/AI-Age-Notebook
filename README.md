# The AI-Age Notebook

> **Single Branch (`main`) · Dual Mode:** Choose between fast **Single-Agent Mode (default)** or the **6-Agent Notebook Factory (`multi_agent/`)**. Both modes share the exact same rules, scripts, Google Drive Docs/Slides, and Master Sheet.

A personal study notebook for **System Design**, **Artificial Intelligence** and **Coding**. Notes are grounded in sources, verified by an independent Rules & Clarity Auditor, published safely by a dedicated Cloud Publisher, and explained with 4K graphical diagrams and **Standalone Interactive HTML Slide Decks** (`presentations/`).

## PDF Book Architecture (Extract Once, Reuse Forever — Zero Git Bloat)

```mermaid
flowchart LR
    DRIVE[("Google Drive<br/>Raw PDFs Only<br/>(Never in GitHub)")] -->|"1. Download temp<br/>(delete right after)"| EXT["extract_source_text.py<br/>+ extract_md_visuals.py"]
    EXT -->|"2. Save ONCE (text + TOC)"| CACHE[("~/.ai-age-notebook/sources/<br/>+ Drive _PDF_Extract_Cache/<br/>(Rule 165 · 27 books = 0.61 MB)")]
    EXT -->|"3. Archive figures"| ASSETS[("Google Drive<br/>Note/Assets/Images/<br/>(Rule 154)")]
    CACHE -->|"4. Millisecond BM25 search"| SEARCH["search_sources.py<br/>(SQLite FTS5)"]
    SEARCH -->|"5. Exact passages + pages"| NOTE["9-Section Note<br/>+ Interactive HTML Deck"]
    DRIVE -.->|"Catalog & citations"| SHEET[("Master Sheet<br/>Source Links + _NoteSourcesDB")]
```

| Layer | Where It Lives | Reusable? | In GitHub? | Why |
|---|---|---|---|---|
| **Raw PDF Books** | Google Drive (e.g., `kawserrabbi3@gmail.com → 3.AGENTIC AI/.BOOKS`, `105` tracked PDFs) | Yes (canonical copy, live-tracked every 5 min) | **No** | Public repo + huge copyrighted files |
| **Temp Download** | `scratch/tmp_*` (deleted immediately after extract) | Deleted right after | **No** | Prevents duplicate GBs on local disk |
| **Text & TOC Cache** | `~/.ai-age-notebook/sources/` + **Drive `_PDF_Extract_Cache/`** (Rule 165) | **Yes — backed up on 5 TB Drive, reused forever** | **No** | Instant future search with **SQLite FTS5 (BM25)** across any machine |
| **Extracted Book Figures** | Drive `<Note>/Assets/Images/` (Rule 154) | **Yes — permanent archive** | **No** | Keeps original visual history forever |
| **Book Registry & Citations** | Master Sheet (`Source Links` + `_NoteSourcesDB`) | **Yes — live index** | Metadata only | Verified main title, inside-book author (Rule 162), Drive link & coverage `%` |

**Efficiency rule:** When a new topic needs a book that's already cached, we **never re-download or re-extract the PDF** — `search_sources.py` pulls only the exact matching pages (`~250-word` passages, BM25-ranked) in milliseconds.

## Long-Term Memory Architecture

```mermaid
flowchart TB
    STM["Short-Term (Working) Memory<br/>Active LLM Context Window<br/>(Resets on new chat / compaction)"]
    subgraph LTM["Long-Term External Memory (Survives Restarts & Shared Across Agents)"]
        EP["Episodic Memory (What & When)<br/>chat/chatLog.md · .agents_live/events.jsonl<br/>engine/state/pdf_library_events.jsonl"]
        SEM["Semantic Memory (Facts & Knowledge)<br/>Google Docs Notes · HTML Decks<br/>Master Sheets · _PDF_Extract_Cache/"]
        PROC["Procedural Memory (Rules & How-To)<br/>rules/universal_rules.md · rules-*.md<br/>AGENTS.md · multi_agent/agents/*.md"]
        STATE["Operational State (Live Snapshots)<br/>engine/state/sheet_memory.md<br/>pdf_library_snapshot.json · standards ledgers"]
    end
    LTM -->|"Load only needed slice<br/>(search_sources.py / read)"| STM
    STM -->|"Persist new facts, rules,<br/>logs & sync state"| LTM
```

| Memory Type | Cognitive Role | Stored Where (This Project) | Persists Across Sessions? |
|---|---|---|---|
| **Short-Term (Working)** | Active reasoning right now | Current LLM chat context window | **No** (vanishes on reset/compaction) |
| **Long-Term · Episodic** | *"What happened and when"* | **`chat/chatLog.md`**, `.agents_live/events.jsonl`, `engine/state/pdf_library_events.jsonl` | **Yes** (Git-synced chronological log) |
| **Long-Term · Semantic** | *"Facts, concepts & sources"* | Google Docs notes, Interactive HTML decks, Master Sheets (`Source Links` + `_NoteSourcesDB`), **`_PDF_Extract_Cache/`** | **Yes** (Google Drive + 5 TB cache) |
| **Long-Term · Procedural** | *"Rules, workflows & how-to"* | **`rules/universal_rules.md`**, `rules/rules-*.md`, **`AGENTS.md`**, `multi_agent/agents/*.md`, `documentation/*-gold-standard.md` | **Yes** (loaded before every task) |
| **Long-Term · Operational State** | *"Current live reality"* | `engine/state/sheet_memory.md`, `pdf_library_snapshot.json`, `note_standards_ledger.json` | **Yes** (auto-updated by watchers) |

**How recall works:** Long-term files stay outside the context window until needed. On each task, an agent loads only the relevant slice (e.g., matching rules, `sheet_memory.md`, or BM25 passages from `search_sources.py`) into **short-term working memory**, then writes new decisions, rules, and state back out to **long-term memory**.

## Multi-Agent Pipeline (`multi_agent/`)

![AI-Age Notebook — 6-Agent Multi-Agent Architecture](architecture/architecture%20image/multi_agent_architecture.png)

```mermaid
flowchart TB
    USER(["You (User Request + Source Folder)"])
    ORCH["1. Orchestrator (Control Plane)<br/>(multi_agent/agents/01_orchestrator.md)"]
    RES["2. Research & Source Specialist<br/>(multi_agent/agents/02_research_source.md)"]
    WRT["3. Content Writer Specialist<br/>(multi_agent/agents/03_content_writer.md)"]
    BLD["4. Visual & Deck Builder<br/>(multi_agent/agents/04_visual_deck_builder.md)"]
    QA["5. Rules Gate & Clarity Auditor<br/>(multi_agent/agents/05_rules_auditor.md)"]
    PUB["6. Cloud Publisher & Sheet Manager<br/>(multi_agent/agents/06_cloud_publisher.md)"]
    CLOUD[("Google Drive + Master Sheet<br/>(Single Cloud Source of Truth)")]

    USER --> ORCH
    ORCH --> RES
    RES -->|"Source Brief + Citations"| WRT
    WRT -->|"Notes / Tech / Anim Specs"| BLD
    BLD -->|"DOCX + temp PPTX + 4K PNGs"| QA
    QA -->|"GATE PASS (STD hash)"| ORCH
    QA -.->|"GATE FAIL: exact fix list"| WRT
    ORCH -->|"Approved batch + IDs"| PUB
    PUB -->|"In-place update, PNG QA & delete local PPTX"| CLOUD
    PUB -->|"publish_report.json"| ORCH
```

See [`multi_agent/MULTI_AGENT_GUIDE.md`](multi_agent/MULTI_AGENT_GUIDE.md), [`multi_agent/config.json`](multi_agent/config.json), and [`multi_agent/schemas/handoff_contract.md`](multi_agent/schemas/handoff_contract.md).

### Sub-Agent Model & Task Assignment

| # | Sub-Agent | Assigned Model | Write | Web | Assigned Tasks |
|---|---|---|---|---|---|
| **01** | **Orchestrator** (`01_orchestrator.md`) | `inherit` | Yes | No | Asks user to pick Single-Agent vs. Multi-Agent mode before every task, reads `sheet_memory.md`, routes stages `02 → 06`, manages audit retries (`max 2`), announces & reports |
| **02** | **Research & Source** (`02_research_source.md`) | `inherit` | No | Yes | Stream-extracts course transcripts & PDFs, verifies official RFCs/docs, supplies exact `source_tag` labels & builds a **Prerequisite / Concept-Placement Plan** |
| **03** | **Content Writer** (`03_content_writer.md`) | **`Gemini Neon (High)`** | Yes | No | Writes **Inverted Pyramid Intro + `TEEL`** 9-Section notes, Blue `#1D4ED8` inline definitions, newline ordering markers, 1-term-per-row glossaries, yellow-highlighted `[Source: ...]` tags, and runnable Section 5 code/CLI |
| **04** | **Visual & Deck Builder** (`04_visual_deck_builder.md`) | **`Gemini Neon (High)`** | Yes | No | Renders 4K `5×` Retina Pro C4-Plus PNGs (`9.7 in`), moving wire-animation frames, 4-panel comics, **Diagram-First** `.docx` (with `#FEF08A` yellow source highlights & real italics), and **Zero-GIF Master Storyboard `.pptx` decks (`30–82+` slides)** |
| **05** | **Rules Gate & Clarity Auditor** (`05_rules_auditor.md`) | **`Gemini Neon (High)`** | No | No | Runs `watch_rules_gate.py`, strict **Cold-Read Fresher Audit**, **Inverted Pyramid / `TEEL` & no-forward-reference check**, glossary/source/newline verification, markdown leak check & visual PNG QA |
| **06** | **Cloud Publisher & Sheet Manager** (`06_cloud_publisher.md`) | `inherit` | Yes | No | Owns 100% of bare PowerShell `gdrive`/`gsheets`: in-place updates, `403` backoff, `PASTE_FORMAT`, `28 px` rows, direct `/present` Slides links in Column `D`, PNG visual Sheet QA, `0` local `.pptx`, `.trash` quarantine & `Dashboard` reconciliation |

## Dual-Mode Workflow (`main`)

| Mode | Folder | When to Use |
|---|---|---|
| **Single-Agent** *(default)* | root scripts | Fast end-to-end single-agent execution |
| **Multi-Agent** | `multi_agent/` | 6-agent specialist pipeline: Research → Writing → 4K Visuals → Audit → Cloud Publish |

![Instructions, data ingestion and publishing](architecture/architecture%20image/architecture_overview.png)

## Contents

- [Subjects](#subjects)
- [How a note is made](#how-a-note-is-made)
- [Repository layout](#repository-layout)
- [Rules](#rules)
- [Sources and ingestion](#sources-and-ingestion)
- [Scripts](#scripts)
- [Watchers, Mission Control & Sync](#watchers-mission-control--sync)
- [Working with several agents](#working-with-several-agents)
- [Setting up](#setting-up)
- [Archive](#archive)
- [Copyright](#copyright)

## Subjects

Each subject has a settings file in [`engine/subjects/`](engine/subjects/).

| Subject | Status |
|---|---|
| **System Design** | **Active:** Master Outline & Document Directory, topic folders, published 9-Section notes & flagship `Science of Backend Engineering` Interactive HTML Deck |
| **Artificial Intelligence** | **Active:** Master Outline (`109` topics, `28` Agentic AI), `105` live-tracked PDF books (`kawserrabbi3@gmail.com → 3.AGENTIC AI/.BOOKS`), `_PDF_Extract_Cache/`, and published `0.1` & `0.2` notes + Interactive HTML Decks |
| **Coding** | Settings file ready (`engine/subjects/coding.json`) |

A `.note` file is System Design unless its top says `SUBJECT: artificial-intelligence` or `SUBJECT: coding`.

The System Design track also aims to turn a project idea, or a system already built, into a full design: requirements, architecture, data model, APIs, testing and deployment.

## How a note is made

| Step | What happens |
|---|---|
| 1. Choose mode | Before any task runs, pick **Single-Agent** (fast) or **Multi-Agent (`multi_agent/`)** (6-agent pipeline) |
| 2. Give a source | A Google Drive link for a book or course; a link or a file for anything else |
| 3. Ask first | The agent asks which subject and topic the source belongs to, and waits |
| 4. Save the link | It goes into the `Source Links` / `Note Sources` tab of the Master Sheet (`Source Type`: Course / PDF / URL / Agent Research), so it is never asked for twice |
| 5. Extract text & visuals | **Layer 1** (`ingest_universal_source.py` + `extract_md_visuals.py`) extracts near-100% concepts AND deduplicates all embedded course `.md` / PDF figures into a contact sheet |
| 6. Write & adapt visuals | **Layer 2** (`universal_note_builder.py`) builds a composable 9-Section note with unlimited per-section adapted 4K Pro C4-Plus diagrams, yellow `[Source: ...]` tags, and runnable code |
| 7. Pass the gates | **Layer 3** (`audit_source_completeness.py`) + **Cold-Read Fresher Audit** verify ≥ 90% concept capture, source visual adaptation, zero unexplained terms, and deck gate pass |
| 8. Publish & audit Sheet | The note and deck update in-place on Google Drive (`0` local `.pptx`), Master Sheet links straight to `/present` & `Online Resources`, and `audit_master_sheet.py` verifies `0` issues |

### 3-Layer Universal Source-to-Note Engine

To absorb **~95–100% of any source** (course `.md` with embedded images, PDF book, research paper, RFC, GitHub repo, or web article) across any subject without losing diagrams, tables, math, or live demos:

| Layer | Script | What It Does |
|---|---|---|
| **Layer 1 · Ingestion** | [`engine/scripts/ingest_universal_source.py`](engine/scripts/ingest_universal_source.py) + [`extract_md_visuals.py`](engine/scripts/extract_md_visuals.py) | Plug-in adapters (`CourseMd`, `PdfBook`, `WebUrl`, `PlainText`) that output one canonical `UniversalSourceBundle` (`concept_inventory`, perceptual-hash deduplicated `visual_inventory` + contact sheet, `code_demo_inventory`, `table_data_inventory`) |
| **Layer 2 · Builder** | [`engine/scripts/universal_note_builder.py`](engine/scripts/universal_note_builder.py) | Composable block-based 9-Section `.docx` builder supporting **unlimited** `diagram`, `prose`, `table`, `code`, `callout`, `math`, and `steps` blocks inside every section |
| **Layer 3 · Auditor** | [`engine/scripts/audit_source_completeness.py`](engine/scripts/audit_source_completeness.py) | 4-Dimension Completeness Auditor checking Concept Coverage %, Visual Coverage, Code/Table Coverage, `[Source: ...]` provenance tags, and zero leaked markdown |

The agent may also use web research; the pages it relies on are saved in the same table.

## Repository layout

> **Single `README.md` Policy:** Strictly one `README.md` exists at the repository root; subfolder guides are named after their topic (e.g., `MULTI_AGENT_GUIDE.md`, `PRO_C4_GUIDE.md`, `SCRIPTS_CATALOG.md`).

```
AI-Age-Notebook/
├── README.md            Single root project overview
├── AGENTS.md            Instructions for every AI agent
├── CLAUDE.md            Points Claude Code to AGENTS.md
├── .gitignore           Strictly ignores only Ingestion/Random/ and .agents_live/
├── presentations/       Standalone Interactive HTML slide decks (Rule 159 & Rule 166 F1–F8 standard)
├── watcher_gui/         Windows Taskbar Mission Control GUI (watcher_control_gui.py + watcher_app.ico)
├── multi_agent/         Optional 6-agent specialist pipeline (MULTI_AGENT_GUIDE.md, config.json, agents/01–06, schemas/)
├── rules/               Universal rules + subject-specific rules (HITL Rule-Scope Gate, Rule 164)
├── chat/                Chat log only (Episodic Long-Term Memory)
├── engine/
│   ├── scripts/         Universal 3-layer engine, note/diagram/HTML-deck/publishing, audit & 9 watcher scripts
│   ├── state/           Live snapshots, PDF book tracker state, standards ledgers & task history
│   ├── subjects/        One settings file per subject
│   └── diagram_style/   Pro C4-Plus style guide (PRO_C4_GUIDE.md) and icons
├── Ingestion/           Local drop-off folder for random files (untracked; 100% uploaded to Drive per Rule 160)
├── architecture/        Architecture documents and auto-refreshed diagrams
├── documentation/       Gold standards, how it works, courses/books guide, reference catalog
└── Archived/            Archived topics/ folder, legacy Markdown notes, and older projects
```

Each subject tracks its topics in a **cloud-first Master Index Google Sheet** ([System Design — Master Outline & Document Directory](https://docs.google.com/spreadsheets/d/1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0/edit)):
- **Outline Tabs (`1. Fundamentals`, `2. HLD`, `4. Projects` — `A:O`):** Direct **`/present`** Slides links (`Col D`), `Related Source` (`Col E`), live `Source Coverage %` (`Col F`), dropdowns on `G/H/J/K`, and 1-click **`Online Resources`** jump links (`Col O`).
- **`Note Sources` Tab (`A:J` + `L4:R19` Summary):** Tracks multi-reference provenance per note with a 4-option **`Source Type`** dropdown (`Course / PDF / URL / Agent Research`), native clickable links (`Col F`), Note Share % (`Col H`), and real **Concept Coverage %** (`Col J`).
- **`GitHub Repos` & `Online Resources` Tabs:** **`1,864`** star-sorted System Design GitHub repositories across 7 groups (`GitHub Repos`) plus a per-topic 1-click resource hub (`Online Resources`).
- **Permanent Sheet Health Gate:** Every Sheet edit is verified via `gdrive readonly export` + [`engine/scripts/audit_master_sheet.py`](engine/scripts/audit_master_sheet.py) (`0` issues).

Current finalized standards:
- **Notes:** Composable 9-Section Story Format with **Inverted Pyramid Intro + `TEEL` body paragraphs**, **Diagram-First** layout with **unlimited per-section 4K Pro C4-Plus diagrams** (including adapted source visuals archived in Drive `Assets/Images/` per Rule 154), **95–100% concept capture** from user-provided sources, `8.5" × 11.0"` Portrait (Rule 158), newline **Bold Indigo `#302E82`** ordering markers, **Blue `#1D4ED8`** inline definitions, yellow-highlighted (`#FEF08A`) inline **`[Source: ...]`** provenance tags, runnable Section 5 code/CLI, same-turn `_NoteSourcesDB` + Teal Source Switcher wiring (Rule 167), and a **Cold-Read Fresher Audit** → [`documentation/note-gold-standard.md`](documentation/note-gold-standard.md)
- **Slides (Final Standard — Rule 159 & Rule 166):** ONE **Standalone Interactive HTML Deck** per note (`presentations/<topic-slug>/index.html`, zero external CDN, zero `<img>`, pure inline SVG + interactive controls following the **Generic `F1–F8` Blueprint** modeled on `Science of Backend Engineering`, live browser + `getBBox()` audited at `1406×791` by Agent 05; legacy Google Slides / `.pptx` permanently retired) → [`documentation/slide-gold-standard.md`](documentation/slide-gold-standard.md)

The same layout as a picture:

![Folder structure](architecture/architecture%20image/folder_structure.png)

## Rules

| File | Applies to |
|---|---|
| [`rules/universal_rules.md`](rules/universal_rules.md) | Every subject (Rules 1–167) |
| [`rules/rules-system_design.md`](rules/rules-system_design.md) | System Design only |
| [`rules/rules-artificial_intelligence.md`](rules/rules-artificial_intelligence.md) | Artificial Intelligence only (`AI-Rule 1`: primary PDF book library) |

A new rule for one subject goes in `rules/rules-<subject>.md` (gated by the mandatory **HITL Rule-Scope Gate**, Rule 164). Every rule belongs to one of seven categories:

![Rule categories](architecture/architecture%20image/rule_categories.png)

No note is published without the rules gate. Read every rules file, then run:

```bash
python engine/scripts/watch_rules_gate.py check NOTE.docx --type concept
```

The other types are `catalog`, `case-study`, `project`, `step` and `deck`. Publish only the file that passed. *(No `Overview` notes are created.)*

## Sources and ingestion

![How a course or a PDF book becomes a note](architecture/architecture%20image/courses_and_books.png)

How courses and books are read: [documentation/courses-and-books.md](documentation/courses-and-books.md). How the whole project works: [documentation/how-it-works.md](documentation/how-it-works.md). The tabs of the Master Index: [documentation/master-index.md](documentation/master-index.md), and their style: [documentation/index-format.md](documentation/index-format.md).

| Source | How it is shared |
|---|---|
| Book (PDF) | Google Drive folder/link (tracked live by `watch_pdf_library.py`; ordered by Drive upload `createdTime`) |
| Course | Google Drive link |
| URL (any link) | Any website URL, blog, RFC, GitHub repo, or Google Drive link |
| Random (paper, article, image, audio) | A link, or a file dropped in [`Ingestion/Random/`](Ingestion/Random/) (untracked in Git; 100% uploaded to Drive per Rule 160) |

Links and provenance live across the **`Source Links`**, **`Note Sources`**, **`GitHub Repos`** (`1,864` repos), **`Online Resources`**, and **`External Resources`** tabs of the [Master Index Google Sheet](https://docs.google.com/spreadsheets/d/1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0/edit).

## Scripts

![Script categories](architecture/architecture%20image/script_categories.png)

Most scripts build one particular note or slide deck; a smaller core is reused. The full list, with what each one has hard-coded, is in the [script catalog](engine/SCRIPTS_CATALOG.md). What each script does is in [documentation/scripts/SCRIPTS.md](documentation/scripts/SCRIPTS.md).

## Watchers, Mission Control & Sync

On Windows, launch the **pinnable Taskbar Desktop App** (**`AI-Age Watcher Control`** → [`watcher_gui/watcher_control_gui.py`](watcher_gui/watcher_control_gui.py) with custom icon [`watcher_gui/watcher_app.ico`](watcher_gui/watcher_app.ico)), or start all **9 background watchers** from PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File engine\scripts\start_watchers.ps1
```

### Watcher Mission Control Features (`watcher_gui/watcher_control_gui.py`)

- **Fixed Split-Pane Layout (`56%` Left / `44%` Right):** Pixel-locked panels that never drift or shift — all 9 watcher cards fit cleanly on the left, with 4 live inspector tabs fixed on the right.
- **12-Hour `AM/PM` Clock Everywhere:** Every scan time, refresh clock, commit time, and task timestamp uses 12-hour `AM/PM` format (zero 24-hour timestamps).
- **PDF Book Library Tracker (Card #1 — Top Priority):**
  - Displays live diff counts (**`Prev → Now (+New · -Del · Renamed)`**) and `Last scan` in 12-hour `AM/PM`.
  - Embedded table with **dedicated vertical & horizontal scrollbars** and independent mouse-wheel scrolling showing **`#` | `Book Title` | `Author` | `Folder` | `Added to Drive (12h)` | `Synced At (12h)`**, ordered chronologically by exact Google Drive upload time (`createdTime`) with the latest book highlighted at the bottom.
- **Clear Single Start/Stop Toggle + `🔍 Force Scan` on All 9 Watchers:** Every card shows one clear `● RUNNING (PID ...)` / `○ STOPPED` badge, one `▶ Start` / `■ Stop` toggle, and a `🔍 Force Scan` manual override button (plus `🔍 Force Scan ALL (9)` and `⚡ Force Git Sync`).
- **4-Tab Right Inspector:**
  1. **`📋 Tasks (Pending & Done)`** — Split table showing all **Incomplete / Failed / Pending / Stopped** watcher tasks (with 1-click `🔍 Fix / Force Selected`) vs. **Completed Previous Watcher Tasks**, filterable per watcher.
  2. **`🔍 Unsynced / Git Status`** — Live `git status --porcelain` dirty/untracked files + 1-click `⚡ Force Commit & Push` + latest 12 commits.
  3. **`📜 Live Output & Logs`** — Dark live stdout/stderr console + 1-click log viewers (`Autopush Log`, `Rules Log`, `Standards`, `Sheet Alerts`, `PDF Report`).
  4. **`⚡ Live Activity Feed`** — Last 50 repository events from `.agents_live/events.jsonl`.

![AI-Age Notebook — Watcher Control Panel](architecture/architecture%20image/watcher_control_panel.png)

| # | Watcher | Job |
|---|---|---|
| **1** | `watch_pdf_library.py` (`run_pdf_library_watch.ps1 -Watch`) | Multi-account Drive PDF tracker (`kawserrabbi3@gmail.com → 3.AGENTIC AI/.BOOKS`, `105` PDFs): auto-polls every 5 min for `ADDED`, `RENAMED`, `MOVED`, `MODIFIED`, `DELETED` PDFs ordered by Drive `createdTime` (Rule 162) |
| **2** | `watch_github_autopush.py` | Commits changes once they settle, rebases, pulls, and pushes to `origin/main` |
| **3** | `watch_universal_rules.py` | Keeps `rules/universal_rules.md`, subject rules, and `chat/chatLog.md` in sync |
| **4** | `watch_rules_gate.py` | Enforces the rules gate and tracks rule hashes |
| **5** | `watch_diagrams.py` | Merged daemon: icon store sync (`watch_diagram_store.py`) + overlap checks (`watch_diagram_overlap.py`) |
| **6** | `watch_agent_activity.py` | Records file additions, edits, and commits into `.agents_live/events.jsonl` & `FEED.md` |
| **7** | `watch_architecture.py` | Redraws `architecture/architecture image/*.png` and flags what this README is missing |
| **8** | `watch_documentation.py` | Regenerates every project & Drive file reference page in [documentation/reference/](documentation/reference/INDEX.md) |
| **9** | `watch_sheet_standards.py` | Merged daemon: dual Doc/Slide standards sync (`watch_standards_sync.py`) + two-way Sheet ↔ Drive safety sync (`watch_sheet_drive_sync.py`) |

## Working with several agents

Claude Code and Google Antigravity both work in this repository and read the same [`AGENTS.md`](AGENTS.md). Before editing, pull:

```bash
git pull --rebase --autostash origin main
```

Agents without hooks read and announce activity themselves:

```bash
python engine/scripts/watch_agent_activity.py inbox --agent YOURNAME
python engine/scripts/watch_agent_activity.py say --agent YOURNAME "writing note 0.4.3"
```

## Setting up

You need Git, Python 3 and Windows for the watchers. The diagram scripts also need Playwright. Publishing needs access to the author's Google Drive, so those scripts will not run as they are for anyone else.

## Archive

[`Archived/`](Archived/) keeps the archived `topics/` folder, earlier Markdown notes, and the former [Database Management System](Archived/Database-Management-System/Database_Management_System.md) project, with full commit history.

## Copyright

**© 2026 AkmKawser. All rights reserved.**

This repository is not open source and is not under the MIT License or any other free license. Do not copy, change, share or reuse its notes, rules, scripts or diagrams without written permission. Books, course material and other third-party works stay with their owners. See [LICENSE](LICENSE).

## More

- [Project architecture](architecture/architecture.md)
- [Folder structure](architecture/folderstructure.md)
- [File naming conventions](architecture/filenaming.md)
- [Diagram style guide](architecture/diagram_style_guide.md)
