# Canonical Folder Structure Blueprint

This document details the complete canonical filesystem topology, file naming conventions, and directory hierarchy of the **Learning & Roadmap Project**.

---

## 1. Repository tree

```
AI-Age-Notebook/
├── README.md, AGENTS.md, CLAUDE.md, LICENSE
├── .agents/  .claude/              # Hooks and settings of the two agents
├── architecture/                   # How the project is built, with pictures
├── documentation/
│   ├── how-it-works.md, courses-and-books.md, master-index.md, index-format.md
│   ├── scripts/SCRIPTS.md          # What each script does and why
│   ├── descriptions.json           # Words the documentation watcher uses
│   └── reference/                  # Written by watch_documentation.py: every file
├── rules/                          # universal_rules.md, rules-system_design.md
├── engine/
│   ├── scripts/                    # Watchers and shared tools
│   │   ├── gdocs_notes/            # Note builders
│   │   │   ├── networking/         # Networking notes and learning lists
│   │   │   └── case_studies/       # Case study and template sources
│   │   ├── slides/                 # Slide deck builders
│   │   ├── architecture_diagrams/  # One script per architecture picture
│   │   └── cache/                  # Saved assets
│   ├── subjects/                   # One settings file per subject
│   ├── diagram_style/              # Icons and style guide
│   └── SCRIPTS_CATALOG.md, scripts_catalog.csv
├── topics/
│   ├── system-design/              # Master Outline copy, 0.FUNDAMENTALS, 1.LLD, 2.HLD
│   ├── artificial-intelligence/
│   └── science-of-coding/
├── chat/chatLog.md
├── Ingestion/Random/               # Drop folder, never committed
└── Archived/                       # Old work, kept, not used
```

## 2. Google Drive

The notes themselves are in the Drive folder `The Notebook`. Its folders and files are listed in [documentation/reference/drive.md](../documentation/reference/drive.md), and their naming is in [filenaming.md](filenaming.md).

## 3. Every file

Purpose and use case of each file: [documentation/reference/INDEX.md](../documentation/reference/INDEX.md).
