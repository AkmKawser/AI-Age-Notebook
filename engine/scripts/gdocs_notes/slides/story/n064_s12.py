#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("A tiny jitter buffer", [
        "def play(packets):", "    have = dict(packets)", "    out = []",
        "    for number in range(min(have), max(have) + 1):", '        out.append(have.get(number, "(concealed)"))',
        "    return out", 'arrived = [(1,"hel"), (3,"o th"), (2,"l"), (5,"ere")]'], [
        (1, 1, "Store each by its number."),
        (3, 3, "Walk in order."),
        (4, 4, "Fill a gap, do not wait."),
        (6, 6, "Packet 4 never arrived.")])
    d.end("Run it", ["python jitter.py", "Pieces in order with one gap.", "Real buffers play by the clock."],
          "A listener rarely notices one lost piece.")


run(build)
