# Unified Content-Type Standard (Rule 182)

This standard locks in **one shared 9-step cognitive spine (`0 Orient → 8 Retain`)** adapted cleanly to each note's **Master Sheet `Note Type`** across all subjects (`Development`, `System Design`, `Artificial Intelligence`, `Coding`, and any future domain).

> **Canonical Source of Truth:** Before writing, rewriting, or auditing any note, agents MUST read the target row's **`Note Type`** from the Master Sheet (Column `E`), follow its exact 9-step blueprint below, and satisfy all **4 Universal Quality Rules**.

---

## 1. The 4 Core Formats (+ Optional 5th: `Walkthrough`)

| `Note Type` | Core Question | Goal (What the Reader Can Do After) | Best For |
|---|---|---|---|
| **`Concept`** | *How does this work?* | **Explain and implement** | Fundamental mechanisms, protocols, internals, language/AI core ideas (e.g., TCP, Event Loop, Transformers). |
| **`Concept + Comparison`** | *How does each tool solve the same problem?* | **Compare and choose** | Cross-framework / cross-tool topics showing one shared concept across a fixed stack (e.g., Routing, ORM, State, Auth across frameworks). |
| **`Catalog`** | *What options exist?* | **Find and select** | Reference inventories of tools, cloud services, patterns, libraries, or algorithms with crisp selection criteria. |
| **`Pattern`** | *How should I design this recurring solution?* | **Apply and adapt** | Reusable architectural, coding, or AI design patterns (e.g., Circuit Breaker, Saga, Repository, Orchestrator–Worker). |
| **`Walkthrough`** *(Optional 5th)* | *How do I build this end-to-end?* | **Complete a working project** | Hands-on step-by-step build tutorials, labs, and end-to-end implementation guides. |

> **Note:** These **5 categories** (`Concept`, `Concept + Comparison`, `Catalog`, `Pattern`, `Walkthrough`) are the **final, locked Master Sheet dropdown options**. Legacy `Case Study`, `Project`, `Step`, and `Overview` (Rule 137) are retired — never create or select them.

---

## 2. The 9 Unique Cognitive Verbs (`0 → 8`)

Every note progresses through the exact same **9 cognitive verbs** in order — preventing missing sections, recycled tables, and random structure drift:

| Step | Cognitive Verb | Reader's Question |
|---|---|---|
| **`0`** | **`Orient`** | *What will I learn?* |
| **`1`** | **`Motivate`** | *Why does this matter?* |
| **`2`** | **`Model`** | *What mental picture should I hold?* |
| **`3`** | **`Understand`** | *How does it behave?* |
| **`4`** | **`Inspect`** | *What happens internally?* |
| **`5`** | **`Apply`** | *Can I use it?* |
| **`6`** | **`Diagnose`** | *What goes wrong?* |
| **`7`** | **`Judge`** | *When should I choose it?* |
| **`8`** | **`Retain`** | *What should I remember?* |

---

## 3. Full 9-Step Matrix (`0–8`) Across All 5 Formats

| Step & Verb | `Concept` | `Concept + Comparison` | `Catalog` | `Pattern` | `Walkthrough` *(Optional 5th)* |
|---|---|---|---|---|---|
| **`0` · `Orient`** | Topic card, active `Source Mode` badge, HTML deck link & preview, Topic Sentence, Full-Note Summary **table**, `TL;DR (3 Things)`. | Topic card, active `Source Mode` badge, HTML deck link & preview, shared problem statement, **stack scope badge** (e.g., 5 Backend + 3 Frontend), Summary **table**, `TL;DR`. | Topic card, active `Source Mode` badge, HTML deck link & preview, **scope & inventory count** (`N` options), Summary **table**, `TL;DR`. | Topic card, active `Source Mode` badge, HTML deck link & preview, pattern **intent sentence**, Summary **table**, `TL;DR`. | Topic card, active `Source Mode` badge, HTML deck link & preview, **final build outcome**, prerequisites & time estimate, Summary **table**. |
| **`1` · `Motivate`** | External pain (what broke before), everyday analogy, core definition, domain upfront context, beginner-readable `Figure 1`. | Shared real-world pain every tool must solve, one common analogy, why frameworks diverge, beginner-readable `Figure 1`. | Why picking the right option matters (cost/scale/lock-in pain), decision stakes, categorization criteria, landscape `Figure 1`. | Recurring problem & forces that break naive code, analogy, exact context where the pattern appears, `Figure 1`. | What we are building & why, finished-app preview / architecture `Figure 1`, exact problem this build solves. |
| **`2` · `Model`** | Zoom-Out ecosystem visual + **Domain 4-Layer Map** (`Pattern → Protocol → Style → Tool` or domain equivalent) + `Do Not Confuse` box. | **Shared mental model** diagram separating invariant core from framework-specific surface + **Domain 4-Layer Map** + `Do Not Confuse` box. | **Taxonomy / grouping tree** (categories, tiers, axes) + **Domain 4-Layer Map** + `Do Not Confuse` box for look-alike tools. | **Roles & collaborations diagram** (participants & contracts) + **Domain 4-Layer Map** + `Do Not Confuse` (vs. sibling patterns). | **End-to-end build map** (project folders, runtime components, data flow) + **Domain 4-Layer Map** + key terms. |
| **`3` · `Understand`** | First-principles buildup (`Level 0 → Level 1 → Level 2 → Scale`), each stage fixing a specific flaw in the previous one. | **Concept baseline first** (how the shared mechanism works *before* naming tools), then side-by-side behavioral matrix across the target stack. | **Compact profile per option** (core idea, best fit, key constraint, maturity) grouped cleanly by category — never skipping entries. | **Behavioral contract** (normal flow, invariants, preconditions/postconditions, key variants) using the running example. | **Setup & milestone breakdown** (environment, scaffolding, Milestone 1 → Milestone `N` goals) with clear checkpoints. |
| **`4` · `Inspect`** | Inside the black box: named parts, exact step-by-step trace, byte/header/state math, `Pause & Guess:` callout, mechanism diagrams. | **Internal mechanics side-by-side**: how each tool actually executes the running example under the hood (lifecycle, overhead, abstractions, `Pause & Guess:`). | **Deep-dive comparison axes** (architecture, internals, performance, pricing/limits, ecosystem lock-in) + `Pause & Guess:` spotlight on surprising differences. | **Internal sequence & edge mechanics** (state transitions, failure paths, concurrency/idempotency details, `Pause & Guess:`). | **Critical internals explained as you build** (why each key config/file/wiring choice works, `Pause & Guess:` before non-obvious steps). |
| **`5` · `Apply`** | **One complete REAL runnable example** (teal `Consolas` box + line-by-line walkthrough + verification/test command). | **Same running example implemented cleanly** in the stack's primary/representative tools (real runnable snippets + shared verification output). | **Quick-start decision recipe + 1–2 runnable starter snippets** showing how to try or evaluate the top pick(s). | **Real runnable reference implementation** (teal `Consolas` box + clean interfaces + test/verification check). | **Full step-by-step runnable build** (ordered `Step 1..N` code blocks, commands, expected output, and verification test at each milestone). |
| **`6` · `Diagnose`** | **`Symptom / Mistake → Why It Breaks → Fast Fix`** playbook (beginner traps + 3 AM production failures). | **Per-tool gotchas & migration traps** (`Tool / Symptom → Why It Breaks → Fast Fix`) highlighting where mental models fail when switching tools. | **Common selection mistakes & hidden traps** (`Wrong Choice / Symptom → Why It Fails → Better Alternative / Fix`). | **Anti-patterns, misuse & debugging table** (`Anti-Pattern / Symptom → Failure Mode → Refactor / Fix`). | **Troubleshooting & common build errors** (`Error / Symptom → Root Cause → Fast Fix`) covering setup, runtime, and deploy issues. |
| **`7` · `Judge`** | Close-relatives comparison table + **`When NOT to Use`** gate + trade-offs + **`Active-Recall Check (3–5 Qs)`** + **`1-Minute Cheat Sheet`**. | **Decision Matrix ("Choose X when…")** + **`When NOT to Use`** gate + migration/trade-off summary + **`Active-Recall Check (3–5 Qs)`** + **`1-Minute Cheat Sheet`**. | **Final recommendation matrix** ("Start here if… / Switch to X when…") + **`When NOT to Use`** gate + **`Active-Recall Check (3–5 Qs)`** + **`1-Minute Cheat Sheet`**. | **Pattern vs. alternatives matrix** + **`When NOT to Use`** (over-engineering check) + **`Active-Recall Check (3–5 Qs)`** + **`1-Minute Cheat Sheet`**. | **Production-readiness checklist**, extensions / next builds, trade-offs made, **`Active-Recall Check (3–5 Qs)`** + **`1-Minute Cheat Sheet`**. |
| **`8` · `Retain`** | Clean numbered `[1], [2]` references + exact live source counts matching `_NoteSourcesDB` (strictly last section). | Clean numbered `[1], [2]` references (official docs per compared tool + user sources) matching `_NoteSourcesDB`. | Clean numbered `[1], [2]` references (official product/spec links + user sources) matching `_NoteSourcesDB`. | Clean numbered `[1], [2]` references (seminal books/RFCs/repos + user sources) matching `_NoteSourcesDB`. | Clean numbered `[1], [2]` references (repo/starter links, official docs + user sources) matching `_NoteSourcesDB`. |

---

## 4. The 4 Universal Quality Rules (Mandatory for ALL 5 Formats)

1. **Progressive Disclosure:**
   - Move smoothly from **plain-English big picture → core behavior → internals → edge cases → judgment**.
   - Never dump advanced jargon, research papers, or framework-specific optimizations before the reader understands the underlying concept.
   - Define every unfamiliar term inline on first mention in **Blue `#1D4ED8` brackets `( ... )`** (Rule 83), and unpack dense statements inline using **Rule 37** same-paragraph explainers.

2. **One Running Example:**
   - Anchor the entire note (from `Motivate` through `Apply` and `Diagnose`) on **one single concrete scenario** (e.g., an e-commerce order checkout, a chat message, a blog post API).
   - For **`Concept + Comparison`**, implement that **exact same** running example across the compared tools so differences are immediately comparable — never switch examples mid-note.

3. **Evidence & Verification:**
   - Clearly distinguish **three claim tiers** throughout the note:
     - **Official behavior** — backed by specs, RFCs, official docs, or verified user sources (`[Source: ...]` yellow `#FEF08A` for user sources per Rule 141, `[Ref: ...]` for verified `[W]` sources per Rule 181).
     - **Common practice** — widely adopted industry conventions (clearly labeled as convention, not spec law).
     - **Recommendations** — engineering opinions and trade-off advice (clearly framed with *when* and *why* they apply).
   - Never invent numbers, benchmarks, dates, or fake source tags.

4. **Adaptive Depth:**
   - Scale depth to the topic's **real complexity and scope** — never pad a simple topic into a bloated textbook wall, and never compress a foundational system design topic into shallow slogans.
   - Every section must earn its space by teaching something new (zero box-filling or recycled bullet lists).

---

## 5. Application Frameworks Default Stack (`APPLICATION FRAMEWORKS` Section)

For every **`Concept + Comparison`** note under **`APPLICATION FRAMEWORKS`**, compare the concept across this **locked default shortlist** unless the user explicitly overrides a row:

- **5 Backend Frameworks:**
  1. **`WordPress`** *(PHP CMS / theme & plugin runtime)*
  2. **`Laravel`** *(PHP MVC full-stack framework)*
  3. **`Django`** *(Python batteries-included framework)*
  4. **`Spring Boot`** *(Java enterprise framework)*
  5. **`Express.js`** *(Node.js / JavaScript minimal framework)*

- **3 Frontend Frameworks:**
  1. **`React`** *(Component UI library / ecosystem)*
  2. **`Angular`** *(Full-featured TypeScript framework)*
  3. **`Vue.js`** *(Progressive component framework)*

> When a topic applies strictly to Backend or strictly to Frontend (e.g., Database Migrations vs. Client-Side DOM Diffing), mark non-applicable frameworks explicitly as `N/A — <1-line reason>` instead of silently dropping them.
