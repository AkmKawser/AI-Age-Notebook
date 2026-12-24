#!/usr/bin/env python3
"""
Shared scenes for the section story animations (Rule 125).
Each call adds one slide per step; what does not change stays in place.
Captions say who does what (scenario-based plain language, Rule 63).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from slide_lib import (ACCENT, BG, DIM, GOOD, INK, LAYER, LEFT, LINE, MONO, MUTED,  # noqa: E402
                       PANEL, RECT, TEXT, WARN, Deck)

RED = "F87171"


class Story(Deck):
    def slide(self, title, caption):
        self.new(title, "")
        self.box(0.45, 6.25, 12.43, 0.95, caption, PANEL, TEXT, 22, True, LINE)

    def chain(self, title, items, mono=False):
        """items: (label, small text, caption). One box appears per press."""
        per = len(items) if len(items) <= 5 else math.ceil(len(items) / 2)
        gap = 0.4
        w = min(3.0, (12.43 - (per - 1) * gap) / per)
        x0 = (13.333 - (per * w + (per - 1) * gap)) / 2
        for n in range(len(items)):
            self.slide(title, items[n][2])
            for i, (label, small, _) in enumerate(items[:n + 1]):
                r, c = divmod(i, per)
                x, y = x0 + c * (w + gap), (2.2 if len(items) <= 5 else 1.35 + r * 2.4)
                now = i == n
                self.box(x, y, w, 1.05, label, ACCENT if now else PANEL, INK if now else TEXT, 20, True)
                if small:
                    self.box(x, y + 1.15, w, 0.95, small, BG, WARN if now else MUTED, 16, line=LINE,
                             font=MONO if mono else "Arial")
                if c:
                    self.arrow(x - gap + 0.03, y + 0.52, x - 0.03, y + 0.52, ACCENT if now else LINE, 3)

    def stack(self, title, rows):
        """rows, top first: (name, note, layer colour 1-7, caption). One row lights per press."""
        step = min(1.0, 4.75 / len(rows))
        for n in range(len(rows)):
            self.slide(title, rows[n][3])
            for i, (name, note, colour, _) in enumerate(rows):
                y = 1.3 + i * step
                seen, now = i <= n, i == n
                self.box(1.4, y, 3.6, step - 0.09, name, LAYER[colour] if seen else PANEL,
                         INK if seen else MUTED, 20, True)
                if seen:
                    self.box(5.2, y, 6.7, step - 0.09, note, PANEL, TEXT if now else MUTED, 18, now,
                             WARN if now else LINE)

    def cards(self, title, rows, quiz=False, colour=WARN):
        """rows: (left, right, caption). Four to a page. quiz=True asks before it answers."""
        for start in range(0, len(rows), 4):
            page = rows[start:start + 4]
            for n in range(len(page)):
                for shown in ([False, True] if quiz else [True]):
                    self.slide(title, page[n][2] if shown else "Say your answer aloud, then press Next.")
                    for i, (left, right, _) in enumerate(page[:n + 1]):
                        y = 1.35 + i * 1.18
                        self.box(0.7, y, 4.9, 0.98, left, PANEL, colour, 20, True, colour if i == n else LINE)
                        known = shown or i < n
                        self.arrow(5.75, y + 0.49, 6.95, y + 0.49, ACCENT if known else LINE, 3)
                        self.box(7.1, y, 5.5, 0.98, right if known else "?", PANEL, GOOD if known else MUTED,
                                 20, True, GOOD if i == n and known else LINE)

    def cols(self, title, heads, rows):
        """heads: (left, right). rows: (left, right, caption). Two sides grow row by row."""
        for n in range(len(rows)):
            self.slide(title, rows[n][2])
            self.box(0.9, 1.3, 5.6, 0.75, heads[0], LAYER[4], INK, 22, True)
            self.box(6.85, 1.3, 5.6, 0.75, heads[1], LAYER[3], INK, 22, True)
            step = min(1.0, 3.9 / len(rows))
            for i, (a, b, _) in enumerate(rows[:n + 1]):
                y = 2.2 + i * step
                for x, t in ((0.9, a), (6.85, b)):
                    self.box(x, y, 5.6, step - 0.1, t, PANEL, TEXT if i == n else MUTED, 19, i == n,
                             WARN if i == n else LINE)

    def wrap(self, title, core, heads, start, remove=False, done="", tail=""):
        """heads, inner first: (label, question, colour, caption). Adds or removes one wrapper per press."""
        total = len(heads)
        width = total * 1.6 + 2.8 + (1.3 if tail else 0)
        x0 = (13.333 - width) / 2
        counts = range(total - 1, -1, -1) if remove else range(total + 1)
        for n in counts:
            if remove:
                cap = heads[n][3]
            else:
                cap = heads[n - 1][3] if n else start
            self.slide(title, cap)
            for i in range(n):
                x = x0 + (total - 1 - i) * 1.6
                self.box(x, 2.3, 1.52, 1.5, heads[i][0], LAYER[heads[i][2]], INK, 20, True)
            cx = x0 + total * 1.6
            self.box(cx, 2.3, 2.8, 1.5, core, TEXT, INK, 24, True)
            if tail and n == total:
                self.box(cx + 2.88, 2.3, 1.22, 1.5, tail, LAYER[heads[-1][2]], INK, 18, True)
            if n and not remove:
                x = x0 + (total - n) * 1.6
                self.box(x - 0.55, 4.35, 2.6, 0.9, heads[n - 1][1], BG, WARN, 18, True, WARN)
                self.arrow(x + 0.75, 4.3, x + 0.75, 3.9, WARN, 3)
            if remove and n == 0 and done:
                self.box(3.2, 4.4, 6.9, 0.9, done, BG, GOOD, 22, True, GOOD)

    def seq(self, title, actors, msgs):
        """msgs: (0 = left to right, 1 = right to left, label, caption). Up to five."""
        for n in range(len(msgs)):
            self.slide(title, msgs[n][2])
            for x, who in ((2.3, actors[0]), (11.0, actors[1])):
                self.box(x - 1.4, 1.25, 2.8, 0.7, who, DIM, TEXT, 20, True)
                self.arrow(x, 1.95, x, 6.05, LINE, 1.5, False, True)
            for i, (way, label, _) in enumerate(msgs[:n + 1]):
                y = 2.55 + i * 0.78
                a, b = (2.35, 10.95) if way == 0 else (10.95, 2.35)
                self.arrow(a, y, b, y, WARN if i == n else MUTED, 3 if i == n else 1.5)
                self.box(3.9, y - 0.5, 5.5, 0.45, label, BG, TEXT if i == n else MUTED, 18, i == n)

    def code(self, title, lines, steps):
        """lines of code; steps: (first line, last line, caption), lines counted from 0."""
        h = min(0.36, 4.7 / len(lines))
        for lo, hi, caption in steps:
            self.slide(title, caption)
            self.box(1.0, 1.25, 11.3, len(lines) * h + 0.2, "", PANEL, line=LINE)
            self.box(1.1, 1.35 + lo * h, 11.1, (hi - lo + 1) * h, "", DIM, line=WARN, shape=RECT)
            for i, line in enumerate(lines):
                if line:
                    self.text(1.25, 1.35 + i * h, 10.9, h, line, 15, TEXT if lo <= i <= hi else MUTED,
                              lo <= i <= hi, LEFT, MONO)

    def timeline(self, title, events):
        """events: (year, short label, caption). Up to seven."""
        step = 12.2 / len(events)
        for n in range(len(events)):
            self.slide(title, events[n][2])
            self.arrow(0.5, 3.5, 12.9, 3.5, LINE, 4)
            for i, (year, label, _) in enumerate(events[:n + 1]):
                cx = 0.55 + step * i + step / 2
                up = i % 2 == 0
                self.dot(cx, 3.5, fill=WARN if i == n else ACCENT, d=0.32)
                self.arrow(cx, 3.3 if up else 3.7, cx, 2.9 if up else 4.1, LINE, 1.5, False)
                w = min(2.6, step * 1.7)
                self.box(cx - w / 2, 1.45 if up else 4.15, w, 1.4, year + "\n" + label, PANEL,
                         TEXT if i == n else MUTED, 17, True, WARN if i == n else LINE)

    def end(self, title, points, caption):
        """The whole section on one screen."""
        self.slide(title, caption)
        step = min(1.15, 4.75 / len(points))
        for i, point in enumerate(points):
            self.box(1.9, 1.3 + i * step, 9.5, step - 0.14, point, PANEL, TEXT, 22, True, GOOD)


def run(build):
    d = Story()
    build(d)
    print("slides:", d.save(sys.argv[1]))
