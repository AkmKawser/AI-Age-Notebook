# Artificial Intelligence Rules (`rules/rules-artificial_intelligence.md`)

Subject-specific mandatory rules for **Project 3 — `3. Artificial Intelligence`**. All rules in [`universal_rules.md`](universal_rules.md) (including **Rules 160–169**) apply here as well.

---

## AI-Rule 1: Mandatory Primary Book Library (`3.AGENTIC AI/.BOOKS`)

- **Official Primary Source Folder (Google Drive):** **`3.AGENTIC AI/.BOOKS`** (`1brht1l8556Jv_SF8DSpRc1Ij3qE-InZO`, account `kawserrabbi3@gmail.com`, parent `3.AGENTIC AI` `1KYBHAnWnG3NQDDDDuPCFvBwzbJGytFnl`).
- **Scope:** All PDFs + companion code repo (`An-Illustrated-Guide-To-AI-Agents-main`) currently in this folder — and **every future book added to it** — serve as the **mandatory primary knowledge base** for writing notes in `3. Artificial Intelligence`.
- **AI Master Outline Sheet:** `Artificial Intelligence — Master Outline & Document Directory` (`1uT0dggweXPYVQ0SkoLJtqhGOrgRGnbVx7dJYEOVa6YM`).

### Mandatory Workflow Before Writing Any AI Note

1. **Check `Source Links` First (Rule 129):** Look up matching book(s) from **`3.AGENTIC AI/.BOOKS`** on the `Source Links` tab of the AI Master Sheet.
2. **Read & Extract From the Source (Zero Memory-Only Writing):** Extract needed chapters via `engine/scripts/extract_source_text.py` (Rule 161), search with `engine/scripts/search_sources.py`, and adapt source diagrams (Rules 143 & 156).
3. **Credit & Highlight (Rules 129 & 141):** Write in original words with yellow-highlighted inline tags **`[Source: <Book Title>, <Chapter/Section>]`**.
4. **Target Near-100% Concept Capture (Rule 142):** Cover 95–100% of relevant technical concepts taught by the matched chapter(s).
5. **Log in Master Sheet:** Record every used book title, Drive link, chapter/section, and concept coverage % in `_NoteSourcesDB` (`Rule 167`).

---

## AI-Rule 2: Cognitive 8-Block AI Domain Plug-In (Updated 2026-12-31)

Every note in **`3. Artificial Intelligence`** follows the universal **Cognitive 8-Block Architecture** (`Rule 169`, [`documentation/note-gold-standard.md`](../documentation/note-gold-standard.md)) using these **AI-specific domain slots**:

1. **Block 1 Upfront Context (instead of Hardware/RAM):** State **Model type, token cost, latency, and context-window** impact upfront.
2. **Block 2 AI 4-Layer Map (replaces networking `Protocol` wording):**
   - **`Core Idea`** — *What problem are we solving?*
   - **`Mechanism`** — *What actually runs inside?* (e.g., prompt chain, router, embeddings, loop)
   - **`Control Level`** — *Who decides the next step?* (developer code `Workflow` vs. LLM `Agent`)
   - **`Framework / Tool`** — *What library/product do I install?* (e.g., LangGraph, Google ADK, OpenAI Agents SDK)
3. **Block 3 Buildup:** Progress `Single Call → Prompt Chain → Router → Parallel → Orchestrator–Worker → Agent Loop`.
4. **Block 4 Internals:** Show **control-flow graphs, typed state/prompt schemas, token-budget math, and step-by-step tool-call loop traces**.
5. **Block 5 Code:** Real runnable Python / tool-call / schema-validation / LangGraph or ADK snippets (no toy pseudocode).
6. **Block 6 Failures:** Cover **runaway `$4` loops, hallucinations, context rot, tool misuse, non-determinism, and retry/budget bugs**.
7. **Block 7 Mandatory Decision Gate:** Include the **`Workflow vs. Agent` (`When NOT to use an Agent`)** gate + cost/latency/predictability trade-off + **3–5 Active-Recall Check Questions** + **1-Minute Cheat Sheet**.
8. **Clean Textbook Prose:** Never leak internal rule IDs like `(Rule 138)` or `(TOC roadmap: ...)` into reader-facing Google Docs, and keep book counts strictly synced to the real live count.
