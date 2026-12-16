#!/usr/bin/env python3
"""
engine/scripts/gdocs_notes/generate_gdocs_portal_docx.py
Generates System_Design_Index.docx at the repository root with clickable
Google Docs tab & topic #heading= hyperlinks (replacing index.md at zero token cost).
"""
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
import note_engine as ne
import sync_written_to_outline_tabs as sync_out

ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUT_DOCX = ROOT / "System_Design_Index.docx"
DOC_ID = ne.DOC_ID

MAIN_TABS = [
    ("Outline.", "t.avot8g27g9t9", "Master roadmap & status across Fundamentals and HLD"),
    ("Architecture", "t.hlp06bo1t273", "Chapter 1 step-by-step iterative system design buildup observations (Stages 1–9)"),
    ("1. Fundamentals", "t.gxuw2zdfib3o", "Core software engineering, auth, & security foundations"),
    ("1.1 Networking", "t.i800qvqpu3xz", "Fundamentals subtab: OSI/TCP-IP, IP/CIDR/NAT, UDP, TCP, TLS, L7, sockets, VPCs"),
    ("1.7 System Requirements & SLA Thinking", "t.enk7zyob8dxr", "Fundamentals subtab: Functional/NFR goals, Gherkin, SLAs, compliance"),
    ("1.8 Operating Systems & Concurrency Basics", "t.46wd6wl2rrgc", "Fundamentals subtab: Processes, threads, cores, locks, non-blocking I/O"),
    ("1.9 Single-Node Database Fundamentals (SQL & ACID)", "t.z3m2xe1s6qgc", "Fundamentals subtab: Tables, B-Trees, joins, ACID, isolation, pooling"),
    ("1.10 Science of Backend Language Frameworks", "t.yuh4qf1giebn", "Fundamentals subtab: Runtimes, event loops, GC, ORMs vs. SQL"),
    ("1.11 Frontend & Design System Fundamentals", "t.7cikaeiytgt2", "Fundamentals subtab: Browser rendering, state, tokens, a11y, monorepos"),
    ("1.12 Technology Stack Selection", "t.7m99h212hera", "Fundamentals subtab: TCO, weighted scoring, PoC spikes"),
    ("1.13 Linux, Containers & Cloud Basics", "t.zcdo6t4r59kw", "Fundamentals subtab: Linux processes/ports, Docker vs. VMs, Kubernetes"),
    ("1.14 Data Serialization, Encoding & Compression", "t.q7ccnoevn2rn", "Fundamentals subtab: JSON, Protobuf, Avro, Parquet, gzip/Brotli/Zstd"),
    ("1.15 Testing & Load Testing for Backend Systems", "t.6oz0klszmxod", "Fundamentals subtab: Unit, integration, contract (Pact), k6/Locust"),
    ("1.16 Cloud Fundamentals, IaC & FinOps", "t.him1qtr07r0e", "Fundamentals subtab: Regions/AZs, Terraform IaC, FinOps cost control"),
    ("2. HLD", "t.n5w6y293ippa", "9-Pillar High-Level Design master outline & relationship map"),
    ("Distributed Systems (2.1)", "t.wtjk7egjht0y", "11 topics + 8 Core Distributed System Attributes"),
    ("Traffic Ingress (2.2)", "t.a1nop1g6zmy9", "CDNs, L4/L7 load balancing, consistent hashing, rate limiting"),
    ("Scaling Databases (2.3)", "t.nrlv5aen8zu5", "SQL vs. NoSQL, storage engines, replication, sharding, sagas"),
    ("Messaging & Queues (2.5)", "t.p30lrnph23z8", "Queues, Kafka internals, delivery guarantees, Flink, Temporal"),
]


def add_hyperlink(paragraph, url: str, text: str, color_hex: str = "1D4ED8", bold: bool = False):
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    c = OxmlElement("w:color")
    c.set(qn("w:val"), color_hex)
    rPr.append(c)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "20")  # 10pt
    rPr.append(sz)
    if bold:
        rPr.append(OxmlElement("w:b"))
    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def shade_cell(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def style_table_header(row, titles: list[str], widths_in: list[float]):
    for idx, text in enumerate(titles):
        cell = row.cells[idx]
        cell.width = Inches(widths_in[idx])
        shade_cell(cell, "1F3B8A")
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 255, 255)


def main():
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin = Inches(0.6)
        section.right_margin = Inches(0.6)

    h = doc.add_heading("System Design — Google Docs Master Index", level=1)
    h.runs[0].font.color.rgb = RGBColor(0x1F, 0x3B, 0x8A)

    intro = doc.add_paragraph(
        "Click any link below to jump straight to that exact tab or study note in your live Google Doc on Google Drive. "
        "This file is auto-generated from sync_written_to_outline_tabs.py (zero local PDF bloat)."
    )
    intro.runs[0].font.size = Pt(10)

    # Table 1: Main Tabs
    h2_tabs = doc.add_heading("1. Google Docs Tabs", level=2)
    h2_tabs.runs[0].font.color.rgb = RGBColor(0x30, 0x2E, 0x82)

    t1 = doc.add_table(rows=1, cols=3)
    t1.style = "Table Grid"
    w1 = [2.0, 3.6, 1.7]
    style_table_header(t1.rows[0], ["Tab Name", "What It Covers", "Direct Link"], w1)

    for r_i, (name, tid, desc) in enumerate(MAIN_TABS, 1):
        row = t1.add_row()
        bg = "FFFFFF" if r_i % 2 == 1 else "F2F5FA"
        url = f"https://docs.google.com/document/d/{DOC_ID}/edit?tab={tid}"
        for ci, val in enumerate((name, desc)):
            c = row.cells[ci]
            c.width = Inches(w1[ci])
            shade_cell(c, bg)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            run = p.add_run(val)
            run.font.size = Pt(10)
            if ci == 0:
                run.bold = True
                run.font.color.rgb = RGBColor(0x30, 0x2E, 0x82)
        c2 = row.cells[2]
        c2.width = Inches(w1[2])
        shade_cell(c2, bg)
        p2 = c2.paragraphs[0]
        p2.paragraph_format.space_before = Pt(3)
        p2.paragraph_format.space_after = Pt(3)
        add_hyperlink(p2, url, "Open Tab ↗", bold=True)

    # Table 2: Written Topics (#heading= links)
    h2_top = doc.add_heading("2. Written Study Notes (Direct Section Links)", level=2)
    h2_top.runs[0].font.color.rgb = RGBColor(0x30, 0x2E, 0x82)

    t2 = doc.add_table(rows=1, cols=4)
    t2.style = "Table Grid"
    w2 = [0.7, 3.4, 1.5, 1.7]
    style_table_header(t2.rows[0], ["#", "Topic Title", "Tab", "Direct Link"], w2)

    tab_label = {tid: name for name, tid, _ in MAIN_TABS}
    # Merge WRITTEN_TOPICS with any newly discovered topics in gdocs_manifest.json
    import gdocs_manifest as gm
    merged_topics = {}
    for code, (tid, title, dump_p) in sync_out.WRITTEN_TOPICS.items():
        merged_topics[code] = (tid, title, sync_out.get_heading_url(tid, title, dump_p))
    mf = gm.load_manifest()
    for tid, info in mf.get("tabs", {}).items():
        for h in info.get("headings", []):
            code = h.get("code", "")
            hid = h.get("headingId", "")
            if code and code not in merged_topics and hid:
                url = f"https://docs.google.com/document/d/{DOC_ID}/edit?tab={tid}#heading={hid}"
                merged_topics[code] = (tid, h.get("title", code), url)

    for r_i, (code, (tid, title, url)) in enumerate(
        sorted(merged_topics.items(), key=lambda x: tuple(int(n) for n in x[0].split("."))), 1
    ):
        row = t2.add_row()
        bg = "FFFFFF" if r_i % 2 == 1 else "F2F5FA"
        vals = [code, title, tab_label.get(tid, tid)]
        for ci, val in enumerate(vals):
            c = row.cells[ci]
            c.width = Inches(w2[ci])
            shade_cell(c, bg)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            run = p.add_run(val)
            run.font.size = Pt(10)
            if ci == 0:
                run.bold = True
                run.font.color.rgb = RGBColor(0x30, 0x2E, 0x82)
        c3 = row.cells[3]
        c3.width = Inches(w2[3])
        shade_cell(c3, bg)
        p3 = c3.paragraphs[0]
        p3.paragraph_format.space_before = Pt(3)
        p3.paragraph_format.space_after = Pt(3)
        add_hyperlink(p3, url, "Open Note ↗", bold=True)

    doc.save(OUT_DOCX)
    print(f"Generated {OUT_DOCX} ({len(MAIN_TABS)} tabs, {len(merged_topics)} written notes)!", flush=True)


if __name__ == "__main__":
    main()
