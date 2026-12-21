"""Scaffold all 23 Google Docs (0.0-0.22) for the complete Database Fundamentals & Scaling series.
Reuses existing IDs:
  - 0.0 Database - Overview -> 1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI
  - 0.13 ACID Transactions  -> 1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI
Sets every newly scaffolded doc to true PAGES Landscape (792x612pt, flip=False, Rule 103)
with a seamless Style D banner (Rule 101) and source pointers (Sheet + Doc + GitHub repo).
"""

import json
import subprocess
import sys
import tempfile
import os
import time
from pathlib import Path

SLATE = {"red": 0.0588, "green": 0.0902, "blue": 0.1647}
WHITE = {"red": 1.0, "green": 1.0, "blue": 1.0}
TEAL = {"red": 0.0510, "green": 0.5804, "blue": 0.5333}
YELLOW_TXT = {"red": 0.9922, "green": 0.8784, "blue": 0.2784}
BODY = {"red": 0.1176, "green": 0.1608, "blue": 0.2314}
TOP_PAD = {"color": {"color": {"rgbColor": SLATE}}, "width": {"magnitude": 0.5, "unit": "PT"}, "padding": {"magnitude": 10, "unit": "PT"}, "dashStyle": "SOLID"}
BOT_TEAL = {"color": {"color": {"rgbColor": TEAL}}, "width": {"magnitude": 4, "unit": "PT"}, "padding": {"magnitude": 10, "unit": "PT"}, "dashStyle": "SOLID"}

MAP_PATH = Path(__file__).resolve().parent / "database_docs_map.json"

NOTES = [
    ("0.0", "1.8.0", "0.0 Database - Overview", "1jTUiBSlDKI_1WlcCwYsBa_hRqZfDBc6_0yQFfzU0mnI", "Big-picture map, OLTP vs. OLAP, SQL vs. NoSQL, 2-tier cross-topic map"),
    ("0.1", "1.8.1", "0.1 DBMS Foundations, Architecture, Schema, Data Types & OLTP vs. OLAP", None, "Theory!R234-R242 | Intro to DBMS | RDB Outline §1 | withBara §1"),
    ("0.2", "1.8.2", "0.2 Data Modeling: Tabular vs. Dimensional & Warehousing", None, "Theory!R244-R253 | Data Model | withBara §25-27"),
    ("0.3", "1.8.3", "0.3 ER & Enhanced ER (EER) Modeling", None, "Theory!R254-R257 | ER/EER Model | RDB Outline §2"),
    ("0.4", "1.8.4", "0.4 Relational Model, Keys, Integrity & ER-to-Relational Mapping", None, "Theory!R241,R243 | Relational Model | RDB Outline §3"),
    ("0.5", "1.8.5", "0.5 Functional Dependencies & Normalization (1NF–5NF)", None, "Theory!R256,R258 | Normalization | RDB Outline §6"),
    ("0.6", "1.8.6", "0.6 SQL Core: DDL, DML, DCL, TCL, DQL & Dialect Map", None, "withBara §1,§3-4 | query/002-003 | SQL subtabs"),
    ("0.7", "1.8.7", "0.7 Querying Data: Execution Order, Filtering, Joins & Set Ops", None, "Theory!R284-R301 | withBara §2,§5-7 | query/001"),
    ("0.8", "1.8.8", "0.8 SQL Functions, Window Functions & Conditional Logic", None, "withBara §8-15 (String, Date, NULL, CASE, Window Functions)"),
    ("0.9", "1.8.9", "0.9 Subqueries, CTEs, Views, CTAS/Temp Tables, Procedures, Triggers & Cursors", None, "withBara §16-20 | withNasser §12 | RDB Outline §5"),
    ("0.10", "1.8.10", "0.10 Relational Algebra & Relational Calculus", None, "RDB Outline §4 | Database - All in One"),
    ("0.11", "1.8.11", "0.11 Database Internals: Disk Storage, 8KB Pages & Row vs. Column", None, "RDB Outline §7 | withNasser §3,§17 (Write Amplification)"),
    ("0.12", "1.8.12", "0.12 Indexing, Hashing, B-Tree vs. B+Tree & Query Optimizer", None, "withBara §21,§23 | withNasser §4-5,§16-17 (COUNT(*), UUIDv7)"),
    ("0.13", "1.8.13", "0.13 ACID Transactions, Concurrency Control & Isolation Levels", "1_vjPDR3xYfALYrvO_66OQIXgJSEebsM13tsms3VOXZI", "withNasser §2,§8,§16-18 | RDB Outline §10-11 | query/003"),
    ("0.14", "1.8.14", "0.14 Recovery, WAL, Redo/Undo Logs, Checkpoints & ARIES", None, "withNasser §17 | RDB Outline §12"),
    ("0.15", "1.8.15", "0.15 Database Engines: Postgres vs. MySQL & Process Architecture", None, "withNasser §6,§11,§16-17 (MVCC, VACUUM, Uber trade-off)"),
    ("0.16", "1.8.16", "0.16 Database Security & Homomorphic Encryption", None, "withNasser §14-15 | RDB Outline §13"),
    ("0.17", "1.8.17", "0.17 Migrations, Seeding, ORMs & Practical SQL Lab", None, "Theory!R260-R279,R305-R317 | withBara §24"),
    ("0.18", "1.8.18", "0.18 NoSQL Architecture & MongoDB Fundamentals", None, "Theory!R280-R281 | withNasser §13 (cross-link HLD 2.3.1)"),
    ("0.19", "1.8.19", "0.19 Connection Pooling, Read-Write Splitting & Query Caching", None, "Scaling: PgBouncer, ProxySQL, RDS Proxy, replica lag, MatViews"),
    ("0.20", "1.8.20", "0.20 High-Throughput Writes, Bulk Ops, Bloat (VACUUM) & Retention", None, "Scaling: Batch/COPY, Upserts, queues, autovacuum, TTL archiving"),
    ("0.21", "1.8.21", "0.21 Table Partitioning, Scaling Ladder & Safe Online Changes", None, "Scaling: Range/List/Hash partition, pruning, lock-safe DDL"),
    ("0.22", "1.8.22", "0.22 NewSQL, Cloud-Native Disaggregated Storage & DB Observability", None, "Scaling: Spanner/Cockroach/TiDB, Aurora/Neon, pg_stat_statements"),
]


def run(cmd: str, retries: int = 4) -> str:
    for attempt in range(retries):
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode == 0:
            return res.stdout
        err = res.stderr or res.stdout
        if ("429" in err or "rateLimitExceeded" in err or "Quota exceeded" in err) and attempt < retries - 1:
            time.sleep(20 * (attempt + 1))
            continue
        raise RuntimeError(f"Failed: {cmd}\n{err}")
    raise RuntimeError("Failed after retries")


def u16len(s: str) -> int:
    return len(s.encode("utf-16-le")) // 2


def scaffold_doc(doc_id: str, title: str, sources: str) -> None:
    subtitle = "1. Fundamentals  ·  Database  ·  Scaffolded (Ready for Brain-First 22-Step Guide, Rule 105)"
    body_text = (
        f"{title}\v{subtitle}\n"
        f"Status: Scaffolded (Rule 103 PAGES Landscape + Rule 101 Style D Banner)\n"
        f"Sources to Synthesize: {sources}\n"
        f"Primary Repos/Docs: Theory!A234:Z317 | Database - All in One (15-SybsCbQUREIE5RZ7v75oGN4Jvc80oaSpjdJ_K6RW8) | github.com/AkmKawser/Database-Management-System\n"
    )
    t_len = u16len(title)
    sub_start = 1 + t_len + 1
    sub_end = sub_start + u16len(subtitle)
    reqs = [
        {"op": "raw", "raw_request": {"updateDocumentStyle": {
            "documentStyle": {
                "documentFormat": {"documentMode": "PAGES"},
                "flipPageOrientation": False,
                "pageSize": {"width": {"magnitude": 792, "unit": "PT"}, "height": {"magnitude": 612, "unit": "PT"}},
                "marginTop": {"magnitude": 72, "unit": "PT"},
                "marginBottom": {"magnitude": 72, "unit": "PT"},
                "marginLeft": {"magnitude": 72, "unit": "PT"},
                "marginRight": {"magnitude": 72, "unit": "PT"},
            },
            "fields": "documentFormat,flipPageOrientation,pageSize,marginTop,marginBottom,marginLeft,marginRight",
            "tabId": "t.0",
        }}},
        {"op": "raw", "raw_request": {"insertText": {"location": {"index": 1, "tabId": "t.0"}, "text": body_text}}},
        {"op": "raw", "raw_request": {"updateParagraphStyle": {
            "range": {"startIndex": 1, "endIndex": 1 + u16len(f"{title}\v{subtitle}\n"), "tabId": "t.0"},
            "paragraphStyle": {"namedStyleType": "HEADING_1", "alignment": "CENTER", "lineSpacing": 135, "shading": {"backgroundColor": {"color": {"rgbColor": SLATE}}}, "borderTop": TOP_PAD, "borderBottom": BOT_TEAL, "spaceAbove": {"magnitude": 8, "unit": "PT"}, "spaceBelow": {"magnitude": 10, "unit": "PT"}},
            "fields": "namedStyleType,alignment,lineSpacing,shading,borderTop,borderBottom,spaceAbove,spaceBelow",
        }}},
        {"op": "raw", "raw_request": {"updateTextStyle": {
            "range": {"startIndex": 1, "endIndex": 1 + t_len, "tabId": "t.0"},
            "textStyle": {"fontSize": {"magnitude": 19, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": WHITE}}, "weightedFontFamily": {"fontFamily": "Arial"}},
            "fields": "fontSize,bold,foregroundColor,weightedFontFamily",
        }}},
        {"op": "raw", "raw_request": {"updateTextStyle": {
            "range": {"startIndex": sub_start, "endIndex": sub_end, "tabId": "t.0"},
            "textStyle": {"fontSize": {"magnitude": 10.5, "unit": "PT"}, "bold": True, "foregroundColor": {"color": {"rgbColor": YELLOW_TXT}}, "weightedFontFamily": {"fontFamily": "Arial"}},
            "fields": "fontSize,bold,foregroundColor,weightedFontFamily",
        }}},
    ]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(reqs, f)
        tmp = f.name
    try:
        run(f'gdocs mutate batch {doc_id} -f "{tmp}" --tab t.0')
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main() -> None:
    existing_map = {}
    if MAP_PATH.exists():
        existing_map = {e["num"]: e for e in json.loads(MAP_PATH.read_text(encoding="utf-8"))}

    results = []
    for num, code, title, preset_id, sources in NOTES:
        if num in existing_map:
            results.append(existing_map[num])
            print(f"[SKIP] {code} {title} -> {existing_map[num]['doc_id']}", flush=True)
            continue
        if preset_id:
            # Reuse existing doc without overwriting 0.0 Overview content
            doc_id = preset_id
            print(f"[REUSE] {code} {title} -> {doc_id}", flush=True)
        else:
            raw = run(f'gdocs mutate create --title "{title}" --json')
            d = json.loads(raw)
            doc_id = d.get("id") or d.get("documentId") or d.get("document", {}).get("documentId")
            if not doc_id:
                raise RuntimeError(f"No doc_id for {title}: {raw}")
            scaffold_doc(doc_id, title, sources)
            print(f"[SCAFFOLDED] {code} {title} -> {doc_id}", flush=True)
        entry = {"num": num, "code": code, "title": title, "doc_id": doc_id, "sources": sources, "reused": bool(preset_id)}
        results.append(entry)
        MAP_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"[DONE] Saved {len(results)} entries to {MAP_PATH}")


if __name__ == "__main__":
    main()
