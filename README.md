# System Design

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
4. **Automated Quality & Rendering Auditors**:
   - [`audit_universal.py`](engine/scripts/gdocs_notes/audit_universal.py) runs a 4-layer audit across Google Docs tabs (`--all-tabs --fix`), checking serial order, Pillar Overviews, relationship maps, table widths, image sizes, shading bleed, citations, grammar, and live `#heading=` links.
   - [`audit_rendering.py`](engine/scripts/audit_rendering.py) validates local Markdown files, Mermaid diagram syntax, code fences, and relative image paths.
5. **Cross-Tab Sync & Local Clickable Portal (`System_Design_Index.docx`)**:
   - [`sync_written_to_outline_tabs.py`](engine/scripts/gdocs_notes/sync_written_to_outline_tabs.py) syncs `Written` status badges and live `#heading=` links back to the `Outline.` and `2. HLD` tabs.
   - [`generate_gdocs_portal_docx.py`](engine/scripts/gdocs_notes/generate_gdocs_portal_docx.py) builds [`System_Design_Index.docx`](System_Design_Index.docx) at the repository root with clickable Word hyperlinks to every Google Docs tab and written note.
6. **Legacy Markdown Archive (`Miscellaneous/`)**:
   - Historical `.md` study notes and the retired `index.md` are archived inside [`Miscellaneous/`](Miscellaneous/) for reference while all new notes live in Google Docs.

```mermaid
flowchart TD
    Books["Ingestion/{Books,Courses,Random}/ Inbox"] --> Watcher["watch_books_inbox.py + route_books.py"]
    Watcher --> Topics["topics/ (Data_Ingestion/Books, Courses, Random & template/)"]
    Topics --> Engine["engine/scripts/gdocs_notes/ (note_engine + claude_icon_tiles)"]
    Engine --> GDocs["Google Drive / Google Docs (Live Study Notes)"]
    Engine --> Audit["audit_universal.py (4-Layer Verification & --fix)"]
    Audit --> Sync["sync_written_to_outline_tabs.py"]
    Sync --> Portal["System_Design_Index.docx (Local Clickable URL Portal)"]
    Legacy["Miscellaneous/ (Archived Legacy .md Notes)"]
```

---

## 📂 2. Canonical Repository Tree & Leaf Topology

### 2.1 Root Repository Structure

```
System-Design/
├── README.md                                 # Single root project architecture & A-to-Z overview
├── System_Design_Index.docx                  # Local clickable Word index of all Google Docs tabs & written notes
├── .gitignore                                # Repository ignore rules
│
├── Ingestion/                                # 3-Channel Drop-Off Inbox (routed via HITL into topics/**/Data_Ingestion/)
│   ├── Books/                                # Random books & PDFs
│   ├── Courses/                              # Course URLs, syllabi & transcripts
│   └── Random/                               # Isolated papers, cheat-sheets & audio files
│
├── Miscellaneous/                            # Archived legacy .md study notes & retired index.md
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
│
├── outline/                                  # Curriculum Outline
│   └── outline.md                            # Master topic outline
│
├── Upcoming Updates/                         # Forward-Looking Blueprints
│   └── Upcoming Updates.md                   # Roadmap & planned improvements
│
└── topics/                                   # Domain Knowledge Sources (Data_Ingestion/ & template/)
    ├── 0.FUNDAMENTALS/                       # API Architecture, Networking, Security/IAM, Modeling, UML, Frameworks
    ├── 1.LLD/                                # DESIGN_PATTERNS
    └── 2.HLD/                                # Generic Books, Distributed Foundations, Traffic Ingress, Storage, Messaging, Resilience, Case Studies
```

### 2.2 Topic Leaf Node Topology (`topics/`)

Every terminal topic leaf under `topics/` follows a standardized layout separating raw sources from custom templates:

```
topics/<Track>/<Topic>/
├── Data_Ingestion/
│   ├── Books/
│   │   ├── <short_slug>/            # Isolated book folder (PDF + extracted assets)
│   │   ├── raw_books/               # Original reference volumes
│   │   ├── indices/                 # Fast structural lookup (toc_book*.json, table_of_contents.md)
│   │   └── scripts/                 # Book-specific extraction helpers (e.g., query_book.py)
│   ├── Courses/                     # Structured course syllabi (curriculum.md) & transcripts/
│   └── Random/                      # Isolated papers, cheat-sheets & audio transcripts
└── template/
    └── template.md                  # Topic-specific custom template (when provided)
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

## ⚙️ 4. Google Docs Engine & Automation Scripts (`engine/scripts/`)

| Component | Path | Purpose |
|---|---|---|
| **Ingestion Inbox Watcher** | [`engine/scripts/watch_books_inbox.py`](engine/scripts/watch_books_inbox.py) | Detects new items in `Ingestion/{Books,Courses,Random}/` (`--check --json` or `--watch --gui`) and triggers topic selection. |
| **Ingestion Router** | [`engine/scripts/route_books.py`](engine/scripts/route_books.py) | Routes selected items from `Ingestion/<Channel>/` into `topics/**/Data_Ingestion/<Channel>/<slug>/`. |
| **Note Engine** | [`engine/scripts/gdocs_notes/note_engine.py`](engine/scripts/gdocs_notes/note_engine.py) | Inserts 21-step study notes in strict ascending order with callouts, code blocks, `698pt` tables, and shading-bleed cleanup. |
| **Diagram Renderer** | [`engine/scripts/gdocs_notes/claude_icon_tiles.py`](engine/scripts/gdocs_notes/claude_icon_tiles.py) | Renders `2048px` Retina Icon-Tile diagrams, math curves, and 3-layer relationship graphs (`<= 411x288pt`). |
| **Google Docs Auditor** | [`engine/scripts/gdocs_notes/audit_universal.py`](engine/scripts/gdocs_notes/audit_universal.py) | 4-layer verification & `--fix` auto-repair across Google Docs tabs. |
| **Cross-Tab Sync** | [`engine/scripts/gdocs_notes/sync_written_to_outline_tabs.py`](engine/scripts/gdocs_notes/sync_written_to_outline_tabs.py) | Updates `Written` statuses and `#heading=` links in `Outline.` and `2. HLD`. |
| **Local `.docx` Portal** | [`engine/scripts/gdocs_notes/generate_gdocs_portal_docx.py`](engine/scripts/gdocs_notes/generate_gdocs_portal_docx.py) | Generates [`System_Design_Index.docx`](System_Design_Index.docx) with clickable links to every tab and written note. |
| **Markdown Auditor** | [`engine/scripts/audit_rendering.py`](engine/scripts/audit_rendering.py) | Validates local Markdown, Mermaid syntax, code fences, and image paths. |

---

## 🧭 5. Quick Navigation

- **Local Google Docs Portal**: [`System_Design_Index.docx`](System_Design_Index.docx)
- **Master Topic Outline**: [`outline/outline.md`](outline/outline.md)
- **Project Architecture Specs**: [`architecture/architecture.md`](architecture/architecture.md)
- **Vector & Animation Guide**: [`architecture/diagram_style_guide.md`](architecture/diagram_style_guide.md)
