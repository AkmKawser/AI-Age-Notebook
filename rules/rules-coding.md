# Coding Rules (`rules/rules-coding.md`)

Subject-specific mandatory rules for **Project 1 — `1. Coding`**. All rules in [`universal_rules.md`](universal_rules.md) (including **Rules 160–169**) apply here as well.

---

## Coding-Rule 1: Cognitive 8-Block Coding Domain Plug-In (Added 2026-12-31)

Every note in **`1. Coding`** follows the universal **Cognitive 8-Block Architecture** (`Rule 169`, [`documentation/note-gold-standard.md`](../documentation/note-gold-standard.md)) using these **Coding-specific domain slots**:

1. **Block 1 Upfront Context (instead of Hardware/RAM):** State **Language, runtime, and core constraints** upfront (e.g., Python/Java/Go version, input size `N`, memory/time limits).
2. **Block 2 Coding 4-Layer Map:**
   - **`Concept / Pattern`** — *What problem-solving idea is this?* (e.g., Two Pointers, Sliding Window, Dynamic Programming)
   - **`Syntax / API`** — *How do I write or call it?* (e.g., `dict.get()`, `deque`, slices, lambdas)
   - **`Paradigm`** — *What style of program organization applies?* (e.g., Imperative, OOP, Functional, Recursive)
   - **`Library`** — *What standard or third-party module implements it?* (e.g., `collections`, `heapq`, `itertools`)
3. **Block 3 Buildup:** Progress **`Brute Force → Better Data Structure → Optimal Algorithm`**. Each stage clearly names what bottleneck it eliminates in the previous one.
4. **Block 4 Internals:** Show **dry-run trace tables, stack/heap/pointer state, and loop invariants**.
5. **Block 5 Code:** Clean **runnable code + unit tests & edge cases** (empty input, single element, duplicates, overflow, negative values).
6. **Block 6 Failures:** Cover **off-by-one errors, stack overflow, mutation bugs, and TLE/MLE** (Time/Memory Limit Exceeded).
7. **Block 7 Decision Gate & Lock-In:** Include **Time/Space Big-O & data-structure trade-offs** (`When NOT to Use`) + **3–5 Active-Recall Check Questions** + **1-Minute Cheat Sheet**.
8. **Clean Textbook Prose:** Never leak internal rule IDs like `(Rule N)` or `(TOC roadmap: ...)` into reader-facing Google Docs.
