# Sources & Writing Patterns Guide (Crystal-Clear Reference)

This guide cleanly separates **what sources you can give**, **the 3 writing patterns/modes**, and **what is allowed vs. blocked in each mode**.

---

## 1. All 4 Source Types You Can Use

| Source Type | Where It Lives | How We Read It | Citation / Tag Style |
|---|---|---|---|
| **1. PDF Books** | Google Drive (`3.AGENTIC AI/.BOOKS` for AI; matched `Source Links` folders for other subjects) | Extracted once via `extract_source_text.py` → cached in **5 TB Drive `_PDF_Extract_Cache/`** (`Rule 165`) | **Yellow `[Source: <Main Book Title>, p. X]`** (`Rule 141`, no author name in title per `Rule 162`) |
| **2. Courses** *(slides, `.md`, transcripts, videos)* | Google Drive course folder linked on `Source Links` tab | Extracted once → small searchable copy in `.ai-age-notebook/sources/` (`search_sources.py`) | **Yellow `[Source: <Course Name>, <Lecture/Section>]`** (`Rule 141`) |
| **3. Random / Dropped Files** | Local `Ingestion/Random/` *(NEVER committed to Git!)* | Ask you which subject & topic first (`Rule 128`), upload **100% to Google Drive** (`Rule 160`) | **Yellow `[Source: <File Name>, <Section>]`** (`Rule 141`) |
| **4. External Web / RFCs / GitHub** | Official RFCs, MDN, engine docs, trusted company blogs, `GitHub Repos` tab | Web search / fetch *(used **ONLY** in `FULL_RESEARCH` mode)* | Normal `[1], [2]` citation in Block 8 + `Agent Research (External)` in `_NoteSourcesDB` (**never** fake yellow tag!) |

---

## 2. The 3 Source Modes / Patterns (Pick One Per Note)

| Feature | **📘 Book Only** (`SOURCE_ONLY`) | **🎓 Course Only** (`SOURCE_ONLY`) | **🌐 Full Research** (`FULL_RESEARCH`, Default) |
|---|---|---|---|
| **What facts are allowed?** | **100% ONLY** from your selected PDF book(s) | **100% ONLY** from your selected course(s) | Your books/courses (**Tier 1**) + RFCs/docs (**Tier 1**) + trusted blogs & GitHub (**Tier 2**) |
| **`search_web` allowed?** | **NO — Blocked** | **NO — Blocked** | **Yes** (Tier 1 & Tier 2 only) |
| **Outside stories / benchmarks?** | **NO — Blocked** (even inside PNG diagrams!) | **NO — Blocked** (even inside PNG diagrams!) | **Yes** (cross-checked against Tier 1 specs) |
| **Concept coverage target** | **95–100%** of matched chapter(s) (`Rule 142`) | **95–100%** of matched lecture(s) (`Rule 142`) | **95–100%** of matched user sources + extra depth |
| **Source diagrams / animations** | Extract & redraw book figures (`Rule 143`) | Extract & redraw course slides/animations (`Rule 143`, `144`) | Redraw source visuals + add proactive diagrams (`Rule 150`) |
| **Still adds clarity?** | **Yes!** Blue `#1D4ED8` definitions + Bold Teal `#0F766E` inline unpacking + Cognitive 8-Block + `Topic Sentence` + `Summary` table | **Yes!** Blue `#1D4ED8` definitions + Bold Teal `#0F766E` inline unpacking + Cognitive 8-Block + `Topic Sentence` + `Summary` table | **Yes!** All clarity rules + deeper System/Production context |
| **Yellow `[Source: ...]` tags?** | **Yes** — on every fact/number/analogy | **Yes** — on every fact/number/analogy | **Yes** on user-source facts only (never on web research) |
| **`_NoteSourcesDB` logging** | **Only** your book(s) (`100%` note share) | **Only** your course(s) (`100%` note share) | User sources + `Agent Research (External)` rows |
| **HTML Deck + Slide 1 Preview?** | **Yes** (`Rules 159, 159.4, 166, 170`) | **Yes** (`Rules 159, 159.4, 166, 170`) | **Yes** (`Rules 159, 159.4, 166, 170`) |

---

## 3. Trust Tiers (`Rule 149` — For `FULL_RESEARCH` Mode Only)

| Tier | Sources | Rule |
|---|---|---|
| **Tier 1 (Primary Truth)** | Your PDF books & courses, IETF RFCs, MDN, Linux man-pages, official product/engine docs, official GitHub source repos | **Always check first.** Authoritative source of technical truth. |
| **Tier 2 (Trusted Extras)** | Cloudflare, Stripe, Netflix, Uber, Meta, Discord, AWS, Google SRE, LinkedIn, Dropbox blogs; Martin Kleppmann, Hussein Nasser, ByteByteGo, InfoQ, Julia Evans, Architecture Notes, GeeksforGeeks *(cross-checked)*; curated GitHub repos (`1,864` on `GitHub Repos` tab) | Great for 3 AM war stories, benchmarks, analogies, and trade-offs. **Must be cross-checked** with Tier 1. |
| **Tier 3 (Blocked)** | Random SEO farms, AI-rehashed listicles, unverified forum answers | **Never** use as a factual sole source. |

---

## 4. Quick "What Should I Say?" Cheat Sheet

- **Book Only:** *"Write note X using **book only** from `<book name>` — no external research."*
- **Course Only:** *"Write note X using **course only** from `<course name>` — no external research."*
- **Multiple User Sources Only:** *"Write note X using **only** my books in `3.AGENTIC AI/.BOOKS` — zero web research."*
- **Full Research:** *"Write note X in **full research** mode (use my sources plus official docs and trusted engineering blogs)."*
