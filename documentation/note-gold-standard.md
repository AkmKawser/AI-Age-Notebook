# Note Writing Gold Standard (9-Section Story Format + Pro C4-Plus)

Approved by the user on **2026-12-27** based on `0.13 ACID Transactions, Concurrency Control & Isolation Levels`.
> **OFFICIAL STANDARD (2026-12-27):** The **9-Section Story Format** below permanently replaces the older 22- and 24-section templates across every note and subject. Every note pairs with **ONE Master Storyboard Google Slides deck** (see [`slide-gold-standard.md`](slide-gold-standard.md)).

---

## 1. The Approved Voice (Copy This Standard)

1. **Concrete scene first, technical terms second**: open with an everyday action the reader can picture (`tap "Send $50"`), then introduce real engineering terms immediately in the same sentence.
2. **Unpack EVERY unfamiliar term inline in Blue `#1D4ED8` brackets (Rule 83)**: write `request (a single message asking a server to do one job)` — never skip basic words (`request`, `backend`, `RAM`, `SSD`, `database`, `row`, `concurrency`). Keep short tokens like `(12A)` or citations like `[1]` uncolored.
3. **First-read clarity, zero repetition**: explain each idea **once**, thoroughly enough that a beginner understands it on the very first read. Never repeat the same story 5 times across sections.
4. **Say who does what to whom**: every sentence names the actor and the object (`Alice's app sends a request to the bank's backend`), never vague actorless prose.
5. **Hardware vs. software upfront (Rule 92)**: state clearly what runs as code vs. what sits on physical RAM/SSD/servers.
6. **Interactive engagement**: include a **3-bullet `TL;DR` box** in Section 1 and short **`Pause & Guess:`** amber callouts before tricky outcomes or reveals.
7. **Sequential Ordering Markers (Rule 64)**: style `Step 1`, `Step 2`, `Step 3`, `First`, `Second`, `Third`, `Next`, and `Finally` in **Bold Indigo `#302E82`** so step-by-step sequences pop visually.
8. **Visuals (Rules 113 & 116)**: use **Pro C4-Plus** (`engine/scripts/pro_c4_diagrams.py`, 4× Retina lossless PNG + SVG, built-in legend, color-blind-safe solid/dashed/dotted arrows). **Always tightly auto-crop every rendered diagram (`auto_crop_png()`, Rule 116)** so zero empty white background/margins remain around content. Embed diagrams centered at **`70%` of the `11"` Landscape page width (`7.6 in` / `~547pt`)**. Add real-world photos **only** when a physical object genuinely clarifies the concept (no filler racks/cables in Q&A, History, or References).
9. **ONE Master Storyboard Slide Deck per Note (Category 1.H & [`slide-gold-standard.md`](slide-gold-standard.md))**: replaces the old per-section slide decks. **Unlimited slides** (no fixed cap!). Import **`engine/scripts/gdocs_notes/slides/universal_opener.py`** so every deck opens with **3 pure neutral universal slides** (**Slide 1 = Concept**, **Slide 2 = Exhaustive List** with bold colored sub-category labels, **Slide 3 = Relation** slow animated GIF + static step strip — zero active markings), followed by **Slide 4 = Active & Why**, **Before vs. After (`Without` vs. `With`)**, custom comic, live GIF (+ static step strip), **Active-Recall Quiz + Answer reveal**, and standalone Cheat Sheet(s). Official sample deck: `1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs`. Never attach index/serial numbers (like `0.13`) to term names inside slides. Every slide has a **clickable bottom navigation bar** (`◄ Prev`, direct page jumps, **`Note ↗`**, `Next ►`). **Cloud-only:** delete the temporary local `.pptx` immediately after uploading. Embed **one** center-aligned Slide 1 preview + clickable **`▶ Open Interactive Master Storyboard (...) ↗`** `/present` link directly below the note's top banner.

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

## 3. Canonical 9-Section Order (Rule 105 Active Standard)

1. **`1. The Hook & Quick Takeaway`** — Concrete failure story + hardware/software upfront + `TL;DR (3 Things to Remember)` + Pro C4-Plus diagram
2. **`2. The Mental Model & Basics`** — Everyday analogy + *Words You Need* table + official verbatim definitions (Rule 119) + brief origin/name note
3. **`3. Step-by-Step Buildup (Zero to Scale)`** — Progressive stages (each fixes what broke before) + HLD placement + Pro C4-Plus diagram
4. **`4. The Parts & How It Works Inside`** — Named parts + internal mechanics + `Pause & Guess:` + swimlane sequence / MVCC Pro C4-Plus diagrams + *Going Deeper* senior tip
5. **`5. Real-World Scenario & Code`** — One complete runnable example (teal-bordered `Consolas` code box) + line-by-line explanation + error handling & concurrency testing
6. **`6. 3 AM Failures & Beginner Mistakes`** — Single `Symptom / Mistake → Why It Breaks → Fast Recovery` playbook table
7. **`7. When to Use, Trade-offs & Close Relatives`** — Decision Pro C4-Plus diagram + close-relatives comparison table
8. **`8. Interview Q&A & Quick Recall`** — `Pause & Guess:` trap + crisp Q&A recall table
9. **`9. References`** — Numbered `[1]`, `[2]` citations matching inline links (Rule 7)

---

## 4. Reference Implementation

- Builder script: [`engine/scripts/gdocs_notes/database/build_013_v2_9section.py`](../engine/scripts/gdocs_notes/database/build_013_v2_9section.py)
- Diagram library: [`engine/scripts/pro_c4_diagrams.py`](../engine/scripts/pro_c4_diagrams.py)
- Asset library (89 files): [`engine/diagram_style/pro_c4/README.md`](../engine/diagram_style/pro_c4/README.md)

## 5. Pre-Publish Self-Check

- [ ] Every section uses full, friendly, first-read-clear prose (no cryptic 1-line summaries).
- [ ] Every technical term has a Blue `#1D4ED8` inline bracketed definition `( ... )` where it first appears.
- [ ] Zero repeated filler stories across sections.
- [ ] All mechanism diagrams use **Pro C4-Plus** (`4×` Retina PNG, legend, color-blind-safe line styles).
- [ ] Real photos appear only where a physical object helps (with `Image credit:` line).
- [ ] At least one `TL;DR` box and `Pause & Guess:` prompt are included.
- [ ] Live Google Doc is organized under Rule 126/127 (`<code> <Name>/` holding doc + `Slides - <code> <Name>/`).
