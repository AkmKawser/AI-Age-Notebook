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
OUT_DOCX = ROOT / "topics" / "system-design" / "System Design — Master Outline & Document Directory.docx"
DOC_ID = ne.DOC_ID

MAIN_TABS = [
    ("Outline.", "t.avot8g27g9t9", "Master roadmap & links to all dedicated Fundamentals and HLD Google Docs"),
    ("1. Fundamentals (Drive Folder)", "https://drive.google.com/drive/folders/1U_sScWwjWa72M5EMReHfT73NNUCo-GNx", "Google Drive folder containing all dedicated Fundamentals Google Docs"),
    ("0.0 Data — Data Flow & Storage Mental Model", "https://docs.google.com/document/d/1j2BU6EDEr0qXDDlqVps3VkZVvqFjdFKfok9wNslFkDk/edit?tab=t.0", "It's All About Data: request/server/DB flow, queues, indexing, traffic patterns, and corrections"),
    ("0.1 Networking & DNS", "https://docs.google.com/document/d/1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg/edit?tab=t.sn7mif66ocuq", "IPv4/IPv6, Anycast, DNS hierarchy, TTL, GeoDNS"),
    ("0.2 TCP, UDP, Sockets & Kernel Queues", "https://docs.google.com/document/d/1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg/edit?tab=t.bgjqn1m5owzw", "TCP 3-way handshake, UDP, sockets, SYN/Accept queues, epoll"),
    ("0.3 TLS, HTTPS & Certificates", "https://docs.google.com/document/d/1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg/edit?tab=t.sf5l505hq0e1", "TLS 1.3 1-RTT/0-RTT, CAs, OCSP stapling, mTLS"),
    ("0.4 Proxies, Load Balancing & Routing", "https://docs.google.com/document/d/1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg/edit?tab=t.pa8odbnmzntg", "Forward vs reverse proxies, L4 vs L7 LB, consistent hashing, BGP"),
    ("0.5 Network Performance & HTTP/3 (QUIC)", "https://docs.google.com/document/d/1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg/edit?tab=t.ynes2sxgqj05", "RTT vs bandwidth, HoL blocking, QUIC over UDP, CDN edge"),
    ("0.6 Real-Time & Streaming Networking", "https://docs.google.com/document/d/1FZRml8bP4Osn88Qv3q03KWY3rqo0aqSCf1bhY-tlmsg/edit?tab=t.181n7rdiz14q", "Polling, SSE, WebSockets, WebRTC, gRPC streaming"),
    ("1. SDLC", "https://docs.google.com/document/d/1XK1B1C8gFdIK9MLVp8hO35523nPlDh-7tGSowBEGmL8/edit?tab=t.0", "Software Development Lifecycle stages and delivery workflows"),
    ("2. Software Architecture & Modeling", "https://docs.google.com/document/d/1Iv3bC7F_fAeaFgfPEOX4ZVgyrtI3-2DNI9uq1A6ZtO8/edit?tab=t.0", "Architecture Styles, Architecture Patterns, and Architecture Modeling"),
    ("3. Software Principles", "https://docs.google.com/document/d/1wGZ5hVUlV5qhUde0p8dzkxc1EFZM0KqWG36YCzG0788/edit?tab=t.0", "Separation of Concerns, Coupling & Cohesion"),
    ("4. Security and IAM", "https://docs.google.com/document/d/1VXGqTgVZV6illasdMG_l1jk0crKA1AeoCNWSYF60h4E/edit?tab=t.0", "Authentication, authorization, OAuth, JWT, RBAC/ABAC"),
    ("5. API Overview & Communication Patterns", "https://docs.google.com/document/d/1_VMVoIgfH0vIaBtmFQFSPfmPw3ANKNYB4pYbWO8E2A0/edit?tab=t.0", "API Design, REST APIs, Security, Governance & Observability"),
    ("6. System Requirements & SLA Thinking", "https://docs.google.com/document/d/1SxzJSuixNXHRsbFWQfgMoRJ4aaif8BduNH-GCHfAJg4/edit?tab=t.0", "Functional/NFR goals, SLAs, SLOs, SLIs, capacity estimation"),
    ("7.1 OS — 0.1 What Is a Server?", "https://docs.google.com/document/d/1RTJ3LTbzJ9XtXayM9wThR1gD2lLCpTqSBnIZH6oWXp0/edit?tab=t.z91p1ttsjsp5", "CPU, RAM, Disk, NIC, Kernel vs User Space, ports, request lifecycle"),
    ("8. Single-Node Database Fundamentals", "https://docs.google.com/document/d/1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI/edit?tab=t.0", "Tables, B-Trees, joins, ACID, isolation levels, pooling"),
    ("9. Science of Backend Language Frameworks", "https://docs.google.com/document/d/19p1xvc54cTzRmdBTxolF1oezTDF4QTKamZoHQjRxG0Y/edit?tab=t.0", "Runtimes, event loops, GC, ORMs vs. SQL"),
    ("10. Frontend & Design System Fundamentals", "https://docs.google.com/document/d/1sPeRsoNnr1bgwZJoFd5amaG9xxtD6uGcMpfXmQtXEuE/edit?tab=t.0", "Browser rendering, state, design tokens, accessibility"),
    ("11. Technology Stack Selection", "https://docs.google.com/document/d/1324TP0Ddn97tmI4bvRkkXQOVGVI_pyx5VhkEG6lpgR0/edit?tab=t.0", "TCO, weighted decision matrices, PoC spikes"),
    ("12. Linux, Containers & Cloud Basics", "https://docs.google.com/document/d/1nKiacEMbbbRpAAnh0jW8QwMXU38HS9MwS6oZK5d70Lg/edit?tab=t.0", "Linux namespaces/cgroups, Docker vs. VMs, Kubernetes"),
    ("13. Data Serialization & Compression", "https://docs.google.com/document/d/1nM9ZCyLwKibkDOcLuYvNSVX7J45l2FFSFdBfnGcZXdM/edit?tab=t.0", "JSON, Protobuf, Avro, Parquet, gzip/Brotli/Zstd"),
    ("14. Testing & Load Testing", "https://docs.google.com/document/d/1UyspjMhlqqOSjb6vV-gC_yOthsm9BXHmL5uqkx444hU/edit?tab=t.0", "Unit, integration, contract testing, k6/Locust"),
    ("15. Cloud Fundamentals, IaC & FinOps", "https://docs.google.com/document/d/1xZtjqrK4C28xBTjWbtE1_CIUv-4lNS6SEMauJ8ZxL5s/edit?tab=t.0", "Regions/AZs, Terraform IaC, FinOps cost control"),
    ("16. API Collection", "https://docs.google.com/document/d/1Q9fS4UbytNT5wmWJApUvnF0RgcPkZtIfVsx6__D1VH0/edit?tab=t.0", "Core mental models and fundamentals for API collections"),
    ("17. Tab 14 (Architecture Styles Note)", "https://docs.google.com/document/d/1_eMbYhKOQv-XKpoRPKChH9UYbxMplma6yAUJ4Tzz3o0/edit?tab=t.0", "Migrated Architecture Styles note and diagram"),
    ("2. HLD (Drive Folder)", "https://drive.google.com/drive/folders/1XPcF27WhZi1ICS4LjfC0CrJURQdPYAeq", "Google Drive folder containing all dedicated HLD Google Docs"),
    ("0. Architecture (Chapter 1 Buildup)", "https://docs.google.com/document/d/1-40t5YCmiSPNcqgeRs7SqSs2ksqkb6X1OhXXF384iyM/edit?tab=t.0", "Chapter 1 step-by-step iterative system design buildup (Stages 1–9)"),
    ("2.0 HLD Overview & Relationship Map", "https://docs.google.com/document/d/1dRZWx-1mmDmLb41epL-5bw4kcMsxQrO3ygBW9XFmUkY/edit?tab=t.0", "9-pillar HLD roadmap and system-wide relationship map"),
    ("2.1 Distributed Systems Foundations", "https://docs.google.com/document/d/13yKwPuHzpZCtNE44GWI5FB91VV5ZMwPoXqle1Uk3NAg/edit?tab=t.0", "Distributed systems foundations, Amdahl's & USL, CAP & PACELC"),
    ("2.2 Traffic Ingress, Edge & Load Balancing", "https://docs.google.com/document/d/1Ncf3b6nYGeX8wxGvKFW2bzSJXlT5BRmRpwaEfIqfocQ/edit?tab=t.0", "CDNs, L4/L7 load balancing, consistent hashing, rate limiting"),
    ("2.3 Scaling Databases & Distributed Storage", "https://docs.google.com/document/d/10feJI6O4N7W0HWYttDS1D140whpa-zdPMdmrnwAdx-o/edit?tab=t.0", "SQL vs. NoSQL, storage engines, replication, sharding, sagas"),
    ("2.4 Distributed Caching & Locking", "https://docs.google.com/document/d/10e5LwzWXM6gAElSWf6D7Y5nR9aOF5Bs2_3aobD9CQ_A/edit?tab=t.0", "Multi-tier caches, SLRU/ARC, XFetch, Bloom filters, distributed locks"),
    ("2.5 Messaging, Queues & Stream Processing", "https://docs.google.com/document/d/1pxFg0_rOOfqTf2N2OE7RwZtqeVqQ8-PQV1e5pR9d71A/edit?tab=t.0", "Queues, Kafka internals, delivery guarantees, Flink, Temporal"),
    ("2.6 Resilience & Fault Tolerance", "https://docs.google.com/document/d/1SWKnY0efvzhg3jTuWvz_itAmkgfhWiIDtXXVNtXiCxk/edit?tab=t.0", "Timeouts, jitter, Circuit Breakers, Bulkheads, Cell-Based Architecture"),
    ("2.7 Observability, Deployment & Operations", "https://docs.google.com/document/d/1PHCu_RE2flXionuhrbLHHdxBTm0y2I8sCg_sBG3CfE4/edit?tab=t.0", "RED/USE metrics, logs, OpenTelemetry tracing, SLOs, canary rollouts"),
    ("2.8 Real-World HLD Case Studies", "https://docs.google.com/document/d/1q5s7o2Q6e8viVcvNDIN786GC7liXNwz-iHQSQYrXxwk/edit?tab=t.0", "16 end-to-end system design blueprints"),
    ("2.9 Modern Data, SaaS & AI Systems HLD", "https://docs.google.com/document/d/1dYpSRMSgH_1QQaM8l8aHE6GBDASihYd_cGNglSh-Y0k/edit?tab=t.0", "Data Lakes/Warehouses, Recommendations, LLM/RAG, Multi-Tenant SaaS"),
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
        url = tid if tid.startswith("http") else f"https://docs.google.com/document/d/{DOC_ID}/edit?tab={tid}"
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
