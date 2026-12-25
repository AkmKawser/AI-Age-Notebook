"""Tests for extract_source_text.py. Run: python engine/scripts/test_extract_source_text.py"""
import base64
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import extract_source_text as s

PICTURE = base64.b64encode(b"picture bytes " * 40).decode()


def quiet(function, *args):
    with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding="utf-8")):
        return function(*args)


class Copy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder, self.cache = Path(temp.name) / "course", Path(temp.name) / "cache"
        (self.folder / "01_Intro").mkdir(parents=True)
        self.lecture = self.folder / "01_Intro" / "01_DMA.md"
        self.lecture.write_text(f"# DMA\nThe TLB is small.\n![a](data:image/png;base64,{PICTURE})\n", encoding="utf-8")
        (self.folder / "Course_Full.md").write_text("repeats everything", encoding="utf-8")
        quiet(s.extract, self.folder, self.cache)

    def test_copy_keeps_the_words_and_drops_the_pictures(self):
        text = (self.cache / "text/01_Intro/01_DMA.md.txt").read_text(encoding="utf-8")
        self.assertIn("The TLB is small.", text)
        self.assertNotIn(PICTURE, text)

    def test_the_full_file_is_left_out(self):
        self.assertFalse((self.cache / "text/Course_Full.md.txt").exists())

    def test_the_outline_lists_headings(self):
        self.assertIn("    - DMA", (self.cache / "outline.md").read_text(encoding="utf-8"))

    def test_search_works_without_the_originals(self):
        self.lecture.unlink()
        self.assertEqual(s.search(self.cache, ["tlb", "fork"]), {"tlb": [("01_Intro/01_DMA.md", 1)], "fork": []})

    def test_pictures_are_saved_on_request(self):
        self.assertEqual(quiet(s.pictures, self.folder, self.cache, "dma"), 1)
        self.assertEqual((self.cache / "pictures/01_DMA/001.png").read_bytes(), b"picture bytes " * 40)

    def test_a_single_file_gets_its_own_copy(self):
        cache = self.cache.parent / "sources"
        with mock.patch.object(s, "CACHE", cache), mock.patch("sys.argv", ["x", str(self.lecture)]):
            quiet(s.main)
        copies = [p.relative_to(cache).as_posix() for p in cache.rglob("*.txt")]
        self.assertEqual(copies, ["01_DMA/text/01_DMA.md.txt"])

    def test_a_file_type_that_cannot_be_read_is_refused(self):
        audio = self.folder / "talk.mp3"
        audio.write_bytes(b"sound")
        with mock.patch("sys.argv", ["x", str(audio)]), self.assertRaisesRegex(SystemExit, "Cannot read"):
            quiet(s.main)


if __name__ == "__main__":
    unittest.main()
