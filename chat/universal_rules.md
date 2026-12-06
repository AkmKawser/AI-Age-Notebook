# Finalized Operational Rules & Architectural Directives

This document stores all **Universal Rules** and **Finalized Operational Guidelines** that the AI Agent **must always follow** across every interaction, prompt, code change, and session in this repository.

Whenever the user provides an instruction that is later modified or refined, only the **most up-to-date, finalized version** is recorded here to maintain a clear single source of truth.

---

## 🎯 0. Project Scope

This repository (**System-Design**) holds all **LLD** (`1.LLD/`) and **HLD** (`2.HLD/`) study topics. **`engine/`** is the shared computational core: every LLD and HLD topic must follow the Universal Rules below and use the templates, scripts, and logs inside it. Paths in the rules (`chat/`, `engine/scripts/`, `engine/Skills_Output/`) are relative to the repository root.

---

## 🌐 1. Universal Rules (Mandatory for Every Prompt & Action)

These rules are permanent operational constraints. The agent must enforce them proactively on every step:

### Rule 1: Continuous Conversation Logging (Exhaustive Full-Transcript Protocol)
- **Directive**: Every single interaction without exception must be systematically recorded in [chat/chatLog.md](chatLog.md) in chronological session format **immediately after the agent finishes formulating the response**.
- **Mandatory Contents for Every Session Entry**:
  1. **User Request / Prompt**: The exact user prompt or question in full.
  2. **Agentic Log**: Key internal actions, decisions made, tools invoked, file modifications, and verification steps executed.
  3. **Agent Response**: The complete response, solution, or guidance delivered to the user.
- **Enforcement**: By default, automatically update chat/chatLog.md on every turn before finalizing the Git commit and push (Rule 3). Never conclude an exchange without an exhaustive log entry in chat/chatLog.md.

### Rule 2: Strict Rendering & Formatting Audit (Zero-Failure Policy via Optimized Algorithm)
- **Directive**: Always run or invoke the **Optimized Single-Pass Rendering Auditor** ([`scripts/audit_rendering.py`](../scripts/audit_rendering.py)) before finalizing any prompt or task.
- **The Optimized Verification Algorithm**:
  Rather than sequentially reading all files in the repository, the agent uses an **event-driven diff-scoped linear algorithm**:
  1. **Git-Aware Diff Scoping**: Inspects `git status --porcelain` to identify only the subset of files modified, added, or staged in the current conversation (`O(1)` file selection instead of `O(TotalFiles)`).
  2. **Single-Pass Stream Tokenizer**: Evaluates each targeted file in a single linear pass (`O(Lines)`) tracking code fences, Mermaid block contexts, and prose tokens simultaneously.
  3. **Zero Dollar Signs in Prose**: Enforces that no raw dollar symbols appear in prose text (uses explicit words like "dollars" or backticked expressions).
  4. **Pure Mermaid Syntax & Mandatory Double-Quoted Node Labels**:
     - Verifies that no raw HTML tags (`<b>`, `<br/>`, `<span>`, `<div>`) are present inside Mermaid node labels.
     - **CRITICAL**: Every Mermaid node label (`Node["Label"]`) and edge label (`-->|"Label"|`) that contains parentheses `()`, colons `:`, slashes `/`, or ampersands `&` **MUST** be wrapped in double quotes. Unquoted parentheses inside `Node[Label (Info)]` trigger GitHub's Mermaid lexer crash (`Expecting 'SQE' ... got 'PS'`).
  5. **Standardized Table Cells**: Enforces clean textual markers (`PREVENTED`, `ALLOWED`) instead of multi-byte emoji symbols that misalign column borders.
  6. **Parity Check**: Asserts that all markdown code fences (```` ``` ````) are strictly balanced (total fence count is even).
  7. **Asset Reference Validation**: Verifies that every local image reference (`!` `[alt](path)`) exists on physical disk.
- **CLI Command**: Run `python scripts/audit_rendering.py` (audits active modified/query files) or `python scripts/audit_rendering.py --all` (full repo audit).

### Rule 3: Global Rule on Mandatory Automated Git Commit & Push (Every Prompt Guarantee)
- **Directive**: The agent must **automatically commit and push to GitHub (`origin/main`)** on every single task, user prompt, or repository modification without ever requiring the user to prompt for it.
- **Enforcement & Operational Protocol**:
  1. Inspect `git status --porcelain` before completing any response.
  2. If any tracked or untracked changes exist, stage them with `git add <files>`.
  3. Craft a clean semantic Git commit message conforming to Conventional Commits (`feat:`, `docs:`, `fix:`, `refactor:`, `chore:`).
  4. Immediately execute `git push origin main` to synchronize the remote repository.
  5. The turn is only complete when the local workspace and remote `origin/main` are 100% in sync.

### Rule 4: Human-in-the-Loop (HITL) for Architectural Choices
- **Directive**: The agent must never unilaterally guess diagram categories or pick arbitrary designs when trade-offs exist (e.g. Composition vs Aggregation, Synchronous Call vs Asynchronous Event, State Machine vs Strategy Pattern, Microservice Component Boundary). Present options with trade-offs and seek explicit user confirmation.

### Rule 5: Non-Destructive Ingestion & Zero Data Loss
- **Directive**: Raw source files, staging workbooks, or challenge documents dropped into `put the file here/` or staging documents must **never** be deleted or cleared until the extracted entry is 100% verified inside `question bank.md`.

### Rule 6: Global Rule on Autonomous Reasoning & Pedagogical Simplification
- **Directive**: Using skills as reference **never** restricts the agent from thinking independently. The agent **MUST** inject its own reasoning, analogies, state machine breakdowns, and step-by-step simplifications so that any reader can understand complex UML metamodels, design patterns, and distributed system architectures effortlessly.
- **Enforcement**: Every manual must blend canonical standards (OMG UML 2.5, Fowler, Booch) with the agent's own intuitive explanations, real-world engineering metaphors, and practical runtime insights.

### Rule 7: Global Rule on Mandatory Skill & Concept Source Attribution
- **Directive**: Whenever any concept, quote, diagram, or explanation is generated from a skill, the agent **MUST explicitly state the exact skill name, specification clause, or reference source** where that particular concept or text was taken from (e.g. `> **Source Attribution**: Derived from @UML25Spec (Section 11: Structured Classifiers) and Fowler UML Distilled (Chapter 3: Class Diagrams)`).
- **Enforcement**: Every major section of a generated manual must include a clear source attribution callout alongside a dedicated synthesis table mapping which skill contributed which concept.

### Rule 8: Continuous Synchronization of the Canonical Folder Structure
- **Directive**: The agent must maintain and continuously update the **latest, complete folder structure tree** inside this document (`chat/universal_rules.md`). Whenever directories are moved, added, or restructured, the canonical architecture diagram in Section 2 must be refreshed immediately to reflect the exact state of the project.

### Rule 9: Mandatory 3-Tier LLD Modeling Mapping (`1.LLD` Topics Exclusively — Never `0.FUNDAMENTALS` or `2.HLD`)
- **Directive**: Exclusively for **Low-Level Design (`1.LLD/`) topics** (e.g., OOP Design Patterns, Object/Class Modeling, and UML Metamodels), the agent **MUST** provide an end-to-end 3-tier demonstration detailing what happens at three distinct layers:
  1. **Coding Level (Strictly Java / OOP Application Logic)**: Show the concrete backend object-oriented implementation in **Java** (e.g., classes, interfaces, abstract classes, field references, method signatures, dependency injection, concurrency primitives, or design pattern wiring).
  2. **UML Diagram Level**: Show the exact formal diagram specification in **Mermaid** and/or **PlantUML** (e.g., Class diagram with multiplicities and visibility, Sequence diagram with lifelines and activation boxes, State Machine with guards/triggers, or Component diagram with ports and interfaces).
  3. **Runtime Architecture / Memory State Level**: Show the concrete physical execution state at runtime. Illustrate the JVM heap object graph, pointer references, and stack frames during execution using graphical state diagrams (Mermaid sequence/flowchart diagrams or standalone vector SVGs).
- **Strict Scope Boundary**: **Do NOT include or enforce the 3-Tier LLD Mapping (`Java OOP -> UML -> JVM Heap State`) on `0.FUNDAMENTALS/` topics or `2.HLD/` (High-Level Design) topics.** Fundamentals and HLD manuals must stay focused on systems architecture, protocols, distributed trade-offs, and infrastructure without forced LLD boilerplate.

### Rule 10: Single README Policy (One `README.md` Per Project)
- **Directive**: There must be **exactly one `README.md` in the entire project**, located at the repository root (`System-Design/README.md`). Every other readme-style or guide file must be named after its topic as `<Topic>.md` (e.g. `Observer_Pattern.md`, `Query_Hub.md`, `Skills_Output_Guide.md`), never `README.md` or `HLD_Overview.md`.
- **Enforcement**:
  1. Before creating any new documentation file, confirm it is not named `README.md` (case-insensitive) unless it is the root file.
  2. When renaming a file under this rule, update every markdown link and reference that points to the old name.
  3. The final rendering audit must flag any extra `README.md` found outside the repository root.

### Rule 11: Continuous Output and Query Manual Indexing in Root `README.md`
- **Directive**: The root `README.md` must continuously and dynamically feature an exhaustive, dedicated **Master Output & Query Catalog** table indexing **every single output, query manual, and architectural deliverable** created in this repository (such as files under `topics/<topic>/output/query_<topic>/` and topic-level guides).
- **Required Metadata in Root `README.md` for Each Output**:
  1. **Output ID / Scope**: Serialized identifier (e.g. `QUERY-001`, `QUERY-002`, `LLD-DP-001`, `ARCH-001`).
  2. **Topic / Category**: Target category or query subfolder (e.g. `UML_Metamodels`, `DESIGN_PATTERNS`, `1.ARCHITECTURE`).
  3. **Output Title / Name**: Human-readable, descriptive topic title.
  4. **Core Focus / Description**: Summary of core invariants, 3-tier models, or design analysis covered.
  5. **Direct Clickable Link**: Direct file link to the output artifact.
- **Enforcement**:
  - Whenever any query manual, design pattern guide, or topic output is produced or updated, the agent **MUST immediately add or refresh its entry in the root `README.md` catalog** before concluding the turn.
  - The rendering audit script (`audit_rendering.py`) and agent verification steps must ensure all links in this catalog resolve cleanly.

### Rule 12: Continuous Synchronization of `index.md` (Master Navigation Catalog)
- **Directive**: Whenever a new topic, subtopic, query manual, versioned study note, or roadmap deliverable is created, modified, or relocated anywhere in the repository, the agent **MUST immediately update the master navigation catalog**:
  - **Root Master Catalog ([`index.md`](../index.md))**: The primary navigation catalog at the repository root must always index the topic name, category/scope, terminal subfolder path, active query manuals, and versioned notes.
- **Enforcement**:
  - The turn is considered incomplete if changes were made to topics or outputs without updating `index.md`.
  - All relative links inside `index.md` must resolve cleanly to existing files and directories on disk.

### Rule 13: No `.gitignore` Without Explicit User Instruction
- **Directive**: The agent must **never create, add, or modify any `.gitignore` file** (at the repository root or in any subfolder) unless the user explicitly tells it to.
- **Enforcement**:
  1. Do not use `.gitignore` to hide, exclude, or untrack files (including large files, build output, or private folders) on your own initiative.
  2. If a file or folder seems like it should be ignored, ask the user first instead of adding a `.gitignore` entry.
  3. Existing `.gitignore` files inside the project may only be edited when the user explicitly requests it.

### Rule 14: Comprehensive Resource Image Ingestion for Queries (Book & Course Visual Grounding)
- **Directive**: Whenever the user poses an analytical query or request referencing an ingested resource (book PDF, video course, documentation, or technical slide deck), the agent **MUST** extract, preserve, and integrate all pertinent visual assets (diagrams, architecture topologies, workflow schematics, taxonomy charts, and scorecard ratings) into the generated query manual.
- **Enforcement & Operational Protocol**:
  1. **Source Asset Extraction**: Locate the underlying book or course artifact within `Data_Ingestion/Books/` or `Data_Ingestion/Courses/`. Programmatically extract all relevant figures, diagrams, and scorecards associated with the queried topic into a localized asset repository (`Data_Ingestion/Books/images/` or topic-specific asset directories).
  2. **In-Prose Visual Embedding**: Directly embed each extracted figure in the corresponding section of the generated `.md` file using clean markdown image syntax with backticks or relative path syntax.
  3. **Multi-Modal Synchronization**: Every embedded diagram must be paired with precise source attribution (Figure number, chapter, page number) alongside the agent's autonomous architectural explanation, failure mode analysis, and trade-off evaluation.
  4. **Disk Existence & Integrity Verification**: The agent must verify that every embedded image path physically resolves on disk (audited via `scripts/audit_rendering.py`). Broken or non-existent image paths are strictly forbidden.

### Rule 15: Canonical Master Topic Outline Protocol (`topics/outline/outline.md`)
- **Directive**: The detailed, comprehensive master topic curriculum is authored and maintained in [`topics/outline/outline.md`](../topics/outline/outline.md), with a high-level mirror and navigation bridge preserved at the repository root [`outline.md`](../outline.md). It consolidates all learning roadmaps, domain syllabi, and architectural modules across **0.FUNDAMENTALS**, **1.LLD**, and **2.HLD**.
- **Mandatory Principles & Invariants**:
  1. **Strictly Topic Outline Content**: `topics/outline/outline.md` is strictly reserved for holding the comprehensive pedagogical curriculum and topic syllabus breakdown across all engineering domains.
  2. **Centralized Outline Maintenance**: All topic-level and subtopic-level learning outlines are consolidated inside `topics/outline/outline.md` and mirrored at root `outline.md`.
  3. **Continuous Synchronization**: Whenever a new topic, subtopic, or curriculum module is created, modified, or reorganized, the agent **MUST** update `topics/outline/outline.md` and root `outline.md` to reflect the complete project-wide curriculum.

### Rule 16: Isolated Book Encapsulation & Concise Naming Protocol (Max Length Limits)
- **Directive**: Every PDF book in the repository **MUST** reside inside its own dedicated subfolder under `Data_Ingestion/Books/<Book_Folder_Name>/`. Loose PDF book files directly under `Data_Ingestion/Books/` are strictly prohibited. Both the folder name and the PDF file name **MUST adhere to strict character length limits and clean slug conventions** to prevent Windows OS MAX_PATH (260 characters) violations and ensure desktop accessibility.
- **Strict Character Length & Slug Limits**:
  1. **Folder Name Character Limit**: **Maximum 25 characters** (`len(folder_name) <= 25`). Must use clean, concise kebab-case or snake_case slugs without spaces, subtitles, authors, or special punctuation (e.g., `fund-soft-arch/`, `arch-patterns/`, `arch-viewpoints/`, `headfirst/`, `umlBook/`).
  2. **PDF File Name Character Limit**: **Maximum 30 characters** (`len(file_name) <= 30`, including the `.pdf` extension). Must be concise, matching the folder slug (e.g., `fund-soft-arch.pdf`, `arch-patterns.pdf`, `arch-viewpoints.pdf`, `uml-diagramming.pdf`).
  3. **Zero Whitespace & URL Safety**: No spaces or special characters (`[]`, `()`, `&`, `+`) are permitted in book folder or file names. This eliminates URL-encoding artifacts (`%20`) in markdown image links and guarantees cross-platform compatibility across Windows Explorer, macOS, Linux, and terminal CLIs.
- **Mandatory Principles & Invariants**:
  1. **Automated Folder Creation by Agent**: Whenever the user supplies, drops, or requests the ingestion of a book PDF, the agent **MUST automatically create** a dedicated concise subfolder obeying the maximum 25-character limit inside `Data_Ingestion/Books/`.
  2. **Complete Book Asset Co-location**: All data, assets, extracted figures, vector diagrams, chapter breakdowns, and indices derived from that book **MUST** be placed and preserved exclusively inside that specific book's dedicated folder:
     - Source PDF: `Data_Ingestion/Books/<short_slug>/<short_slug>.pdf`
     - Extracted figures/images: `Data_Ingestion/Books/<short_slug>/images/` (or `vector_images/`)
     - Extracted chapters: `Data_Ingestion/Books/<short_slug>/chapters/`
     - Book documentation and guides: `Data_Ingestion/Books/<short_slug>/<short_slug>.md`
  3. **Strict Inter-Book Isolation**: No book assets or images may spill into the parent `Data_Ingestion/Books/` directory or mix with assets belonging to another book. Every book folder forms an isolated, self-contained knowledge package.

### Rule 17: Standalone Animated SVG & Diagram Style Guide (Vector & Animation Standards)
- **Directive**: All standalone animated vector diagrams created or embedded across the repository **MUST strictly adhere to the Canonical Animated Diagram Style Guide** ([`architecture/diagram_style_guide.md`](../architecture/diagram_style_guide.md)), using [`animated_images/ui-api-backend-flow.svg`](../animated_images/ui-api-backend-flow.svg) as the reference standard.
- **Mandatory Specifications & Invariants**:
  1. **Format & Sizing**:
     - Standalone SVG file with an embedded `<style>` block.
     - Strictly no HTML tags, no `<foreignObject>`, no JavaScript, no external files, and no CSS variables.
     - Fixed width: `width="680"`, viewport: `viewBox="0 0 680 H"`, with exactly 20px bottom padding below the lowest element.
     - Root element must define `role="img"`, `<title>`, and `<desc>` for accessibility.
  2. **Typography**:
     - System font stack: `-apple-system, "Segoe UI", Helvetica, Arial, sans-serif`.
     - Exactly two font sizes: `14px` (font-weight 500 for titles) and `12px` (subtitles and labels).
     - Sentence case capitalization only; subtitles must contain 5 words or fewer.
     - Centered text alignment: `text-anchor="middle"` and `dominant-baseline="central"` inside all boxes.
  3. **Boxes, Colors & Arrows**:
     - Primary concept boxes: Rounded rectangles (`rx="8"`), `120px` width, `20px` inter-box gap, `0.5px` stroke.
     - Analogy boxes: Matching rounded shape with dashed stroke (`stroke-dasharray="4 3"`), `36px` height.
     - Palette: 2 to 3 cohesive families (Gray, Teal, Purple). Light fill, darker border, darkest text of that family.
     - Theme Adaptability: Dedicated `@media (prefers-color-scheme: dark)` block with dark fills, light borders, and light text ensuring 100% legibility in both Light and Dark modes.
     - Arrows: `1.5px` stroke with small open arrowheads, `16px` span between boxes.
     - Traffic Lanes: Dashed `1px` lines above (Request lane) and below (Response lane) the boxes.
  4. **CSS Animation Loop**:
     - Pure CSS `@keyframes` animating only `opacity` and `transform`.
     - Continuous loop: Exactly one `12s` linear infinite cycle.
     - Request packet: Amber circle traveling along the top lane, stopping at the center of each box.
     - Response packet: Green circle returning along the bottom lane.
     - Box highlight: `2.5px` amber outline fading in when the packet arrives at the active box.
     - Dynamic caption: Step-by-step explanatory caption below the diagram synchronized with packet arrival.
     - Accessibility: Keyframe animations must be wrapped inside `@media (prefers-reduced-motion: no-preference)`, displaying static captions when motion is reduced.
  5. **Embedding Protocol**:
     - Must be saved in `animated_images/<name>.svg` (or topic-specific subfolder).
     - Must be embedded in Markdown exclusively via image syntax:
       ```markdown
       ![Alt Text](relative/path/to/diagram.svg)
       ```
     - **NEVER** paste raw SVG XML code directly into Markdown files, as GitHub and GitBook will strip the CSS animations.
  6. **Sequence Diagram Animation Protocol**:
     - Participants are boxes across the top (120px wide, 20px gaps, centers at `x = 160 + 140 * i`), each with a dashed vertical lifeline running down (`stroke-dasharray="4 4"`).
     - Messages are horizontal arrows between lifelines, spaced exactly `40px` apart vertically, in chronological time order from top to bottom.
     - Requests use solid 1.5px arrows. Responses use dashed 1.5px arrows pointing back.
     - Message labels are 12px text centered directly above each arrow.
     - One single amber dot follows the full message path as a continuous line, dropping down lifelines between message steps. Each arrow and label fades in (`opacity: 1`) when the dot reaches it.
     - The caption at the bottom changes dynamically at each message step.
     - Dot keyframe positions (`translate(x, y)`), arrow fade-in times, and caption transition times must be strictly synchronized.
  7. **Universal Diagram Archetype Policy (Mandatory Claude Animated SVG)**:
     - Moving forward, **ALL diagrams created across the repository MUST use this Canonical Claude Animated SVG format** adhering to the respective archetype in [`architecture/diagram_style_guide.md`](../architecture/diagram_style_guide.md) (Horizontal Pipeline, Sequence Diagram, Topology, or State Machine).
     - Static Mermaid diagrams are preserved as companion text-mode code representations, but the primary pedagogical visualization asset must always be the theme-adaptive, animated standalone SVG.
     - **Animated SVGs Only for `.md` Work**: When the user asks for work on a document (such as a Google Doc), do **not** create animated SVGs; use static high-resolution PNGs (Rules 19 and 20). Create animated SVGs only when the user says they want to work with `.md` files. This overrides Rule 17 for document work.

### Rule 18: Strict Prohibition of ASCII Diagrams (Mandatory Graphical Diagrams Only)
- **Directive**: The creation, generation, or embedding of ASCII text diagrams (e.g., text boxes constructed with `+---+`, `| |`, `+===+`, `┌───┐`, `└───┘`, `-->`, or Unicode box-drawing characters inside code fences or blockquotes) is **STRICTLY AND PERMANENTLY PROHIBITED** across the entire repository.
- **Mandatory Graphical Standard**:
  - Every architecture diagram, component layout, execution flow, data pipeline, state machine, and sequence topology **MUST** be rendered exclusively as a **formal graphical diagram**:
    1. **Mermaid Graphical Diagrams**: Rendered via standard ```` ```mermaid ```` code blocks (`flowchart TD/LR`, `sequenceDiagram`, `stateDiagram-v2`, `classDiagram`, `erDiagram`). All node labels with special characters (`()`, `:`, `/`, `&`) must strictly use double quotes (e.g. `Node["Label (Info)"]`). No HTML tags (`<br>`, `<b>`) inside labels.
    2. **Canonical Standalone Animated SVGs**: Following Rule 17 and `architecture/diagram_style_guide.md`.
    3. **Vector SVG / High-Resolution Images**: Extracted or ingested visual assets linked via clean markdown syntax.
- **Enforcement**:
  - The rendering auditor (`engine/scripts/audit_rendering.py`) and agent checks will strictly flag and reject any ASCII art / pseudo-box diagrams.
  - Whenever diagrams are requested or needed in technical manuals, query responses, or study notes, the agent must generate rich, graphical Mermaid diagrams or standalone SVGs—never text-based box drawings.

### Rule 19: Mandatory Pre-Rendered Graphical Diagram Images in Documents & Pre-Sync Engine Execution
- **Directive**: Rather than leaving raw diagram code blocks (such as raw ```` ```mermaid ````, ```` ```dot ````, or PlantUML code fences) directly in documents where they display as unrendered code text (especially in Google Docs, external document readers, and published manuals), the agent **MUST** programmatically pre-render all diagrams into crisp, high-resolution visual images (**PNG**) using the local rendering engine (`engine/scripts/prepare_doc_for_sync.py` or Playwright Chromium).
- **Mandatory Embedding & Layout Hygiene Protocol**:
  1. **Automated Document Preparation Engine**: Before any Google Docs synchronization (`gdocs mutate import-md`, `gdocs mutate sync`, etc.), the agent **MUST** run:
     ```bash
     python engine/scripts/prepare_doc_for_sync.py <path/to/file.md>
     ```
     This script programmatically enforces all layout, rendering, and typography invariants in a single automated pass.
  2. **Image Asset Generation & Ultra 4K HD Vector Dimensions**: Every diagram is compiled into a **pure lossless Vector `.svg`** (`images/<diagram-slug>.svg`, with `htmlLabels: false` pure SVG `<text>` paths and `3840px` Ultra 4K HD viewport width) paired with an **Ultra 4K HD (`>= 3840px` width) `.png`** companion (`images/<diagram-slug>.png`) for raster-only sync targets like Google Docs. Diagrams use vertical layout (`flowchart TD`) to prevent microscopic ribbon downscaling in portrait documents.
  3. **Hyphenated File Naming Invariant**: Diagram image filenames **MUST strictly use hyphens (`-`), NEVER underscores (`_`)** (e.g., `01-overview-taxonomy.png`, `02-mvc-pattern.png`). Underscores in markdown image URLs cause markdown parsers (such as Goldmark and CommonMark) to misinterpret pairs of underscores as emphasis/italics (`\_`), breaking image path resolution during document ingestion.
  4. **Image Isolation & Dedicated Divider**: Every standalone image must exist on its own dedicated paragraph followed by a horizontal divider (`\n\n---\n\n`), preventing inline image-text paragraph concatenation and preventing text/headings from wrapping awkwardly beside images.
  5. **Removal of Pre-Heading Dividers**: Bare horizontal rules (`---`) directly preceding ATX headings (`#`) must be removed, preventing Goldmark/Drive API from interpreting them as Setext heading underlines that produce empty headings (`HEADING_2 ""` / `HEADING_3 ""`).
  6. **Strict LF Line Endings**: Documents must use UNIX-style line endings (`\n`), eliminating carriage returns (`\r\n`) to prevent Google Drive UTF-16 character offset drift during batch text mutations.
  7. **Zero Raw Diagram Code in Google Docs**: Google Docs receives native visual PNG images on dedicated blocks, ensuring reader-facing documents display publication-grade architectural schematics with zero unrendered code blocks.
  8. **No Playwright Document Checking**: Do **NOT** launch Playwright browser sessions or take screenshots to inspect/verify Google Docs or exported documents. Rely strictly on `gdocs` CLI structural/API checks (`gdocs readonly structure`) without opening browser windows.
  9. **Mandatory Middle (Center) Alignment & Full-Canvas Width for All Tables & Charts (Pre-Flight Width Check)**:
     - **Why Narrow Tables Left-Align (Known Google Docs API Trap)**: Google Docs REST API (`v1`) has **no table-level horizontal alignment field** inside `TableStyle`. Setting `alignment: "CENTER"` on the blank paragraph above a table does **NOT** center a narrow table box—it only leaves empty blank space on the right if the table is narrower than the document's active printable width (for example, hardcoding `468.0pt` Portrait Letter width onto a `698.0pt` wide/A4-Landscape document leaves a `230pt` gap on the right, making every table look pinned to the left edge).
     - **Mandatory Fix**:
       1. **Pre-Flight Width Discovery**: Before inserting or updating tables in any Google Doc, inspect existing tables (`gdocs readonly dump-body`) or document setup to detect the exact active printable width (e.g., **`698.0pt`** on wide/A4-Landscape docs like `System Design`, **`468.0pt`** on standard 1-inch Portrait Letter docs, or **`750.0pt`** in wide Pageless mode).
       2. **Tables & Code Cards Span Full Canvas Width**: Proportionally scale every table and 1×1 code card so `sum(table_col_widths)` matches **100% of the active canvas width** (e.g., `698.0pt`), ensuring symmetric edge-to-edge alignment with headings and metadata banners. Never hardcode `468pt` blindly.
       3. **Charts, Diagrams & Captions Centered**: Explicitly set `alignment: "CENTER"` on every chart/diagram image paragraph, figure caption (`Figure X.Y: ...`), and pre-table anchor paragraph, sizing landscape diagrams cleanly (`600.0pt` centered on `698pt` canvases, height-capped at `<= 480pt`) so nothing overflows margins.
- **Enforcement**:
  - The rendering auditor (`engine/scripts/audit_rendering.py`) and agent verification checks strictly enforce that query manuals and study guides embed rendered graphical image assets that resolve on disk, without ASCII art, unquoted special characters, or missing divider rules.
  - Whenever synchronizing to Google Docs, running `python engine/scripts/prepare_doc_for_sync.py <file>` is mandatory.

### Rule 20: Mandatory Vector (`.svg`) & Ultra 4K HD (`>= 3840px`) Visual Asset Standard
- **Directive**: **ALL images and diagrams generated or embedded across the entire repository MUST be in pure lossless Vector format (`.svg`) at Ultra 4K HD (`>= 3840px` width / 4K UHD) resolution.** Low-resolution (`1x`/`2x`) raster-only diagrams are strictly prohibited.
- **Mandatory Specifications & Invariants**:
  1. **Pure Standalone Vector First (`.svg`)**: Every diagram embedded in repository Markdown manuals (`images/<slug>.svg`) must be a standalone XML Vector Graphic using pure SVG primitives (`<rect>`, `<path>`, `<polygon>`, `<text>`, `<tspan>`) with **zero `<foreignObject>` HTML tags** (`htmlLabels: false`), guaranteeing infinite mathematical sharpness at any zoom level across IDEs, GitHub, GitBook, and vector editors.
  2. **Ultra 4K HD Resolution (`>= 3840px` Width)**: Vector viewports must scale cleanly to `width="3840"` (4K UHD), and whenever a target platform requires a raster image (such as Google Docs API, which rejects `.svg` inline uploads), the companion `.png` must be rendered directly from the vector SVG at **Ultra 4K HD resolution (`>= 3840px` horizontal pixel width)** with crisp vector anti-aliasing and a clean opaque white canvas.
  3. **Zero Compression Blur**: Lossy low-bitrate JPEG compression or sub-4K upscaling is strictly forbidden; all technical schematics must preserve razor-sharp typography and vector edge fidelity.

### Rule 21: Zero-Deletion Invariant & Mandatory HITL Approval on User-Shared Google Docs
- **Directive**: **NEVER delete or remove ANY existing content inside a Google Doc link (or tab) shared by the user.** The agent is **permitted only to ADD / INSERT new content** (`insertText`, `append`, surgical `--index`/`--after`/`--before` insertions) and apply non-destructive formatting/styling—it has **ZERO permission to delete, clear, or wipe existing document content**.
- **Strict Enforcement & Mandatory HITL Protocol**:
  1. **Prohibited Destructive Operations**: Never run `delete`, `delete-range`, `deleteContentRange`, `clear`, `write --clear`, `--replace-all`, `delete-tab`, `delete-row`, `delete-column`, `delete-doc`, or unapproved `replace` / `replace-image-safe` (which deletes an inline object) on any user-shared Google Doc.
  2. **Mandatory HITL Confirmation for Replacements**: Whenever fixing, upgrading, resizing, or updating an existing shared document would require **replacing or overwriting any existing text, paragraph, table, image, or section**, the agent **MUST STOP and explicitly ask the user via Human-in-the-Loop (HITL) approval**—listing the exact existing content/ranges to be replaced and why—before executing any replacement.
  3. **Default Non-Destructive Mode**: Without explicit HITL user confirmation in the current turn, treat all existing user content in shared Google Docs as immutable (`append` / `insert` additions only, never deletions).

### Rule 22: Mandatory Live Document Read Before Inspecting or Adding Content to Shared Google Docs
- **Directive**: **ALWAYS fetch and read the latest live version of a user-shared Google Doc (and its specific `--tab` / `#heading` anchor) directly from Google Docs whenever the user posts a doc link AND strictly BEFORE adding or inserting any content.**
- **Strict Invariants**:
  1. **Zero Stale Cache or Local-Copy Assumption**: Never rely on cached scratch JSON dumps from earlier turns, compacted session summaries, or local repository `.md` files as a substitute for the current live Google Doc—the user may have edited paragraphs, rearranged sections, or added comments in Google Docs since the previous turn.
  2. **Mandatory Pre-Write Live Refresh**: Immediately before executing any `insert`, `append`, or formatting command on a shared Google Doc, perform a fresh live read (`gdocs readonly read`, `gdocs readonly structure`, and/or `gdocs readonly dump-body` for the exact `--tab`) to capture up-to-the-second text, active comments, `headingId` anchors, and exact UTF-16 character offsets (`startIndex`/`endIndex`) so new additions never drift, duplicate user edits, or corrupt existing blocks.
  3. **Exact Tab & Heading Targeting**: Always parse and honor the `tab=` ID and `#heading=` anchor from the user's shared URL during both the live pre-read and any subsequent content insertion.

### Rule 23: Formatting Parity & Non-Destructive Formatting Hygiene on Shared Google Docs
- **Directive**: **NEVER overwrite or alter the existing formatting/styles of existing content or existing tables in a user-shared Google Doc.** Whenever adding new content or new table rows, inspect and replicate the document's existing formatting conventions on the **new additions only** (unless the user explicitly asks to reformat existing elements).
- **Strict Invariants**:
  1. **Preserve Existing Formatting Untouched**: Never run `update-table` (which clones Row 0's header style onto all data rows), `auto-fit-tables` on already-formatted tables, or global style overrides over existing user-formatted sections/headings/tables without explicit user request.
  2. **Match Existing Typography & Structure on New Additions**: Before inserting new sections or rows, inspect the live doc's `namedStyleType` hierarchy, paragraph spacing (`spaceBelow` / `spaceAbove`), bullet presets, inline bold lead-ins, and table cell styles (background colors, borders, alignments, font sizes, bolding, column widths), and apply the exact same styling to the newly added content.

### Rule 24: Always Respond in English
- **Directive**: Reply to the user in English, even when the user writes in Bengali. Write study notes in simple English unless the user asks otherwise.

### Rule 25: Architecture Pattern Study Note Standard (Zero to Advanced)
- **Directive**: Architecture pattern notes must take an absolute beginner to an advanced level from one note.
- **Scope**:
  1. Architecture patterns only. General system design basics (such as DNS or IP) belong in their own tabs.
  2. Write everything in one tab ("Architecture Patterns: Zero to Advanced" in the `System Design` Google Doc). The original patterns tab stays unchanged and supplies the list and order of patterns.
  3. Cover every pattern in the original tab, then add important missing ones.
  4. Show one pattern for approval before writing the next ones. MVC is the sample for depth, structure and style.
- **Required Structure for Every Pattern (in this order)**:
  1. One-line summary.
  2. Where it fits in system design (requirements, high-level design, application architecture, low-level design), with the current level highlighted.
  3. Where a software engineer applies it: frameworks, tools, typical jobs, how to recognise it, and where it is not the main choice.
  4. Basics: every term explained before it is used.
  5. What the pattern means.
  6. The problem it solves, told as a detailed story.
  7. Real-life analogy.
  8. The parts (table and diagram), then each part in detail.
  9. How the parts cooperate, step by step, with a sequence diagram.
  10. What happens behind the scenes in a real framework.
  11. Code example, explained line by line.
  12. Error handling and testing.
  13. Going deeper (advanced points).
  14. Common beginner mistakes.
  15. Comparison with similar patterns.
  16. When to use it, when to avoid it, trade-offs and real tools.
  17. Interview questions with answers.
  18. Check-yourself questions with answers.
  19. Source attribution (Rule 7).
- **Depth**: Explain in full paragraphs with reasons and examples, not only short bullet points. Do not repeat the same point in different sections.

### Rule 26: Colourful Professional Formatting, Spacing and Diagram Quality for Study Notes
- **Directive**: Study notes must look professional, colourful and enjoyable to read. This applies to the agent's own new note content; Rules 21 and 23 still protect existing user content.
- **Formatting**: Title banner; clear, coloured heading levels; full-width tables with a coloured header row, light body tint and comfortable cell padding; highlighted callouts; code in a styled code box.
- **Spacing**: Clear space above headings, tight lists, equal space around diagrams and tables, no space gaps inside code blocks, and no large blank gaps. Check spacing after every write.
- **Diagrams**: Colourful, graphical, at least 3840 px wide, centred. Look at every image before inserting it and reject clipped or overlapping text.
- **Honest Reporting**: State what was not done or not checked.

### Rule 27: Always Expand and Write in Ultra Detail
- **Directive**: Always expand explanations and write in ultra detail, without waiting to be asked. This is a general rule for all notes and explanatory content the agent writes for the user.
- **Mandatory Practice**:
  1. Explain every concept in full paragraphs: what it is, why it exists, how it works step by step, what happens internally, with at least one concrete example.
  2. Cover advanced points, edge cases, failure cases and trade-offs, not only the basics.
  3. Explain every code example line by line.
  4. Never make a later topic shorter or shallower than an earlier approved one.
  5. Add depth, not repetition (Rule 25).

---

## 🏛️ 2. Finalized Repository Architecture & Output Guidelines (Learning-Roadmap Architecture)

### Canonical Repository Folder Structure (Always Kept Up to Date)

```
System-Design/
├── README.md                                 # Single root project overview & Master Output Catalog
├── index.md                                  # Master Navigation Catalog: Topics, Queries & Notes
├── .gitbook.yaml                             # GitBook Space & Root Configuration
├── gitbook-docs.yaml                         # GitBook Site-Wide Git Sync Architecture
├── animated_images/                          # Standalone Animated Vector SVGs
│   ├── ui-api-backend-flow.svg               # Canonical reference animated diagram
│   └── checkout-sequence-diagram.svg         # 6-participant 12-step sequence diagram animation
│
├── architecture/                             # Architectural Specifications Subsystem
│   ├── architecture.md                       # Comprehensive Project Architecture & Sequence Lifecycles
│   ├── folderstructure.md                    # Canonical Filesystem Topology Specification
│   └── diagram_style_guide.md                # Standalone Animated SVG & Diagram Standards
│
├── engine/                                   # Computational & Agentic Engine Subsystem
│   ├── engine.md                             # Scaffolding logic, Two-Tier ingestion & verification
│   └── scripts/                              # audit_rendering.py, prepare_doc_for_sync.py, etc.
│
├── chat/                                     # Governance, Logging & Rules Subsystem
│   ├── universal_rules.md                    # 22 Permanent Operational Invariants
│   └── chatLog.md                            # Full-fidelity chronological activity transcript
│
├── Upcoming Updates/                         # Strategic Roadmaps & Forward-Looking Blueprints
│   └── Upcoming Updates.md                   # Shared Agent Memory roadmap & implementation plan
│
└── topics/                                   # Domain Knowledge & Learning Roadmaps Root
    ├── outline/                              # Dedicated Master Curriculum Directory
    │   └── outline.md                        # Master Detailed Topic Outline
    │
    ├── 0.FUNDAMENTALS/                       # Core Software Engineering Foundations
    │   ├── System Requirements/
    │   │   └── UML-DIAGRAMMING/              # Terminal Leaf: template/, Data_Ingestion/Books/umlBook/, output/
    │   ├── Software Development Lifecycle/
    │   ├── Software Architecture and Modeling/
    │   │   ├── 1.ARCHITECTURE/               # Terminal Leaf: 1. Architecture Styles & 2. Architecture Patterns
    │   │   └── 2.ARCHITECTURE_MODELING/      # Terminal Leaf: Viewpoints & Perspectives reference
    │   ├── Science of Language Frameworks [Backend]/
    │   ├── Design System [Front End]/
    │   ├── Select Technology Stack/
    │   ├── API Architecture and Design/      # Terminal Leaf: template/, Data_Ingestion/Courses/, output/
    │   ├── Networking/                       # Terminal Leaf: template/, Data_Ingestion/Courses/, output/
    │   └── Security and IAM/                 # Terminal Leaf: template/, Data_Ingestion/, output/
    │
    ├── 1.LLD/                                # Low-Level Design Root
    │   └── DESIGN_PATTERNS/                  # Terminal Leaf: template/, Data_Ingestion/, output/
    │
    └── 2.HLD/                                # High-Level Design Root
        ├── 0.GENERIC BOOKS/                  # Shared HLD Reference Books: data-intensive-apps/, microservices-patterns/
        ├── HLD_Overview/                     # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 1.DISTRIBUTED_FOUNDATIONS/        # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 2.LOAD_BALANCING_TRAFFIC_INGRESS/ # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 3.DISTRIBUTED_STORAGE_CACHING/    # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 4.STREAMING_ASYNCHRONOUS_SYSTEMS/ # Terminal Leaf: template/, Data_Ingestion/, output/
        ├── 5.DISTRIBUTED_RESILIENCE_OBSERVABILITY/ # Terminal Leaf: template/, Data_Ingestion/, output/
        └── 6.SYSTEM_DESIGN_CASE_STUDIES/     # Terminal Leaf: template/, Data_Ingestion/, output/
```
