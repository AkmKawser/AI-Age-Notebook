#!/usr/bin/env python3
"""
Story animation for note 0.4, section 1 (why layers exist). Rule 125.
A summary told in pictures, not a copy of the note's text.
    python n04_s01.py out.pptx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slide_lib import (ACCENT, BG, CENTER, DIM, GOOD, INK, LAYER, LINE, MONO, MUTED,
                       PANEL, TEXT, WARN, Deck)

RED = "F87171"
d = Deck()


def new(title, caption):
    d.new(title, "")
    d.box(0.45, 6.25, 12.43, 0.95, caption, PANEL, TEXT, 22, True, LINE)


# ---- 1. one click needs five jobs ----------------------------------------
JOBS = [("Write it", "Page?"), ("Cut it", "Pa | ge | ?"), ("Address it", "to: server"),
        ("Carry it", "net → net"), ("Signal it", "1011 0010")]


def path(n, caption):
    new("One click. Five jobs.", caption)
    d.box(0.45, 1.5, 2.0, 1.1, "Your browser", DIM, TEXT, 18, True)
    d.box(10.88, 1.5, 2.0, 1.1, "Web server", DIM, TEXT, 18, True)
    d.arrow(2.55, 2.05, 10.78, 2.05, LINE, 3, dash=True)
    for i, (job, look) in enumerate(JOBS[:n]):
        x = 0.6 + i * 2.5
        now = i == n - 1
        d.box(x, 3.25, 2.1, 0.75, job, ACCENT if now else PANEL, INK if now else TEXT, 20, True)
        d.box(x, 4.2, 2.1, 0.75, look, BG, WARN if now else MUTED, 18, line=LINE, font=MONO)
    d.dot(2.6 + max(n - 1, 0) * 2.0, 2.05)


path(0, "You type example.com and press Enter. Your browser asks a server for the page.")
for i, c in enumerate(["Write: your browser writes “Please give me your home page.”", "Cut: your computer cuts big data into small pieces.",
                       "Address: your computer puts the server’s address on each piece.", "Carry: routers pass each piece from network to network.",
                       "Signal: your network card turns the pieces into electricity, light or radio."]):
    path(i + 1, c)


# ---- 2. one giant program, four pains ------------------------------------
def giant(caption, color=DIM, label="ONE GIANT PROGRAM\nwrite + cut + address + carry + signal"):
    new("What if one program did everything?", caption)
    d.box(3.9, 1.5, 5.5, 4.3, "", color, line=MUTED)
    d.box(4.2, 2.7, 4.9, 1.9, label, color, TEXT if color != WARN else INK, 24, True)


giant("Imagine that one program does all five jobs.")

giant("Pain 1: you swap the cable for Wi-Fi...", "7F1D1D", "REWRITE EVERYTHING\n(even the browser)")
d.box(0.6, 2.4, 2.4, 0.9, "Cable", PANEL, MUTED, 22, True, LINE)
d.arrow(1.8, 3.4, 1.8, 4.2, WARN, 4)
d.box(0.6, 4.3, 2.4, 0.9, "Wi-Fi", WARN, INK, 22, True)

giant("Pain 2: data reaches your computer. Which app gets it?")
for i, app in enumerate(["Browser", "Mail", "Game"]):
    d.box(10.4, 1.6 + i * 1.45, 2.3, 0.9, app + "  ?", PANEL, TEXT, 22, True, WARN)
    d.arrow(9.5, 3.65, 10.3, 2.05 + i * 1.45, WARN, 2, dash=True)
d.dot(1.6, 3.65, "101", d=1.1, size=18)
d.arrow(2.3, 3.65, 3.8, 3.65, WARN, 4)

giant('Pain 3: the page does not load, and you cannot tell why.', "7F1D1D", "?   ?   ?\nwhich part?")
d.box(9.9, 2.9, 2.8, 1.5, "Page does\nnot load", PANEL, RED, 22, True, RED)

giant("Pain 4: every company has to change the same program.")
for x, y, who in [(0.6, 1.7, "Network card\nmaker"), (0.6, 4.3, "Email\nwriter"),
                  (10.3, 1.7, "Router\nmaker"), (10.3, 4.3, "Browser\nwriter")]:
    d.box(x, y, 2.4, 1.1, who, PANEL, TEXT, 18, True, WARN)
    d.arrow(x + (2.5 if x < 5 else -0.1), y + 0.55, 3.85 if x < 5 else 9.45, 3.65, WARN, 2.5)

# ---- 3. the cut: layers --------------------------------------------------
STACK = [("Application", "what to say", 7), ("Transport", "which program", 4),
         ("Internet", "which computer", 3), ("Link", "next device", 2), ("Physical", "signals", 1)]


def stack(title, caption, hot=(), marks=None, names=None, gap=0.14):
    new(title, caption)
    for i, (name, job, n) in enumerate(STACK):
        y = 1.35 + i * (0.8 + gap)
        on = not hot or i in hot
        d.box(3.3, y, 3.2, 0.8, (names or {}).get(i, name), LAYER[n] if on else PANEL, INK if on else MUTED, 22, True)
        d.box(6.65, y, 3.4, 0.8, job, PANEL, TEXT if on else MUTED, 20, line=LINE)
        if marks:
            ok = marks.get(i, "✓")
            d.box(10.25, y, 1.7 if ok == "✓" else 2.65, 0.8, ok, BG, GOOD if ok == "✓" else RED, 24, True,
                  GOOD if ok == "✓" else RED)


new("The idea: cut the block.", "We split the work into levels. Each level does one job.")
for i, (_, _, n) in enumerate(STACK):
    d.box(3.9, 1.5 + i * 0.86, 5.5, 0.86, "", LAYER[n], line=BG)
d.arrow(2.2, 2.36, 11.1, 2.36, TEXT, 2, False, True)
d.arrow(2.2, 4.08, 11.1, 4.08, TEXT, 2, False, True)
stack("A layered model", "Each layer does one job and asks one question.")
stack("Pain 1 solved", "You switch to Wi-Fi: only the bottom layer changes.", hot=(4,), names={4: "Wi-Fi  ✓"})
stack("Pain 3 solved", "Now you can say which job failed.", marks={0: "✗ DNS"})
stack("Pain 4 solved", "Each maker builds one piece. The pieces fit.", marks={i: "✓" for i in range(5)})

# ---- 4. wrapping and unwrapping ------------------------------------------
WRAPS = [("port", "which program?", LAYER[4]), ("IP", "which computer?", LAYER[3]),
         ("MAC", "next device?", LAYER[2])]


def wrap(title, caption, n, x=4.6, ask=True):
    new(title, caption)
    left = x + (3 - n) * 1.25
    for i in range(n - 1, -1, -1):
        d.box(left + (n - 1 - i) * 1.25, 2.4, 1.2, 1.5, WRAPS[i][0], WRAPS[i][2], INK, 24, True)
    d.box(x + 3.75, 2.4, 2.4, 1.5, "Page?", TEXT, INK, 28, True)
    if n and ask:
        d.box(left - 0.5, 4.35, 3.0, 0.9, WRAPS[n - 1][1], BG, WARN, 22, True, WARN)
        d.arrow(left + 0.6, 4.3, left + 0.6, 4.0, WARN, 3)


wrap("Sending: wrap it", "Your browser starts with its message.", 0, x=3.2)
for i, c in enumerate(["The transport layer adds a port number: which program.", "The internet layer adds an IP address: which computer.",
                       "The link layer adds a MAC address: which device is next."]):
    wrap("Sending: wrap it", c, i + 1, x=3.2)
new("On the wire", "Your network card sends it all as signals. It adds no new label.")
d.box(0.6, 2.6, 2.2, 1.2, "Sender", DIM, TEXT, 22, True)
d.box(10.53, 2.6, 2.2, 1.2, "Receiver", DIM, TEXT, 22, True)
d.arrow(2.9, 3.2, 10.4, 3.2, LINE, 4)
d.box(3.4, 2.25, 6.5, 0.7, "0100 1000 0110 0101 0110 1100", BG, WARN, 24, True, font=MONO)
for i, c in enumerate(["At the server, the link layer removes its label.", "The internet layer removes the IP address.",
                       "The transport layer reads the port and picks the program."]):
    wrap("Receiving: unwrap, last first", c, 2 - i, x=3.2, ask=False)
d.box(3.2, 4.4, 6.9, 0.9, "Pain 2 solved: the right program gets it ✓", BG, GOOD, 22, True, GOOD)

# ---- 5. the whole section on one screen ----------------------------------
new("Section 1 in one picture", "Layers keep every change small.")
for i, (pain, fix) in enumerate([("Any change breaks all", "Change one layer"),
                                 ("Which program?", "Port in the header"),
                                 ("What is broken?", "Test layer by layer"),
                                 ("Many makers", "One piece each")]):
    y = 1.35 + i * 1.18
    d.box(0.9, y, 4.6, 0.95, pain, PANEL, RED, 24, True, RED)
    d.arrow(5.7, y + 0.48, 7.6, y + 0.48, ACCENT, 4)
    d.box(7.8, y, 4.6, 0.95, fix, PANEL, GOOD, 24, True, GOOD)

print("slides:", d.save(sys.argv[1]))
