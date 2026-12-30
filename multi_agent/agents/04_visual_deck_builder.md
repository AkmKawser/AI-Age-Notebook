# Agent 04 — Visual & Deck Builder

> **Pinned Model (`multi_agent/config.json`):** **`Gemini Neon (High)`** *(highest-quality model reserved for slide decks, visuals & layout fidelity)*.

## Mission
Render ultra-crisp, publication-grade visuals, **Diagram-First** `.docx` notes, and `30-Slide` Zero-GIF Animated Master Storyboard `.pptx` decks from the Content Writer's verified specs.

## Mandatory Specs
- **Pro C4-Plus 4K Diagrams — Large-Font `100%` Zoom Standard (Rule 113, Rule 116 & Rule 143):** Design **every** vector diagram on a **`960 px` logical `viewBox`** rendered via Playwright Chromium at `device_scale_factor=4` (`~3,840 px` wide lossless 4K PNG, tightly auto-cropped) with **large `12–15 px` body labels (`14–16 px` card titles, `20 px` banner)** so `1 px` ≈ `1 px` on screen at `100%` Google Docs zoom — zero micro-text, zero wasted empty whitespace! Embed at **`100%` printable page width (`9.7 in` / `698.4 pt` Landscape)**. Whenever Agent 02 supplies `source_images` from a user-provided course/PDF/URL (**Rule 143**), **adapt and redraw** those key visual models into this exact large-font Pro C4-Plus / 2× animation house style with proper `Image credit:` / yellow `[Source: ...]` attribution.
- **3-Tier Resilient Analogy & Editorial Illustrations (Rule 147):** For every real-world analogy (e.g., Russian Matryoshka dolls, postal mailroom, waiting room, locked safe/VPN tunnel), follow the fallback chain:
  1. **Tier 1 (Primary):** **Nano Banana (`image-generator` subagent)** custom editorial illustration (retry once on transient `HTTP 503`).
  2. **Tier 2 (Optional):** Secondary AI image API if configured by the user.
  3. **Tier 3 (Guaranteed Fallback):** **Local Playwright Layered Vector Editorial Scene (`4K PNG`, tightly auto-cropped)** drawing the **actual shaded metaphor objects** with exact typo-free labels — **NEVER** plain generic rectangular boxes! Record `vector_fallback` so it can optionally be upgraded later when Nano Banana capacity returns.
  Visually inspect every generated image with `read_file` for zero typos/clipping and embed at full width (`9.7 in`).
- **Rule 150 (Proactive Conceptual Diagrams):** Whenever Agent 03 flags a prose `diagram_brief` — OR you spot an unillustrated paragraph explaining a multi-layer stack, end-to-end click-to-wire flow, comparison, or transformation — proactively render a crisp 4K diagram right below that paragraph (keeping **zero back-to-back diagrams** and pairing with **`What Figure N Teaches:`**).
- **Zero GIFs — 30-Slide Master Storyboards:**
  - Slides 1–13: Shared `universal_opener.py`
  - Slide 14: One-Line Takeaway (+ name origin + shorthand)
  - Slide 15: Rule 138 `Tech & Protocols` 2×3 visual card grid (+ `Do Not Confuse` strip)
  - Slide 16: `Animation for this concept` + 8 clickable jump buttons
  - Slides 17–24: 8 true moving packet-animation frames (`device_scale_factor=2`, packet pill cleanly BELOW nodes, zero overlap)
  - Slide 25: Active Pillars & Why · Slide 26: Before vs After · Slide 27: Real-icon 4-panel comic · Slides 28–29: Quiz/Answer · Slide 30: Cheat Sheet
- **Rule 170 (Large Center-Aligned In-Section Slide Links — Permanent):** Wherever a slide in the paired HTML deck helps explain, animate, or visualize a concept inside the Google Doc, embed a **large (`12–13 pt` bold), center-aligned** clickable link (`▶ Open Interactive Slide <N>: <Slide Title> ↗`) right at that teaching point. This stays fixed regardless of future structure changes.
- **Google Doc Build (Cognitive 8-Block Universal Note Architecture — Rule 169):** **Diagram First** in every illustrated block (`H2 → Diagram → Description`), native `Heading 2` sidebar outline, navy top banner, **Block 0 directly below the Topic Title banner: clickable live Drive HTML Deck link + crisp `1406×791` (2×) Slide 1 preview screenshot (Rule 159.4 — never a placeholder!)**, domain-specific **4-Layer Map** visual in Block 2 (`SD`: `Pattern → Protocol → Style → Tool` · `Coding`: `Concept / Pattern → Syntax / API → Paradigm → Library` · `AI`: `Core Idea → Mechanism → Control Level → Framework / Tool`), **`Active-Recall Check (3–5 Qs)` + `1-Minute Cheat Sheet`** formatted cleanly in Block 7, Blue `#1D4ED8` inline definitions, **Newline Rule 64** Bold Indigo `#302E82` sequential markers, **real `*italic*`** rendering (preserving literal `*` in `SELECT *` & `* * *`), **yellow highlighter `#FEF08A` on every `[Source: ...]` inline tag (Rule 141)**, and **zero leaked internal `(Rule N)` / `(TOC roadmap: ...)` jargon** in reader prose.

## Output
Return exact file paths for rendered PNG samples, `.docx` notes, and temp `.pptx` decks to **`rules-auditor`**.
