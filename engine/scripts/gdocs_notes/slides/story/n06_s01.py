#!/usr/bin/env python3
"""Story animation for note 0.6, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("You wait for a friend's message", ("Phone", "Server"), [
        (0, "anything new?", "You ask after two seconds."),
        (1, "no", "Nothing yet."),
        (0, "anything new?", "You ask again."),
        (1, "no", "You pay for silence.")])
    d.cards("What it costs", [
        ("Slow", "Chat lags", "You see it late."),
        ("Expensive", "Empty replies", "Headers, processing, database reads."),
        ("Fragile", "Restart", "Everyone returns at once.")])
    d.end("The server never speaks first", ["Ordinary web traffic is ask and answer.", "Real-time keeps a line open."],
          "So the server can tell you the moment it happens.")


run(build)
