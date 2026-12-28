# Note Writing Gold Standard (9-Section Story Format + Pro C4-Plus)

Approved by the user on **2026-12-27** based on `0.13 ACID Transactions, Concurrency Control & Isolation Levels`, and upgraded on **2026-12-28** with **`0.2 OSI Model (Backend Engineer's View of the 7 Layers)`** (`1qa469JF-Lj2HnEIQcSZug4hvem3n9rvtwWqYz9KziSg`, `48`-slide deck `1oUd5BwMVGxwXm7Qyto8D_d77rpB0QBwtIkXKgTVLIzQ`) as the **Official Zero-to-Senior Gold Standard Sample Note** (Rules 138–147: `8,698` words, `62` Rule 138 rows, `27` yellow `#FEF08A` `[Source: ...]` tags, Nano Banana illustrated analogies, adapted 4K source visuals, recreated Slides animations + direct `#slide=id.<OBJECT_ID>` deep links).
> **OFFICIAL STANDARD (2026-12-29 — Rule 151):** The **8-Section Story Format** (`Interview Q&A` retired; `7. When to Use, Trade-offs & Close Relatives` kept; `8. References` renumbered) with **`11.5 pt` body prose (`1.28` spacing)**, **Option A color-coded `20 pt` centered `Heading 2` banners**, and **Large-Font `960 px` `100%` Zoom 4K diagrams** is the active standard across every note and subject. Every note pairs with **ONE Master Storyboard Google Slides deck** (see [`slide-gold-standard.md`](slide-gold-standard.md)).

---

## 1. The Approved Voice (Copy This Standard)

1. **Zero-to-Senior A-to-Z Progression + Topic Sentence First (Rule 145 + Inverted Pyramid + `TEEL` — Updated 2026-12-28)**: every note must be **100% standalone** so an **absolute beginner (zero prior knowledge)** can read ONLY this Google Doc and reach **Senior / Staff System Design Engineer** mastery. Keep paragraphs short and readable (**3–4 sentences max** — never a dense 160-word jargon wall!). Progress deliberately: **Sections 1–2 (Level 0 Intuition & Basics)** → **Sections 3–5 (Working Engineer Mechanics, Byte Math, Visuals & Runnable Code)** → **Sections 6–8 (Senior/Staff Trade-offs, Benchmarks, Security Traps & 3 AM Playbook)**. Open Section 1 with **Hook / Topic Sentence (main theme)** → **Background** → **Core Definition** → **Roadmap**, and structure body paragraphs with **`TEEL`** (**T**opic Sentence → **E**xplanation → **E**xample → **L**ink).
2. **Unpack EVERY unfamiliar term inline in Blue `#1D4ED8` brackets (Rule 83)**: write `request (a single message asking a server to do one job)` — never skip basic words (`request`, `backend`, `RAM`, `SSD`, `database`, `row`, `concurrency`). Keep short tokens like `(12A)` or citations like `[1]` uncolored.
3. **First-read clarity, zero repetition**: explain each idea **once**, thoroughly enough that a beginner understands it on the very first read. Never repeat the same story 5 times across sections.
4. **Say who does what to whom**: every sentence names the actor and the object (`Alice's app sends a request to the bank's backend`), never vague actorless prose.
5. **Hardware vs. software upfront (Rule 92)**: state clearly what runs as code vs. what sits on physical RAM/SSD/servers.
6. **Interactive engagement**: include a **3-bullet `TL;DR` box** in Section 1 and short **`Pause & Guess:`** amber callouts before tricky outcomes or reveals.
7. **Sequential Ordering Markers on New Lines (Rule 64) + Inline Same-Paragraph Unpacking (Rule 37 — Updated 2026-12-29)**: style `Step 1`, `Step 2`, `First`, `Second`, `Third`, `Fourth`, `Fifth`, `Next`, and `Finally` in **Bold Indigo `#302E82`**, each starting on its **own new line**. Keep the **instructor's own faithful explanation** (yellow `[Source: ...]`), **AND immediately inline inside the very same paragraph** (NOT separated into a standalone block below!) unpack every hard/dense statement using **`That is,`**, **`In other words,`**, **`By this I mean,`**, **`Simply put,`**, **`For example,`**, **`For instance,`**, **`As a result,`**, **`Because of this,`**, **`In contrast,`**, **`Notice that,`** (target **`≥ 15–20+`** genuine instances per full note, **required even in `SOURCE_ONLY` mode**, auto-highlighted **Bold Teal `#0F766E`** by `CONNECTOR_RE` — never paste decorative prefixes!).
7a. **Section 1 Intro-First Exception, Diagram-First in Sections 2–8, `What Figure N Teaches:` & Zero Back-to-Back Diagrams (Rules 143, 145, 147 & 148)**: In **Section 1 ONLY**, always open with **Plain-English Topic Sentence + Core Definition + Everyday Hook FIRST** before showing a **beginner-readable `Figure 1`** (never drop unexplained `L7`, `QUIC`, `gRPC`, or `Linkerd` on Line 1!). In **Sections 2–8**, place visuals **immediately after the `Heading 2`** — and **immediately below every single diagram/illustration**, write **`What Figure N Teaches:`** (1 crisp sentence) + a light, brief walkthrough (2–4 short lines, Rule 148!). **Zero back-to-back diagrams** anywhere. **Never cap a note at 1 generic diagram:** every section (`1–8`) supports **unlimited composable visual slots**. For **real-world analogies** (e.g., Russian Matryoshka dolls, nested envelopes, locked safes), use the **3-Tier Resilient Pipeline (Rule 147)**: **Tier 1 Nano Banana (`image-generator`)** → **Tier 2 optional secondary AI API** → **Tier 3 guaranteed Playwright Layered Vector Editorial Art (4K PNG, actual shaded metaphor objects, zero plain boxes, logged as `vector_fallback`)**.
7b. **Highlighted Inline Source Tags (Rule 141 — Mandatory)**: whenever content comes from a **user-provided external source** (PDF book, Google Drive course, `.md` transcript, or shared link — distinct from general research), write **`[Source: <Exact Book/Course/File>, <Chapter/Section/Lecture>]`** inline right beside it and **highlight it in yellow (`#FEF08A`)** so readers see exact provenance immediately without breaking reading flow.
8. **Visuals (Rules 20, 113 & 116)**: use **Pro C4-Plus** (`engine/scripts/pro_c4_diagrams.py`, pure vector SVG → **lossless 4K PNG, `≥ 3840 px` wide, `5×–6×` Retina**, built-in legend, color-blind-safe solid/dashed/dotted arrows). **Always tightly auto-crop every rendered diagram (`auto_crop_png()`, Rule 116)** so zero empty white background/margins remain around content. Embed every diagram and note image at **`100%` of the printable page width (`9.7 in` / `~698.4 pt` in `11"` Landscape with `0.65"` margins, aspect ratio strictly preserved)**. Add real-world photos **only** when a physical object genuinely clarifies the concept (no filler racks/cables in Q&A, History, or References).
9. **ONE Zero-GIF Master Storyboard Slide Deck per Note (Category 1.H & [`slide-gold-standard.md`](slide-gold-standard.md))**: replaces old per-section decks **and bans live `.gif` files inside slides**. Import **`engine/scripts/gdocs_notes/slides/universal_opener.py`** so every deck opens with **Slide 1 (`Concept`)**, **Slide 2 (`Exhaustive List`)**, **Slide 3 (`"Animation for this concept"`)** + **10 static step-by-step Relation slides (`Next ► → Next ►`)**. Every topic animation uses an **`"Animation for this concept"`** intro slide followed by **one crisp static PNG per slide**. Official sample deck: `1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs` (**25 slides, 0 GIFs**). Never attach index prefixes (`0.13`) to term names. Clickable bottom nav bar (`◄ Prev`, section jumps, **`Note ↗`**, `Next ►`). **Cloud-only:** delete temp local `.pptx` immediately after upload.

---

## 2. Exact Approved Sample (Section 1 of `0.13 ACID Transactions`)

> Imagine you open your banking app on your phone and tap "Send $50 to Bob". Behind the scenes, your app sends a request `(a single message asking a server to do one job)` over the internet to the bank's backend `(the program running on the bank's computers that handles logic and data)`. That program is software, running on real physical server computers in a data center—using RAM `(fast temporary memory chips that forget everything if power stops)` while working, and SSD drives `(permanent storage chips that keep data even without power)` for saved records [1][2].
>
> To move $50 from you to Bob, the bank's database `(the organized program that stores everyone's account balances in tables)` cannot do just one step. It actually has to run two separate steps: Step 1 subtracts $50 from Alice's row `(your account record)`, and Step 2 adds $50 to Bob's row. Now picture what happens if a power cut kills that server right after Step 1 finishes, before Step 2 even starts. Alice already lost $50, Bob received $0, and $50 vanished from the world—with no error message anywhere to warn you.
>
> A second problem hits even when the server never crashes. Imagine an airline has exactly 1 window seat left (Seat 12A). Maya in Dhaka and Leo in London both tap "Book 12A" at the exact same millisecond. Because both requests arrive at overlapping moments `(called concurrency—two or more users hitting the same data at the same time)`, both servers check the database, both read status = open, and both write their passenger's name. Now two real people hold confirmed boarding passes for one single chair.
>
> This entire note teaches the two shields real databases use to stop both disasters: transactions `(bundling related steps into one all-or-nothing unit protected by ACID guarantees)` and isolation levels `(safety settings that decide how strongly overlapping users are separated so they cannot overwrite or mislead each other)`. Keep both stories—the vanishing $50 and the double-booked Seat 12A—in your head as you read.

*(All text inside `` `(...)` `` above is styled in **Blue `#1D4ED8`** in the Google Doc.)*

---

## 3. Canonical 8-Section Order (Updated 2026-12-29 — `Interview Q&A` Removed)

1. **`1. The Hook & Quick Takeaway`** — **Distinct Sky-Blue `topic_sentence` box (`📌 TOPIC SENTENCE (IN ONE LINE):`)** + **separate Soft-Indigo `note_summary` box (`🧭 FULL-NOTE SUMMARY:`)** *(both required even in `SOURCE_ONLY` mode when the source lacks one!)* + background + core definition + everyday hook + hardware/software upfront + `TL;DR (3 Things to Remember)` + beginner-readable `Figure 1`
2. **`2. The Mental Model & Basics`** — Everyday analogy (Nano Banana / Tier 3 illustration + Rule 148 walkthrough) + **`Pattern → Protocol → Style → Tool` 4-Step Zoom-In Visual Diagram (with `What Figure N Teaches:` walkthrough) + Clean 4-Row Table** (`Level | Plain-English Question | In This Topic | Concrete Example` — NEVER a dense paragraph!) + `Do Not Confuse` same-word collision box (e.g., `REST` API style vs. `REST` Data-at-Rest pillar) + official verbatim definitions (Rule 119) + brief origin/name note *(**NO giant glossary table** — Rule 83 Blue `#1D4ED8` inline bracketed definitions cover every unfamiliar term right where it first appears!)*
3. **`3. Step-by-Step Buildup (Zero to Scale)`** — Progressive stages (each fixes what broke before) + HLD placement + Pro C4-Plus diagram
4. **`4. The Parts & How It Works Inside`** — Named parts + internal mechanics + `Pause & Guess:` + swimlane sequence / MVCC Pro C4-Plus diagrams + *Going Deeper* senior tip
5. **`5. Real-World Scenario & Code`** — One complete runnable example (teal-bordered `Consolas` code box) + line-by-line explanation + error handling & concurrency testing
6. **`6. 3 AM Failures & Beginner Mistakes`** — Single `Symptom / Mistake → Why It Breaks → Fast Recovery` playbook table
7. **`7. When to Use, Trade-offs & Close Relatives`** — Decision Pro C4-Plus diagram + close-relatives comparison table
8. **`8. References`** — Numbered `[1]`, `[2]` citations matching inline links (Rule 7; `[1]` only in `SOURCE_ONLY` mode)

---

## 4. Reference Implementation

- Builder script: [`engine/scripts/gdocs_notes/database/build_013_v2_9section.py`](../engine/scripts/gdocs_notes/database/build_013_v2_9section.py)
- Diagram library: [`engine/scripts/pro_c4_diagrams.py`](../engine/scripts/pro_c4_diagrams.py)
- Asset library (89 files): [`engine/diagram_style/pro_c4/README.md`](../engine/diagram_style/pro_c4/README.md)

## 5. Pre-Publish Self-Check (Updated 2026-12-28 — Rule 140)

- [ ] **Cold-Read Fresher Pass:** A 100% fresher reading **only** this note understands every section end-to-end without Googling.
- [ ] **Anti-Box-Filling:** Every concept is taught **once, deeply** with concrete byte/packet/message examples — zero recycled stub tables across Sections 1–8.
- [ ] **Highlighted Inline Source Tags (Rule 141):** Every idea, story, number, or example taken from a user-provided PDF book, course, `.md` file, or link carries a yellow-highlighted (`#FEF08A`) inline **`[Source: ...]`** bracket tag.
- [ ] **Blue `#1D4ED8` inline definitions (Rule 83):** Every technical term has a plain-English bracketed definition `( ... )` on first use (no jargon pile-ups in Section 1; introduce instructors/authors on first mention).
- [ ] **Strict 1-term-per-row Rule 138 glossary:** Every protocol, acronym, layer (`L2/L3/L4/L7`), status code (`404`/`500`), CLI tool (`curl`), or header named in the title, headings, prose, tables, code, or diagrams has its **own** row in Section 2's `Technologies, Protocols & Styles` table (no smashed pairs like `MAC & ARP` or `Proxy & Host`).
- [ ] **Do Not Confuse:** Same-word or close-concept collisions (e.g., `REST` API style vs. `REST` Data-at-Rest pillar, `Stream` vs. `Message`, `Flow Control` vs. `Congestion Control`) have an explicit warning box.
- [ ] **Exact `N`-count integrity:** Promised counts match delivered items (`TL;DR: 3 Things` = 3 items; `8 properties` = 8 rows).
- [ ] **Real runnable code & CLI in Section 5:** Tested runnable code + real CLI commands (never a static Python `dict` restating a table).
- [ ] All mechanism diagrams use **Pro C4-Plus** (`5×` Retina PNG, `≥ 3,840 px` wide, auto-cropped, `9.7 in` / `100%` Landscape width, legend, color-blind-safe line styles).
- [ ] Real photos appear only where a physical object helps (with `Image credit:` line).
- [ ] At least one `TL;DR` box and `Pause & Guess:` prompt are included.
- [ ] Linked Slides deck URL uses **`/present`** slideshow format in Column `D` (right of `Backend Pillar(s)`), and every section-level Doc → Slides link (`animation_link` or topic reference) uses a direct deep-slide anchor **`/present#slide=id.<SLIDE_OBJECT_ID>`** (Rule 146).
- [ ] Live Google Doc is updated **in-place** under Rule 126/127 (existing Sheet links preserved).

> **Note on `watch_rules_gate.py check --type concept`:** The Python checker still contains legacy 22-step Alex Xu checks (`expected 22 steps, found 9`, `alex_xu_diagrams.py`, `648pt`). Use **Agent 05's Cold-Read Fresher Audit** (`multi_agent/agents/05_rules_auditor.md`) as the authoritative 9-Section comprehension & Rule 138 gate, and keep running `watch_rules_gate.py check --type deck` for slide decks.
