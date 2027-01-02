# System Design Rules

Rules that apply only to System Design. Read them together with [universal_rules.md](universal_rules.md), which holds the rules for every subject.
Rule numbers and category letters are the same as before the split, so every reference such as "Rule 93" stays valid.

| Rule | Title | Category |
|---|---|---|
| 9 | Mandatory 3-Tier LLD Modeling Mapping (`1.LLD` Topics Exclusively — Never `0.FUNDAMENTALS` or `2.HLD`) | F |
| 15 | Canonical Master Topic Outline Protocol (`topics/outline/outline.md`) | F |
| 90 | Cloud-First 1:1 Mirror Sync (`System Design — Master Outline & Document Directory` Cloud -> Local `.docx`) | F |
| 92 | Physical Nature, Software vs. Hardware Identity & Real-Life Appearance Upfront | E |
| 93 | Three-Folder Format Separation (`Step by Step` vs. `Foundations` & `High-Level Design`) + Multi-Diagram 22-Step Mandate | F |
| 99 | One Drive Folder Per Project (`Projects/Project N - <Name>`) | F |
| 107 | Case-Study Note Standard | D |
| 172 | Mandatory Book Source for Web Frameworks & Bundle Size (*Fluent Web Development*, Stefan Baumgartner, 2026) | F |
| 175 | Mandatory Book Sources for `SEO & AEO` (*The Art of SEO 4e* & *Answer Engine Optimization*, O'Reilly) | F |

---

### Rule 9: Mandatory 3-Tier LLD Modeling Mapping (`1.LLD` Topics Exclusively — Never `0.FUNDAMENTALS` or `2.HLD`)
- **Directive**: Exclusively for **Low-Level Design (`1.LLD/`) topics** (e.g., OOP Design Patterns, Object/Class Modeling, and UML Metamodels), the agent **MUST** provide an end-to-end 3-tier demonstration detailing what happens at three distinct layers:
  1. **Coding Level (Strictly Java / OOP Application Logic)**: Show the concrete backend object-oriented implementation in **Java** (e.g., classes, interfaces, abstract classes, field references, method signatures, dependency injection, concurrency primitives, or design pattern wiring).
  2. **UML Diagram Level**: Show the exact formal diagram specification in **Mermaid** and/or **PlantUML** (e.g., Class diagram with multiplicities and visibility, Sequence diagram with lifelines and activation boxes, State Machine with guards/triggers, or Component diagram with ports and interfaces).
  3. **Runtime Architecture / Memory State Level**: Show the concrete physical execution state at runtime. Illustrate the JVM heap object graph, pointer references, and stack frames during execution using graphical state diagrams (Mermaid sequence/flowchart diagrams or standalone vector SVGs).
- **Strict Scope Boundary**: **Do NOT include or enforce the 3-Tier LLD Mapping (`Java OOP -> UML -> JVM Heap State`) on `0.FUNDAMENTALS/` topics or `2.HLD/` (High-Level Design) topics.** Fundamentals and HLD manuals must stay focused on systems architecture, protocols, distributed trade-offs, and infrastructure without forced LLD boilerplate.

### Rule 15: Canonical Master Topic Outline Protocol (`topics/outline/outline.md`)
- **Directive**: The detailed, comprehensive master topic curriculum is authored and maintained in [`topics/outline/outline.md`](../topics/outline/outline.md), with a high-level mirror and navigation bridge preserved at the repository root [`outline.md`](../outline.md). It consolidates all learning roadmaps, domain syllabi, and architectural modules across **0.FUNDAMENTALS**, **1.LLD**, and **2.HLD**.
- **Mandatory Principles & Invariants**:
  1. **Strictly Topic Outline Content**: `topics/outline/outline.md` is strictly reserved for holding the comprehensive pedagogical curriculum and topic syllabus breakdown across all engineering domains.
  2. **Centralized Outline Maintenance**: All topic-level and subtopic-level learning outlines are consolidated inside `topics/outline/outline.md` and mirrored at root `outline.md`.
  3. **Continuous Synchronization**: Whenever a new topic, subtopic, or curriculum module is created, modified, or reorganized, the agent **MUST** update `topics/outline/outline.md` and root `outline.md` to reflect the complete project-wide curriculum.

### Rule 90: Cloud-First 1:1 Mirror Sync (`System Design — Master Outline & Document Directory` Cloud -> Local `.docx`)

- **Directive (Cloud Is First Priority)**: The Cloud Google Doc **`System Design — Master Outline & Document Directory`** (`1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY`) is the **First Priority and sole source of truth**. The local [`System Design — Master Outline & Document Directory.docx`](../topics/system-design/System%20Design%20—%20Master%20Outline%20&%20Document%20Directory.docx) file in the repository root carries the **exact same name** and MUST stay synchronized as an **exact 1:1 mirror of the Cloud Google Doc**.
- **Strict Unidirectional Sync Rules**:
  1. **Cloud -> Local Only (Never Local -> Cloud)**: Whatever is in the Cloud Master Outline Google Doc MUST be exported/updated into the local `.docx` file. **Never** overwrite or push changes from the local `.docx` file back up to the Cloud Google Doc.
  2. **Automatic Exact Export**: Any Master Outline update is applied to the Cloud Google Doc first, and [`check_index_sync.py`](../engine/scripts/gdocs_notes/check_index_sync.py) immediately exports an exact `.docx` copy from Google Docs (`gdocs readonly export 1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY --format docx --output "topics/system-design/System Design — Master Outline & Document Directory.docx"`).

### Rule 92: Physical Nature, Software vs. Hardware Identity & Real-Life Appearance Upfront

- **Directive**: Across **every type of study note written under System Design** (`0.FUNDAMENTALS`, `1.LLD`, `2.HLD`, architecture patterns, networking, OS, databases, APIs, SDLC, testing, or any other category—regardless of note format or length), right at the **very beginning** of the note (at the start of `1. Concept Buildup: From Zero to Scale` and `2. The concept in detail`, or the opening overview), whenever any system design element or concept is introduced, you MUST explicitly state:
  1. **What It Actually Is (Software vs. Hardware Identity)**: Clarify whether the element is **software** (a running program/process), **physical hardware / memory** (RAM, disk, NIC), or a **server/infrastructure node**—never leave beginners guessing whether a diagram box is a physical machine or a piece of code.
  2. **What It Is Physically Like in Real Life**: Describe its actual physical reality and how an engineer sees, runs, or touches it in production (e.g., a running Linux process listening on a TCP port, RAM chips inside a VM, a file on SSD, a Docker container, or a rack of servers in a cloud data center).
  3. **Picture of It (added 2026-12-19)**: Every such description MUST come with an image placed right after it, with a centered italic caption (Rule 49, landscape size per item 6). Choose the source in this order: (a) **Hardware** (server, rack, RAM stick, SSD or disk, network cable, data center): add a real photo as **Rule 111** describes, with its credit. (b) **Software** (program, process, VM, firewall rules, token, certificate file, index): a photo is impossible, so draw the picture yourself in the Alex Xu style with `alex_xu_diagrams.py` (Rules 34 and 47), showing the program inside the machine that runs it. View every image before inserting it.
- **Mandatory Examples to Follow**:
  - **Cache (Caching)**: Explicitly state upfront that a cache is **fast RAM memory** (data stored inside RAM chips via a server process like Redis or Memcached, rather than slow SSD/HDD disk)—and describe what it looks like in real life (a running in-memory key-value server process using the machine's RAM sticks).
  - **API Server**: Explicitly state upfront that an API Server is **software** (a backend program written in Go, Node.js, Python, Java, etc., listening on a port)—**not** a separate piece of physical hardware.
  - **API Gateway**: Explicitly state upfront that an API Gateway is a **server** (a specialized reverse-proxy server such as NGINX, Kong, Envoy, or AWS API Gateway sitting at the edge of the network).
- **Enforcement**: Applies alongside **Rule 82** ("Anatomy Before Action") and **Rule 84** (retroactive propagation across notes).

### Rule 93: Three-Folder Format Separation (`Step by Step` vs. `Foundations` & `High-Level Design`) + Multi-Diagram 22-Step Mandate

- **Directive**: The knowledge base has **three distinct folder tracks** with **two separate note patterns** (never mix them):
  1. **`Step by Step` Folder (`Step by Step Understanding` / `Data`) — Separate Pattern**: Does **NOT** use the 22-step template. Uses its own progressive, video/book-viewpoint step-by-step mental-model format with `Pages -> Landscape` and large readable diagrams.
  2. **`Foundations` (`0.FUNDAMENTALS`) & `High-Level Design` (`2.HLD`) Folders — Full 22-Step Format**: Every study note in both `Foundations` and `High-Level Design` MUST strictly follow the **full 22-Step Zero-to-Scale + Zero-to-Advanced format** (`1. Concept Buildup: From Zero to Scale` through `22. References`), with **Rule 68** long-form depth.
- **Strictly Forbidden: "Only One Diagram Per Tab"**:
  - A 22-step note in `Foundations` or `HLD` MUST **never** have only 1 diagram. Every diagram-designated step (`1. Concept Buildup`, `2. Concept in detail`, `3. Real-world example`, `8. Problem it solves`, `9. Real-life analogy`, `12. How the parts cooperate`, `13. What happens inside the tools`, `14. See it in code`, `15. Error handling & testing`, `16. Going deeper` — plus **Rule 92 item 3** physical-reality picture and **Rule 66** extra graphs) MUST have its own conceptual Alex Xu diagram (`10+` diagrams per 22-step note), and table-designated steps (`4, 6, 7, 10, 11, 17, 18, 19, 20, 21`) MUST include `648pt` tables.

### Rule 99: One Drive Folder Per Project (`Projects/Project N - <Name>`)

- **Directive**: Every Project has its own Google Drive sub-folder. Inside the main series folder (`1XC3IeGRNmlFcJrBvbvqYcysurnk25cOh`) the order is: `Project Plan`, `Projects`, `Interview Questions`, `Shared`. Inside `Projects` there is one folder per Project, named **`Project N - <Name>`** (for example `Project 1 - FoodTown`, `Project 2 - TinyLink`).
- **What goes where**: All notes of one Project (its problem note, lane sheet, Step notes and any coverage matrix for it) live in that Project's folder and nowhere else. Never mix two Projects in one folder. Cross-project material goes in `Shared`, and the question bank goes in `Interview Questions`.
- **New Project**: Create its folder first (under `Projects`, with `kawserreading@gmail.com` per Rule 95), then create every doc of that Project directly inside it.
- **Moving**: A Drive move keeps the doc link, so notes may be moved into the right folder without breaking links. Record the move in `chat/chatLog.md`.
- **Folder ids (2026-12-20)**: Projects `1OxRFrtYzfJ4J7O9b4TxqWpcK0W8OlBQu`; Project 1 - FoodTown `13M5xwUOtzkcC7WkflrzdtVkVC8ievKS3`; Project 2 - TinyLink `17Dm1a0zF_puOwi3UQNK-KUEb4jPHAhoz`; Interview Questions `1aAtLXEKAlZgVV5_mkg9XygcbH2-OfC4z`; Shared `1GYQXV8ixU7L2WKLntg9YAOVuNGILSYY3`.

### Rule 131: Case studies have a Master Index tab and no overview file (Category D, added 2026-12-25)

- **No overview file**: Case studies have no `Overview` document, in Drive or in the Master Outline. This is an exception to Rule 97.
- **The tab**: the Master Index Google Doc has a tab named `Case Studies`. It lists every case study done so far and every case study found in the user's books, once each, in one grouped table with status and `Added On`. Its layout is in [`documentation/index-format.md`](../documentation/index-format.md).
- **Keep it current**: a new case study, a new book or a change of status is written to the tab in the same turn, and to the local `.docx` copy.

### Rule 107: Case-Study Note Standard (8-Section Design Interview Blueprint, Category D)

- **Directive**: Notes classified as **`Case Study`** in the Master Outline `Note Type` column (real-world HLD problems such as `2.8.1`–`2.8.16`) MUST follow the **8-Section Design Interview Blueprint**:
  1. `1. Problem Statement & Scope` *(In-Scope / Out-of-Scope)*
  2. `2. FR, NFR & SLA Targets`
  3. `3. Back-of-the-Envelope Capacity Math` *(QPS, BW, IOPS, 5-yr storage)*
  4. `4. Core APIs & Data Schema`
  5. `5. High-Level Architecture Diagram` *(Alex Xu + `Rule 100` description)*
  6. `6. Deep Dives & Key Bottlenecks`
  7. `7. Failure Modes & Scaling Ladder (10× → 100×)`
  8. `8. Interview Follow-Ups & References`

---

### System Design Cognitive 8-Block Plug-In (Rule 169, added 2026-12-31)

Every standard note in **`2. Development (System Design)`** follows the universal **Cognitive 8-Block Architecture** (`Rule 169`, [`documentation/note-gold-standard.md`](../documentation/note-gold-standard.md)) using these **System Design-specific domain slots**:

1. **Block 1 Upfront Context:** State **Hardware & Software identity upfront** (CPU, RAM, SSD, network, OS process vs. physical machine — aligned with Rule 92).
2. **Block 2 SD 4-Layer Map:** **`Pattern → Protocol → Style → Tool`** (e.g., `Pub/Sub → HTTP/gRPC → REST → Kafka`).
3. **Block 3 Buildup:** Progress **`Simple → Single Server → Cache → Queue → Sharded / Distributed + HLD`**.
4. **Block 4 Internals:** Show **byte/packet layouts, swimlane sequence diagrams, and MVCC/locking traces**.
5. **Block 5 Code:** Production snippets plus **DB/SQL/concurrency/network tests**.
6. **Block 6 Failures:** Cover **3 AM outages, deadlocks, OOM, split-brain, and cascading timeouts**.
7. **Block 7 Decision Gate & Lock-In:** Include **latency vs. consistency vs. cost vs. availability (`CAP`, `ACID`) trade-offs** (`When NOT to Use`) + **3–5 Active-Recall Check Questions** + **1-Minute Cheat Sheet**.
8. **Clean Textbook Prose:** Never leak internal rule IDs like `(Rule N)` or `(TOC roadmap: ...)` into reader-facing Google Docs.

---

### Rule 172: Mandatory Book Source for Web Frameworks & Bundle Size (*Fluent Web Development*, added 2026-12-31)

- **Directive:** Whenever starting, writing, or updating **any** System Design note related to **Web Frameworks, Metaframeworks, Rendering, Routing, State Management, or Frontend Assets & Bundling** (including `Application Frameworks` `0.1`, `0.5`, and `0.31`), agents **MUST** consult and pull concrete insights from:
  - **Title:** *Fluent Web Development: A Practical Guide for Senior Engineers*
  - **Author:** Stefan Baumgartner
  - **Publisher / Edition:** O'Reilly Media, First Edition (November 2026) · 319 pp. · ISBN `979-8-341-60868-9`
  - **Google Drive ID (Canonical Source — `kawserrabbi3@gmail.com`):** `14rOewFAmMpRgZU3wBrWq4h2d4wKzZXlG` · [Open PDF](https://drive.google.com/file/d/14rOewFAmMpRgZU3wBrWq4h2d4wKzZXlG/view?usp=drivesdk)
  - **Parent Folder:** [`2.FRAMEWORKS & LIBRARY`](https://drive.google.com/drive/folders/1alQuaN76xoF3KRssbmgvx7xDZR60G_Ub) (ID: `1alQuaN76xoF3KRssbmgvx7xDZR60G_Ub`)
  - **Access Rule:** Always access and read this book directly from **Google Drive** via `AGY_ACCOUNT=kawserrabbi3@gmail.com gdrive readonly download 14rOewFAmMpRgZU3wBrWq4h2d4wKzZXlG` (never depend on a local `c:\GDrive Folders\...` path).
- **Priority Chapters to Pull From:**
  - **Ch. 1:** *The Love-Hate Relationship with Frameworks* (p. 8)
  - **Ch. 2:** *JavaScript Tooling* — npm, dependency hell, Vite, bundling (p. 13)
  - **Ch. 5:** *Rendering* — SSR, CSR, SSG, hydration, islands, resumability, PPR, ISR (p. 89)
  - **Ch. 6:** *Routing and State Management* (p. 123)
  - **Ch. 8:** *Writing Bundler-Friendly Code* — *"The Code You Write Is the Code You Ship"*, tree shaking, side effects, code splitting, **Measuring What You Ship / framework bundle size** (pp. 198–207)
  - **Ch. 9:** *Frameworks* — metaframeworks, coupling, libraries vs. framework, framework spike, five questions before you commit (pp. 227–245)
- **Citation:** Tag material pulled from this book with yellow-highlighted **`[Source: Fluent Web Development, Ch. X]`** (Rule 141) and list it in `Source Links` Row `8` of the System Design Master Sheet (`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`).

---

### Rule 175: Mandatory Book Sources for `SEO & AEO` (*The Art of SEO 4e* & *Answer Engine Optimization*, added 2027-01-02)

- **Directive:** Whenever writing or updating **any** note under **`SEO & AEO`** in **`Development Index` → `Theory`** (`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`), agents **MUST** consult and pull primary technical content from BOTH user-provided O'Reilly books stored in Google Drive folder **`SEO AEO`** (`1nPWx9WIW3PAhbD-isAbsguaFWTdW9fYL`, **`kawserrabbi3@gmail.com`**):
  1. ***The Art of SEO: Mastering Search Engine Optimization (4th Edition)*** — Eric Enge, Stephan Spencer & Jessie Stricchiola (O'Reilly Media, 775 pp., ISBN `978-1-098-10261-6`) · Drive ID: `1J4u-b9ooecnlrZ1YZoqbDLan4eMMuYKM` · Local text cache: `~/.ai-age-notebook/sources/the_art_of_seo/`
  2. ***Answer Engine Optimization: A Field Guide for Navigating AI-Driven Search and Discovery*** — Rodrigo Stockebrand (O'Reilly Media, Aug 2026, 292 pp., ISBN `979-8-341-67255-0`) · Drive ID: `1G06R71hMpE4g7f8kYbwXh0Ed6dsDpxTB` · Local text cache: `~/.ai-age-notebook/sources/answer_engine_optimization/`
- **Access & Citation:** Always search the cached text (`engine/scripts/search_sources.py` or `~/.ai-age-notebook/sources/`) first (Rule 165), access raw PDFs strictly from Google Drive (`kawserrabbi3@gmail.com`), and tag all facts with yellow-highlighted **`[Source: The Art of SEO 4e, Ch. X]`** or **`[Source: Answer Engine Optimization, Ch. X]`** (Rule 141).
