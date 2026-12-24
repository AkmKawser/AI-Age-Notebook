#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Shorten the path", [("Location answers","near users","Or one address, many places."),("Edge servers","end connections","And cache."),("HTTP/3","fewer round trips","Faster start."),("Early hints","files to fetch","Suggested.")])
    d.chain("Big gains", [("Skip a stage","cache","Cheapest."),("Move closer","distance","Edge."),("Measure real users","not the lab","Slow networks.")])
    d.end("Protect the path too", ["Edge filters stop attacks early","Each has a cost"], "Start with caching.")


run(build)
