# Master Index: Master Outline & Document Directory

One Google Doc per subject. It is the single place that says what the subject covers, where each note is, which sources it uses, and which whole problems have been worked through.

Set by the user on 2026-12-25. The look of every tab is in [index-format.md](index-format.md).

## The three tabs

Every Master Index has these tabs, in this order.

| # | Tab | Objective | One row is |
|---|---|---|---|
| 1 | `Master Outline & Document Directory` | the master outline: every topic of the subject, with a link to its note and its status | one topic |
| 2 | `Source Links` | every course, book and other source, saved once, so it is never asked for twice | one source |
| 3 | `Case Studies` (System Design) or `Problems` (Coding) | every whole problem to design or solve, from your books and from the work done | one problem |

A case study is System Design's kind of problem. Coding calls the same tab `Problems`. For any other subject, ask which name to use before creating the tab.

```mermaid
flowchart LR
    MI["Master Index - Subject"] --> O["Master Outline & Document Directory<br/>topics and note links"]
    MI --> S["Source Links<br/>courses, books, files"]
    MI --> C["Case Studies / Problems<br/>whole problems and their status"]
    S -->|"read before writing"| N["Notes on Google Drive"]
    O -->|"links to"| N
    C -->|"links to"| N
```

## Tab 1: `Master Outline & Document Directory`

- At the top: the title banner, a short overview of what the document is, and the main Drive folders.
- One table: `#`, `Topic`, `Sub-Topic`, `Sub-Sub-Topic`, `Note Type`, `Status`, `Added On`, and `<Subject>?` (for example `System Design?`).
- It lists all topics. Notes are written only for topics marked `Yes`.
- A missing concept is added as a new row, without changing rows you wrote.

## Tab 2: `Source Links`

- One table: `Category`, `Course Name`, `Course URL`, `Course Location`.
- Courses, books and other sources all go here. A book or other source uses its title as the name.
- `Course Location` is the folder in your Drive, starting from `My Drive`. Never a share link, name or email address.

## Tab 3: `Case Studies` or `Problems`

- A count line: total, done, in progress, paused and planned.
- One table, each problem once, grouped by kind: `#`, `Rank` (the order to finish, 1 first), the name (`Case Study` or `Problem`), one column per book or source that covers it (chapter or number), `Status`, `Notes` (link), `Added On`.
- No separate overview file.
- One generic template per subject, linked from the tab. For System Design it is `Generic Template for System Design`, in its own folder of the same name inside `Case Studies` in Drive; its text is `engine/scripts/gdocs_notes/case_studies/generic-template.note`.
- The groups and source columns belong to the subject. For System Design they are in [index-format.md](index-format.md).

## Creating a new Master Index

When a Master Index is created for a subject, all of this happens in the same turn.

1. Look for it in the Drive folder `The Notebook` first. Never make a second one.
2. Create the Google Doc `Master Index - <Subject>`, in landscape.
3. Create the three tabs above, with their names.
4. Give each tab its title banner, explanation line and table with the header row, styled as in [index-format.md](index-format.md). The tables start empty; nothing is invented to fill them.
5. Put the doc's id in `index_doc_id` in `engine/subjects/<subject>.json`, and its local `.docx` path in `index_file`.
6. Save the local `.docx` copy under `topics/<subject>/`.

## The 3-Part Source Architecture (Master Outline Google Sheets)

Every standardized Master Outline Google Sheet separates **source storage**, **note citations**, and **live display** into three connected pieces. **Nothing is duplicated** — each piece has one distinct job:

| # | Component | Analogy | Objective | Stores Data? | One Row / Cell Is |
|---|---|---|---|---|---|
| 1 | **`Source Links` tab** | Library master shelf | Catalog *every* book, course, random PDF, or URL you own — even before any note uses it — so you never have to search for or re-share a source twice. | **Yes** | One owned source |
| 2 | **`_NoteSourcesDB` tab** | Citation index database | Backend lookup table mapping each written note to the exact source(s), chapter/section, clickable link, and `Coverage %` (Rule 142) it actually used. Key format: `<Note Title>\|<Ref #>`. | **Yes** | One `(Note, Ref #)` citation |
| 3 | **Teal Source Switcher** (`O:V` or `N:U` on Outline tabs) | Frontend viewer / dropdown | Live display inside the outline tab. Pick `1, 2, 3…` in `Ref # ▼` to inspect one cited source at a time on that note's row without adding dozens of columns. | **No** *(formulas only: `INDEX/MATCH` reading `_NoteSourcesDB`)* | Formula pulling 1 row from `_NoteSourcesDB` |

### Step-by-Step Source Workflow

1. **Register the raw source** in **`Source Links`** (for `3. Artificial Intelligence`, all books in `3.AGENTIC AI/.BOOKS` are registered here per `rules/rules-artificial_intelligence.md`; random files in `Ingestion/Random/` are uploaded to `<Category>/Random Sources/` on Drive per Rule 160).
2. **Write the note** from the matched source(s) (extract text via `engine/scripts/extract_source_text.py`, search via `search_sources.py`, add yellow `[Source: ...]` tags per Rule 141, target 95–100% concept capture per Rule 142).
3. **Log each citation** as a row in **`_NoteSourcesDB`** (`<Note Title>|<Ref #>`, source name, type, clickable URL, chapter/section, coverage %).
4. **View it live** in the Outline tab's **Teal Source Switcher** — switching `Ref # ▼` automatically updates `Source Name`, `Source Type`, `Source URL`, `Section / Chapter`, `Coverage %`, `What Was Used`, and `Course %` from `_NoteSourcesDB`.

### Live Sheet Status Across All Projects

| Project | Google Sheet | `Source Links` | `_NoteSourcesDB` | Teal Source Switcher |
|---|---|---|---|---|
| **2. Development (System Design)** | `System Design — Master Outline & Document Directory` (`1WRKi36BDtSlXAqlbvV6cUzS-TiaJQOXEUCNhyeh2BU0`) | ✅ Present | ✅ Present (active) | ✅ Wired on `1. Fundamentals`, `2. HLD`, `4. Projects` (`O:V`) |
| **3. Artificial Intelligence** | `Artificial Intelligence — Master Outline & Document Directory` (`1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM`) | ✅ Present *(ready to populate from `3.AGENTIC AI/.BOOKS`)* | ✅ Present *(empty until notes written)* | ✅ Headers present on `1. Core Outline` (`N:U`) |
| **1. Coding** | `Coding Index` (`1drcxwTwpe2IF1ylpRRL7zMqYxYcbZ4j2noWoiGbZPCQ`) | ❌ Missing | ❌ Missing | ❌ Missing |

*(Note: **Database** is a topic section inside `2. Development` → `1. Fundamentals`, not a separate Master Outline spreadsheet.)*

## Where each subject stands

| Subject | Master Index | Third tab |
|---|---|---|
| System Design | exists, titled `System Design — Master Outline & Document Directory` | `Case Studies` |
| Coding | not created yet | `Problems` |
| Artificial Intelligence | not created yet | ask first |
