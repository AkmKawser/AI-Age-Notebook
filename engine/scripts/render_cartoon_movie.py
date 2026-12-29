"""Rule 152 Reusable Cartoon Movie Engine (Tier 3 Playwright Layered Vector Scenes, 2560x1440).

Generates a complete 10-scene beginner-friendly pure cartoon movie (S1..S10) starring
consistent characters holding real-life devices:
  - Alex (blue hoodie, round glasses, silver laptop)
  - Maya (teal sweater, white headphones, smartphone)
  - Topic-specific cartoon helpers (Server, Router, Lock Guard, Queue Bot, Messenger Bird, Shield)

Can be called from any deck builder to turn a Rule 151 note spec JSON into 10 custom
16:9 cartoon movie PNGs ready for Master Storyboard Slides 27-36.

Usage:
    python engine/scripts/render_cartoon_movie.py <spec.json> <out_dir>
"""
from __future__ import annotations
import html as _html
import json
import pathlib
import re
import sys
from playwright.sync_api import sync_playwright


def _clean(s: str, max_len: int = 86) -> str:
    s = re.sub(r"\[Source:[^\]]+\]", "", str(s or ""))
    s = re.sub(r"\[\d+\]", "", s)
    s = s.replace("**", "").replace("`", "").replace("*", "")
    s = re.sub(r"\s*\([^()]{35,}\)", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > max_len:
        s = s[: max_len - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return _html.escape(s, quote=False)


def _short_title(title: str) -> str:
    t = re.sub(r"^\d+\.\d+\s+", "", title).split("(")[0].strip()
    return _clean(t, 44)


DEFS = """
<defs>
  <linearGradient id="skyDay" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#38BDF8"/><stop offset="58%" stop-color="#BAE6FD"/><stop offset="100%" stop-color="#FEF3C7"/>
  </linearGradient>
  <linearGradient id="skyWarm" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#FDE68A"/><stop offset="55%" stop-color="#FED7AA"/><stop offset="100%" stop-color="#FEF9C3"/>
  </linearGradient>
  <linearGradient id="skyCool" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#1E1B4B"/><stop offset="60%" stop-color="#3730A3"/><stop offset="100%" stop-color="#818CF8"/>
  </linearGradient>
  <linearGradient id="skyMint" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#0D9488"/><stop offset="60%" stop-color="#5EEAD4"/><stop offset="100%" stop-color="#ECFDF5"/>
  </linearGradient>
  <linearGradient id="grass" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#4ADE80"/><stop offset="100%" stop-color="#16A34A"/>
  </linearGradient>
  <filter id="sh" x="-15%" y="-15%" width="130%" height="130%">
    <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#0F172A" flood-opacity="0.18"/>
  </filter>
  <style>
    .f { font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Arial, sans-serif; }
    .sub { font-size: 21px; font-weight: 800; fill: #FFFFFF; }
    .hdr { font-size: 24px; font-weight: 800; fill: #FFFFFF; }
    .ttl { font-size: 23px; font-weight: 800; fill: #0F172A; }
    .bd  { font-size: 18px; font-weight: 700; fill: #334155; }
    .sm  { font-size: 16px; font-weight: 700; fill: #475569; }
    .w   { font-size: 19px; font-weight: 800; fill: #FFFFFF; }
    .tag { font-size: 15px; font-weight: 800; fill: #FFFFFF; letter-spacing: 0.5px; }
  </style>
</defs>
"""


def alex(x: int, y: int, s: float = 1.0, wave: bool = False, mood: str = "happy") -> str:
    mouth = "M-12 31 Q0 42 12 31" if mood == "happy" else ("M-10 35 Q0 28 10 35" if mood == "worried" else "M-10 33 L10 33")
    arm = (
        '<path d="M46 78 Q88 38 104 24" stroke="#2563EB" stroke-width="19" stroke-linecap="round" fill="none"/>'
        '<circle cx="106" cy="22" r="10.5" fill="#F6C89F" stroke="#1E293B" stroke-width="2.5"/>'
    ) if wave else ""
    return f"""<g transform="translate({x},{y}) scale({s})" filter="url(#sh)">
      <path d="M-48 158 Q-48 62 0 56 Q48 62 48 158 Z" fill="#2563EB" stroke="#1E293B" stroke-width="3.5"/>
      <path d="M-16 60 L0 92 L16 60" fill="#1D4ED8" stroke="#1E293B" stroke-width="2.5"/>
      <rect x="-12" y="42" width="24" height="22" rx="7" fill="#F6C89F" stroke="#1E293B" stroke-width="2.5"/>
      <circle cx="0" cy="12" r="40" fill="#F6C89F" stroke="#1E293B" stroke-width="3.5"/>
      <path d="M-40 12 Q-42 -36 0 -38 Q42 -36 40 12 Q32 -16 0 -18 Q-30 -16 -40 12 Z" fill="#78350F" stroke="#1E293B" stroke-width="3"/>
      <circle cx="-15" cy="12" r="12" fill="#E0F2FE" fill-opacity="0.45" stroke="#1E293B" stroke-width="3.5"/>
      <circle cx="15" cy="12" r="12" fill="#E0F2FE" fill-opacity="0.45" stroke="#1E293B" stroke-width="3.5"/>
      <line x1="-3" y1="12" x2="3" y2="12" stroke="#1E293B" stroke-width="3.5"/>
      <circle cx="-14" cy="12" r="4" fill="#0F172A"/><circle cx="16" cy="12" r="4" fill="#0F172A"/>
      <path d="{mouth}" fill="none" stroke="#1E293B" stroke-width="3" stroke-linecap="round"/>
      {arm}
      <g transform="translate(14,76)">
        <rect width="92" height="56" rx="6" fill="#CBD5E1" stroke="#334155" stroke-width="3"/>
        <rect x="6" y="6" width="80" height="44" rx="4" fill="#38BDF8"/>
        <circle cx="46" cy="4" r="2.8" fill="#22C55E"/>
        <rect x="-12" y="54" width="116" height="10" rx="5" fill="#94A3B8" stroke="#334155" stroke-width="2.5"/>
      </g>
    </g>"""


def maya(x: int, y: int, s: float = 1.0, wave: bool = False, mood: str = "happy") -> str:
    mouth = "M-12 29 Q0 40 12 29" if mood == "happy" else ("M-10 34 Q0 27 10 34" if mood == "worried" else "M-10 32 L10 32")
    arm = (
        '<path d="M-44 82 Q-82 40 -100 28" stroke="#0D9488" stroke-width="19" stroke-linecap="round" fill="none"/>'
        '<circle cx="-102" cy="26" r="10.5" fill="#C68652" stroke="#1E293B" stroke-width="2.5"/>'
    ) if wave else ""
    return f"""<g transform="translate({x},{y}) scale({s})" filter="url(#sh)">
      <circle cx="-30" cy="-6" r="22" fill="#3B1D0E" stroke="#1E293B" stroke-width="2.5"/>
      <circle cx="30" cy="-6" r="22" fill="#3B1D0E" stroke="#1E293B" stroke-width="2.5"/>
      <circle cx="0" cy="-32" r="26" fill="#3B1D0E" stroke="#1E293B" stroke-width="2.5"/>
      <path d="M-46 158 Q-46 62 0 56 Q46 62 46 158 Z" fill="#0D9488" stroke="#1E293B" stroke-width="3.5"/>
      <rect x="-11" y="42" width="22" height="22" rx="7" fill="#C68652" stroke="#1E293B" stroke-width="2.5"/>
      <circle cx="0" cy="12" r="38" fill="#C68652" stroke="#1E293B" stroke-width="3.5"/>
      <path d="M-40 10 Q-42 -36 0 -36 Q42 -36 40 10" fill="none" stroke="#F8FAFC" stroke-width="9" stroke-linecap="round"/>
      <rect x="-48" y="0" width="16" height="28" rx="8" fill="#F8FAFC" stroke="#334155" stroke-width="2.5"/>
      <rect x="32" y="0" width="16" height="28" rx="8" fill="#F8FAFC" stroke="#334155" stroke-width="2.5"/>
      <circle cx="-13" cy="12" r="4.5" fill="#0F172A"/><circle cx="13" cy="12" r="4.5" fill="#0F172A"/>
      <path d="{mouth}" fill="none" stroke="#1E293B" stroke-width="3" stroke-linecap="round"/>
      {arm}
      <g transform="translate(-80,70)">
        <rect width="44" height="72" rx="9" fill="#0F172A" stroke="#334155" stroke-width="3"/>
        <rect x="4" y="6" width="36" height="56" rx="5" fill="#38BDF8"/>
        <circle cx="22" cy="66" r="2.8" fill="#CBD5E1"/>
      </g>
    </g>"""


def bot(x: int, y: int, label: str, body: str = "#334155", accent: str = "#FDE047", mood: str = "happy") -> str:
    mouth = "M-14 6 Q0 18 14 6" if mood == "happy" else ("M-14 14 Q0 4 14 14" if mood == "worried" else "M-12 10 L12 10")
    return f"""<g transform="translate({x},{y})" filter="url(#sh)">
      <line x1="0" y1="-58" x2="0" y2="-34" stroke="#0F172A" stroke-width="5"/>
      <circle cx="0" cy="-64" r="9" fill="{accent}" stroke="#0F172A" stroke-width="3"/>
      <rect x="-70" y="-36" width="140" height="106" rx="22" fill="{body}" stroke="#0F172A" stroke-width="4"/>
      <rect x="-48" y="-16" width="96" height="44" rx="12" fill="#E0F2FE"/>
      <circle cx="-20" cy="0" r="6" fill="#0F172A"/><circle cx="20" cy="0" r="6" fill="#0F172A"/>
      <path d="{mouth}" fill="none" stroke="#0F172A" stroke-width="3.5" stroke-linecap="round"/>
      <rect x="-66" y="38" width="132" height="24" rx="8" fill="{accent}"/>
      <text x="0" y="55" text-anchor="middle" class="f" style="font-size:12px;font-weight:800;fill:#0F172A;">{_clean(label, 18)}</text>
    </g>"""


def clouds() -> str:
    return """<g fill="#FFFFFF" opacity="0.86">
      <circle cx="170" cy="108" r="32"/><circle cx="205" cy="92" r="38"/><circle cx="242" cy="110" r="28"/><rect x="170" y="108" width="72" height="32" rx="14"/>
      <circle cx="640" cy="84" r="26"/><circle cx="672" cy="70" r="32"/><circle cx="704" cy="86" r="24"/><rect x="640" y="84" width="64" height="26" rx="12"/>
      <circle cx="1050" cy="112" r="34"/><circle cx="1088" cy="96" r="42"/><circle cx="1128" cy="114" r="30"/><rect x="1050" y="112" width="78" height="34" rx="16"/>
    </g>"""


def subtitle(scene_num: int, text: str) -> str:
    return f"""
      <rect x="44" y="642" width="1192" height="58" rx="14" fill="#0F172A" fill-opacity="0.93" stroke="#FDE047" stroke-width="2.5"/>
      <text x="640" y="678" text-anchor="middle" class="f sub" style="font-size:19px;">Scene {scene_num}: {_clean(text, 108)}</text>
    """


def top_ribbon(title: str, badge: str, col: str = "#0F172A") -> str:
    return f"""
      <rect x="34" y="20" width="1212" height="56" rx="12" fill="{col}" fill-opacity="0.92"/>
      <rect x="48" y="32" width="142" height="32" rx="16" fill="#FDE047"/>
      <text x="119" y="54" text-anchor="middle" class="f" style="font-size:15px;font-weight:800;fill:#0F172A;">{_clean(badge, 14)}</text>
      <text x="210" y="56" class="f hdr">{_clean(title, 60)}</text>
    """


def card(x: int, y: int, w: int, h: int, title: str, body: str, stroke: str = "#2563EB", fill: str = "#FFFFFF") -> str:
    t = _clean(title, 34)
    # Word wrap body into <= 3 short lines
    b_raw = _clean(body, 118)
    words = b_raw.split(" ")
    lines, cur = [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 <= max(20, int(w / 10.6)):
            cur = (cur + " " + wd).strip()
        else:
            lines.append(cur); cur = wd
    if cur:
        lines.append(cur)
    lines = lines[:3]
    tspans = "".join(f'<text x="{x+w//2}" y="{y+82+i*24}" text-anchor="middle" class="f bd">{ln}</text>' for i, ln in enumerate(lines))
    return f"""<g filter="url(#sh)">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{fill}" stroke="{stroke}" stroke-width="3.5"/>
      <rect x="{x}" y="{y}" width="{w}" height="46" rx="14" fill="{stroke}"/>
      <text x="{x+w//2}" y="{y+30}" text-anchor="middle" class="f w">{t}</text>
      {tspans}
    </g>"""


def extract_story_beats(spec: dict) -> list[tuple[str, str]]:
    """Derive 10 clean beginner-friendly story beats directly from a Rule 151 note spec."""
    name = _short_title(spec.get("title", "This Topic"))
    secs = spec.get("sections", [])
    topic_txt = ""
    sum_rows = []
    if secs and secs[0].get("blocks"):
        b0 = secs[0]["blocks"][0]
        if b0.get("type") == "topic_summary_card":
            topic_txt = b0.get("topic_text", "")
            sum_rows = b0.get("summary_rows", [])

    def first_prose(sec_idx: int, fallback: str) -> str:
        if sec_idx < len(secs):
            for b in secs[sec_idx].get("blocks", []):
                if b.get("type") == "prose" and not b.get("bold_lead", "").startswith("What Figure"):
                    t = b.get("text", "").split(".")[0]
                    if len(t) > 15:
                        return t + "."
        return fallback

    def first_table_rows(sec_idx: int) -> list[list[str]]:
        if sec_idx < len(secs):
            for b in secs[sec_idx].get("blocks", []):
                if b.get("type") == "table" and b.get("rows"):
                    return b["rows"]
        return []

    s_row = lambda idx, fb: (sum_rows[idx][0], sum_rows[idx][1]) if idx < len(sum_rows) else (f"Part {idx+1}", fb)
    t_fail = first_table_rows(5)
    t_trade = first_table_rows(6)

    p2_txt = first_prose(1, f"Think of {name} as an everyday team working together smoothly.")
    p3_txt = first_prose(2, f"Step by step, {name} solves one bottleneck at a time.")
    p4_txt = first_prose(3, f"Inside the engine, every piece checks labels and moves data cleanly.")
    p5_txt = first_prose(4, f"Watch Alex and Maya run a live real-world test on their devices.")
    p6_txt = (t_fail[0][0] + ": " + t_fail[0][1]) if t_fail and len(t_fail[0]) >= 2 else first_prose(5, "Watch out for production surprises and slow stalls!")
    p7_txt = (t_trade[0][0] + " — " + t_trade[0][1]) if t_trade and len(t_trade[0]) >= 2 else first_prose(6, f"Choose {name} when its strengths match your real workload.")

    beats = [
        (f"Meet {name}", topic_txt or f"Alex and Maya explore why {name} matters for real apps."),
        (s_row(0, f"Why {name} exists and the everyday problem it fixes.")),
        ("The Everyday Mental Model", p2_txt),
        (s_row(1, "Step-by-step buildup from zero to real scale.")),
        ("Building It Step by Step", p3_txt),
        ("Inside the Engine Room", p4_txt),
        ("Live Test on Real Devices", p5_txt),
        ("Watch Out! 3 AM Failure Trap", p6_txt),
        ("Smart Engineering Choice", p7_txt),
        (s_row(3, f"You now know how {name} works end-to-end!")),
    ]
    return beats


def render_10_scenes(spec: dict, out_dir: pathlib.Path, browser=None) -> list[tuple[str, pathlib.Path]]:
    """Render 10 distinct 2560x1440 cartoon movie PNGs for a Rule 151 note spec."""
    out_dir.mkdir(parents=True, exist_ok=True)
    name = _short_title(spec.get("title", "Topic"))
    beats = extract_story_beats(spec)

    def make_svg(i: int, btitle: str, btext: str) -> str:
        n = i + 1
        if n == 1:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyCool)"/>{clouds()}
              <rect x="0" y="505" width="1280" height="215" fill="#1E293B"/>
              {top_ribbon(btitle, "SCENE 1 / 10", "#0F172A")}
              {alex(215, 355, 1.06, wave=True)}{maya(1065, 355, 1.06, wave=True)}
              {bot(640, 290, name, "#4F46E5", "#FDE047")}
              <path d="M325 390 Q460 330 560 315" fill="none" stroke="#38BDF8" stroke-width="7" stroke-dasharray="14,10"/>
              <path d="M720 315 Q820 330 955 390" fill="none" stroke="#4ADE80" stroke-width="7" stroke-dasharray="14,10"/>
              {subtitle(n, btext)}</svg>"""
        elif n == 2:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyDay)"/>{clouds()}
              <rect x="0" y="505" width="1280" height="215" fill="url(#grass)"/>
              {top_ribbon(btitle, "SCENE 2 / 10", "#0F172A")}
              {alex(200, 365, 1.0, wave=False, mood="worried")}
              {card(410, 180, 480, 200, "THE BIG QUESTION", btext, "#2563EB", "#EFF6FF")}
              {maya(1080, 365, 1.0, wave=True)}
              <path d="M300 410 L405 330" stroke="#2563EB" stroke-width="6" stroke-dasharray="10,8"/>
              <path d="M895 330 L1000 410" stroke="#0D9488" stroke-width="6" stroke-dasharray="10,8"/>
              {subtitle(n, btext)}</svg>"""
        elif n == 3:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyWarm)"/>
              <rect x="0" y="505" width="1280" height="215" fill="#D97706" opacity="0.28"/>
              {top_ribbon(btitle, "SCENE 3 / 10", "#78350F")}
              {alex(185, 365, 0.96, wave=True)}
              {card(365, 170, 550, 225, "THINK OF IT LIKE THIS...", btext, "#D97706", "#FFFBEB")}
              {bot(1065, 370, "Helper Bot", "#D97706", "#FEF08A")}
              {subtitle(n, btext)}</svg>"""
        elif n == 4:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyMint)"/>{clouds()}
              <rect x="0" y="505" width="1280" height="215" fill="#0F766E" opacity="0.35"/>
              {top_ribbon(btitle, "SCENE 4 / 10", "#115E59")}
              {bot(235, 360, "Start", "#0D9488", "#CCFBF1")}
              {card(410, 175, 460, 210, "STEP 1: FOUNDATION", btext, "#0D9488", "#FFFFFF")}
              {maya(1065, 365, 1.0, wave=True)}
              <line x1="315" y1="360" x2="405" y2="310" stroke="#0F766E" stroke-width="7"/>
              <line x1="875" y1="310" x2="975" y2="380" stroke="#0F766E" stroke-width="7"/>
              {subtitle(n, btext)}</svg>"""
        elif n == 5:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyDay)"/>{clouds()}
              <rect x="0" y="505" width="1280" height="215" fill="url(#grass)"/>
              {top_ribbon(btitle, "SCENE 5 / 10", "#1E3A8A")}
              {card(90, 180, 330, 195, "1 · SEND", "Alex starts the request on his laptop.", "#2563EB", "#EFF6FF")}
              {card(475, 145, 330, 195, "2 · WORK", btext, "#4F46E5", "#EEF2FF")}
              {card(860, 180, 330, 195, "3 · DELIVER", "Maya gets the result cleanly on her phone.", "#059669", "#ECFDF5")}
              <path d="M425 260 L470 250" stroke="#0F172A" stroke-width="6"/>
              <path d="M810 250 L855 260" stroke="#0F172A" stroke-width="6"/>
              {alex(255, 425, 0.78)}{maya(1025, 425, 0.78)}
              {subtitle(n, btext)}</svg>"""
        elif n == 6:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyCool)"/>
              <rect x="0" y="505" width="1280" height="215" fill="#0F172A"/>
              {top_ribbon(btitle, "SCENE 6 / 10", "#312E81")}
              {bot(250, 355, "Input", "#2563EB", "#93C5FD")}
              {bot(640, 290, "Engine", "#7C3AED", "#FDE047")}
              {bot(1030, 355, "Output", "#059669", "#6EE7B7")}
              <path d="M325 350 L562 300" stroke="#38BDF8" stroke-width="8"/>
              <path d="M718 300 L955 350" stroke="#4ADE80" stroke-width="8"/>
              {card(365, 415, 550, 170, "INSIDE THE MACHINE", btext, "#7C3AED", "#F5F3FF")}
              {subtitle(n, btext)}</svg>"""
        elif n == 7:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyDay)"/>{clouds()}
              <rect x="0" y="505" width="1280" height="215" fill="url(#grass)"/>
              {top_ribbon(btitle, "SCENE 7 / 10", "#065F46")}
              {alex(215, 360, 1.0, wave=True)}
              {maya(1065, 360, 1.0, wave=True)}
              <line x1="330" y1="435" x2="950" y2="435" stroke="#059669" stroke-width="20" stroke-linecap="round"/>
              <line x1="330" y1="435" x2="950" y2="435" stroke="#DCFCE7" stroke-width="6" stroke-dasharray="18,14"/>
              {card(410, 150, 460, 200, "LIVE REAL-WORLD DEMO", btext, "#059669", "#ECFDF5")}
              {subtitle(n, btext)}</svg>"""
        elif n == 8:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="#FEF2F2"/>
              <rect x="0" y="505" width="1280" height="215" fill="#FCA5A5" opacity="0.45"/>
              {top_ribbon(btitle, "SCENE 8 / 10", "#991B1B")}
              {alex(195, 365, 0.96, mood="worried")}
              {bot(640, 285, "ALERT!", "#DC2626", "#FEF08A", mood="worried")}
              {card(365, 405, 550, 175, "3 AM FAILURE TRAP", btext, "#DC2626", "#FFFFFF")}
              {maya(1085, 365, 0.96, mood="worried")}
              {subtitle(n, btext)}</svg>"""
        elif n == 9:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect x="0" y="0" width="640" height="720" fill="#FEF2F2"/>
              <rect x="640" y="0" width="640" height="720" fill="#ECFDF5"/>
              <line x1="640" y1="0" x2="640" y2="720" stroke="#94A3B8" stroke-width="4"/>
              {top_ribbon(btitle, "SCENE 9 / 10", "#0F172A")}
              {card(70, 150, 500, 210, "✗  WATCH OUT FOR", "Skipping this trade-off causes slowdowns or bugs under real load.", "#DC2626", "#FFFFFF")}
              {card(710, 150, 500, 210, "✓  SMART CHOICE", btext, "#059669", "#FFFFFF")}
              {alex(290, 440, 0.80, mood="worried")}{maya(980, 440, 0.80, wave=True)}
              {subtitle(n, btext)}</svg>"""
        else:
            return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">{DEFS}
              <rect width="1280" height="720" fill="url(#skyCool)"/>
              <rect x="0" y="505" width="1280" height="215" fill="#065F46"/>
              {top_ribbon(f"You Mastered {name}!", "SCENE 10 / 10", "#059669")}
              {alex(220, 355, 1.06, wave=True)}{maya(1060, 355, 1.06, wave=True)}
              {card(390, 165, 500, 225, "🎉  HAPPY ENDING", btext, "#F59E0B", "#FFFBEB")}
              {subtitle(n, f"Congrats! You now understand {name} from zero to real engineering!")}</svg>"""

    results: list[tuple[str, pathlib.Path]] = []
    def _run(pw_browser):
        page = pw_browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
        for i, (btitle, btext) in enumerate(beats):
            out = out_dir / f"scene_{i+1:02d}.png"
            svg = make_svg(i, btitle, btext)
            page.set_content(f"<!DOCTYPE html><html><body style='margin:0;padding:0;'>{svg}</body></html>")
            page.screenshot(path=str(out))
            results.append((f"Scene {i+1} — {_clean(btitle, 48)}", out))
        page.close()

    if browser is not None:
        _run(browser)
    else:
        with sync_playwright() as p:
            b = p.chromium.launch()
            _run(b)
            b.close()
    return results


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python engine/scripts/render_cartoon_movie.py <spec.json> <out_dir>")
        sys.exit(2)
    spec_data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    res = render_10_scenes(spec_data, pathlib.Path(sys.argv[2]))
    print(f"RENDERED {len(res)} scenes into {sys.argv[2]}")
