# Content Writing Manual — Step-by-Step Master Playbook

> **Single unified manual** consolidating every active content-writing, formatting, diagram, HTML deck, source-provenance, audit, and sync rule from:
> [`rules/universal_rules.md`](../rules/universal_rules.md) · [`documentation/note-gold-standard.md`](note-gold-standard.md) · [`documentation/slide-gold-standard.md`](slide-gold-standard.md) · [`rules/rules-development.md`](../rules/rules-development.md) · [`rules/rules-coding.md`](../rules/rules-coding.md) · [`rules/rules-artificial_intelligence.md`](../rules/rules-artificial_intelligence.md)

---

## Step 0 — Pre-Flight & HITL Gates (Before Writing a Single Word)

1. **Pull Latest Repo & Check Live Sheet Memory (`Rule 91`, `Rule 135`):**
   - Run `git pull --rebase --autostash origin main`.
   - Read `engine/state/sheet_memory.md` to confirm the note's live `Note Type` (`Concept`, `Catalog`, `Case Study`, `Project`, or `Step`). **Never** create `Overview` docs (`Rule 137`).
2. **Ask Execution Mode (`Rule 139` — Mandatory HITL):**
   - Always ask the user **Single-Agent Mode vs. Multi-Agent Mode (`multi_agent/`)** and wait for their answer before starting edits.
3. **Choose Source Scope (`Rule 149`):**
   - **`SOURCE_ONLY` (Closed-Book):** User says *"only from this book/course"* / *"no external research"*. Zero `search_web`, zero Tier 2 blogs, zero GitHub/outside facts. **100% of facts come from the user's source(s).**
   - **`FULL_RESEARCH` (Default):** Tier 1 (user sources + official RFCs/docs) **+** Tier 2 (trusted engineering blogs, GeeksforGeeks with Tier 1 cross-check, curated GitHub repos). Tier 3 SEO farms are never used as sole sources.
4. **New Rule Scope Gate (`Rule 164`):** Whenever the user introduces a new rule, ask which scope it belongs to: `Universal`, `System Design / Development`, `Coding`, or `Artificial Intelligence`.
5. **Ingestion Gate (`Rule 128`):** Ask which subject and topic a newly shared book/course/file belongs to before using it. Keep `Ingestion/Random/` out of Git (upload 100% to Google Drive per `Rule 160`).

---

## Step 1 — Gather, Extract & Verify Sources

1. **Check `Source Links` First (`Rule 129`):** Look up matching books/courses on the Master Sheet's `Source Links` tab. For **AI**, always pull from `3.AGENTIC AI/.BOOKS` (`AI-Rule 1`).
2. **Use Cached Text First (`Rule 165`):** Extract large PDFs once via `engine/scripts/extract_source_text.py` (storing text inside the 5 TB Google Drive `_PDF_Extract_Cache/`). Search with `engine/scripts/search_sources.py`.
3. **Main Titles Only (`Rule 162`):** Write the official **main book title only** (never put author names inside book titles or inline `[Source: ...]` tags). Extract author names strictly from **inside** the book PDF.
4. **Near-100% Concept Capture (`Rule 142`):** Build a complete concept checklist and cover **95–100%** of real technical concepts in the matched chapter(s) (skipping only spoken filler).
5. **Extract Source Visuals Too (`Rule 143`):** Inspect diagrams/figures *alongside* text, then redraw/adapt them cleanly into pure-SVG 4K visuals with `Image credit:` / yellow `[Source: ...]`.

---

## Step 2 — Structure the Note (`Rule 169` — Cognitive 8-Block Architecture)

Every note across **all 3 subjects** follows the same **Cognitive 8-Block** flow (*Concreteness Fading · Cognitive Load Theory · Dual Coding · Contrastive Learning · Active Retrieval*):

| Block | Name | Cognitive Question | Required Contents (*Internal + External*) |
|---|---|---|---|
| **0** | **Quick Anchor (Top)** | *"What is this in 10 seconds?"* | Topic Title Banner + **clickable HTML Deck link + 2× `1406×791` Slide 1 preview** (`Rule 159.4`) + sky-blue **`📌 TOPIC SENTENCE`** box + **`Full-Note Summary` 2-col table** + **`TL;DR (3 Things)`**. |
| **1** | **The Pain & Everyday Analogy** | *"WHY does this exist at all?"* | External origin (what broke before), concrete everyday metaphor, core definition, and **Domain Upfront Context** *(matrix below)*. |
| **2** | **Big-Picture Map & Boundaries** | *"WHERE does it sit & what is it NOT?"* | Zoom-Out ecosystem visual + **Domain 4-Layer Map** *(matrix below)* + **`Do Not Confuse`** box + official verbatim definitions *(no giant glossary wall)*. |
| **3** | **First-Principles Buildup** | *"How would I invent this from scratch?"* | Progressive stages (`Level 0 → Level 1 → Level 2 → Scale`). Each fixes a flaw in the previous stage. |
| **4** | **Inside the Black Box (Internals)** | *"HOW does it actually work inside?"* | Named parts, exact trace, **`Pause & Guess:`** amber callout before reveals, mechanism diagrams, *Going Deeper* senior tip. |
| **5** | **Worked Example & Real Code** | *"How do I build & test it?"* | One complete **runnable** example (teal-bordered `Consolas` code box) + line-by-line walkthrough + verification/test check. |
| **6** | **Limits, Failures & Debugging** | *"WHERE does it break in real life?"* | Single **`Symptom / Mistake → Why It Breaks → Fast Fix`** playbook table (beginner traps + production failures). |
| **7** | **Decision Map & Synthesis** | *"WHEN to use this vs. alternatives?"* | Close-relatives table + **`When NOT to Use`** gate + trade-offs + **3–5 Active-Recall Check Questions** + **1-Minute Cheat Sheet**. |
| **8** | **Sources & Provenance** | *"Where did every fact come from?"* | Numbered `[1], [2]` references + exact **live** source counts matching `_NoteSourcesDB`. |

### 3-Domain Plug-In Matrix *(What Changes Per Subject)*

| Slot | **Development / System Design** | **Coding** | **Artificial Intelligence** |
|---|---|---|---|
| **Block 1 Upfront Context** | Hardware & Software (CPU, RAM, SSD, network) | Language, runtime & constraints | Model type, token cost, latency & context window |
| **Block 2 4-Layer Map** | `Pattern → Protocol → Style → Tool` | `Concept / Pattern → Syntax / API → Paradigm → Library` | **`Core Idea → Mechanism → Control Level → Framework / Tool`** |
| **Block 3 Buildup** | Simple → Server → Cache → Queue → Sharded + HLD | Brute Force → Better DS → Optimal Algorithm | Single Call → Chain → Router → Parallel → Orchestrator → Agent |
| **Block 4 Internals** | Byte/packet layouts, swimlanes, MVCC/locks | Dry-run trace, stack/heap state, invariants | Control-flow graphs, typed state, token-budget & loop traces |
| **Block 5 Code Focus** | Production snippets + DB/concurrency tests | Clean code + unit tests & edge cases | Runnable Python / tool-call / schema / LangGraph or ADK |
| **Block 6 Failures** | 3 AM outages, deadlocks, OOM, split-brain | Off-by-one, stack overflow, TLE/MLE, mutation | Runaway `$4` loops, hallucinations, context rot, tool misuse |
| **Block 7 Gate** | Latency vs. consistency vs. cost (`CAP`, `ACID`) | Time/Space Big-O & DS trade-offs | Mandatory **`Workflow vs. Agent` (`When NOT to use an Agent`)** |

---

## Step 3 — Voice, Formatting & Typography (Fixed Across All Subjects)

1. **Blue `#1D4ED8` Inline Definitions (`Rule 83`):** Define every unfamiliar term on first mention in plain-English brackets: `latency (how long you wait for one response)`.
2. **Yellow `#FEF08A` Source Tags (`Rule 141`):** Every fact, story, number, or analogy from a user-provided source gets an inline **`[Source: <Main Title>, <p./Chapter>]`** highlighted in yellow.
3. **Newline Sequential Markers (`Rule 64`):** `Step 1`, `First`, `Second`, `Third`, `Fourth`, `Fifth`, `Next`, and `Finally` **MUST** start on their **own new line** in **Bold Indigo `#302E82`**.
4. **Inline Same-Paragraph Unpacking (`Rule 37`):** Unpack dense source statements immediately *inside the same paragraph* using `That is,`, `In other words,`, `Simply put,`, `For example,`, `As a result,`, `In contrast,` (auto-highlighted **Bold Teal `#0F766E`**, target `≥ 15–20+` genuine instances per note — **even in `SOURCE_ONLY` mode**).
5. **Clean Textbook Prose (`Rule 169`):** **Zero leaked internal labels** such as `(Rule 138)`, `(Rule 145)`, or `(TOC roadmap: ...)` inside reader-facing Google Docs.
6. **US Letter Portrait PDF-Book Layout (`Rule 158`):** `8.5" × 11.0"`, `9.8 pt` body prose, `15.0 pt` H2 banners, `8.6 pt` tables & `Consolas` code, `keep_with_next` / `cantSplit` anti-gap pagination, zero raw markdown leaks (`##`, `###`).
7. **Exact Counts & English Responses (`Rule 85`, `Rule 140`):** Every promised count (`3 Things`, `4 Questions`) must match delivered items. Always respond in English.

---

## Step 4 — Diagrams & Visuals

1. **Pure-SVG 4K Only (`Rules 20, 113, 156`):** Render vector SVG → lossless 4K PNG (`≥ 3840 px` wide), tightly auto-cropped (`Rule 116`). Archive source images permanently in `Assets/Images/` (`Rule 154`).
2. **Analogy Illustrations (`Rule 147`):** Use the 3-Tier pipeline: Tier 1 Nano Banana → Tier 2 optional secondary API → Tier 3 Playwright Layered Vector Editorial Art.
3. **Walkthrough & Spacing (`Rule 148`):** Place **`What Figure N Teaches:`** (1 crisp sentence + 2–4 short lines) directly beneath **every** diagram/image. **Zero back-to-back diagrams** anywhere.
4. **Proactive Visuals (`Rule 150`):** Turn dense multi-step flows, layers, or comparisons into crisp diagrams — even when the source only used prose.

---

## Step 5 — Paired Interactive HTML Deck & Slide Links

1. **One Standalone HTML Deck Per Note (`Rules 159 & 166`):**
   - Build in scratch, run live browser QA, and upload directly to the matching `Slides - <Note Name>` Drive folder (no local `presentations/` folder kept in Git).
   - Follow the **`Science of Backend` 8-Formula Standard (`F1–F8`)**: Animated Master Map · Searchable Taxonomy · Golden Rules + Matrix · Problem → Solution Map · Plug-In Skeleton · Live Diff Explorer · Step-by-Step Simulator + `Auto-Play`.
   - Zero `<img>` blur, zero external CDN links, `1406×791` zero-scroll stage, `0` console errors.
2. **Top-of-Doc Preview (`Rule 159.4` — Mandatory):**
   - Directly below the Google Doc's **Topic Title Banner** (above Section 1, `NORMAL_TEXT` so it doesn't clutter the Outline sidebar), embed:
     - **ONE clickable live Drive HTML Deck link**, AND
     - **ONE crisp `1406×791` (2× Retina) Slide 1 preview screenshot**.
3. **Large Center-Aligned In-Section Slide Links (`Rule 170` — Permanent & Structure-Independent):**
   - Wherever a specific slide helps explain, animate, or visualize a concept inside the Doc, embed a **large (`12–13 pt` bold), center-aligned** clickable link (**`▶ Open Interactive Slide <N>: <Exact Slide Title> ↗`**, `#EEF2FF` tint).

---

## Step 6 — Audit Gate Before Publishing (`Rule 110` + `Agent 05`)

- [ ] Cold-Read Fresher Pass (`0` unexplained core terms)
- [ ] `SOURCE_ONLY` check (if active: `0` external facts in text *or* PNG pixels)
- [ ] All `Rule 169` Blocks `0–8` present, including **`Active-Recall Check (3–5 Qs)`** + **`1-Minute Cheat Sheet`**
- [ ] Exact domain 4-layer map in Block 2 (`AI`: `Core Idea → Mechanism → Control Level → Framework / Tool`)
- [ ] Block 0 top link + 2× Slide 1 preview (`Rule 159.4`) present — zero stale placeholders
- [ ] Large center-aligned in-section slide links (`Rule 170`) verified (`NORMAL_TEXT`, `CENTER`, `12 pt` bold, clickable)
- [ ] Zero leaked `(Rule N)` or `(TOC roadmap: ...)` jargon
- [ ] Live HTML deck passes headless browser QA (`1406×791`, `0` console errors, `0` overflow)

---

## Step 7 — Publish, Sync & Track

1. **Same-Turn Source Sync (`Rule 167`):** Append every contributing source to **`_NoteSourcesDB`** and expand the Teal Source Switcher dropdown (`Ref # ▼`) on the Outline tab **in the exact same turn**.
2. **Master Sheet Format (`Rules 140, 151, 152`):** Verify `A:V` columns, Row 1 + Cols `A & B` frozen, `TOP` vertical alignment, and run `audit_master_sheet.py`.
3. **Update HTML Deck & Book Trackers:**
   - Run `python engine/scripts/sync_book_note_coverage.py --html-only` (verifies **`Note Sync`** + **`HTML Sync`** in **PDF Book Library Watcher** / **Card 1B**).
   - Run `powershell -File engine/scripts/run_html_deck_sync.ps1 -Once` (verifies **`Doc ↔ HTML Deck`** parity, Drive sync, and **`Rule 159.4`** top previews in **Standards & Sheet <-> Drive Sync**).
4. **Safety (`Rules 135 & 136`):** Never auto-delete or auto-restore Drive files or Sheet rows. Approved Drive deletions move to `.trash` (`1GmS_PTv9_7HL0xYuA7ixZzkXg3-DLcbj`) only.
5. **Auto-Heal (`Rule 168`):** Let deterministic scripts auto-fix git sync, stale docs/diagrams, and crashed daemons; notify user for any `🤖 Needs AI` item.
