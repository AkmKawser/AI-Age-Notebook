"""Builds the Data series notes (.note files here) into .docx and runs the rules gate."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "networking")); sys.path.insert(0, str(HERE.parents[1]))
import note_0_0_1  # noqa: E402,F401  (must load before note_md)
import note_md  # noqa: E402

sys.argv = [sys.argv[0], sys.argv[1], str(HERE / "notes" / "0.3.note")]
note_md.main()
