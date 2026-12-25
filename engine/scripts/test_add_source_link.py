"""Tests for add_source_link.py. Run: python engine/scripts/test_add_source_link.py"""
import tempfile
import unittest
from pathlib import Path

from docx import Document

import add_source_link as s

COURSE = "https://www.udemy.com/course/fundamentals-of-operating-systems/"
FOLDER = r'C:\Drive\My Drive\Courses\Operating System\Fundamentals of Operating Systems'
ROW = ["Operating System", "Fundamentals of Operating Systems", COURSE,
       "My Drive/Courses/Operating System/Fundamentals of Operating Systems"]


def fake_doc(rows):
    """A Docs API document with one Source Links tab; indexes follow the API's layout."""
    index, table_rows = 15, []
    index += 1
    for row in rows:
        index += 1
        cells = []
        for text in row:
            index += 1
            end = index + len(text) + 1
            cells.append({"content": [{"startIndex": index, "endIndex": end, "paragraph": {
                "elements": [{"textRun": {"content": text + "\n"}}]}}]})
            index = end
        table_rows.append({"tableCells": cells})
    table = {"startIndex": 15, "table": {"tableRows": table_rows}}
    tab = {"tabProperties": {"tabId": "t.x", "title": "Source Links"},
           "documentTab": {"body": {"content": [table]}}}
    other = {"tabProperties": {"tabId": "t.0", "title": "Outline"},
             "documentTab": {"body": {"content": []}}}
    return {"revisionId": "r1", "tabs": [other, tab]}


class Inputs(unittest.TestCase):
    def test_tracking_parts_are_removed_from_the_address(self):
        self.assertEqual(s.clean_url(" " + COURSE + "?couponCode=ABC#x "), COURSE)
        self.assertEqual(s.clean_url(COURSE + "?srsltid=AY6E-7"), COURSE)

    def test_text_that_is_not_a_web_address_is_refused(self):
        with self.assertRaises(ValueError):
            s.clean_url("fundamentals")

    def test_drive_and_docs_share_links_are_refused_as_an_address(self):
        for link in ("https://drive.google.com/drive/folders/abc", "https://docs.google.com/document/d/abc"):
            with self.assertRaises(ValueError):
                s.clean_url(link)

    def test_a_book_may_have_no_address(self):
        self.assertEqual(s.clean_url("  "), "")

    def test_parts_that_name_the_page_are_kept(self):
        self.assertEqual(s.clean_url("https://www.youtube.com/watch?v=abc&utm_source=x"),
                         "https://www.youtube.com/watch?v=abc")

    def test_course_name_comes_from_the_address(self):
        self.assertEqual(s.name_from_url(COURSE), "Fundamentals of Operating Systems")

    def test_folder_path_is_cut_at_my_drive(self):
        self.assertEqual(s.drive_location('@"' + FOLDER + '\\"'), ROW[3])

    def test_share_link_is_refused_as_a_location(self):
        with self.assertRaises(ValueError):
            s.drive_location("https://drive.google.com/drive/folders/abc")

    def test_folder_outside_my_drive_is_refused(self):
        with self.assertRaises(ValueError):
            s.drive_location(r"C:\Users\me\Downloads\course")

    def test_category_is_the_parent_folder(self):
        self.assertEqual(s.category_from(ROW[3]), "Operating System")


class CloudTable(unittest.TestCase):
    def test_finds_the_table_on_its_own_tab(self):
        tab_id, table = s.find_table(fake_doc([s.HEADER]))
        self.assertEqual((tab_id, table["startIndex"]), ("t.x", 15))

    def test_wrong_columns_stop_the_script(self):
        with self.assertRaises(RuntimeError):
            s.find_table(fake_doc([["A", "B"]]))

    def test_known_row_is_found_by_address_or_folder(self):
        _, table = s.find_table(fake_doc([s.HEADER, ROW]))
        rows = s.table_texts(table)
        self.assertTrue(s.has_row(rows, ["x", "y", COURSE.rstrip("/"), "My Drive/Other"]))
        self.assertTrue(s.has_row(rows, ["x", "y", "", ROW[3]]))
        self.assertFalse(s.has_row(rows, ["x", "y", "", "My Drive/Other"]))

    def test_new_row_is_needed_only_when_the_last_row_is_filled(self):
        _, filled = s.find_table(fake_doc([s.HEADER, ROW]))
        _, empty = s.find_table(fake_doc([s.HEADER, ["", "", "", ""]]))
        self.assertIsNotNone(s.add_row_request("t.x", filled))
        self.assertIsNone(s.add_row_request("t.x", empty))

    def test_cells_are_written_from_last_to_first(self):
        _, table = s.find_table(fake_doc([s.HEADER, ["", "", "", ""]]))
        requests = s.fill_row_requests("t.x", table, ROW)
        inserts = [r["insertText"] for r in requests if "insertText" in r]
        self.assertEqual([i["text"] for i in inserts], ROW[::-1])
        places = [i["location"]["index"] for i in inserts]
        self.assertEqual(places, sorted(places, reverse=True))
        links = [r["updateTextStyle"] for r in requests
                 if "link" in r.get("updateTextStyle", {}).get("textStyle", {})]
        self.assertEqual(links[0]["textStyle"]["link"]["url"], COURSE)


class LocalCopy(unittest.TestCase):
    def test_row_is_added_once(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "index.docx"
            document = Document()
            table = document.add_table(rows=1, cols=4)
            for cell, text in zip(table.rows[0].cells, s.HEADER):
                cell.text = text
            document.save(path)
            self.assertTrue(s.add_local_row(path, ROW))
            self.assertFalse(s.add_local_row(path, ROW))
            rows = [[c.text for c in r.cells] for r in Document(path).tables[0].rows]
            self.assertEqual(rows, [s.HEADER, ROW])


if __name__ == "__main__":
    unittest.main()
