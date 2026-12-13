# System Design & Software Architecture

A structured, source-grounded engineering repository for **Low-Level Design (LLD)** and **High-Level Design (HLD)**, built upon the **Learning-Roadmap Project Architecture** and published at [akmkawser.gitbook.io](https://akmkawser.gitbook.io/).

---

## 🎨 Interactive Architecture & Flow Showcase

All visual architecture diagrams in this repository adhere to the **Canonical Claude Animated SVG Style Guide** ([`architecture/diagram_style_guide.md`](architecture/diagram_style_guide.md)), providing responsive, theme-adaptive vector animations with synchronized state transitions.

![Animated Checkout Sequence Diagram](animated_images/checkout-sequence-diagram.svg)

---

## 🏛️ Project Architecture: Subsystems Overview

The repository is organized into distinct operational and domain subsystems:

1. **`architecture/`**: Comprehensive system design blueprints, sequence interaction models, canonical filesystem topology specifications ([`architecture/folderstructure.md`](architecture/folderstructure.md)), and the vector animation style guide ([`architecture/diagram_style_guide.md`](architecture/diagram_style_guide.md)).
2. **`animated_images/`**: Standalone animated vector SVGs complying with Rule 17 (e.g., [`animated_images/ui-api-backend-flow.svg`](animated_images/ui-api-backend-flow.svg) and [`animated_images/checkout-sequence-diagram.svg`](animated_images/checkout-sequence-diagram.svg)).
3. **`engine/`**: Autonomous execution engine, leaf discovery algorithms, multi-source data ingestion pipelines (Books, Courses, Random), Markdown rendering audit ([`engine/scripts/audit_rendering.py`](engine/scripts/audit_rendering.py)), and the Google Docs HLD pipeline (`engine/scripts/gdocs_notes/`: `note_engine.py`, `claude_icon_tiles.py`, `audit_universal.py`, `sync_written_to_outline_tabs.py`).
4. **`chat/`**: Permanent governance invariants ([`chat/universal_rules.md`](chat/universal_rules.md) — Rules 1–75) and full-fidelity chronological session transcript ([`chat/chatLog.md`](chat/chatLog.md)).
5. **`topics/`**: Domain knowledge root hosting all learning topics (Fundamentals, LLD, HLD), structured into modular leaf nodes with standardized `Data_Ingestion/`, `template/`, and `output/` directories.
6. **`index.md`**: Master navigation catalog indexing all topics, query deliverables, and versioned notes across the project ([`index.md`](index.md)).
7. **`topics/outline/outline.md`**: Consolidated universal topic curriculum outline covering all system design tracks ([`topics/outline/outline.md`](topics/outline/outline.md)).

### 🔄 End-to-End Google Docs HLD Pipeline Architecture

Every HLD study note and pillar tab flows through a single closed-loop pipeline governed by [`chat/universal_rules.md`](chat/universal_rules.md):

1. **Governance (`chat/universal_rules.md`)**: Defines formatting, beginner-first plain English (Rule 63, Rule 70), grammar/punctuation (Rule 73), diagram aesthetics (Rule 49, Section 3.4), and strict serial ordering (Rule 72). Whenever a new rule is added, it is researched and synced into `audit_universal.py`'s `RULE_CHECKS` registry (Rule 75).
2. **Visual Rendering (`claude_icon_tiles.py`)**: Renders 2048px Retina Icon-Tile diagrams and mathematical curve graphs scaled to `<= 411x288pt` (Rule 49).
3. **Serial Write & Style Engine (`note_engine.py`)**: Inserts notes in strict ascending serial order (`find_serial_insert_index`), enforces depth/jargon gates (Rules 68 & 70), resets any inherited `HEADING_1` + `NAVY_RGB` shading bleed (Rule 74), applies `698pt` full-width tables (Rule 56), and embeds diagrams.
4. **Unified Universal Audit (`audit_universal.py`)**: Runs automatically after every full note or single-section edit (`audit_after_edit`) and across all tabs (`--all-tabs --fix`) to verify structure, serial order, visual formatting, zero navy bleed, depth, citations, grammar, and live `#heading=` links.
5. **Cross-Tab Sync & Logging (`sync_written_to_outline_tabs.py` + `chat/chatLog.md`)**: Syncs `Written` status and live `#heading=` hyperlinks back to `Outline.` and `2. HLD` (Rule 67), then records every session in `chat/chatLog.md` (Rule 1).

```mermaid
flowchart TD
    User(["User Queries & Instructions"]) <--> Agent(["AI Agent Core"])
    
    subgraph Control_Plane ["Control Plane & Operations"]
        Rules["chat/universal_rules.md (Rules 1-75)"]
        ChatLog["chat/chatLog.md (Full-Fidelity Activity Log)"]
        Nav["index.md & topics/outline/outline.md (Master Catalogs)"]
        StyleGuide["architecture/diagram_style_guide.md (Vector Animation Standards)"]
    end
    
    subgraph Execution_Engine ["Project Engine (engine/)"]
        GDocsEngine["gdocs_notes/note_engine.py + claude_icon_tiles.py"]
        UnivAudit["gdocs_notes/audit_universal.py (4-Layer Rule Gate + --fix)"]
        SyncTabs["gdocs_notes/sync_written_to_outline_tabs.py"]
        Auditor["audit_rendering.py (Markdown Rendering Auditor)"]
    end
    
    subgraph Visual_Assets ["Animated Vectors (animated_images/)"]
        SVGFlow["ui-api-backend-flow.svg"]
        SVGSeq["checkout-sequence-diagram.svg"]
    end

    subgraph Knowledge_Domain ["Topics Hierarchy (topics/ & Google Docs)"]
        Fundamentals["0.FUNDAMENTALS/ (Requirements, Modeling, Frameworks, API, Networking)"]
        LLD["1.LLD/ (DESIGN_PATTERNS & Object-Oriented Modeling)"]
        HLD["2.HLD/ & Google Docs Pillar Tabs"]
    end

    Agent --> Control_Plane
    Agent --> Execution_Engine
    Rules -. "Rule 75: sync auditable rules" .-> UnivAudit
    GDocsEngine --> UnivAudit
    UnivAudit --> SyncTabs
    Execution_Engine --> Visual_Assets
    Execution_Engine --> Knowledge_Domain
```

---

## 📂 Canonical Repository Tree

```
System-Design/
├── README.md                                 # Single root project overview & Master Output Catalog
├── index.md                                  # Master Navigation Catalog: Topics, Queries & Notes
├── .gitbook.yaml                             # GitBook Space & Root Configuration
├── gitbook-docs.yaml                         # GitBook Site-Wide Git Sync Architecture
│
├── animated_images/                          # Standalone Animated Vector SVGs (Rule 17)
│   ├── ui-api-backend-flow.svg               # Canonical reference horizontal pipeline animation
│   └── checkout-sequence-diagram.svg         # 6-participant 12-step sequence diagram animation
│
├── architecture/                             # Architectural Specifications Subsystem
│   ├── architecture.md                       # Comprehensive Project Architecture & Subsystems
│   ├── folderstructure.md                    # Canonical Filesystem Topology Blueprint
│   └── diagram_style_guide.md                # Standalone Animated SVG & Diagram Standards
│
├── engine/                                   # Computational & Agentic Engine Subsystem
│   ├── engine.md                             # Scaffolding logic, Two-Tier ingestion & verification
│   └── scripts/                              # audit_rendering.py, extract_chapters.py, etc.
│
├── chat/                                     # Governance, Logging & Rules Subsystem
│   ├── universal_rules.md                    # 23 Permanent Operational Invariants
│   └── chatLog.md                            # Full-fidelity chronological activity transcript
│
├── Upcoming Updates/                         # Strategic Roadmaps & Forward-Looking Blueprints
│   └── Upcoming Updates.md                   # Shared Agent Memory roadmap & implementation plan
│
└── topics/                                   # Domain Knowledge & Learning Roadmaps Root
    ├── outline/                              # Dedicated Master Curriculum Directory
    │   └── outline.md                        # Master Detailed Topic Outline
    ├── 0.FUNDAMENTALS/                       # Core Software Engineering Foundations
    │   ├── System Requirements/              # Requirements Engineering & Metamodeling
    │   │   └── UML-DIAGRAMMING/              # Terminal Leaf: template/, Data_Ingestion/Books/umlBook/, output/
    │   ├── Software Development Lifecycle/   # SDLC Models, Agile, DevOps & CI/CD
    │   ├── Software Architecture and Modeling/
    │   │   ├── 1.ARCHITECTURE/               # Terminal Leaf: Architecture Styles & Patterns
    │   │   │   ├── 1. Architecture Styles/   # Catalogs, comparative analysis, MVC/MVT classification
    │   │   │   └── 2. Architecture Patterns/ # Patterns, antipatterns, pitfalls, styles vs patterns
    │   │   └── 2.ARCHITECTURE_MODELING/      # Viewpoints, Perspectives & C4 Model
    │   ├── Science of Language Frameworks [Backend]/ # Multi-Language Backend Framework Comparison
    │   │   └── output/
    │   │       └── Note_version-1_Science_of_Language_Frameworks/ # Science_of_Language_Frameworks.md
    │   ├── Design System [Front End]/        # Design Systems, Atomic Design & Component Libraries
    │   ├── Select Technology Stack/          # Tech Stack Evaluation Matrices & Selection Trade-offs
    │   ├── API Architecture and Design/      # Terminal Leaf: REST, gRPC, GraphQL, Gateways
    │   │   ├── template/                     # template.md (custom blueprints)
    │   │   ├── Data_Ingestion/               # Courses: Udemy Fundamentals of Backend Engineering
    │   │   └── output/
    │   │       └── Note_version-1_API_Architecture_and_Design/ # API_Architecture_and_Design.md
    │   ├── Networking/                       # Terminal Leaf: OSI, TCP/IP, Sockets, TLS, epoll
    │   │   ├── template/                     # template.md (custom blueprints)
    │   │   ├── Data_Ingestion/               # Courses: Udemy Fundamentals of Network Engineering
    │   │   └── output/
    │   │       └── Note_version-1_Networking/ # Networking.md
    │   └── Security and IAM/                 # Terminal Leaf: AuthN, AuthZ, JWT, OAuth2/OIDC, Crypto, Zero-Trust
    │       ├── template/                     # template.md (custom blueprints)
    │       ├── Data_Ingestion/               # Books, Courses & Random sources
    │       └── output/
    │           └── Note_version-1_Security_and_IAM/ # Security_and_IAM.md
    │
    ├── 1.LLD/                                # Low-Level Design Root
    │   └── DESIGN_PATTERNS/                  # Terminal Leaf: Gang of Four & Modern Design Patterns
    │       ├── template/                     # template.md (custom blueprints)
    │       ├── Data_Ingestion/               # Head First Design Patterns, GoF, source codes
    │       └── output/
    │           └── query_DESIGN_PATTERNS/    # design_patterns.md & Head First breakdown
    │
    └── 2.HLD/                                # High-Level Design Root
        ├── 0.GENERIC BOOKS/                  # Shared HLD Books: data-intensive-apps/, microservices-patterns/
        ├── HLD_Overview/                     # Terminal Leaf: Large-Scale Distributed Architecture
        │   ├── template/                     # template.md (custom blueprints)
        │   ├── Data_Ingestion/               # Staging & reference documents
        │   └── output/
        │       └── Note_version-1_HLD_Overview/ # HLD_Overview.md
        ├── 1.DISTRIBUTED_FOUNDATIONS/        # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 2.LOAD_BALANCING_TRAFFIC_INGRESS/ # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 3.DISTRIBUTED_STORAGE_CACHING/    # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 4.STREAMING_ASYNCHRONOUS_SYSTEMS/ # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 5.DISTRIBUTED_RESILIENCE_OBSERVABILITY/ # Terminal Leaf: template/, Data_Ingestion/, output/
        └── 6.SYSTEM_DESIGN_CASE_STUDIES/     # Terminal Leaf: template/, Data_Ingestion/, output/
```

---

## 📑 Master Output & Query Catalog

All investigative queries, multi-skill syntheses, and architectural deliverables are cataloged below with direct links:

| Output ID / Scope | Category | Output Title & Deliverable | Description / Core Focus | Output Link |
| :---: | :--- | :--- | :--- | :--- |
| **`QUERY-001`** | `UML_Metamodels` | **UML 2.5 Metamodel Taxonomy: Structural vs Behavioral** | Full classification of all 14 UML diagrams, static vs dynamic invariants, 3-tier mapping | [`001_uml_2_5_taxonomy_structural_vs_behavioral.md`](topics/0.FUNDAMENTALS/System%20Requirements/UML-DIAGRAMMING/output/query_UML-DIAGRAMMING/001_uml_2_5_taxonomy_structural_vs_behavioral.md) |
| **`QUERY-002`** | `UML_Metamodels` | **UML Sequence Diagrams & Object Interaction Mechanics** | Interaction taxonomy, 9 OOP concepts, Clause 17 formal metamodel, Java 21, JVM heap/stack | [`002_sequence_diagram_and_object_interactions.md`](topics/0.FUNDAMENTALS/System%20Requirements/UML-DIAGRAMMING/output/query_UML-DIAGRAMMING/002_sequence_diagram_and_object_interactions.md) |
| **`LLD-DP-001`** | `DESIGN_PATTERNS` | **Software Design Patterns, Anti-Patterns & Inefficient Traps** | Complete behavioral, structural, creational, and concurrency design patterns alongside specific anti-patterns, misuse traps, and inefficient implementation flaws | [`design_patterns.md`](topics/1.LLD/DESIGN_PATTERNS/output/query_DESIGN_PATTERNS/design_patterns.md) |
| **`LLD-DP-002`** | `DESIGN_PATTERNS` | **Head First Design Patterns: Complete Patterns & Anti-Patterns Catalog** | Exhaustive breakdown of all patterns in *Head First Design Patterns (2nd Ed)* with book-specific initial traps and Chapter 13 Anti-Patterns | [`001_head_first_design_patterns_and_antipatterns.md`](topics/1.LLD/DESIGN_PATTERNS/output/query_DESIGN_PATTERNS/001_head_first_design_patterns_and_antipatterns.md) |
| **`ARCH-001`** | `2. Architecture Patterns` | **Software Architecture: Patterns, Antipatterns, and Pitfalls** | Complete catalog of 24 architectural patterns, 5 major antipatterns, and 3 critical pitfalls from Richards, Ford & Gandhi | [`001_software_architecture_patterns_antipatterns_and_pitfalls.md`](topics/0.FUNDAMENTALS/Software%20Architecture%20and%20Modeling/1.ARCHITECTURE/2.%20Architecture%20Patterns/output/query_Architecture_Patterns/001_software_architecture_patterns_antipatterns_and_pitfalls.md) |
| **`ARCH-002`** | `2. Architecture Patterns` | **Architectural Styles vs. Architecture Patterns vs. Design Patterns** | Detailed breakdown distinguishing foundational styles (Monolith, 3-Tier), architecture patterns (CQRS, BFF), and design patterns (GoF, MVC) | [`002_architectural_styles_vs_architecture_patterns_vs_design_patterns.md`](topics/0.FUNDAMENTALS/Software%20Architecture%20and%20Modeling/1.ARCHITECTURE/2.%20Architecture%20Patterns/output/query_Architecture_Patterns/002_architectural_styles_vs_architecture_patterns_vs_design_patterns.md) |
| **`ARCH-003`** | `2. Architecture Patterns` | **Zero to Advanced, Level 0: Foundations** | Beginner basics: client and server, DNS and HTTP, API, database, cache, queue, scaling, availability, CAP | [`004_zero_to_advanced_level0_foundations.md`](topics/0.FUNDAMENTALS/Software%20Architecture%20and%20Modeling/1.ARCHITECTURE/2.%20Architecture%20Patterns/output/query_Architecture_Patterns/004_zero_to_advanced_level0_foundations.md) |
| **`ARCH-004`** | `2. Architecture Patterns` | **Beginner Sample: MVC** | Basics first, problem, analogy, steps, diagrams, trade-offs | [`005_mvc_beginner_sample.md`](topics/0.FUNDAMENTALS/Software%20Architecture%20and%20Modeling/1.ARCHITECTURE/2.%20Architecture%20Patterns/output/query_Architecture_Patterns/005_mvc_beginner_sample.md) |
| **`ARCH-005`** | `2. Architecture Patterns` | **Study Note: MVVM** | System design placement, practical use, basics, binding, code, trade-offs | [`006_mvvm.md`](topics/0.FUNDAMENTALS/Software%20Architecture%20and%20Modeling/1.ARCHITECTURE/2.%20Architecture%20Patterns/output/query_Architecture_Patterns/006_mvvm.md) |
| **`ARCH-STYLE-001`** | `1. Architecture Styles` | **Architectural Styles Catalog & Comparative Analysis** | Exhaustive taxonomy, topologies, and characteristic trade-offs of all 9 foundational styles from Richards & Ford | [`001_architectural_styles_catalog_and_comparative_analysis.md`](topics/0.FUNDAMENTALS/Software%20Architecture%20and%20Modeling/1.ARCHITECTURE/1.%20Architecture%20Styles/output/query_Architecture_Styles/001_architectural_styles_catalog_and_comparative_analysis.md) |
| **`ARCH-STYLE-002`** | `1. Architecture Styles` | **MVC and MVT in Software Architecture Classification** | Definitive taxonomy analysis: Why MVC/MVT are Technical Partitioning presentation patterns within the Layered Monolith, not standalone macro styles | [`002_mvc_mvt_in_architectural_styles_classification.md`](topics/0.FUNDAMENTALS/Software%20Architecture%20and%20Modeling/1.ARCHITECTURE/1.%20Architecture%20Styles/output/query_Architecture_Styles/002_mvc_mvt_in_architectural_styles_classification.md) |
| **`API-NOTE-001`** | `API Architecture` | **API Architecture and Engineering: The Definitive Unified Guide** | End-to-end master curriculum covering protocols (HTTP/1-3, gRPC, GraphQL), contract design (OpenAPI), idempotency, OS kernel socket execution, HLD Gateways, rate limiting, and OAuth2 | [`API_Architecture_and_Design.md`](topics/0.FUNDAMENTALS/API%20Architecture%20and%20Design/output/Note_version-1_API_Architecture_and_Design/API_Architecture_and_Design.md) |
| **`NET-NOTE-001`** | `Networking` | **Computer Networking for Systems & Distributed Architecture** | Definitive master guide covering OSI 7-layer vs TCP/IP, Ethernet, ARP, IPv4/IPv6, CIDR, NAT, TCP flow/congestion control, TLS 1.3, DNS, BSD sockets, epoll, VPCs, and packet tools | [`Networking.md`](topics/0.FUNDAMENTALS/Networking/output/Note_version-1_Networking/Networking.md) |
| **`SEC-NOTE-001`** | `Security and IAM` | **Security, Identity & Access Management (IAM): The Definitive Guide** | Complete master guide covering IAM Foundations, Zero-Trust, STRIDE, AuthN (Argon2id, Passkeys/WebAuthn, Kerberos, mTLS), JWT & PASETO/Phantom Tokens, OAuth 2.1/OIDC/SAML/SCIM, AuthZ (ACL/RBAC/ABAC/ReBAC Zanzibar, OPA, PostgreSQL RLS), Envelope Encryption, Vault & SPIFFE/SPIRE | [`Security_and_IAM.md`](topics/0.FUNDAMENTALS/Security%20and%20IAM/output/Note_version-1_Security_and_IAM/Security_and_IAM.md) |
| **`FRAME-NOTE-001`** | `Science of Language Frameworks` | **Science of Language Frameworks, Backend Engineering & Project Types** | Language-agnostic comparison across 9 major frameworks (Laravel, Django, Flask, FastAPI, Spring Boot, Express, NestJS, Fastify, Next.js) spanning 35 core architectural topics | [`Science_of_Language_Frameworks.md`](topics/0.FUNDAMENTALS/Science%20of%20Language%20Frameworks%20[Backend]/output/Note_version-1_Science_of_Language_Frameworks/Science_of_Language_Frameworks.md) |
| **`HLD-NOTE-001`**| `HLD_Overview` | **High-Level Design Overview & Distributed Systems Roadmap** | Foundations of large-scale architecture, distributed consensus, caching, microservices | [`HLD_Overview.md`](topics/2.HLD/HLD_Overview/output/Note_version-1_HLD_Overview/HLD_Overview.md) |

---

## 📜 Universal Directives & Invariant Rules

All interactions in this repository are governed by the Universal Rules documented in [`chat/universal_rules.md`](chat/universal_rules.md):

1. **Rule 1: Continuous Conversation Logging** — Every operation, prompt, and tool invocation is recorded in full in [`chat/chatLog.md`](chat/chatLog.md).
2. **Rule 2: Zero-Failure Rendering Audit** — Strict validation of code fences, double-quoted Mermaid labels (`Node["Label"]`), zero unescaped dollars in prose, and physical file references via `audit_rendering.py`.
3. **Rule 3: Mandatory Automated Git Commit & Push** — Proactively stage, commit, and synchronize all repository modifications to `origin/main`.
4. **Rule 4: Human-in-the-Loop (HITL) for Architectural Choices** — Never guess diagram categories or design trade-offs without presenting options and seeking user confirmation.
5. **Rule 5: Non-Destructive Ingestion & Zero Data Loss** — Raw problem assets and dropped source files are preserved until entries are verified.
6. **Rule 6: Autonomous Reasoning & Pedagogical Simplification** — Independent reasoning, analogies, and simplifications injected so complex models are effortlessly understood.
7. **Rule 7: Mandatory Skill & Concept Source Attribution** — Explicit citation of underlying books, courses, specifications, and clauses.
8. **Rule 8: Continuous Synchronization of the Canonical Folder Structure** — Maintain and update the filesystem tree in architecture documents whenever directories evolve.
9. **Rule 9: 3-Tier LLD Modeling Mapping (`1.LLD` Only)** — Exclusively for `1.LLD/` topics (never `0.FUNDAMENTALS/` or `2.HLD/`), detail OOP Code (Java 21) -> Formal UML Diagram -> Runtime State (JVM Heap/Stack).
10. **Rule 10: Single README Policy** — Exactly one `README.md` at the repository root. All other guides are named by topic (`<Topic>.md`).
11. **Rule 11: Continuous Output and Query Manual Indexing in Root `README.md`** — Dedicated Master Output & Query Catalog dynamically indexing every single deliverable with serialized ID, title, description, and link.
12. **Rule 12: Continuous Synchronization of `index.md` (Master Navigation Catalog)** — The master catalog (`index.md`) continuously indexes all topics, queries, and versioned notes across the project.
13. **Rule 13: No `.gitignore` Without Explicit User Instruction** — Never create, modify, or add `.gitignore` files unless requested.
14. **Rule 14: Comprehensive Resource Image Ingestion for Queries** — Extract and embed relevant diagrams, topologies, and figures from referenced books and courses into query manuals.
15. **Rule 15: Single `outline.md` Policy (Universal Master Topic Outline Protocol)** — Exactly one `outline.md` file at the repository root where strictly and exclusively topic curriculum outlines from all over the project are kept.
16. **Rule 16: Isolated Book Encapsulation & Concise Naming Protocol (Max Length Limits)** — Every PDF book must reside in its own dedicated subfolder under `Data_Ingestion/Books/<short_slug>/` (folder max 25 chars, PDF max 30 chars, no spaces/special chars) co-locating all extracted assets.
17. **Rule 17: Standalone Animated SVG & Diagram Style Guide (Vector & Animation Standards)** — Standalone theme-adaptive animated SVGs complying with [`architecture/diagram_style_guide.md`](architecture/diagram_style_guide.md) across all diagram archetypes.
18. **Rule 18: Strict Prohibition of ASCII Diagrams** — Text/box-drawing ASCII diagrams are permanently banned; all diagrams must be formal graphical vectors.
19. **Rule 19: Pre-Rendered Diagram & Document Sync Hygiene** — Automated diagram compilation (`prepare_doc_for_sync.py`), hyphenated naming, dedicated dividers, LF line endings, zero Playwright doc inspection, centered charts (`600pt` on `698pt` canvases), and dynamic full-canvas table widths (`sum = 698.0pt` on wide docs, never hardcoded narrow `468pt`).
20. **Rule 20: Mandatory Vector (`.svg`) & Ultra 4K HD (`>= 3840px`) Visual Asset Standard** — All images and diagrams must be produced in lossless pure Vector (`.svg`) with Ultra 4K HD (`>= 3840px` width) rendering.
21. **Rule 21: Zero-Deletion Invariant & Mandatory HITL Approval on User-Shared Google Docs** — Never delete or remove existing content from a user-shared Google Doc link (only non-destructive additions allowed; replacements always require explicit HITL approval).
22. **Rule 22: Mandatory Live Document Read Before Inspecting or Adding Content to Shared Google Docs** — Always fetch and read the latest live version of a user-shared Google Doc (and its exact `--tab` / `#heading`) whenever a doc link is posted and strictly before adding any content, never relying on stale cached dumps or local `.md` files.
23. **Rule 23: Formatting Parity & Non-Destructive Formatting Hygiene on Shared Google Docs** — Always match the existing document's exact formatting (headings, spacing, bullets, bold lead-ins, table widths/styles) when adding new content, and proactively fix formatting inconsistencies without deleting content.

---

## 🧭 Navigation & Core Documentation

- **Master Navigation Index**: [`index.md`](index.md)
- **Master Topic Curriculum Outline**: [`topics/outline/outline.md`](topics/outline/outline.md)
- **Live GitBook Portal**: [akmkawser.gitbook.io](https://akmkawser.gitbook.io/)
- **Visual Workflow & Architecture**: [`architecture/architecture.md`](architecture/architecture.md)
- **Folder Structure Blueprint**: [`architecture/folderstructure.md`](architecture/folderstructure.md)
- **Vector & Animation Style Guide**: [`architecture/diagram_style_guide.md`](architecture/diagram_style_guide.md)
- **Engine Manual**: [`engine/engine.md`](engine/engine.md)
- **Governance & Rules**: [`chat/universal_rules.md`](chat/universal_rules.md)
- **Full-Fidelity Activity Log**: [`chat/chatLog.md`](chat/chatLog.md)
