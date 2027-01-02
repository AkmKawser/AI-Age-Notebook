# Slide Gold Standard — Interactive HTML Decks (Legacy Google Slides Reference)

> [!IMPORTANT]
> **OFFICIAL GOLD STANDARD — RULE 159 & RULE 166 (Updated 2026-12-30):** **Every** new topic deck across **`1. Coding`**, **`2. Development`**, and **`3. Artificial Intelligence`** MUST be a standalone, self-contained **Interactive HTML Deck** modeled on **`Science of Backend Engineering - Interactive Deck.html`** (Google Drive ID `1BE82jAas1C9-sbI91GLRo8H2y5XE0Cno`).  
> - **Storage:** Build in scratch, verify live in browser, upload directly to the note's `Slides - <Note Name>` Google Drive folder (no local `presentations/` folder in Git), and link in Master Sheet (`https://drive.google.com/file/d/<FILE_ID>/view`).  
> - **Zero legacy destruction:** Existing Google Slides decks remain preserved in Drive (Rules 135/136).

## 0. Generic 8-Formula Blueprint for Every Interactive HTML Deck (`Rule 166`)

Apply these **8 topic-agnostic formulas** to turn *any* Google Doc (Coding, System Design, or AI) into an intuitive, out-of-the-box animated deck:

| # | Formula / Slide Slot | Generic Purpose (Works for Any Topic) |
|---|---|---|
| **F1** | **Summary > Copy-Paste** | Never paste walls of prose — compress the whole Doc into crisp visual maps, badges, and interactive state changes. |
| **F2** | **Slide 1 — Animated Master Map** | 1-glance pure-SVG overview with `<animateMotion>` pulses, concrete tool/example tags, clickable boxes, and an end-to-end flow strip. |
| **F3** | **Slide 2 — Searchable Taxonomy** | Instant filter/search card grid organizing every concept or cited source (zero scrollbars inside cards). |
| **F4** | **Slide 3 — Golden Rules + Cross-Highlight Matrix** | Glowing yellow Golden Rules banner + hover/click-to-pin table highlighting every connected concept. |
| **F5** | **Slide 4 — Problem → Limit → Solution Map** | Table showing what hurts/breaks first, how to fix or scale it, and key senior trade-off switches. |
| **F6** | **Slide 5 — Plug-In Architecture Skeleton** | Symmetric pure-SVG component grid showing where each pattern/feature plugs in with clean snapped arrows. |
| **F7** | **Slide 6 — Live Diff / Comparison Explorer** | Switch between options/patterns to highlight **only what CHANGES vs. what stays the SAME**. |
| **F8** | **Slide 7 — Dynamic Step-by-Step Simulator (`Auto-Play`)** | Pick a trigger/scenario → step through every stage interactively and watch the architecture evolve (`Simple → Production`). |

### Mandatory Technical & UX Bar (Every Deck)
- **Single self-contained HTML file:** Pure inline CSS/JS/SVG — **`0` `<img>` tags**, **`0` external `http(s)://` CDN links** (works 100% offline).
- **Zero-scroll `16:9` viewport:** Fits cleanly inside **`1406×791`** with `0` overflow, `0` clipping, and `0` console errors.
- **Dual navigation:** Big bottom guided bar (`← PREV` · clickable numbered dots · `SLIDE X / N` · bold glowing `NEXT →` + keyboard `←`/`→`/`F`) **plus** compact top-bar jump buttons and optional deep-dive views.
- **Verification before delivery:** Syntax check (`node --check`) + live browser screenshot QA confirming zero clipping/overlap.

---

## Legacy Google Slides Reference (Older Decks Only)

> **Status (Legacy):** Reference only for existing Google Slides decks.  
> **Replaces:** Old per-section slide decks (9 separate decks per note).  
> **Official Policy:** **ONE Master Storyboard Google Slides deck per note**, paired with the **9-Section Story Format** note (`documentation/note-gold-standard.md`). A reader who opens **only the slides** must master the whole topic without needing to open the Google Doc.

---

## 1. Official Reference Sample Deck

- **Title:** `ACID Transactions - MASTER STORYBOARD (43 Slides)`
- **Google Slides ID:** `1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs`
- **Present URL:** https://docs.google.com/presentation/d/1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs/present
- **Paired Google Doc Note:** `1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI`
- **Shared Opener & Jump-Button Module:** [`engine/scripts/gdocs_notes/slides/universal_opener.py`](../engine/scripts/gdocs_notes/slides/universal_opener.py)
- **Shared Static Step Frames (Zero GIFs):** `engine/scripts/gdocs_notes/slides/assets/relation_steps/step_01.png`–`step_10.png`

---

## 2. Canonical Zero-GIF 43-Slide Blueprint (Unlimited Slides Allowed)

There is **no fixed cap** on total slide count — **zero `.gif` files allowed**. Every animation opens with an **`"Animation for this concept"`** intro slide featuring **clickable per-slide jump buttons**, and runs **one crisp 2× SVG → PNG static frame per slide** with a clickable step-jump bar beneath every frame.

| Slide(s) | Nav Label | Scope | Purpose |
|---|---|---|---|
| **1** | `1 · Concept` | Universal *(Neutral)* | Clean Science of Backend 2×3 overview (`DATA: MOVE · REST · DECIDE` / `SYSTEM: BUILD · RUN · WATCH`). Zero active markings. |
| **2** | `2 · List` | Universal *(Neutral)* | Complete **Exhaustive List** covering all 314 topics with **bold pillar-colored sub-category labels**. Zero active markings. |
| **3** | `Relation` | Universal *(Neutral)* | **`Animation for this concept`** intro slide — explicitly labeled **`Example for Request–Response Communication Pattern`** — with **10 clickable jump buttons** (`STEPS 1–5`, `STEPS 6–10`). |
| **4–13** | `Relation` | Universal *(Neutral)* | **10 static PNG flipbook slides** (`Step 1/10` → `Step 10/10`, labeled **`Example for Request–Response Communication Pattern`**) + **11-button step-jump bar** (`⌂ Intro` + `1–10`). *(All 8 communication patterns are showcased in the `Science of Backend Engineering` deck.)* |
| **14** | `1-Line` | Topic-Specific | **`The One Rule to Remember`** — one unforgettable anchor sentence + plain-English breakdown + **Name Origins (etymology: *why* each word is named that way)** + **inline shorthand glossary** (`TX = Transaction`, `txid = Transaction ID`, etc.). |
| **15** | `Tech` | Topic-Specific | **`Protocols, Styles & Tools Behind This Pattern` (Rule 138)** — 2×3 visual card grid separating **`Pattern → Protocol → Style → Tool`** and defining every protocol, acronym, or tool referenced in the note/animation *before* the moving diagram begins (plus **`Do Not Confuse`** warning for collisions like `REST` API style vs. `REST` Data-at-Rest pillar). |
| **15** | `ACID Lab` | Topic-Specific | **`Animation for this concept`** intro slide for the practical lab, with a **16-button grouped grid** (`A1–A4`, `C1–C4`, `I1–I4`, `D1–D4`). |
| **16–31** | `ACID Lab` | Topic-Specific | **16 compact 3-zone practical frames** (`Real SQL/Code Terminal` \| `Live DB Cylinder + Columns` \| `Engine Internals, Error Codes & 3 AM Gotchas`) + **17-button color-coded step-jump bar** (`⌂ Intro` + `A1–D4`). |
| **32** | `Active` | Topic-Specific | Spotlight cards explaining **which pillar(s) are active and why** + calm cards for supporting pillars + **Rule of Thumb** bar. |
| **33** | `Vs` | Topic-Specific | Side-by-side **Before vs. After** contrast: Red **`WITHOUT <Topic>`** vs. Green **`WITH <Topic>`**. |
| **34** | `Comic` | Topic-Specific | Custom 4-panel flat-vector cartoon story (tightly auto-cropped per Rule 116) + Core Idea banner. |
| **35** | `Seat 12A` | Topic-Specific | **`Animation for this concept`** intro slide for the mechanism walkthrough with **5 clickable jump buttons**. |
| **36–40** | `Seat 12A` | Topic-Specific | **5 static PNG flipbook slides** (`Step 1/5` → `Step 5/5`) + **6-button step-jump bar** (`⌂ Intro` + `1–5`). |
| **41** | `Quiz` | Topic-Specific | Active-recall interview/production scenario with A/B/C/D options + clickable prompt box jumping to the Answer slide. |
| **42** | `Answer` | Topic-Specific | Same-position flipbook reveal highlighting the right option in green + crisp **WHY** and **FIX**. |
| **43** | `Cheat` | Topic-Specific | Standalone one-glance summary: core terms, `If X → Pick Y`, failure/3 AM traps, and 2×3 compass recap. |

---

## 3. Mandatory Quality, Rendering & Hygiene Rules

1. **Reusable Opener & Jump-Button Module (`universal_opener.py`):** Always import `build_universal_slides()`, `add_top_bar()`, `add_nav_bar()`, `add_step_strip()`, **`add_animation_intro_slide()`**, **`add_intro_jump_buttons()`**, and **`add_step_jump_bar()`** from `engine/scripts/gdocs_notes/slides/universal_opener.py`.
2. **Standalone Zero-Doc-Needed Practicality:** Every deck must teach real runnable SQL/code, exact table/memory states, real error codes (`SQLSTATE 23514`, `40001`), and engine internals accurate to the target engine (e.g., PostgreSQL `seats · 8 KB` heap pages, not MySQL `.ibd`).
3. **Name Origins & Inline Shorthand Definitions:** Explain *why* each core term has its exact name (`atomos`, `consistere`, `isola`, `durare`, etc.) on the `1-Line` slide, and define every shorthand inline on first use (e.g., `TX = Transaction`, `TX #42 = Transaction #42`).
4. **No Index Prefixes on Terms:** Never attach outline serial numbers (like `0.13`) to topic names inside slides, titles, callouts, or animations.
5. **Zero GIFs — 2× High-DPI SVG → PNG Flipbooks Only:** Render every animation step as pure SVG via **Playwright (`device_scale_factor=2`)** — never embed `.gif` files inside PowerPoint or Google Slides.
6. **Clickable Buttons Everywhere:**
   - Bottom nav bar on every slide (`◄ Prev`, section jumps with active section highlighted yellow, **`Note ↗`** back to the Google Doc, `Next ►`).
   - Individual per-slide jump buttons inside **every** `"Animation for this concept"` intro slide and step bar beneath **every** step frame (`⌂ Intro` + one button per slide, current slide highlighted yellow).
7. **Inside the Google Doc Note & Master Sheet:** Embed **ONE** center-aligned preview thumbnail of Slide 1 and **ONE** center-aligned clickable `▶ Open Interactive Master Storyboard (...) ↗` link directly beneath the note's top banner. Keep slide count labels synced on the **Master Sheet** (`Dashboard` + Pillar tab `Slides Link`).
8. **In-Place Updates & Two-Stage Visual QA:**
   - Update existing Google Slides decks **in-place** via `gdrive mutate update` using the owner account (`AGY_ACCOUNT=...`) to preserve Drive ID, links, and `watch_sheet_drive_sync.py` tracking.
   - Visually inspect **raw PNG frames** *before* building and **live Google Slides thumbnails** (`gslides readonly export-thumbnail`) *after* uploading.
   - Run `check_deck.ps1` (**`overflows: 0`**) and pass `watch_rules_gate.py check DECK.pptx --type deck`.
9. **Cloud-Only (Zero Local `.pptx` Files):** Immediately after uploading to Google Slides and verifying the Drive ID, **delete the temporary local `.pptx` file**. Never keep generated `.pptx` files on disk.


---

## Rule 152 Update (2026-12-29): Multi-Scene Pure Cartoon Movie Section

Every Master Storyboard replaces the single static `Comic` slide (old Slide 27) with a **10-Scene Pure Cartoon Movie (Slides 27–36, total `39+` slides — dynamically expandable)**:
- **Top-nav button:** `Movie` (jumps to Scene 1)
- **Bottom jump bar:** `S1` .. `S10` direct jump pills
- **Storytelling:** Consistent characters (**Alex** & **Maya**) holding real devices + topic-specific cartoon helpers + crisp plain-English bottom subtitle ribbon
- **Rendering (Rule 147):** Tier 1 Nano Banana (`image-generator`) primary → Tier 3 Playwright Layered Vector Cartoon Scenes (`2560×1440` PNG) guaranteed fallback
- **Gold Standard Deck:** `0.13 WebRTC` (`1DqboO1IOz7g4DGkbBVUS351FxvTYfmfPQTSszcupflo`, 39 slides)
