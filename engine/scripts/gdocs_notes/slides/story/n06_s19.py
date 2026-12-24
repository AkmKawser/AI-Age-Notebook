#!/usr/bin/env python3
"""Story animation for note 0.6, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Choose by need", [
        ("News each few minutes", "Plain request", "Some delay."),
        ("Server to browser", "Events", "One way, text."),
        ("Fast two way", "WebSocket", "State to scale."),
        ("Service to service", "gRPC stream", "Needs HTTP/2."),
        ("Upgrades blocked", "Long polling", "Repeated headers.")], colour=ACCENT)
    d.end("A sensible default", ["One way updates: events.", "Take on socket state only if you must."],
          "Write down why you chose.")
    d.end("A browser limit", ["HTTP/1.1 limits event streams per site.", "HTTP/2 shares one connection."],
          "So use HTTP/2.")


run(build)
