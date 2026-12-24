#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Core documents", [
        ("RFC 3550", "RTP", "Live media."),
        ("RFC 3261", "SIP", "Call setup."),
        ("RFC 8445", "ICE", "Path finding.")], colour=ACCENT)
    d.cards("Also useful", [
        ("W3C WebRTC", "Browser API", "2021."),
        ("RFC 8825", "Overview", "The whole effort."),
        ("ITU-T G.114", "Delay limits", "One-way time.")])


run(build)
