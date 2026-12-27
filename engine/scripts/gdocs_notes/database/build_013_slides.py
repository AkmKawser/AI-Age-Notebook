"""Build 9 crisp, step-by-step animated Google Slides decks (PPTX) for the
9-Section Edition of 0.13 ACID Transactions, Concurrency Control & Isolation Levels (Rule 125).

Each deck lives in engine/scripts/gdocs_notes/database/build_013_slides.py output folder
and uploads directly to the Drive subfolder:
  Slides - 0.13 ACID Transactions, Concurrency Control & Isolation Levels
  ID: 1VQWyBiQw7Fb5ndDRB4EFf7HNBv1NzQOY

Usage: python engine/scripts/gdocs_notes/database/build_013_slides.py
"""
import json
import re
import subprocess
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

SLIDES_FOLDER_ID = "1VQWyBiQw7Fb5ndDRB4EFf7HNBv1NzQOY"
NOTE_DIR = Path(r"C:\Users\USER\.gemini\antigravity\brain\c5fa64a7-e4d3-4fda-a5ee-07b9400bc3c5\scratch\db_013_v2")
PNG_DIR = NOTE_DIR / "png"
DECK_OUT = NOTE_DIR / "slides"
LINKS_JSON = NOTE_DIR / "slides_013_links.json"
PREFIX = "0.13 ACID Transactions"

# Pro C4-Plus Palette
C_NAVY   = RGBColor(0x0F, 0x17, 0x2A)
C_INDIGO = RGBColor(0x37, 0x30, 0xA3)
C_TEAL   = RGBColor(0x0F, 0x76, 0x6E)
C_AMBER  = RGBColor(0xB4, 0x53, 0x09)
C_GREEN  = RGBColor(0x15, 0x80, 0x3D)
C_RED    = RGBColor(0xDC, 0x26, 0x26)
C_SLATE  = RGBColor(0x47, 0x55, 0x69)
C_TEXT   = RGBColor(0x1E, 0x29, 0x3B)
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
C_YELLOW = RGBColor(0xFD, 0xE0, 0x47)
C_BG     = RGBColor(0xF8, 0xFA, 0xFC)
C_CARD   = RGBColor(0xFF, 0xFF, 0xFF)
C_SOFT_I = RGBColor(0xEE, 0xF2, 0xFF)
C_SOFT_A = RGBColor(0xFE, 0xF3, 0xC7)
C_SOFT_G = RGBColor(0xDC, 0xFC, 0xE7)
C_SOFT_R = RGBColor(0xFE, 0xE2, 0xE2)
C_SOFT_T = RGBColor(0xCC, 0xFB, 0xF1)

SLIDE_W, SLIDE_H = Inches(13.333), Inches(7.5)


def set_bg(slide, color=C_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, sec_num, sec_title, step_label, accent=C_INDIGO):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.95))
    bar.fill.solid(); bar.fill.fore_color.rgb = C_NAVY; bar.line.fill.background()
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), SLIDE_W, Inches(0.08))
    stripe.fill.solid(); stripe.fill.fore_color.rgb = accent; stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(9.5), Inches(0.6))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    r1 = p.add_run(); r1.text = f"SECTION {sec_num:02d}  ·  "; r1.font.size = Pt(14); r1.font.bold = True; r1.font.color.rgb = C_YELLOW
    r2 = p.add_run(); r2.text = sec_title; r2.font.size = Pt(22); r2.font.bold = True; r2.font.color.rgb = C_WHITE

    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.55), Inches(0.24), Inches(2.2), Inches(0.46))
    pill.fill.solid(); pill.fill.fore_color.rgb = accent; pill.line.fill.background()
    ptf = pill.text_frame; ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]; pp.alignment = PP_ALIGN.CENTER
    pr = pp.add_run(); pr.text = step_label; pr.font.size = Pt(12); pr.font.bold = True; pr.font.color.rgb = C_WHITE


def add_card(slide, x, y, w, h, title, body, accent=C_INDIGO, soft=C_CARD):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid(); card.fill.fore_color.rgb = soft
    card.line.color.rgb = accent; card.line.width = Pt(1.8)
    top = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.12))
    top.fill.solid(); top.fill.fore_color.rgb = accent; top.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(x + 0.25), Inches(y + 0.28), Inches(w - 0.5), Inches(h - 0.4))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]; p0.space_after = Pt(10)
    rt = p0.add_run(); rt.text = title; rt.font.size = Pt(18); rt.font.bold = True; rt.font.color.rgb = accent
    p1 = tf.add_paragraph(); p1.line_spacing = 1.25
    rb = p1.add_run(); rb.text = body; rb.font.size = Pt(14.5); rb.font.color.rgb = C_TEXT


def add_footer(slide, tip="Press Next → to step through the story"):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(6.95), Inches(12.1), Inches(0.38))
    tf = tb.text_frame
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = tip; r.font.size = Pt(11); r.font.italic = True; r.font.color.rgb = C_SLATE


def add_cover(prs, sec_num, sec_title, subtitle, accent=C_INDIGO):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_NAVY)
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), SLIDE_H)
    stripe.fill.solid(); stripe.fill.fore_color.rgb = accent; stripe.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(1.1), Inches(1.9), Inches(11.1), Inches(3.8))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]; p0.space_after = Pt(14)
    r0 = p0.add_run(); r0.text = f"0.13 ACID TRANSACTIONS  ·  SECTION {sec_num:02d}"; r0.font.size = Pt(15); r0.font.bold = True; r0.font.color.rgb = C_YELLOW
    p1 = tf.add_paragraph(); p1.space_after = Pt(22)
    r1 = p1.add_run(); r1.text = sec_title; r1.font.size = Pt(40); r1.font.bold = True; r1.font.color.rgb = C_WHITE
    p2 = tf.add_paragraph()
    r2 = p2.add_run(); r2.text = subtitle; r2.font.size = Pt(20); r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    add_footer(slide, "Press Next → to start the animated walkthrough")


def add_step_slide(prs, sec_num, sec_title, step_idx, total_steps, heading, cards, diagram_png=None, accent=C_INDIGO):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_header(slide, sec_num, sec_title, f"STEP {step_idx} / {total_steps}", accent)

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(1.22), Inches(12.1), Inches(0.55))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = heading; r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = C_NAVY

    if diagram_png and Path(diagram_png).exists():
        slide.shapes.add_picture(str(diagram_png), Inches(0.8), Inches(1.95), width=Inches(11.7))
        if cards:
            c_title, c_body, c_acc, c_soft = cards[0]
            add_card(slide, 0.8, 5.55, 11.7, 1.25, c_title, c_body, c_acc, c_soft)
    else:
        n = len(cards)
        gap = 0.35
        cw = (12.1 - gap * (n - 1)) / n
        for i, (ct, cb, ca, cs) in enumerate(cards):
            add_card(slide, 0.6 + i * (cw + gap), 2.15, cw, 4.15, ct, cb, ca, cs)
    add_footer(slide)


# ==================== 9 SECTION DECK DEFINITIONS ====================
DECKS = [
    (1, "The Hook & Quick Takeaway", "Why crashes and simultaneous clicks break naive databases.", C_INDIGO, [
        ("You tap Send $50 to Bob", [
            ("Your Phone App", "Sends one request over the internet to the bank's backend server.", C_INDIGO, C_SOFT_I),
            ("Two Separate Steps", "Step 1 subtracts $50 from Alice's row.\nStep 2 adds $50 to Bob's row.", C_AMBER, C_SOFT_A),
        ], None),
        ("Power cut hits right after Step 1!", [
            ("Key Takeaway", "Without transactions, Alice loses $50, Bob gets $0, and $50 vanishes with no error message.", C_RED, C_SOFT_R),
        ], PNG_DIR / "d1_crash_hook.png"),
        ("Even without crashes, clicks collide", [
            ("Maya (Dhaka)", "Reads Seat 12A = OPEN at 12:00:00.001 and starts booking.", C_INDIGO, C_SOFT_I),
            ("Leo (London)", "Reads Seat 12A = OPEN at the same millisecond and confirms too!", C_RED, C_SOFT_R),
        ], None),
        ("Your 3-Bullet TL;DR", [
            ("1. Transactions (ACID)", "Glue multi-step edits into one all-or-nothing switch.", C_INDIGO, C_SOFT_I),
            ("2. Isolation Levels", "Control how strongly overlapping users are separated.", C_TEAL, C_SOFT_T),
            ("3. Production Rule", "Keep transactions short, retry 40001, no HTTP calls inside!", C_GREEN, C_SOFT_G),
        ], None),
    ]),
    (2, "The Mental Model & Basics", "The bank vault analogy, official definitions, and words you need.", C_TEAL, [
        ("Picture a careful bank clerk in a vault", [
            ("Visual Map", "Scratch sheet = Atomicity · Wall rule = Consistency · Booth door = Isolation · Fireproof safe = Durability.", C_TEAL, C_SOFT_T),
        ], PNG_DIR / "d2_vault_model.png"),
        ("Official Definitions (In Plain Words)", [
            ("SQL-Transaction (ISO SQL-92)", "All SQL statements between BEGIN and COMMIT succeed together or leave zero trace.", C_INDIGO, C_SOFT_I),
            ("Isolation Levels (Postgres 17)", "Safety settings deciding which messy overlap surprises are forbidden.", C_TEAL, C_SOFT_T),
        ], None),
        ("Core Words You Will Meet", [
            ("Commit vs. Rollback", "COMMIT stamps edits final.\nROLLBACK rips up the draft and undoes everything.", C_GREEN, C_SOFT_G),
            ("Lock vs. Snapshot", "Lock = BUSY sign on one row.\nSnapshot = frozen photo of committed data.", C_AMBER, C_SOFT_A),
            ("WAL (Write-Ahead Log)", "Append-only journal flushed to SSD before replying OK.", C_INDIGO, C_SOFT_I),
        ], None),
    ]),
    (3, "Step-by-Step Buildup (Zero to Scale)", "How every letter of ACID stopped a real database disaster.", C_AMBER, [
        ("Watch ACID grow one failure at a time", [
            ("Key Insight", "Start with raw SQL. Add each letter only when the simpler stage loses money or breaks a rule.", C_AMBER, C_SOFT_A),
        ], PNG_DIR / "d3_zero_to_acid.png"),
        ("Stage 1 → 3: Single-User Safety", [
            ("1. Raw SQL", "Crash mid-transfer loses $50.", C_RED, C_SOFT_R),
            ("2. Atomicity", "BEGIN..COMMIT undoes half-edits.", C_INDIGO, C_SOFT_I),
            ("3. Consistency", "CHECK & FK stop negative balances.", C_TEAL, C_SOFT_T),
        ], None),
        ("Stage 4 → 5: Production Safety", [
            ("4. Isolation", "Locks & MVCC stop double bookings on Seat 12A.", C_AMBER, C_SOFT_A),
            ("5. Durability", "WAL + fsync keeps committed orders safe on SSD after power loss.", C_GREEN, C_SOFT_G),
        ], None),
    ]),
    (4, "The Parts & How It Works Inside", "Locks, MVCC snapshots, deadlocks, and the 4 isolation levels.", C_INDIGO, [
        ("All 4 ACID layers work together", [
            ("Inside Every Transaction", "Undo logs, constraints, locks/MVCC, and WAL all cooperate between BEGIN and COMMIT.", C_INDIGO, C_SOFT_I),
        ], PNG_DIR / "d4_acid_layers.png"),
        ("Pause & Guess: Maya vs. Leo on Seat 12A", [
            ("Scenario", "Maya locks row 12A with SELECT ... FOR UPDATE.\nOne millisecond later, Leo runs the exact same query.", C_AMBER, C_SOFT_A),
            ("Your Guess?", "Does Leo overwrite Maya, crash with an error, or wait patiently?\nPress Next to reveal!", C_INDIGO, C_SOFT_I),
        ], None),
        ("Answer: Leo waits — zero double-booking!", [
            ("Outcome", "Maya commits 'booked', releases the lock, and Leo's app politely says Seat 12A is taken.", C_GREEN, C_SOFT_G),
        ], PNG_DIR / "d5_seat_race_seq.png"),
        ("How MVCC stops readers blocking writers", [
            ("Multi-Version Magic", "Writers create row v2 while readers still read committed v1. VACUUM cleans v1 later.", C_TEAL, C_SOFT_T),
        ], PNG_DIR / "d6_mvcc_versions.png"),
    ]),
    (5, "Real-World Scenario & Code", "Deadlock-safe SQL locking and optimistic version checks.", C_TEAL, [
        ("Pessimistic SQL Transfer (Sorted IDs)", [
            ("Why ORDER BY id?", "If A→B and B→A both lock row 101 before row 202, a deadlock cycle can never form.", C_INDIGO, C_SOFT_I),
            ("Atomic Safety", "Check balance >= 50 right inside UPDATE and verify rowcount == 1.", C_TEAL, C_SOFT_T),
        ], None),
        ("Optimistic Locking (No Lock While User Thinks)", [
            ("Freshness Seal", "Read version=3, then UPDATE ... WHERE version=3. If rowcount==0, reload & retry!", C_GREEN, C_SOFT_G),
        ], PNG_DIR / "d7_optimistic_loop.png"),
        ("Retry & Concurrency Testing Rule", [
            ("Catch 40001 & 40P01", "Wrap strict transactions in a bounded retry loop (e.g., 3 tries with jitter).", C_AMBER, C_SOFT_A),
            ("Test With 2 Threads", "Single-thread tests hide race bugs! Collide two parallel connections at once.", C_RED, C_SOFT_R),
        ], None),
    ]),
    (6, "3 AM Failures & Beginner Mistakes", "Real production incidents and how to recover fast.", C_RED, [
        ("Lock Storm & 504 Timeouts", [
            ("Root Cause", "Holding a DB row lock while calling a slow Stripe or email API.", C_RED, C_SOFT_R),
            ("Fast Fix", "Kill blocking PID and move external HTTP calls outside BEGIN...COMMIT.", C_GREEN, C_SOFT_G),
        ], None),
        ("Deadlocks & Table Bloat", [
            ("40P01 Deadlocks", "Locking rows in opposite orders → always sort IDs with ORDER BY id.", C_AMBER, C_SOFT_A),
            ("MVCC Table Bloat", "Idle session blocks VACUUM → set idle_in_transaction_session_timeout.", C_INDIGO, C_SOFT_I),
        ], None),
    ]),
    (7, "When to Use, Trade-offs & Close Relatives", "Match strictness to real risk, and separate ACID from Saga/2PC.", C_GREEN, [
        ("Pick Isolation & Locking by Risk", [
            ("Golden Rule", "Blogs → Read Committed · Reports → Repeatable Read · Money → Serializable (SSI).", C_GREEN, C_SOFT_G),
        ], PNG_DIR / "d8_decision_tree.png"),
        ("Close Relatives You Must Not Mix Up", [
            ("BASE (NoSQL)", "Prioritizes uptime over instant strict consistency.", C_TEAL, C_SOFT_T),
            ("2PC vs. Saga", "2PC locks across DBs (slow). Saga chains local ACID + undo steps.", C_INDIGO, C_SOFT_I),
            ("Idempotency Key", "Stops a double-tapped Pay request from charging twice.", C_AMBER, C_SOFT_A),
        ], None),
    ]),
    (8, "Interview Q&A & Quick Recall", "Pause, answer out loud, then reveal the senior answer.", C_INDIGO, [
        ("Pause & Guess: The Hospital Trap", [
            ("Setup", "At least 1 doctor must stay on call. Both Alice and Bob see count = 2 under REPEATABLE READ.", C_AMBER, C_SOFT_A),
            ("Question", "Both mark themselves off call on different rows. Both commit! What bug is this?", C_INDIGO, C_SOFT_I),
        ], None),
        ("Answer: Write Skew!", [
            ("Why It Happened", "Snapshot Isolation checks write-write clashes on the SAME row, not different rows.", C_RED, C_SOFT_R),
            ("The Fix", "Use SERIALIZABLE (SSI) or lock a shared parent shift row.", C_GREEN, C_SOFT_G),
        ], None),
        ("Rapid-Fire Recall", [
            ("Non-repeatable vs Phantom?", "Existing row changed vs. NEW matching row appeared.", C_TEAL, C_SOFT_T),
            ("Postgres READ UNCOMMITTED?", "Upgraded to READ COMMITTED — dirty reads never happen.", C_INDIGO, C_SOFT_I),
        ], None),
    ]),
    (9, "References", "Official standards, engine docs, and foundational papers.", C_SLATE, [
        ("Primary Sources Used", [
            ("Standards & Docs", "[1] ISO/IEC 9075 (SQL-92)\n[2] PostgreSQL 17 Docs §13.1–13.2\n[5] MySQL 8.4 InnoDB Model", C_SLATE, C_CARD),
            ("Classic Papers & Books", "[3] Jim Gray (1981)\n[4] Härder & Reuter (1983)\n[6] Kleppmann, DDIA Ch. 7 (2017)", C_INDIGO, C_SOFT_I),
        ], None),
    ]),
]


def build_and_upload():
    import time
    DECK_OUT.mkdir(parents=True, exist_ok=True)
    links = {}
    if LINKS_JSON.exists():
        old = json.loads(LINKS_JSON.read_text(encoding="utf-8"))
        for k, v in old.items():
            if len(v.get("id", "")) > 30 and "PerMinute" not in v.get("id", ""):
                links[k] = v

    for sec_num, title, subtitle, accent, steps in DECKS:
        if str(sec_num) in links:
            print(f"  [SKIP {sec_num}/9] Already uploaded -> {links[str(sec_num)]['id']}", flush=True)
            continue
        prs = Presentation()
        prs.slide_width = SLIDE_W
        prs.slide_height = SLIDE_H
        add_cover(prs, sec_num, title, subtitle, accent)
        for i, (heading, cards, png) in enumerate(steps, 1):
            add_step_slide(prs, sec_num, title, i, len(steps), heading, cards, png, accent)

        fname = f"{PREFIX} - {sec_num:02d} {title}.pptx".replace("&", "and").replace("/", "-")
        fpath = DECK_OUT / fname
        prs.save(str(fpath))

        pres_id = None
        for attempt in range(5):
            res = subprocess.run(
                f'gdrive mutate upload "{fpath}" --parent {SLIDES_FOLDER_ID} --mime-type "application/vnd.google-apps.presentation"',
                shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace"
            )
            out = res.stdout + res.stderr
            if res.returncode == 0:
                m = re.search(r"ID:\s*([A-Za-z0-9_-]{25,})", out)
                if m:
                    pres_id = m.group(1)
                    break
            if "429" in out or "rateLimit" in out or "Quota" in out:
                wait = 20 * (attempt + 1)
                print(f"  [RETRY {sec_num}/9] Rate limit, waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            raise RuntimeError(f"Upload failed for {fname}:\n{out}")
        if not pres_id:
            raise RuntimeError(f"Could not upload {fname} after retries")
        present_url = f"https://docs.google.com/presentation/d/{pres_id}/present"
        links[str(sec_num)] = {"title": title, "id": pres_id, "url": present_url, "slides": len(steps) + 1}
        LINKS_JSON.write_text(json.dumps(links, indent=2), encoding="utf-8")
        print(f"  [UPLOADED {sec_num}/9] {title} ({len(steps)+1} slides) -> {pres_id}", flush=True)
        time.sleep(6)

    print(f"[DONE] Saved {len(links)}/9 deck links to {LINKS_JSON}")


if __name__ == "__main__":
    build_and_upload()
