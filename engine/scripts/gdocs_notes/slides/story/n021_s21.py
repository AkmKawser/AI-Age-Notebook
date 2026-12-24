#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [
        ("ACK 2461 means?", "All before 2461 came", "The next byte expected."),
        ("Starting flag?", "SYN", "SYN opens."),
        ("Active closer waits in?", "TIME-WAIT", "The first to close waits."),
        ("Connection refused?", "Nothing listens", "No program on that port.")], quiz=True)
    d.cards("Two more", [
        ("Values that name it?", "Four, plus protocol", "Two addresses and two ports."),
        ("An empty read?", "The peer closed", "Treat it as the end.")], quiz=True)
    d.end("Try it yourself", ["Run the echo program.", "List connections with netstat.", "Add a second client and watch."],
          "If an answer was hard, redraw the handshake from memory.")


run(build)
