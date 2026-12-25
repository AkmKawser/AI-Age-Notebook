# How This Project Works (Graphical Overview)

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
