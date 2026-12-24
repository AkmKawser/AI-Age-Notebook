#!/usr/bin/env python3
"""Story animation for note 0.6, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [
        ("Status for WebSocket?", "101", "Switching."),
        ("One way transport?", "Server-Sent Events", "Server to you."),
        ("Why jitter?", "Spread retries", "No stampede."),
        ("Missed messages?", "Database or queue", "Not the socket.")], quiz=True)
    d.cards("Last one", [
        ("Limit a slow reader?", "Bounded queue", "Protects memory.")], quiz=True)
    d.end("Try it", ["Run both programs, change the queue size.", "Open a chat site and read its frames."],
          "If one was hard, sort by who can speak.")


run(build)
