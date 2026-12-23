#!/usr/bin/env python3
"""
engine/scripts/prepare_doc_for_sync.py
Automated Document Preparation & Ultra 4K HD Vector Diagram Compiler Engine

Enforces Universal Rules 18, 19 & 20:
1. Compiles all raw Mermaid code blocks (```mermaid ... ```) into:
   - Pure lossless standalone Vector SVGs (`images/<slug>.svg`) with zero `<foreignObject>` HTML tags
     (`htmlLabels: false`) and intrinsic 4K (`width="3840"`) vector scaling.
   - Companion Ultra 4K HD lossless PNGs (`images/<slug>.png`) rendered directly from the vector SVG
     curves at exact `3840px` (4K UHD) horizontal resolution for raster-only targets (e.g. Google Docs).
2. Formats all diagram filenames with strict HYPHENS ('-'), never underscores ('_').
3. Isolates every diagram image on its own dedicated paragraph followed by a clean divider ('---').
4. Strips any bare '---' lines that directly precede '#' headings (zero empty Setext headings).
5. Enforces strict LF ('\n') line endings.

Usage:
  python engine/scripts/prepare_doc_for_sync.py <path/to/markdown.md>
  python engine/scripts/prepare_doc_for_sync.py --all
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parents[0]))  # engine/scripts
from watch_diagram_overlap import trim  # noqa: E402  (Rule 116)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CACHE_DIR = ROOT_DIR / "engine" / "scripts" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
MERMAID_JS = CACHE_DIR / "mermaid.min.js"
TARGET_4K_WIDTH = 3840


def ensure_mermaid_js():
    """Ensures mermaid.min.js is cached locally for fast, offline rendering."""
    if not MERMAID_JS.exists():
        import urllib.request
        print("Downloading mermaid.min.js for offline renderer...")
        url = "https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            MERMAID_JS.write_bytes(resp.read())
        print(f"Cached mermaid.min.js ({MERMAID_JS.stat().st_size} bytes)")


def clean_slug(text: str) -> str:
    """Converts a title or text into a clean hyphenated filename slug."""
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    slug = re.sub(r"[\s_]+", "-", text)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug[:40] if slug else "diagram"


def normalize_4k_svg(raw_svg: str) -> tuple[str, int, int]:
    """
    Ensures the SVG is 100% standalone pure vector with an opaque white background
    and intrinsic Ultra 4K HD (3840px width) dimensions derived from its viewBox.
    """
    vb_match = re.search(r'viewBox="([^"]+)"', raw_svg)
    if vb_match:
        parts = [float(x) for x in re.split(r"[\s,]+", vb_match.group(1).strip())]
        vb_x, vb_y, vb_w, vb_h = parts[0], parts[1], max(1.0, parts[2]), max(1.0, parts[3])
    else:
        vb_x, vb_y, vb_w, vb_h = 0.0, 0.0, 1200.0, 800.0

    # Add generous 24px vector padding around viewBox so borders/shadows never clip
    pad = 24.0
    nx, ny, nw, nh = vb_x - pad, vb_y - pad, vb_w + 2 * pad, vb_h + 2 * pad
    new_vb = f"{nx:.2f} {ny:.2f} {nw:.2f} {nh:.2f}"

    out_w = TARGET_4K_WIDTH
    out_h = max(100, int(round(TARGET_4K_WIDTH * (nh / nw))))

    # Update root <svg ...> attributes cleanly
    def repl_svg_open(m):
        tag = m.group(0)
        tag = re.sub(r'\swidth="[^"]*"', "", tag)
        tag = re.sub(r'\sheight="[^"]*"', "", tag)
        tag = re.sub(r'\sstyle="[^"]*"', "", tag)
        if 'viewBox="' in tag:
            tag = re.sub(r'viewBox="[^"]*"', f'viewBox="{new_vb}"', tag)
        else:
            tag = tag[:-1] + f' viewBox="{new_vb}">'
        if 'xmlns=' not in tag:
            tag = tag[:-1] + ' xmlns="http://www.w3.org/2000/svg">'
        tag = tag[:-1] + f' width="{out_w}" height="{out_h}" style="background-color:#ffffff;">'
        return tag

    svg_clean = re.sub(r"<svg\b[^>]*>", repl_svg_open, raw_svg, count=1)
    bg_rect = f'<rect x="{nx:.2f}" y="{ny:.2f}" width="{nw:.2f}" height="{nh:.2f}" fill="#ffffff"/>'
    svg_clean = re.sub(r"(<svg\b[^>]*>)", r"\1" + bg_rect, svg_clean, count=1)
    return svg_clean, out_w, out_h


def prepare_markdown_file(md_path: Path):
    """Compiles all Mermaid blocks into pure Vector SVG + Ultra 4K HD (3840px) PNG."""
    md_path = md_path.resolve()
    if not md_path.exists():
        print(f"Error: file not found: {md_path}")
        return False

    print(f"\n=======================================================")
    print(f"Processing (Vector SVG + Ultra 4K HD): {md_path.relative_to(ROOT_DIR) if md_path.is_relative_to(ROOT_DIR) else md_path}")
    print(f"=======================================================")

    images_dir = md_path.parent / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    ensure_mermaid_js()
    mermaid_js_code = MERMAID_JS.read_text(encoding="utf-8")

    content = md_path.read_text(encoding="utf-8")
    mermaid_matches = list(re.finditer(r"```mermaid\n([\s\S]*?)\n```", content))

    if mermaid_matches:
        print(f"Found {len(mermaid_matches)} Mermaid diagram block(s) to compile into Vector SVG + 4K PNG.")

        render_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<script>
{mermaid_js_code}
</script>
<style>
  html, body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
  }}
  #graph {{
    background: #ffffff;
    display: inline-block;
  }}
</style>
</head>
<body>
<div id="graph"></div>
<script>
  mermaid.initialize({{
    startOnLoad: false,
    theme: 'base',
    securityLevel: 'strict',
    flowchart: {{ useMaxWidth: false, htmlLabels: false, curve: 'basis', padding: 18 }},
    sequence: {{ useMaxWidth: false, showSequenceNumbers: false, actorFontSize: 15, messageFontSize: 14, noteFontSize: 14 }},
    class: {{ useMaxWidth: false, htmlLabels: false }},
    state: {{ useMaxWidth: false }},
    er: {{ useMaxWidth: false }},
    themeVariables: {{
      background: '#ffffff',
      primaryColor: '#eff6ff',
      primaryTextColor: '#0f172a',
      primaryBorderColor: '#2563eb',
      lineColor: '#334155',
      secondaryColor: '#f8fafc',
      tertiaryColor: '#fefce8',
      clusterBkg: '#f8fafc',
      clusterBorder: '#94a3b8',
      actorBkg: '#eff6ff',
      actorBorder: '#1d4ed8',
      actorTextColor: '#0f172a',
      noteBkgColor: '#fef9c3',
      noteBorderColor: '#ca8a04',
      fontFamily: 'Segoe UI, Inter, Roboto, Helvetica, Arial, sans-serif',
      fontSize: '15px'
    }}
  }});

  async function extractMermaidSvg(code) {{
    try {{
      const g = document.getElementById('graph');
      g.innerHTML = '';
      const id = 'svg_' + Math.random().toString(36).substring(2, 9);
      const {{ svg }} = await mermaid.render(id, code);
      g.innerHTML = svg;
      const svgEl = g.querySelector('svg');
      if (!svgEl.getAttribute('viewBox')) {{
        const bb = svgEl.getBBox();
        svgEl.setAttribute('viewBox', `${{bb.x}} ${{bb.y}} ${{bb.width}} ${{bb.height}}`);
      }}
      return {{ success: true, svg: svgEl.outerHTML }};
    }} catch (err) {{
      return {{ success: false, error: err.toString() }};
    }}
  }}
</script>
</body>
</html>"""

        html_runner = CACHE_DIR / "render_runner.html"
        html_runner.write_text(render_html, encoding="utf-8")

        rendered_replacements = []

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            page.goto(f"file:///{html_runner.resolve().as_posix()}")

            for i, match in enumerate(mermaid_matches):
                code = match.group(1).strip()
                preceding_text = content[:match.start()]
                headings = [h.group(1).strip() for h in re.finditer(r"#{1,4}\s+([^\n]+)", preceding_text)]
                title = headings[-1] if headings else f"diagram-{i+1}"
                if "diagram" in title.lower() and len(headings) > 1:
                    title = headings[-2]

                base_slug = f"{i+1:02d}-{clean_slug(title)}"
                target_svg = images_dir / f"{base_slug}.svg"
                target_png = images_dir / f"{base_slug}.png"

                res = page.evaluate("extractMermaidSvg", code)
                if not res.get("success"):
                    print(f"  [WARN] Failed to render diagram {i+1} ({base_slug}): {res.get('error')}")
                    continue

                svg_4k, out_w, out_h = normalize_4k_svg(res["svg"])
                target_svg.write_text(svg_4k, encoding="utf-8", newline="\n")

                # Render the pure 4K SVG directly to an exact 3840px-wide Ultra 4K HD PNG
                svg_page = browser.new_page(viewport={"width": out_w, "height": out_h}, device_scale_factor=1)
                svg_html = CACHE_DIR / "svg_4k_frame.html"
                svg_html.write_text(
                    f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>html,body{{margin:0;padding:0;overflow:hidden;background:#fff;}}</style></head><body>{svg_4k}</body></html>",
                    encoding="utf-8",
                )
                svg_page.goto(f"file:///{svg_html.resolve().as_posix()}")
                svg_page.screenshot(path=str(target_png), clip={"x": 0, "y": 0, "width": out_w, "height": out_h})
                trim(target_png)
                svg_page.close()
                if svg_html.exists():
                    svg_html.unlink()

                print(f"  [OK] Vector {target_svg.name} + Ultra 4K PNG {target_png.name} ({out_w}x{out_h} px, {target_png.stat().st_size // 1024} KB)")

                replacement = f"![{title} Architecture Diagram](images/{base_slug}.svg)"
                rendered_replacements.append((match.start(), match.end(), replacement))

            browser.close()

        if html_runner.exists():
            html_runner.unlink()

        for start, end, repl in reversed(rendered_replacements):
            content = content[:start] + repl + content[end:]

    # Structural Layout Hygiene
    content = re.sub(r"---\s*\n+(\#{1,4}\s+[^\n]+)", r"\1", content)

    def format_image_node(match):
        img_line = match.group(1).strip()
        return f"\n\n{img_line}\n\n---\n\n"

    content = re.sub(r"(!\[[^\]]+\]\(images/[^\)]+\))\s*\n*(?:---\s*\n*)?", format_image_node, content)
    content = re.sub(r"\n{3,}", "\n\n", content)

    md_path.write_text(content, encoding="utf-8", newline="\n")
    print("  ✓ Layout polished with pure Vector .svg links & Ultra 4K HD (3840px) .png companions.")
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python engine/scripts/prepare_doc_for_sync.py <path_to_markdown_file>")
        sys.exit(0)

    target_arg = sys.argv[1]
    if target_arg == "--all":
        query_files = list(ROOT_DIR.glob("topics/**/output/**/*.md"))
        for f in sorted(query_files):
            prepare_markdown_file(f)
    else:
        prepare_markdown_file(Path(target_arg))


if __name__ == "__main__":
    main()
