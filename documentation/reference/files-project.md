# Project files (rules, documentation, architecture, chat, settings)

209 files. Written by `engine/scripts/watch_documentation.py`; do not edit.

## `(repository root)/`

Project-wide files.

| File | Purpose | Use case |
|---|---|---|
| `.gitignore` | Names the files Git must not publish | Keeps private sources and caches out of the public repository |
| `AGENTS.md` | Instructions every AI agent follows in this repository | Read at the start of each session by Claude Code, Antigravity and other agents |
| `ALEX_XU_STYLE.md` | Note: ALEX XU STYLE | Read for this topic |
| `CLAUDE.md` | Points Claude Code to AGENTS.md | Lets Claude Code load the shared instructions |
| `LICENSE` | Copyright terms: all rights reserved | States that the work may not be copied or reused |
| `README.md` | The project's front page: what it is, how it is laid out, the watchers | First page a visitor reads on GitHub |

## `.agents/`

| File | Purpose | Use case |
|---|---|---|
| `hooks.json` | Hooks that run for Antigravity | Sends it live updates and applies the checks |

## `.agents_live/`

| File | Purpose | Use case |
|---|---|---|
| `FEED.md` | Note: FEED | Read for this topic |
| `architecture_state.json` | Data or settings: Architecture state | Read by the script of the same area |
| `cursor-antigravity-0158f5cd-a65.json` | Data or settings: Cursor antigravity 0158f5cd a65 | Read by the script of the same area |
| `cursor-antigravity-06888a0f-0c8.json` | Data or settings: Cursor antigravity 06888a0f 0c8 | Read by the script of the same area |
| `cursor-antigravity-07724e92-21c.json` | Data or settings: Cursor antigravity 07724e92 21c | Read by the script of the same area |
| `cursor-antigravity-07870119-313.json` | Data or settings: Cursor antigravity 07870119 313 | Read by the script of the same area |
| `cursor-antigravity-09a81f0b-ce5.json` | Data or settings: Cursor antigravity 09a81f0b ce5 | Read by the script of the same area |
| `cursor-antigravity-09b4204b-efd.json` | Data or settings: Cursor antigravity 09b4204b efd | Read by the script of the same area |
| `cursor-antigravity-0bc7f3e6-6f4.json` | Data or settings: Cursor antigravity 0bc7f3e6 6f4 | Read by the script of the same area |
| `cursor-antigravity-0c0a905d-b23.json` | Data or settings: Cursor antigravity 0c0a905d b23 | Read by the script of the same area |
| `cursor-antigravity-0cb29491-8e1.json` | Data or settings: Cursor antigravity 0cb29491 8e1 | Read by the script of the same area |
| `cursor-antigravity-108f539d-844.json` | Data or settings: Cursor antigravity 108f539d 844 | Read by the script of the same area |
| `cursor-antigravity-113ddad3-b92.json` | Data or settings: Cursor antigravity 113ddad3 b92 | Read by the script of the same area |
| `cursor-antigravity-12982bee-429.json` | Data or settings: Cursor antigravity 12982bee 429 | Read by the script of the same area |
| `cursor-antigravity-148c56ad-d8e.json` | Data or settings: Cursor antigravity 148c56ad d8e | Read by the script of the same area |
| `cursor-antigravity-18d80574-010.json` | Data or settings: Cursor antigravity 18d80574 010 | Read by the script of the same area |
| `cursor-antigravity-1a466b63-a30.json` | Data or settings: Cursor antigravity 1a466b63 a30 | Read by the script of the same area |
| `cursor-antigravity-1a7d74bb-57c.json` | Data or settings: Cursor antigravity 1a7d74bb 57c | Read by the script of the same area |
| `cursor-antigravity-1bfb5714-28e.json` | Data or settings: Cursor antigravity 1bfb5714 28e | Read by the script of the same area |
| `cursor-antigravity-217e019e-0e4.json` | Data or settings: Cursor antigravity 217e019e 0e4 | Read by the script of the same area |
| `cursor-antigravity-263025cd-953.json` | Data or settings: Cursor antigravity 263025cd 953 | Read by the script of the same area |
| `cursor-antigravity-266af513-374.json` | Data or settings: Cursor antigravity 266af513 374 | Read by the script of the same area |
| `cursor-antigravity-286b632b-2d3.json` | Data or settings: Cursor antigravity 286b632b 2d3 | Read by the script of the same area |
| `cursor-antigravity-288248c1-b37.json` | Data or settings: Cursor antigravity 288248c1 b37 | Read by the script of the same area |
| `cursor-antigravity-2b4e8a67-041.json` | Data or settings: Cursor antigravity 2b4e8a67 041 | Read by the script of the same area |
| `cursor-antigravity-2c2d7360-674.json` | Data or settings: Cursor antigravity 2c2d7360 674 | Read by the script of the same area |
| `cursor-antigravity-2c8f00f2-106.json` | Data or settings: Cursor antigravity 2c8f00f2 106 | Read by the script of the same area |
| `cursor-antigravity-2d5f4fe7-12a.json` | Data or settings: Cursor antigravity 2d5f4fe7 12a | Read by the script of the same area |
| `cursor-antigravity-2fa298fe-2af.json` | Data or settings: Cursor antigravity 2fa298fe 2af | Read by the script of the same area |
| `cursor-antigravity-341d9db5-ae6.json` | Data or settings: Cursor antigravity 341d9db5 ae6 | Read by the script of the same area |
| `cursor-antigravity-374c70d5-8f8.json` | Data or settings: Cursor antigravity 374c70d5 8f8 | Read by the script of the same area |
| `cursor-antigravity-37ec174e-737.json` | Data or settings: Cursor antigravity 37ec174e 737 | Read by the script of the same area |
| `cursor-antigravity-3ae55bb0-cd2.json` | Data or settings: Cursor antigravity 3ae55bb0 cd2 | Read by the script of the same area |
| `cursor-antigravity-3d6935a3-6fe.json` | Data or settings: Cursor antigravity 3d6935a3 6fe | Read by the script of the same area |
| `cursor-antigravity-3d9e0589-9f0.json` | Data or settings: Cursor antigravity 3d9e0589 9f0 | Read by the script of the same area |
| `cursor-antigravity-404a326a-7f3.json` | Data or settings: Cursor antigravity 404a326a 7f3 | Read by the script of the same area |
| `cursor-antigravity-40664ead-2c4.json` | Data or settings: Cursor antigravity 40664ead 2c4 | Read by the script of the same area |
| `cursor-antigravity-40d5b18e-a05.json` | Data or settings: Cursor antigravity 40d5b18e a05 | Read by the script of the same area |
| `cursor-antigravity-40f77646-ff4.json` | Data or settings: Cursor antigravity 40f77646 ff4 | Read by the script of the same area |
| `cursor-antigravity-411fa8c1-452.json` | Data or settings: Cursor antigravity 411fa8c1 452 | Read by the script of the same area |
| `cursor-antigravity-4913b7c6-582.json` | Data or settings: Cursor antigravity 4913b7c6 582 | Read by the script of the same area |
| `cursor-antigravity-507e88bd-453.json` | Data or settings: Cursor antigravity 507e88bd 453 | Read by the script of the same area |
| `cursor-antigravity-508075a5-e30.json` | Data or settings: Cursor antigravity 508075a5 e30 | Read by the script of the same area |
| `cursor-antigravity-5248e146-292.json` | Data or settings: Cursor antigravity 5248e146 292 | Read by the script of the same area |
| `cursor-antigravity-555deb86-ce4.json` | Data or settings: Cursor antigravity 555deb86 ce4 | Read by the script of the same area |
| `cursor-antigravity-55d6246a-2d7.json` | Data or settings: Cursor antigravity 55d6246a 2d7 | Read by the script of the same area |
| `cursor-antigravity-56fca78a-762.json` | Data or settings: Cursor antigravity 56fca78a 762 | Read by the script of the same area |
| `cursor-antigravity-5a9a0316-94b.json` | Data or settings: Cursor antigravity 5a9a0316 94b | Read by the script of the same area |
| `cursor-antigravity-60568508-220.json` | Data or settings: Cursor antigravity 60568508 220 | Read by the script of the same area |
| `cursor-antigravity-61a2bfd0-546.json` | Data or settings: Cursor antigravity 61a2bfd0 546 | Read by the script of the same area |
| `cursor-antigravity-6b939918-05b.json` | Data or settings: Cursor antigravity 6b939918 05b | Read by the script of the same area |
| `cursor-antigravity-6be52162-b31.json` | Data or settings: Cursor antigravity 6be52162 b31 | Read by the script of the same area |
| `cursor-antigravity-6be76423-f1b.json` | Data or settings: Cursor antigravity 6be76423 f1b | Read by the script of the same area |
| `cursor-antigravity-6c18b3b1-176.json` | Data or settings: Cursor antigravity 6c18b3b1 176 | Read by the script of the same area |
| `cursor-antigravity-6cad6447-39f.json` | Data or settings: Cursor antigravity 6cad6447 39f | Read by the script of the same area |
| `cursor-antigravity-6f712265-70a.json` | Data or settings: Cursor antigravity 6f712265 70a | Read by the script of the same area |
| `cursor-antigravity-73af45b7-d21.json` | Data or settings: Cursor antigravity 73af45b7 d21 | Read by the script of the same area |
| `cursor-antigravity-7700d964-37b.json` | Data or settings: Cursor antigravity 7700d964 37b | Read by the script of the same area |
| `cursor-antigravity-79ecc361-13c.json` | Data or settings: Cursor antigravity 79ecc361 13c | Read by the script of the same area |
| `cursor-antigravity-7a5b49a0-fd1.json` | Data or settings: Cursor antigravity 7a5b49a0 fd1 | Read by the script of the same area |
| `cursor-antigravity-7b0ca6e3-b4f.json` | Data or settings: Cursor antigravity 7b0ca6e3 b4f | Read by the script of the same area |
| `cursor-antigravity-7b91248f-6cc.json` | Data or settings: Cursor antigravity 7b91248f 6cc | Read by the script of the same area |
| `cursor-antigravity-882f46df-fca.json` | Data or settings: Cursor antigravity 882f46df fca | Read by the script of the same area |
| `cursor-antigravity-88df4af7-9c4.json` | Data or settings: Cursor antigravity 88df4af7 9c4 | Read by the script of the same area |
| `cursor-antigravity-8a38e9b5-af4.json` | Data or settings: Cursor antigravity 8a38e9b5 af4 | Read by the script of the same area |
| `cursor-antigravity-8cc63310-8ab.json` | Data or settings: Cursor antigravity 8cc63310 8ab | Read by the script of the same area |
| `cursor-antigravity-8cee3086-332.json` | Data or settings: Cursor antigravity 8cee3086 332 | Read by the script of the same area |
| `cursor-antigravity-8d04bd9f-a26.json` | Data or settings: Cursor antigravity 8d04bd9f a26 | Read by the script of the same area |
| `cursor-antigravity-8dbf620e-d73.json` | Data or settings: Cursor antigravity 8dbf620e d73 | Read by the script of the same area |
| `cursor-antigravity-8f315d27-1ba.json` | Data or settings: Cursor antigravity 8f315d27 1ba | Read by the script of the same area |
| `cursor-antigravity-91398d31-ab0.json` | Data or settings: Cursor antigravity 91398d31 ab0 | Read by the script of the same area |
| `cursor-antigravity-94ac529e-8e0.json` | Data or settings: Cursor antigravity 94ac529e 8e0 | Read by the script of the same area |
| `cursor-antigravity-978a2f23-a97.json` | Data or settings: Cursor antigravity 978a2f23 a97 | Read by the script of the same area |
| `cursor-antigravity-99ee02b1-9c8.json` | Data or settings: Cursor antigravity 99ee02b1 9c8 | Read by the script of the same area |
| `cursor-antigravity-9ede7f54-039.json` | Data or settings: Cursor antigravity 9ede7f54 039 | Read by the script of the same area |
| `cursor-antigravity-9fd22ab0-cbd.json` | Data or settings: Cursor antigravity 9fd22ab0 cbd | Read by the script of the same area |
| `cursor-antigravity-a0073fb5-2a9.json` | Data or settings: Cursor antigravity a0073fb5 2a9 | Read by the script of the same area |
| `cursor-antigravity-a59ec291-9ba.json` | Data or settings: Cursor antigravity a59ec291 9ba | Read by the script of the same area |
| `cursor-antigravity-a722bcaa-343.json` | Data or settings: Cursor antigravity a722bcaa 343 | Read by the script of the same area |
| `cursor-antigravity-a7abeaa4-89a.json` | Data or settings: Cursor antigravity a7abeaa4 89a | Read by the script of the same area |
| `cursor-antigravity-a9463ee8-43c.json` | Data or settings: Cursor antigravity a9463ee8 43c | Read by the script of the same area |
| `cursor-antigravity-a9cba092-327.json` | Data or settings: Cursor antigravity a9cba092 327 | Read by the script of the same area |
| `cursor-antigravity-aaaef6ab-674.json` | Data or settings: Cursor antigravity aaaef6ab 674 | Read by the script of the same area |
| `cursor-antigravity-ab8995be-5c9.json` | Data or settings: Cursor antigravity ab8995be 5c9 | Read by the script of the same area |
| `cursor-antigravity-ae60a679-a6b.json` | Data or settings: Cursor antigravity ae60a679 a6b | Read by the script of the same area |
| `cursor-antigravity-af12b9ef-337.json` | Data or settings: Cursor antigravity af12b9ef 337 | Read by the script of the same area |
| `cursor-antigravity-b05c7ac9-7a4.json` | Data or settings: Cursor antigravity b05c7ac9 7a4 | Read by the script of the same area |
| `cursor-antigravity-b22d664e-a13.json` | Data or settings: Cursor antigravity b22d664e a13 | Read by the script of the same area |
| `cursor-antigravity-b24c019d-5c2.json` | Data or settings: Cursor antigravity b24c019d 5c2 | Read by the script of the same area |
| `cursor-antigravity-b350cd7b-132.json` | Data or settings: Cursor antigravity b350cd7b 132 | Read by the script of the same area |
| `cursor-antigravity-b35fb9e6-48d.json` | Data or settings: Cursor antigravity b35fb9e6 48d | Read by the script of the same area |
| `cursor-antigravity-b402c419-241.json` | Data or settings: Cursor antigravity b402c419 241 | Read by the script of the same area |
| `cursor-antigravity-b64a6661-e81.json` | Data or settings: Cursor antigravity b64a6661 e81 | Read by the script of the same area |
| `cursor-antigravity-b83851ed-6ef.json` | Data or settings: Cursor antigravity b83851ed 6ef | Read by the script of the same area |
| `cursor-antigravity-b995d2c2-db4.json` | Data or settings: Cursor antigravity b995d2c2 db4 | Read by the script of the same area |
| `cursor-antigravity-bedb390b-5b6.json` | Data or settings: Cursor antigravity bedb390b 5b6 | Read by the script of the same area |
| `cursor-antigravity-bf561d9e-fe2.json` | Data or settings: Cursor antigravity bf561d9e fe2 | Read by the script of the same area |
| `cursor-antigravity-c4af5c97-6b0.json` | Data or settings: Cursor antigravity c4af5c97 6b0 | Read by the script of the same area |
| `cursor-antigravity-c53207b7-017.json` | Data or settings: Cursor antigravity c53207b7 017 | Read by the script of the same area |
| `cursor-antigravity-c5fa64a7-e4d.json` | Data or settings: Cursor antigravity c5fa64a7 e4d | Read by the script of the same area |
| `cursor-antigravity-c9cb6cd7-b32.json` | Data or settings: Cursor antigravity c9cb6cd7 b32 | Read by the script of the same area |
| `cursor-antigravity-cbcb709b-228.json` | Data or settings: Cursor antigravity cbcb709b 228 | Read by the script of the same area |
| `cursor-antigravity-cf989648-292.json` | Data or settings: Cursor antigravity cf989648 292 | Read by the script of the same area |
| `cursor-antigravity-d1b04afc-c81.json` | Data or settings: Cursor antigravity d1b04afc c81 | Read by the script of the same area |
| `cursor-antigravity-d491ea17-35c.json` | Data or settings: Cursor antigravity d491ea17 35c | Read by the script of the same area |
| `cursor-antigravity-d5400486-b0b.json` | Data or settings: Cursor antigravity d5400486 b0b | Read by the script of the same area |
| `cursor-antigravity-d6f8433e-d02.json` | Data or settings: Cursor antigravity d6f8433e d02 | Read by the script of the same area |
| `cursor-antigravity-d944029f-9ea.json` | Data or settings: Cursor antigravity d944029f 9ea | Read by the script of the same area |
| `cursor-antigravity-dc8dacd6-176.json` | Data or settings: Cursor antigravity dc8dacd6 176 | Read by the script of the same area |
| `cursor-antigravity-dee479ff-cd2.json` | Data or settings: Cursor antigravity dee479ff cd2 | Read by the script of the same area |
| `cursor-antigravity-dee9c816-4ca.json` | Data or settings: Cursor antigravity dee9c816 4ca | Read by the script of the same area |
| `cursor-antigravity-df006c4e-410.json` | Data or settings: Cursor antigravity df006c4e 410 | Read by the script of the same area |
| `cursor-antigravity-dfcb3133-2de.json` | Data or settings: Cursor antigravity dfcb3133 2de | Read by the script of the same area |
| `cursor-antigravity-e187a608-d93.json` | Data or settings: Cursor antigravity e187a608 d93 | Read by the script of the same area |
| `cursor-antigravity-e292f97e-930.json` | Data or settings: Cursor antigravity e292f97e 930 | Read by the script of the same area |
| `cursor-antigravity-e7a31b97-354.json` | Data or settings: Cursor antigravity e7a31b97 354 | Read by the script of the same area |
| `cursor-antigravity-eb5c533c-2fb.json` | Data or settings: Cursor antigravity eb5c533c 2fb | Read by the script of the same area |
| `cursor-antigravity-ebcac2eb-e75.json` | Data or settings: Cursor antigravity ebcac2eb e75 | Read by the script of the same area |
| `cursor-antigravity-ec60d900-087.json` | Data or settings: Cursor antigravity ec60d900 087 | Read by the script of the same area |
| `cursor-antigravity-ecfbef9e-a70.json` | Data or settings: Cursor antigravity ecfbef9e a70 | Read by the script of the same area |
| `cursor-antigravity-eef36108-5c8.json` | Data or settings: Cursor antigravity eef36108 5c8 | Read by the script of the same area |
| `cursor-antigravity-f0bc06e2-e16.json` | Data or settings: Cursor antigravity f0bc06e2 e16 | Read by the script of the same area |
| `cursor-antigravity-f3c3a975-dfd.json` | Data or settings: Cursor antigravity f3c3a975 dfd | Read by the script of the same area |
| `cursor-antigravity-f3caf6b4-a58.json` | Data or settings: Cursor antigravity f3caf6b4 a58 | Read by the script of the same area |
| `cursor-antigravity-f3e05867-ba2.json` | Data or settings: Cursor antigravity f3e05867 ba2 | Read by the script of the same area |
| `cursor-antigravity-f5f9f321-295.json` | Data or settings: Cursor antigravity f5f9f321 295 | Read by the script of the same area |
| `cursor-antigravity-fa3ae36c-6d6.json` | Data or settings: Cursor antigravity fa3ae36c 6d6 | Read by the script of the same area |
| `cursor-antigravity-fbb44a44-5b1.json` | Data or settings: Cursor antigravity fbb44a44 5b1 | Read by the script of the same area |
| `cursor-antigravity-fbc48978-373.json` | Data or settings: Cursor antigravity fbc48978 373 | Read by the script of the same area |
| `cursor-antigravity-fcde826a-94c.json` | Data or settings: Cursor antigravity fcde826a 94c | Read by the script of the same area |
| `cursor-antigravity-fe798fe0-8eb.json` | Data or settings: Cursor antigravity fe798fe0 8eb | Read by the script of the same area |
| `cursor-antigravity-livetest.json` | Data or settings: Cursor antigravity livetest | Read by the script of the same area |
| `cursor-check-cli.json` | Data or settings: Cursor check cli | Read by the script of the same area |
| `cursor-claude-184a1d86-4a7.json` | Data or settings: Cursor claude 184a1d86 4a7 | Read by the script of the same area |
| `cursor-claude-86efd6ac-be3.json` | Data or settings: Cursor claude 86efd6ac be3 | Read by the script of the same area |
| `cursor-claude-cli.json` | Data or settings: Cursor claude cli | Read by the script of the same area |
| `events.jsonl` | File: Events | Kept with this topic |
| `watcher.lock` | File: Watcher | Kept with this topic |

## `.claude/`

| File | Purpose | Use case |
|---|---|---|
| `settings.json` | Claude Code settings and hooks for this repository | Runs the rules gate and live updates automatically |

## `architecture/`

How the project is designed.

| File | Purpose | Use case |
|---|---|---|
| `architecture.md` | How the system is put together, in words | Understand the whole project |
| `diagram_style_guide.md` | How diagrams should look | Follow when drawing a diagram |
| `filenaming.md` | How new files and folders are named | Check before creating any file |
| `folderstructure.md` | The folder layout | Find where something belongs |

## `architecture/architecture image/`

How the project is designed.

| File | Purpose | Use case |
|---|---|---|
| `architecture_overview.png` | Picture: Architecture overview | Shown in the README; redrawn by watch_architecture.py |
| `courses_and_books.png` | Picture: Courses and books | Shown in the README; redrawn by watch_architecture.py |
| `folder_structure.png` | Picture: Folder structure | Shown in the README; redrawn by watch_architecture.py |
| `multi_agent_architecture.png` | Picture: Multi agent architecture | Shown in the README; redrawn by watch_architecture.py |
| `rule_categories.png` | Picture: Rule categories | Shown in the README; redrawn by watch_architecture.py |
| `script_categories.png` | Picture: Script categories | Shown in the README; redrawn by watch_architecture.py |
| `watcher_control_panel.png` | Picture: Watcher control panel | Shown in the README; redrawn by watch_architecture.py |

## `chat/`

Conversation record.

| File | Purpose | Use case |
|---|---|---|
| `chatLog.md` | Running record of requests and what was done | Look up why a change was made |

## `documentation/`

Guides about the project.

| File | Purpose | Use case |
|---|---|---|
| `courses-and-books.md` | Courses and books: how they are read | Project documentation |
| `descriptions.json` | The words the documentation watcher uses for files | Edit to improve a file's description |
| `how-it-works.md` | How this project works | Understand the flow from a source to a note |
| `index-format.md` | Master Index format | Project documentation |
| `master-index.md` | Master Index: Master Outline & Document Directory | Project documentation |
| `note-gold-standard.md` | Note Writing Gold Standard (9-Section Story Format + Pro C4-Plus) | Project documentation |
| `slide-gold-standard.md` | Slide Gold Standard — Interactive HTML Decks (Legacy Google Slides Reference) | Project documentation |
| `standards-sync-status.md` | Standards Sync Status (Auto-Generated · Dual Doc/Slide v3) | Project documentation |

## `documentation/scripts/`

Guides about the project.

| File | Purpose | Use case |
|---|---|---|
| `SCRIPTS.md` | Scripts | Find the script for a job |

## `multi_agent/`

| File | Purpose | Use case |
|---|---|---|
| `README.md` | Note: README | Read for this topic |
| `config.json` | Data or settings: Config | Read by the script of the same area |

## `multi_agent/agents/`

| File | Purpose | Use case |
|---|---|---|
| `01_orchestrator.md` | Note: 01 orchestrator | Read for this topic |
| `02_research_source.md` | Note: 02 research source | Read for this topic |
| `03_content_writer.md` | Note: 03 content writer | Read for this topic |
| `04_visual_deck_builder.md` | Note: 04 visual deck builder | Read for this topic |
| `05_rules_auditor.md` | Note: 05 rules auditor | Read for this topic |
| `06_cloud_publisher.md` | Note: 06 cloud publisher | Read for this topic |

## `multi_agent/schemas/`

| File | Purpose | Use case |
|---|---|---|
| `handoff_contract.md` | Note: Handoff contract | Read for this topic |

## `presentations/agentic-ai-0-1-intro/`

| File | Purpose | Use case |
|---|---|---|
| `index.html` | Web page: Index | Viewable page |

## `presentations/agentic-ai-0-2-workflows/`

| File | Purpose | Use case |
|---|---|---|
| `index.html` | Web page: Index | Viewable page |

## `presentations/science-of-backend/`

| File | Purpose | Use case |
|---|---|---|
| `index.html` | Web page: Index | Viewable page |

## `presentations/science-of-backend/images/`

| File | Purpose | Use case |
|---|---|---|
| `all_8_patterns_osi_stack.png` | Picture: All 8 patterns osi stack | Figure used by the notes in this area |
| `fig1_2x3_master_map.png` | Picture: Fig1 2x3 master map | Figure used by the notes in this area |
| `fig2_zero_to_scale.png` | Picture: Fig2 zero to scale | Figure used by the notes in this area |
| `fig3_rate_limiter_flow.png` | Picture: Fig3 rate limiter flow | Figure used by the notes in this area |
| `fig4_3am_debugging_tree.png` | Picture: Fig4 3am debugging tree | Figure used by the notes in this area |
| `fig_ladder_rule138.png` | Picture: Fig ladder rule138 | Figure used by the notes in this area |
| `osi_p1_request_response.png` | Picture: Osi p1 request response | Figure used by the notes in this area |
| `osi_p2_polling.png` | Picture: Osi p2 polling | Figure used by the notes in this area |
| `osi_p3_sse.png` | Picture: Osi p3 sse | Figure used by the notes in this area |
| `osi_p4_websockets.png` | Picture: Osi p4 websockets | Figure used by the notes in this area |
| `osi_p5_webhooks.png` | Picture: Osi p5 webhooks | Figure used by the notes in this area |
| `osi_p6_task_queues.png` | Picture: Osi p6 task queues | Figure used by the notes in this area |
| `osi_p7_pubsub_kafka.png` | Picture: Osi p7 pubsub kafka | Figure used by the notes in this area |
| `osi_p8_cron_batch_stream.png` | Picture: Osi p8 cron batch stream | Figure used by the notes in this area |
| `skeleton_p1_request_response.png` | Picture: Skeleton p1 request response | Figure used by the notes in this area |
| `skeleton_p2_polling.png` | Picture: Skeleton p2 polling | Figure used by the notes in this area |
| `skeleton_p3_sse.png` | Picture: Skeleton p3 sse | Figure used by the notes in this area |
| `skeleton_p4_websockets.png` | Picture: Skeleton p4 websockets | Figure used by the notes in this area |
| `skeleton_p5_webhooks.png` | Picture: Skeleton p5 webhooks | Figure used by the notes in this area |
| `skeleton_p6_task_queues.png` | Picture: Skeleton p6 task queues | Figure used by the notes in this area |
| `skeleton_p7_pubsub_kafka.png` | Picture: Skeleton p7 pubsub kafka | Figure used by the notes in this area |
| `skeleton_p8_cron_batch_stream.png` | Picture: Skeleton p8 cron batch stream | Figure used by the notes in this area |
| `system_design_inside_osi.png` | Picture: System design inside osi | Figure used by the notes in this area |
| `unified_master_100pct_zoom_v2.png` | Picture: Unified master 100pct zoom v2 | Figure used by the notes in this area |

## `rules/`

The writing rules every note must pass.

| File | Purpose | Use case |
|---|---|---|
| `rules-artificial_intelligence.md` | Note: Rules artificial intelligence | Read for this topic |
| `rules-system_design.md` | The extra rules for System Design | Read together with the universal rules for System Design work |
| `universal_rules.md` | The rules for every subject | The single source of truth, read before writing any note |

## `watcher_gui/`

| File | Purpose | Use case |
|---|---|---|
| `Watcher_Control.vbs` | File: Watcher Control | Kept with this topic |
| `watcher_control_gui.py` | Lightweight Windows GUI Control Panel to view, start, and stop all 8 repository background watchers (zero external dependencies; uses built-in tkinter). | Run or imported by the note tools |

## `watcher_gui/__pycache__/`

| File | Purpose | Use case |
|---|---|---|
| `watcher_control_gui.cpython-314.pyc` | File: Watcher control gui.cpython 314 | Kept with this topic |
