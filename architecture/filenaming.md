# File naming conventions

How every new file and folder is named. These describe the names already in use and the naming rules in [`rules/universal_rules.md`](../rules/universal_rules.md); where the two differ, the rules win.

**Existing files are not renamed to fit this page.** A file or folder you created or named stays as it is unless you ask.

## Scripts (`engine/scripts/`)

All script names are lowercase words joined by underscores (`snake_case`). The first word says what kind of job it does.

| Kind | Format | Example |
|---|---|---|
| Watcher (runs in the background) | `watch_<what_it_watches>.py` | `watch_rules_gate.py` |
| Test | `test_<script_it_tests>.py` | `test_add_source_link.py` |
| Check that only reports | `check_<thing>.py`, `audit_<thing>.py`, `verify_<thing>.py` | `check_index_sync.py` |
| Add one thing | `add_<thing>.py` | `add_source_link.py` |
| Take something out of a file | `extract_<thing>.py` | `extract_source_text.py` |
| Find something in saved text | `search_<thing>.py` | `search_sources.py` |
| Build a file or page | `build_<thing>.py` | `build_step1_html.py` |
| Publish to Google | `publish_<thing>.py` | `publish_requirements_series.py` |
| Change something existing | `fix_<thing>.py`, `apply_<change>.py`, `update_<thing>.py` | `fix_inherited_navy_shading.py` |
| Shared code | `<thing>_lib.py`, `<thing>_engine.py`, `<thing>_helpers.py` | `slide_lib.py` |
| Content of one topic | `topic_<code>.py`, dots written as underscores | `topic_2_2.py` |
| Picture of the architecture | `architecture_diagrams/<picture_name>.py`, same name as its PNG | `folder_structure.py` |

One exception: the Google Apps Script file is `PatternFormatter.gs`, following Apps Script style.

## Note sources (`engine/scripts/gdocs_notes/<series>/`)

`<code>` is the note number with dots, for example `0.0.2`.

| File | Format |
|---|---|
| Note text | `notes/<code>.note` |
| Learning list | `learning/<code>.must` |
| Coverage checklist of a source | `learning/<code>.cover` |
| Review of the note | `learning/<code>.review.json` |

## Notes and slides on Google Drive

| Item | Format |
|---|---|
| Note folder, Doc, and Slides | `<Project>/<Category>/<code> <Note name>/` containing the Google Doc (`<code> <Note name>`), its matching Google Slides deck(s), and **`Assets/Images/`** (permanent archive of every image/diagram in true original format — **Rules 153 & 154**, across `1. Coding`, `2. Development`, and `3. Artificial Intelligence`) |
| Folder overview | `0.0 <Folder name> - Overview` *(retired for new topics per Rule 137)* |
| Case study folder | `Case Study N - <Name>` |
| Project folder | `Project N - <Name>` |
| Master Index | `Master Index - <Subject>` |
| Master Index tabs | `Master Outline & Document Directory`, `Source Links`, `Case Studies` or `Problems` |

## Books (`Data_Ingestion/Books/`)

| Item | Format | Limit |
|---|---|---|
| Book folder | short slug without spaces, for example `fund-soft-arch/` | 25 characters |
| Book file | same slug, for example `fund-soft-arch.pdf` | 30 characters with `.pdf` |

## Pictures

| Item | Format |
|---|---|
| Diagram inside a Markdown document | `images/<diagram-slug>.svg` and `.png`, hyphens only, never underscores |
| Architecture picture | `architecture/architecture image/<picture_name>.png`, same name as its script |
| Icon | `engine/diagram_style/icons/<name>.svg` |

## Documents and settings

| Item | Format | Example |
|---|---|---|
| The only README | `README.md`, at the repository root and nowhere else | |
| Other guide | named after its topic, `<Topic>.md` | `filenaming.md` |
| Instructions read by tools | capitals | `AGENTS.md`, `CLAUDE.md`, `SCRIPTS.md` |
| Rules for every subject | `rules/universal_rules.md` | |
| Rules for one subject | `rules/rules-<subject>.md` | `rules-system_design.md` |
| Subject settings | `engine/subjects/<subject>.json`, lowercase with hyphens | `system-design.json` |

## What is checked automatically

`watch_architecture.py` flags a script whose name is not lowercase `snake_case` (except `.gs` files), and a background watcher whose name does not start with `watch_`. The other formats are for the agent writing the file to follow.
