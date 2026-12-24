"""Build 'System Design Resources.docx' from a saved copy of an awesome-list README.

    python build_system_design_resources.py README.md OUT.docx [REPOS.json]

REPOS.json maps "owner/name" to {url, stars, desc}; those repositories are listed first.
"""
import json
import re
import sys
from urllib.parse import urlparse

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

REPO_URL = "https://github.com/ashishps1/awesome-system-design-resources"
LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
BLUE, YELLOW, NAVY = RGBColor(0x1D, 0x4E, 0xD8), RGBColor(0xFA, 0xCC, 0x15), "0F172A"

# heading keyword -> (term, meaning in simple words, what that means for the reader)
ABOUT = {
    "Core Concepts": ("Scalability", "the ability to handle more work by adding resources", "these links explain what every large system must get right."),
    "Networking": ("Protocol", "an agreed set of rules for how computers talk", "these links show how data gets from one machine to another."),
    "API Fundamentals": ("API", "a defined way for one program to ask another for something", "these links show how services are asked for work."),
    "Database": ("Database", "an organised store of data that programs can query", "these links show how data is stored, found and copied."),
    "Caching": ("Cache", "a small fast store that keeps copies of data used often", "these links show how to answer requests without repeating work."),
    "Asynchronous": ("Asynchronous", "the sender does not wait for the receiver to finish", "these links show how parts of a system pass messages and carry on."),
    "Distributed System": ("Distributed system", "several computers working together as one system", "these links show how those computers find each other and survive failures."),
    "Architectural Patterns": ("Architectural pattern", "a proven way of arranging the parts of a system", "these links compare the common arrangements."),
    "Tradeoffs": ("Trade-off", "gaining one quality by giving up some of another", "these links put two choices side by side."),
    "How to Answer": ("Framework", "a fixed order of steps to follow", "this link gives an order for answering a design question."),
    "Interview Problems": ("Design problem", "a request to plan a whole system on paper", "these are practice tasks, grouped from easy to hard."),
    "Courses": ("Course", "lessons arranged in order", "these follow one author's learning path."),
    "Newsletters": ("Newsletter", "articles sent out on a schedule", "this one keeps you up to date."),
    "Books": ("Book", "a long, ordered treatment of one subject", "this one goes much deeper than an article."),
    "YouTube": ("Channel", "one creator's collection of videos", "pick these when you would rather watch than read."),
    "Engineering Articles": ("Engineering article", "a company's own account of how it built something", "these show the ideas at work in real products."),
    "Papers": ("Research paper", "the original, reviewed description of an idea", "read these after the basics, to see where the ideas came from."),
}


FONT = "Roboto"
BAND = "F1F5F9"  # every second row
# header colour of each group, in the order of GROUPS
ACCENTS = ("6D28D9", "BE185D", "0E7490", "B45309", "1D4ED8", "047857", "475569")


def style_fonts(doc):
    """One font everywhere, and navy headings with room around them."""
    for name, size, colour, before, after in (("Normal", 11, "1E293B", 0, 6), ("Heading 1", 22, "FFFFFF", 0, 14),
                                              ("Heading 2", 16, NAVY, 20, 8), ("Heading 3", 13, "1D4ED8", 14, 6)):
        style = doc.styles[name]
        style.font.name, style.font.size = FONT, Pt(size)
        style.font.color.rgb = RGBColor.from_string(colour)
        style.paragraph_format.space_before, style.paragraph_format.space_after = Pt(before), Pt(after)
        fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
        for attr in ("asciiTheme", "hAnsiTheme", "cstheme", "eastAsiaTheme"):
            fonts.attrib.pop(qn(f"w:{attr}"), None)
        for attr in ("ascii", "hAnsi", "cs"):
            fonts.set(qn(f"w:{attr}"), FONT)


def paint(t, accent):
    """Coloured header row, shaded every second row, compact cells."""
    for i, row in enumerate(t.rows):
        for cell in row.cells:
            pr = cell._tc.get_or_add_tcPr()
            for old in pr.findall(qn("w:shd")):
                pr.remove(old)
            if i == 0:
                shade(pr, accent)
            elif i % 2 == 0:
                shade(pr, BAND)
            for para in cell.paragraphs:
                para.paragraph_format.space_after = para.paragraph_format.space_before = Pt(2)
                for run in para.runs:
                    run.font.size = Pt(10)


def shade(element, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    element.append(shd)


def hyperlink(paragraph, text, url):
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = paragraph.add_run(text)
    run.font.color.rgb = BLUE
    run.underline = True
    link.append(run._r)
    paragraph._p.append(link)


def site(url):
    host = urlparse(url).netloc.removeprefix("www.")
    kind = "Video" if "youtube.com" in host else "Paper (PDF)" if url.lower().endswith(".pdf") else "Page"
    return f"{kind}, {host}"


def table(doc, rows):
    t = doc.add_table(rows=len(rows) + 1, cols=3)
    t.style = "Table Grid"
    t.autofit = False
    widths = (40, 388, 220)  # 648pt
    for col, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
        col.set(qn("w:w"), str(w * 20))
    head = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(head)
    for r, row in enumerate([("#", "Resource", "Type and site")] + rows):
        for c, (cell, w) in enumerate(zip(t.rows[r].cells, widths)):
            cell.width = Pt(w)
            p = cell.paragraphs[0]
            if r == 0:
                run = p.add_run(row[c])
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                shade(cell._tc.get_or_add_tcPr(), NAVY)
            elif c == 1:
                hyperlink(p, row[1][0], row[1][1])
                if "Autocomplete for Search" in row[1][0]:
                    p.add_run(" (the source list points this one at the Instagram page)").italic = True
            else:
                p.add_run(row[c])
    paint(t, NAVY)


GROUPS = [
    ("Low-level and object design", r"low[\s_-]*level|\blld\b|object[\s_-]*oriented design|machine coding"),
    ("AI and machine learning system design", r"machine[\s_-]*learning|\bml\b|\bai\b|\bllm|genai|agent|deep learning"),
    ("Frontend and mobile system design", r"front[\s_-]*end|\bmobile|\bios\b|android|flutter"),
    ("Interview preparation", r"interview|面试|leetcode|placement"),
    ("Distributed systems, architecture and scalability", r"distributed|architect|scalab|microservice|分布式|架构"),
    ("Guides, notes and courses", r"system[\s_-]*design|systemdesign|系统设计|primer|notes|learn|course|resource|book|guide"),
    ("Other projects and tools", r""),
]


def words(text):
    """Frontend, backend and fullstack as one word; no control or box-drawing characters."""
    text = re.sub(r"[\x00-\x1f\u2500-\u257f]|\+-{3,}\+", " ", text)
    return re.sub(r"(?i)\b(front|back|full)[\s-](end|stack)\b", r"\1\2", text)


def short(text):
    text = " ".join(words(text).split()[:12])
    return text[:90].rstrip() + ("…" if len(text) > 90 else "")


def repo_tables(doc, repos):
    groups = {name: [] for name, _ in GROUPS}
    for full, r in sorted(repos.items(), key=lambda kv: -kv[1]["stars"]):
        text = f"{full.split('/')[1]} {r['desc']}".lower()
        groups[next(n for n, pattern in GROUPS if re.search(pattern, text))].append((full, r))
    doc.add_heading("GitHub repositories", level=2)
    p = doc.add_paragraph("Repository ")
    p.add_run("(a project folder on GitHub, holding files and their history)").font.color.rgb = BLUE
    p.add_run(f" links found: {len(repos)}, each group sorted by stars, the count of people who saved it.")
    doc.add_paragraph("That is, the repositories near the top of each group are the best known, though stars do not prove quality. "
                      "They were collected by GitHub search and keyword filtering, not checked one by one, so read before you run anything from them.")
    overview = doc.add_table(rows=1, cols=2)
    overview.style = "Table Grid"
    overview.rows[0].cells[0].text, overview.rows[0].cells[1].text = "Group", "Repositories"
    for name, items in groups.items():
        cells = overview.add_row().cells
        cells[0].text, cells[1].text = name, f"{len(items):,}"
    for col, w in zip(overview._tbl.tblGrid.findall(qn("w:gridCol")), (500, 148)):
        col.set(qn("w:w"), str(w * 20))
    for row in overview.rows:
        for cell, w in zip(row.cells, (500, 148)):
            cell.width = Pt(w)
    paint(overview, NAVY)
    for run in (r for c in overview.rows[0].cells for r in c.paragraphs[0].runs):
        run.bold, run.font.color.rgb = True, RGBColor(255, 255, 255)

    for (name, items), accent in zip(groups.items(), ACCENTS):
        if not items:
            continue
        heading = doc.add_heading(f"{name} ({len(items):,})", level=3)
        heading.runs[0].font.color.rgb = RGBColor.from_string(accent)
        t = doc.add_table(rows=len(items) + 1, cols=4)
        t.style, t.autofit = "Table Grid", False
        widths = (36, 232, 56, 324)  # 648pt
        for col, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), widths):
            col.set(qn("w:w"), str(w * 20))
        t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        rows = list(t.rows)
        for i, row in enumerate(rows):
            for c, (cell, w) in enumerate(zip(row.cells, widths)):
                cell.width = Pt(w)
                para = cell.paragraphs[0]
                if i == 0:
                    run = para.add_run(("#", "Repository", "Stars", "What it is")[c])
                    run.bold, run.font.color.rgb = True, RGBColor(255, 255, 255)
                    continue
                full, r = items[i - 1]
                if c == 1:
                    hyperlink(para, words(full), r["url"])
                else:
                    para.add_run({0: str(i), 2: f"{r['stars']:,}", 3: short(r["desc"])}[c])
                if c == 2:
                    para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        paint(t, accent)


def build(readme, out, repos=None):
    lines = open(readme, encoding="utf-8").read().split("\n")
    doc = Document()
    s = doc.sections[0]
    s.orientation, s.page_width, s.page_height = WD_ORIENT.LANDSCAPE, Pt(792), Pt(612)
    s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Pt(72)
    style_fonts(doc)

    h = doc.add_heading(level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    shade(h._p.get_or_add_pPr(), NAVY)
    title = h.add_run("System Design Resources")
    title.font.color.rgb = RGBColor(255, 255, 255)
    title.add_break()
    sub = h.add_run("GitHub repositories about system design, and study links" if repos else "Free and paid study links from the awesome-system-design-resources list on GitHub")
    sub.font.color.rgb, sub.font.size = YELLOW, Pt(12)

    if repos:
        doc.add_paragraph("No real-world object: this page is a list of links, so it has no product photo.")
        repo_tables(doc, repos)
        doc.add_heading("Study links from awesome-system-design-resources", level=2)
    p = doc.add_paragraph("This part collects every study link from one public GitHub list, curated by Ashish Pratap Singh, copied on 25 December 2026 [1]. ")
    p.add_run("Start with the 30 concepts article below").font.highlight_color = WD_COLOR_INDEX.YELLOW
    p.add_run(".")
    doc.add_paragraph("That is, if you are new to system design, read that one article first and then work down the sections in order.")
    p = doc.add_paragraph()
    hyperlink(p, "System Design was HARD until I Learned these 30 Concepts", "https://blog.algomaster.io/p/30-system-design-concepts")
    p = doc.add_paragraph()
    hyperlink(p, "Master System Design (AlgoMaster course page)", "https://algomaster.io/learn/system-design/")
    if not repos:
        doc.add_paragraph("No real-world object: this page is a list of links, so it has no product photo.")

    state = {"heading": None, "sub": None, "rows": [], "n": 0, "total": 0}

    def flush():
        if state["rows"]:
            table(doc, state["rows"])
            state["rows"] = []

    started = False
    for line in lines:
        if line.startswith("## "):
            flush()
            started, state["n"] = True, 0
            raw = re.sub(r"^## [^\w\[]+", "", line)
            found = LINK.search(raw)
            name = found[1] if found else raw
            doc.add_heading(name, level=2)
            term, meaning, so = next(v for k, v in ABOUT.items() if k in name)
            p = doc.add_paragraph(f"{term} ")
            p.add_run(f"({meaning})").font.color.rgb = BLUE
            p.add_run(" is the idea behind this section.")
            doc.add_paragraph(f"That is, {so}")
            if found:
                state["n"] += 1
                state["total"] += 1
                state["rows"].append((str(state["n"]), (found[1], found[2]), site(found[2])))
        elif not started:
            continue
        elif line.startswith("### "):
            flush()
            state["n"] = 0
            doc.add_heading(line[4:], level=3)
        elif line.startswith("- "):
            m = LINK.search(line)
            state["n"] += 1
            state["total"] += 1
            state["rows"].append((str(state["n"]), (m[1], m[2]), site(m[2])))
        elif line.startswith("---"):
            break
    flush()
    doc.add_heading("References", level=2)
    p = doc.add_paragraph("[1] Ashish Pratap Singh, awesome-system-design-resources, GitHub: ")
    hyperlink(p, REPO_URL, REPO_URL)
    doc.save(out)
    print("rows:", state["total"], "tables:", len(doc.tables))


if __name__ == "__main__":
    repos = json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else None
    build(sys.argv[1], sys.argv[2], repos)
