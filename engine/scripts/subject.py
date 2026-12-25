#!/usr/bin/env python3
"""Subject settings: what differs between System Design, Artificial Intelligence and Coding notes.

One file per subject in engine/subjects/. A note chooses its subject with a header line in its
.note file, for example "SUBJECT: artificial-intelligence". Without it the subject is System Design.
Usage: python subject.py            list the subjects and their settings
"""
import json
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "subjects"
DEFAULT = "system-design"


def keys() -> list[str]:
    return sorted(p.stem for p in FOLDER.glob("*.json"))


def load(key: str | None = None) -> dict:
    key = (key or DEFAULT).strip().lower()
    if key not in keys():
        raise SystemExit(f"Unknown subject '{key}'. Choose one of: {', '.join(keys())}")
    return json.loads((FOLDER / f"{key}.json").read_text(encoding="utf-8"))


def heads(names: list[str], key: str | None = None) -> list[str]:
    """The note's step names with the subject's own wording."""
    place = load(key)["place"]
    return [n.replace("fits in system design", f"fits in {place}") for n in names]


if __name__ == "__main__":
    for k in keys():
        print(k, json.dumps(load(k), ensure_ascii=False))
