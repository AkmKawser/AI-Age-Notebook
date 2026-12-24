"""Tests for note_learning.py. Usage: python -X utf8 test_note_learning.py"""
import json
import sys
import tempfile
from pathlib import Path

from docx import Document

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_learning as L

LONG = ("The session layer keeps a conversation between two programs open and in order. "
        "It decides who speaks next, and where to restart after the line drops during a long transfer.")
LIST = "FROM: a textbook chapter\nMAIN: d1\nPARTS: none\nSession layer/session | What does it do? | both\n"
SOURCE = "## 4\n@layers d1 | Seven layers\n  Layer 5: Session\n  how: x\n  desc: y\n"


def docx(path, paragraphs, rows=(), heading="4. The concept in detail"):
    d = Document()
    d.add_heading(heading, 2)
    for p in paragraphs:
        d.add_paragraph(p)
    if rows:
        t = d.add_table(rows=0, cols=len(rows[0]))
        for row in rows:
            for cell, text in zip(t.add_row().cells, row):
                cell.text = text
    d.save(path)
    return path


def setup(paragraphs, must=LIST, source=SOURCE, review=True, **kw):
    root = Path(tempfile.mkdtemp())
    (root / "learning").mkdir()
    (root / "notes").mkdir()
    if must:
        (root / "learning" / "9.9.must").write_text(must, encoding="utf-8")
    (root / "notes" / "9.9.note").write_text(source, encoding="utf-8")
    f = docx(root / "9.9 Test.docx", paragraphs, **kw)
    if review and must:
        answers = root / "answers.json"
        answers.write_text(json.dumps({"reviewer": "second AI", "answers": [
            {"term": "Session layer", "ok": True, "answer": "keeps it open"}]}), encoding="utf-8")
        L.record(f, answers, root)
    return f, root


def run(*a, **kw):
    return L.problems(*setup(*a, **kw))


assert run([LONG]) == [], run([LONG])
assert run([], rows=[("Session layer", "Opens, keeps and closes a conversation between two programs")]) == []

p = run([LONG], must=None)
assert len(p) == 1 and "no learning list" in p[0], p
p = run([LONG], must="MAIN: d1\nPARTS: none\nSession layer/session | q | both\n")
assert any("FROM" in x for x in p), p

# only named inside a list of layers: not an explanation
named = "The model has seven layers. It splits the top into application, presentation and session layer."
p = run([named])
assert len(p) == 1 and "not explained" in p[0], p
# explained only in the quiz section does not count
p = run([LONG], heading="21. Check yourself")
assert any("not explained" in x for x in p), p

assert run([LONG], source=SOURCE) == []  # box "Session" counts for "Session layer"
p = run([LONG], source=SOURCE.replace("Session", "Application side"))
assert len(p) == 1 and "main picture" in p[0], p
# a word in the description is not in the picture
p = run([LONG], source=SOURCE.replace("Session", "Top").replace("desc: y", "desc: the session layer"))
assert any("main picture" in x for x in p), p
p = run([LONG], must=LIST.replace("MAIN: d1", "MAIN: d9"))
assert any("d9" in x for x in p), p

p = run([LONG], review=False)
assert len(p) == 1 and "review" in p[0], p
# the review expires when the note changes
f, root = setup([LONG])
docx(f, [LONG, "A new paragraph was added later."])
p = L.problems(f, root)
assert len(p) == 1 and "changed since" in p[0], p
# a failed answer blocks
f, root = setup([LONG])
bad = root / "answers.json"
bad.write_text(json.dumps({"reviewer": "second AI", "answers": [
    {"term": "Session layer", "ok": False, "answer": "cannot tell from the note"}]}), encoding="utf-8")
L.record(f, bad, root)
p = L.problems(f, root)
assert len(p) == 1 and "reviewer could not" in p[0], p

# Rule 120: the list must say what the parts are, and each part needs its own section
p = run([LONG], must=LIST.replace("PARTS: none\n", ""))
assert len(p) == 1 and "no PARTS: line" in p[0], p
PART_LIST = LIST.replace("PARTS: none", "PARTS: Session\nEACH: Its job\nPICTURES: 1")
p = run([LONG], must=PART_LIST)
assert len(p) == 1 and "no Heading 3 section" in p[0], p
d = Document()
d.add_heading("7. The parts", 2)
d.add_heading("Session layer (5)", 3)
d.add_paragraph(LONG)
d.save(f := root.parent / "9.9 Parts.docx")
must = root / "learning" / "9.9.must"
must.write_text(PART_LIST, encoding="utf-8")
p = " ".join(L.part_errors(f, must))
assert "lacks: Its job" in p and "needs 1" in p and "needs 150" in p, p
assert "Rule 122" in p, p
d.add_paragraph("No real-world object: a session is only software.")
d.save(f)
assert "Rule 122" not in " ".join(L.part_errors(f, must))

# Rule 121: a course list needs a checklist; every source file and point must be there
course = LIST.replace("a textbook chapter", "a Udemy course")
p = run([LONG], must=course)
assert any("no checklist" in x for x in p), p
source = Path(tempfile.mkdtemp())
(source / "one.md").write_text("a", encoding="utf-8")
(source / "two.md").write_text("b", encoding="utf-8")
L.SOURCES = source / "sources.json"
L.SOURCES.write_text(json.dumps({"demo": str(source)}), encoding="utf-8")
f, root = setup([LONG], must=course, review=False)
(root / "learning" / "9.9.cover").write_text(
    "FOLDER: demo\nFILE: one.md\nrestart after a drop | restart ; drop/dropped | text\n"
    "a walkie-talkie | walkie-talkie | text\n", encoding="utf-8")
p = L.cover_errors(f, root, "a Udemy course")
assert len(p) == 2 and "two.md" in p[0] and "walkie-talkie" in p[1], p
assert [q["term"] for q in L.questions_of(root / "learning" / "9.9.must")] == ["Session layer", "S1", "S2"]

# Rule 121: a note may rest on two source folders; each is checked on its own
other = Path(tempfile.mkdtemp())
(other / "three.md").write_text("c", encoding="utf-8")
(other / "four.md").write_text("d", encoding="utf-8")
L.SOURCES.write_text(json.dumps({"demo": str(source), "more": str(other)}), encoding="utf-8")
(root / "learning" / "9.9.cover").write_text(
    "FOLDER: demo\nFILE: one.md\nrestart after a drop | restart ; drop/dropped | text\n"
    "FOLDER: more\nFILE: three.md\n", encoding="utf-8")
p = L.cover_errors(f, root, "a Udemy course")
assert len(p) == 2 and "two.md" in p[0] and "four.md" in p[1], p

print("ALL TESTS PASS")
