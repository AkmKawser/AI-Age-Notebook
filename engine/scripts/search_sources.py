"""Find the passages of your courses and books that best answer a question.

    python search_sources.py "how does the kernel accept a connection"
    python search_sources.py "page fault" --course "operating" -n 8

It searches the text copies that extract_source_text.py keeps. Each text is cut into passages,
ranked by keyword relevance (BM25, SQLite FTS5), and the best ones are printed with their place.
Word forms match ("blocking" finds "blocked"); a different word for the same idea does not,
so ask again in other words if the answer is missing. Nothing is sent anywhere.
"""
import argparse
import re
import sqlite3
import sys
from pathlib import Path

from extract_source_text import CACHE

PASSAGE_WORDS = 250
PLACE = re.compile(r"^## +((?:Slide|Page) \d+)")
NOISE = re.compile(r"!\[[^\]]*\](\[[^\]]*\]|\([^)]*\))|^\[image-\d+\]:.*|_Nothing was said here\._|^Course: .*")
STOPWORDS = set("a an and are as at be by can do does for from how i in into is it its of on or that the "
                "this to was what when where which who why will with you your".split())


def passages(cache: Path, course: str = ""):
    """Yield every passage of every text copy, with the slide or page it starts and ends at."""
    for path in sorted(cache.glob("*/text/**/*.txt")):
        name = path.relative_to(cache).parts[0]
        if course.lower() not in name.lower():
            continue
        file = path.relative_to(cache / name / "text").as_posix()[:-4]
        words, places, place = [], [], ""

        def cut():
            where = " – ".join(dict.fromkeys(p for p in (places[:1] + places[-1:]) if p))
            return {"course": name, "file": file, "where": where, "text": " ".join(words)}

        for line in path.read_text(encoding="utf-8").splitlines():
            found = PLACE.match(line)
            if found:
                if len(words) >= PASSAGE_WORDS:
                    yield cut()
                    words, places = [], []
                place = found.group(1)
                continue
            new = NOISE.sub("", line).split()
            if not new:
                continue
            words += new
            places.append(place)
            if len(words) >= 2 * PASSAGE_WORDS:  # text without slide or page marks
                yield cut()
                words, places = [], []
        if words:
            yield cut()


def search(cache: Path, question: str, course: str = "", count: int = 5) -> list[dict]:
    terms = [t for t in re.findall(r"\w+", question.lower()) if t not in STOPWORDS]
    if not terms:
        return []
    database = sqlite3.connect(":memory:")
    database.execute("create virtual table p using fts5(course unindexed, file, place unindexed, body, "
                     "tokenize='porter unicode61')")
    database.executemany("insert into p values (?, ?, ?, ?)",
                         ((p["course"], p["file"], p["where"], p["text"]) for p in passages(cache, course)))
    rows = database.execute("select course, file, place, body from p where p match ? "
                            "order by bm25(p, 0, 3, 0, 1) limit ?",
                            (" OR ".join(f'"{t}"' for t in terms), count))
    return [dict(zip(("course", "file", "where", "text"), row)) for row in rows]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Search the text copies of courses and books.")
    parser.add_argument("question")
    parser.add_argument("--course", default="", help="part of a course or book name")
    parser.add_argument("-n", type=int, default=5, help="how many passages")
    args = parser.parse_args()
    if not CACHE.is_dir():
        raise SystemExit("No text copies yet. Run extract_source_text.py on a course folder first.")
    hits = search(CACHE, args.question, args.course, args.n)
    for number, hit in enumerate(hits, 1):
        print(f"\n[{number}] {hit['course']} | {hit['file']} | {hit['where']}\n{hit['text']}")
    if not hits:
        print("Nothing found. Try other words.")


if __name__ == "__main__":
    main()
