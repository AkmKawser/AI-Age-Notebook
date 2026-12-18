#!/usr/bin/env python3
"""
engine/scripts/suggest_commit_msg.py
Outputs a clean, feature-focused commit message describing WHAT features or
improvements were added/updated (ignoring chat/ and avoiding raw filename lists).
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def run_git(args: list[str]) -> str:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout


def get_project_changes() -> list[tuple[str, str]]:
    out = run_git(["status", "--porcelain"])
    items = []
    for line in out.splitlines():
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


def extract_new_py_feature(path: str) -> str:
    full = ROOT / path
    if not full.is_file():
        return ""
    lines = full.read_text(encoding="utf-8", errors="ignore").splitlines()[:15]
    # Look for a clean sentence inside the module docstring
    in_doc = False
    doc_lines = []
    for ln in lines:
        s = ln.strip()
        if s.startswith('"""') or s.startswith("'''"):
            if in_doc:
                break
            in_doc = True
            rest = s[3:].strip()
            if rest and not rest.startswith("engine/"):
                doc_lines.append(rest)
            continue
        if in_doc:
            if s.endswith('"""') or s.endswith("'''"):
                rest = s[:-3].strip()
                if rest:
                    doc_lines.append(rest)
                break
            if s and not s.startswith("engine/"):
                doc_lines.append(s)
    if doc_lines:
        # Use the first docstring line only: joined lines were cut mid-sentence before.
        feat = re.sub(r"\s+", " ", doc_lines[0]).rstrip(".")
        if len(feat) > 90:
            feat = feat[:90].rsplit(" ", 1)[0]
        if feat.count("(") > feat.count(")"):  # do not leave an open bracket
            feat = feat.rsplit("(", 1)[0].rstrip(" ,;:-")
        return feat
    return ""


def extract_diff_features(path: str) -> list[str]:
    diff_txt = ""
    try:
        diff_txt = run_git(["diff", "--", path]) or run_git(["diff", "--cached", "--", path])
    except subprocess.CalledProcessError:
        return []
    feats = []
    for ln in diff_txt.splitlines():
        if not ln.startswith("+") or ln.startswith("+++"):
            continue
        # Capture newly added Markdown headings or descriptive comments
        m_h = re.match(r"^\+\s*#{2,4}\s+(?:[\d.]+\s+)?(.+)", ln)
        if m_h:
            h = re.sub(r"\(`[^`]+`\)", "", m_h.group(1)).strip()
            if h and h not in feats:
                feats.append(h[:70])
        if len(feats) >= 2:
            break
    return feats


def build_feature_commit(items: list[tuple[str, str]]) -> str:
    if not items:
        return "NO_PROJECT_CHANGES"

    features = []
    for code, path in items:
        norm = path.replace("\\", "/")
        if code == "??" and norm.endswith(".py"):
            feat = extract_new_py_feature(path)
            if feat:
                features.append(feat[0].upper() + feat[1:])
        elif norm.lower() == "readme.md":
            hs = extract_diff_features(path)
            if hs:
                features.append(f"Document {hs[0]} in README")
            else:
                features.append("Update project architecture documentation in README")
        elif norm.endswith(".py"):
            # Map known engine enhancements by diff content
            diff_txt = ""
            try:
                diff_txt = run_git(["diff", "--", path]) or run_git(["diff", "--cached", "--", path])
            except subprocess.CalledProcessError:
                pass
            if "gdocs_manifest" in diff_txt:
                features.append("Integrate manifest auto-refresh and smart caching into Google Docs engine")
            elif "audit_after_edit" in diff_txt or "clear_navy_bleed" in diff_txt:
                features.append("Enhance automated Google Docs universal audit checks")
            elif "route_books" in norm or "watch_books_inbox" in norm:
                features.append("Support 3-channel Ingestion routing and auto-HITL detection")
            else:
                hs = extract_diff_features(path)
                if hs:
                    features.append(hs[0])
        elif norm.startswith("Ingestion/"):
            features.append("Set up 3-channel Ingestion inbox folders")
        elif norm.startswith("Archived/"):
            features.append("Archive legacy Markdown outputs into Archived")
        elif norm.lower().endswith(".docx"):
            features.append("Update local clickable Google Docs URL index")

    # Deduplicate preserving order
    seen = set()
    uniq = []
    for f in features:
        if f.lower() not in seen:
            seen.add(f.lower())
            uniq.append(f)

    if not uniq:
        return "Update project engine and documentation"
    if len(uniq) == 1:
        return uniq[0]
    if len(uniq) == 2:
        return f"{uniq[0]}; {uniq[1]}"
    return f"{uniq[0]} — {', '.join(uniq[1:3])}"


def main():
    ap = argparse.ArgumentParser(description="Suggest a feature-focused commit message for engine/project changes")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    items = get_project_changes()
    msg = build_feature_commit(items)
    if args.json:
        print(json.dumps({"has_changes": msg != "NO_PROJECT_CHANGES", "message": msg}, indent=2))
    else:
        print(msg)


if __name__ == "__main__":
    main()
