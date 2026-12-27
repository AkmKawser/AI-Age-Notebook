"""Builds the Database series notes (.note files here) into .docx and runs the rules gate.

Usage: python build.py <outdir> [name.note]"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "networking"))
sys.path.insert(0, str(HERE.parents[1]))
import note_0_0_1  # noqa: E402,F401  (must load before note_md)
import note_md  # noqa: E402

sys.argv = [sys.argv[0], sys.argv[1], str(HERE / "notes" / (sys.argv[2] if len(sys.argv) > 2 else "0.13.note"))]
note_md.main()
