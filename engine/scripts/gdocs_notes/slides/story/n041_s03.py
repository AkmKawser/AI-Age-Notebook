#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The places", [("Origin","your own server","The source of truth."),("Edge","near users","It answers first."),("PoP","point of presence","One edge site in a city."),("Anycast","one address, many sites","The nearest one answers.")])
    d.cards("The copy words", [("Cache hit","served at the edge","Fast."),("Cache miss","fetched from origin","Slower."),("TTL","how long it is kept","Perhaps one hour."),("Purge","remove early","After a release.")])
    d.cards("Safety words", [("DDoS","flood from many","It overwhelms you."),("WAF","web request filter","It blocks known bad patterns.")])
    d.end("Read your hit ratio", ["90 percent hits","means 1 in 10 reaches the origin"], "That one number tells you how much the edge helps.")


run(build)
