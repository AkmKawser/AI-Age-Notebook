#!/usr/bin/env python3
"""Story animation for note 0.6, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Under one connection", [
        ("Your program", "event loop", 2, "One worker watches many sockets."),
        ("Operating system", "socket buffers", 3, "Data waits here."),
        ("Network", "frames or events", 4, "What travels.")])
    d.cards("On the wire", [
        ("Frame header", "Type and length", "Browser frames are masked."),
        ("Event stream", "Plain text", "A blank line ends each event."),
        ("Ping and pong", "Still alive?", "No pong closes the line.")])
    d.end("Watch slow readers", ["Data piles up in your server.", "Bound the queue for each user.", "Full: drop old items or close."],
          "A few slow phones can use all memory.")


run(build)
