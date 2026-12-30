# The AI-Age Notebook

> **Single Branch (`main`) · Dual Mode:** Choose between fast **Single-Agent Mode (default)** or the **6-Agent Notebook Factory (`multi_agent/`)**. Both modes share the exact same rules, scripts, Google Drive Docs/Slides, and Master Sheet.

A personal study notebook for **System Design**, **Artificial Intelligence** and **Coding**. Notes are grounded in sources, verified by an independent Rules & Clarity Auditor, published safely by a dedicated Cloud Publisher, and explained mainly with 4K graphical diagrams and Zero-GIF animated slide decks.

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
| **Raw PDF Books** | Google Drive (e.g., `3.AGENTIC AI/.BOOKS`) | Yes (canonical copy) | **No** | Public repo + huge copyrighted files |
| **Temp Download** | `scratch/tmp_*` (deleted immediately after extract) | Deleted right after | **No** | Prevents duplicate GBs on local disk |
| **Text & TOC Cache** | `~/.ai-age-notebook/sources/` + **Drive `_PDF_Extract_Cache/`** (Rule 165) | **Yes — backed up on 5 TB Drive, reused forever** | **No** | Instant future search with **SQLite FTS5 (BM25)** across any machine |
| **Extracted Book Figures** | Drive `<Note>/Assets/Images/` (Rule 154) | **Yes — permanent archive** | **No** | Keeps original visual history forever |
| **Book Registry & Citations** | Master Sheet (`Source Links` + `_NoteSourcesDB`) | **Yes — live index** | Metadata only | Verified main title, inside-book author (Rule 162), Drive link & coverage `%` |

**Efficiency rule:** When a new topic needs a book that's already cached, we **never re-download or re-extract the PDF** — `search_sources.py` pulls only the exact matching pages (`~250-word` passages, BM25-ranked) in milliseconds.

## Long-Term Memory Architecture (Shared Across Claude Code & Antigravity)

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
- [Watchers and sync](#watchers-and-sync)
- [Working with several agents](#working-with-several-agents)
- [Setting up](#setting-up)
- [Archive](#archive)
- [Copyright](#copyright)

## Subjects

Each subject has a settings file in [`engine/subjects/`](engine/subjects/).

| Subject | Status |
|---|---|
| System Design | Active: has a Master Outline, topic folders and published notes |
| Artificial Intelligence | Settings file only; no outline or Drive folder yet |
| Coding | Settings file only; no outline or Drive folder yet |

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
├── multi_agent/         Optional 6-agent specialist pipeline (MULTI_AGENT_GUIDE.md, config.json, agents/01–06, schemas/)
├── rules/               Rules for every agent
├── chat/                Chat log only
├── engine/
│   ├── scripts/         Universal 3-layer engine, note/diagram/slide/publishing, audit & watcher scripts
│   ├── subjects/        One settings file per subject
│   └── diagram_style/   Pro C4-Plus style guide (PRO_C4_GUIDE.md) and icons
├── Ingestion/           Drop-off folder for random files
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
- **Notes:** Composable 9-Section Story Format with **Inverted Pyramid Intro + `TEEL` body paragraphs**, **Diagram-First** layout with **unlimited per-section 4K Pro C4-Plus diagrams** (including adapted source visuals), **95–100% concept capture** from user-provided sources, newline **Bold Indigo `#302E82`** ordering markers, **Blue `#1D4ED8`** inline definitions, strict **1-term-per-row** `Pattern → Protocol → Style → Tool` glossaries, yellow-highlighted (`#FEF08A`) inline **`[Source: ...]`** provenance tags, runnable Section 5 code/CLI, and a **Cold-Read Fresher Audit** → [`documentation/note-gold-standard.md`](documentation/note-gold-standard.md)
- **Slides:** ONE **Zero-GIF Master Storyboard Deck** per note (`universal_opener.py`, Slides 3–13 labeled **`Example for Request–Response Communication Pattern`**, flagship **82-slide `Science of Backend Engineering` deck** showcasing all **8 Communication Patterns × 6 moving-packet steps**, direct **`/present`** links in Column `D`, cloud-only zero local `.pptx`) → [`documentation/slide-gold-standard.md`](documentation/slide-gold-standard.md)

The same layout as a picture:

![Folder structure](architecture/architecture%20image/folder_structure.png)

## Rules

| File | Applies to |
|---|---|
| [`rules/universal_rules.md`](rules/universal_rules.md) | Every subject |
| [`rules/rules-system_design.md`](rules/rules-system_design.md) | System Design only |

A new rule for one subject goes in `rules/rules-<subject>.md`. Every rule belongs to one of seven categories:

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
| Book | Google Drive link |
| Course | Google Drive link |
| Random (paper, article, image, audio) | A link, or a file in [`Ingestion/Random/`](Ingestion/Random/) |

Links and provenance live across the **`Source Links`**, **`Note Sources`**, **`GitHub Repos`** (`1,864` repos), **`Online Resources`**, and **`External Resources`** tabs of the [Master Index Google Sheet](https://docs.google.com/spreadsheets/d/1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0/edit).

## Scripts

![Script categories](architecture/architecture%20image/script_categories.png)

Most scripts build one particular note or slide deck; a smaller core is reused. The full list, with what each one has hard-coded, is in the [script catalog](engine/SCRIPTS_CATALOG.md). What each script does is in [documentation/scripts/SCRIPTS.md](documentation/scripts/SCRIPTS.md).

## Watchers and sync

On Windows, one command starts all eight background watchers (or open the GUI control panel at [`watcher_gui/Watcher_Control.vbs`](watcher_gui/Watcher_Control.vbs)):

```powershell
powershell -ExecutionPolicy Bypass -File engine\scripts\start_watchers.ps1
```

![AI-Age Notebook — Watcher Control Panel (8/8 Running)](architecture/architecture%20image/watcher_control_panel.png)

| Watcher | Job |
|---|---|
| `watch_github_autopush.py` | Commits changes once they settle, pulls and pushes |
| `watch_universal_rules.py` | Keeps the rules files and chat log in sync |
| `watch_rules_gate.py` | Enforces the rules gate |
| `watch_diagrams.py` | Merged daemon: icon store sync (`watch_diagram_store.py`) + overlap checks (`watch_diagram_overlap.py`) |
| `watch_agent_activity.py` | Records what each agent changes |
| `watch_architecture.py` | Redraws the architecture pictures and flags what this README is missing |
| `watch_documentation.py` | Lists every project and Drive file with its purpose and use case, in [documentation/reference/](documentation/reference/INDEX.md) |
| `watch_sheet_standards.py` | Merged daemon: dual Doc/Slide standards sync (`watch_standards_sync.py`) + two-way Sheet ↔ Drive safety sync (`watch_sheet_drive_sync.py`) |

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
