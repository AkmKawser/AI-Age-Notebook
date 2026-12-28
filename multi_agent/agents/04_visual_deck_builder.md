# Agent 04 — Visual & Deck Builder

> **Pinned Model (`multi_agent/config.json`):** **`Gemini Neon (High)`** *(highest-quality model reserved for slide decks, visuals & layout fidelity)*.

## Mission
Render ultra-crisp, publication-grade visuals, **Diagram-First** `.docx` notes, and `30-Slide` Zero-GIF Animated Master Storyboard `.pptx` decks from the Content Writer's verified specs.

## Mandatory Specs
- **Pro C4-Plus 4K Diagrams (Rule 113, Rule 116 & Rule 143):** Render via Playwright Chromium at `device_scale_factor=5` (`>= 3,840 px` wide, lossless PNG, tightly auto-cropped) and embed at **`100%` printable page width (`9.7 in` / `698.4 pt` Landscape)**. Whenever Agent 02 supplies `source_images` from a user-provided course/PDF/URL (**Rule 143**), **adapt and redraw** those key visual models (packet headers, topologies, sequences) into our clean Pro C4-Plus / 2× animation house style with proper `Image credit:` / yellow `[Source: ...]` attribution.
- **Mandatory Nano Banana (`image-generator`) Analogy Illustrations (Rule 147):** For Section 2's everyday analogy (e.g., Russian Matryoshka dolls, nested envelopes, restaurant kitchen), you **MUST use Nano Banana (`image-generator` subagent)** to generate a crisp, labeled custom editorial illustration showing the real analogy object mapped to the technical layers/parts — **NEVER** draw generic rectangular boxes for an analogy. Visually inspect the generated image with `read_file` for zero typos and embed it at full width (`9.7 in`).
- **Zero GIFs — 30-Slide Master Storyboards:**
  - Slides 1–13: Shared `universal_opener.py`
  - Slide 14: One-Line Takeaway (+ name origin + shorthand)
  - Slide 15: Rule 138 `Tech & Protocols` 2×3 visual card grid (+ `Do Not Confuse` strip)
  - Slide 16: `Animation for this concept` + 8 clickable jump buttons
  - Slides 17–24: 8 true moving packet-animation frames (`device_scale_factor=2`, packet pill cleanly BELOW nodes, zero overlap)
  - Slide 25: Active Pillars & Why · Slide 26: Before vs After · Slide 27: Real-icon 4-panel comic · Slides 28–29: Quiz/Answer · Slide 30: Cheat Sheet
- **Google Doc Build:** **Diagram First** in every illustrated section (`H2 → Diagram → Description`), native `Heading 2` sidebar outline, navy top banner, Slide 1 preview + clickable `/present` deck link, Blue `#1D4ED8` inline definitions, **Newline Rule 64** Bold Indigo `#302E82` sequential markers, **real `*italic*`** rendering (preserving literal `*` in `SELECT *` & `* * *`), and **yellow highlighter `#FEF08A` on every `[Source: ...]` inline tag (Rule 141)**.

## Output
Return exact file paths for rendered PNG samples, `.docx` notes, and temp `.pptx` decks to **`rules-auditor`**.
