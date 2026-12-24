#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Fix the slowest", [("Lookup","longer caching","Slower changes."),("Connect, TLS","edge and reuse","Cost."),("Server work","caching, queries","Freshness."),("Download","compress","Build effort."),("Rendering","less blocking","Dev time.")])
    d.chain("Improve", [("Measure","largest stage","First."),("Fix it","measure again","Loop."),("Test from far","see the gain","Not nearby.")])
    d.end("Set a time budget", ["Each stage gets a share","Do not tune what is small"], "Measure first.")


run(build)
