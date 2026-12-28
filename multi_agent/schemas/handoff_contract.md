# Agent-to-Agent Handoff Contract (`multi-agent-v1`)

Every handoff between agents uses concise, structured JSON or Python specs — never vague prose summaries.

## 1. Research → Content Writer (`source_brief.json`)
```json
{
  "topic_code": "0.1",
  "title": "Exact Sheet title",
  "source_files": ["relative/extracted/path.txt"],
  "key_concepts": ["Bullet facts directly from lecture"],
  "real_examples": ["Exact numbers, demos, or war stories"],
  "deprecated_or_gotchas": ["e.g. Server Push replaced by 103 Early Hints"],
  "citations": ["[1] Source Title & URL"],
  "sheet_links": [["gh_url", "Label ↗"], ["doc_url", "Label ↗"], ["ref_url", "Label ↗"]]
}
```

## 2. Content Writer → Visual & Deck Builder
- `notes_part*.py` — `NOTES_PART*` list matching the 9-Section Gold Standard schema
- `tech_stacks.py` — `TECH_STACKS[code]` (6 rows) + `DO_NOT_CONFUSE[code]`
- `anim_specs.py` — `SPECS[code]` (5 nodes, 4 comic icons, 8 moving animation frames)

## 3. Visual & Deck Builder → Rules Auditor
- `png_sample_paths` + min/max pixel widths (`>= 3,840 px`)
- `anim_sample_paths` (at least 1 moving frame per batch)
- `pptx_paths` (ready for `watch_rules_gate.py check --type deck`)
- `docx_paths` (built at `9.7 in` Landscape diagram width)

## 4. Rules Auditor → Orchestrator
```json
{
  "verdict": "PASS | FAIL",
  "rules_hash": "fd3d3ca5f460",
  "std_hash": "STD-f593c38f",
  "checked_count": 13,
  "issues": []
}
```
On `FAIL`, the Orchestrator routes `issues[]` back to the owning agent (up to `max_audit_retries: 2`).
