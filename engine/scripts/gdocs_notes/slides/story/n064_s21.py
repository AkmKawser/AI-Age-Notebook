#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [
        ("Carries media?", "RTP", "Numbered."),
        ("Phone set up?", "SIP", "Signalling."),
        ("Uneven arrival?", "Jitter buffer", "Smooths."),
        ("Left to you?", "Signalling", "Not provided.")], quiz=True)
    d.cards("Last one", [
        ("Why mesh fails?", "Too many uploads", "Per person.")], quiz=True)
    d.end("Try it", ["Add a duplicated packet to the program.", "Call from mobile data to your home computer."],
          "Draw two people, the server and two paths.")


run(build)
