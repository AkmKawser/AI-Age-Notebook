"""Tests for search_sources.py. Run: python engine/scripts/test_search_sources.py"""
import tempfile
import unittest
from pathlib import Path

import search_sources as s


class Search(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = Path(temp.name)
        self.add("OS", "04_Memory/DMA.md", "## Slide 1 (0:00 – 0:10)\n![a][image-1]\nThe device copies data to memory without the CPU.\n")
        self.add("OS", "08_Sockets/Async.md", "## Slide 7 (1:00 – 1:10)\nA blocked read makes the thread wait.\n"
                                               "## Slide 8 (1:10 – 1:20)\nReads that block are the reason for epoll.\n")
        self.add("Net", "Intro.md", "## Slide 1 (0:00 – 0:05)\nRouters forward packets.\n")

    def add(self, course, name, text):
        path = self.cache / course / "text" / (name + ".txt")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_other_word_forms_are_found_and_placed(self):
        best = s.search(self.cache, "blocking reads")[0]
        self.assertEqual((best["course"], best["file"], best["where"]), ("OS", "08_Sockets/Async.md", "Slide 7 – Slide 8"))

    def test_a_question_can_be_asked_in_a_sentence(self):
        self.assertEqual(s.search(self.cache, "how does a device copy data to memory?")[0]["file"], "04_Memory/DMA.md")

    def test_one_course_can_be_chosen(self):
        self.assertEqual(s.search(self.cache, "packets", course="os"), [])
        self.assertEqual(s.search(self.cache, "packets", course="net")[0]["course"], "Net")

    def test_picture_marks_are_not_text(self):
        self.assertNotIn("image-1", s.search(self.cache, "device")[0]["text"])

    def test_long_text_is_cut_into_passages(self):
        self.add("OS", "Long.md", "".join(f"## Slide {i}\n" + "word " * 100 + "\n" for i in range(1, 7)))
        passages = [p for p in s.passages(self.cache) if p["file"] == "Long.md"]
        self.assertEqual([p["where"] for p in passages], ["Slide 1 – Slide 3", "Slide 4 – Slide 6"])

    def test_nothing_to_search_for(self):
        self.assertEqual(s.search(self.cache, "the of a?"), [])


if __name__ == "__main__":
    unittest.main()
