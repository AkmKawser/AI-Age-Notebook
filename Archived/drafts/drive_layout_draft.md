# Google Drive layout check (approved; now Rule 127 in universal_rules.md, which is the version in force)

Checked against Drive on 2026-12-25 (read only). Account for every write: the one named in Rule 95.

## Layout

| Folder (inside `The Notebook`) | What goes directly inside |
|---|---|
| (the folder itself) | `Master Index - System Design` |
| `1. Fundamentals` | one folder per topic, for example `03. Networking` |
| a topic folder | `0.0 <Topic name> - Overview` and one folder per note |
| `2. HLD` | `0.0 HLD - Overview` and one folder per note |
| a note folder `<code> <Note name>` | the note (Google Doc, Landscape) and `Slides - <code> <Note name>` |
| `Slides - <code> <Note name>` | one deck per section: `<code> <Note name> - <NN> <section title>` |
| `3. Case Studies` | `0.0 Case Studies - Overview`, `Case Study Plan`, `Case Studies`, `Interview Questions`, `Shared` |
| `Case Studies` (inside `3. Case Studies`) | `Case Study N - <Name>`, all docs of one case study |
| `4. Real-World Projects` | `0.0 Real-World Projects - Overview` and `Project N - <Name>`, all docs of one project |
| `Source Links` (NEW) | the Drive copy of the source link list |

## Master Index names

Each subject has its own Master Index, named `Master Index - <Subject>`:

- `Master Index - System Design` (today: `System Design — Master Outline & Document Directory`)
- `Master Index - Artificial Intelligence`
- `Master Index - Coding`

The folders for Artificial Intelligence and Coding are not decided yet. A note is linked only in the Master Index of
its own subject.

## Rules

1. Before creating anything, look for the folder or doc by name in its parent. Never create a second one.
2. A new note: create its folder, then the note inside it, then its `Slides - ...` folder.
3. Folder, note and slides folder carry the same name. Rename them together, and only when the user asks.
4. The Overview doc stays directly in its topic folder. It gets no folder of its own.
5. Every new or renamed note gets its link in its subject's Master Index in the same turn; then refresh the local .docx copy.
6. Moving keeps the link. Move a doc without editing its content.
7. Duplicates go to `.trash` first (Rule 112). Never move or delete what the user made without asking.
8. Existing HLD notes that sit directly in `2. HLD` are moved into their own folders only when the user asks.

## What this would replace

- Rule 96 (notes directly in the topic folder).
- Rule 99 (old "Project" folder names).
- It joins Rules 97, 125 and 126, which stay as they are.

## Differences found in Drive today

- `2. HLD`: notes 2.1 to 2.10 sit directly in the folder, without their own folders.
- `03. Networking`: `0.0.2 Signals and Media` and `0.17 Sockets` have no `Slides - ...` folder.
- Rule 39's diagrams folder ("Pattern note category diagrams") was not found by name in this account.
- `Source Links` does not exist yet.

## Not checked

Only Networking was opened among the topic folders. Case study and project folders were not opened, and the slide
decks inside the `Slides - ...` folders were not counted.
