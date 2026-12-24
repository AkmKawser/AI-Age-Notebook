#!/usr/bin/env python3
"""Story animation for note 0.6, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("3 AM failures", [
        ("One server dies", "Its users", "Clients reconnect."),
        ("Channel dies", "Cross messages", "Replay from store."),
        ("Deploy drops all", "Everyone", "Drain one at a time."),
        ("Timeout too short", "Quiet users", "Fix heartbeat.")])
    d.chain("Watch four numbers", [
        ("Connections", "open", "A sharp fall is a failure."),
        ("Delivery delay", "send to receive", "What users feel."),
        ("Queues", "size", "Slow readers."),
        ("Reconnects", "rate", "A spike means trouble.")])
    d.end("Drain, do not cut", ["Stop new connections, close old slowly.", "One big spike becomes a gentle stream."],
          "Measure what users feel.")


run(build)
