# Multi-Agent Architecture (`multi_agent/` on `main`)

> This folder implements the optional **6-Agent Notebook Factory** inside the single **`main`** branch — right alongside the default **Single-Agent** flow.
> Zero branch switching needed, zero merge drift, and the **exact same cloud outputs** (Google Docs, 30-Slide Zero-GIF Animated Decks, and Master Google Sheet)!

## HITL Execution Mode Gate (Rule 139)

Before starting **any task** that performs edits or actions (notes, slides, Sheet edits, Drive changes, or repo updates), the agent MUST ask the user:
- **Single-Agent Mode (default):** Fast end-to-end single-agent flow.
- **Multi-Agent Mode (`multi_agent/`):** This 6-agent specialist pipeline.

## Architecture Diagram

![Multi-Agent Notebook — 6-Agent Multi-Agent Architecture](../architecture/architecture%20image/multi_agent_architecture.png)

## Agents Directory

| File | Role | Model | Write | Web | Assigned Tasks |
|---|---|---|---|---|---|
| [`agents/01_orchestrator.md`](agents/01_orchestrator.md) | Orchestrator (Control Plane) | `inherit` | Yes | No | HITL gate (Rule 139), reads `sheet_memory.md`, routes stages `02 → 06`, manages retries (`max 2`), final report |
| [`agents/02_research_source.md`](agents/02_research_source.md) | Research & Source Specialist | `inherit` | No | Yes | Stream-extracts course transcripts/PDFs, builds **near-100% `concept_checklist`** (Rule 142), extracts **`source_images`** (Rule 143), verifies RFCs/docs, builds `source_tag` (Rule 141) & Prerequisite Plan |
| [`agents/03_content_writer.md`](agents/03_content_writer.md) | Content Writer Specialist | **`Gemini Neon (High)`** | Yes | No | Writes **Inverted Pyramid Intro + `TEEL`** 9-Section notes covering **95–100%** of `concept_checklist`, Blue `#1D4ED8` defs, newline Rule 64, 1-term-per-row Rule 138, Rule 141 tags & runnable Sec 5 code/CLI |
| [`agents/04_visual_deck_builder.md`](agents/04_visual_deck_builder.md) | Visual & Deck Builder | **`Gemini Neon (High)`** | Yes | No | **Adapts & redraws `source_images` (Rule 143)** into 4K `5×` Retina Pro C4-Plus PNGs, 8 moving frames, comics, **Diagram-First** `.docx` (`#FEF08A` Rule 141 highlights & real `*italic*`), `30-Slide` Zero-GIF `.pptx` |
| [`agents/05_rules_auditor.md`](agents/05_rules_auditor.md) | Rules Gate & Clarity Auditor | **`Gemini Neon (High)`** | No | No | `watch_rules_gate.py`, strict **Cold-Read Fresher Audit**, **Concept-Level Coverage (`FAIL < 90%`, Rule 142)**, **Source Visual Adaptation Check (Rule 143)**, Rule 138/140/141/64 & visual QA |
| [`agents/06_cloud_publisher.md`](agents/06_cloud_publisher.md) | Cloud Publisher & Sheet Manager | `inherit` | Yes | No | Bare PowerShell Drive/Sheets, in-place updates, `403` backoff, `PASTE_FORMAT`, `/present` Slides links (Col `D`), `Note Sources` (`A:J` + `L4:R19`), Drive-API `audit_master_sheet.py`, `0` local `.pptx` & `.trash` guard |

See [`config.json`](config.json) for machine-readable configuration and [`schemas/handoff_contract.md`](schemas/handoff_contract.md) for strict agent-to-agent handoff payloads.
