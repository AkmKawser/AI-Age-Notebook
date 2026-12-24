#!/usr/bin/env python3
"""Story animation for note 0.6, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("At large scale", [
        ("Compression state", "Memory per line", "Some turn it off."),
        ("TLS buffers", "Memory per line", "Add to budget."),
        ("Order", "Per connection only", "Repeats can happen."),
        ("Presence", "Very many events", "Send less often."),
        ("WebTransport", "Over HTTP/3", "Independent streams.")], colour=ACCENT)
    d.chain("Number your messages", [
        ("Message 7", "sent", "Each gets a number."),
        ("Reconnect", "resent 7", "A repeat arrives."),
        ("Receiver", "ignores copy", "No harm done.")])
    d.end("Small costs multiply", ["Multiply everything by users.", "A lost packet stalls less with separate streams."],
          "Support for WebTransport still varies.")


run(build)
