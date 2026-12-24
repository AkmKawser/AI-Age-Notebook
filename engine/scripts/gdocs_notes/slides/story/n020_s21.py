#!/usr/bin/env python3
"""Story animation for note 0.20, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [
        ("HTTPS adds?", "TLS", "To HTTP."),
        ("Keep secret?", "Private key", "On the server."),
        ("Header for HTTPS only?", "HSTS", "Browser remembers."),
        ("Name field?", "Subject alternative name", "Must match.")], quiz=True)
    d.cards("More", [
        ("TLS 1.3 round trips?", "One", "New visit."),
        ("Replaced SSL?", "TLS", "Newer."),
        ("Disable checks?", "No", "Never.")], quiz=True)
    d.end("Try it yourself", ["Click a site's padlock and read the certificate.", "Follow its chain to the root.", "Move a test machine's clock forward."],
          "If one was hard, say the handshake aloud.")


run(build)
