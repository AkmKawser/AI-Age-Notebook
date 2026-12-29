# Script catalog (2026-12-25)

What each script does, and why: [documentation/scripts/SCRIPTS.md](../documentation/scripts/SCRIPTS.md).

Scripts that read the subject settings in `engine/subjects/`: `subject.py`, `note_md.py`, `note_deck.py`, `check_index_sync.py`, `add_source_link.py`.

598 scripts. The full list, one row per file, is in [scripts_catalog.csv](scripts_catalog.csv).
The groups come from file names, docstrings and imports, so check a row before relying on it.

| Category | All | Core (reused) | Core with something hard-coded |
|---|---|---|---|
| Checking | 28 | 11 | 3 |
| Note creation | 92 | 7 | 2 |
| Diagrams and pictures | 77 | 13 | 3 |
| Slides | 313 | 6 | 0 |
| Publishing to Google | 13 | 0 | 0 |
| Editing existing docs and Drive | 61 | 4 | 3 |
| Watchers and repo tools | 10 | 7 | 1 |
| Sources and ingestion | 14 | 9 | 2 |
| Shared libraries | 4 | 3 | 3 |
| **Total** | **626** | **60** | **17** |

"Hard-coded" only detects IDs, subject names and topic folders written in the file. A script marked `nothing` can still assume the System Design note layout.

## Core scripts

### Checking

| Script | Hard-coded |
|---|---|
| `audit_rendering.py` | nothing |
| `gdocs_notes/audit_all_tables_live.py` | nothing |
| `gdocs_notes/audit_tab_universal_rules.py` | Doc tab ID |
| `gdocs_notes/audit_universal.py` | Doc tab ID |
| `gdocs_notes/check_and_fix_doc_rules.py` | nothing |
| `gdocs_notes/check_index_sync.py` | subject name |
| `gdocs_notes/html_depth_gate.py` | nothing |
| `gdocs_notes/note_quality_gate.py` | nothing |
| `note_learning.py` | nothing |
| `watch_diagram_overlap.py` | nothing |
| `watch_rules_gate.py` | nothing |

### Note creation

| Script | Hard-coded |
|---|---|
| `gdocs_notes/build_hld_outline_tab.py` | Doc/folder ID, subject name, Doc tab ID |
| `gdocs_notes/generate_gdocs_portal_docx.py` | Doc/folder ID, subject name, Doc tab ID |
| `gdocs_notes/html_note_base.py` | nothing |
| `gdocs_notes/networking/full_lib.py` | nothing |
| `gdocs_notes/networking/net_lib.py` | nothing |
| `gdocs_notes/networking/note_0_0_1.py` | nothing |
| `gdocs_notes/networking/note_md.py` | nothing |

### Diagrams and pictures

| Script | Hard-coded |
|---|---|
| `alex_xu_diagrams.py` | subject name |
| `alex_xu_patterns.py` | nothing |
| `create_diagram_script.py` | subject name |
| `gdocs_notes/build_step_by_step_diagrams.py` | nothing |
| `gdocs_notes/claude_icon_tiles.py` | nothing |
| `gdocs_notes/svg_helpers.py` | nothing |
| `prepare_doc_for_sync.py` | topic folders |

### Slides

| Script | Hard-coded |
|---|---|
| `gdocs_notes/slides/check_deck.ps1` | nothing |
| `gdocs_notes/slides/note_deck.py` | nothing |
| `gdocs_notes/slides/scenes.py` | nothing |
| `gdocs_notes/slides/slide_lib.py` | nothing |
| `gdocs_notes/slides/story/n04_s01.py` | nothing |
| `gdocs_notes/slides/story/story_kit.py` | nothing |

### Editing existing docs and Drive

| Script | Hard-coded |
|---|---|
| `gdocs_notes/enforce_rule45_media.py` | Doc/folder ID, Doc tab ID |
| `gdocs_notes/replace_claude_relationship_graphs.py` | Doc tab ID |
| `gdocs_notes/sync_written_to_outline_tabs.py` | Doc tab ID |

### Watchers and repo tools

| Script | Hard-coded |
|---|---|
| `start_watchers.ps1` | nothing |
| `suggest_commit_msg.py` | nothing |
| `watch_agent_activity.py` | nothing |
| `watch_diagram_store.py` | nothing |
| `watch_github_autopush.py` | subject name |
| `watch_universal_rules.py` | nothing |

### Sources and ingestion

| Script | Hard-coded |
|---|---|
| `add_source_link.py` | nothing |
| `extract_source_text.py` | nothing |
| `gdocs_notes/extract_topic_images.py` | nothing |
| `route_books.py` | subject name, topic folders |
| `test_add_source_link.py` | nothing |
| `watch_books_inbox.py` | subject name |

### Shared libraries

| Script | Hard-coded |
|---|---|
| `gdocs_notes/gdocs_manifest.py` | Doc tab ID |
| `gdocs_notes/note_engine.py` | Doc/folder ID, Doc tab ID |
| `subject.py` | subject name |

- `engine/scripts/audit_master_sheet.py` — Permanent read-only health auditor for the Master Sheet (`--xlsx` mode with bare PowerShell `gdrive readonly export`); verifies zero formula errors, dropdown coverage (`F/G/I/J`), zero stray dropdowns (`B/D/E/K:M`), no retired `Overview` dropdown option, `/present` Slides links, `Dashboard` reconciliation, and `_SearchIndex` freshness.
