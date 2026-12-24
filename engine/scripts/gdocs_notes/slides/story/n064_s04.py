#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("How you connect", ("You", "Friend"), [
        (0, "offer (via server)", "Codecs, security, addresses."),
        (1, "answer (via server)", "You choose how to send these."),
        (0, "try candidate pairs", "ICE keeps the best."),
        (1, "keys agreed", "Media is encrypted."),
        (0, "voice over UDP", "RTP with numbers and times.")])
    d.cards("During the call", [
        ("Jitter buffer", "Reorders", "Smooths arrival."),
        ("Lost packet", "Hidden, not resent", "Late copy is useless."),
        ("Reports", "Loss and delay", "Quality adjusts.")])
    d.end("Keep the two kinds apart", ["Signalling: few, must arrive, TCP.", "Media: steady, timed.", "WebRTC is not a meeting server."],
          "Signal through your server, keep a relay.")


run(build)
