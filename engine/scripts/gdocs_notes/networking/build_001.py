"""Builds note 0.0.1 and runs the rules gate. Usage: python build_001.py <outdir>"""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import full_lib  # noqa: E402
import note_0_0_1  # noqa: E402
import watch_rules_gate as gate  # noqa: E402

path = full_lib.build(note_0_0_1, Path(sys.argv[1]) / "0.0.1")
if gate.run_check(path, "concept") == 0:
    print(f"UPLOAD sha256:{gate.file_hash(path)}:{path.as_posix()}")
