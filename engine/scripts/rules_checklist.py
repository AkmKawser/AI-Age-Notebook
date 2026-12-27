"""One entry for EVERY rule in rules/universal_rules.md, plus the deep content checks of a Concept note.

"code"  a script checks it (this file or watch_rules_gate.py)
"hand"  needs a person's or the agent's judgement; the text says what to look at
"na"    does not apply to a note file (process, repository or live Google Doc work); the text says why

The gate blocks every note while any rule or section has no entry here.
Usage: python rules_checklist.py                 print the ledger
       python rules_checklist.py NOTE.docx ...   run the deep checks and summarise
"""

import re
import sys
from pathlib import Path

RULES_FILE = Path(__file__).resolve().parents[2] / "rules" / "universal_rules.md"

LEDGER: dict[str, tuple[str, str]] = {}


def add(kind: str, text: str, *keys) -> None:
    for key in keys:
        LEDGER[str(key)] = (kind, text)


# --- checked by code
add("code", "Citations and the reference list match 1 to 1", 7)
add("code", "No ASCII or box drawings", 18, 19)
add("code", "Diagrams at least 3840 px wide", 20, 26)
add("code", "Step 15 has history with a year and explains the name", 29, 30)
add("code", "Every diagram step has a diagram and every table step a table", 31, 35, 93)
add("code", "Picture size inside the landscape limits", 34, 49, 86)
add("code", "Enough 'That is,' style unpacking (a count; every line is also read by hand)", 37)
add("code", "backend and frontend spelled as one word", 48)
add("code", "Tables 648pt wide", 56)
add("code", "Yellow key phrases present", 58)
add("code", "Real-world example step has a words table and 'What to notice'", 59)
add("code", "Concept step: 'Why this matters', 5+ paragraphs, 'What this is NOT', 'Key idea'", 65)
add("code", "Narrative steps 6+ paragraphs, other steps 2+ paragraphs", 68)
add("code", "Word floor per step", 70)
add("code", "No sentence longer than 30 words", 63, 73)
add("code", "Blue bracketed definitions present", 83)
add("code", "11pt body text", 87)
add("code", "'How to read' block under every diagram", 88)
add("code", "'In real life' opening names software or hardware", 92)
add("code", "Preflight: 22 steps, 10+ diagrams, 5+ tables", 94)
add("code", "Description under every diagram", 100)
add("code", "Centred dark banner with yellow subtitle", 101)
add("code", "22 steps in the Brain-First order", 105)
add("code", "Gate run and rules hash recorded", 75, 110)
add("code", "Real photo with credit line, or 'No real-world object'", 111)
add("code", "Alex Xu pattern only (ALEX_XU_STYLE.md); shape choice is also checked by eye", "3.4", 113)
add("code", "watch_diagram_store.problems(): icons, shapes and diagrams are stored; no builder draws its own shape", 114)
add("code", "watch_diagram_overlap.verify_docx(): every drawing was measured after it was drawn", 115)
add("code", "watch_diagram_overlap.blank_border(): no picture has white bands around its content", 116)
add("agent", "watch_agent_activity.py: read what other agents changed and announce your own work before publishing", 117)

add("code", "note_learning.py: learning list taught, main picture complete, beginner review passed", 118)
add("code", "watch_rules_gate.py: step 4 has the official definition with its source, then That is, then In simple words", 119)
add("code", "note_learning.py part_errors(): one step 7 section per named part, same layout", 120)
add("code", "note_learning.py cover_errors(): every source file listed and every point found in the note", 121)
add("code", "Real photo or 'No real-world object' in every part section", 122)
add("code", "check_index_sync.py: no empty System Design? cell in the Master Index", 123)
add("agent", "Index every topic; write notes only for topics marked Yes", 124)
add("code", "watch_rules_gate.py deck_errors(): the deck renders with no text overflow", 125)

# --- added 2026-12-25
add("hand", "Read the user's sources for the topic (Source Links tab, or their books), write in own words and credit them", 129)
add("na", "About the Master Index 'Added On' column, not a note file", 130)
add("na", "About the Master Index 'Case Studies' tab and the missing overview file, not a note file", 131)
add("manual", "Plain words from beginner to advanced, every word explained where it appears (judged by reading)", 132)
add("gate", "Every section has a diagram and a real-life photo", 133)
add("manual", "Rows of text are a table, never a picture (note_md.py refuses @cols)", 134)

# --- needs judgement
add("hand", "Plain mentor English and each unclear line unpacked", 6, 24, 27)
add("hand", "Terms defined before first use, anatomy before action", 82)
add("hand", "Diagrams show an idea, not the sentences; icons rather than text boxes", 47)
add("hand", "Look at every rendered image for overlap or clipping", 2)
add("hand", "Extra graphs where a law or curve is taught", 66)
add("hand", "Bold indigo ordering markers", 64)
add("hand", "Code blocks run or are stated as not run", 15)
add("hand", "Delete older duplicates through .trash", 112)
add("hand", "Step 5 grows from one machine to scale, stage by stage", "3.6")
add("hand", "Upload only with the kawserreading account", 95)
add("hand", "One Google Doc per sub-topic", 96)
add("hand", "Folder overview doc lists the notes (the user's own doc is never edited)", 97)
add("hand", "Missing concepts added to the Master Outline", 98)
add("hand", "Outline rows marked Written with links", 33, 67)
add("hand", "Outline Note Type column", 108)
add("hand", "Progress bar shown", 109)
add("hand", "Sample shown before large redraws; only what the user names", 40, 41)
add("hand", "Log the session in chatLog; commit and push only own files", 1, 3, 61, 90)
add("hand", "Every new rule gets an entry here", 36, 46, 84, 103, 104)

# --- not a note file
add("na", "Choices are asked when real trade-offs exist", 4)
add("na", "Editing a doc the user shared (these notes are new files)", 5, 21, 22, 23, 32, 43, 44, 50, 51, 52, 74, 102)
add("na", "Repository folders, README, index, outline, books", 8, 10, 11, 12, 13, 16, 57, 76, 91)
add("na", "LLD topics only", 9)
add("na", "Book or course query answers", 14)
add("na", "Animated SVG for Markdown files", 17)
add("na", "Superseded by Rule 90 for Claude's own files", 28)
add("na", "Architecture-pattern tab standard, replaced for these notes by Rule 105", 25, 42, 55, 60, 69, 71, 72)
add("na", "Diagram dropdown of a live tab (new files use Rule 93)", 45, 62)
add("na", "Editing the user's chosen tab (replaced by Rule 96)", 53)
add("na", "Gemini styling and browser publishing tools", 38, 54, 89)
add("na", "Diagram images inserted by Drive link (notes embed them)", 39)
add("na", "Tooling: manifests, watchers, mirrors, commit messages", 77, 78, 79, 80, 81)
add("na", "Chat replies in English", 85)
add("na", "Projects, catalog and case-study notes", 99, 106, 107)
add("na", "Sections 3.1 to 3.3 and 3.7 restate Rules 56 to 105 for live tabs", "3.1", "3.2", "3.3", "3.7")
add("na", "One Drive folder per note: where files sit in Drive, not checkable from a file", 126)
add("na", "Drive scaffolding and Master Index names: where files sit in Drive, not checkable from a file", 127)
add("na", "Data ingestion, ask before using a source: agent behaviour, not checkable from a note file", 128)
add("na", "Never auto-restore user deletions without asking: agent behaviour, not checkable from a file", 135)


def missing() -> list[str]:
    files = [RULES_FILE, *sorted(RULES_FILE.parent.glob("rules-*.md"))]
    text = "\n".join(f.read_text(encoding="utf-8") for f in files)
    keys = re.findall(r"^### Rule (\d+):", text, re.M) + re.findall(r"^### (3\.\d+) ", text, re.M)
    return sorted({k for k in keys if k not in LEDGER}, key=float)


NARRATIVE = {1, 2, 4, 5, 8, 11, 13, 14}
DIAGRAM_STEPS = (1, 2, 4, 5, 8, 9, 11, 12, 13, 14)
TABLE_STEPS = (6, 7, 10, 15, 17, 18, 19, 20, 21)


def read_steps(path: Path) -> list[dict]:
    from docx import Document
    from docx.oxml.ns import qn
    from docx.text.paragraph import Paragraph

    doc = Document(str(path))
    steps: list[dict] = []
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:tbl"):
            if steps:
                steps[-1]["tables"] += 1
            continue
        if child.tag != qn("w:p"):
            continue
        p = Paragraph(child, doc._body)
        if p.style.name == "Heading 2":
            steps.append({"paras": [], "all": [], "images": 0, "tables": 0})
        elif steps:
            if child.findall(".//" + qn("w:drawing")):
                steps[-1]["images"] += 1
            t = p.text.strip()
            code = any(r.font.name == "Consolas" for r in p.runs)  # code is not prose: no citations or sentences
            if t and not code:
                steps[-1]["all"].append(t)
                if p.style.name != "Heading 3" and not re.match(r"(Diagram \d+|How to read|Image credit)", t):
                    steps[-1]["paras"].append(t)
    return steps


def deep_checks(path: Path) -> list[str]:
    steps = read_steps(path)
    if len(steps) != 22:
        return []  # the 22-step check reports this
    S = {i: s for i, s in enumerate(steps, 1)}
    text = {i: "\n".join(s["all"]) for i, s in S.items()}
    out: list[str] = []
    no_dia = [i for i in DIAGRAM_STEPS if not S[i]["images"]]
    if no_dia:
        out.append(f"Rule 93: no diagram in steps {no_dia}")
    no_tab = [i for i in TABLE_STEPS if not S[i]["tables"]]
    if no_tab:
        out.append(f"Rule 93: no table in steps {no_tab}")
    thin = [i for i in range(1, 22) if len(S[i]["paras"]) < (6 if i in NARRATIVE else 2)]
    if thin:
        out.append(f"Rule 68: too few paragraphs in steps {thin}")
    body = "\n".join(text[i] for i in range(1, 22))
    cited = {n for group in re.findall(r"\[(\d+(?:, *\d+)*)\]", body) for n in re.findall(r"\d+", group)}
    listed = set(re.findall(r"^\[(\d+)\]", text[22], re.M))
    if cited != listed:
        out.append(f"Rule 7: cited {sorted(cited, key=int)} but listed {sorted(listed, key=int)}")
    if not re.search(r"\b(19|20)\d\d\b", text[15]) or not re.search(r"name|called|word", text[15], re.I):
        out.append("Rule 29/30: step 15 needs a year and why it has this name")
    if not S[9]["tables"] or "What to notice" not in text[9]:
        out.append("Rule 59: step 9 needs a words table and 'What to notice'")
    lacking = [w for w in ("Why this matters", "What this is NOT", "Key idea:") if w not in text[4]]
    if lacking or len(S[4]["paras"]) < 5:
        out.append(f"Rule 65: step 4 lacks {lacking or 'five paragraphs'}")
    real = next((t for t in text[1].split("\n") if t.startswith("In real life:")), "")
    if not re.search(r"software|hardware|program|physical|machine|device|cable", real, re.I):
        out.append("Rule 92: 'In real life:' does not say whether this is software or hardware")
    long = [s for s in re.split(r"(?<=[.!?])\s+", " ".join(p for s_ in steps[:21] for p in s_["paras"]
                                                  # Rule 119: an official definition is quoted word for word
                                                  if not p.startswith(("Official definition of ", "Definition of "))))
            if len(s.split()) > 30]
    if long:
        out.append(f"Rule 63/73: {len(long)} sentence(s) over 30 words")
    return out


def main(paths: list[str]) -> None:
    if not paths:
        for key in sorted(LEDGER, key=float):
            print(f"{key:>4}  {LEDGER[key][0]:4}  {LEDGER[key][1]}")
    count = {k: sum(v[0] == k for v in LEDGER.values()) for k in ("code", "hand", "na")}
    print(f"\n{len(LEDGER)} entries: {count['code']} code, {count['hand']} hand, {count['na']} not applicable; missing: {missing() or 'none'}")
    if not paths:
        return
    totals: dict[str, list[str]] = {}
    for i, p in enumerate(paths, 1):
        for error in deep_checks(Path(p)):
            totals.setdefault(error.split(":")[0], []).append(Path(p).name.split()[0])
        print(f"[{'#' * (20 * i // len(paths)):-<20}] {i}/{len(paths)}", end="\r")
    print(f"\nChecked {len(paths)} notes")
    for rule, notes in sorted(totals.items()):
        print(f"  {rule}: {len(set(notes))} notes fail")


if __name__ == "__main__":
    main(sys.argv[1:])
