#!/usr/bin/env python3
"""Story animation for note 0.23, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Neighbours that steer", [("DNS round robin","many addresses","No real health awareness."),("Router","packets by address","It does not pick app servers."),("Message queue","workers pull","Right for slow jobs."),("CDN","cached copies","Answers without the origin.")])
    d.cards("Neighbours that control flow", [("Receive window","receiver's limit","Set by TCP."),("Congestion window","network's limit","Set by the sender."),("Cache","reusable replies","Kept for others."),("Rate limit","requests per time","Refuses instead of holding.")])
    d.end("Same question, different place", ["Balance quick requests","Queue long work","What happens when one side is faster?"], "A broker is a large durable buffer between services.")


run(build)
