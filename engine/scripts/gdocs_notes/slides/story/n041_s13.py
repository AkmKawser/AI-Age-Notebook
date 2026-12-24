#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("When the edge misleads", [("Private data cached","others see it","Mark private and purge."),("Stale content","old version","Version names."),("Origin exposed","edge skipped","Allow only the edge.")])
    d.cards("When it fails", [("Provider outage","site unreachable","Have a fallback."),("Strict filter","real users blocked","Watch and tune."),("Rate limit hit","status 429","Good clients back off.")])
    d.code("Prove the rule", ["'no-store' in value -> False","'private' in value  -> False","no header at all    -> False"], [(0,0,"Never stored."),(1,1,"Only the browser may keep it."),(2,2,"Silence means do not share.")])
    d.end("Test real responses", ["Request a logged in page","Check its headers refuse sharing","Do it before every release"], "Know how you would route around the provider.")


run(build)
