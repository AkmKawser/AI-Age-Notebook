#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Used more carefully", [
        ("HTTP caching", "Reuse replies", "Less work."),
        ("WebSockets", "Server can push", "A long connection."),
        ("SSH certificates", "No long key lists", "For large fleets."),
        ("Layered NTP", "Own inner servers", "Not everyone asks outside."),
        ("Versioned bodies", "Old clients live", "Two versions side by side.")], colour=ACCENT)
    d.cols("MQTT delivery promises", ("Level", "Price"), [
        ("At most once", "May lose one", "The cheapest."),
        ("At least once", "May repeat", "You handle copies."),
        ("Exactly once", "More messages", "The dearest.")])
    d.end("One link is not the whole workflow", ["Exactly once on one hop is not exactly once overall.", "The receiver must still accept repeats."],
          "Test old clients before each release.")


run(build)
