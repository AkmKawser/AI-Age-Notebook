# Scripts

What each of the 601 scripts in this repository does.

- **Part 1** explains the reusable scripts in detail: what each does, why it is done that way, and its limits.
- **Part 2** lists every other script (one-time jobs and the content of single notes or decks) with one line each.
- Counts by category are in [SCRIPTS_CATALOG.md](../../engine/SCRIPTS_CATALOG.md).

## Which script do I use?

| I want to | Use |
|---|---|
| Write a new note | `note_md.py` |
| Make slides from a note | `note_deck.py` |
| Draw a diagram | `create_diagram_script.py`, then `alex_xu_diagrams.py` |
| Add a course or book link | `add_source_link.py` |
| Read a course or book cheaply | `extract_source_text.py` |
| Find where a course or book answers a question | `search_sources.py` |
| Check a note before publishing | `watch_rules_gate.py check` |
| Start the background watchers | `start_watchers.ps1` |

## Why scripts at all

An agent spends tokens on every line it writes and every page it reads. Work that needs judgement (explaining a topic) stays with the agent. Work that is the same every time (styling, checking, syncing, adding a row) is done by a script, which is free to run and gives the same result each time.

"Why this way" below is the reason for the design, not a measured comparison. Where a better route exists, or a script has a catch, the **Limit** column says so.

Some scripts call a `gdocs` command-line tool. It was not found on this computer, so those cannot run here until it is installed.

## Setup for add_source_link.py

1. `pip install google-auth-oauthlib google-api-python-client python-docx`
2. In Google Cloud Console: enable the Google Docs API, set up the sign-in screen, and create an OAuth client of type Desktop app.
3. Save its JSON file as `.ai-age-notebook/google_client.json` in your user folder. Never put it in the repository.
4. Run `python engine/scripts/add_source_link.py` and sign in with the account that owns the Master Index.

While the sign-in screen is in Testing status, Google ends the sign-in after 7 days and the script asks you to sign in again.

## Part 1: Reusable scripts

### Note creation

Turns written text into a finished 22-step note.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`gdocs_notes/networking/note_md.py`](../../engine/scripts/gdocs_notes/networking/note_md.py) | Turns a plain-text `.note` file into a `.docx` note, draws its diagrams and runs the rules gate. | The agent writes only the text. Layout, colours and tables come from code, so no tokens are spent on styling and every note looks the same. This is the preferred route for a new note. | - |
| [`gdocs_notes/case_studies/`](../../engine/scripts/gdocs_notes/case_studies/) | The `.note` text of each case study, built by `note_md.py` with `TYPE: case-study` (the 8 sections of Rule 107). | A case study can be rebuilt or corrected from its text. | Holds note text, not a program. |
| [`gdocs_notes/networking/net_lib.py`](../../engine/scripts/gdocs_notes/networking/net_lib.py) | Shared builder for the Networking notes: a module lists the notes, and each comes out as a `.docx`. | A `.docx` upload keeps landscape pages, heading shading and table widths, so nothing is fixed by hand afterwards. | - |
| [`gdocs_notes/networking/full_lib.py`](../../engine/scripts/gdocs_notes/networking/full_lib.py) | Builds one 22-step Concept note as `.docx` from a Python module of steps and diagrams. | Keeps the rules for layout and colour in one place. | `note_md.py` is cheaper for new notes, because plain text is shorter than a Python module. |
| [`gdocs_notes/networking/note_0_0_1.py`](../../engine/scripts/gdocs_notes/networking/note_0_0_1.py) | The source of note 0.0.1, What Is a Network? | Kept as a full worked example of the builder. | It is the content of one note, not a general tool. |
| [`gdocs_notes/html_note_base.py`](../../engine/scripts/gdocs_notes/html_note_base.py) | The one shared HTML and CSS style for notes pasted into Google Docs. | A whole note is pasted once, and a style change is made in one file. | Used by the older `build_*_html.py` builders. New notes use `note_md.py`. |
| [`gdocs_notes/build_hld_outline_tab.py`](../../engine/scripts/gdocs_notes/build_hld_outline_tab.py) | Builds the High-Level Design outline tab of the Master Index. | Rebuilds the whole table from data, so rows are never typed by hand. | Needs the `gdocs` command-line tool. |
| [`gdocs_notes/generate_gdocs_portal_docx.py`](../../engine/scripts/gdocs_notes/generate_gdocs_portal_docx.py) | Makes a Word index of clickable links to every Google Docs tab and heading. | Replaces a hand-kept link list, at no token cost. | - |

### Checking

Finds mistakes before a note is published. A script check costs no tokens and does not tire.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`watch_rules_gate.py`](../../engine/scripts/watch_rules_gate.py) | Refuses to publish a note unless every rule line was read and the file passed the machine checks. | It is the one place all publishing passes through, so a rule cannot be skipped by forgetting it. | Reading several rule pages at the same moment can lose a read record; read them one at a time. |
| [`watch_diagram_overlap.py`](../../engine/scripts/watch_diagram_overlap.py) | Measures every drawn diagram in a browser: overlapping labels, cut edges, lines through text. | Measuring positions is exact and free. Looking at a screenshot costs tokens and can miss things. | - |
| [`note_learning.py`](../../engine/scripts/note_learning.py) | Checks that a note teaches every item on a list written before the note. | The list comes from an outside source, so the note cannot grade itself. | - |
| [`gdocs_notes/note_quality_gate.py`](../../engine/scripts/gdocs_notes/note_quality_gate.py) | Checks a published Google Docs tab: 22 steps, orientation, image size, table width. | Checks the real published result, not only the local file. | Needs the `gdocs` command-line tool. |
| [`gdocs_notes/check_and_fix_doc_rules.py`](../../engine/scripts/gdocs_notes/check_and_fix_doc_rules.py) | Checks any Google Doc against the formatting rules and, with `--fix`, repairs it. | One run repairs many formatting faults that would each take an agent an edit. | Needs the `gdocs` command-line tool. |
| [`gdocs_notes/check_index_sync.py`](../../engine/scripts/gdocs_notes/check_index_sync.py) | Checks that the local Word copy of the Master Outline matches the written notes, and refreshes it. | The offline checks run without contacting Google. | Refreshing from the cloud needs the `gdocs` command-line tool. |
| [`gdocs_notes/html_depth_gate.py`](../../engine/scripts/gdocs_notes/html_depth_gate.py) | Blocks an HTML note whose sections are too thin, misspelled or missing citations. | Fails before upload, when a fix is cheapest. | Only for HTML notes. |
| [`gdocs_notes/audit_universal.py`](../../engine/scripts/gdocs_notes/audit_universal.py) | Audits tabs of the Master Index against the auditable rules, with optional auto-fix. | New auditable rules are added to one list and apply to every tab. | Fixed to one document; needs the `gdocs` tool. |
| [`gdocs_notes/audit_tab_universal_rules.py`](../../engine/scripts/gdocs_notes/audit_tab_universal_rules.py) | Audits the tables and rules of one tab. | Narrow and quick for a single tab. | Overlaps `audit_universal.py`; needs the `gdocs` tool. |
| [`gdocs_notes/audit_all_tables_live.py`](../../engine/scripts/gdocs_notes/audit_all_tables_live.py) | Audits every table in a saved copy of the live document. | Reads a saved dump once instead of fetching each table. | - |
| [`audit_rendering.py`](../../engine/scripts/audit_rendering.py) | Checks Markdown files for broken code blocks and diagrams. | Reads only the files Git says changed, in one pass. | - |

### Diagrams and pictures

Draws every picture from code, so the same shape always looks the same.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`alex_xu_diagrams.py`](../../engine/scripts/alex_xu_diagrams.py) | The drawing engine: boxes, icons and arrows in the Alex Xu book style, rendered to PNG. | Exact and repeatable, unlike an AI image, and labels are never garbled. | - |
| [`alex_xu_patterns.py`](../../engine/scripts/alex_xu_patterns.py) | Ready-made layouts built on the engine, with a gallery of every shape. | A new diagram reuses a layout instead of being designed again. | - |
| [`create_diagram_script.py`](../../engine/scripts/create_diagram_script.py) | Creates a starter script for a new diagram. | Skips rewriting the same setup code every time. | - |
| [`prepare_doc_for_sync.py`](../../engine/scripts/prepare_doc_for_sync.py) | Turns Mermaid blocks in Markdown into sharp SVG and 4K PNG files. | Google Docs cannot show Mermaid, and vector sources stay sharp. | - |
| [`gdocs_notes/build_step_by_step_diagrams.py`](../../engine/scripts/gdocs_notes/build_step_by_step_diagrams.py) | Draws the diagrams of the Step by Step Understanding series. | Every diagram can be redrawn after a style change. | Holds the content of one series. |
| [`gdocs_notes/claude_icon_tiles.py`](../../engine/scripts/gdocs_notes/claude_icon_tiles.py) | Draws icon-tile diagrams with step numbers and arrows. | One set of helpers keeps spacing and colour consistent. | - |
| [`architecture_diagrams/architecture_overview.py`](../../engine/scripts/architecture_diagrams/architecture_overview.py) | Draws the architecture overview picture. | The picture comes from code, so it can be redrawn after any change. | - |
| [`architecture_diagrams/folder_structure.py`](../../engine/scripts/architecture_diagrams/folder_structure.py) | Draws the folder structure picture. | The picture comes from code, so it can be redrawn after any change. | - |
| [`architecture_diagrams/courses_and_books.py`](../../engine/scripts/architecture_diagrams/courses_and_books.py) | Draws the picture of how a course or PDF book becomes a note. | The picture can be redrawn after any change. | - |
| [`architecture_diagrams/rule_categories.py`](../../engine/scripts/architecture_diagrams/rule_categories.py) | Draws the rule categories picture. | The picture comes from code, so it can be redrawn after any change. | - |
| [`architecture_diagrams/script_categories.py`](../../engine/scripts/architecture_diagrams/script_categories.py) | Draws the script picture, with counts read from the catalog. | The picture comes from code, so it can be redrawn after any change. | - |
| [`architecture_diagrams/copyright_mark.py`](../../engine/scripts/architecture_diagrams/copyright_mark.py) | Puts the copyright mark on the pictures. | The picture comes from code, so it can be redrawn after any change. | - |
| [`gdocs_notes/svg_helpers.py`](../../engine/scripts/gdocs_notes/svg_helpers.py) | Small helpers for cards, arrows and icons in SVG. | Shared, so scripts do not each repeat the same SVG. | - |

### Slides

Makes animated slide decks from notes.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`gdocs_notes/slides/note_deck.py`](../../engine/scripts/gdocs_notes/slides/note_deck.py) | Builds an animated deck straight from a `.note` file. | The note is the only source: nothing is written twice, so a deck costs almost no tokens. | - |
| [`gdocs_notes/slides/slide_lib.py`](../../engine/scripts/gdocs_notes/slides/slide_lib.py) | Drawing pieces for decks where each press of Next is its own slide. | Unchanged items stay exactly in place, and it works the same in any viewer. | - |
| [`gdocs_notes/slides/scenes.py`](../../engine/scripts/gdocs_notes/slides/scenes.py) | Hand-made animations reused by every deck. | An animation is designed once. | - |
| [`gdocs_notes/slides/story/story_kit.py`](../../engine/scripts/gdocs_notes/slides/story/story_kit.py) | Shared scenes for the section story animations. | Each story is a few calls, not drawing code. | - |
| [`gdocs_notes/slides/story/n04_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s01.py) | The story animation for note 0.4, section 1. | A worked example of `story_kit.py`. | Content for one section. |
| [`gdocs_notes/slides/check_deck.ps1`](../../engine/scripts/gdocs_notes/slides/check_deck.ps1) | Renders a deck in PowerPoint and reports text that overflows its box. | Uses the real renderer, so the report matches what you see. | Needs PowerPoint installed. |

### Editing existing docs and Drive

Changes documents that are already published.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`gdocs_notes/enforce_rule45_media.py`](../../engine/scripts/gdocs_notes/enforce_rule45_media.py) | Sets the standard pictures and links of rules 45 and 60 across the Master Index. | One batch edit instead of many single edits. | Fixed to one document; needs the `gdocs` tool. |
| [`gdocs_notes/PatternFormatter.gs`](../../engine/scripts/gdocs_notes/PatternFormatter.gs) | Google Apps Script that formats a document from inside Google Docs. | Formats in place, with no re-pasting or image re-upload. | Pasted into each document by hand. |
| [`gdocs_notes/replace_claude_relationship_graphs.py`](../../engine/scripts/gdocs_notes/replace_claude_relationship_graphs.py) | Redraws the relationship diagrams and replaces the old images. | Draws and replaces in one run. | Fixed to one document; needs the `gdocs` tool. |
| [`gdocs_notes/sync_written_to_outline_tabs.py`](../../engine/scripts/gdocs_notes/sync_written_to_outline_tabs.py) | Links written topics in the outline tabs to their headings. | Finds each heading address by itself, so links are not copied by hand. | Fixed to one document; needs the `gdocs` tool. |

### Sources and ingestion

Takes in your courses, books and files.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`add_source_link.py`](../../engine/scripts/add_source_link.py) | Adds one course or book to the Source Links table, in the Google Doc and the local copy, then pushes. | Adding a row needs no judgement, so a script does it with no tokens. It adds only the row, never rewrites the page, and skips a row that is already there. | Needs a one-time Google sign-in (see below). |
| [`test_add_source_link.py`](../../engine/scripts/test_add_source_link.py) | Tests for the script above. | Catches a broken change before it touches the real document. | The tests do not contact Google. |
| [`extract_source_text.py`](../../engine/scripts/extract_source_text.py) | Keeps a small text copy of a course or book, outside the repository, with an outline, term search and pictures on request. | A 3 GB course becomes a few MB. It is made once with no tokens, only changed files are read again, and the originals can stay online. | The first run downloads every file. Scanned PDF pages have no text to take. |
| [`test_extract_source_text.py`](../../engine/scripts/test_extract_source_text.py) | Tests for the script above. | Catches a broken change early. | - |
| [`search_sources.py`](../../engine/scripts/search_sources.py) | Takes a question and shows the passages of your courses and books that best answer it, with the file and slide or page. | Runs on this computer with no tokens and ranks by relevance, so only the best few passages are read. | Matches words and their forms, not a different word for the same idea. |
| [`test_search_sources.py`](../../engine/scripts/test_search_sources.py) | Tests for the script above. | Catches a broken change early. | - |
| [`route_books.py`](../../engine/scripts/route_books.py) | Moves a new file in `Ingestion/Random/` to the topic you choose. | You choose, the script files it. | - |
| [`watch_books_inbox.py`](../../engine/scripts/watch_books_inbox.py) | Notices new files in `Ingestion/Random/`. | A folder check is free; an agent looking each time is not. | - |
| [`gdocs_notes/extract_topic_images.py`](../../engine/scripts/gdocs_notes/extract_topic_images.py) | Finds the pictures of each topic in a saved copy of the document. | Reads the saved file, with no repeated fetching. | - |

### Watchers and repo tools

Runs in the background and keeps the repository and the agents in step.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`start_watchers.ps1`](../../engine/scripts/start_watchers.ps1) | Starts all the watchers silently. Safe to run again. | One command, and it never starts a second copy. | A running watcher keeps old code until restarted. |
| [`watch_universal_rules.py`](../../engine/scripts/watch_universal_rules.py) | Commits and pushes the rules files and the chat log when they change. | Touches only those files, and never force-pushes. | - |
| [`watch_github_autopush.py`](../../engine/scripts/watch_github_autopush.py) | Commits, rebases and pushes every other change. | No agent has to remember to sync. | It commits whatever is in the folder, so keep private files out. |
| [`watch_agent_activity.py`](../../engine/scripts/watch_agent_activity.py) | Records what each AI agent changes and tells the others. | Agents read a short feed instead of re-reading the repository. | - |
| [`watch_architecture.py`](../../engine/scripts/watch_architecture.py) | Redraws the architecture pictures when their inputs change, and flags what the README is missing. | Only changed pictures are redrawn, at no token cost. | It does not write README text; an agent does. |
| [`watch_documentation.py`](../../engine/scripts/watch_documentation.py) | Writes [documentation/reference/](../reference/INDEX.md): every file in the project and in the Drive folder, with purpose and use case. | A script reads the files, so it costs no tokens. | A file with no description of its own is described from its name; Drive is listed only when it is on this computer. |
| [`watch_diagram_store.py`](../../engine/scripts/watch_diagram_store.py) | Stores every icon, shape and diagram that was drawn. | Old drawings are found and reused rather than redrawn. | - |
| [`suggest_commit_msg.py`](../../engine/scripts/suggest_commit_msg.py) | Writes a readable commit message from what changed. | No tokens are spent wording commits. | - |

### Shared libraries

Code the other scripts import.

| Script | What it does | Why this way | Limit |
|---|---|---|---|
| [`subject.py`](../../engine/scripts/subject.py) | Holds what differs between System Design, AI and Coding. | One script serves every subject, so nothing is copied per subject. | - |
| [`gdocs_notes/note_engine.py`](../../engine/scripts/gdocs_notes/note_engine.py) | Builds and edits Google Docs tabs in batches. | A batch is much faster than one request per change. | Fixed to one document; needs the `gdocs` tool. |
| [`gdocs_notes/gdocs_manifest.py`](../../engine/scripts/gdocs_notes/gdocs_manifest.py) | Keeps a small local map of the document and a cache. | An unchanged tab is not fetched again. | - |

## Part 2: One-time and content scripts

These did one job once, or hold the content of one note or deck. They are kept for reference. Read one before running it again: many change a particular live document.

### Checking: new (1)

| Script | Purpose |
|---|---|
| [`test_watch_architecture.py`](../../engine/scripts/test_watch_architecture.py) | Tests for watch_architecture.py. Run: python engine/scripts/test_watch_architecture.py |

### Checking: one-time or single use (13)

| Script | Purpose |
|---|---|
| [`gdocs_notes/audit_all_overviews.py`](../../engine/scripts/gdocs_notes/audit_all_overviews.py) | Reusable A-to-Z audit script for all 14 System Design Overview Google Docs. |
| [`gdocs_notes/check_claude_step_media.py`](../../engine/scripts/gdocs_notes/check_claude_step_media.py) | Checks the pictures in each step of a note. |
| [`gdocs_notes/inspect_order.py`](../../engine/scripts/gdocs_notes/inspect_order.py) | Shows the order of parts in a document. |
| [`gdocs_notes/inspect_rule7.py`](../../engine/scripts/gdocs_notes/inspect_rule7.py) | Inspects a document for rule 7 (citations). |
| [`gdocs_notes/networking/sheet.py`](../../engine/scripts/gdocs_notes/networking/sheet.py) | Contact sheet of one note's diagrams for review. Usage: python sheet.py <folder> |
| [`gdocs_notes/scan_heavy_english.py`](../../engine/scripts/gdocs_notes/scan_heavy_english.py) | Scans for hard English words. |
| [`gdocs_notes/verify_1_3_final.py`](../../engine/scripts/gdocs_notes/verify_1_3_final.py) | Final check of note 1.3. |
| [`gdocs_notes/verify_2_1_final.py`](../../engine/scripts/gdocs_notes/verify_2_1_final.py) | Final check of note 2.1. |
| [`gdocs_notes/verify_auth_category2_all.py`](../../engine/scripts/gdocs_notes/verify_auth_category2_all.py) | Checks all the authentication (category 2) notes. |
| [`gdocs_notes/verify_rule45_live.py`](../../engine/scripts/gdocs_notes/verify_rule45_live.py) | Checks rule 45 on the live document. |
| [`gdocs_notes/verify_rule7.py`](../../engine/scripts/gdocs_notes/verify_rule7.py) | Checks rule 7 (citations). |
| [`rules_checklist.py`](../../engine/scripts/rules_checklist.py) | One entry for EVERY rule in rules/universal_rules.md, plus the deep content checks of a Concept note. |
| [`test_note_learning.py`](../../engine/scripts/test_note_learning.py) | Tests for note_learning.py. |

### Diagrams and pictures: one-time or single use (63)

| Script | Purpose |
|---|---|
| [`gdocs_notes/build_1_3_diagrams.py`](../../engine/scripts/gdocs_notes/build_1_3_diagrams.py) | Draws the diagrams of note 1.3. |
| [`gdocs_notes/build_2_1_diagrams.py`](../../engine/scripts/gdocs_notes/build_2_1_diagrams.py) | Draws the diagrams of note 2.1. |
| [`gdocs_notes/build_all_overview_diagrams.py`](../../engine/scripts/gdocs_notes/build_all_overview_diagrams.py) | Generate 13 Alex Xu style Relationship Map diagrams (1080x560) for all 12 Fundamentals |
| [`gdocs_notes/build_api_overview_diagrams.py`](../../engine/scripts/gdocs_notes/build_api_overview_diagrams.py) | Alex Xu style diagrams for API Overview & Communication Patterns (`t.0`). |
| [`gdocs_notes/build_backend_mastery_video_diagrams.py`](../../engine/scripts/gdocs_notes/build_backend_mastery_video_diagrams.py) | Alex Xu style diagrams for the note on the video "Become PRO at Backend and System Design". |
| [`gdocs_notes/build_book_showcase_diagrams.py`](../../engine/scripts/gdocs_notes/build_book_showcase_diagrams.py) | Book-wide Alex Xu diagram showcase (Chapters 4-15 primitives). |
| [`gdocs_notes/build_cd_tool_neutral_diagrams.py`](../../engine/scripts/gdocs_notes/build_cd_tool_neutral_diagrams.py) | Two tool-neutral deployment diagrams for the 0.3 addendum (cd03_n1, cd03_n2). |
| [`gdocs_notes/build_ch1_clone_diagrams.py`](../../engine/scripts/gdocs_notes/build_ch1_clone_diagrams.py) | Exact Alex Xu Chapter 1 clone diagrams (Figures 1-1, 1-4, and 1-15). |
| [`gdocs_notes/build_cicd_all_diagrams.py`](../../engine/scripts/gdocs_notes/build_cicd_all_diagrams.py) | Render 40 bespoke Alex Xu style conceptual diagrams (10 per note) for all 4 notes in |
| [`gdocs_notes/build_cicd_tool_neutral_diagrams.py`](../../engine/scripts/gdocs_notes/build_cicd_tool_neutral_diagrams.py) | Two tool-neutral CI/CD diagrams for the 0.2 note addendum (cd02_n1, cd02_n2). |
| [`gdocs_notes/build_data_mental_model_diagrams.py`](../../engine/scripts/gdocs_notes/build_data_mental_model_diagrams.py) | Alex Xu style diagrams for Fundamentals -> Data (It's All About Data). |
| [`gdocs_notes/build_domain_hosting_diagrams.py`](../../engine/scripts/gdocs_notes/build_domain_hosting_diagrams.py) | Render 10 bespoke Alex Xu style conceptual diagrams for |
| [`gdocs_notes/build_net_perf_http3_diagrams.py`](../../engine/scripts/gdocs_notes/build_net_perf_http3_diagrams.py) | Alex Xu style diagrams for 0.5 Network Performance & HTTP/3 (QUIC). |
| [`gdocs_notes/build_networking_diagrams.py`](../../engine/scripts/gdocs_notes/build_networking_diagrams.py) | Alex Xu style iterative buildup diagrams for Networking (`t.i800qvqpu3xz`). |
| [`gdocs_notes/build_os_server_diagrams.py`](../../engine/scripts/gdocs_notes/build_os_server_diagrams.py) | Alex Xu style diagrams for Operating Systems & Concurrency Basics (0.0 + 0.1). |
| [`gdocs_notes/build_p2_diagrams.py`](../../engine/scripts/gdocs_notes/build_p2_diagrams.py) | Alex Xu style diagrams for Project 2 (TinyLink, a URL shortener and paste service). Output: p2_*.png |
| [`gdocs_notes/build_p2s1_diagrams.py`](../../engine/scripts/gdocs_notes/build_p2s1_diagrams.py) | Alex Xu style diagrams for Project 2, Step 1 (the key). Output: p2s1_*.png |
| [`gdocs_notes/build_p2s2_diagrams.py`](../../engine/scripts/gdocs_notes/build_p2s2_diagrams.py) | Alex Xu style diagrams for Project 2, Step 2 (the read path). Output: p2s2_*.png |
| [`gdocs_notes/build_p2s3_diagrams.py`](../../engine/scripts/gdocs_notes/build_p2s3_diagrams.py) | Alex Xu style diagrams for Project 2, Step 3 (time and abuse). Output: p2s3_*.png |
| [`gdocs_notes/build_p2s4_diagrams.py`](../../engine/scripts/gdocs_notes/build_p2s4_diagrams.py) | Alex Xu style diagrams for Project 2, Step 4 (counting clicks). Output: p2s4_*.png |
| [`gdocs_notes/build_p2s5_diagrams.py`](../../engine/scripts/gdocs_notes/build_p2s5_diagrams.py) | Alex Xu style diagrams for Project 2, Step 5 (ship and prove). Output: p2s5_*.png |
| [`gdocs_notes/build_p3_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3_diagrams.py) | Alex Xu style diagrams for Project 3 problem note (Social feed). Output: p3_*.png |
| [`gdocs_notes/build_p3s1_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s1_diagrams.py) | Alex Xu style diagrams for Project 3, Step 1 (the pull model). Output: p3s1_*.png |
| [`gdocs_notes/build_p3s2_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s2_diagrams.py) | Alex Xu style diagrams for Project 3, Step 2 (the push model). Output: p3s2_*.png |
| [`gdocs_notes/build_p3s3_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s3_diagrams.py) | Alex Xu style diagrams for Project 3, Step 3 (the celebrity problem, hybrid feed). Output: p3s3_*.png |
| [`gdocs_notes/build_p3s4_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s4_diagrams.py) | Alex Xu style diagrams for Project 3, Step 4 (the follow graph). Output: p3s4_*.png |
| [`gdocs_notes/build_p3s5_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s5_diagrams.py) | Alex Xu style diagrams for Project 3, Step 5 (ranking and pages). Output: p3s5_*.png |
| [`gdocs_notes/build_p3s6_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s6_diagrams.py) | Alex Xu style diagrams for Project 3, Step 6 (media and notifications). Output: p3s6_*.png |
| [`gdocs_notes/build_p3s7_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s7_diagrams.py) | Alex Xu style diagrams for Project 3, Step 7 (when it fails). Output: p3s7_*.png |
| [`gdocs_notes/build_p3s8_diagrams.py`](../../engine/scripts/gdocs_notes/build_p3s8_diagrams.py) | Alex Xu style diagrams for Project 3, Step 8 (ship and prove). Output: p3s8_*.png |
| [`gdocs_notes/build_p4_diagrams.py`](../../engine/scripts/gdocs_notes/build_p4_diagrams.py) | Alex Xu style diagrams for Project 4 problem note (PingChat, chat and messaging). Output: p4_*.png |
| [`gdocs_notes/build_p4s1_diagrams.py`](../../engine/scripts/gdocs_notes/build_p4s1_diagrams.py) | Alex Xu style diagrams for Project 4, Step 1 (polling). Output: p4s1_*.png |
| [`gdocs_notes/build_p4s2_diagrams.py`](../../engine/scripts/gdocs_notes/build_p4s2_diagrams.py) | Alex Xu style diagrams for Case Study 4, Step 2 (persistent connections). Output: p4s2_*.png |
| [`gdocs_notes/build_proxies_routing_diagrams.py`](../../engine/scripts/gdocs_notes/build_proxies_routing_diagrams.py) | Alex Xu style iterative buildup diagrams for 0.4 Proxies, Load Balancing & Routing. |
| [`gdocs_notes/build_realtime_streaming_diagrams.py`](../../engine/scripts/gdocs_notes/build_realtime_streaming_diagrams.py) | Alex Xu style diagrams for 0.6 Real-Time & Streaming Networking. |
| [`gdocs_notes/build_requirements_diagrams.py`](../../engine/scripts/gdocs_notes/build_requirements_diagrams.py) | Render 10 bespoke Alex Xu style conceptual diagrams for: |
| [`gdocs_notes/build_requirements_series_diagrams.py`](../../engine/scripts/gdocs_notes/build_requirements_series_diagrams.py) | Render 66 bespoke Alex Xu style conceptual diagrams for the complete System Requirements series: |
| [`gdocs_notes/build_rwp1_diagrams.py`](../../engine/scripts/gdocs_notes/build_rwp1_diagrams.py) | Diagrams for Real-World Project 1 (SquareHealth-VMS). Output: rwp1_*.png |
| [`gdocs_notes/build_rwp2_diagrams.py`](../../engine/scripts/gdocs_notes/build_rwp2_diagrams.py) | Diagrams for Real-World Project 2 (WordPress publications, videos and courses site). Output: rwp2_*.png |
| [`gdocs_notes/build_sdlc_diagrams.py`](../../engine/scripts/gdocs_notes/build_sdlc_diagrams.py) | Alex Xu style diagrams for SDLC 0.1 - 0.7 study notes. |
| [`gdocs_notes/build_sdlc_full_diagrams.py`](../../engine/scripts/gdocs_notes/build_sdlc_full_diagrams.py) | Render 11 Alex Xu style diagrams per SDLC tab (0.1 - 0.7) for full 22-step compliance (Rules 60, 92, 93). |
| [`gdocs_notes/build_step10_diagrams.py`](../../engine/scripts/gdocs_notes/build_step10_diagrams.py) | Alex Xu style diagrams for Step 10 (real-time tracking). Output: cache/alex_xu_diagrams/sbs_47..50 PNG. |
| [`gdocs_notes/build_step11_diagrams.py`](../../engine/scripts/gdocs_notes/build_step11_diagrams.py) | Alex Xu style diagrams for Step 11 (money). Output: cache/alex_xu_diagrams/sbs_51..54 PNG. |
| [`gdocs_notes/build_step12_diagrams.py`](../../engine/scripts/gdocs_notes/build_step12_diagrams.py) | Alex Xu style diagrams for Step 12 (when things fail). Output: sbs_55..58 PNG. |
| [`gdocs_notes/build_step13_diagrams.py`](../../engine/scripts/gdocs_notes/build_step13_diagrams.py) | Alex Xu style diagrams for Step 13 (shipping safely). Output: sbs_59..63 PNG. |
| [`gdocs_notes/build_step14_diagrams.py`](../../engine/scripts/gdocs_notes/build_step14_diagrams.py) | Alex Xu style diagrams for Step 14 (cost and final review). Output: sbs_64..68 PNG. |
| [`gdocs_notes/build_step6_diagrams.py`](../../engine/scripts/gdocs_notes/build_step6_diagrams.py) | Alex Xu style diagrams for Step 6 (replication and sharding). Output: cache/alex_xu_diagrams/sbs_31..34 PNG. |
| [`gdocs_notes/build_step7_diagrams.py`](../../engine/scripts/gdocs_notes/build_step7_diagrams.py) | Alex Xu style diagrams for Step 7 (queues, workers, retries, rate limiting). Output: cache/alex_xu_diagrams/sbs_35..38 PNG. |
| [`gdocs_notes/build_step8_diagrams.py`](../../engine/scripts/gdocs_notes/build_step8_diagrams.py) | Alex Xu style diagrams for Step 8 (services, containers, Kubernetes). Output: cache/alex_xu_diagrams/sbs_39..42 PNG. |
| [`gdocs_notes/build_step9_diagrams.py`](../../engine/scripts/gdocs_notes/build_step9_diagrams.py) | Alex Xu style diagrams for Step 9 (object storage, CDN, search, layered caching). Output: cache/alex_xu_diagrams/sbs_43..46 PNG. |
| [`gdocs_notes/build_tcp_udp_sockets_diagrams.py`](../../engine/scripts/gdocs_notes/build_tcp_udp_sockets_diagrams.py) | Alex Xu style iterative buildup diagrams for 0.2 TCP, UDP, Sockets & Kernel Queues. |
| [`gdocs_notes/build_techstack_diagrams.py`](../../engine/scripts/gdocs_notes/build_techstack_diagrams.py) | Render 3 bespoke Alex Xu Catalog diagrams for 0.7 Technology Stack Selection (Rule 106). |
| [`gdocs_notes/build_tls_https_diagrams.py`](../../engine/scripts/gdocs_notes/build_tls_https_diagrams.py) | Alex Xu style iterative buildup diagrams for 0.3 TLS, HTTPS & Certificates. |
| [`gdocs_notes/icon_specs_part1.py`](../../engine/scripts/gdocs_notes/icon_specs_part1.py) | Data for the icon-tile diagrams. |
| [`gdocs_notes/icon_specs_part2.py`](../../engine/scripts/gdocs_notes/icon_specs_part2.py) | Data for the icon-tile diagrams. |
| [`gdocs_notes/networking/alex_nodes.py`](../../engine/scripts/gdocs_notes/networking/alex_nodes.py) | Networking diagram nodes drawn with the Alex Xu library only (Rule 113, section 3.4). |
| [`gdocs_notes/networking/osi_course_figures.py`](../../engine/scripts/gdocs_notes/networking/osi_course_figures.py) | The diagrams of the OSI section of the course "Introduction to Computer Networks for Non-Techies" |
| [`gdocs_notes/real_world_examples.py`](../../engine/scripts/gdocs_notes/real_world_examples.py) | Draws the real-world example diagrams. |
| [`gdocs_notes/render_all_5_lenses.py`](../../engine/scripts/gdocs_notes/render_all_5_lenses.py) | Render dedicated Alex Xu icon diagrams for Lenses 2, 3, 4, and 5 across all 12 |
| [`gdocs_notes/render_all_icon_tiles.py`](../../engine/scripts/gdocs_notes/render_all_icon_tiles.py) | Draws a whole set of diagrams in one run. |
| [`gdocs_notes/render_all_overviews_alex_xu.py`](../../engine/scripts/gdocs_notes/render_all_overviews_alex_xu.py) | Render authentic Alex Xu icon diagrams (Relationship Map + Request/Flow Map, 600-648pt Landscape, |
| [`remake_canonical_diagrams.py`](../../engine/scripts/remake_canonical_diagrams.py) | Systematically remakes low-quality / blurry source diagrams across all 40 chapters |
| [`render_all_catalog_diagrams.py`](../../engine/scripts/render_all_catalog_diagrams.py) | Draws a whole set of diagrams in one run. |

### Editing existing docs and Drive: one-time or single use (57)

| Script | Purpose |
|---|---|
| [`gdocs_notes/add_arch_styles_subtopics.py`](../../engine/scripts/gdocs_notes/add_arch_styles_subtopics.py) | Insert the 7 Architecture Styles sub-subtopics (1.2.1.1–1.2.1.7) directly beneath row 1.2.1 |
| [`gdocs_notes/add_design_system_subtopics.py`](../../engine/scripts/gdocs_notes/add_design_system_subtopics.py) | Insert the 5 Design System [Front End] sub-subtopics (1.10.1–1.10.5) from the restored |
| [`gdocs_notes/add_diagram_descriptions_05.py`](../../engine/scripts/gdocs_notes/add_diagram_descriptions_05.py) | Insert detailed plain-English 'Diagram N Description:' blocks (Rule 100) |
| [`gdocs_notes/add_ds_attributes_from_pdf.py`](../../engine/scripts/gdocs_notes/add_ds_attributes_from_pdf.py) | Adds the distributed-system attributes section and catalog row. |
| [`gdocs_notes/add_graph_explanations_ds.py`](../../engine/scripts/gdocs_notes/add_graph_explanations_ds.py) | Adds the explanations under the graphs of the distributed-systems tab. |
| [`gdocs_notes/add_hld_root_relationship_map.py`](../../engine/scripts/gdocs_notes/add_hld_root_relationship_map.py) | Adds the relationship map to the High-Level Design root tab. |
| [`gdocs_notes/add_missing_udemy_networking.py`](../../engine/scripts/gdocs_notes/add_missing_udemy_networking.py) | Add all missing Udemy Fundamentals of Network Engineering topics (10 rows) directly |
| [`gdocs_notes/add_note_type_column_master.py`](../../engine/scripts/gdocs_notes/add_note_type_column_master.py) | Add the 'Note Type' column (Col 4, right before Status) to the Master Outline index table |
| [`gdocs_notes/add_overviews_to_master_outline.py`](../../engine/scripts/gdocs_notes/add_overviews_to_master_outline.py) | Add and link all 0.0 <Topic> - Overview docs (12 Fundamentals + HLD + Projects) |
| [`gdocs_notes/add_requirements_to_master_outline.py`](../../engine/scripts/gdocs_notes/add_requirements_to_master_outline.py) | Insert rows 1.6.0-1.6.6 directly beneath row 1.6 in System Design — Master Outline & Document Directory |
| [`gdocs_notes/add_security_subtopics_to_master.py`](../../engine/scripts/gdocs_notes/add_security_subtopics_to_master.py) | Insert ALL 20 Security and IAM sub-subtopics (13 Written with exact #heading= anchor links |
| [`gdocs_notes/append_api_overview_t0.py`](../../engine/scripts/gdocs_notes/append_api_overview_t0.py) | Finalize & style the appended study note on API Overview & Communication Patterns (t.0). |
| [`gdocs_notes/apply_1_3_visuals_and_tables.py`](../../engine/scripts/gdocs_notes/apply_1_3_visuals_and_tables.py) | Applies the pictures and tables of note 1.3. |
| [`gdocs_notes/apply_2_1_pass2.py`](../../engine/scripts/gdocs_notes/apply_2_1_pass2.py) | Second formatting pass of note 2.1. |
| [`gdocs_notes/apply_all_5_lenses.py`](../../engine/scripts/gdocs_notes/apply_all_5_lenses.py) | Add Lenses 2, 3, 4, and 5 (Sections 5–8) with dedicated Alex Xu diagrams, |
| [`gdocs_notes/apply_all_overviews_alex_xu.py`](../../engine/scripts/gdocs_notes/apply_all_overviews_alex_xu.py) | Update all 12 remaining folder Overview Google Docs (01, 02, 03, 05-13) with: |
| [`gdocs_notes/apply_cross_topic_overviews.py`](../../engine/scripts/gdocs_notes/apply_cross_topic_overviews.py) | Apply the 2-Tier Cross-Topic Relationship Standard (Rule 97) to all Google Docs Overviews: |
| [`gdocs_notes/apply_rule63_plain_english.py`](../../engine/scripts/gdocs_notes/apply_rule63_plain_english.py) | Applies plain English (rule 63) to a tab. |
| [`gdocs_notes/apply_rule64_ordering_markers.py`](../../engine/scripts/gdocs_notes/apply_rule64_ordering_markers.py) | Adds ordering markers (rule 64). |
| [`gdocs_notes/apply_rule7_references.py`](../../engine/scripts/gdocs_notes/apply_rule7_references.py) | Adds references (rule 7). |
| [`gdocs_notes/apply_yellow_highlights.py`](../../engine/scripts/gdocs_notes/apply_yellow_highlights.py) | Adds yellow highlights. |
| [`gdocs_notes/expand_ingress_rule68.py`](../../engine/scripts/gdocs_notes/expand_ingress_rule68.py) | Lengthens thin sections of the traffic ingress notes (rule 68). |
| [`gdocs_notes/expand_msg_5_2_rule68_70.py`](../../engine/scripts/gdocs_notes/expand_msg_5_2_rule68_70.py) | Lengthens note 5.2 (rules 68 and 70). |
| [`gdocs_notes/fix_all_tables_and_dropdowns.py`](../../engine/scripts/gdocs_notes/fix_all_tables_and_dropdowns.py) | Repairs tables and dropdowns. |
| [`gdocs_notes/fix_drive_structure.py`](../../engine/scripts/gdocs_notes/fix_drive_structure.py) | Standardize folder & document naming across The Notebook (Fundamentals, HLD, Projects), |
| [`gdocs_notes/fix_hld_pillar_heading_numbers.py`](../../engine/scripts/gdocs_notes/fix_hld_pillar_heading_numbers.py) | Repairs the heading numbers of the pillar tabs. |
| [`gdocs_notes/fix_inherited_navy_shading.py`](../../engine/scripts/gdocs_notes/fix_inherited_navy_shading.py) | Removes navy shading that spread to other text. |
| [`gdocs_notes/fix_sdlc_landscape_and_images.py`](../../engine/scripts/gdocs_notes/fix_sdlc_landscape_and_images.py) | Fix Landscape page orientation (Rule 86) and Rule 49 image sizes (<= 411x288pt) across all 7 SDLC tabs. |
| [`gdocs_notes/format_step_doc.py`](../../engine/scripts/gdocs_notes/format_step_doc.py) | Helpers that format a step document. |
| [`gdocs_notes/insert_all_pillar_intros.py`](../../engine/scripts/gdocs_notes/insert_all_pillar_intros.py) | Inserts the introduction of every pillar. |
| [`gdocs_notes/insert_pillar5_intro.py`](../../engine/scripts/gdocs_notes/insert_pillar5_intro.py) | Inserts the introduction of pillar 5. |
| [`gdocs_notes/insert_tab_relationship_diagrams.py`](../../engine/scripts/gdocs_notes/insert_tab_relationship_diagrams.py) | Inserts relationship diagrams into tabs. |
| [`gdocs_notes/organize_fundamentals_drive.py`](../../engine/scripts/gdocs_notes/organize_fundamentals_drive.py) | Organize all 21 Google Docs inside Drive '1. Fundamentals' into per-topic subfolders. |
| [`gdocs_notes/polish_domain_hosting_universal.py`](../../engine/scripts/gdocs_notes/polish_domain_hosting_universal.py) | Retroactively apply ALL universal rules (Rules 44, 54, 56, 58, 63, 64, 82, 83, 88, 94) |
| [`gdocs_notes/read_dropdowns.py`](../../engine/scripts/gdocs_notes/read_dropdowns.py) | Reads the dropdown values of a document. |
| [`gdocs_notes/rebuild_master_outline_tab.py`](../../engine/scripts/gdocs_notes/rebuild_master_outline_tab.py) | Rebuilds the outline tab of the Master Index. |
| [`gdocs_notes/rename_lens1_headings.py`](../../engine/scripts/gdocs_notes/rename_lens1_headings.py) | Standardize all Lens 1 headings across Overview Google Docs to '4. Lens 1 — Follow ...' |
| [`gdocs_notes/reorder_fundamentals.py`](../../engine/scripts/gdocs_notes/reorder_fundamentals.py) | Rename the 12 Fundamentals Drive folders to 01.-12. in dependency order, |
| [`gdocs_notes/reorder_hld_tabs.py`](../../engine/scripts/gdocs_notes/reorder_hld_tabs.py) | Reorders and repairs blocks in the High-Level Design tabs. |
| [`gdocs_notes/reorder_note_steps.py`](../../engine/scripts/gdocs_notes/reorder_note_steps.py) | Puts the steps of a note into the standard order (rule 60). |
| [`gdocs_notes/replace_icon_tile_diagrams.py`](../../engine/scripts/gdocs_notes/replace_icon_tile_diagrams.py) | Replaces old icon-tile diagrams. |
| [`gdocs_notes/resume_pass2.py`](../../engine/scripts/gdocs_notes/resume_pass2.py) | Resumes an interrupted second pass. |
| [`gdocs_notes/run_wave.py`](../../engine/scripts/gdocs_notes/run_wave.py) | Runs a batch of note jobs. |
| [`gdocs_notes/split_all_remaining_multitabs.py`](../../engine/scripts/gdocs_notes/split_all_remaining_multitabs.py) | Split all remaining multi-tab / childTab Google Docs across Fundamentals: |
| [`gdocs_notes/split_networking_tabs.py`](../../engine/scripts/gdocs_notes/split_networking_tabs.py) | Split 0.0 Networking - Overview (0.1 - 0.6 tabs) into 6 separate Google Docs |
| [`gdocs_notes/style_1_3_tables_and_catalog.py`](../../engine/scripts/gdocs_notes/style_1_3_tables_and_catalog.py) | Styles the tables and catalog of note 1.3. |
| [`gdocs_notes/style_rule60_table.py`](../../engine/scripts/gdocs_notes/style_rule60_table.py) | Styles the rule 60 table. |
| [`gdocs_notes/update_ds_1_2_step1.py`](../../engine/scripts/gdocs_notes/update_ds_1_2_step1.py) | Updates step 1 of note 1.2 with its graph. |
| [`gdocs_notes/update_master_outline_api.py`](../../engine/scripts/gdocs_notes/update_master_outline_api.py) | Update API rows (1.5.1 - 1.5.6) in System Design — Master Outline & Document Directory (t.avot8g27g9t9). |
| [`gdocs_notes/update_master_outline_bcp.py`](../../engine/scripts/gdocs_notes/update_master_outline_bcp.py) | Add Backend Communication Design Patterns (1.5b.1 - 1.5b.11) to Master Outline (t.avot8g27g9t9). |
| [`gdocs_notes/update_master_outline_database.py`](../../engine/scripts/gdocs_notes/update_master_outline_database.py) | Update Master Outline (1ZQeIwLXWqNBSeZQJrwiWpcQGnssX2VdTemhMzWAVwdY, tab t.avot8g27g9t9) |
| [`gdocs_notes/update_master_outline_missing_udemy.py`](../../engine/scripts/gdocs_notes/update_master_outline_missing_udemy.py) | Add missing Udemy course topics (1.7.7 Backend Socket Execution Patterns, 1.8.1 SQL/ACID/COUNT(*) Perf) to Master Outline. |
| [`gdocs_notes/update_master_outline_move_serialization.py`](../../engine/scripts/gdocs_notes/update_master_outline_move_serialization.py) | Relocate 'Data Serialization, Encoding & Compression' from 1.13 to 1.0b right after 1.0a Data in Master Outline. |
| [`gdocs_notes/update_master_outline_sdlc.py`](../../engine/scripts/gdocs_notes/update_master_outline_sdlc.py) | Add SDLC (1.1.1 - 1.1.7) to System Design — Master Outline & Document Directory (t.avot8g27g9t9). |
| [`gdocs_notes/update_master_outline_testing.py`](../../engine/scripts/gdocs_notes/update_master_outline_testing.py) | Add Testing & Load Testing for Backend Systems (1.14.1 - 1.14.8) to Master Outline (t.avot8g27g9t9). |
| [`gdocs_notes/upgrade_cicd_overview_rules.py`](../../engine/scripts/gdocs_notes/upgrade_cicd_overview_rules.py) | Upgrade 0.0 CI/CD & Deployment - Overview (1WkfDTwRrOznKPdpYIyuPozaSOr7Jdt-ASE2K0ZXESR4) |
| [`gdocs_notes/upgrade_networking_01_06.py`](../../engine/scripts/gdocs_notes/upgrade_networking_01_06.py) | Retroactive Rule 56, 82, 83, and HTML Hygiene upgrade for Networking 0.1-0.6 HTML notes. |

### Note creation: one-time or single use (79)

| Script | Purpose |
|---|---|
| [`gdocs_notes/build_cd_addendum.py`](../../engine/scripts/gdocs_notes/build_cd_addendum.py) | Append-only 'Addendum A. Deployment Tools Compared (Tool-Neutral)' for note 0.3. |
| [`gdocs_notes/build_cicd_addendum.py`](../../engine/scripts/gdocs_notes/build_cicd_addendum.py) | Build the append-only 'Addendum A. CI/CD Tools Compared (Tool-Neutral)' for note 0.2. |
| [`gdocs_notes/build_coverage_matrix_html.py`](../../engine/scripts/gdocs_notes/build_coverage_matrix_html.py) | Builds the HTML of the Project Coverage Matrix (Master Outline vs the 14 FoodTown steps). |
| [`gdocs_notes/build_p2_lanesheet_html.py`](../../engine/scripts/gdocs_notes/build_p2_lanesheet_html.py) | Builds the HTML of the Case Study 2 (TinyLink) lane sheet. |
| [`gdocs_notes/build_p2_problem_html.py`](../../engine/scripts/gdocs_notes/build_p2_problem_html.py) | Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service). |
| [`gdocs_notes/build_p2s1_html.py`](../../engine/scripts/gdocs_notes/build_p2s1_html.py) | Builds the HTML of Case Study 2, Step 1 (The key). |
| [`gdocs_notes/build_p2s2_html.py`](../../engine/scripts/gdocs_notes/build_p2s2_html.py) | Builds the HTML of Case Study 2, Step 2 (The read path). |
| [`gdocs_notes/build_p2s3_html.py`](../../engine/scripts/gdocs_notes/build_p2s3_html.py) | Builds the HTML of Case Study 2, Step 3 (Time and abuse). |
| [`gdocs_notes/build_p2s4_html.py`](../../engine/scripts/gdocs_notes/build_p2s4_html.py) | Builds the HTML of Case Study 2, Step 4 (Counting clicks). |
| [`gdocs_notes/build_p2s5_html.py`](../../engine/scripts/gdocs_notes/build_p2s5_html.py) | Builds the HTML of Case Study 2, Step 5 (Ship and prove). |
| [`gdocs_notes/build_p3_lanesheet_html.py`](../../engine/scripts/gdocs_notes/build_p3_lanesheet_html.py) | Builds the HTML of the Case Study 3 (ChirpLine) lane sheet. |
| [`gdocs_notes/build_p3_problem_html.py`](../../engine/scripts/gdocs_notes/build_p3_problem_html.py) | Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service). |
| [`gdocs_notes/build_p3s1_html.py`](../../engine/scripts/gdocs_notes/build_p3s1_html.py) | Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service). |
| [`gdocs_notes/build_p3s2_html.py`](../../engine/scripts/gdocs_notes/build_p3s2_html.py) | Builds the HTML of the Case Study 2 problem note (TinyLink, a URL shortener and paste service). |
| [`gdocs_notes/build_p3s3_html.py`](../../engine/scripts/gdocs_notes/build_p3s3_html.py) | Builds the HTML of Case Study 3, Step 3 (the celebrity problem). |
| [`gdocs_notes/build_p3s4_html.py`](../../engine/scripts/gdocs_notes/build_p3s4_html.py) | Builds the HTML of Case Study 3, Step 4 (the follow graph). |
| [`gdocs_notes/build_p3s5_html.py`](../../engine/scripts/gdocs_notes/build_p3s5_html.py) | Builds the HTML of Case Study 3, Step 5 (ranking and pages). |
| [`gdocs_notes/build_p3s6_html.py`](../../engine/scripts/gdocs_notes/build_p3s6_html.py) | Builds the HTML of Case Study 3, Step 6 (media and notifications). |
| [`gdocs_notes/build_p3s7_html.py`](../../engine/scripts/gdocs_notes/build_p3s7_html.py) | Builds the HTML of Case Study 3, Step 7 (when it fails). |
| [`gdocs_notes/build_p3s8_html.py`](../../engine/scripts/gdocs_notes/build_p3s8_html.py) | Builds the HTML of Case Study 3, Step 8 (ship and prove). |
| [`gdocs_notes/build_p4_problem_html.py`](../../engine/scripts/gdocs_notes/build_p4_problem_html.py) | Builds the HTML of the Case Study 4 problem note (PingChat, chat and messaging). |
| [`gdocs_notes/build_p4s1_html.py`](../../engine/scripts/gdocs_notes/build_p4s1_html.py) | Builds the HTML of the Case Study 4, Step 1 (polling). |
| [`gdocs_notes/build_p4s2_html.py`](../../engine/scripts/gdocs_notes/build_p4s2_html.py) | Builds the HTML of the Case Study 4, Step 2 (persistent connections). |
| [`gdocs_notes/build_rwp2_docs.py`](../../engine/scripts/gdocs_notes/build_rwp2_docs.py) | Builds the HTML of the Project 2 (WordPress) planning docs. Usage: python build_rwp2_docs.py <outdir> |
| [`gdocs_notes/build_rwp2_stack.py`](../../engine/scripts/gdocs_notes/build_rwp2_stack.py) | Builds Project 2 doc 1.5 (technology stack and plugins) and its three diagrams. Usage: python build_rwp2_stack.py <outdir> |
| [`gdocs_notes/build_rwp2_start.py`](../../engine/scripts/gdocs_notes/build_rwp2_start.py) | Builds the HTML of the Project 2 WordPress getting-started checklist (doc 1.4). Usage: python build_rwp2_start.py <outdir> |
| [`gdocs_notes/build_rwp_docs.py`](../../engine/scripts/gdocs_notes/build_rwp_docs.py) | Builds the HTML of the Real-World Projects docs (Project 1 VMS x4, Project 2 x1). Usage: python build_rwp_docs.py <outdir> |
| [`gdocs_notes/build_step10_html.py`](../../engine/scripts/gdocs_notes/build_step10_html.py) | Builds the HTML of Step 10 (real-time tracking) for the Project series. |
| [`gdocs_notes/build_step11_html.py`](../../engine/scripts/gdocs_notes/build_step11_html.py) | Builds the HTML of Step 11 (money) for the Project series. |
| [`gdocs_notes/build_step12_html.py`](../../engine/scripts/gdocs_notes/build_step12_html.py) | Builds the HTML of Step 12 (when things fail) for the Project series. |
| [`gdocs_notes/build_step13_html.py`](../../engine/scripts/gdocs_notes/build_step13_html.py) | Builds the HTML of Step 13 (shipping safely) for the Project series. |
| [`gdocs_notes/build_step14_html.py`](../../engine/scripts/gdocs_notes/build_step14_html.py) | Builds the HTML of Step 14 (cost and final review) for the Project series. |
| [`gdocs_notes/build_step1_html.py`](../../engine/scripts/gdocs_notes/build_step1_html.py) | HTML page of the note "Step 1: The Problem and the Simplest System That Works". |
| [`gdocs_notes/build_step2_html.py`](../../engine/scripts/gdocs_notes/build_step2_html.py) | HTML page of the note "Step 2: Put FoodTown on the Internet". |
| [`gdocs_notes/build_step3_html.py`](../../engine/scripts/gdocs_notes/build_step3_html.py) | HTML page of the note "Step 3: Users and Security". |
| [`gdocs_notes/build_step4_html.py`](../../engine/scripts/gdocs_notes/build_step4_html.py) | HTML page of the note "Step 4: Slow Reads, Indexes and Caching". |
| [`gdocs_notes/build_step5_html.py`](../../engine/scripts/gdocs_notes/build_step5_html.py) | Builds the HTML of Step 5 (load balancer, stateless servers, scaling out) for the Project series. |
| [`gdocs_notes/build_step6_html.py`](../../engine/scripts/gdocs_notes/build_step6_html.py) | Builds the HTML of Step 6 (replication and sharding) for the Project series. |
| [`gdocs_notes/build_step7_html.py`](../../engine/scripts/gdocs_notes/build_step7_html.py) | Builds the HTML of Step 7 (queues, workers, retries, rate limiting) for the Project series. |
| [`gdocs_notes/build_step8_html.py`](../../engine/scripts/gdocs_notes/build_step8_html.py) | Builds the HTML of Step 8 (services, containers, Kubernetes) for the Project series. |
| [`gdocs_notes/build_step9_html.py`](../../engine/scripts/gdocs_notes/build_step9_html.py) | Builds the HTML of Step 9 (object storage, CDN, search) for the Project series. |
| [`gdocs_notes/build_system_design_resources.py`](../../engine/scripts/gdocs_notes/build_system_design_resources.py) | Build 'System Design Resources.docx' from a saved copy of an awesome-list README. |
| [`gdocs_notes/ingress_rule68_content.py`](../../engine/scripts/gdocs_notes/ingress_rule68_content.py) | Long-form Rule 68 prose blocks for Traffic Ingress notes (2.7, 2.2, 2.3, 2.4). |
| [`gdocs_notes/networking/build.py`](../../engine/scripts/gdocs_notes/networking/build.py) | Usage: python build.py <notes_module> <outdir> |
| [`gdocs_notes/networking/build_001.py`](../../engine/scripts/gdocs_notes/networking/build_001.py) | Builds note 0.0.1 and runs the rules gate. Usage: python build_001.py <outdir> |
| [`gdocs_notes/networking/definitions.py`](../../engine/scripts/gdocs_notes/networking/definitions.py) | Official definitions for the Networking notes (Rule 119). |
| [`gdocs_notes/networking/note_0_0_1_text.py`](../../engine/scripts/gdocs_notes/networking/note_0_0_1_text.py) | Text of note 0.0.1. Block format is described in full_lib.py. |
| [`gdocs_notes/networking/notes_001.py`](../../engine/scripts/gdocs_notes/networking/notes_001.py) | Content of one Networking note or a small group of notes. |
| [`gdocs_notes/networking/notes_002.py`](../../engine/scripts/gdocs_notes/networking/notes_002.py) | Content of one Networking note or a small group of notes. |
| [`gdocs_notes/networking/notes_005.py`](../../engine/scripts/gdocs_notes/networking/notes_005.py) | Content of one Networking note or a small group of notes. |
| [`gdocs_notes/networking/notes_008.py`](../../engine/scripts/gdocs_notes/networking/notes_008.py) | Content of one Networking note or a small group of notes. |
| [`gdocs_notes/rule63_prose_engine.py`](../../engine/scripts/gdocs_notes/rule63_prose_engine.py) | Rewrites note text into plain language (rule 63). |
| [`gdocs_notes/sdlc_22step_data.py`](../../engine/scripts/gdocs_notes/sdlc_22step_data.py) | Full 22-step content specifications for SDLC 0.1 - 0.7 (Rule 25, 37, 59, 68, 82, 92). |
| [`gdocs_notes/topic_2_10.py`](../../engine/scripts/gdocs_notes/topic_2_10.py) | Builds and publishes the note "2.10 Mutual TLS (mTLS)". |
| [`gdocs_notes/topic_2_2.py`](../../engine/scripts/gdocs_notes/topic_2_2.py) | Builds and publishes the note "2.2 Identification, authentication and authorization". |
| [`gdocs_notes/topic_2_3.py`](../../engine/scripts/gdocs_notes/topic_2_3.py) | Builds and publishes the note "2.3 The authentication factors". |
| [`gdocs_notes/topic_2_4.py`](../../engine/scripts/gdocs_notes/topic_2_4.py) | Builds and publishes the note "2.4 Password storage". |
| [`gdocs_notes/topic_2_5.py`](../../engine/scripts/gdocs_notes/topic_2_5.py) | Builds and publishes the note "2.5 Password policy and NIST 800-63B". |
| [`gdocs_notes/topic_2_6.py`](../../engine/scripts/gdocs_notes/topic_2_6.py) | Builds and publishes the note "2.6 Multi-factor authentication (MFA)". |
| [`gdocs_notes/topic_2_7.py`](../../engine/scripts/gdocs_notes/topic_2_7.py) | Builds and publishes the note "2.7 Passkeys (WebAuthn and FIDO2)". |
| [`gdocs_notes/topic_2_8.py`](../../engine/scripts/gdocs_notes/topic_2_8.py) | Builds and publishes the note "2.8 Account recovery". |
| [`gdocs_notes/topic_2_9.py`](../../engine/scripts/gdocs_notes/topic_2_9.py) | Builds and publishes the note "2.9 OS, SSH, Kerberos and database authentication". |
| [`gdocs_notes/topic_db_3_1.py`](../../engine/scripts/gdocs_notes/topic_db_3_1.py) | Builds and publishes the note "3.1 Choosing the Right Database (SQL vs. NoSQL Families)". |
| [`gdocs_notes/topic_ds_1_1.py`](../../engine/scripts/gdocs_notes/topic_ds_1_1.py) | Builds and publishes the note "1.1 What is a Distributed System?". |
| [`gdocs_notes/topic_ds_1_2.py`](../../engine/scripts/gdocs_notes/topic_ds_1_2.py) | Builds and publishes the note "1.2 Vertical vs. Horizontal Scaling (Amdahl's & USL)". |
| [`gdocs_notes/topic_ds_1_6.py`](../../engine/scripts/gdocs_notes/topic_ds_1_6.py) | Builds and publishes the note "1.6 CAP & PACELC Theorems". |
| [`gdocs_notes/topic_ingress_2_2.py`](../../engine/scripts/gdocs_notes/topic_ingress_2_2.py) | Builds and publishes the note "2.2 CDNs & Edge Caching (PoPs, Origin Shield, DSA, Edge Workers)". |
| [`gdocs_notes/topic_ingress_2_3.py`](../../engine/scripts/gdocs_notes/topic_ingress_2_3.py) | Builds and publishes the note "2.3 Layer 4 vs. Layer 7 Load Balancing & DSR". |
| [`gdocs_notes/topic_ingress_2_4.py`](../../engine/scripts/gdocs_notes/topic_ingress_2_4.py) | Builds and publishes the note "2.4 Load-Balancing Algorithms & Consistent Hashing". |
| [`gdocs_notes/topic_ingress_2_7.py`](../../engine/scripts/gdocs_notes/topic_ingress_2_7.py) | Builds and publishes the note "2.7 Distributed Rate Limiting & Load Shedding". |
| [`gdocs_notes/topic_msg_5_2.py`](../../engine/scripts/gdocs_notes/topic_msg_5_2.py) | Builds and publishes the note "5.2 Kafka Internals (Partitions, Consumer Groups, Zero-Copy)". |
| [`gdocs_notes/write_1_3_note_pass1.py`](../../engine/scripts/gdocs_notes/write_1_3_note_pass1.py) | First writing pass of note 1.3. |
| [`gdocs_notes/write_2_1_note_pass1.py`](../../engine/scripts/gdocs_notes/write_2_1_note_pass1.py) | First writing pass of note 2.1. |
| [`generate_chapter_markdowns.py`](../../engine/scripts/generate_chapter_markdowns.py) | Generates individual Markdown (.md) files for all 40 chapters of |
| [`generate_deep_patterns_catalog.py`](../../engine/scripts/generate_deep_patterns_catalog.py) | Generates the comprehensive, in-depth architectural patterns manual: |
| [`generate_graphical_patterns_catalog.py`](../../engine/scripts/generate_graphical_patterns_catalog.py) | Generates 003_complete_architectural_patterns_catalog.md |
| [`generate_polished_patterns_catalog.py`](../../engine/scripts/generate_polished_patterns_catalog.py) | Polishes 003_complete_architectural_patterns_catalog.md: |
| [`refactor_rich_chapters.py`](../../engine/scripts/refactor_rich_chapters.py) | Transforms all 40 chapters of umlBook into comprehensive, high-quality, |
| [`refactor_uml_chapters.py`](../../engine/scripts/refactor_uml_chapters.py) | Systematically refactors all 40 chapter markdown files in umlBook: |

### Publishing to Google: one-time or single use (13)

| Script | Purpose |
|---|---|
| [`gdocs_notes/populate_all_overviews.py`](../../engine/scripts/gdocs_notes/populate_all_overviews.py) | Populate all 13 folder Overview Google Docs (12 Fundamentals + Projects) per Rule 97: |
| [`gdocs_notes/populate_cicd_devops_overviews.py`](../../engine/scripts/gdocs_notes/populate_cicd_devops_overviews.py) | Populate 0.0 CI/CD & Deployment - Overview and 0.0 DevOps & SRE - Overview |
| [`gdocs_notes/publish_cicd_all_notes.py`](../../engine/scripts/gdocs_notes/publish_cicd_all_notes.py) | Publish all 4 full 22-step study notes inside 12. CI/CD & Deployment (0.1 - 0.4) |
| [`gdocs_notes/publish_domain_hosting_22step.py`](../../engine/scripts/gdocs_notes/publish_domain_hosting_22step.py) | Build & publish the complete 22-step study note for |
| [`gdocs_notes/publish_real_world_projects_overview.py`](../../engine/scripts/gdocs_notes/publish_real_world_projects_overview.py) | Populate 0.0 Real-World Projects - Overview (1-O7Z8mhemiJk2qNnvIX9RF4snJu5Whj4DC5lrMM2jX0) |
| [`gdocs_notes/publish_requirements_note.py`](../../engine/scripts/gdocs_notes/publish_requirements_note.py) | Publish the complete 22-step study note: |
| [`gdocs_notes/publish_requirements_series.py`](../../engine/scripts/gdocs_notes/publish_requirements_series.py) | Publish the complete System Requirements series (0.0 Overview + 0.1–0.6 Brain-First 22-Step notes) |
| [`gdocs_notes/publish_sdlc_22step.py`](../../engine/scripts/gdocs_notes/publish_sdlc_22step.py) | Rewrite all 7 SDLC tabs (0.1 - 0.7) in full 22-Step format with 11 Alex Xu diagrams & 5 tables each. |
| [`gdocs_notes/publish_sdlc_all.py`](../../engine/scripts/gdocs_notes/publish_sdlc_all.py) | Publish all 7 SDLC study-note tabs (0.1 - 0.7) to Google Doc 1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8. |
| [`gdocs_notes/publish_techstack_catalog.py`](../../engine/scripts/gdocs_notes/publish_techstack_catalog.py) | Publish 1.6.7 — 0.7 Technology Stack Selection (1324TP0Ddn97tmI4bvRkkXQOVGVI_pyx5VhkEG6lpgR0) |
| [`gdocs_notes/scaffold_database_docs.py`](../../engine/scripts/gdocs_notes/scaffold_database_docs.py) | Scaffold all 23 Google Docs (0.0-0.22) for the complete Database Fundamentals & Scaling series. |
| [`gdocs_notes/setup_bcp_docs_and_outline.py`](../../engine/scripts/gdocs_notes/setup_bcp_docs_and_outline.py) | Create 11 separate Google Docs (0.1 - 0.11) inside 2. Backend Communication Design Patterns folder |
| [`gdocs_notes/setup_folder_overviews.py`](../../engine/scripts/gdocs_notes/setup_folder_overviews.py) | Standardize 0.0 <Folder Name> - Overview Google Docs across all 12 Fundamentals folders. |

### Shared libraries: one-time or single use (1)

| Script | Purpose |
|---|---|
| [`gdocs_notes/doc_builder.py`](../../engine/scripts/gdocs_notes/doc_builder.py) | Helper for building documents. |

### Slides: note content (307)

| Script | Purpose |
|---|---|
| [`gdocs_notes/slides/story/n012_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s01.py) | Story animation for note 0.12, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n012_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s02.py) | Story animation for note 0.12, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n012_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s03.py) | Story animation for note 0.12, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n012_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s04.py) | Story animation for note 0.12, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n012_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s05.py) | Story animation for note 0.12, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n012_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s06.py) | Story animation for note 0.12, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n012_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s07.py) | Story animation for note 0.12, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n012_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s08.py) | Story animation for note 0.12, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n012_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s09.py) | Story animation for note 0.12, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n012_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s10.py) | Story animation for note 0.12, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n012_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s11.py) | Story animation for note 0.12, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n012_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s12.py) | Story animation for note 0.12, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n012_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s13.py) | Story animation for note 0.12, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n012_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s14.py) | Story animation for note 0.12, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n012_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s15.py) | Story animation for note 0.12, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n012_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s16.py) | Story animation for note 0.12, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n012_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s17.py) | Story animation for note 0.12, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n012_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s18.py) | Story animation for note 0.12, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n012_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s19.py) | Story animation for note 0.12, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n012_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s20.py) | Story animation for note 0.12, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n012_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s21.py) | Story animation for note 0.12, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n012_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n012_s22.py) | Story animation for note 0.12, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n018_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s01.py) | Story animation for note 0.18, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n018_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s02.py) | Story animation for note 0.18, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n018_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s03.py) | Story animation for note 0.18, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n018_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s04.py) | Story animation for note 0.18, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n018_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s05.py) | Story animation for note 0.18, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n018_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s06.py) | Story animation for note 0.18, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n018_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s07.py) | Story animation for note 0.18, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n018_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s08.py) | Story animation for note 0.18, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n018_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s09.py) | Story animation for note 0.18, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n018_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s10.py) | Story animation for note 0.18, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n018_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s11.py) | Story animation for note 0.18, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n018_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s12.py) | Story animation for note 0.18, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n018_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s13.py) | Story animation for note 0.18, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n018_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s14.py) | Story animation for note 0.18, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n018_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s15.py) | Story animation for note 0.18, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n018_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s16.py) | Story animation for note 0.18, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n018_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s17.py) | Story animation for note 0.18, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n018_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s18.py) | Story animation for note 0.18, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n018_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s19.py) | Story animation for note 0.18, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n018_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s20.py) | Story animation for note 0.18, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n018_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s21.py) | Story animation for note 0.18, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n018_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n018_s22.py) | Story animation for note 0.18, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n01_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s01.py) | Story animation for note 0.1, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n01_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s02.py) | Story animation for note 0.1, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n01_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s03.py) | Story animation for note 0.1, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n01_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s04.py) | Story animation for note 0.1, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n01_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s05.py) | Story animation for note 0.1, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n01_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s06.py) | Story animation for note 0.1, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n01_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s07.py) | Story animation for note 0.1, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n01_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s08.py) | Story animation for note 0.1, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n01_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s09.py) | Story animation for note 0.1, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n01_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s10.py) | Story animation for note 0.1, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n01_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s11.py) | Story animation for note 0.1, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n01_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s12.py) | Story animation for note 0.1, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n01_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s13.py) | Story animation for note 0.1, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n01_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s14.py) | Story animation for note 0.1, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n01_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s15.py) | Story animation for note 0.1, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n01_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s16.py) | Story animation for note 0.1, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n01_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s17.py) | Story animation for note 0.1, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n01_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s18.py) | Story animation for note 0.1, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n01_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s19.py) | Story animation for note 0.1, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n01_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s20.py) | Story animation for note 0.1, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n01_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s21.py) | Story animation for note 0.1, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n01_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n01_s22.py) | Story animation for note 0.1, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n020_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s01.py) | Story animation for note 0.20, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n020_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s02.py) | Story animation for note 0.20, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n020_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s03.py) | Story animation for note 0.20, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n020_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s04.py) | Story animation for note 0.20, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n020_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s05.py) | Story animation for note 0.20, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n020_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s06.py) | Story animation for note 0.20, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n020_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s07.py) | Story animation for note 0.20, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n020_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s08.py) | Story animation for note 0.20, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n020_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s09.py) | Story animation for note 0.20, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n020_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s10.py) | Story animation for note 0.20, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n020_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s11.py) | Story animation for note 0.20, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n020_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s12.py) | Story animation for note 0.20, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n020_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s13.py) | Story animation for note 0.20, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n020_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s14.py) | Story animation for note 0.20, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n020_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s15.py) | Story animation for note 0.20, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n020_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s16.py) | Story animation for note 0.20, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n020_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s17.py) | Story animation for note 0.20, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n020_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s18.py) | Story animation for note 0.20, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n020_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s19.py) | Story animation for note 0.20, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n020_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s20.py) | Story animation for note 0.20, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n020_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s21.py) | Story animation for note 0.20, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n020_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n020_s22.py) | Story animation for note 0.20, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n021_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s01.py) | Story animation for note 0.2.1, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n021_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s02.py) | Story animation for note 0.2.1, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n021_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s03.py) | Story animation for note 0.2.1, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n021_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s04.py) | Story animation for note 0.2.1, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n021_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s05.py) | Story animation for note 0.2.1, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n021_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s06.py) | Story animation for note 0.2.1, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n021_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s07.py) | Story animation for note 0.2.1, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n021_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s08.py) | Story animation for note 0.2.1, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n021_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s09.py) | Story animation for note 0.2.1, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n021_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s10.py) | Story animation for note 0.2.1, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n021_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s11.py) | Story animation for note 0.2.1, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n021_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s12.py) | Story animation for note 0.2.1, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n021_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s13.py) | Story animation for note 0.2.1, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n021_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s14.py) | Story animation for note 0.2.1, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n021_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s15.py) | Story animation for note 0.2.1, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n021_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s16.py) | Story animation for note 0.2.1, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n021_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s17.py) | Story animation for note 0.2.1, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n021_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s18.py) | Story animation for note 0.2.1, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n021_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s19.py) | Story animation for note 0.2.1, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n021_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s20.py) | Story animation for note 0.2.1, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n021_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s21.py) | Story animation for note 0.2.1, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n021_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n021_s22.py) | Story animation for note 0.2.1, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n023_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s01.py) | Story animation for note 0.23, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n023_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s02.py) | Story animation for note 0.23, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n023_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s03.py) | Story animation for note 0.23, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n023_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s04.py) | Story animation for note 0.23, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n023_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s05.py) | Story animation for note 0.23, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n023_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s06.py) | Story animation for note 0.23, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n023_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s07.py) | Story animation for note 0.23, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n023_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s08.py) | Story animation for note 0.23, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n023_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s09.py) | Story animation for note 0.23, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n023_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s10.py) | Story animation for note 0.23, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n023_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s11.py) | Story animation for note 0.23, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n023_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s12.py) | Story animation for note 0.23, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n023_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s13.py) | Story animation for note 0.23, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n023_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s14.py) | Story animation for note 0.23, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n023_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s15.py) | Story animation for note 0.23, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n023_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s16.py) | Story animation for note 0.23, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n023_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s17.py) | Story animation for note 0.23, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n023_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s18.py) | Story animation for note 0.23, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n023_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s19.py) | Story animation for note 0.23, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n023_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s20.py) | Story animation for note 0.23, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n023_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s21.py) | Story animation for note 0.23, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n023_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n023_s22.py) | Story animation for note 0.23, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n027_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s01.py) | Story animation for note 0.27, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n027_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s02.py) | Story animation for note 0.27, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n027_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s03.py) | Story animation for note 0.27, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n027_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s04.py) | Story animation for note 0.27, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n027_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s05.py) | Story animation for note 0.27, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n027_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s06.py) | Story animation for note 0.27, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n027_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s07.py) | Story animation for note 0.27, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n027_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s08.py) | Story animation for note 0.27, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n027_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s09.py) | Story animation for note 0.27, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n027_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s10.py) | Story animation for note 0.27, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n027_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s11.py) | Story animation for note 0.27, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n027_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s12.py) | Story animation for note 0.27, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n027_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s13.py) | Story animation for note 0.27, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n027_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s14.py) | Story animation for note 0.27, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n027_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s15.py) | Story animation for note 0.27, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n027_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s16.py) | Story animation for note 0.27, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n027_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s17.py) | Story animation for note 0.27, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n027_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s18.py) | Story animation for note 0.27, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n027_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s19.py) | Story animation for note 0.27, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n027_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s20.py) | Story animation for note 0.27, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n027_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s21.py) | Story animation for note 0.27, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n027_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n027_s22.py) | Story animation for note 0.27, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n028_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s01.py) | Story animation for note 0.28, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n028_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s02.py) | Story animation for note 0.28, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n028_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s03.py) | Story animation for note 0.28, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n028_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s04.py) | Story animation for note 0.28, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n028_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s05.py) | Story animation for note 0.28, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n028_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s06.py) | Story animation for note 0.28, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n028_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s07.py) | Story animation for note 0.28, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n028_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s08.py) | Story animation for note 0.28, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n028_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s09.py) | Story animation for note 0.28, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n028_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s10.py) | Story animation for note 0.28, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n028_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s11.py) | Story animation for note 0.28, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n028_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s12.py) | Story animation for note 0.28, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n028_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s13.py) | Story animation for note 0.28, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n028_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s14.py) | Story animation for note 0.28, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n028_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s15.py) | Story animation for note 0.28, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n028_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s16.py) | Story animation for note 0.28, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n028_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s17.py) | Story animation for note 0.28, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n028_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s18.py) | Story animation for note 0.28, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n028_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s19.py) | Story animation for note 0.28, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n028_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s20.py) | Story animation for note 0.28, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n028_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s21.py) | Story animation for note 0.28, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n028_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n028_s22.py) | Story animation for note 0.28, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n032_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s01.py) | Story animation for note 0.3.2, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n032_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s02.py) | Story animation for note 0.3.2, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n032_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s03.py) | Story animation for note 0.3.2, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n032_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s04.py) | Story animation for note 0.3.2, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n032_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s05.py) | Story animation for note 0.3.2, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n032_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s06.py) | Story animation for note 0.3.2, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n032_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s07.py) | Story animation for note 0.3.2, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n032_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s08.py) | Story animation for note 0.3.2, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n032_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s09.py) | Story animation for note 0.3.2, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n032_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s10.py) | Story animation for note 0.3.2, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n032_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s11.py) | Story animation for note 0.3.2, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n032_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s12.py) | Story animation for note 0.3.2, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n032_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s13.py) | Story animation for note 0.3.2, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n032_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s14.py) | Story animation for note 0.3.2, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n032_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s15.py) | Story animation for note 0.3.2, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n032_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s16.py) | Story animation for note 0.3.2, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n032_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s17.py) | Story animation for note 0.3.2, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n032_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s18.py) | Story animation for note 0.3.2, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n032_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s19.py) | Story animation for note 0.3.2, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n032_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s20.py) | Story animation for note 0.3.2, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n032_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s21.py) | Story animation for note 0.3.2, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n032_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n032_s22.py) | Story animation for note 0.3.2, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n041_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s01.py) | Story animation for note 0.4.1, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n041_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s02.py) | Story animation for note 0.4.1, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n041_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s03.py) | Story animation for note 0.4.1, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n041_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s04.py) | Story animation for note 0.4.1, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n041_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s05.py) | Story animation for note 0.4.1, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n041_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s06.py) | Story animation for note 0.4.1, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n041_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s07.py) | Story animation for note 0.4.1, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n041_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s08.py) | Story animation for note 0.4.1, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n041_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s09.py) | Story animation for note 0.4.1, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n041_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s10.py) | Story animation for note 0.4.1, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n041_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s11.py) | Story animation for note 0.4.1, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n041_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s12.py) | Story animation for note 0.4.1, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n041_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s13.py) | Story animation for note 0.4.1, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n041_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s14.py) | Story animation for note 0.4.1, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n041_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s15.py) | Story animation for note 0.4.1, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n041_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s16.py) | Story animation for note 0.4.1, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n041_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s17.py) | Story animation for note 0.4.1, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n041_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s18.py) | Story animation for note 0.4.1, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n041_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s19.py) | Story animation for note 0.4.1, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n041_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s20.py) | Story animation for note 0.4.1, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n041_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s21.py) | Story animation for note 0.4.1, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n041_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n041_s22.py) | Story animation for note 0.4.1, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n04_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s02.py) | Story animation for note 0.4, section 2. Rule 125. |
| [`gdocs_notes/slides/story/n04_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s03.py) | Story animation for note 0.4, section 3. Rule 125. |
| [`gdocs_notes/slides/story/n04_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s04.py) | Story animation for note 0.4, section 4. Rule 125. |
| [`gdocs_notes/slides/story/n04_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s05.py) | Story animation for note 0.4, section 5. Rule 125. |
| [`gdocs_notes/slides/story/n04_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s06.py) | Story animation for note 0.4, section 6. Rule 125. |
| [`gdocs_notes/slides/story/n04_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s07.py) | Story animation for note 0.4, section 7. Rule 125. |
| [`gdocs_notes/slides/story/n04_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s08.py) | Story animation for note 0.4, section 8. Rule 125. |
| [`gdocs_notes/slides/story/n04_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s09.py) | Story animation for note 0.4, section 9. Rule 125. |
| [`gdocs_notes/slides/story/n04_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s10.py) | Story animation for note 0.4, section 10. Rule 125. |
| [`gdocs_notes/slides/story/n04_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s11.py) | Story animation for note 0.4, section 11. Rule 125. |
| [`gdocs_notes/slides/story/n04_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s12.py) | Story animation for note 0.4, section 12. Rule 125. |
| [`gdocs_notes/slides/story/n04_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s13.py) | Story animation for note 0.4, section 13. Rule 125. |
| [`gdocs_notes/slides/story/n04_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s14.py) | Story animation for note 0.4, section 14. Rule 125. |
| [`gdocs_notes/slides/story/n04_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s15.py) | Story animation for note 0.4, section 15. Rule 125. |
| [`gdocs_notes/slides/story/n04_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s16.py) | Story animation for note 0.4, section 16. Rule 125. |
| [`gdocs_notes/slides/story/n04_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s17.py) | Story animation for note 0.4, section 17. Rule 125. |
| [`gdocs_notes/slides/story/n04_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s18.py) | Story animation for note 0.4, section 18. Rule 125. |
| [`gdocs_notes/slides/story/n04_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s19.py) | Story animation for note 0.4, section 19. Rule 125. |
| [`gdocs_notes/slides/story/n04_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s20.py) | Story animation for note 0.4, section 20. Rule 125. |
| [`gdocs_notes/slides/story/n04_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s21.py) | Story animation for note 0.4, section 21. Rule 125. |
| [`gdocs_notes/slides/story/n04_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n04_s22.py) | Story animation for note 0.4, section 22. Rule 125. |
| [`gdocs_notes/slides/story/n063_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s01.py) | Story animation for note 0.6.3, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n063_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s02.py) | Story animation for note 0.6.3, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n063_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s03.py) | Story animation for note 0.6.3, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n063_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s04.py) | Story animation for note 0.6.3, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n063_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s05.py) | Story animation for note 0.6.3, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n063_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s06.py) | Story animation for note 0.6.3, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n063_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s07.py) | Story animation for note 0.6.3, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n063_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s08.py) | Story animation for note 0.6.3, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n063_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s09.py) | Story animation for note 0.6.3, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n063_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s10.py) | Story animation for note 0.6.3, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n063_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s11.py) | Story animation for note 0.6.3, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n063_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s12.py) | Story animation for note 0.6.3, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n063_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s13.py) | Story animation for note 0.6.3, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n063_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s14.py) | Story animation for note 0.6.3, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n063_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s15.py) | Story animation for note 0.6.3, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n063_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s16.py) | Story animation for note 0.6.3, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n063_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s17.py) | Story animation for note 0.6.3, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n063_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s18.py) | Story animation for note 0.6.3, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n063_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s19.py) | Story animation for note 0.6.3, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n063_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s20.py) | Story animation for note 0.6.3, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n063_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s21.py) | Story animation for note 0.6.3, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n063_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n063_s22.py) | Story animation for note 0.6.3, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n064_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s01.py) | Story animation for note 0.6.4, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n064_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s02.py) | Story animation for note 0.6.4, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n064_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s03.py) | Story animation for note 0.6.4, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n064_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s04.py) | Story animation for note 0.6.4, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n064_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s05.py) | Story animation for note 0.6.4, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n064_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s06.py) | Story animation for note 0.6.4, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n064_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s07.py) | Story animation for note 0.6.4, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n064_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s08.py) | Story animation for note 0.6.4, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n064_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s09.py) | Story animation for note 0.6.4, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n064_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s10.py) | Story animation for note 0.6.4, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n064_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s11.py) | Story animation for note 0.6.4, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n064_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s12.py) | Story animation for note 0.6.4, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n064_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s13.py) | Story animation for note 0.6.4, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n064_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s14.py) | Story animation for note 0.6.4, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n064_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s15.py) | Story animation for note 0.6.4, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n064_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s16.py) | Story animation for note 0.6.4, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n064_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s17.py) | Story animation for note 0.6.4, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n064_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s18.py) | Story animation for note 0.6.4, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n064_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s19.py) | Story animation for note 0.6.4, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n064_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s20.py) | Story animation for note 0.6.4, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n064_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s21.py) | Story animation for note 0.6.4, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n064_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n064_s22.py) | Story animation for note 0.6.4, section 22: References. Rule 125. |
| [`gdocs_notes/slides/story/n06_s01.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s01.py) | Story animation for note 0.6, section 1: The problem it solves. Rule 125. |
| [`gdocs_notes/slides/story/n06_s02.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s02.py) | Story animation for note 0.6, section 2: Real-life analogy. Rule 125. |
| [`gdocs_notes/slides/story/n06_s03.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s03.py) | Story animation for note 0.6, section 3: Before you start: the basics. Rule 125. |
| [`gdocs_notes/slides/story/n06_s04.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s04.py) | Story animation for note 0.6, section 4: The concept in detail. Rule 125. |
| [`gdocs_notes/slides/story/n06_s05.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s05.py) | Story animation for note 0.6, section 5: Concept Buildup: From Zero to Scale. Rule 125. |
| [`gdocs_notes/slides/story/n06_s06.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s06.py) | Story animation for note 0.6, section 6: Where it fits in system design. Rule 125. |
| [`gdocs_notes/slides/story/n06_s07.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s07.py) | Story animation for note 0.6, section 7: The parts. Rule 125. |
| [`gdocs_notes/slides/story/n06_s08.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s08.py) | Story animation for note 0.6, section 8: How the parts cooperate. Rule 125. |
| [`gdocs_notes/slides/story/n06_s09.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s09.py) | Story animation for note 0.6, section 9: Real-world example. Rule 125. |
| [`gdocs_notes/slides/story/n06_s10.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s10.py) | Story animation for note 0.6, section 10: Where you will use it. Rule 125. |
| [`gdocs_notes/slides/story/n06_s11.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s11.py) | Story animation for note 0.6, section 11: What happens inside the tools. Rule 125. |
| [`gdocs_notes/slides/story/n06_s12.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s12.py) | Story animation for note 0.6, section 12: See it in code. Rule 125. |
| [`gdocs_notes/slides/story/n06_s13.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s13.py) | Story animation for note 0.6, section 13: Error handling and testing. Rule 125. |
| [`gdocs_notes/slides/story/n06_s14.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s14.py) | Story animation for note 0.6, section 14: Going deeper. Rule 125. |
| [`gdocs_notes/slides/story/n06_s15.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s15.py) | Story animation for note 0.6, section 15: Origin and why it has this name. Rule 125. |
| [`gdocs_notes/slides/story/n06_s16.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s16.py) | Story animation for note 0.6, section 16: How it breaks at 3 AM. Rule 125. |
| [`gdocs_notes/slides/story/n06_s17.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s17.py) | Story animation for note 0.6, section 17: Common beginner mistakes. Rule 125. |
| [`gdocs_notes/slides/story/n06_s18.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s18.py) | Story animation for note 0.6, section 18: Close relatives. Rule 125. |
| [`gdocs_notes/slides/story/n06_s19.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s19.py) | Story animation for note 0.6, section 19: When to use it and trade-offs. Rule 125. |
| [`gdocs_notes/slides/story/n06_s20.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s20.py) | Story animation for note 0.6, section 20: Questions an interviewer may ask. Rule 125. |
| [`gdocs_notes/slides/story/n06_s21.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s21.py) | Story animation for note 0.6, section 21: Check yourself. Rule 125. |
| [`gdocs_notes/slides/story/n06_s22.py`](../../engine/scripts/gdocs_notes/slides/story/n06_s22.py) | Story animation for note 0.6, section 22: References. Rule 125. |

### Sources and ingestion: one-time or single use (4)

| Script | Purpose |
|---|---|
| [`extract_chapters.py`](../../engine/scripts/extract_chapters.py) | Parses and generates comprehensive markdown files for all 40 chapters of |
| [`extract_highres_book_images.py`](../../engine/scripts/extract_highres_book_images.py) | Extracts ultra-high-resolution (2000+ px) lossless raster images directly |
| [`gdocs_notes/networking/find_photos.py`](../../engine/scripts/gdocs_notes/networking/find_photos.py) | Finds real photos on Wikimedia Commons with their credit lines (Rule 111). |
| [`vectorize_book_images.py`](../../engine/scripts/vectorize_book_images.py) | Extracts and converts all images from '[BEST] UML Diagramming.pdf' |

### Watchers and repo tools: one-time or single use (3)

| Script | Purpose |
|---|---|
| [`scaffold_engine.py`](../../engine/scripts/scaffold_engine.py) | Automated Query Subfolder Creator & Real-Time Directory Watcher |
| [`watch_chatlog.py`](../../engine/scripts/watch_chatlog.py) | Watcher for chat/chatLog.md. |
| [`finish_folder_rename.ps1`](../../engine/scripts/finish_folder_rename.ps1) | Renamed the old local folder to Multi-Agent-Notebook. |

Descriptions for scripts that have none of their own were worked out from their names and code.
