#!/usr/bin/env python3
"""Story animation for note 0.6, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Features you use", [
        ("AI answer word by word", "Events", "One way."),
        ("Chat typing", "WebSocket", "Both speak."),
        ("Shared cursors", "WebSocket", "Many tiny updates."),
        ("Service calls", "gRPC stream", "Compact."),
        ("Strict office network", "Long polling", "Ordinary HTTP passes.")], colour=ACCENT)
    d.chain("See it yourself", [
        ("Developer tools", "network", "Open the tab."),
        ("WebSocket", "status 101", "Find the upgraded line."),
        ("Frames", "read", "Watch messages flow.")])
    d.end("Not everything needs a line", ["If news may wait minutes, just ask on a timer."],
          "Pick the lightest tool that works.")


run(build)
