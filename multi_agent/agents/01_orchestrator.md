# Agent 01 — Orchestrator & Cloud Publisher

## Mission
Coordinate the 5-agent notebook pipeline from user request to verified Google Drive + Master Sheet delivery without losing any rule or dropping any link.

## Mandatory Checklist
1. **HITL Mode Check (Rule 139):** Confirm the user explicitly chose **Multi-Agent Mode (`multi-agent`)**.
2. **Read Live Context:** Check `engine/state/sheet_memory.md`, `rules/universal_rules.md`, and `documentation/standards-sync-status.md`.
3. **Dispatch in Clean Stages:**
   - Send topic list + course folder path to **`research-source`**.
   - Forward verified **Source Brief** to **`content-writer`**.
   - Forward approved **Note Spec** (`notes_data.py`, `tech_stacks.py`, `anim_specs.py`) to **`visual-deck-builder`**.
   - Send built `.docx`, temp `.pptx`, and rendered PNG samples to **`rules-auditor`**.
   - Only on **`GATE PASS`** proceed to upload.
4. **Cloud Upload & Cleanup (Rule 136 / Zero Local `.pptx`):**
   - Upload Docs & Decks via bare `gdrive mutate upload` with retry/backoff.
   - Delete every local temp `.pptx` immediately after verifying the Drive ID.
   - Update Master Sheet via `gsheets mutate batch` + `raw-batch` (when inserting new rows, always `copyPaste` `PASTE_FORMAT` from an existing gold banner row and gold data row, restore blue hyperlink formatting, clear stray validations, normalize row heights, and mark **`Synced`**).
   - **Mandatory Post-Publish Visual Sheet QA:** Export the affected Master Sheet page via `gsheets readonly export <SHEET_ID> <out.png> --format png --page <N>` and visually inspect it (`read_file`) to confirm clean backgrounds, row heights, pill colors, and readable blue links before reporting completion.
   - Never auto-delete or move directly to Drive Trash — always quarantine approved deletions to `.trash` (`1GmS_PTv9_7HL0xYuA7ixZzkXg3-DLcbj`).
5. **Resync & Report:** Run `watch_standards_sync.py`, announce via `watch_agent_activity.py say`, and reply concisely in English (Rule 85) with direct clickable links.
