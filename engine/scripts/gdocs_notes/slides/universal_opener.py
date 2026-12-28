"""Reusable Universal Opener, Animation Intro & Flipbook Helpers for Google Slides Decks.

NO GIFs inside PowerPoint/Google Slides (Category 1.H rule, 2026-12-27):
Every animation starts with an `"Animation for this concept"` intro slide followed by
one crisp static high-DPI PNG step per slide so pressing Next steps smoothly like a movie.

Provides:
  - add_top_bar(): consistent dark navy header + optional 2x3 mini-compass (topic slides)
  - add_nav_bar(): clickable bottom bar (Prev | Section jump buttons | Note ↗ | Next)
  - add_animation_intro_slide(): standard `"Animation for this concept"` opener slide
  - add_step_strip(): compact static step-dot strip for quick visual reference
  - build_universal_slides(): returns Slides 1..13 (Concept, List, Relation intro + 10 step slides)
"""
from pathlib import Path
from PIL import Image

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
REL_STEPS_DIR = Path(__file__).resolve().parent / "assets" / "relation_steps"

# Shared Palette
C_NAVY   = RGBColor(0x0F, 0x17, 0x2A)
C_MOVE   = RGBColor(0x02, 0x84, 0xC7)  # Blue
C_REST   = RGBColor(0x0F, 0x76, 0x6E)  # Teal
C_DECIDE = RGBColor(0xB4, 0x53, 0x09)  # Amber
C_BUILD  = RGBColor(0x6D, 0x28, 0xD9)  # Purple
C_WATCH  = RGBColor(0xBE, 0x12, 0x3C)  # Rose
C_RUN    = RGBColor(0x33, 0x41, 0x55)  # Slate
C_INDIGO = RGBColor(0x37, 0x30, 0xA3)
C_GREEN  = RGBColor(0x15, 0x80, 0x3D)
C_RED    = RGBColor(0xDC, 0x26, 0x26)
C_TEXT   = RGBColor(0x1E, 0x29, 0x3B)
C_MUTED  = RGBColor(0x47, 0x55, 0x69)
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
C_YELLOW = RGBColor(0xFD, 0xE0, 0x47)
C_BG     = RGBColor(0xF8, 0xFA, 0xFC)
C_DIM_BG = RGBColor(0xF1, 0xF5, 0xF9)
C_DIM_BD = RGBColor(0xCB, 0xD5, 0xE1)

S_MOVE_BG   = RGBColor(0xE0, 0xF2, 0xFE)
S_REST_BG   = RGBColor(0xCC, 0xFB, 0xF1)
S_DECIDE_BG = RGBColor(0xFE, 0xF3, 0xC7)
S_BUILD_BG  = RGBColor(0xF3, 0xE8, 0xFF)
S_RUN_BG    = RGBColor(0xF1, 0xF5, 0xF9)
S_WATCH_BG  = RGBColor(0xFF, 0xE4, 0xE6)
S_RED_BG    = RGBColor(0xFE, 0xE2, 0xE2)
S_GREEN_BG  = RGBColor(0xDC, 0xFC, 0xE7)

RELATION_STEP_TITLES = [
    "Step 1/10 — User Sends HTTP/JSON Request Into MOVE",
    "Step 2/10 — MOVE Forwards Request to DECIDE",
    "Step 3/10 — DECIDE Sends SQL / KV Operation to REST",
    "Step 4/10 — REST Returns OK or Conflict to DECIDE",
    "Step 5/10 — DECIDE Returns Response to MOVE",
    "Step 6/10 — Response Reaches User + Async Events",
    "Step 7/10 — BUILD Ships Code/APIs/Schemas & Deploys to RUN",
    "Step 8/10 — RUN Hosts & Scales MOVE, DECIDE & REST 24×7",
    "Step 9/10 — WATCH Collects Logs, Metrics & Traces",
    "Step 10/10 — Feedback Loop Sends Insights Back to BUILD",
]


def add_top_bar(slide, title, active_pills=(), tag="SCIENCE OF BACKEND", show_compass=False):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.86))
    bar.fill.solid(); bar.fill.fore_color.rgb = C_NAVY; bar.line.fill.background()

    tw = 8.1 if show_compass else 12.4
    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.11), Inches(tw), Inches(0.66))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run(); r0.text = tag; r0.font.size = Pt(10.5); r0.font.bold = True; r0.font.color.rgb = C_YELLOW
    p1 = tf.add_paragraph()
    r1 = p1.add_run(); r1.text = title; r1.font.size = Pt(18.0); r1.font.bold = True; r1.font.color.rgb = C_WHITE

    if show_compass:
        row1 = [("MOVE", C_MOVE), ("REST", C_REST), ("DECIDE", C_DECIDE)]
        row2 = [("BUILD", C_BUILD), ("RUN", C_RUN), ("WATCH", C_WATCH)]
        for ri, row in enumerate((row1, row2)):
            px, py = 9.02, 0.13 + ri * 0.33
            for name, col in row:
                on = name in active_pills
                sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(px), Inches(py), Inches(1.22), Inches(0.28))
                sh.fill.solid(); sh.fill.fore_color.rgb = col if on else RGBColor(0x1E, 0x29, 0x3B)
                sh.line.color.rgb = C_YELLOW if on else RGBColor(0x47, 0x55, 0x69)
                sh.line.width = Pt(1.8 if on else 0.9)
                ptf = sh.text_frame; ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
                pp = ptf.paragraphs[0]; pp.alignment = PP_ALIGN.CENTER
                pr = pp.add_run(); pr.text = f"● {name}" if on else name
                pr.font.size = Pt(8.8); pr.font.bold = True
                pr.font.color.rgb = C_WHITE if on else RGBColor(0x94, 0xA3, 0xB8)
                px += 1.30


def add_nav_bar(slides, current_idx, sections, note_url=None):
    """Clickable bottom navigation bar: Prev | Section Jumps | Note ↗ | Next.

    sections: list of (label, start_slide_idx) tuples. The section whose range contains
              current_idx is highlighted yellow.
    """
    slide = slides[current_idx]
    total = len(slides)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.00), SLIDE_W, Inches(0.50))
    strip.fill.solid(); strip.fill.fore_color.rgb = C_NAVY; strip.line.fill.background()

    def make_btn(x, y, w, h, text, target_idx=None, active=False, disabled=False, accent=None, url=None, fsize=7.6):
        btn = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        btn.fill.solid()
        if active:
            btn.fill.fore_color.rgb = C_YELLOW; btn.line.color.rgb = C_WHITE; btn.line.width = Pt(1.3); fg = C_NAVY
        elif disabled:
            btn.fill.fore_color.rgb = RGBColor(0x1E, 0x29, 0x3B); btn.line.color.rgb = RGBColor(0x33, 0x41, 0x55); btn.line.width = Pt(0.8); fg = RGBColor(0x64, 0x74, 0x8B)
        else:
            btn.fill.fore_color.rgb = accent if accent else RGBColor(0x1E, 0x29, 0x3B)
            btn.line.color.rgb = C_YELLOW if accent else RGBColor(0x64, 0x74, 0x8B)
            btn.line.width = Pt(1.0); fg = C_WHITE

        tf = btn.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = False
        tf.margin_left = Pt(1); tf.margin_right = Pt(1); tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = text; r.font.size = Pt(fsize); r.font.bold = True; r.font.color.rgb = fg

        if not disabled:
            if url:
                btn.click_action.hyperlink.address = url
            elif target_idx is not None:
                btn.click_action.target_slide = slides[target_idx]

    by, bh = 7.08, 0.34
    left_x, left_w = 0.22, 0.72
    make_btn(left_x, by, left_w, bh, "◄ Prev", current_idx - 1 if current_idx > 0 else None, disabled=(current_idx == 0))

    right_next_w = 0.72
    note_w = 0.76 if note_url else 0.0
    note_gap = 0.08 if note_url else 0.0
    next_x = 13.333 - 0.22 - right_next_w
    make_btn(next_x, by, right_next_w, bh, "Next ►", current_idx + 1 if current_idx < total - 1 else None,
             disabled=(current_idx == total - 1), accent=C_MOVE if current_idx < total - 1 else None)
    if note_url:
        make_btn(next_x - note_gap - note_w, by, note_w, bh, "Note ↗", url=note_url, accent=C_REST, fsize=7.9)

    # Determine active section index
    active_sec = 0
    for si, (_, start_i) in enumerate(sections):
        if current_idx >= start_i:
            active_sec = si

    mid_left = left_x + left_w + 0.10
    mid_right = (next_x - note_gap - note_w - 0.10) if note_url else (next_x - 0.10)
    avail = mid_right - mid_left
    gap = 0.06
    bw = (avail - (len(sections) - 1) * gap) / len(sections)
    fsize = 7.3 if len(sections) >= 9 else 8.4
    for si, (label, start_i) in enumerate(sections):
        make_btn(mid_left + si * (bw + gap), by, bw, bh, label, start_i, active=(si == active_sec), fsize=fsize)


def add_step_strip(slide, y, steps, h=0.38):
    total = len(steps)
    margin = 0.45
    gap = 0.10
    sw = (13.333 - 2 * margin - (total - 1) * gap) / total
    for i, (num, text, col, bg) in enumerate(steps):
        x = margin + i * (sw + gap)
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(sw), Inches(h))
        box.fill.solid(); box.fill.fore_color.rgb = bg; box.line.color.rgb = col; box.line.width = Pt(1.2)
        tf = box.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = False
        tf.margin_left = Pt(3); tf.margin_right = Pt(3); tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r1 = p.add_run(); r1.text = f"{num} "; r1.font.size = Pt(8.8); r1.font.bold = True; r1.font.color.rgb = col
        r2 = p.add_run(); r2.text = text; r2.font.size = Pt(8.4); r2.font.bold = True; r2.font.color.rgb = C_TEXT


def _fit_picture(slide, img_path, max_w=12.40, max_h=5.72, top_offset=0.96, band_h=5.90):
    im = Image.open(img_path)
    aspect = im.width / im.height
    if max_w / max_h > aspect:
        h = max_h; w = h * aspect
    else:
        w = max_w; h = w / aspect
    left = (13.333 - w) / 2.0
    top = top_offset + (band_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(w), height=Inches(h))


def add_step_jump_bar(slide, slides, current_idx, intro_idx, items, y=6.48, h=0.38):
    """Clickable per-slide jump bar inside every animation step slide.

    items: list of (label, target_slide_idx, accent_rgb) — one button per slide.
    Prepends an `Intro` button back to the animation's intro slide.
    """
    margin = 0.45
    gap = 0.055
    all_btns = [("⌂ Intro", intro_idx, RGBColor(0x33, 0x41, 0x55))] + list(items)
    n = len(all_btns)
    avail = 13.333 - 2 * margin
    intro_w = 0.88 if n <= 12 else 0.78
    rest_w = (avail - intro_w - (n - 1) * gap) / (n - 1)
    fsize = 7.4 if n >= 15 else (8.4 if n >= 10 else 9.2)

    x = margin
    for bi, (label, target_idx, col) in enumerate(all_btns):
        bw = intro_w if bi == 0 else rest_w
        is_cur = (target_idx == current_idx)
        btn = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(bw), Inches(h))
        btn.fill.solid()
        if is_cur:
            btn.fill.fore_color.rgb = C_YELLOW
            btn.line.color.rgb = C_NAVY
            btn.line.width = Pt(2.0)
            fg = C_NAVY
        else:
            btn.fill.fore_color.rgb = col
            btn.line.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            btn.line.width = Pt(0.9)
            fg = C_WHITE

        tf = btn.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.word_wrap = False
        tf.margin_left = Pt(1); tf.margin_right = Pt(1); tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = label
        r.font.size = Pt(fsize); r.font.bold = True; r.font.color.rgb = fg

        if not is_cur:
            btn.click_action.target_slide = slides[target_idx]
        x += bw + gap


def add_intro_jump_buttons(intro_slide, slides, rows, y_start=3.66, row_h=0.52, row_gap=0.14):
    """Render clickable per-slide jump buttons inside an `"Animation for this concept"` card.

    rows: list of (row_label_or_None, row_color_rgb, [(btn_label, target_slide_idx), ...])
    """
    card_x, card_w = 1.15, 11.03
    pad_x = 0.28
    lbl_w = 1.85 if any(r[0] for r in rows) else 0.0
    gap = 0.12

    y = y_start
    for row_lbl, col, btns in rows:
        x = card_x + pad_x
        if row_lbl:
            lt = intro_slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(lbl_w - 0.12), Inches(row_h))
            lt.fill.solid(); lt.fill.fore_color.rgb = col; lt.line.fill.background()
            ltf = lt.text_frame; ltf.vertical_anchor = MSO_ANCHOR.MIDDLE; ltf.word_wrap = False
            lp = ltf.paragraphs[0]; lp.alignment = PP_ALIGN.CENTER
            lr = lp.add_run(); lr.text = row_lbl; lr.font.size = Pt(9.6); lr.font.bold = True; lr.font.color.rgb = C_WHITE
            x += lbl_w

        avail = card_w - 2 * pad_x - lbl_w
        bw = (avail - (len(btns) - 1) * gap) / len(btns)
        fsize = 9.0 if len(btns) <= 4 else (8.2 if len(btns) == 5 else 7.6)
        for label, target_idx in btns:
            b = intro_slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(bw), Inches(row_h))
            b.fill.solid(); b.fill.fore_color.rgb = RGBColor(0x0F, 0x17, 0x2A)
            b.line.color.rgb = col; b.line.width = Pt(1.8)
            btf = b.text_frame; btf.vertical_anchor = MSO_ANCHOR.MIDDLE; btf.word_wrap = False
            btf.margin_left = Pt(2); btf.margin_right = Pt(2)
            bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
            br = bp.add_run(); br.text = f"▸ {label}"
            br.font.size = Pt(fsize); br.font.bold = True; br.font.color.rgb = C_WHITE
            b.click_action.target_slide = slides[target_idx]
            x += bw + gap
        y += row_h + row_gap


def add_animation_intro_slide(prs, subtitle, step_count, slide_num, total_slides, active_pills=(), show_compass=False):
    """Standard opener slide placed before EVERY step-by-step animation sequence.

    Leaves the lower half of the card open for clickable per-slide jump buttons
    wired via add_intro_jump_buttons() once the target slides are created.
    """
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid(); s.background.fill.fore_color.rgb = C_NAVY
    add_top_bar(s, "Animation for this concept", active_pills,
                f"SLIDE {slide_num} OF {total_slides}  ·  STEP-BY-STEP ANIMATION INTRO", show_compass=show_compass)

    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.15), Inches(1.18), Inches(11.03), Inches(5.46))
    card.fill.solid(); card.fill.fore_color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    card.line.color.rgb = C_YELLOW; card.line.width = Pt(2.6)

    tb = s.shapes.add_textbox(Inches(1.45), Inches(1.42), Inches(10.43), Inches(1.88))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p0 = tf.paragraphs[0]; p0.alignment = PP_ALIGN.CENTER; p0.space_after = Pt(10)
    r0 = p0.add_run(); r0.text = "▶  Animation for this concept"
    r0.font.size = Pt(31); r0.font.bold = True; r0.font.color.rgb = C_YELLOW

    p1 = tf.add_paragraph(); p1.alignment = PP_ALIGN.CENTER; p1.space_after = Pt(10)
    r1 = p1.add_run(); r1.text = subtitle
    r1.font.size = Pt(17.5); r1.font.bold = True; r1.font.color.rgb = C_WHITE

    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = f"{step_count} crisp slides  ·  no fast GIFs  ·  click ANY button below to jump straight to that step, or press Next ►"
    r2.font.size = Pt(12.2); r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    div = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.55), Inches(3.38), Inches(10.23), Inches(0.025))
    div.fill.solid(); div.fill.fore_color.rgb = RGBColor(0x47, 0x55, 0x69); div.line.fill.background()

    return s


def build_universal_slides(prs, total_slides=25, topic_name="this topic"):
    """Return neutral Slides 1–13: Concept, Exhaustive List, Relation intro + 10 step slides."""
    slides = []

    # ── SLIDE 1: BASIC BACKEND CONCEPT ──
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    s1.background.fill.solid(); s1.background.fill.fore_color.rgb = C_BG
    add_top_bar(s1, "The One Big Idea: What Every Backend Actually Does",
                (), f"SLIDE 1 OF {total_slides}  ·  THE SCIENCE OF BACKEND (BASIC CONCEPT)", show_compass=False)

    hero = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.45), Inches(1.06), Inches(12.43), Inches(0.92))
    hero.fill.solid(); hero.fill.fore_color.rgb = C_WHITE; hero.line.color.rgb = C_INDIGO; hero.line.width = Pt(2.0)
    htf = hero.text_frame; htf.word_wrap = True; htf.vertical_anchor = MSO_ANCHOR.MIDDLE
    hp0 = htf.paragraphs[0]; hp0.alignment = PP_ALIGN.CENTER; hp0.space_after = Pt(4)
    hr0 = hp0.add_run(); hr0.text = "A backend does 3 jobs with DATA  —  supported by 3 jobs that keep the SYSTEM alive."
    hr0.font.size = Pt(16.5); hr0.font.bold = True; hr0.font.color.rgb = C_NAVY
    hp1 = htf.add_paragraph(); hp1.alignment = PP_ALIGN.CENTER
    hr1 = hp1.add_run(); hr1.text = "Think of one phone tap:  the message travels (MOVE), rules check it (DECIDE), data saves (REST)  —  while engineers BUILD, RUN & WATCH it 24/7."
    hr1.font.size = Pt(11.5); hr1.font.color.rgb = C_MUTED

    def simple_box(cx, cy, cw, ch, name, question, analogy, examples, col, soft):
        sh = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(cy), Inches(cw), Inches(ch))
        sh.fill.solid(); sh.fill.fore_color.rgb = soft; sh.line.color.rgb = col; sh.line.width = Pt(2.2)
        bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(cy), Inches(cw), Inches(0.48))
        bar.fill.solid(); bar.fill.fore_color.rgb = col; bar.line.fill.background()
        btf = bar.text_frame; btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run(); br.text = name; br.font.size = Pt(14); br.font.bold = True; br.font.color.rgb = C_WHITE
        tb = s1.shapes.add_textbox(Inches(cx + 0.16), Inches(cy + 0.58), Inches(cw - 0.32), Inches(ch - 0.66))
        tf = tb.text_frame; tf.word_wrap = True
        p0 = tf.paragraphs[0]; p0.alignment = PP_ALIGN.CENTER; p0.space_after = Pt(6)
        r0 = p0.add_run(); r0.text = question; r0.font.size = Pt(12); r0.font.bold = True; r0.font.color.rgb = C_NAVY
        p1 = tf.add_paragraph(); p1.alignment = PP_ALIGN.CENTER; p1.space_after = Pt(8)
        r1 = p1.add_run(); r1.text = analogy; r1.font.size = Pt(10.2); r1.font.italic = True; r1.font.color.rgb = C_MUTED
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = examples; r2.font.size = Pt(9.8); r2.font.color.rgb = C_TEXT

    l1 = s1.shapes.add_textbox(Inches(0.45), Inches(2.14), Inches(12.43), Inches(0.28))
    lr1 = l1.text_frame.paragraphs[0].add_run()
    lr1.text = "ROW 1 — DATA   (What happens to every single request in milliseconds)"
    lr1.font.size = Pt(10.5); lr1.font.bold = True; lr1.font.color.rgb = C_MOVE

    cw, gap = 3.96, 0.275
    for i, item in enumerate([
        ("1 · MOVE", "How does data travel?", "“The letter travelling from your home to the bank.”", "HTTP · DNS · CDN · Load Balancer · Queues · Kafka", C_MOVE, S_MOVE_BG),
        ("2 · REST", "Where does data stay?", "“The filing cabinet & vault that remembers forever.”", "Databases · Indexes · Cache · Files · WAL · Backups", C_REST, S_REST_BG),
        ("3 · DECIDE", "What should happen?", "“The clerk checking rules before saying YES or NO.”", "Auth · Rate Limits · Validation · Locks · Isolation", C_DECIDE, S_DECIDE_BG),
    ]):
        simple_box(0.45 + i * (cw + gap), 2.46, cw, 1.88, *item)

    l2 = s1.shapes.add_textbox(Inches(0.45), Inches(4.48), Inches(12.43), Inches(0.28))
    lr2 = l2.text_frame.paragraphs[0].add_run()
    lr2.text = "ROW 2 — SYSTEM   (What engineers do around all three jobs above to keep them alive)"
    lr2.font.size = Pt(10.5); lr2.font.bold = True; lr2.font.color.rgb = C_BUILD

    for i, item in enumerate([
        ("4 · BUILD", "How do we make & ship it?", "“The architects, builders & inspectors.”", "Design · Code · APIs · CI/CD · Terraform · Testing", C_BUILD, S_BUILD_BG),
        ("5 · RUN", "What executes it live?", "“The electricity, building & floor space.”", "OS · Processes · Threads · Docker · K8s · Cloud", C_RUN, S_RUN_BG),
        ("6 · WATCH", "How do we know it's OK?", "“The CCTV cameras, gauges & fire alarms.”", "Logs · Metrics · Traces · SLOs · Alerts · Cost", C_WATCH, S_WATCH_BG),
    ]):
        simple_box(0.45 + i * (cw + gap), 4.80, cw, 1.88, *item)

    hint = s1.shapes.add_textbox(Inches(0.45), Inches(6.72), Inches(12.43), Inches(0.24))
    hp = hint.text_frame.paragraphs[0]; hp.alignment = PP_ALIGN.CENTER
    hr = hp.add_run(); hr.text = f"Next → Slide 2: Exhaustive List  ·  Slide 3: Relation Animation (Next → Next)  ·  Then: {topic_name}"
    hr.font.size = Pt(9.5); hr.font.italic = True; hr.font.color.rgb = C_MUTED
    slides.append(s1)

    # ── SLIDE 2: EXHAUSTIVE LIST (Neutral + Bold Colored Sub-Category Labels) ──
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    s2.background.fill.solid(); s2.background.fill.fore_color.rgb = C_BG
    add_top_bar(s2, "Exhaustive List — Complete 2×3 Backend Topic Map",
                (), f"SLIDE 2 OF {total_slides}  ·  EXHAUSTIVE LIST (ALL 314 TOPICS)", show_compass=False)

    def draw_card(cx, cy, cw, ch, head, sub, col, soft, pairs):
        card = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(cx), Inches(cy), Inches(cw), Inches(ch))
        card.fill.solid(); card.fill.fore_color.rgb = soft; card.line.color.rgb = col; card.line.width = Pt(2.0)
        hdr = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(cx), Inches(cy), Inches(cw), Inches(0.45))
        hdr.fill.solid(); hdr.fill.fore_color.rgb = col; hdr.line.fill.background()
        htf = hdr.text_frame; htf.word_wrap = True; htf.vertical_anchor = MSO_ANCHOR.MIDDLE
        hp0 = htf.paragraphs[0]; hp0.alignment = PP_ALIGN.CENTER
        hr0 = hp0.add_run(); hr0.text = f"{head}  —  {sub}"; hr0.font.size = Pt(10.5); hr0.font.bold = True; hr0.font.color.rgb = C_WHITE
        btb = s2.shapes.add_textbox(Inches(cx + 0.13), Inches(cy + 0.51), Inches(cw - 0.26), Inches(ch - 0.56))
        btf = btb.text_frame; btf.word_wrap = True
        for i, (label, items) in enumerate(pairs):
            p = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
            p.space_after = Pt(4.5); p.line_spacing = 1.13
            rl = p.add_run(); rl.text = f"▸ {label}: "; rl.font.size = Pt(8.7); rl.font.bold = True; rl.font.color.rgb = col
            ri = p.add_run(); ri.text = items; ri.font.size = Pt(8.6); ri.font.color.rgb = C_TEXT

    ll1 = s2.shapes.add_textbox(Inches(0.45), Inches(0.95), Inches(12.43), Inches(0.25))
    lr1b = ll1.text_frame.paragraphs[0].add_run(); lr1b.text = "ROW 1 — DATA   (What the system does inside every request)"
    lr1b.font.size = Pt(9.8); lr1b.font.bold = True; lr1b.font.color.rgb = C_MOVE

    cw2, gap2 = 4.02, 0.185
    for i, item in enumerate([
        ("MOVE", "How Data Travels", C_MOVE, S_MOVE_BG, [
            ("Physical & Net", "Cables, fiber, Wi-Fi, NIC, switches, routers, OSI/TCP-IP, IP, CIDR, NAT, ARP, BGP/OSPF"),
            ("Transport", "TCP, UDP, QUIC, TLS/mTLS, VPN, SSH, multiplexing, conn pooling, checksums"),
            ("Entry", "DNS, Anycast, CDN, proxy, L4/L7 Load Balancer, API Gateway, Service Discovery, Sidecar"),
            ("APIs & Async", "HTTP/REST, GraphQL, gRPC, Polling, SSE, WebSockets, Queues, Pub/Sub, Kafka, CDC, Gossip"),
            ("Wire Format", "JSON, Protobuf, Avro, Thrift, gzip/Brotli/zstd, chunking & pagination"),
        ]),
        ("REST", "Where Data Stays & Is Found", C_REST, S_REST_BG, [
            ("Hardware & OS", "RAM, SSD/HDD, virtual memory, page cache, zero-copy I/O, filesystems, 8 KB pages"),
            ("SQL & TX", "Postgres, MySQL InnoDB, schema, 1NF–5NF, row vs column, ACID durability, MVCC, VACUUM"),
            ("Logs & Repl", "WAL, Redo/Undo, checkpoints, ARIES, leader/multi-leader/leaderless, quorums"),
            ("Indexes & DS", "B-Tree, B+Tree, LSM-Tree, Hash, inverted index, Bloom Filter, HLL, CMS, CRDTs"),
            ("NoSQL & Files", "KV, Mongo, Cassandra, Graph, Spanner, OLAP, Redis, S3/GFS, sharding, DLQ"),
        ]),
        ("DECIDE", "What Rules Judge & Coordinate", C_DECIDE, S_DECIDE_BG, [
            ("Abuse Control", "Rate limiting (bucket/window), WAF, DDoS, firewalls, quotas, backpressure"),
            ("Validation", "Input/schema validation, API contracts, idempotency, dedup, 400/401/403/409/429"),
            ("Auth & Sec", "OAuth2, OIDC, JWT, Passkeys, Kerberos, RBAC, ABAC, ACL, Zero Trust, KMS"),
            ("Concurrency", "CHECK/FK, isolation levels, 2PL locks, optimistic version, deadlock, Redlock/etcd/Chubby"),
            ("Consensus", "CAP/PACELC, Paxos/Raft, 2PC, Saga, circuit breaker, retry+jitter, query optimizer"),
        ]),
    ]):
        draw_card(0.45 + i * (cw2 + gap2), 1.24, cw2, 2.74, *item)

    ll2 = s2.shapes.add_textbox(Inches(0.45), Inches(4.12), Inches(12.43), Inches(0.25))
    lr2b = ll2.text_frame.paragraphs[0].add_run(); lr2b.text = "ROW 2 — SYSTEM   (What engineers do around all three jobs above: build it, run it, watch it)"
    lr2b.font.size = Pt(9.8); lr2b.font.bold = True; lr2b.font.color.rgb = C_BUILD

    for i, item in enumerate([
        ("BUILD", "Plan, Code, Test & Ship", C_BUILD, S_BUILD_BG, [
            ("Design", "FR/NFR, SLA targets, architecture patterns, modeling, Frontend & Design Systems"),
            ("Code", "Backend frameworks, ORMs, migrations, seeding, clean code principles"),
            ("Delivery", "SDLC, Git workflows, CI/CD pipelines, IaC (Terraform), blue/green & canary deploys"),
            ("Testing", "Unit, integration, contract, load/stress, chaos engineering & concurrency race tests"),
        ]),
        ("RUN", "Host & Execute Live", C_RUN, S_RUN_BG, [
            ("OS Runtime", "Kernel, syscalls, processes, threads, context switching, epoll/event loops, pools"),
            ("Containers", "Linux basics, Docker images/namespaces, Kubernetes pods, services & autoscaling"),
            ("Cloud", "VMs, Serverless/FaaS, AWS/GCP/Azure core compute & managed platforms"),
            ("Capacity", "Vertical vs. horizontal scaling, multi-AZ/multi-region hosting, resource pools"),
        ]),
        ("WATCH", "Measure, Alert & Recover", C_WATCH, S_WATCH_BG, [
            ("Three Pillars", "Structured logs, metrics (latency/QPS/errors), distributed tracing (OpenTelemetry)"),
            ("Reliability", "SLI, SLO, SLA, error budgets, on-call playbooks & incident alerting"),
            ("Recovery", "Disaster recovery (RPO/RTO), backups, game days, postmortems"),
            ("Cost & Health", "FinOps/cloud cost tracking, query profiling (pg_stat_statements), capacity planning"),
        ]),
    ]):
        draw_card(0.45 + i * (cw2 + gap2), 4.41, cw2, 2.42, *item)
    slides.append(s2)

    # ── SLIDE 3: ANIMATION INTRO ("Animation for this concept") ──
    slides.append(add_animation_intro_slide(
        prs,
        "How All 6 Pillars Connect — Example for Request–Response Communication Pattern",
        step_count=10,
        slide_num=3,
        total_slides=total_slides,
        active_pills=(),
        show_compass=False,
    ))

    # ── SLIDES 4–13: 10 STATIC STEP-BY-STEP FLIPBOOK SLIDES (NO GIF!) ──
    for step_i, step_title in enumerate(RELATION_STEP_TITLES, 1):
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.background.fill.solid(); sl.background.fill.fore_color.rgb = C_BG
        add_top_bar(sl, step_title, (),
                    f"SLIDE {3 + step_i} OF {total_slides}  ·  EXAMPLE FOR REQUEST–RESPONSE COMMUNICATION PATTERN  ·  STEP {step_i} OF 10",
                    show_compass=False)
        img_path = REL_STEPS_DIR / f"step_{step_i:02d}.png"
        _fit_picture(sl, img_path, max_w=12.40, max_h=5.34, top_offset=0.94, band_h=5.44)
        slides.append(sl)

    # Wire clickable per-slide jump buttons on Slide 3 (intro) & Slides 4–13 (each step)
    rel_short = [
        ("1 · HTTP→MOVE", C_MOVE),
        ("2 · MOVE→DEC", C_MOVE),
        ("3 · DEC→REST", C_DECIDE),
        ("4 · REST→DEC", C_REST),
        ("5 · DEC→MOVE", C_DECIDE),
        ("6 · Response", C_MOVE),
        ("7 · BUILD→RUN", C_BUILD),
        ("8 · RUN 24×7", C_RUN),
        ("9 · WATCH", C_WATCH),
        ("10 · Feedback", C_WATCH),
    ]
    add_intro_jump_buttons(
        slides[2], slides,
        [
            ("STEPS 1–5", C_MOVE, [(rel_short[i][0], 3 + i) for i in range(5)]),
            ("STEPS 6–10", C_BUILD, [(rel_short[i][0], 3 + i) for i in range(5, 10)]),
        ],
        y_start=4.05, row_h=0.66, row_gap=0.22,
    )
    rel_bar_items = [(lbl, 3 + i, col) for i, (lbl, col) in enumerate(rel_short)]
    for i in range(10):
        add_step_jump_bar(slides[3 + i], slides, 3 + i, 2, rel_bar_items, y=6.48, h=0.38)

    return slides
