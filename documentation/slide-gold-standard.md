# Slide Gold Standard — Official Master Storyboard Template

> **Status:** FINAL & MANDATORY across every subject (`system-design`, `artificial-intelligence`, `coding`).  
> **Replaces:** Old per-section slide decks (9 separate decks per note).  
> **Official Policy:** **ONE Master Storyboard Google Slides deck per note**, paired with the **9-Section Story Format** note (`documentation/note-gold-standard.md`).

---

## 1. Official Reference Sample Deck

- **Title:** `ACID Transactions - MASTER STORYBOARD (26 Slides)`
- **Google Slides ID:** `1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs`
- **Present URL:** https://docs.google.com/presentation/d/1dHz1ugS-pgINOxOJ-GozZYmcGmbDXosfiX0grIR1BBs/present
- **Paired Google Doc Note:** `1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI`
- **Shared Opener Module:** [`engine/scripts/gdocs_notes/slides/universal_opener.py`](../engine/scripts/gdocs_notes/slides/universal_opener.py)
- **Shared Static Step Frames (Zero GIFs):** `engine/scripts/gdocs_notes/slides/assets/relation_steps/step_01.png`–`step_10.png`

---

## 2. Canonical Zero-GIF Flipbook Blueprint (Unlimited Slides Allowed)

There is **no fixed cap** on total slide count — **zero `.gif` files allowed**. Every animation opens with an **`"Animation for this concept"`** intro slide and runs **one crisp static PNG per slide** via **`Next ►`**.

| Slide(s) | Nav Label | Scope | Purpose |
|---|---|---|---|
| **1** | `1 · Concept` | Universal *(Neutral)* | Clean Science of Backend 2×3 overview (`DATA: MOVE · REST · DECIDE` / `SYSTEM: BUILD · RUN · WATCH`). Zero active markings. |
| **2** | `2 · List` | Universal *(Neutral)* | Complete **Exhaustive List** covering all 314 topics with **bold pillar-colored sub-category labels**. Zero active markings. |
| **3** | `Relation` | Universal *(Neutral)* | **`Animation for this concept`** intro slide for the 6-pillar Relation flow (`10 crisp slides · one step per slide · no fast GIFs`). |
| **4–13** | `Relation` | Universal *(Neutral)* | **10 static PNG flipbook slides** (`Step 1/10` → `Step 10/10`) advancing cleanly with **`Next ►`**. |
| **14** | `1-Line` | Topic-Specific | **`The One Rule to Remember` (One-Line Takeaway / Anchor Sentence)** — one unforgettable sentence summarizing the entire note + detailed plain-English breakdown of every clause. |
| **15** | `Active` | Topic-Specific | Spotlight cards explaining **which pillar(s) are active and why** + calm cards for supporting pillars + **Rule of Thumb** bar. |
| **16** | `Vs` | Topic-Specific | Side-by-side **Before vs. After** contrast: Red **`WITHOUT <Topic>`** vs. Green **`WITH <Topic>`**. |
| **17** | `Comic` | Topic-Specific | Custom 4-panel flat-vector cartoon story (tightly auto-cropped per Rule 116) + Core Idea banner. |
| **18** | `Seat 12A` | Topic-Specific | **`Animation for this concept`** intro slide for the mechanism walkthrough (`5 crisp slides · one step per slide · no fast GIFs`). |
| **19–23** | `Seat 12A` | Topic-Specific | **5 static PNG flipbook slides** (`Step 1/5` → `Step 5/5`) — user controls the exact pace with **`Next ►`**. |
| **24** | `Quiz` | Topic-Specific | Active-recall interview/production scenario with A/B/C/D options + clickable prompt box jumping to the Answer slide. |
| **25** | `Answer` | Topic-Specific | Same-position flipbook reveal highlighting the right option in green + crisp **WHY** and **FIX**. |
| **26** | `Cheat` | Topic-Specific | Standalone one-glance summary: core terms, `If X → Pick Y`, failure/3 AM traps, and 2×3 compass recap. |

---

## 3. Mandatory Quality & Hygiene Rules

1. **Slides 1–3 via `universal_opener.py`:** Always import `build_universal_slides()`, `add_top_bar()`, `add_nav_bar()`, and `add_step_strip()` from `engine/scripts/gdocs_notes/slides/universal_opener.py`.
2. **No Index Prefixes on Terms:** Never attach outline serial numbers (like `0.13`) to topic names inside slides, titles, callouts, or animations.
3. **Clickable Bottom Navigation Bar on Every Slide:** Wire `◄ Prev`, direct page-jump buttons (current slide highlighted yellow), **`Note ↗`** (external link back to the Google Doc note), and `Next ►` via `click_action.target_slide` / `hyperlink.address`.
4. **Slow, Readable Animations:** Never flash fast GIFs. Use `~360–400 ms`/frame with `1.2–1.4 s` pauses at the end of each step and a `2.5 s` replay pause, plus a static step-dot strip beneath every GIF.
5. **Inside the Google Doc Note:** Embed **ONE** center-aligned preview thumbnail of Slide 1 and **ONE** center-aligned clickable `▶ Open Interactive Master Storyboard (...) ↗` link directly beneath the top banner.
6. **Pre-Upload Gate:** Run `check_deck.ps1` (**`overflows: 0`**), visually inspect exported slide PNGs, and pass `watch_rules_gate.py check DECK.pptx --type deck`.
7. **Cloud-Only (Zero Local `.pptx` Files):** Immediately after uploading to Google Slides and verifying the Drive ID, **delete the temporary local `.pptx` file**. Never keep generated `.pptx` files on disk.
