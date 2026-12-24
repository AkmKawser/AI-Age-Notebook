#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Choose by size", [
        ("Two people", "Direct + TURN", "Relay cost."),
        ("Small meetings", "Forwarder", "Bandwidth."),
        ("Huge audience", "WebRTC in, stream out", "Viewer delay."),
        ("Telephones", "SIP gateway", "Carrier fees."),
        ("Chat only", "WebSocket", "No media.")], colour=ACCENT)
    d.end("Start managed", ["Run your own media servers only when cost or control needs it."],
          "A managed calling service is a good first step.")
    d.end("Be responsible", ["Say what you record and who sees it.", "If video fails, keep voice and say so."],
          "Calls carry personal data.")


run(build)
