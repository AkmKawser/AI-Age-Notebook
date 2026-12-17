"""Single shared HTML/CSS template for browser-pasted 22-step Google Docs notes.

Centralizes all Section 3.1 / Rule 56 / Rule 58 / Rule 64 / Rule 83 visual
tokens so every generated HTML note uses centered 698pt tables, middle-aligned
cells, and blue (#1D4ED8) parenthetical definitions in prose.
"""

import re

SHARED_STYLE = """<style>
  body { font-family: Arial, sans-serif; font-size: 11pt; color: #1E293B; line-height: 1.6; max-width: 468pt; margin: 0 auto; }
  h1 { background-color: #1F3B8A; color: #FFFFFF; padding: 14px 16px; font-size: 20pt; font-weight: 700; margin-top: 24pt; margin-bottom: 12pt; }
  h2 { background-color: #F2F5FA; color: #1F3B8A; border-left: 4.5pt solid #475469; padding: 6px 10px; font-size: 14pt; font-weight: 700; margin-top: 16pt; margin-bottom: 8pt; }
  h3 { color: #302E82; font-size: 12pt; font-weight: 700; margin-top: 12pt; margin-bottom: 4pt; }
  p, li { font-size: 11pt; margin-top: 0; margin-bottom: 8pt; }
  ul, ol { margin-top: 0; margin-bottom: 8pt; }
  .key-idea { background-color: #FFF7D9; border-left: 4pt solid #B5540A; padding: 8pt 10pt; margin: 6pt 0 10pt 0; font-size: 11pt; }
  .key-idea b { color: #302E82; }
  .diagram-read { background-color: #E0F2FE; border-left: 3.5pt solid #0284C7; padding: 6pt 10pt; margin: 4pt 0 10pt 0; font-size: 11pt; }
  .code-box { background-color: #F2F5F7; border-left: 3pt solid #0F756E; padding: 8pt 10pt; font-family: Consolas, monospace; font-size: 9pt; white-space: pre-wrap; margin: 6pt 0 10pt 0; }
  .caption { color: #596678; font-style: italic; font-size: 10pt; text-align: center; margin-top: 2pt; margin-bottom: 14pt; }
  .img-slot { text-align: center; font-weight: 700; color: #1F3B8A; margin: 8pt 0 2pt 0; }
  table { border-collapse: collapse; width: 468pt; margin: 8pt auto 12pt auto; font-size: 9.5pt; }
  th { background-color: #475469; color: #FFFFFF; font-weight: 700; padding: 6pt 8pt; text-align: left; vertical-align: middle; border: 1px solid #CBD5E1; }
  td { padding: 6pt 8pt; border: 1px solid #CBD5E1; vertical-align: middle; }
  tr:nth-child(even) td { background-color: #F2F5FA; }
  td:first-child { font-weight: 700; color: #302E82; }
  .step-lbl { color: #302E82; font-weight: 700; }
  .hl { background-color: #FFF59D; }
  .brk { color: #1D4ED8; }
</style>"""


def style_brackets_blue(body_html: str) -> str:
    """Apply Rule 83 blue (#1D4ED8) styling to parenthetical prose, skipping code/tags."""
    protected: list[str] = []

    def _stash(m: re.Match) -> str:
        protected.append(m.group(0))
        return f"@@PROT_{len(protected) - 1}@@"

    # Protect code boxes, inline code, headings, table headers, and HTML tags
    masked = re.sub(
        r'<div class="code-box">.*?</div>|<code>.*?</code>|<h[1-3][^>]*>.*?</h[1-3]>|<th[^>]*>.*?</th>|<[^>]+>',
        _stash,
        body_html,
        flags=re.DOTALL | re.I,
    )
    masked = re.sub(r"\([^()]{2,}\)", r'<span class="brk">\g<0></span>', masked)
    for idx, val in enumerate(protected):
        masked = masked.replace(f"@@PROT_{idx}@@", val)
    return masked


def highlight_diagram_readers(body_html: str) -> str:
    """Wrap <p><b>How to read Diagram ...</b>...</p> in .diagram-read highlighter blocks (Rule 88)."""
    return re.sub(
        r"<p>\s*(<b>How to read Diagram\b.*?)</p>",
        r'<div class="diagram-read">\1</div>',
        body_html,
        flags=re.DOTALL | re.I,
    )


def wrap_note_html(body_html: str, blue_brackets: bool = True) -> str:
    """Wrap note body in the single canonical Rule 56 / 83 / 87 / 88 HTML shell."""
    processed = highlight_diagram_readers(body_html)
    if blue_brackets:
        processed = style_brackets_blue(processed)
    return (
        '<!DOCTYPE html>\n<html>\n<head>\n<meta charset="utf-8">\n'
        f"{SHARED_STYLE}\n</head>\n<body>\n{processed}\n</body>\n</html>\n"
    )
