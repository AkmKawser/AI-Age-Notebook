# Multi-Agent Architecture (`multi_agent/` on `main`)

> This folder implements the optional **5-Agent Notebook Factory** inside the single **`main`** branch — right alongside the default **Single-Agent** flow.
> Zero branch switching needed, zero merge drift, and the **exact same cloud outputs** (Google Docs, 30-Slide Zero-GIF Animated Decks, and Master Google Sheet)!

## HITL Execution Mode Gate (Rule 139)

Before writing any new note or section batch, the agent MUST ask the user:
- **Single-Agent Mode (default):** Fast end-to-end single-agent flow.
- **Multi-Agent Mode (`multi_agent/`):** This 5-agent specialist pipeline.

## Architecture Diagram

```mermaid
flowchart TB
    USER(["User Request + Source Folder"])
    ORCH["1. Orchestrator Agent<br/>(HITL gate · sheet_memory · Drive/Sheet upload)"]
    RES["2. Research & Source Agent<br/>(Stream-extract transcripts · RFCs · GitHub links)"]
    WRT["3. Content Writer Agent<br/>(9-Section Story · Rule 138 tables · Do Not Confuse)"]
    BLD["4. Visual & Deck Builder Agent<br/>(4K Pro C4-Plus 9.7 in · 8 moving frames · 30-Slide decks)"]
    QA["5. Rules Gate & Clarity Auditor Agent<br/>(watch_rules_gate.py · Slide 15 Tech · visual QA)"]
    CLOUD[("Google Drive + Master Sheet<br/>(Single Cloud Source of Truth)")]

    USER --> ORCH
    ORCH --> RES
    RES -->|"Source Brief + Citations"| WRT
    WRT -->|"Structured Note Spec"| BLD
    BLD -->|"DOCX + temp PPTX + PNGs"| QA
    QA -->|"GATE PASS (rules hash)"| ORCH
    QA -.->|"GATE FAIL: exact fix list"| WRT
    ORCH -->|"Upload & delete local PPTX"| CLOUD
```

## Agents Directory

| File | Role | Scope |
|---|---|---|
| [`agents/01_orchestrator.md`](agents/01_orchestrator.md) | Orchestrator & Publisher | HITL gate, splitting work, Drive/Sheet sync, final report |
| [`agents/02_research_source.md`](agents/02_research_source.md) | Research & Source Specialist | Read-only + Web; stream-extracts course transcripts & verifies RFCs |
| [`agents/03_content_writer.md`](agents/03_content_writer.md) | Content Writer Specialist | Beginner-friendly 9-Section Gold Standard + Rule 138 specs |
| [`agents/04_visual_deck_builder.md`](agents/04_visual_deck_builder.md) | Visual & Deck Builder | 4K `5×` Retina Pro C4-Plus, 8 moving frames, comics, 30-Slide decks |
| [`agents/05_rules_auditor.md`](agents/05_rules_auditor.md) | Rules Gate & Clarity Auditor | Runs `watch_rules_gate.py`, checks Rule 138 & visual overlaps |

See [`config.json`](config.json) for machine-readable configuration and [`schemas/handoff_contract.md`](schemas/handoff_contract.md) for strict agent-to-agent handoff payloads.

## Keeping `main` & `multi-agent` Cleanly Synced

Whenever universal rules or engine scripts change on `main`, pull them into `multi-agent` cleanly:

```bash
git checkout multi-agent
git merge main --no-edit
git push origin multi-agent
```

Optional zero-switch tip: keep both branches open side-by-side using `git worktree add ../AI-Age-Notebook-multi multi-agent`.
