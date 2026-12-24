#!/usr/bin/env python3
"""Story animation for note 0.6, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Where transport sits", [
        ("Requirements", "How fresh, how many?", 2, "Must news arrive in a second?"),
        ("High-level design", "Gateway and channel", 3, "How do servers reach each other?"),
        ("Application", "One way or two?", 4, "This note's main level."),
        ("Low-level design", "Timeouts and queues", 5, "How big may a queue grow?")])
    d.chain("The front door", [
        ("Proxy", "closes quiet lines", "Often after about a minute."),
        ("Upgrade headers", "must pass", "Or the handshake fails."),
        ("Storage", "decide early", "Offline users need it.")])
    d.end("Decide before coding", ["Transport shapes servers and storage.", "Tell your load balancer to keep lines open."],
          "Plan for offline users on day one.")


run(build)
