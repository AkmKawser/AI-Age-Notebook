#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words you will use", [
        ("Signalling", "Sets up the call", "Ringing, answered."),
        ("SDP", "List of offers", "Codecs, addresses."),
        ("Codec", "Shrinks media", "Opus for voice."),
        ("RTP", "Carries live media", "Numbered, timed."),
        ("STUN", "Your public address", "A quick question."),
        ("TURN", "Relay", "When direct fails."),
        ("ICE", "Tries all paths", "Picks the best."),
        ("SIP", "Telephone signalling", "Rings and hangs up.")], colour=ACCENT)
    d.end("A candidate", ["One possible address for reaching you.", "Your device usually has several."],
          "Know which parts your code must handle.")


run(build)
