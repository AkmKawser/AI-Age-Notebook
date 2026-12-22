"""Populate 0.0 Real-World Projects - Overview (1-O7Z8mhemiJk2qNnvIX9RF4snJu5Whj4DC5lrMM2jX0)
with 100% Universal-Rule compliance (Rules 44, 54, 56, 58, 64, 83, 86, 101, 102, 103, 104).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_requirements_series as rs

DOC_ID = "1-O7Z8mhemiJk2qNnvIX9RF4snJu5Whj4DC5lrMM2jX0"


def build():
    title = "0.0 Real-World Projects - Overview"
    subtitle = "4. Real-World Projects  ·  Hands-On System Design Workspace & Purpose"
    items = [
        {"kind": "h1", "text": f"{title}\v{subtitle}"},
        {"kind": "p", "text": "Purpose of this section: This workspace holds the real system design analysis, architecture decisions, API/database specs, hosting costs, and operational lessons for real-life projects we build manually—from first idea through live production."},

        {"kind": "h2", "text": "1. Core Purpose & Mission"},
        {"kind": "p", "text": "Real-World Projects turns theory into muscle memory. Instead of designing hypothetical systems for an interview, every folder inside 4. Real-World Projects documents a real application you actually build, deploy, break, and maintain—capturing the exact trade-offs, budgets, bugs, and fixes you encounter along the way."},
        {"kind": "key_idea", "text": "Key idea: 3. Case Studies teaches how famous systems work at 100M users; 4. Real-World Projects documents how YOUR real apps work from Day 1 to production."},

        {"kind": "h2", "text": "2. Real-World Projects vs. Case Studies"},
        {"kind": "tbl", "widths": [150, 249, 249], "rows": [
            ["Dimension", "3. Case Studies (Study)", "4. Real-World Projects (Build)"],
            ["Goal", "Learn canonical architectures & interview patterns", "Design, build & ship real manual projects"],
            ["Scale & Constraints", "Hypothetical 10M–100M DAU, unlimited budget", "Real user targets, real hosting costs & deadlines"],
            ["Outputs", "Theory breakdowns, diagrams, Q&A", "PRDs, RFCs, ADRs, DB schemas, OpenAPI, runbooks"],
            ["Success Metric", "Can explain trade-offs clearly", "App runs cleanly in prod & survives real bugs"],
        ]},

        {"kind": "h2", "text": "3. Recommended Standard Structure Per Project"},
        {"kind": "p", "text": "Give every real project its own subfolder (e.g., RW1 - Project Name) using a consistent 6-document blueprint so nothing gets scattered across chats or random notes:"},
        {"kind": "tbl", "widths": [168, 280, 200], "rows": [
            ["Doc / Step", "What Lives Here", "Links Back To"],
            ["01. Requirements & Scope", "Problem, In/Out-of-Scope, FR/NFR, Gherkin, SLA", "1.6 System Requirements"],
            ["02. Tech Stack & ADRs", "Why you chose X over Y, PoC notes, trade-offs", "1.6.5 ADRs & 1.6.7 Catalog"],
            ["03. Architecture & C4/Flow", "Context, Container & Sequence diagrams (real flow)", "1.2 Arch & 1.5 API"],
            ["04. Data & API Contracts", "ER schema, indexes, migrations, OpenAPI endpoints", "1.8 Database & 1.5 API"],
            ["05. Hosting, CI/CD & Cost", "Environments, GitHub Actions, monthly bill, DNS", "1.12 CI/CD & 1.15.11 Hosting"],
            ["06. Incidents & Retro", "Real bugs hit, root cause, fixes & lessons learned", "1.13 DevOps & 2.7 SRE"],
        ]},

        {"kind": "h2", "text": "4. Practical Recommendations (Best Habits)"},
        {"kind": "tbl", "widths": [178, 470], "rows": [
            ["Habit", "Why It Pays Off"],
            ["Start Small (MVP First)", "Write a 1-page Scope + ADR before touching code; avoid premature microservices."],
            ["Track Real Cost Monthly", "Log actual domain, DB, and hosting bills so FinOps becomes second nature."],
            ["Keep One Live Repo Link", "Cross-link each project folder directly to its GitHub repo and deployed URL."],
            ["Write Blameless Postmortems", "Every real outage or weird bug you fix becomes your best interview story."],
            ["Update Docs Inside PRs", "Keep diagrams, ADRs, and OpenAPI specs synced with code to stop doc drift."],
        ]},

        {"kind": "h2", "text": "5. Real-World Projects Directory"},
        {"kind": "tbl", "widths": [72, 220, 178, 178], "rows": [
            ["ID", "Project Name", "Stack & Repo", "Status"],
            ["RW1", "(Add your first real project here)", "TBD", "Ready"],
        ]},
    ]
    return title, items


if __name__ == "__main__":
    title, items = build()
    rs._write_doc(DOC_ID, title, items, ["muscle memory", "real trade-offs", "blameless postmortems"], set())
    print(f"[DONE] Populated {title} ({DOC_ID})", flush=True)
