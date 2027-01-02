# How This Project Works (4-Plane Single-Branch Dual-Mode Architecture)

> **Dual Mode on `main` (Rule 139):** Work runs in either **Single-Agent Mode (default)** or the **6-agent specialist pipeline** in [`multi_agent/`](../multi_agent/). Both modes share the exact same rules, watchers, cloud Google Drive folders, and Master Index Sheets.

## 0A. 4-Plane System Overview (Updated 2026-12-31)

```mermaid
flowchart TB
    P1["Plane 1 · Source & Cloud Storage<br/>Google Drive (3.AGENTIC AI/.BOOKS, 105 PDFs)<br/>_PDF_Extract_Cache/ · Master Sheets (Source Links + _NoteSourcesDB)"]
    P2["Plane 2 · Knowledge Factory<br/>Single-Agent or 6-Agent multi_agent/<br/>Cognitive 8-Block Docs (Rule 169) + Standalone Interactive HTML Decks (presentations/)"]
    P3["Plane 3 · Autonomous Watchers (9 Live Daemons)<br/>watch_pdf_library · autopush · universal_rules · standards<br/>activity · docs · architecture · rules_gate · diagrams<br/>+ sync_book_note_coverage.py"]
    P4["Plane 4 · Mission Control & Self-Healing GUI (watcher_gui/)<br/>Fixed 58/42 Layout · 2-Stage Scan/Job Badges · Card 1B (Planned Books)<br/>Rule 168 Auto-Heal (⚙ Auto-Fix) · 🤖 Needs AI Dispatch"]

    P1 --> P2 --> P1
    P1 <-->|"5-min poll & .xlsx live export"| P3
    P3 <-->|"Real-time telemetry & recovery"| P4
    P4 -->|"🤖 To Agent (ConversationService)"| P2
```

| Plane | Core Components | Key Capability |
|---|---|---|
| **Plane 1 · Source & Cloud Storage** | Google Drive (`kawserrabbi3@gmail.com → 3.AGENTIC AI/.BOOKS`), `_PDF_Extract_Cache/`, Master Sheets | Canonical raw PDFs, 5 TB text cache (**Rule 165**), `Source Links`, `_NoteSourcesDB`, Teal Source Switcher (**Rule 167**) |
| **Plane 2 · Knowledge Factory** | `multi_agent/` (6 agents) + `engine/scripts/universal_note_builder.py` + `presentations/` | Cognitive 8-Block Universal Note Architecture (**Rule 169**) + Standalone Interactive HTML Decks (**Rules 159 & 166 `F1–F8`**) |
| **Plane 3 · Autonomous Watchers (9)** | `watch_pdf_library.py` + 8 Python daemons + `sync_book_note_coverage.py` + `watch_standards_sync.py --xlsx` | 24/7 deterministic sync, Drive `createdTime` PDF tracking, Book → Written Notes coverage checks, live `.xlsx` Standards scan |
| **Plane 4 · Mission Control GUI** | [`watcher_gui/watcher_control_gui.py`](../watcher_gui/watcher_control_gui.py) + `watcher_app.ico` | Fixed `58% / 42%` split, 2-stage **`🔍 Scan` + `✅ Job`**, **Card 1B (`Planned` Books)**, **`Fix By`** badges, **Rule 168 Auto-Heal**, Right-Click Copy, and **`🤖 To Agent`** live dispatch |

## 0. Multi-Agent Pipeline (`multi_agent/` on `main`)

![Multi-Agent Notebook — 6-Agent Multi-Agent Architecture](architecture%20image/multi_agent_architecture.png)

### Agent Separation of Duties (Model & Task Roster)

| Agent | File | Assigned Model | Write Tools | Web | Responsibility |
|---|---|---|---|---|---|
| **01 · Orchestrator** | `multi_agent/agents/01_orchestrator.md` | `inherit` | Yes | No | HITL check (Rule 139), reads `sheet_memory.md`, stage routing (`02 → 06`), retry loops (`max 2`), final report |
| **02 · Research & Source** | `multi_agent/agents/02_research_source.md` | `inherit` | No | Yes | Stream-extract lectures/PDFs, build **near-100% `concept_checklist`** (Rule 142), extract **`source_images`** (Rule 143), verify RFCs/docs, supply `source_tag` (Rule 141) & Prerequisite Plan |
| **03 · Content Writer** | `multi_agent/agents/03_content_writer.md` | **`Gemini Neon (High)`** | Yes | No | Author **Inverted Pyramid + `TEEL`** 9-Section notes covering **95–100%** of `concept_checklist`, 1-term-per-row Rule 138 glossaries, Rule 141 tags, newline Rule 64 markers & runnable Section 5 code/CLI |
| **04 · Visual & Deck Builder** | `multi_agent/agents/04_visual_deck_builder.md` | **`Gemini Neon (High)`** | Yes | No | **Adapt & redraw `source_images` (Rule 143)** into 4K (`5×`) Pro C4-Plus PNGs, 8 moving frames, comics, **Diagram-First** `.docx` (`#FEF08A` Rule 141 highlights & real `*italic*`), `30-Slide` Zero-GIF `.pptx` |
| **05 · Rules Gate & Auditor** | `multi_agent/agents/05_rules_auditor.md` | **`Gemini Neon (High)`** | No | No | Independent `watch_rules_gate.py`, strict **Cold-Read Fresher Audit**, **Concept-Level Coverage Audit (`FAIL < 90%`, Rule 142)**, **Source Visual Adaptation Check (Rule 143)**, Rule 138/140/141/64 & visual QA |
| **06 · Cloud Publisher & Sheet Manager** | `multi_agent/agents/06_cloud_publisher.md` | `inherit` | Yes | No | Bare PowerShell Drive/Sheets, in-place updates, `403` backoff, `PASTE_FORMAT`, `/present` Slides links (Col `D`), `Note Sources` tab (`A:J` + `L4:R19`), Drive-API `audit_master_sheet.py`, `0` local `.pptx`, `.trash` safety |

### Cloud Master Sheet & Source Attribution Schema (Updated 2026-12-28)

- **Outline Tabs (`1. Fundamentals`, `2. HLD`, `4. Projects` — Columns `A:N`):**
  - `A` Sub-Topic · `B` Sub-Sub-Topic · `C` Backend Pillar(s) · **`D` Slides Link (`/present`)** · **`E` Related Source** · **`F` Source Coverage %** *(live `TEXTJOIN`/`FILTER` from `Note Sources`)* · **`G` Note Type** *(dropdown; no `Overview`)* · **`H` Status** *(dropdown)* · `I` Added On · **`J` System Design?** *(dropdown)* · **`K` Standards Sync** *(dropdown)* · `L–N` External Resources.
- **`Note Sources` Tab (`A:J` Registry + `L4:R19` Per-Course Summary Panel):**
  - `A` Tab · `B` Note Title · `C` Ref # · `D` Source Name · **`E` Source Type** *(4-option dropdown: `Course (User Provided)` / `PDF (User Provided)` / `URL (User Provided)` / `Agent Research (External)`)* · **`F` Source URL** *(native clickable `link.uri` — Drive `.md`/PDF links for user sources)* · `G` Section / Chapter · **`H` Coverage %** *(Note Share %)* · `I` What Was Used · **`J` Course % (Concept)** *(Rule 142 real technical-concept coverage, target `95–100%`)*.
  - **`L4:R19` Summary Panel:** Per-source notes count, units used, `Avg .txt Used %`, and live KPI strip (`L2`).
- **Permanent Sheet Health Gate:** Every Sheet mutation runs `gdrive readonly export <ID> <tmp.xlsx> --format xlsx; python engine/scripts/audit_master_sheet.py --xlsx <tmp.xlsx>` (Drive-API read bypasses the `300/min` Sheets quota) and must return `0 issues found`.

### 3-Layer Universal Source-to-Note Engine (Generic Across Any Source & Subject)

1. **Layer 1 — Universal Ingestion (`engine/scripts/ingest_universal_source.py` + `extract_md_visuals.py`):** Plug-in adapters for course `.md` (with base64 images), PDF books/papers, web URLs/RFCs, and plain text — all outputting one canonical `UniversalSourceBundle` (`concept_inventory`, `visual_inventory` with perceptual-hash deduplication & contact sheet, `code_demo_inventory`, `table_data_inventory`).
2. **Layer 2 — Composable Block-Based 9-Section Builder (`engine/scripts/universal_note_builder.py`):** Preserves the 9-Section Gold Standard skeleton while replacing fixed single slots with **unlimited composable blocks** (`diagram`, `prose`, `table`, `code`, `callout`, `math`, `steps`) in every section so no source diagram, table, formula, or live demo is ever dropped.
3. **Layer 3 — 4-Dimension Completeness Auditor (`engine/scripts/audit_source_completeness.py`):** Audits every built `.docx` against its `source_bundle.json` across Concept Coverage %, Visual Coverage, Code/Table Coverage, Rule 141 `[Source: ...]` tags, and zero leaked markdown before Drive upload.

> **Source Attribution**: Derived from `rules/universal_rules.md` (Universal Rules and canonical folder structure), `engine/` computational core, and the repository layout of `0.FUNDAMENTALS/`, `1.LLD/`, and `2.HLD/`.

## Current architecture pictures

`engine/scripts/watch_architecture.py` redraws a picture when its script in `engine/scripts/architecture_diagrams/` or the script catalog changes. It reports, but does not write, what README.md is missing.

![Instructions, data ingestion and publishing](architecture%20image/architecture_overview.png)

![How a course or a PDF book becomes a note](architecture%20image/courses_and_books.png)

![Script categories](architecture%20image/script_categories.png)

![Rule categories](architecture%20image/rule_categories.png)

## Master Index

Each subject has one Master Index with three tabs: the master outline, the source links, and the case studies (System Design) or problems (Coding). Their objectives and how a new one is created: [documentation/master-index.md](../documentation/master-index.md).

```mermaid
flowchart LR
    MI["Master Index - Subject"] --> O["Master Outline & Document Directory"]
    MI --> S["Source Links"]
    MI --> C["Case Studies / Problems"]
```

## 1. Big Picture: Engine and Topics

`engine/` is the shared computational core. Every LLD and HLD topic follows its operational rules, templates, scripts, and logs.

```mermaid
flowchart TD
    USER["You (the user)"] -->|"adds a topic"| TOPIC
    subgraph REPO["Multi-Agent-Notebook repository"]
        subgraph ENGINE["engine (shared computational core)"]
            RULES["rules/universal_rules.md - Universal Rules"]
            TEMPL["Templates - modeling blueprints"]
            TOOLS["engine/scripts - audit_rendering.py and helpers"]
            LOG["chat/chatLog.md - local only (Git-ignored · auto-synced to Drive, Rule 174)"]
        end
        subgraph FUND["0.FUNDAMENTALS"]
            FD["Architecture Styles & SDLC"]
        end
        subgraph LLD["1.LLD (Low-Level Design)"]
            DP["DESIGN_PATTERNS"]
            UML["UML-DIAGRAMMING"]
        end
        subgraph HLD["2.HLD (High-Level Design)"]
            HN["HLD topics (added over time)"]
        end
        TOPIC["New topic folder"]
    end
    RULES --> TOPIC
    TEMPL --> TOPIC
    TOOLS --> TOPIC
    TOPIC --> FUND
    TOPIC --> LLD
    TOPIC --> HLD
    TOPIC -->|"decisions recorded"| LOG
```

## 2. Lifecycle of One Task (Rules in Action)

```mermaid
flowchart LR
    A["1. Prompt or new topic"] --> B{"2. Trade-offs exist?"}
    B -->|"yes"| C["HITL: present options, get your confirmation (Rule 4)"]
    B -->|"no"| D
    C --> D["3. Use templates to build the design"]
    D --> E["4. Domain synthesis (3-tier Java/UML/JVM mapping for 1.LLD only - Rule 9)"]
    E --> F["5. Attribute sources (Rule 7)"]
    F --> G["6. Run audit_rendering.py (Rule 2)"]
    G --> H["7. Log session in chatLog.md (Rule 1)"]
    H --> I["8. Update folder tree (Rule 8)"]
    I --> J["9. Commit and push to origin/main (Rule 3)"]
```

## 3. Inside a Topic Folder

Every topic workspace contains its own dedicated template, data ingestion resources, and structured outputs:

```mermaid
flowchart TD
    T["Topic (e.g. DESIGN_PATTERNS or HLD_Overview)"] --> TMP["template/ - topic-specific output template"]
    T --> DI["Data_Ingestion/ - books, source PDFs, and references"]
    T --> OUT["output/ - query manuals and versioned notes"]
    OUT --> QM["query_<topic>/ - targeted query deep dives"]
    OUT --> VN["Note_version-#_<topic>/ - comprehensive versioned notes"]
```

## 4. Current Repository Map

| Path | Role |
|---|---|
| `engine/` | Shared computational core: scripts, tools, and query hubs |
| `rules/` | Operational rules (`universal_rules.md`, `rules-<subject>.md`) |
| `chat/` | Session history (`chatLog.md`) — **Git-ignored, auto-uploaded to Google Drive `Chatlog (never delete)` (`1THPThpFC3lfHU2H-59Yo-fZPUQp7UR_T`), mandatory new-PC download gate (Rule 174)** |
| `architecture/` | System architecture models and canonical folder structure |
| `documentation/` | How the project works, how courses and books are read, what each script does |
| `topics/system-design/0.FUNDAMENTALS/` | Core architecture fundamentals, SDLC, tech stack selection |
| `topics/system-design/1.LLD/` | Low-level design: Design Patterns, UML Diagramming |
| `topics/system-design/2.HLD/` | High-level design: System architecture, scaling |
| `topics/artificial-intelligence/` | Artificial Intelligence study material |
| `topics/science-of-coding/` | Science of Coding study material |
| `README.md` | Single root project overview |


![Folder structure](architecture%20image/folder_structure.png)
