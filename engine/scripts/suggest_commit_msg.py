#!/usr/bin/env python3
"""
engine/scripts/suggest_commit_msg.py
Outputs a single clean, natural commit message for engine/project changes ONLY
(ignoring chat/). No robotic file lists or diff stats.
"""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def get_project_changes() -> list[tuple[str, str]]:
    res = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    items = []
    for line in res.stdout.splitlines():
        if not line.strip():
            continue
        code = line[:2].strip()
        path = line[3:].strip().strip('"\'')
        if " -> " in path:
            path = path.split(" -> ")[1].strip().strip('"\'')
        if path.replace("\\", "/").startswith("chat/"):
            continue
        items.append((code, path))
    return items


def build_commit_text(items: list[tuple[str, str]]) -> str:
    if not items:
        return "NO_PROJECT_CHANGES"

    phrases = []
    added_py = [Path(p).stem for c, p in items if c == "??" and p.endswith(".py")]
    mod_py = [Path(p).stem for c, p in items if c != "??" and p.endswith(".py")]
    has_readme = any(p.lower() == "readme.md" for _, p in items)
    has_ing = any(p.replace("\\", "/").startswith("Ingestion/") for _, p in items)
    has_misc = any(p.replace("\\", "/").startswith("Miscellaneous/") for _, p in items)
    has_docx = any(p.lower().endswith(".docx") for _, p in items)
    has_topics = any(p.replace("\\", "/").startswith("topics/") for _, p in items)

    if added_py:
        names = ", ".join(added_py[:3])
        phrases.append(f"Add {names}")
    if mod_py:
        names = ", ".join(mod_py[:3])
        phrases.append(f"Update {names}")
    if has_ing:
        phrases.append("organize Ingestion folders")
    if has_topics:
        phrases.append("update topic ingestion assets")
    if has_docx:
        phrases.append("refresh System_Design_Index.docx")
    if has_misc:
        phrases.append("archive legacy notes in Miscellaneous")
    if has_readme:
        phrases.append("update README")

    if not phrases:
        return f"Update {len(items)} project file(s)"
    if len(phrases) == 1:
        return phrases[0]
    if len(phrases) == 2:
        return f"{phrases[0]} and {phrases[1]}"
    return f"{', '.join(phrases[:-1])}, and {phrases[-1]}"


def main():
    ap = argparse.ArgumentParser(description="Output a single clean commit message for engine/project changes")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    items = get_project_changes()
    msg = build_commit_text(items)
    if args.json:
        print(json.dumps({"has_changes": msg != "NO_PROJECT_CHANGES", "message": msg}, indent=2))
    else:
        print(msg)


if __name__ == "__main__":
    main()
