#!/usr/bin/env python3
"""Story animation for note 0.6, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.timeline("How push arrived", [
        ("2006", "Comet", "Alex Russell names server push."),
        ("2011", "WebSocket", "RFC 6455 is published."),
        ("2015", "HTTP/2", "RFC 7540."),
        ("2015", "gRPC", "Google opens the source.")])
    d.cards("Why the names", [
        ("Long polling", "A held poll", "Held for a long time."),
        ("WebSocket", "A socket for pages", "Network socket feel."),
        ("Server-Sent Events", "Events from server", "Says what it does.")])
    d.end("Real-time means feels immediate", ["It is not a fixed deadline.", "Check dates in the sources before quoting."],
          "Factory control is a different meaning.")


run(build)
