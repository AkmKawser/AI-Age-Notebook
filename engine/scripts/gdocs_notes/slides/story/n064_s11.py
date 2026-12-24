#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Fighting the network", [
        ("Jitter buffer", "Hold and order", "Bigger hides more, adds delay."),
        ("Spare copy", "Inside next packet", "Voice survives loss."),
        ("Missing frame", "Ask again if time", "Or send a fresh one."),
        ("Estimate", "Bandwidth", "From arrival and loss.")], colour=ACCENT)
    d.chain("Numbers and times", [
        ("RTP", "number + time", "Rebuild order."),
        ("UDP", "no promise", "So the app does it."),
        ("RTCP", "reports", "How many were lost.")])
    d.end("All done in software", ["UDP promises nothing.", "The receiver does the work."],
          "A small spare copy saves a sentence.")


run(build)
