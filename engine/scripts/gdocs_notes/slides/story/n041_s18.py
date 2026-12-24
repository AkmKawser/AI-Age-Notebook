#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Easy to confuse", [("Load balancer","spreads to servers","Usually one region."),("Reverse proxy","front of servers","Same shape, one site."),("Browser cache","your own device","Serves only you."),("Object storage","stores files","Often the CDN's origin."),("WAF","filters requests","Security, not caching.")])
    d.chain("Grow step by step", [("Reverse proxy","one site","Cache, filter, end TLS."),("Skills","carry over","The same headers apply."),("CDN","many cities","Copies near every user.")])
    d.end("The closest copy of all", ["The browser cache","Headers control it too"], "Each neighbour solves a different distance.")


run(build)
