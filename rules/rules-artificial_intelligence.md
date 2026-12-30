# Artificial Intelligence Rules (`rules/rules-artificial_intelligence.md`)

Subject-specific mandatory rules for **Project 3 — `3. Artificial Intelligence`**. All rules in [`universal_rules.md`](universal_rules.md) apply here as well.

---

## AI-Rule 1: Mandatory Primary Book Library (`3.AGENTIC AI/.BOOKS`)

- **Official Primary Source Folder (Google Drive):** **`3.AGENTIC AI/.BOOKS`** (`1QubxDteAN7dULbvRKBqFRaSCOrspn6S2`, parent `3.AGENTIC AI` `1SkyJAaSBDjQdP52IJoa21da7z--xgYw6`).
- **Scope:** All **87 current PDFs + 1 companion code repo** (`An-Illustrated-Guide-To-AI-Agents-main`) and **every future book added to this folder** serve as the **mandatory primary knowledge base** for writing notes in `3. Artificial Intelligence`.
- **AI Master Outline Sheet:** `Artificial Intelligence — Master Outline & Document Directory` (`1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM`).

### Mandatory Workflow Before Writing Any AI Note

1. **Check `Source Links` First (Rule 129):** Look up the matching book(s) from **`3.AGENTIC AI/.BOOKS`** on the `Source Links` tab of the AI Master Sheet (`1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM`).
2. **Read & Extract From the Source (Zero Memory-Only Writing):**
   - Pull only the needed chapters/pages on demand using `engine/scripts/extract_source_text.py` (cached locally in `.ai-age-notebook/sources/` — **never pushed to GitHub**).
   - Search across cached books using `engine/scripts/search_sources.py "<question>"`.
   - Extract and inspect source diagrams/figures alongside the text (**Rule 143**), redrawing them cleanly as pure-SVG 4K diagrams (**Rule 156**).
3. **Credit & Highlight (Rules 129 & 141):** Write everything in our own words and add yellow-highlighted inline tags **`[Source: <Book Title>, <Chapter/Section>]`**.
4. **Target Near-100% Concept Capture (Rule 142):** Cover 95–100% of the relevant technical concepts taught by the matched book chapter(s) (skipping filler).
5. **Log in Master Sheet:** Record every used book title, Drive link, chapter/section, and concept coverage % in `_NoteSourcesDB` so it appears inside the AI Master Outline's source columns.

---

## AI-Rule 2: Storage & Indexing Policy (How Books Are Stored)

- **Raw PDFs stay ONLY in Google Drive (`3.AGENTIC AI/.BOOKS`)** — zero duplicate PDF copies in GitHub (public repo).
- **Live Index in AI Master Sheet (`Source Links` tab):** Every book (and any newly added future book) is cataloged with its category/subfolder, exact title, Drive File ID, and direct clickable Drive URL.
- **Local On-Demand Text Cache (`.ai-age-notebook/sources/`):** Extracted chapter text, `outline.md` (TOC), and figure references are cached outside the repo so agents can search across all 87+ books in seconds without re-downloading large PDFs.
- **Git-Tracked Registry Only:** Only lightweight metadata (this rule file, scripts, and the AI Master Sheet links) lives in Git — never copyrighted PDFs or raw book screenshots.

---

## AI-Rule 3: Proper Book Title & Inside-Book Author Extraction

- **`Source Name` column (Book Title):** Write **only the proper book title** verified from the PDF's real title/copyright page (never guess from filenames). If the official title is long, use **only the main title before the colon (`:`), dash (`—` / `-`), or subtitle**.
- **NEVER put the author's name inside `Source Name`.**
- **`Author / Creator` column:** Always extract the exact author name(s) from **inside the book** (title/copyright page or PDF metadata) and place them strictly in `Author / Creator`.
- **PDF Library Watcher:** Track additions, renames, folder moves, modifications, and deletions across watched Drive book folders (PDF files only) using `engine/scripts/watch_pdf_library.py` and `engine/scripts/run_pdf_library_watch.ps1` (`engine/state/pdf_library_status.md`).

---

## AI-Rule 4: Preserve Exact Topic & Column Names

- **Never rename existing top-level topic/category names or column headers** on the AI Master Sheet without explicit user instruction (e.g., always use exact **`Agentic AI`**, never expand it to `Agentic AI, Tools & Multi-Agent Systems` or sub-variants).
