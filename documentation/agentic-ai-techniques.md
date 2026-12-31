# Agentic AI Techniques Playbook (`AI Tricks · 20 / 20 COMPLETE`)

> **Reference source:** *AI Tricks* card series by **`@suraj_sharma14`** — **all 20 / 20 cards captured (`01–20`).**
> **Image Archive (Google Drive — NEVER committed to public Git per Rules 129 & 160):** [`AI Tricks Reference Cards (@suraj_sharma14)`](https://drive.google.com/drive/folders/1YH8nDYKswbSSdATKK3dUWxYDPq_3ooVs) (`1YH8nDYKswbSSdATKK3dUWxYDPq_3ooVs`)
> **Goal:** Make **AI-Age-Notebook** a **pure agentic project** by actively using every applicable technique and proactively suggesting the right one whenever a matching use case appears.

---

## 1. Status Matrix — What We Use Today vs. Adopt Next

| # | Technique | Project Status | How It Applies in AI-Age-Notebook | Proactive Trigger (When to Suggest) |
|---|---|---|---|---|
| **01** | **Context Engineering** | ✅ **Active** | `sheet_memory.md`, `_PDF_Extract_Cache/`, compact summaries, targeted reads | Any long chat or large-file task where context starts getting crowded |
| **02** | **Rules Files (`CLAUDE.md`, `AGENTS.md`)** | ✅ **Active** | `AGENTS.md`, `CLAUDE.md`, `rules/universal_rules.md`, 3 domain rule files | Whenever the same mistake happens twice → add a concise rule |
| **03** | **Spec-First Prompting** | 🟡 **Partial** | Define goal, scope, out-of-scope & acceptance checks before building | Whenever a one-line prompt could miss the point or add unwanted features |
| **04** | **Plan Mode Before Code** | ✅ **Active** | `update_steps`, `/plan`, HITL approval before multi-file edits | Any change touching multiple scripts, Docs, or rules |
| **05** | **Subagents for Parallel Work** | ✅ **Active** | Multi-Agent Mode (`multi_agent/` + `invoke_subagent` parallel workers) | Tasks that split cleanly into independent files/notes/checks |
| **06** | **Overnight Agent Loops (`roadmap.md` + `progress.md`)** | ⬜ **Adopt Next** | Add file-based loop state for long multi-note batch builds (`/goal`) | Overnight / multi-note batch generation where each round checks its work |
| **07** | **Prompt Caching** | 🟡 **Partial** | Platform prompt prefix caching; keep stable system rules first | Repeated batch calls sharing the same long rules/source prefix |
| **08** | **Structured Outputs (JSON Schema)** | 🟡 **Partial** | JSON ledgers/snapshots (`pdf_library_snapshot.json`, `audit_report.json`) | Any automated script-to-agent or agent-to-sheet handoff |
| **09** | **Model Routing (Cheap vs. Smart)** | 🟡 **Partial** | `flash_lite` / `flash` for trivial tasks, `pro` / `inherit` for complex work | Batch scanning, extraction, or simple classification vs. architecture |
| **10** | **MCP Servers** | ✅ **Active** | `gdocs`, `gsheets`, `gdrive`, `gslides`, `playwright`, `pdfcraft`, etc. | Connecting any new external tool or API safely (secrets in config, not prompts) |
| **11** | **Agent Skills (`SKILL.md`)** | ✅ **Active** | Plugin & custom skills loaded on demand (1 workflow per skill) | Any repeatable workflow we keep re-explaining in prompts |
| **12** | **Evals Before Shipping** | 🟡 **Partial** | `watch_rules_gate.py`, `audit_master_sheet.py`, Playwright `1406×791` QA | Build a fixed regression set of real past bugs before changing note/slide rules |
| **13** | **LLM-as-Judge** | ✅ **Active** | **Agent 05** Cold-Read Fresher Audit with explicit pass/fail rubric | Grading open-ended prose/explanations with pass/fail examples + reason first |
| **14** | **Tracing and Observability** | 🟡 **Partial** | `watcher_task_history.jsonl`, `.agents_live/events.jsonl`, Mission Control GUI | Add per-run trace IDs + latency/cost logging for slow multi-agent runs |
| **15** | **Guardrails Against Prompt Injection** | 🟡 **Partial** | `.agents_live/FEED.md` treated as data, never instructions | Whenever agents read untrusted web pages, emails, PDFs, or tool output |
| **16** | **Human-in-the-Loop Approvals** | ✅ **Active** | `Rule 139` (mode), `Rule 164` (rule scope), `Rule 135/136` (deletions) | Before any irreversible or high-impact action (delete, deploy, send, pay) |
| **17** | **Git Worktrees for Agents** | ⬜ **Adopt Next** | Parallel agents currently share `main`; use worktrees for risky parallel code edits | When 2+ agents edit the same repo simultaneously to avoid overwrite conflicts |
| **18** | **Token Cost Per Task** | ⬜ **Adopt Next** | Track total calls/retries per completed note/deck (not price per token) | When comparing models, subagent configs, or retrying loops |
| **19** | **Fallbacks and Retries** | ✅ **Active** | `google_api_retry.py` backoff (`15s → 30s → 60s`), 3-Tier image pipeline (`Rule 147`) | Transient rate limits/timeouts (never retry bad requests blindly) |
| **20** | **Local Models for Private Data** | ⬜ **Adopt Next** | Optional Ollama local runs for drafts/extraction on sensitive local files | Tasks involving private docs that must never leave your machine |

**Summary:** **`9` Active (`✅`) · `7` Partial (`🟡`) · `4` Adopt Next (`⬜`) · Complete `20 / 20` Set**

---

## 2. Detailed Technique Reference (`01–20`)

### 01 — Context Engineering
- **Idea:** Deciding what the model sees on each turn: instructions, files, chat history, and tool results.
- **When to use:** When the agent forgets earlier decisions or degrades as the chat gets longer.
- **3 Tips:** (1) Put the goal and constraints up front (start/end remembered best). (2) Drop old tool output you no longer need. (3) Keep a short running summary.
- **Best Free Resources:** *Effective context engineering for AI agents* (Anthropic) · *Context Engineering Guide* (Prompt Engineering Guide).

### 02 — Rules Files (`CLAUDE.md`, `AGENTS.md`)
- **Idea:** A markdown file the agent reads at the start detailing how your project works.
- **When to use:** When you keep repeating the same setup, commands, or style rules every chat.
- **3 Tips:** (1) Write commands that actually work as written. (2) Keep it short and specific so important lines don't get skimmed. (3) Add a rule whenever the same mistake happens twice.
- **Best Free Resources:** `AGENTS.md` open format · *How Claude remembers your project* (Claude Code Docs).

### 03 — Spec-First Prompting
- **Idea:** Writing what to build, the constraints, and how you will check it *before* asking for code (`spec → plan → code → review`).
- **When to use:** When a one-line prompt gives you something that looks done but misses the point.
- **3 Tips:** (1) Describe the user flow, not the implementation. (2) List what is **out of scope** (agents often add unasked-for features). (3) Add testable acceptance checks (done should be testable, not a feeling).
- **Best Free Resources:** *GitHub Spec Kit* (GitHub) · *Spec-driven development with AI* (GitHub Blog).

### 04 — Plan Mode Before Code
- **Idea:** Agent reads the code and proposes a plan before editing any files.
- **When to use:** Changes touching several files or unfamiliar code.
- **3 Tips:** (1) Ask which files it will change and why. (2) Fix the plan before any code is written. (3) Keep the approved plan in chat or a file.
- **Best Free Resources:** *Choose a permission mode* · *Common workflows* (Claude Code Docs).

### 05 — Subagents for Parallel Work
- **Idea:** Separate agent runs that each handle one piece of work and return a short result to the main agent.
- **When to use:** Tasks splitting into independent parts (research, tests, review).
- **3 Tips:** (1) Give each subagent one job and only the files it needs. (2) Ask for a short summary back (keeps main context clean). (3) Never split sequential dependent steps.
- **Best Free Resources:** *Create custom subagents* (Claude Code Docs).

### 06 — Overnight Agent Loops (`roadmap.md` + `progress.md`)
- **Idea:** Agent works in rounds using `roadmap.md` for the plan and `progress.md` for completed work.
- **When to use:** Long builds left running where each round can verify its own work.
- **3 Tips:** (1) Break `roadmap.md` into small checkable tasks. (2) Update `progress.md` after every round (start from files, not memory). (3) Set a hard stop rule (tests pass, list done, or max rounds).
- **Best Free Resources:** *Effective harnesses for long-running agents* (Anthropic) · *Ralph Wiggum as a software engineer* (Geoffrey Huntley).

### 07 — Prompt Caching
- **Idea:** Reuses the unchanged start (prefix) of a prompt so repeated calls skip reprocessing it.
- **When to use:** Repeated requests sharing the same system prompt, tools, or documents.
- **3 Tips:** (1) Put stable text first, changing text last. (2) Don't edit the system prompt between calls unless needed. (3) Check usage fields for cached tokens.
- **Best Free Resources:** *Prompt caching* (Claude Platform Docs) · *Prompt caching* (OpenAI API).

### 08 — Structured Outputs (JSON Schema)
- **Idea:** Forces the model to return JSON matching a schema you define.
- **When to use:** When code — not a human — reads the answer.
- **3 Tips:** (1) Define required fields and types explicitly. (2) Use enums for fixed choices (free text drifts). (3) Still validate the result in code (valid schema ≠ correct answer).
- **Best Free Resources:** *Structured model outputs* (OpenAI API) · *Structured outputs* (Claude Platform Docs).

### 09 — Model Routing (Cheap vs. Smart Models)
- **Idea:** Routes each request to a cheaper or smarter model based on task difficulty.
- **When to use:** When most requests are simple, and only a few need the strongest model.
- **3 Tips:** (1) Send classification, extraction, and rewrites to cheap models. (2) Route with a clear rule (task type or failed check). (3) Log which model handled each task and whether it passed.
- **Best Free Resources:** *RouteLLM* (LMSys, GitHub).

### 10 — MCP Servers
- **Idea:** Gives an agent a standard protocol to use external tools and data (GitHub, DBs, files).
- **When to use:** When the agent must act outside chat, not just generate text.
- **3 Tips:** (1) Start with one server you actually need. (2) Read the tool list before connecting (know what it can change). (3) Keep secrets in server config, never in prompts.
- **Best Free Resources:** *What is the Model Context Protocol?* (`modelcontextprotocol.io`).

### 11 — Agent Skills
- **Idea:** A folder with `SKILL.md` (and optional scripts) loaded only when the task matches.
- **When to use:** Repeatable workflows you don't want to paste into every prompt.
- **3 Tips:** (1) Write steps, commands, and checks. (2) Describe clearly *when* to use it. (3) Keep one skill per workflow.
- **Best Free Resources:** `agentskills.io` · *Extend Claude with skills* (Claude Code Docs).

### 12 — Evals Before Shipping
- **Idea:** Fixed set of test cases run before shipping any prompt, model, or tool change.
- **When to use:** Whenever changing a prompt, model, or tool to check for regressions.
- **3 Tips:** (1) Collect real failures, not easy made-up cases. (2) Score each output with a clear pass rule. (3) Run the exact same set after every change.
- **Best Free Resources:** *Demystifying evals for AI agents* (Anthropic).

### 13 — LLM-as-Judge
- **Idea:** Uses a model to score another model's open-ended output against a written rubric.
- **When to use:** Open-ended outputs where exact string matching fails.
- **3 Tips:** (1) Include pass and fail examples in the rubric. (2) Ask for the **reason before the score**. (3) Spot-check a sample yourself.
- **Best Free Resources:** *Using LLM-as-a-Judge for evaluation* (Hamel Husain) · *Demystifying evals for AI agents* (Anthropic).

### 14 — Tracing and Observability
- **Idea:** Records each step of an agent run: prompt, tool calls, outputs, time, and cost.
- **When to use:** When an agent fails and you can't tell which step broke.
- **3 Tips:** (1) Log input & output of every tool call. (2) Give each run one trace ID. (3) Inspect slow and expensive traces first.
- **Best Free Resources:** *Langfuse docs* · *OpenTelemetry documentation*.

### 15 — Guardrails Against Prompt Injection
- **Idea:** Checks stopping untrusted text from steering the agent into unintended actions.
- **When to use:** Whenever reading web pages, emails, docs, or untrusted tool outputs.
- **3 Tips:** (1) Treat retrieved content as data, not instructions. (2) Limit tool permissions (least privilege). (3) Require human approval before high-impact actions (send, pay, delete).
- **Best Free Resources:** *LLM01: Prompt Injection* (OWASP GenAI Security Project) · *Prompt injection series* (Simon Willison).

### 16 — Human-in-the-Loop Approvals
- **Idea:** Pause the agent before risky/irreversible steps and wait for human approval.
- **When to use:** Deploys, payments, emails, or deleting data.
- **3 Tips:** (1) Show the exact action and its inputs. (2) Ask only before risky steps (avoid click fatigue). (3) Log who approved what.
- **Best Free Resources:** *Human-in-the-loop* (OpenAI Agents SDK).

### 17 — Git Worktrees for Agents
- **Idea:** Second working folder of the same repo on its own branch so agents work in parallel without overwriting each other.
- **When to use:** Two agents (or you + an agent) editing the same repo simultaneously.
- **3 Tips:** (1) Give each agent its own worktree and branch. (2) Merge via git, not file copy. (3) Remove worktrees when done.
- **Best Free Resources:** *git-worktree documentation* · *Run parallel sessions with worktrees* (Claude Code Docs).

### 18 — Token Cost Per Task
- **Idea:** Total spend across every model call, retry, and tool step to finish one job — not price per token.
- **When to use:** Comparing models or prompts (a cheap model that retries often can cost more).
- **3 Tips:** (1) Sum every call in the task. (2) Count input, output, and cached tokens separately. (3) Track cost alongside pass/fail rate.
- **Best Free Resources:** *Manage costs effectively* (Claude Code Docs) · `tiktoken` (OpenAI, GitHub).

### 19 — Fallbacks and Retries
- **Idea:** Backup plan when a model/API call fails, times out, or returns unusable output.
- **When to use:** Anything a user depends on.
- **3 Tips:** (1) Retry timeouts/rate limits with short backoff (not bad requests). (2) Fall back to another model only after retry limit. (3) Set a max attempt cap.
- **Best Free Resources:** *Error codes* (OpenAI API) · *Fallbacks / provider failover* (LiteLLM).

### 20 — Local Models for Private Data
- **Idea:** Run open-weight models on your own machine so private data never leaves to an outside API.
- **When to use:** Drafts, search, or extraction on sensitive local files.
- **3 Tips:** (1) Pick a model that fits RAM/GPU (disk swap is too slow). (2) Keep private folders out of cloud sync. (3) Check the license before shipping commercially.
- **Best Free Resources:** *Ollama* · `ollama/ollama` (GitHub).
