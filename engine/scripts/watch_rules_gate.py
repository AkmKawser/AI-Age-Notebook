"""Universal Rules gate and watcher (Rule 110).

No note is published unless (1) the agent read every line of the current rules/universal_rules.md and rules/rules-*.md
and (2) the note file passed the machine checks against that same version of the rules.

    python watch_rules_gate.py --watch                 track the rules file (background watcher)
    python watch_rules_gate.py --once                  refresh the watcher state one time
    python watch_rules_gate.py status                  current rules version and unchecked new rules
    python watch_rules_gate.py check NOTE.docx --type concept|catalog|case-study|project|overview|step
    python watch_rules_gate.py check DECK.pptx --type deck
    python watch_rules_gate.py hook                    Claude Code hook (reads the event from stdin)

State lives in ~/.system-design-gate (outside the repository, so it is never pushed).
"""

import argparse
import hashlib
import json
import re
import socket
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RULES = REPO / "rules" / "universal_rules.md"
HOME = Path.home() / ".system-design-gate"
STATE, RECEIPTS, READS, LOG = (HOME / n for n in ("state.json", "receipts.json", "reads.json", "watcher.log"))

# Highest rule number whose effect on this checker has been reviewed (Rule 75).
# A newer rule blocks every note until a check is added (or judged uncheckable) and this is raised.
REVIEWED_UP_TO = 150  # 150 (proactive paragraph-to-diagram visual trigger scan) audited by Agent 05; 149 (3-tier web & engineering blog research policy) audited by Agent 05; 148 (mandatory 'What Figure N Teaches:' walkthrough & zero back-to-back diagrams) audited by Agent 05; 147 (mandatory illustrated analogies via custom editorial art & proactive concept-enrichment visuals) audited by Agent 05; 146 (direct deep-slide URL anchors #slide=id.<OBJECT_ID> for section-level Doc->Slides links) audited by Agent 05; 145 (standalone Zero-to-Senior A-to-Z textbook progression: 0-knowledge beginner clarity -> Staff system design mastery) audited by Agent 05; 144 (recreate source course animations dynamically in Slides + clickable Doc-to-Slides animation_link boxes) audited by Agent 05; 143 (extract & adapt images/figures from user-provided courses/PDFs/URLs into Pro C4-Plus visuals, not text only) audited by Agent 05; 142 (near-100% concept capture from user-provided external sources, concept-level audit >=90%) audited by Agent 05; 141 (highlighted [Source: ...] inline attribution for user-provided sources) audited by Agent 05; 140 (Cold-Read Fresher Audit, Anti-Box-Filling, 1-term-per-row R138, real Sec 5 code, /present Slides links) audited by Agent 05; 139 (HITL choice between Single-Agent main & Multi-Agent branch) is agent workflow behaviour, not checkable from a file; 138 (Pattern->Protocol->Style->Tool table + Do Not Confuse collision box + Tech deck slide) audited by term-coverage check; 137 (no Overview Docs) is Sheet/Drive policy; 136 (move deleted Drive items to .trash folder instead of Trash) is Drive-action behaviour, not checkable from a file; 135 (never auto-restore user deletions) is agent behaviour, not checkable from a file; 134 (no text-card pictures) is refused by note_md.py; 132 (plain words) is judged by reading; 133 by section_picture_errors(); 129 (write from the user's sources), 130 (Added On index column) and 131 (case study index tab, no overview) are not checkable from a note file; 127 (Drive layout) and 128 (ask before using a source) are not checkable from a note file; 126 (one Drive folder per note) is where files sit in Drive, not checkable from a note file; 124 (which topics get notes) is agent behaviour; 125 decks: deck_errors(); 123 is the index column, checked by check_index_sync.py; 117 is agent behaviour; 118, 120-122 are checked by note_learning.py; 119 by definition_errors()

STEPS_105 = ["problem", "analogy", "basics", "concept in detail", "buildup", "fits", "parts", "cooperate",
             "real-world", "use it", "inside the tools", "code", "testing", "deeper", "name", "3 am",
             "mistakes", "relatives", "trade-offs", "interviewer", "check yourself", "references"]
NARRATIVE = {1, 2, 4, 5, 8, 9, 11, 13, 14}
H2_COUNT = {"catalog": 9, "case-study": 8}


def rules_files() -> list[Path]:
    """Every rules file: the universal one and each subject's rules/rules-<subject>.md."""
    return [RULES, *sorted(RULES.parent.glob("rules-*.md"))]


def rules_text() -> str:
    return "\n".join(f.read_text(encoding="utf-8") for f in rules_files())


def rules_hash() -> str:
    return hashlib.sha256(rules_text().replace("\r\n", "\n").encode()).hexdigest()


def rule_numbers() -> list[int]:
    return sorted({int(n) for n in re.findall(r"^### Rule (\d+):", rules_text(), re.M)})


def unreviewed() -> list[int]:
    return [n for n in rule_numbers() if n > REVIEWED_UP_TO]


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save(path: Path, data: dict) -> None:
    HOME.mkdir(exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
    tmp.replace(path)


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------------ checks
DEFINITION = re.compile(r'^Official definition of [^(]+\(.+?\): ["\u201c].+["\u201d]\.?( \[\d+\])+$')


def definition_errors(paragraphs: list[str]) -> list[str]:
    """Rule 119: official wording with its source, then 'That is,', then 'In simple words:'."""
    body = [t for t in paragraphs if t]
    found = [i for i, t in enumerate(body) if t.startswith("Official definition of ")]
    if not found:
        return ["Rule 119: step 4 has no 'Official definition of <term> (<source>): \"...\" [n]' block"]
    errors = []
    for i in found:
        after = body[i + 1:i + 3] + ["", ""]
        if not (DEFINITION.match(body[i]) and after[0].startswith("That is,") and after[1].startswith("In simple words:")):
            errors.append(f"Rule 119: needs a named source, a quoted wording, [n], 'That is,' and 'In simple words:': {body[i][:70]}")
    return errors


def section_picture_errors(doc) -> list[str]:
    """Rule 133: each section has a drawn diagram and a real photo (a picture with an 'Image credit:' line)."""
    from docx.oxml.ns import qn
    from docx.text.paragraph import Paragraph

    found: list[list] = []  # [heading, pictures, photo credits]
    for block in doc.element.body.iterchildren():
        if block.tag == qn("w:p"):
            p = Paragraph(block, doc)
            if p.style.name == "Heading 2":
                found.append([p.text.strip(), 0, 0])
                continue
            if found:
                found[-1][2] += p.text.strip().startswith("Image credit:")
        if found:
            found[-1][1] += len(block.findall(".//" + qn("wp:inline")))
    errors = []
    for title, pictures, photos in found:
        if re.fullmatch(r"(\d+\.\s*)?References", title):
            continue
        missing = [name for name, n in (("a diagram", pictures - photos), ("a real-life photo", photos)) if n < 1]
        if missing:
            errors.append(f"Rule 133: section '{title}' needs {' and '.join(missing)}")
    return errors


def check_docx(path: Path, kind: str) -> list[str]:
    from docx import Document
    from docx.oxml.ns import qn

    doc = Document(str(path))
    errors: list[str] = []
    err = errors.append

    s = doc.sections[0]
    if not (abs(s.page_width.pt - 792) < 2 and abs(s.page_height.pt - 612) < 2):
        err("Rule 86: page must be US Letter Landscape (792x612pt)")
    size = doc.styles["Normal"].font.size
    if not size or size.pt != 11:
        err("Rule 87: body text must be 11pt")

    paras = doc.paragraphs
    texts = [p.text.strip() for p in paras]
    cells = [c.text for t in doc.tables for r in t.rows for c in r.cells]
    everything = "\n".join(texts + cells)
    xml = doc.element.body.xml

    h1 = [p for p in paras if p.style.name == "Heading 1"]
    if not h1:
        err("Rule 101: no Heading 1 title banner")
    else:
        x = h1[0]._p.xml
        yellow = any(int(c[:2], 16) > 200 and int(c[2:4], 16) > 180 and int(c[4:], 16) < 170
                     for c in re.findall(r'<w:color w:val="([0-9A-Fa-f]{6})"', x))
        if h1[0].alignment != 1 or 'w:fill="0F172A"' not in x.replace("0f172a", "0F172A") or "<w:br" not in x or not yellow:
            err("Rule 101: banner must be centred, #0F172A, with a yellow subtitle on a second line of the same heading")

    sections: list[tuple[str, list[str]]] = []
    for p, t in zip(paras, texts):
        if p.style.name == "Heading 2":
            sections.append((t, []))
        elif sections:
            sections[-1][1].append(t)

    images = [(sh.width.pt, sh.height.pt) for sh in doc.inline_shapes]
    lo, hi, tall = {"overview": (600, 648, 435), "step": (460, 648, 420)}.get(kind, (460, 525, 285))
    if kind not in ("overview", "step"):
        lo = 150  # Rule 116: a cropped picture may be narrow; it is never padded to fill the width
    bad = [f"{w:.0f}x{h:.0f}" for w, h in images if not (lo - 1 <= w <= hi + 1 and h <= tall + 1)]
    if bad:
        err(f"Rule 49/86: {len(bad)} image(s) outside {lo}-{hi}pt wide, {tall}pt high: {', '.join(bad[:5])}")

    for i, t in enumerate(doc.tables, 1):
        width = sum(int(g.get(qn("w:w"), 0)) for g in t._tbl.tblGrid.findall(qn("w:gridCol"))) / 20
        if abs(width - 648) > 3:
            err(f"Rule 56: table {i} is {width:.0f}pt wide, expected 648pt")
            break

    if kind != "step" and not any(t.startswith(("Image credit:", "No real-world object:")) for t in texts):
        err("Rule 111: add a real photo with an 'Image credit:' line (or a 'No real-world object:' line)")

    if kind in ("concept", "case-study", "catalog", "project"):
        errors += section_picture_errors(doc)

    n = len(images)
    how = sum(t.startswith("How to read Diagram") for t in texts)
    desc = sum(bool(re.match(r"Diagram \d+ Description:", t)) for t in texts)
    if how < n:
        err(f"Rule 88: {n} images but {how} 'How to read Diagram N:' blocks")
    if desc < n:
        err(f"Rule 100: {n} images but {desc} 'Diagram N Description:' blocks")

    if not re.search(r'w:color w:val="1D4ED8"', xml, re.I):
        err("Rule 83: no blue (#1D4ED8) bracketed definitions")
    if not re.search(r'w:fill="FFF59D"|w:highlight w:val="yellow"', xml, re.I):
        err("Rule 58: no yellow key-phrase highlight")
    if re.search(r"\b(back[\s-]end|front[\s-]end|full[\s-]stack)\b", everything, re.I):
        err("Rule 48: write backend, frontend and fullstack as one word")
    if re.search("[\u2500-\u257f]|\\+-{3,}\\+", everything):
        err("Rule 18: ASCII or box-drawing diagram found")

    if kind in H2_COUNT and len(sections) != H2_COUNT[kind]:
        err(f"Rule {106 if kind == 'catalog' else 107}: expected {H2_COUNT[kind]} sections, found {len(sections)}")

    if kind == "concept":
        titles = [s_[0].lower() for s_ in sections]
        if len(titles) != 22:
            err(f"Rule 105: expected 22 steps, found {len(titles)}")
        else:
            wrong = [i for i, (t, key) in enumerate(zip(titles, STEPS_105), 1)
                     if not t.startswith(f"{i}.") or key not in t]
            if wrong:
                err(f"Rule 105: steps out of the Brain-First order or misnamed: {wrong}")
            for i, (title, body) in enumerate(sections[:21], 1):
                need = 400 if i == 4 else 180 if i in NARRATIVE else 65
                words = len(" ".join(body).split())
                if words < need:
                    err(f"Rule 68/65: step {i} has {words} words, needs {need}")
            errors += definition_errors(sections[3][1])
        drawn = n - sum(t.startswith("Image credit:") for t in texts)
        if doc.core_properties.keywords != "diagrams:alex_xu":
            err("Section 3.4: diagrams must be drawn with the alex_xu_diagrams.py primitives (Alex Xu style only)")
        small = 0
        for rel in doc.part.rels.values():
            if "image" in rel.reltype and rel.target_part.partname.ext == "png":
                small += int.from_bytes(rel.target_part.blob[16:20], "big") < 3840
        if small:
            err(f"Rule 26: {small} diagram(s) narrower than 3840px")
        if drawn < 10:
            err(f"Rule 93/111: {drawn} conceptual diagrams (photos do not count), needs at least 10")
        if len(doc.tables) < 5:
            err(f"Rule 93: {len(doc.tables)} tables, needs at least 5")
        if not any(t.startswith("In real life:") for t in texts):
            err("Rule 92: missing the 'In real life:' software-or-hardware opening")
        if len(re.findall(r"\b(That is|In other words|By this I mean|For example),", everything)) < 15:
            err("Rule 37: too few 'That is,' / 'By this I mean,' explanations")
        if not re.search(r"\[\d+\]", "\n".join(texts)):
            err("Rule 7: no numbered [1] citations in the text")
    return errors


def deck_errors(path: Path) -> list[str]:
    """Rule 125: the gate renders the deck itself in PowerPoint; no text may overflow its box."""
    if path.suffix.lower() != ".pptx":
        return ["Rule 125: a deck is checked as the .pptx built by slides/note_deck.py."]
    script = Path(__file__).resolve().parent / "gdocs_notes" / "slides" / "check_deck.ps1"
    with tempfile.TemporaryDirectory() as out:
        run = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
                              "-Deck", str(path.resolve()), "-Out", out], capture_output=True, text=True, timeout=900)
    found = re.search(r"slides: (\d+)\s+overflows: (\d+)", run.stdout)
    if not found or not int(found[1]):
        return [f"Rule 125: the deck could not be measured: {run.stderr.strip()[-300:]}"]
    return [f"Rule 125: {found[2]} text boxes overflow"] if int(found[2]) else []


def check(path: Path, kind: str) -> list[str]:
    if unreviewed():
        return [f"Rule 75: rules {unreviewed()} are newer than the checker. Add their checks to watch_rules_gate.py "
                "(or confirm they cannot be checked) and raise REVIEWED_UP_TO."]
    if kind == "deck":
        return deck_errors(path)
    if path.suffix.lower() != ".docx":
        return ["Only .docx note files can be checked. Build the note as .docx."]
    import rules_checklist
    import watch_diagram_overlap
    import watch_diagram_store
    errors = [f"Rule {k}: no entry in rules_checklist.py" for k in rules_checklist.missing()]
    errors += watch_diagram_store.problems()
    errors += watch_diagram_overlap.verify_docx(path) + watch_diagram_overlap.untrimmed()
    errors += check_docx(path, kind)
    if kind == "concept":
        errors += rules_checklist.deep_checks(path)
        import note_learning
        errors += note_learning.problems(path)
    return errors


def run_check(path: Path, kind: str) -> int:
    errors = check(path, kind)
    receipts = load(RECEIPTS)
    key = file_hash(path)
    if errors:
        receipts.pop(key, None)
        save(RECEIPTS, receipts)
        print(f"GATE FAIL {path.name} ({kind}), {len(errors)} problem(s):")
        for e in errors:
            print("  -", e)
        return 1
    receipts[key] = {"rules": rules_hash(), "type": kind, "file": path.name, "at": datetime.now().isoformat(timespec="seconds")}
    save(RECEIPTS, receipts)
    print(f"GATE PASS {path.name} ({kind}) against rules {rules_hash()[:12]}")
    return 0


# ------------------------------------------------------------------ hook
def deny(reason: str) -> None:
    print("Blocked by the Universal Rules gate (Rule 110). " + reason, file=sys.stderr)
    sys.exit(2)


def record_read(session: str, name: str, first: int, last: int) -> None:
    reads = load(READS)
    entry = reads.get(session)
    if not isinstance(entry, dict) or entry.get("rules") != rules_hash():
        entry = {"rules": rules_hash(), "files": {}}
    entry["files"].setdefault(name, []).append([first, last])
    reads[session] = entry
    save(READS, reads)


def has_read(session: str) -> bool:
    """True only when the returned pages together cover every line of every rules file."""
    entry = load(READS).get(session)
    if not isinstance(entry, dict) or entry.get("rules") != rules_hash():
        return False
    for path in rules_files():
        covered = 0
        for first, last in sorted(entry["files"].get(path.name, [])):
            if first > covered + 1:
                break
            covered = max(covered, last)
        if covered < len(path.read_text(encoding="utf-8").rstrip("\n").split("\n")):
            return False
    return True


def hook() -> None:
    event = json.load(sys.stdin)
    name, args = event.get("tool_name", ""), event.get("tool_input") or {}
    session = event.get("session_id", "?")

    if name == "Read":  # PostToolUse: count the lines of the rules actually returned
        read = Path(args.get("file_path", "")).resolve()
        if read in [f.resolve() for f in rules_files()]:
            shown = (event.get("tool_response") or {}).get("file") or {}
            if shown.get("numLines"):
                first = int(shown.get("startLine", 1))
                record_read(session, read.name, first, first + int(shown["numLines"]) - 1)
        return

    how_to_read = f"First read every line of the file with the Read tool (in pages, using offset and limit): {', '.join(map(str, rules_files()))}"
    if name.endswith("__create_file"):
        mime = args.get("contentMimeType", "")
        if not re.search(r"document|wordprocessingml|text/(html|plain|markdown)", mime):
            return
        if not has_read(session):
            deny(how_to_read)
        ref = re.match(r"sha256:([0-9a-f]{64}):", args.get("base64Content", ""))
        if not ref:
            if args.get("base64Content") or args.get("textContent"):
                deny("Upload the checked .docx as a sha256 file reference, not as typed content.")
            return  # an empty doc carries no note content
        receipt = load(RECEIPTS).get(ref.group(1))
        if not receipt or receipt["rules"] != rules_hash():
            deny(f"This file has no passing check for the current rules. Run: python {Path(__file__).as_posix()} check FILE.docx --type TYPE")
    elif name.endswith("__update_doc"):
        if re.search(r"insertText|insertTable|insertInlineImage|replaceAllText", json.dumps(args)) and not has_read(session):
            deny(how_to_read)


# ------------------------------------------------------------------ watcher
def refresh(log: bool = True) -> dict:
    old = load(STATE)
    new = {"rules_hash": rules_hash(), "rules": rule_numbers(), "unreviewed": unreviewed()}
    if (new["rules_hash"], new["unreviewed"]) != (old.get("rules_hash"), old.get("unreviewed")):  # checker may change too
        added = sorted(set(new["rules"]) - set(old.get("rules", new["rules"])))
        new["changed_at"] = datetime.now().isoformat(timespec="seconds")
        new["added_last_change"] = added
        receipts = load(RECEIPTS)
        kept = {k: v for k, v in receipts.items() if v["rules"] == new["rules_hash"]}
        save(RECEIPTS, kept)
        save(STATE, new)
        if log:
            with LOG.open("a", encoding="utf-8") as f:
                f.write(f"{new['changed_at']} rules changed: {new['rules_hash'][:12]}, added {added}, "
                        f"unchecked {new['unreviewed']}, cancelled {len(receipts) - len(kept)} old pass(es)\n")
        return new
    return old


def watch() -> None:
    lock = socket.socket()
    try:
        lock.bind(("127.0.0.1", 47811))  # one instance only
    except OSError:
        return
    while True:
        try:
            refresh()
        except OSError:
            pass  # file busy during a git pull; try again
        time.sleep(5)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "hook":
        try:
            hook()
        except SystemExit:
            raise
        except Exception as e:  # fail closed: a broken gate must not let a note through
            deny(f"The gate itself failed: {e!r}")
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("command", nargs="?", choices=["check", "status"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--type", default="concept", choices=["concept", "catalog", "case-study", "project", "overview", "step", "deck"])
    ap.add_argument("--watch", action="store_true")
    ap.add_argument("--once", action="store_true")
    a = ap.parse_args()
    if a.watch:
        watch()
    elif a.command == "check":
        if not a.file:
            ap.error("check needs a file")
        sys.exit(run_check(Path(a.file), a.type))
    else:
        state = refresh()
        print(f"rules {state['rules_hash'][:12]}: {len(state['rules'])} rules, unchecked new rules: {state['unreviewed'] or 'none'}")


if __name__ == "__main__":
    main()
