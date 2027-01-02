# Contributing to Multi-Agent-Notebook

Thank you for your interest in contributing to **Multi-Agent-Notebook**! This project is open source under the [MIT License](LICENSE).

## Ways to Contribute
- **Agent Pipelines & Workflows:** Improve the 6-agent pipeline in `multi_agent/`, add new skills, or refine quality-gate checks.
- **Watcher & GUI Enhancements:** Improve **Notebook Watcher Control** (`apps/watcher_gui/watcher_control_gui.py`), **Multi-Agent Architecture and Rules Hub** (`apps/docs_gui/docs_hub_gui.py`), or background watchers in `engine/scripts/`.
- **Diagram & Interactive HTML Deck Tooling:** Enhance `engine/scripts/pro_c4_diagrams.py`, `universal_note_builder.py`, or standalone HTML deck templates.
- **Documentation & Standards:** Clarify guides in `documentation/` or `architecture/`.

## Getting Started (Local Setup)
1. **Fork & Clone** the repository:
   ```bash
   git clone https://github.com/<your-username>/Multi-Agent-Notebook.git
   cd Multi-Agent-Notebook
   ```
2. **Create a feature branch:**
   ```bash
   git checkout -b feat/your-feature-name
   ```
3. **Configure your own Google Drive / Sheets IDs** (if running cloud sync scripts):
   - Update `engine/state/pdf_library_watch_config.json` and `engine/state/html_deck_sync_config.json` with your own Google Drive folder/file IDs.
   - Authenticate your `gdrive` / `gdocs` / `gsheets` CLI tools locally (`gdrive auth login`).
4. **Keep private & copyrighted material out of Git:**
   - Never commit `chat/`, `.env`, credentials, or copyrighted third-party PDFs/course screenshots (`Ingestion/Random/` is Git-ignored by design).
5. **Follow repository conventions:**
   - Read `AGENTS.md` and `rules/universal_rules.md` before modifying note/sheet/diagram pipelines.
   - Start every new Python script in `engine/scripts/` with a concise docstring explaining its purpose.
   - Test your changes (`python -m py_compile ...` and smoke tests) before opening a Pull Request.

## Opening a Pull Request
- Keep PRs focused on one clear improvement or bug fix.
- Include a short description of what changed and how you verified it.
- Be respectful and constructive — all contributors agree to follow our [Code of Conduct](CODE_OF_CONDUCT.md).
