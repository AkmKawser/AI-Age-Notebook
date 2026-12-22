# System Design

> **What this repository is for.** You give it any project, whether a random idea or a real system you have built, and it produces the complete system design: requirements, architecture, data model, APIs, testing and deployment. Everything related to system design lives here, including the conceptual theory (patterns, trade-offs, scalability, reliability), the case studies, and the real-world projects. The goal is to learn design by doing it on real systems, with every note source-grounded and every diagram graphical.

A structured, source-grounded engineering repository for **Software Engineering Fundamentals**, **Low-Level Design (LLD)**, and **High-Level Design (HLD)**. All active study notes are hosted live in **Google Docs on Google Drive**, backed by a local Python ingestion, diagram-rendering, and auditing engine and indexed locally via [`System_Design_Index.docx`](System_Design_Index.docx).

---

## 🎨 Interactive Architecture & Flow Showcase

![Animated Checkout Sequence Diagram](animated_images/checkout-sequence-diagram.svg)

---

## 🏛️ 1. End-to-End Project Architecture (A to Z)

The repository separates **source ingestion, diagram rendering, and automation** (stored locally in Git) from **live study notes** (hosted in Google Docs on Google Drive):

1. **Ingestion Inbox & HITL Routing (`Ingestion/{Books,Courses,Random}/` -> `topics/**/Data_Ingestion/<Channel>/`)**:
   - Any random book, course material, or isolated document/audio file is dropped into [`Ingestion/Books/`](Ingestion/Books/), [`Ingestion/Courses/`](Ingestion/Courses/), or [`Ingestion/Random/`](Ingestion/Random/).
   - [`engine/scripts/watch_books_inbox.py`](engine/scripts/watch_books_inbox.py) detects incoming items (`--check --json` or `--watch --gui`) and prompts for the target topic folder.
   - [`engine/scripts/route_books.py`](engine/scripts/route_books.py) moves the item into `topics/<Track>/<Topic>/Data_Ingestion/<Channel>/<slug>/` with clean, concise naming.
2. **Multi-Channel Source Ingestion (`Data_Ingestion/`)**:
   - Books, courses, and isolated papers/audio are structured inside each topic's `Data_Ingestion/` directory (`Books/`, `Courses/`, `Random/`) for surgical, token-efficient retrieval.
3. **Google Docs Authoring & Visual Engine (`engine/scripts/gdocs_notes/`)**:
   - [`claude_icon_tiles.py`](engine/scripts/gdocs_notes/claude_icon_tiles.py) renders high-DPI (`2048px`) Icon-Tile diagrams, mathematical curves, and 3-layer relationship maps.
   - [`note_engine.py`](engine/scripts/gdocs_notes/note_engine.py) writes structured 21-step study notes directly into the target Google Doc tab in strict ascending serial order, applying consistent callouts, code boxes, and full-width (`698pt`) tables.
4. **Fast Structural Manifest & Smart Cache (`gdocs_manifest.py`)**:
   - [`gdocs_manifest.py`](engine/scripts/gdocs_notes/gdocs_manifest.py) maintains a tiny local [`gdocs_manifest.json`](engine/scripts/gdocs_notes/gdocs_manifest.json) index (`tab_id`, `headings`, `headingId`, `startIndex..endIndex`, `wordCount`, `stepsCount`, `tablesCount`, `imagesCount`) plus a `modifiedTime` smart cache. Checking what is already written across all tabs takes `< 0.1` seconds with zero redundant API calls or token bloat.
5. **Automated Quality & Rendering Auditors**:
   - [`audit_universal.py`](engine/scripts/gdocs_notes/audit_universal.py) runs a 4-layer audit across Google Docs tabs (`--all-tabs --fix`), checking serial order, Pillar Overviews, relationship maps, table widths, image sizes, shading bleed, citations, grammar, and live `#heading=` links.
   - [`audit_rendering.py`](engine/scripts/audit_rendering.py) validates local Markdown files, Mermaid diagram syntax, code fences, and relative image paths.
5. **Cross-Tab Sync & Local Clickable Portal (`System_Design_Index.docx`)**:
   - [`sync_written_to_outline_tabs.py`](engine/scripts/gdocs_notes/sync_written_to_outline_tabs.py) syncs `Written` status badges and live `#heading=` links back to the `Outline.` and `2. HLD` tabs.
   - [`generate_gdocs_portal_docx.py`](engine/scripts/gdocs_notes/generate_gdocs_portal_docx.py) builds [`System_Design_Index.docx`](System_Design_Index.docx) at the repository root with clickable Word hyperlinks to every Google Docs tab and written note.
6. **Legacy Markdown Archive (`Archived/`)**:
   - Historical `.md` study notes are archived inside [`Archived/`](Archived/) for reference while all new notes live in Google Docs.

```mermaid
flowchart TD
    Books["Ingestion/{Books,Courses,Random}/ Inbox"] --> Watcher["watch_books_inbox.py + route_books.py"]
    Watcher --> Topics["topics/ (Data_Ingestion/Books, Courses, Random)"]
    Topics --> Engine["engine/scripts/gdocs_notes/ (note_engine + claude_icon_tiles)"]
    Engine --> GDocs["Google Drive / Google Docs (Live Study Notes)"]
    Engine --> Audit["audit_universal.py (4-Layer Verification & --fix)"]
    Audit --> Sync["sync_written_to_outline_tabs.py"]
    Sync --> Portal["System Design — Master Outline & Document Directory.docx (Cloud-First 1:1 Mirror)"]
    Legacy["Archived/ (Archived Legacy .md Notes)"]
```

---

## 📂 2. Canonical Repository Tree & Leaf Topology

### 2.1 Root Repository Structure

```
System-Design/
├── README.md                                 # Single root project architecture & A-to-Z overview
├── CLAUDE.md                                 # Shared Claude Code + Antigravity sync & rules entry point
├── System Design — Master Outline & Document Directory.docx  # Cloud-First 1:1 local mirror of Master Outline Google Doc
├── .gitignore                                # Repository ignore rules
│
├── Ingestion/                                # 3-Channel Drop-Off Inbox (routed via HITL into topics/**/Data_Ingestion/)
│   ├── Books/                                # Random books & PDFs
│   ├── Courses/                              # Course URLs, syllabi & transcripts
│   └── Random/                               # Isolated papers, cheat-sheets & audio files
│
├── Archived/                                 # Archived legacy .md study notes
│
├── animated_images/                          # Standalone Animated Vector SVGs
│   ├── ui-api-backend-flow.svg               # Horizontal pipeline animation
│   └── checkout-sequence-diagram.svg         # 6-participant 12-step sequence diagram animation
│
├── architecture/                             # Architectural Specifications
│   ├── architecture.md                       # Project subsystem & lifecycle specs
│   ├── folderstructure.md                    # Filesystem topology specification
│   └── diagram_style_guide.md                # Vector & animation style guide
│
├── engine/                                   # Automation, Ingestion & Google Docs Engine
│   └── scripts/                              # Reusable CLI utilities (watch_books_inbox.py, route_books.py, audit_rendering.py, ...)
│       └── gdocs_notes/                      # Google Docs engine (note_engine.py, claude_icon_tiles.py, audit_universal.py, sync_written_to_outline_tabs.py, generate_gdocs_portal_docx.py)

├── Upcoming Updates/                         # Forward-Looking Blueprints
│   └── Upcoming Updates.md                   # Roadmap & planned improvements
│
└── topics/                                   # Domain Knowledge Sources (Data_Ingestion/)
    ├── 0.FUNDAMENTALS/                       # API Architecture, Networking, Security/IAM, Modeling, UML, Frameworks
    ├── 1.LLD/                                # DESIGN_PATTERNS
    └── 2.HLD/                                # Generic Books, Distributed Foundations, Traffic Ingress, Storage, Messaging, Resilience, Case Studies
```

### 2.2 Topic Leaf Node Topology (`topics/`)

Every terminal topic leaf under `topics/` follows a standardized layout organizing raw sources by channel:

```
topics/<Track>/<Topic>/
└── Data_Ingestion/
    ├── Books/
    │   ├── <short_slug>/            # Isolated book folder (PDF + extracted assets)
    │   ├── raw_books/               # Original reference volumes
    │   ├── indices/                 # Fast structural lookup (toc_book*.json, table_of_contents.md)
    │   └── scripts/                 # Book-specific extraction helpers (e.g., query_book.py)
    ├── Courses/                     # Structured course syllabi (curriculum.md) & transcripts/
    └── Random/                      # Isolated papers, cheat-sheets & audio transcripts
```

---

## 📥 3. Source-Aware Data Ingestion Pipelines

Data ingestion operates across three modality channels depending on where the source material originates:

```mermaid
flowchart TD
    A["Raw Input Data Drop / URL"] --> B{"Identify Ingestion Channel"}

    B -->|"Books/ (PDF, EPUB, DOCX)"| C["Channel 1: Two-Tier Book Extraction & Retrieval"]
    C --> C1["Step 1: Route from Books/ Inbox via watch_books_inbox.py & route_books.py"]
    C1 --> C2["Step 2: Table of Contents Index Generation (JSON & Markdown)"]
    C2 --> C3["Step 3: Surgical Page Extraction via query_book.py CLI"]
    C3 --> C4["Step 4: Grounded Google Docs Authoring with Page-Accurate Citations"]

    B -->|"Courses/ (Udemy, YouTube, Web URLs)"| D["Channel 2: Courses Ingestion"]
    D --> D1{"Course Source Platform"}
    D1 -->|"Udemy"| D2["Browser Automation via Playwright"]
    D2 --> D3{"Active Session / Extension?"}
    D3 -- No --> D4["Pause & Request User Login / Extension"]
    D3 -- Yes --> D5["Extract Syllabus, Video Transcripts & Resources"]
    D1 -->|"YouTube / Other Web"| D6["Extract Transcripts / Syllabi / API Content"]
    D5 & D6 --> D7["Save curriculum.md & transcripts/ in Courses/"]

    B -->|"Random/ (Isolated Documents, Audio)"| E["Channel 3: Random Ingestion"]
    E --> E1{"File Modality"}
    E1 -->|"PDF / DOCX / TXT"| E2["Document Parsing & Chunking"]
    E2 --> E3["Structured Reference Indexing"]
    E1 -->|"MP3 / WAV Audio"| E4["Speech-to-Text Pipeline (Whisper / Gemini Audio)"]
    E4 --> E5["Generate Timestamped Transcript (.md / .json)"]
    E5 --> E6["Save & Index Transcript in Random/"]
```

### 3.1 Channel 1: Books Ingestion (Two-Tier Deterministic Retrieval)
- **Objective**: Ingest large reference books without dumping entire PDFs into context, ensuring zero context bloat and page-accurate citations.
- **Directory Layout**: Separates raw PDFs (`raw_books/` or `<short_slug>/`), pre-computed outlines (`indices/toc_book<N>.json` and `indices/table_of_contents.md`), and extraction CLI (`scripts/query_book.py`).
- **Surgical Extraction CLI (`query_book.py` via `pypdf`)**:
  - UTF-8 safe console output on Windows.
  - **Page Range Slicing (`extract`)**: Extracts only the exact `--start` to `--end` page interval tagged with `--- [Page X] ---`.
  - **Keyword Proximity Search (`search`)**: Scans pages case-insensitively and returns `±150`-character snippets with exact page numbers.
  ```bash
  python scripts/query_book.py extract --book 1 --start 45 --end 50 --output snippet.txt
  python scripts/query_book.py search --book 1 --query "consistent hashing" --limit 5
  ```
- **Operating Protocol**: Always check `table_of_contents.md` or `toc_book.json` first, extract only the needed `2–5` page slice, and cite exact book/page numbers in the final notes.

### 3.2 Channel 2: Courses Ingestion (Browser Automation & Transcripts)
- **Target Folder**: `Data_Ingestion/Courses/<Course_Title>/`
- **Workflow**: Uses Playwright browser automation (pausing for user login if an authenticated session such as Udemy is required) to extract section headers, lecture names, video durations, and transcripts, saving `curriculum.md` and `transcripts/`.

### 3.3 Channel 3: Random Ingestion (Isolated Documents & Audio Transcription)
- **Target Folder**: `Data_Ingestion/Random/`
- **Documents (`PDF`, `DOCX`, `TXT`, `MD`)**: Parsed and chunked as ad-hoc papers, blog posts, or cheat-sheets.
- **Audio (`MP3`, `WAV`, `M4A`)**: Transcribed via **OpenAI Whisper** or **Gemini Multimodal Audio** into `<audio_filename>_transcript.md` (readable with speaker labels/timestamps) and `<audio_filename>_transcript.json` (segment-level offsets).

---

## ⚙️ 4. Complete Scripts Reference (`engine/scripts/`)

### 4.1 Ingestion, Watchers, Scaffolding & Auditors (`engine/scripts/`)

| Script | What It Does |
|---|---|
| [`watch_books_inbox.py`](engine/scripts/watch_books_inbox.py) | Watches `Ingestion/{Books,Courses,Random}/` for newly dropped files (`--check --json` or `--watch --gui`) and triggers topic selection. |
| [`watch_github_autopush.py`](engine/scripts/watch_github_autopush.py) | Dual-agent (`Claude` + `Antigravity`) background watcher that polls changes (`5s`), auto-commits after `15s` quiet, pulls with `--rebase --autostash` every `60s`, and pushes to `origin/main` (Rule 91). |
| [`start_watchers.ps1`](engine/scripts/start_watchers.ps1) | Silently launches both `watch_universal_rules.py` and `watch_github_autopush.py` in the background (wired to Windows Startup). |
| [`route_books.py`](engine/scripts/route_books.py) | Moves selected items from `Ingestion/<Channel>/` into `topics/**/Data_Ingestion/<Channel>/<slug>/` with clean naming. |
| [`scaffold_engine.py`](engine/scripts/scaffold_engine.py) | Automatically scaffolds new query subfolders and `topics/` leaf directories. |
| [`audit_rendering.py`](engine/scripts/audit_rendering.py) | Single-pass validator checking local Markdown files for code fences, Mermaid syntax, raw `$` signs, and valid image paths. |
| [`suggest_commit_msg.py`](engine/scripts/suggest_commit_msg.py) | Inspects `git status` and generates a clean Conventional Commit message suggestion for uncommitted changes. |
| [`prepare_doc_for_sync.py`](engine/scripts/prepare_doc_for_sync.py) | Compiles vector diagrams and formats image dividers for clean document syncing. |
| [`alex_xu_diagrams.py`](engine/scripts/alex_xu_diagrams.py) | Dedicated SVG + Playwright diagram engine cloning Alex Xu's *System Design Interview* visual style (teal User boxes, DNS globes, green servers, 3D DB/Cache/NoSQL cylinders, CDN clouds, Message Queues, dashed tiers, and step-numbered arrows at `2x` Retina DPI). |
| [`create_diagram_script.py`](engine/scripts/create_diagram_script.py) | Dedicated Python script generator that scaffolds standalone `build_<topic>_diagrams.py` scripts pre-wired to `alex_xu_diagrams.py` (with `--preset starter` / `ch1_demo` and `--run`). |

### 4.2 Book Extraction, Vector SVG & Legacy Catalog Tooling (`engine/scripts/`)

| Script | What It Does |
|---|---|
| [`extract_chapters.py`](engine/scripts/extract_chapters.py) | Parses all 40 chapters of *UML Diagramming: A Case Study Approach* into structured chapter data. |
| [`extract_highres_book_images.py`](engine/scripts/extract_highres_book_images.py) | Extracts `2000px+` lossless raster figures from `uml-diagramming.pdf` with contrast and sharpness tuning. |
| [`vectorize_book_images.py`](engine/scripts/vectorize_book_images.py) | Converts extracted book figures into Scalable Vector Graphics (`.svg`) organized by chapter using `vtracer`. |
| [`remake_canonical_diagrams.py`](engine/scripts/remake_canonical_diagrams.py) | Rebuilds blurry source diagrams across all 40 UML chapters into crisp standalone vector SVGs. |
| [`generate_decision_tree_svg.py`](engine/scripts/generate_decision_tree_svg.py) | Generates the standalone animated SVG `api-communication-decision-tree.svg` in `animated_images/`. |
| [`convert_all_svgs_to_gif.py`](engine/scripts/convert_all_svgs_to_gif.py) | Renders animated SVGs into `.gif` previews via Playwright + Pillow. |
| [`generate_chapter_markdowns.py`](engine/scripts/generate_chapter_markdowns.py) | Generates per-chapter `.md` files for all 40 UML chapters. |
| [`refactor_rich_chapters.py`](engine/scripts/refactor_rich_chapters.py) | Upgrades the 40 UML chapter manuals with richer architectural explanations. |
| [`refactor_uml_chapters.py`](engine/scripts/refactor_uml_chapters.py) | Refactors UML chapter Markdown files and restores original problem statements cleanly. |
| [`generate_deep_patterns_catalog.py`](engine/scripts/generate_deep_patterns_catalog.py) | Legacy generator for the deep architectural patterns catalog (`Archived/`). |
| [`generate_graphical_patterns_catalog.py`](engine/scripts/generate_graphical_patterns_catalog.py) | Converts legacy patterns catalog diagrams to graphical Mermaid flowcharts. |
| [`generate_polished_patterns_catalog.py`](engine/scripts/generate_polished_patterns_catalog.py) | Polishes diagram aspect ratios, dividers, and headings in the legacy patterns catalog. |
| [`render_all_catalog_diagrams.py`](engine/scripts/render_all_catalog_diagrams.py) | Renders Mermaid catalog diagrams to PNGs via Playwright. |

### 4.3 Google Docs Engine & Verification (`engine/scripts/gdocs_notes/`)

| Script / Group | What It Does |
|---|---|
| [`note_engine.py`](engine/scripts/gdocs_notes/note_engine.py) | Core Google Docs batch writer: inserts 21-step notes in ascending serial order, enforces depth/plain-English gates, builds `698pt` tables, clears inherited shading bleed, and embeds diagrams. |
| [`claude_icon_tiles.py`](engine/scripts/gdocs_notes/claude_icon_tiles.py) | Renders `2048px` Retina Icon-Tile diagrams and mathematical curve PNGs sized within `411x288pt`. |
| [`doc_builder.py`](engine/scripts/gdocs_notes/doc_builder.py) | Low-level `GdocsOpBuilder` helper for constructing `gdocs mutate batch` operations and bold/bullet ranges. |
| [`audit_universal.py`](engine/scripts/gdocs_notes/audit_universal.py) | 4-layer Google Docs auditor (`--tab`, `--all-tabs`, `--fix`) checking order, diagrams, tables, images, shading bleed, citations, grammar, and `#heading=` links. |
| [`html_depth_gate.py`](engine/scripts/gdocs_notes/html_depth_gate.py) | Automated Rule 68 & Rule 70 depth/citation/spelling gate that blocks (`exit 1`) any generated 22-step HTML note before Google Docs paste if any section is too short. |
| [`gdocs_manifest.py`](engine/scripts/gdocs_notes/gdocs_manifest.py) | Maintains `gdocs_manifest.json` (`--summary`, `--seed`, `--refresh`) and `modifiedTime` smart cache for `< 0.1s` Google Docs lookups with zero redundant API calls. |
| [`audit_all_tables_live.py`](engine/scripts/gdocs_notes/audit_all_tables_live.py) | Live-JSON diagnostic inspector for `698pt` table column/header checks. |
| [`note_quality_gate.py`](engine/scripts/gdocs_notes/note_quality_gate.py) | Automated Pre-Flight (`22`-step Rule 93, upfront `In real life:` Rule 92, Rule 88) and Post-Publish (`500pt` Landscape images Rule 49, `648pt` tables, PDF `/MediaBox` `792x612` Landscape Rule 86) quality gate (Rule 94). |
| [`publish_sdlc_22step.py`](engine/scripts/gdocs_notes/publish_sdlc_22step.py) & [`sdlc_22step_data.py`](engine/scripts/gdocs_notes/sdlc_22step_data.py) | Full 22-step publisher & content specs for all 7 SDLC tabs (`0.1`–`0.7`) in `Pages -> Landscape` with `11pt` body text, code boxes, `648pt` tables, and Alex Xu diagrams. |
| [`fix_sdlc_landscape_and_images.py`](engine/scripts/gdocs_notes/fix_sdlc_landscape_and_images.py) | Enforces `792x612pt` Landscape setup and resizes/centers diagrams to the `500pt` Landscape standard (`480–520pt` wide × `<=285pt` high). |
| [`append_api_overview_t0.py`](engine/scripts/gdocs_notes/append_api_overview_t0.py) | Appends the formatted API Overview study guide + `648pt` tables + Alex Xu diagrams to `t.0` while preserving existing content. |
| `update_master_outline_{api,testing,sdlc}.py` | Updates `System Design — Master Outline & Document Directory` (`t.avot8g27g9t9`) rows and `#heading=` links for API, Testing (`1.14.1`–`1.14.8`), and SDLC (`1.1.1`–`1.1.7`). |
| [`sync_written_to_outline_tabs.py`](engine/scripts/gdocs_notes/sync_written_to_outline_tabs.py) | Syncs `Written` statuses and clickable `#heading=` links back to `Outline.` and `2. HLD`, then refreshes [`System Design — Master Outline & Document Directory.docx`](System%20Design%20—%20Master%20Outline%20&%20Document%20Directory.docx). |
| [`generate_gdocs_portal_docx.py`](engine/scripts/gdocs_notes/generate_gdocs_portal_docx.py) | Fallback local `.docx` portal generator targeting [`System Design — Master Outline & Document Directory.docx`](System%20Design%20—%20Master%20Outline%20&%20Document%20Directory.docx). |
| [`check_index_sync.py`](engine/scripts/gdocs_notes/check_index_sync.py) | Cloud-First 1:1 mirror (Rule 90): exports [`System Design — Master Outline & Document Directory.docx`](System%20Design%20—%20Master%20Outline%20&%20Document%20Directory.docx) directly from Google Docs (`1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY`). |
| [`reorder_hld_tabs.py`](engine/scripts/gdocs_notes/reorder_hld_tabs.py) | Relocates out-of-order HLD notes into strict ascending catalog order and re-syncs links. |
| [`add_hld_root_relationship_map.py`](engine/scripts/gdocs_notes/add_hld_root_relationship_map.py) & [`replace_claude_relationship_graphs.py`](engine/scripts/gdocs_notes/replace_claude_relationship_graphs.py) | Renders and embeds 3-layer relationship flowcharts in `2. HLD` and across pillar tabs. |
| [`add_ds_attributes_from_pdf.py`](engine/scripts/gdocs_notes/add_ds_attributes_from_pdf.py) | Adds the 8 Core Distributed System Attributes table, read/write trade-offs, and topic `1.11` to `Distributed Systems`. |
| [`fix_inherited_navy_shading.py`](engine/scripts/gdocs_notes/fix_inherited_navy_shading.py) & [`fix_hld_pillar_heading_numbers.py`](engine/scripts/gdocs_notes/fix_hld_pillar_heading_numbers.py) | Surgical repair scripts for clearing inherited navy shading and aligning `2.1.`–`2.9.` pillar headings. |
| `topic_*.py`, `build_*_diagrams.py`, `write_*.py`, `apply_*.py`, `expand_*.py`, `verify_*.py` | Per-topic content builders, diagram generators, formatting polishers, and verification scripts for authored Google Docs notes. |

### 4.4 How Fast Google Docs Inspection Works (`gdocs_manifest.json`)

Instead of downloading and parsing `50–90 KB` of raw Google Docs JSON from scratch on every check:
1. **Local Structural Index (`gdocs_manifest.json`)**: Every live dump in `note_engine.py` automatically updates `gdocs_manifest.json` with a compact `~3 KB` map of all tabs, topic headings, `headingId`s, character ranges (`startIndex..endIndex`), step counts, and word counts.
2. **Instant `--summary` Lookup (`< 0.1s`)**: Running `python engine/scripts/gdocs_notes/gdocs_manifest.py --summary` prints a 1-line-per-topic map across the entire Google Doc with `0` API calls and minimal tokens.
3. **`modifiedTime` Smart Cache**: `smart_dump_tab()` checks Google Drive's `modifiedTime` first; if the document has not changed since the last cached dump, `audit_universal.py` reuses the cached JSON instead of waiting on `gdocs readonly dump-body` and API rate-limit retries.

---

## 🗄️ Database Management System

The former `Database-Management-System` repository lives here, with its full commit history.

| What | Where |
| :--- | :--- |
| SQL course (28 sections, transcripts, datasets, scripts, slides) | [`Udemy-SQL Bootcamp`](topics/0.FUNDAMENTALS/Database/Data_Ingestion/Courses/Udemy-SQL%20Bootcamp/curriculum.md) |
| Database engineering course (18 sections, transcripts, slides, labs) | [`Udemy-Database Engineering`](topics/0.FUNDAMENTALS/Database/Data_Ingestion/Courses/Udemy-Database%20Engineering/curriculum.md) |
| Templates and the relational database outline | [`Database/Data_Ingestion/Random/`](topics/0.FUNDAMENTALS/Database/Data_Ingestion/Random/) |
| Query manuals | [`Query Hub`](Archived/0.FUNDAMENTALS/Database/query/Query_Hub.md) |
| Question bank and solution format | [`DBMSSkill_output/`](Archived/0.FUNDAMENTALS/Database/DBMSSkill_output/) |
| Original project overview | [`Database_Management_System.md`](Archived/0.FUNDAMENTALS/Database/Database_Management_System.md) |
| Agent skills and search scripts | [`.agent/skills/`](.agent/skills/) |

---

## 🧭 5. Quick Navigation

- **Local Master Outline Mirror**: [`System Design — Master Outline & Document Directory.docx`](System%20Design%20—%20Master%20Outline%20&%20Document%20Directory.docx)
- **Shared Dual-Agent Sync Guide**: [`CLAUDE.md`](CLAUDE.md)
- **Project Architecture Specs**: [`architecture/architecture.md`](architecture/architecture.md)
- **Vector & Animation Guide**: [`architecture/diagram_style_guide.md`](architecture/diagram_style_guide.md)
