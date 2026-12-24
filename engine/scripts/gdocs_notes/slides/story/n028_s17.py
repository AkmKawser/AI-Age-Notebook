#!/usr/bin/env python3
"""Story animation for note 0.28, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Common beliefs", [("More bandwidth","fixes slowness","Latency may be the limit."),("Ping","shows app speed","Only reach and delay."),("Average","is enough","The tail matters."),("One test","proves it","Conditions vary."),("Local speed","equals user speed","Users are far.")])
    d.cards("More of them", [("HTTP/3","makes all fast","Removes some waits."),("Lost packet","hurts one request","TCP stalls them all."),("New client each time","simple","Discards the pool."),("Bigger pool","is faster","Server has limits."),("Keep forever","reuse is good","Stale must retire.")])
    d.end("State the conditions", ["Place, time, tool, size, cache","Write the number before changing"], "So someone else can repeat it.")


run(build)
