# Canonical Folder Structure Blueprint

This document details the complete canonical filesystem topology, file naming conventions, and directory hierarchy of the **Learning & Roadmap Project**.

---

## 1. High-Level Repository Tree

```
AI-Age-Notebook/
├── README.md                                 # Single root project overview & entry point
├── AGENTS.md                                 # Instructions for every AI agent (CLAUDE.md imports it)
├── LICENSE
│
├── architecture/                             # How the project is built
│   ├── architecture.md
│   ├── folderstructure.md                    # This document
│   ├── diagram_style_guide.md
│   ├── filenaming.md                         # How files and folders are named
│   └── architecture image/                   # Pictures, redrawn by watch_architecture.py
│
├── documentation/                            # how-it-works.md, courses-and-books.md, scripts/SCRIPTS.md
│
├── engine/                                   # Code that does the work
│   ├── scripts/
│   ├── subjects/                             # One settings file per subject
│   ├── diagram_style/                        # Icons, shapes, style guide
│   ├── SCRIPTS_CATALOG.md
│   └── scripts_catalog.csv
│
├── rules/                                    # Rules for every agent
│   ├── universal_rules.md
│   └── rules-system_design.md                # System Design only
│
├── chat/chatLog.md                           # Chat log only
├── Ingestion/Random/                         # Drop-off folder, never committed
├── Archived/                                 # Old things, kept, not used
│
└── topics/                                   # Domain Knowledge & Learning Roadmaps Root
    ├── artificial-intelligence/              # Subject: Artificial Intelligence
    ├── science-of-coding/                    # Subject: Science of Coding
    └── system-design/<topic_name>/           # Subject: System Design (e.g. 0.FUNDAMENTALS/)
        └── [Intermediate Subfolders...]/     # Arbitrary nesting (e.g., LLD/, Design_Patterns/)
            └── <last_subfolder>/             # Terminal Leaf Node (Identified via index.md)
                ├── template/                 # Custom Template Blueprint Directory
                │   └── template.md           # User custom template specification
                │
                ├── Data_Ingestion/           # Multi-Source Knowledge Ingestion Gateway
                │   ├── Books/                # Dedicated Encapsulated Book Folders (Rule 16)
                │   │   └── <short_slug>/     # Dedicated subfolder (Max 25 chars, kebab-case, no spaces)
                │   │       ├── <short_slug>.pdf # Source PDF book (Max 30 chars, no spaces)
                │   │       ├── images/       # Extracted figures and book diagrams
                │   │       ├── chapters/     # Extracted chapter markdowns
                │   │       └── indices/      # TOC JSON & markdown structural indices
                │   │
                │   ├── Courses/              # Web & Course Scraped Content (Playwright)
                │   │   └── <course_name>/    # Syllabi, transcripts & lecture outlines
                │   │
                │   └── Random/               # Isolated Resources Gateway
                │       ├── docs/             # Ad-hoc PDFs, text notes & articles (RAG indexed)
                │       └── transcripts/      # Audio-to-text transcripts (Whisper/Gemini STT)
                │
                └── output/                   # Topic Deliverables & Knowledge Outputs
                    ├── query_<topic_name>/   # Answers, Q&A manuals, surgical problem breakdowns
                    └── Note_version-#_<topic_name>/ # Versioned study roadmaps & synthesized notes
```

---

## 2. Directory & File Breakdown

| Path | Type | Owner | Role & Operational Purpose |
| :--- | :--- | :--- | :--- |
| `README.md` | File | Agent / User | Single root documentation file providing high-level repository summary. |
| `AGENTS.md` | File | Agent / User | Instructions shared by every AI agent. |
| `architecture/architecture.md` | File | Agent | Architecture pictures, data flow and lifecycle. |
| `architecture/folderstructure.md` | File | Agent | Folder tree and naming conventions (this file). |
| `documentation/scripts/SCRIPTS.md` | File | Agent | What each script does and why. |
| `rules/universal_rules.md` | File | Agent / User | Rules for every subject. |
| `chat/chatLog.md` | File | Agent | Chronological log of the conversations. |
| `topics/` | Directory | User / Agent | Study material, one folder per subject. |
| `topics/<topic>/outline_<topic>.md` | File | User | Topic manifest specifying which subfolder is the terminal leaf node. |
| `<last_subfolder>/template/template.md` | File | User / Agent | Houses user custom templates. If defined, the agent structures all outputs according to it. |
| `<last_subfolder>/Data_Ingestion/Books/` | Directory | Engine | Contains `raw_books/`, `indices/`, and `query_book.py` for deterministic retrieval. |
| `<last_subfolder>/Data_Ingestion/Courses/`| Directory | Engine | Scraped course syllabi and video lecture transcripts via Playwright automation. |
| `<last_subfolder>/Data_Ingestion/Random/` | Directory | Engine | Ad-hoc PDFs/docs and Speech-to-Text transcripts (`.md` / `.json`) from audio files. |
| `<last_subfolder>/output/query_<topic>/` | Directory | Agent | On-demand query manuals, question breakdowns, and technical solutions. |
| `<last_subfolder>/output/Note_version-#_<topic>/` | Directory | Agent | Structured versioned knowledge notes, roadmaps, and syntheses. |
