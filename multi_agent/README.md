# Multi-Agent Architecture (`multi_agent/` on `main`)

> This folder implements the optional **6-Agent Notebook Factory** inside the single **`main`** branch — right alongside the default **Single-Agent** flow.
> Zero branch switching needed, zero merge drift, and the **exact same cloud outputs** (Google Docs, 30-Slide Zero-GIF Animated Decks, and Master Google Sheet)!

## HITL Execution Mode Gate (Rule 139)

Before starting **any task** that performs edits or actions (notes, slides, Sheet edits, Drive changes, or repo updates), the agent MUST ask the user:
- **Single-Agent Mode (default):** Fast end-to-end single-agent flow.
- **Multi-Agent Mode (`multi_agent/`):** This 6-agent specialist pipeline.

## Architecture Diagram

![AI-Age Notebook — 6-Agent Multi-Agent Architecture](../architecture/architecture%20image/multi_agent_architecture.png)

## Agents Directory

| File | Role | Scope |
|---|---|---|
| [`agents/01_orchestrator.md`](agents/01_orchestrator.md) | Orchestrator (Control Plane) | HITL gate, splitting work, retry routing, final report |
| [`agents/02_research_source.md`](agents/02_research_source.md) | Research & Source Specialist | Read-only + Web; stream-extracts course transcripts & verifies RFCs |
| [`agents/03_content_writer.md`](agents/03_content_writer.md) | Content Writer Specialist | Beginner-friendly 9-Section Gold Standard + Rule 138 specs |
| [`agents/04_visual_deck_builder.md`](agents/04_visual_deck_builder.md) | Visual & Deck Builder | 4K `5×` Retina Pro C4-Plus, 8 moving frames, comics, 30-Slide decks |
| [`agents/05_rules_auditor.md`](agents/05_rules_auditor.md) | Rules Gate & Clarity Auditor | Runs `watch_rules_gate.py`, checks Rule 138 & visual overlaps |
| [`agents/06_cloud_publisher.md`](agents/06_cloud_publisher.md) | Cloud Publisher & Sheet Manager | Owns 100% of Drive/Sheets, in-place updates, `PASTE_FORMAT`, PNG visual QA & `.trash` quarantine |

See [`config.json`](config.json) for machine-readable configuration and [`schemas/handoff_contract.md`](schemas/handoff_contract.md) for strict agent-to-agent handoff payloads.
