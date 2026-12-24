#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Pick by what your data needs", [
        ("TCP with reuse", "Most APIs, databases", "Reliable and efficient, but you manage a pool."),
        ("New link each time", "Rare calls only", "Simple, but you pay a handshake every time."),
        ("UDP", "Voice, games, DNS", "Low delay, and you handle loss."),
        ("QUIC", "Web on lossy links", "Fast setup, with newer tooling.")], colour=ACCENT)
    d.chain("In a live video call", [
        ("A frame", "lost", "One picture frame is lost."),
        ("Resend?", "too late", "Sending it again takes too long."),
        ("Skip it", "carry on", "Your app shows the next frame instead.")])
    d.end("The sensible default", ["TCP with pooled connections.", "Explicit timeouts, written down.", "Change only after you measure."],
          "Weigh safety against delay.")


run(build)
