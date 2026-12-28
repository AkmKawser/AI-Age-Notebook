# The AI-Age Notebook

> **Single Branch (`main`) · Dual Mode:** Choose between fast **Single-Agent Mode (default)** or the **6-Agent Notebook Factory (`multi_agent/`)**. Both modes share the exact same rules, scripts, Google Drive Docs/Slides, and Master Sheet.

A personal study notebook for **System Design**, **Artificial Intelligence** and **Coding**. Notes are grounded in sources, verified by an independent Rules & Clarity Auditor, published safely by a dedicated Cloud Publisher, and explained mainly with 4K graphical diagrams and Zero-GIF animated slide decks.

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
| 4. Save the link | It goes into the Source Links tab of the outline, so it is never asked for twice. `add_source_link.py` can add it without an agent |
| 5. Read and write | The agent maps prerequisites, reads the source, writes the note with yellow-highlighted `[Source: ...]` tags, and draws 4K diagrams |
| 6. Pass the gates | Every note passes a **Cold-Read Fresher Audit** (and every slide deck passes the automated deck gate) before publishing |
| 7. Publish | The note and deck update in-place on Google Drive (`0` local `.pptx`), and the Master Sheet links straight to `/present` |

The agent may also use web research; the pages it relies on are saved in the same table.

## Repository layout

```
AI-Age-Notebook/
├── AGENTS.md            Instructions for every AI agent
├── CLAUDE.md            Points Claude Code to AGENTS.md
├── multi_agent/         Optional 6-agent specialist pipeline (config.json, agents/01–06, schemas/)
├── rules/               Rules for every agent
├── chat/                Chat log only
├── engine/
│   ├── scripts/         Note, diagram, slide, publishing and watcher scripts
│   ├── subjects/        One settings file per subject
│   └── diagram_style/   Diagram style guide and icons
├── topics/
│   ├── system-design/       cloud-first Master Sheet index (no local .docx)
│   │   ├── 0.FUNDAMENTALS/  Networking, APIs, databases, security, modelling and more
│   │   ├── 1.LLD/           Design patterns
│   │   └── 2.HLD/           Distributed systems, traffic, storage, messaging, case studies
│   ├── artificial-intelligence/
│   └── science-of-coding/
├── Ingestion/           The drop-off folder for random files
├── architecture/        Architecture documents and pictures
├── documentation/       How it works, courses and books, scripts
└── Archived/            Older Markdown notes and projects
```

Each subject tracks its topics in a **cloud-first Master Index Google Sheet** (local `.docx` mirror retired per user request). So far there is one: [System Design — Master Outline & Document Directory (Google Sheet)](https://docs.google.com/spreadsheets/d/1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0/edit).

Current finalized standards:
- **Notes:** 9-Section Story Format with **Inverted Pyramid Intro + `TEEL` body paragraphs**, **Diagram-First** layout (`Pro C4-Plus` 4K PNGs at `9.7 in`), newline **Bold Indigo `#302E82`** ordering markers, **Blue `#1D4ED8`** inline definitions, strict **1-term-per-row** `Pattern → Protocol → Style → Tool` glossaries, yellow-highlighted (`#FEF08A`) inline **`[Source: ...]`** provenance tags, runnable Section 5 code/CLI, and a **Cold-Read Fresher Audit** → [`documentation/note-gold-standard.md`](documentation/note-gold-standard.md)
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

Files dropped in `Ingestion/Random/` stay on the computer and are never committed.

Links are kept on the **`Source Links`** tab of the [Master Index Google Sheet](https://docs.google.com/spreadsheets/d/1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0/edit), and curated community/GitHub links live on the **`External Resources`** tab.

## Scripts

![Script categories](architecture/architecture%20image/script_categories.png)

Most scripts build one particular note or slide deck; a smaller core is reused. The full list, with what each one has hard-coded, is in the [script catalog](engine/SCRIPTS_CATALOG.md). What each script does is in [documentation/scripts/SCRIPTS.md](documentation/scripts/SCRIPTS.md).

## Watchers and sync

On Windows, one command starts all ten background watchers:

```powershell
powershell -ExecutionPolicy Bypass -File engine\scripts\start_watchers.ps1
```

| Watcher | Job |
|---|---|
| `watch_github_autopush.py` | Commits changes once they settle, pulls and pushes |
| `watch_universal_rules.py` | Keeps the rules files and chat log in sync |
| `watch_rules_gate.py` | Enforces the rules gate |
| `watch_diagram_store.py` | Keeps the store of diagram designs and icons |
| `watch_diagram_overlap.py` | Checks diagrams for overlaps |
| `watch_agent_activity.py` | Records what each agent changes |
| `watch_architecture.py` | Redraws the architecture pictures and flags what this README is missing |
| `watch_documentation.py` | Lists every project and Drive file with its purpose and use case, in [documentation/reference/](documentation/reference/INDEX.md) |
| `watch_standards_sync.py` | Tracks SHA256 fingerprints of note/slide/diagram/rule standards and flags older written notes as `Needs Update` |
| `watch_sheet_drive_sync.py` | Two-way deletion & sync safety watcher between the Master Google Sheet and Drive (never auto-deletes; asks first) |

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

[`Archived/`](Archived/) keeps the earlier Markdown notes. It also holds the former [Database Management System](Archived/Database-Management-System/Database_Management_System.md) project, with its commit history.

## Copyright

**© 2026 AkmKawser. All rights reserved.**

This repository is not open source and is not under the MIT License or any other free license. Do not copy, change, share or reuse its notes, rules, scripts or diagrams without written permission. Books, course material and other third-party works stay with their owners. See [LICENSE](LICENSE).

## More

- [Project architecture](architecture/architecture.md)
- [Folder structure](architecture/folderstructure.md)
- [File naming conventions](architecture/filenaming.md)
- [Diagram style guide](architecture/diagram_style_guide.md)
