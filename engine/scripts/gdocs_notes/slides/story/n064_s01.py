#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You make a video call", [
        ("You speak", "now", "A late word is as bad as no word."),
        ("Packet lost", "resend?", "Web delivery resends and keeps order."),
        ("Others wait", "freeze", "Then old words rush in."),
        ("Better", "skip it", "Speed beats completeness.")])
    d.chain("And you cannot just dial", [
        ("You", "behind a router", "Your address is hidden."),
        ("Friend", "behind a router", "So is theirs."),
        ("Path?", "must be found", "Something has to find a way.")])
    d.end("Two problems, two tools", ["Media that prefers speed.", "A way to find a path between hidden machines."],
          "It may work at your desk and fail in a hotel.")


run(build)
