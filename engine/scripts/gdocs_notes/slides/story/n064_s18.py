#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Live and nearly live", [
        ("WebRTC", "Under a second", "Two way."),
        ("HLS or DASH", "Several seconds", "Huge audience."),
        ("WebSocket", "Low", "Data over TCP."),
        ("RTMP", "A few seconds", "Send a show."),
        ("Phone network", "Low", "Phone rules.")], colour=ACCENT)
    d.chain("Combine them", [
        ("Speakers", "WebRTC", "They talk back."),
        ("Server", "copy", "Re-streams."),
        ("Audience", "streaming", "Just watches.")])
    d.end("Ask: who needs to talk back?", ["A listener needs no two-way channel.", "How late may they be?"],
          "The answer picks the technology.")


run(build)
