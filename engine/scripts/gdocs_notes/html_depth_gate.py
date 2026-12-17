"""Automated Rule 68 & Rule 70 Depth Gate for 22-Step HTML Notes.

Blocks (exit code 1) any generated HTML study note before browser upload if any
section fails Rule 68 long-form depth, Rule 48 spelling, or Rule 7 citation checks.

Usage:
    python engine/scripts/gdocs_notes/html_depth_gate.py <path_to_note.html>
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

NARRATIVE_STEPS = {1, 2, 3, 8, 11, 12, 14, 15}
SUPPORTING_STEPS = {4, 5, 6, 7, 9, 10, 13, 16, 17, 18, 19, 20, 21}


def _strip_tags(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw)
    return html.unescape(re.sub(r"\s+", " ", txt)).strip()


def check_outline_html(path: Path) -> bool:
    """Validate parent topic outline HTML against Rules 56, 69, 71, 83, and HTML hygiene."""
    src = path.read_text(encoding="utf-8")
    failures = []
    prose_no_code = re.sub(
        r'<style.*?</style>|<div class="code-box">.*?</div>|<code>.*?</code>',
        " ",
        src,
        flags=re.DOTALL | re.I,
    )
    prose_text = _strip_tags(prose_no_code)
    if "`" in prose_text:
        failures.append("HTML Hygiene: Raw Markdown backtick (`) found in prose")
    if "**" in prose_text:
        failures.append("HTML Hygiene: Raw Markdown bold (**) found in prose")
    if "Pillar Overview" not in prose_text:
        failures.append("Rule 69: Missing 'Pillar Overview' section above Catalog")
    if "How the topics relate" not in prose_text:
        failures.append("Rule 71: Missing 'How the topics relate' Relationship Map section")
    if "Why they are related:" not in prose_text or "How they connect:" not in prose_text:
        failures.append("Rule 71: Missing 'Why they are related:' or 'How they connect:' explanation")
    if "[[IMG_" not in src:
        failures.append("Rule 71: Missing [[IMG_0N: ...]] Relationship Map placeholder")
    if "<table" in src.lower():
        if "vertical-align: middle" not in src or "648pt" not in src:
            failures.append("Rule 56 / 86: Outline table must use 648pt width and vertical-align: middle")
    if "font-size: 11pt" not in src:
        failures.append("Rule 87: Outline body/paragraphs must use `font-size: 11pt`")
    if re.search(r"\([^()]{4,}\)", prose_text) and 'class="brk"' not in src:
        failures.append('Rule 83: Missing blue <span class="brk">(...)</span> styling')

    if failures:
        print(f"OUTLINE GATE BLOCKED ({path.name}):")
        for f in failures:
            print(f"  - {f}")
        return False
    print(f"OUTLINE GATE PASSED: {path.name} satisfies Rules 56, 69, 71, 83, and HTML hygiene.")
    return True


def check_html_note(path: Path) -> bool:
    src = path.read_text(encoding="utf-8")
    parts = re.split(r"(<h2>.*?</h2>)", src, flags=re.DOTALL | re.IGNORECASE)
    if len(parts) < 3:
        print(f"FAIL: No <h2> sections found in {path}")
        return False

    sections = []
    for i in range(1, len(parts), 2):
        title = _strip_tags(parts[i])
        body = parts[i + 1] if i + 1 < len(parts) else ""
        sections.append((title, body))

    failures = []
    cites_body, cites_refs = set(), set()

    # Rule 48 / Raw Markdown leak check in HTML prose (outside code boxes & <style>)
    prose_no_code = re.sub(
        r'<style.*?</style>|<div class="code-box">.*?</div>|<code>.*?</code>',
        " ",
        src,
        flags=re.DOTALL | re.I,
    )
    prose_text = _strip_tags(prose_no_code)
    if "`" in prose_text:
        failures.append("HTML Hygiene: Raw Markdown backtick (`) found in prose (use <code>...</code>)")
    if "**" in prose_text:
        failures.append("HTML Hygiene: Raw Markdown bold (**) found in prose (use <b>...</b>)")
    if "font-size: 11pt" not in src:
        failures.append("Rule 87: Outline body/paragraphs must use `font-size: 11pt`")
    if re.search(r"\([^()]{4,}\)", prose_text) and 'class="brk"' not in src:
        failures.append('Rule 83: Parenthetical prose explanations must use blue <span class="brk">(...)</span>')
    if "font-size: 11pt" not in src:
        failures.append("Rule 87: Note body/paragraphs must use `font-size: 11pt`")
    if "How to read Diagram" in prose_text and 'class="diagram-read"' not in src:
        failures.append('Rule 88: "How to read Diagram" walkthroughs must use <div class="diagram-read"> highlighter')
    # Rule 56 / Table Alignment check if <table> exists
    if "<table" in src.lower():
        if "vertical-align: middle" not in src:
            failures.append("Rule 56: HTML tables must use `vertical-align: middle`")
        if "648pt" not in src:
            failures.append("Rule 56 / 86: HTML tables must use `width: 648pt` for Landscape Pages mode")
        if "margin: 8pt auto" not in src and "margin-left: auto" not in src:
            failures.append("Rule 56: HTML tables must be horizontally centered (`margin: ... auto`)")




    print(f"\nRule 68 / 70 Depth Gate -> {path.name} ({len(sections)} sections)")
    print("-" * 76)
    print(f"{'Step':<44} | {'Blocks':>6} | {'Words':>5} | Status")
    print("-" * 76)

    for title, body in sections:
        m = re.match(r"^(\d+)\.\s+", title)
        if not m:
            failures.append(f"Unnumbered <h2>: {title}")
            continue
        num = int(m.group(1))
        plain = _strip_tags(body)
        words = len(plain.split())

        # Count meaningful blocks: <p>, <li>, <div class="key-idea|code-box|diagram-read">, <tr>
        blocks = len(
            re.findall(r"<(?:p|li|tr)\b|<div class=\"(?:key-idea|code-box|diagram-read)\"", body, re.I)
        )
        # Exclude image-slot / caption-only <p> from prose block count
        img_captions = len(re.findall(r'class="(?:img-slot|caption)"', body, re.I))
        prose_blocks = max(0, blocks - img_captions)

        # Rule 48 hyphenation check
        if re.search(r"\b(?:back-end|front-end|full-stack)\b", plain, re.I):
            failures.append(f"Step {num}: Rule 48 forbidden hyphenated term found")

        # Rule 7 citations (ignore code-box array indices like lines[0])
        prose_only = _strip_tags(
            re.sub(r'<div class="code-box">.*?</div>', " ", body, flags=re.DOTALL | re.I)
        )
        for cm in re.findall(r"\[(\d+)\]", prose_only):
            if num == 22:
                cites_refs.add(int(cm))
            else:
                cites_body.add(int(cm))

        status = "PASS"
        if num in NARRATIVE_STEPS:
            min_b = 6
            min_w = 320 if num in (1, 2) else 220
            if prose_blocks < min_b or words < min_w:
                status = f"FAIL (need >={min_b} blocks, >={min_w}w)"
                failures.append(f"Step {num} ({title}): {prose_blocks} blocks, {words}w")
        elif num in SUPPORTING_STEPS:
            min_b = 3
            min_w = 100
            if prose_blocks < min_b or words < min_w:
                status = f"FAIL (need >={min_b} blocks, >={min_w}w)"
                failures.append(f"Step {num} ({title}): {prose_blocks} blocks, {words}w")

        print(f"{title[:44]:<44} | {prose_blocks:>6} | {words:>5} | {status}")

    missing_refs = cites_body - cites_refs
    if missing_refs:
        failures.append(f"Rule 7: Citations {sorted(missing_refs)} missing from 22. References")

    print("-" * 76)
    if failures:
        print("GATE BLOCKED:")
        for f in failures:
            print(f"  - {f}")
        return False
    print("GATE PASSED: Every section satisfies Rule 68, Rule 70, Rule 48, and Rule 7.")
    return True


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("Usage: python html_depth_gate.py [--outline] <note.html> [...]")
        sys.exit(2)
    outline_mode = False
    if args[0] == "--outline":
        outline_mode = True
        args = args[1:]
    ok = True
    for arg in args:
        fn = check_outline_html if outline_mode else check_html_note
        if not fn(Path(arg)):
            ok = False
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
