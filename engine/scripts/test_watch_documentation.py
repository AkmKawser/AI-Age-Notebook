"""Test of watch_documentation.py: file descriptions and the Drive listing."""
import json
import tempfile
from pathlib import Path

import watch_documentation as w

rules = json.loads(w.RULES.read_text(encoding="utf-8"))
assert w.describe("engine/scripts/watch_documentation.py", rules)[0].startswith("Keeps the file documentation")
assert "(from its name" in w.describe("engine/scripts/gdocs_notes/apply_2_1_pass2.py", rules)[0]
assert "@" not in w.cell("by someone@example.com")

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "The Notebook"
    case = root / "Case Study 9 - Chat"
    case.mkdir(parents=True)
    (case / "Case Study 9 - Chat.gdoc").write_text("{}", encoding="utf-8")
    w.drive_root = lambda: root
    page = w.drive_page()
assert w.LIVE in page and "The Notebook/Case Study 9 - Chat/" in page and "Case study note: Chat" in page
print("ok")
