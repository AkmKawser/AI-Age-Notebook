#!/usr/bin/env python3
"""Story animation for note 0.6, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You wait for a parcel", [
        ("Walk to gate", "short polling", "You look every five minutes."),
        ("Wait at gate", "long polling", "You stand until the courier comes."),
        ("Doorbell", "events", "The courier rings; you do not talk back."),
        ("Phone call", "WebSocket", "You both speak at any moment.")])
    d.cols("What differs", ("Way", "Who speaks"), [
        ("Short polling", "You ask", "On a timer."),
        ("Long polling", "You ask and wait", "The answer is held."),
        ("Events", "Server only", "One way."),
        ("WebSocket", "Both", "Two way.")])
    d.end("Where the story stops", ["A server may hold hundreds of thousands of lines.", "No courier could."],
          "Who speaks, and how long is the line open?")


run(build)
