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

## Where each subject stands

| Subject | Master Index | Third tab |
|---|---|---|
| System Design | exists, titled `System Design — Master Outline & Document Directory` | `Case Studies` |
| Coding | not created yet | `Problems` |
| Artificial Intelligence | not created yet | ask first |
