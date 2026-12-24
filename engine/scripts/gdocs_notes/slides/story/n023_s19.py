#!/usr/bin/env python3
"""Story animation for note 0.23, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Pick the front door", [("One small site","reverse proxy","One more part."),("Several servers","managed balancer","Cloud cost."),("Route by path","layer 7","More processing."),("Raw TCP or UDP","layer 4","No content rules."),("Many regions","global plus local","Data copies and complexity.")])
    d.cards("Pick the buffering", [("Small pages","buffer","Frees the server early."),("Large downloads","capped or stream","Server stays involved."),("Live events","no buffering","One server per client."),("Slow uploads","buffer request","Memory or disk.")])
    d.end("Sensible defaults", ["Managed layer 7 with health checks","Modest buffering with a cap","Write the sizes down with the reason"], "Then test it with a slow client.")


run(build)
