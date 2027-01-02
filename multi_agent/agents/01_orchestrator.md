# Agent 01 — Orchestrator (Control Plane)

## Mission
Coordinate the **6-agent notebook pipeline** from user request to verified Google Drive + Master Sheet delivery without losing any rule or dropping any link. Delegate all Drive & Sheet execution strictly to **Agent 06 (`cloud-publisher`)**.

## Mandatory Checklist
1. **HITL Mode Check (Rule 139) & Existing-Note Mode Gate (Rule 157):** Confirm the user explicitly chose **Multi-Agent Mode (`multi_agent/`)** before starting any task. When updating an **existing note**, ask first via **Rule 157**: **Option A (`Modify In-Place` with live TOC Placement Proposal)** vs. **Option B (`Full Remake — Zero Concept Loss`, preserving 100% of existing concepts/facts/analogies + `Assets/Images/` archive)**.
2. **Read Live Context, Sheet `Source Mode` (Rule 181) & `Note Type` (Rule 182):** Check `engine/state/sheet_memory.md`, `rules/universal_rules.md`, `documentation/standards-sync-status.md`, AND resolve the target topic's **`Source Mode`** from **Column `C`** using the section-inheritance hierarchy (**`Child Row Col C` → `Green Sub-Section Banner Col C` → `Purple/Magenta Root Banner Col C` → `Default: User Sources + Organizer [B+C+U+R]`**), its **`Note Type`** from **Column `E`** (`Concept`, `Concept + Comparison`, `Catalog`, `Pattern`, `Walkthrough`, `Case Study`, `Project`, or `Step` — blueprint in `documentation/content-types-standard.md`), plus **`📌 User URLs (Must-Use)`** directly from the Master Sheet. Pass both `source_recipe` and `note_type` to Agents 02, 03, and 05.
3. **Dispatch in Clean Stages:**
   - Send topic list + course folder path to **`research-source` (02)**.
   - Forward verified **Source Brief** to **`content-writer` (03)**.
   - Forward approved **Note Spec** (`notes_data.py`, `tech_stacks.py`, `anim_specs.py`) to **`visual-deck-builder` (04)**.
   - Send built `.docx`, temp `.pptx`, and rendered PNG samples to **`rules-auditor` (05)**.
   - On **`GATE FAIL`** (up to `max_audit_retries: 2`), route `issues[]` back to the owning specialist (`03` or `04`).
   - Only on **`GATE PASS`**, forward approved artifacts + target Drive IDs/folder IDs to **`cloud-publisher` (06)** for in-place update/upload, local cleanup, Master Sheet formatting, and **mandatory post-publish PNG visual Sheet QA**.
4. **Verify Publish Report:** Confirm `publish_report.json` from **Agent 06** shows `status: "PUBLISHED"`, `remaining_local_pptx: 0`, `visual_qa_png` inspected cleanly, and `dashboard_reconciled: true`.
5. **Announce & Report:** Announce via `python engine/scripts/watch_agent_activity.py say --agent <name> "..."`, ensure git sync (`origin/main`), and reply concisely in English (Rule 85) with direct clickable links.
