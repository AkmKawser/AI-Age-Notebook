# Note Writing Gold Standard — Cognitive 8-Block Universal Architecture

> **OFFICIAL STANDARD (Updated 2026-12-31 — Rule 169):** Every study note across **`1. Coding`**, **`2. Development (System Design)`**, and **`3. Artificial Intelligence`** uses the **Cognitive 8-Block Universal Note Architecture** (*"Zoom In, Zoom Out, Stress-Test, Lock In"*), grounded in 5 cognitive-science principles:
> 1. **Concreteness Fading** *(Bruner / Fyfe)* — Everyday story first → visual map → formal definition → math/code.
> 2. **Cognitive Load Theory** *(Sweller)* — Chunked 3–4 sentence paragraphs, zero undefined jargon.
> 3. **Dual Coding** *(Paivio)* — Every key concept pairs a crisp pure-SVG 4K diagram with a short `What Figure N Teaches:` walkthrough.
> 4. **Variation / Contrastive Theory** *(Marton)* — Every topic teaches boundaries (`Do Not Confuse`, `Close Relatives`, `When NOT to Use`).
> 5. **Active Retrieval & Transfer** *(Testing Effect)* — `Pause & Guess:`, worked runnable example, and 3–5 active-recall questions + 1-minute cheat sheet.

**Companion Presentation Standard:** Every note pairs with **ONE standalone interactive HTML deck** (stored on Google Drive only in `Slides - <Note Name>`, `Science of Backend` 8-formula standard, Rules 159 & 166). **Directly below the Google Doc's Topic Title banner**, embed the **clickable Google Drive HTML deck link + crisp `1406×791` (2× Retina) Slide 1 preview screenshot** (Rule 159.4).

**Clean Textbook Voice (Zero Internal Jargon):** Never leak internal agent labels such as `(Rule 138)`, `(Rule 145)`, or `(TOC roadmap: ...)` into reader-facing Google Docs. Internal rule IDs belong in `rules/*.md`, never inside study notes.

---

## 1. The Cognitive 8-Block Canonical Order (All 3 Subjects)

| Block | Title / Purpose | The Question Your Brain Asks | Required Contents (*Internal + External*) |
|---|---|---|---|
| **0** | **Quick Anchor (Top)** | *"What is this in 10 seconds?"* | Topic Title Banner + **clickable HTML Deck link + 2× Slide 1 preview** (Rule 159.4) + sky-blue **`📌 TOPIC SENTENCE`** box + **`Full-Note Summary` 2-column table** + **`TL;DR (3 Things)`**. |
| **1** | **The Pain & Everyday Analogy** | *"WHY does this exist at all?"* | External origin (what broke *before* this existed), concrete everyday metaphor, core definition, and **Domain Upfront Context** *(see matrix below)*. |
| **2** | **Big-Picture Map & Boundaries** | *"WHERE does it sit, and what is it NOT?"* | Zoom-Out ecosystem visual + **Domain 4-Layer Map** *(see matrix below)* + **`Do Not Confuse`** same-word collision box + official verbatim definitions. *(No giant glossary wall — use inline Blue `#1D4ED8` definitions on first mention.)* |
| **3** | **First-Principles Buildup** | *"How would I invent this from scratch?"* | Progressive stages (`Level 0 → Level 1 → Level 2 → Scale`). Each stage fixes a specific flaw in the previous one. |
| **4** | **Inside the Black Box (Internals)** | *"HOW does it actually work inside?"* | Zoom-In named parts, exact step-by-step trace, **`Pause & Guess:`** amber callout *before* reveals, mechanism diagrams, and *Going Deeper* senior tip. |
| **5** | **Worked Example & Real Code** | *"How do I actually build & test it?"* | One complete **runnable** example (teal-bordered `Consolas` code box) + line-by-line walkthrough + verification/test check. |
| **6** | **Limits, Failures & Debugging** | *"WHERE does it break in real life?"* | Single **`Symptom / Mistake → Why It Breaks → Fast Fix`** playbook table covering beginner traps + production failures. |
| **7** | **Decision Map & Synthesis** | *"WHEN should I choose this vs. alternatives?"* | Close-relatives comparison table + **`When NOT to Use`** gate + trade-offs + **3–5 Active-Recall Check Questions** + **1-Minute Cheat Sheet**. |
| **8** | **Sources & Provenance** | *"Where did every fact come from?"* | Clean numbered `[1], [2]` references + exact **live** source counts matching `_NoteSourcesDB`. |

### The 4 Directions of Complete Understanding
- **Backward (`WHY`):** Block 1 + Block 3
- **Inward (`INTERNAL`):** Block 4 + Block 5
- **Outward (`EXTERNAL`):** Block 2 + Block 7
- **Downward (`EDGE / STRESS`):** Block 6 + Block 7 (`Active-Recall Check` + `1-Minute Cheat Sheet`)

---

## 2. Universal vs. 3-Domain Plug-In Matrix

| Slot | **Development / System Design** (`rules-development.md`) | **Coding** (`rules-coding.md`) | **Artificial Intelligence** (`rules-artificial_intelligence.md`) |
|---|---|---|---|
| **Block 1 Upfront Context** | Hardware & Software upfront (CPU, RAM, SSD, network) | Language, runtime & core constraints upfront | Model type, token cost, latency & context-window upfront |
| **Block 2 4-Layer Map** | `Pattern → Protocol → Style → Tool` (`Pub/Sub → HTTP/gRPC → REST → Kafka`) | `Concept / Pattern → Syntax / API → Paradigm → Library` | **`Core Idea → Mechanism → Control Level → Framework / Tool`** (`Automation → Chain/Router → Workflow vs. Agent → LangGraph`) |
| **Block 3 Buildup** | Simple → Single Server → Cache → Queue → Sharded / Distributed + HLD | Brute Force → Better Data Structure → Optimal Algorithm | Single Call → Prompt Chain → Router → Parallel → Orchestrator–Worker → Agent Loop |
| **Block 4 Internals** | Byte/packet layouts, swimlane sequences, MVCC/locking | Dry-run trace table, stack/heap/pointer state, invariants | Control-flow graphs, prompt/state schemas, token-budget & tool-call loop traces |
| **Block 5 Code Focus** | Production snippets + DB/SQL/concurrency/network tests | Clean runnable code + unit tests & edge cases | Runnable Python / tool-call / schema-validation / LangGraph or ADK code |
| **Block 6 Failures** | 3 AM outages, deadlocks, OOM, split-brain, cascading timeouts | Off-by-one, stack overflow, mutation bugs, TLE/MLE | Runaway `$4` loops, hallucinations, context rot, tool misuse, non-determinism |
| **Block 7 Gate** | Latency vs. consistency vs. cost vs. availability (`CAP`, `ACID`) | Time/Space Big-O & data-structure trade-offs | Mandatory **`Workflow vs. Agent` (`When NOT to use an Agent`)** gate + cost/latency |

---

## 3. Formatting, Voice & Provenance Standards (All Subjects)

1. **Inline Blue `#1D4ED8` Definitions:** Unpack every unfamiliar technical term on first mention in plain-English brackets: `latency (how long you wait for one response)`.
2. **Yellow `#FEF08A` Source Tags:** Every fact, story, number, or analogy from a user-provided book/PDF/course gets an inline `[Source: <Main Title>, <p./Chapter>]` tag highlighted in yellow.
3. **Newline Sequential Markers:** `Step 1`, `First`, `Second`, `Third`, `Next`, `Finally` start on their **own new line** in Bold Indigo `#302E82`.
4. **Inline Same-Paragraph Unpacking:** Unpack dense source statements immediately inline using `That is,`, `In other words,`, `Simply put,`, `For example,`, `As a result,`, `In contrast,` (auto-highlighted Bold Teal `#0F766E`).
5. **Diagrams:** Pure-SVG 4K PNGs (`≥ 3840 px`, tightly auto-cropped), **`What Figure N Teaches:`** walkthrough directly below every diagram, and **zero back-to-back diagrams**.
6. **PDF-Book Portrait Layout:** US Letter Portrait (`8.5" × 11.0"`), `keep_with_next` / `cantSplit` anti-gap pagination, zero raw markdown leaks (`##`, `###`).
7. **Live Counts & Sync:** Source counts in prose/headers must match the actual synced `_NoteSourcesDB` count. Update `Doc ↔ HTML Deck` parity and Rule 159.4 top preview together.
8. **Large Center-Aligned In-Section Slide Links (Rule 170 — Permanent):** Wherever a slide from the paired HTML deck helps explain a concept, embed a **large (`12–13 pt` bold), center-aligned** clickable link (**`▶ Open Interactive Slide <N>: <Slide Title> ↗`**) right at that teaching point. This stays fixed regardless of future structure changes.

---

## 4. Pre-Publish Self-Check

- [ ] **Block 0:** Topic Title + clickable live HTML Deck link + embedded `1406×791` (2×) Slide 1 preview screenshot directly below title.
- [ ] **Zero internal rule leaks:** No `(Rule N)`, `Rule 138`, or `(TOC roadmap: ...)` inside reader-facing prose.
- [ ] **Correct domain 4-layer map** in Block 2 (e.g., AI uses `Core Idea → Mechanism → Control Level → Framework / Tool`).
- [ ] **Cold-Read Fresher Pass:** A total beginner understands every paragraph end-to-end using only this note.
- [ ] **All 4 directions covered:** Backward (`WHY`), Inward (`INTERNAL`), Outward (`EXTERNAL`), Downward (`EDGE/STRESS`).
- [ ] **Block 7 includes `Active-Recall Check` (3–5 questions) + `1-Minute Cheat Sheet`.**
- [ ] **Exact live source count** in header, prose, Block 8 References, and `_NoteSourcesDB` (`Rule 167`).
- [ ] **Paired HTML deck passes live browser QA (`1406×791`, 0 errors, 0 overflow)** and `Standards & Sheet <-> Drive Sync` shows **`✓ Synced`**.
