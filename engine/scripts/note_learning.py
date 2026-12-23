"""Rule 118: a note must teach everything on its learning list.

The list is written BEFORE the note, from a source outside the note, in
gdocs_notes/<series>/learning/<code>.must:

    FROM: the textbook chapter, standard or chart the list comes from
    MAIN: d3                       (diagram key of the main picture, drawn in step 4)
    Session layer/session | What does the Session layer do? | both
    Router | What does a router do? | explain

Each item is  name[/alias] | question for the reviewer | explain, picture or both.

Checks:
  explain  a paragraph in steps 1-19 that opens on the item (2+ sentences, 25+ words),
           or a table row headed by it. A mere mention in a list does not count.
  picture  the name is written inside the main picture (not in its description).
  review   a second AI that did not write the note answered every question from
           the note alone, and the note has not changed since.

The checker finds missing and thin items. It cannot tell whether an explanation
teaches well (the review does that) or whether the list itself is complete (the
user reads the list).

    python note_learning.py check NOTE.docx
    python note_learning.py packet NOTE.docx OUTDIR     what the reviewer is given
    python note_learning.py record NOTE.docx ANSWERS.json
"""
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

SERIES = Path(__file__).resolve().parent / "gdocs_notes"
MODES = {"explain", "picture", "both"}


def code_of(docx: Path) -> str:
    return Path(docx).stem.split()[0]


def find_root(docx: Path) -> Path:
    """The series folder that holds this note's learning list."""
    code = code_of(docx)
    for folder in sorted(p for p in SERIES.iterdir() if p.is_dir()):
        if (folder / "learning" / f"{code}.must").exists() or (folder / "notes" / f"{code}.note").exists():
            return folder
    return SERIES / "networking"


def read_list(path: Path) -> tuple[str, str, list[dict], list[str]]:
    source, main, items, errors = "", "", [], []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("FROM:"):
            source = line[5:].strip()
        elif line.startswith("MAIN:"):
            main = line[5:].strip()
        else:
            parts = [x.strip() for x in line.split("|")]
            if len(parts) != 3 or parts[2] not in MODES:
                errors.append(f"Rule 118: bad learning-list line: {line}")
                continue
            names = [n.strip() for n in parts[0].split("/") if n.strip()]
            items.append({"term": names[0], "names": names, "question": parts[1], "mode": parts[2]})
    if not source:
        errors.append("Rule 118: the learning list has no FROM: line (name the outside source)")
    if not items:
        errors.append("Rule 118: the learning list is empty")
    return source, main, items, errors


def blocks(docx: Path) -> list[tuple[int, str, object]]:
    """(step number, 'p' or 'row', text or cells) in document order."""
    doc = Document(str(docx))
    step, out = 0, []
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            p = Paragraph(child, doc._body)
            text = p.text.strip()
            if p.style.name == "Heading 2":
                number = re.match(r"(\d+)\.", text)
                step = int(number[1]) if number else step + 1
            elif text:
                out.append((step, "p", text))
        elif child.tag == qn("w:tbl"):
            for row in Table(child, doc._body).rows:
                out.append((step, "row", [c.text.strip() for c in row.cells]))
    return out


def has(text: str, names: list[str]) -> bool:
    return any(re.search(rf"(?<!\w){re.escape(n)}s?(?!\w)", text, re.I) for n in names)


def explained(item: dict, items: list[dict], content: list) -> bool:
    for step, kind, value in content:
        if not 1 <= step <= 19:  # quiz and reference steps teach nothing
            continue
        if kind == "row":
            if has(value[0], item["names"]) and len(" ".join(value[1:]).split()) >= 8:
                return True
            continue
        sentences = re.split(r"(?<=[.!?])\s+", value)
        others = sum(has(sentences[0], o["names"]) for o in items if o is not item)
        if (len(sentences) >= 2 and len(value.split()) >= 25
                and has(sentences[0], item["names"]) and others < 2):
            return True
    return False


def picture_text(source: str, key: str) -> tuple[str | None, int]:
    """Words drawn in diagram `key` of a .note source, and the step it is in."""
    step, lines = 0, source.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("## "):
            step = int(line[3:])
        elif re.match(rf"@\w+ {re.escape(key)} \|", line):
            data = []
            for item in lines[i + 1:]:
                if not item.startswith("  "):
                    break
                if not re.match(r"\s*(how|desc):", item):
                    data.append(item.strip())
            return "\n".join(data), step
    return None, 0


def note_hash(docx: Path, root: Path) -> str:
    """Changes whenever the words or the diagram sources change."""
    digest = hashlib.sha256(json.dumps(blocks(docx), ensure_ascii=False).encode())
    source = root / "notes" / f"{code_of(docx)}.note"
    if source.exists():
        digest.update(source.read_text(encoding="utf-8").encode())
    return digest.hexdigest()


def problems(docx: Path, root: Path | None = None) -> list[str]:
    docx = Path(docx)
    root = root or find_root(docx)
    code = code_of(docx)
    path = root / "learning" / f"{code}.must"
    if not path.exists():
        return [f"Rule 118: note {code} has no learning list ({path.parent.name}/{path.name})"]
    _, main, items, errors = read_list(path)
    content = blocks(docx)
    for item in items:
        if item["mode"] in ("explain", "both") and not explained(item, items, content):
            errors.append(f"Rule 118: '{item['term']}' is not explained (only named, or absent)")

    drawn = [i for i in items if i["mode"] in ("picture", "both")]
    if drawn:
        source = root / "notes" / f"{code}.note"
        words, step = picture_text(source.read_text(encoding="utf-8"), main) if source.exists() and main else (None, 0)
        if words is None:
            errors.append(f"Rule 118: main picture '{main}' not found in a .note source for {code}")
        else:
            if step != 4:
                errors.append(f"Rule 118: main picture '{main}' is in step {step}, it belongs in step 4")
            # a box labelled "Network" shows the network layer
            missing = [i["term"] for i in drawn
                       if not has(words, [re.sub(r" layer$", "", n, flags=re.I) for n in i["names"]])]
            if missing:
                errors.append(f"Rule 118: main picture '{main}' lacks: {', '.join(missing)}")

    review = root / "learning" / f"{code}.review.json"
    if not review.exists():
        errors.append("Rule 118: no beginner review yet (see 'packet' and 'record')")
        return errors
    result = json.loads(review.read_text(encoding="utf-8"))
    if result.get("note") != note_hash(docx, root):
        errors.append("Rule 118: the note changed since the beginner review; review it again")
        return errors
    passed = {a["term"] for a in result["answers"] if a.get("ok") is True}
    failed = [i["term"] for i in items if i["term"] not in passed]
    if failed:
        errors.append(f"Rule 118: the reviewer could not answer from the note: {', '.join(failed)}")
    return errors


def packet(docx: Path, out: Path, root: Path | None = None) -> Path:
    """Write the note text, its pictures and the questions for the reviewer."""
    docx = Path(docx)
    root = root or find_root(docx)
    _, _, items, _ = read_list(root / "learning" / f"{code_of(docx)}.must")
    out.mkdir(parents=True, exist_ok=True)
    doc = Document(str(docx))
    lines, pictures = [], 0
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            for blip in child.iter(qn("a:blip")):
                pictures += 1
                (out / f"picture_{pictures:02d}.png").write_bytes(doc.part.related_parts[blip.get(qn("r:embed"))].blob)
                lines.append(f"[picture_{pictures:02d}.png]")
            text = Paragraph(child, doc._body).text.strip()
            if text:
                lines.append(text)
        elif child.tag == qn("w:tbl"):
            lines += [" | ".join(c.text for c in r.cells) for r in Table(child, doc._body).rows]
    (out / "note.txt").write_text("\n".join(lines), encoding="utf-8")
    questions = "\n".join(f"- [{i['term']}] {i['question']}" for i in items)
    (out / "REVIEW.md").write_text(f"""You are a beginner who knows only what note.txt and its pictures say.
You did not write this note. Read note.txt, and open every picture it names.
Answer each question using ONLY the note, never your own knowledge.
"ok" is true only when the note alone lets a beginner answer correctly and in their own words.
Naming a thing is not explaining it. If the note says something wrong, "ok" is false.

{questions}

Write JSON to answers.json in this folder:
{{"reviewer": "<who you are>", "answers": [{{"term": "<text in the brackets>", "ok": true, "answer": "<your answer, or what is missing>"}}]}}
""", encoding="utf-8")
    return out


def record(docx: Path, answers: Path, root: Path | None = None) -> Path:
    docx = Path(docx)
    root = root or find_root(docx)
    data = json.loads(Path(answers).read_text(encoding="utf-8"))
    if not data.get("reviewer") or not isinstance(data.get("answers"), list):
        raise ValueError("answers need a 'reviewer' and an 'answers' list")
    path = root / "learning" / f"{code_of(docx)}.review.json"
    path.write_text(json.dumps({"note": note_hash(docx, root), "date": date.today().isoformat(),
                                "reviewer": data["reviewer"], "answers": data["answers"]},
                               indent=1, ensure_ascii=False), encoding="utf-8")
    return path


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    command, docx, *rest = sys.argv[1:]
    if command == "packet":
        print(packet(Path(docx), Path(rest[0])))
    elif command == "record":
        print(record(Path(docx), Path(rest[0])))
    elif command == "check":
        errors = problems(Path(docx))
        print("\n".join(errors) or "LEARNING CHECK PASS")
        return 1 if errors else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
