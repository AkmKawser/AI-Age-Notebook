# How This Project Works (Multi-Agent Branch Architecture)

> **Branch Role (Rule 139):** On `multi-agent`, work runs through the **5-agent specialist pipeline** in [`multi_agent/`](../multi_agent/) (Orchestrator · Research & Source · Content Writer · Visual & Deck Builder · Rules Gate & Clarity Auditor). It shares the exact same cloud Google Drive & Master Sheet outputs as `main` (Single-Agent Mode).

## 0. Multi-Agent Pipeline (`multi-agent` branch)

```mermaid
flowchart TB
    USER(["User Request + Source Folder"])
    HITL{"Rule 139 HITL Gate:<br/>Single (main) or Multi-Agent?"}
    ORCH["01 · Orchestrator & Cloud Publisher<br/>Checks sheet_memory · Routes stages · Uploads to Drive/Sheet"]
    RES["02 · Research & Source Agent<br/>(read-only + web)<br/>Stream-extracts transcripts · Verifies RFCs & GitHub links"]
    WRT["03 · Content Writer Agent<br/>9-Section Story · Blue #1D4ED8 · Rule 138 tables & Do Not Confuse"]
    BLD["04 · Visual & Deck Builder Agent<br/>4K Pro C4-Plus (9.7 in) · 8 moving frames · 30-Slide Zero-GIF decks"]
    QA["05 · Rules Gate & Clarity Auditor<br/>(read-only + checker)<br/>watch_rules_gate.py · Visual QA · Rule 138 coverage"]
    CLOUD[("Google Drive + Master Sheet<br/>(1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0)")]
    WATCH["Background Watchers<br/>watch_standards_sync v2 · watch_rules_gate<br/>watch_agent_activity · Apps Script .trash Guard"]

    USER --> HITL
    HITL -->|"Multi-Agent"| ORCH
    ORCH --> RES
    RES -->|"source_brief.json"| WRT
    WRT -->|"notes / tech / anim specs"| BLD
    BLD -->|"DOCX + temp PPTX + PNGs"| QA
    QA -->|"PASS (STD hash)"| ORCH
    QA -.->|"FAIL (fix list, max 2 retries)"| WRT
    ORCH -->|"Upload Docs/Decks, delete local PPTX"| CLOUD
    WATCH -.->|"Drift alerts & sync"| ORCH
```

### Agent Separation of Duties

| Agent | File | Write Tools | Web | Responsibility |
|---|---|---|---|---|
| **01 · Orchestrator** | `multi_agent/agents/01_orchestrator.md` | Yes | No | HITL check, stage routing, Drive/Sheet publish, `.trash` safety |
| **02 · Research & Source** | `multi_agent/agents/02_research_source.md` | No | Yes | Stream-extract lectures, verify RFCs/docs, gather Sheet links |
| **03 · Content Writer** | `multi_agent/agents/03_content_writer.md` | Yes | No | Author beginner-friendly 9-Section + Rule 138 specs |
| **04 · Visual & Deck Builder** | `multi_agent/agents/04_visual_deck_builder.md` | Yes | No | Render 4K PNGs, moving frames, comics, `.docx`, `30-Slide` `.pptx` |
| **05 · Rules Gate & Auditor** | `multi_agent/agents/05_rules_auditor.md` | No | No | Independent `watch_rules_gate.py`, Rule 138 & visual QA gate |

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
    subgraph REPO["AI-Age-Notebook repository"]
        subgraph ENGINE["engine (shared computational core)"]
            RULES["rules/universal_rules.md - Universal Rules"]
            TEMPL["Templates - modeling blueprints"]
            TOOLS["engine/scripts - audit_rendering.py and helpers"]
            LOG["chat/chatLog.md - decision log"]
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
| `chat/` | Session history (`chatLog.md`) only |
| `architecture/` | System architecture models and canonical folder structure |
| `documentation/` | How the project works, how courses and books are read, what each script does |
| `topics/system-design/0.FUNDAMENTALS/` | Core architecture fundamentals, SDLC, tech stack selection |
| `topics/system-design/1.LLD/` | Low-level design: Design Patterns, UML Diagramming |
| `topics/system-design/2.HLD/` | High-level design: System architecture, scaling |
| `topics/artificial-intelligence/` | Artificial Intelligence study material |
| `topics/science-of-coding/` | Science of Coding study material |
| `README.md` | Single root project overview |


![Folder structure](architecture%20image/folder_structure.png)
