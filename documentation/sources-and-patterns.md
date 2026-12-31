# Sources & Writing Patterns Guide (Combinable Source Builder)

Mix and match **any combination** of these **5 source toggles** for every note. You can use a **single source** (`Book Only`, `Course Only`) **or combine multiple sources** (`Book + Course`, `Book + Web/RFCs`, or `All + Model's Own Reasoning`).

---

## 1. All 5 Source Building Blocks (Toggle Any Combination)

| # | Source Block | Where It Lives | How It's Tagged Inside the Note | Key Rule |
|---|---|---|---|---|
| **1** | **📘 PDF Books** | Google Drive (`3.AGENTIC AI/.BOOKS` for AI; `Source Links` for others) | **Yellow `[Source: <Main Title>, p. X]`** (`Rule 141`) | Main title only (`Rule 162`), cached in 5 TB Drive `_PDF_Extract_Cache/` (`Rule 165`) |
| **2** | **🎓 Courses** | Google Drive course folders linked on `Source Links` | **Yellow `[Source: <Course Name>, <Lecture>]`** (`Rule 141`) | Extract text + slides/visuals (`Rule 143`), recreate animations (`Rule 144`) |
| **3** | **📎 Random / Dropped Files** | Local `Ingestion/Random/` *(NEVER in Git)* | **Yellow `[Source: <File Name>, <Section>]`** (`Rule 141`) | Ask subject/topic first (`Rule 128`), upload 100% to Drive (`Rule 160`) |
| **4** | **🌐 External Web / RFCs / GitHub** | Official RFCs, MDN, docs (`Tier 1`) + trusted blogs & GitHub (`Tier 2`) | Normal **`[1], [2]`** citation + `Agent Research (External)` in `_NoteSourcesDB` | **Never** fake a yellow tag on web research; cross-check Tier 2 against Tier 1 (`Rule 149`) |
| **5** | **🧠 Model's Own Reasoning** | AI synthesis, intuition, analogies, edge-case checks, connecting ideas | Plain/un-tagged explanatory prose *(never given a fake `[Source: ...]` tag!)* | Great for clarity, analogies, and worked examples — **must not contradict Tier 1 facts** |

---

## 2. Popular Preset Combinations

| Preset Button | Active Blocks | Mode Type | When to Use |
|---|---|---|---|
| **📘 Book Only** | `PDF Books` | Closed-Book (`SOURCE_ONLY`) | Studying strictly from one or more PDF textbooks — zero web, zero outside facts |
| **🎓 Course Only** | `Courses` | Closed-Course (`SOURCE_ONLY`) | Capturing 95–100% of one instructor's course faithfully |
| **📚 Book + Course Only** | `PDF Books + Courses` | Closed-Library (`SOURCE_ONLY`) | Merging your owned books & courses with zero outside web noise |
| **🌐 Full Research** | `Books + Courses + Web/RFCs` | Research (`FULL_RESEARCH`) | Complete fact-checked textbook grounded in official specs & company blogs |
| **🚀 Full + Reasoning** | `All 5 ON (incl. Model Reasoning)` | Full Mastery (Default Best) | Deepest zero-to-senior note with analogies, edge-case checks, and synthesized connections |

---

## 3. Trust Tiers (Applies Whenever `External Web / RFCs / GitHub` Is ON)

| Tier | Sources | Rule |
|---|---|---|
| **Tier 1 (Primary Truth)** | Your PDF books & courses, IETF RFCs, MDN, Linux man-pages, official docs & official GitHub repos | Always check first. Authoritative technical truth. |
| **Tier 2 (Trusted Extras)** | Cloudflare, Stripe, Netflix, Uber, Meta, Discord, AWS, Google SRE, LinkedIn, Dropbox; Martin Kleppmann, Hussein Nasser, ByteByteGo, InfoQ, Julia Evans, Architecture Notes, GeeksforGeeks *(cross-checked)*; curated GitHub repos (`GitHub Repos` tab) | Production war stories, benchmarks, analogies, trade-offs. Cross-check with Tier 1. |
| **Tier 3 (Blocked)** | Random SEO farms, AI-rehashed listicles, unverified forum posts | **Never** use as a factual sole source. |

---

## 4. What Always Stays ON (Regardless of Combination)
- **Cognitive 8-Block** architecture (`Rule 169`) + **Block 0 HTML Deck link & 2× Slide 1 preview** (`Rule 159.4`)
- **Blue `#1D4ED8`** inline definitions (`Rule 83`) + **Bold Indigo `#302E82`** newline markers (`Rule 64`) + **Bold Teal `#0F766E`** inline unpacking (`Rule 37`)
- **Large center-aligned in-section Slide links** (`Rule 170`) + **same-turn `_NoteSourcesDB`** (`Rule 167`)
