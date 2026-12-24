#!/usr/bin/env python3
"""Story animation for note 0.18, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You move your service", [
        ("TTL 1 day", "86400 s", "Your record says: keep me for one day."),
        ("Change", "new address", "You change the address without preparing."),
        ("Old copies", "still served", "Resolvers keep yesterday's answer."),
        ("Users", "old server", "Some users still reach the old machine.")])
    d.chain("The safe way", [
        ("Lower", "TTL 300", "A day before, you lower the TTL."),
        ("Wait", "old expires", "You wait until old copies are gone."),
        ("Switch", "new address", "Then you change the address."),
        ("Overlap", "both running", "Both servers run until the old one is quiet.")])
    d.end("Lower, wait, switch, overlap", ["Changes are not instant.", "The old TTL decides the wait.", "Watch traffic before you switch off."],
          "Then raise the TTL again.")


run(build)
