"""Tests for watch_architecture.py. Run: python engine/scripts/test_watch_architecture.py"""
import csv
import tempfile
import unittest
from pathlib import Path

import watch_architecture as w


class NewScripts(unittest.TestCase):
    def test_a_new_script_is_listed_and_counted_once(self):
        with tempfile.TemporaryDirectory() as temp:
            w.REPO = Path(temp)
            w.SCRIPTS, w.CATALOG, w.CATALOG_PAGE = w.REPO / "scripts", w.REPO / "c.csv", w.REPO / "c.md"
            w.SCRIPTS.mkdir()
            (w.SCRIPTS / "check_links.py").write_text('"""Checks the links."""\n', encoding="utf-8")
            w.CATALOG.write_text("path,category,role,hard-coded,lines,purpose\n", encoding="utf-8")
            w.CATALOG_PAGE.write_text("| Checking | 0 | 0 | 0 |\n| **Total** | **0** | **0** | **0** |\n", encoding="utf-8")
            self.assertEqual(w.list_new(min_age=0), ["scripts/check_links.py"])
            self.assertEqual(w.list_new(min_age=0), [])
            row = next(csv.DictReader(w.CATALOG.open(encoding="utf-8")))
            self.assertEqual((row["category"], row["purpose"]), ("Checking", "Checks the links."))
            self.assertIn("| Checking | 1 | 0 | 0 |", w.CATALOG_PAGE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
