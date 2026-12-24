#!/usr/bin/env python3
"""Story animation for note 0.23, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Beginner beliefs", [("Two servers = no downtime","balancer must be spare too","Otherwise it is the weak point."),("Round robin = equal load","requests differ in cost","Equal counts are not equal work."),("Sticky is free","unbalances, loses state","A restart shows you the price."),("Balancer fixes database","database is shared","More servers wait on the same query.")])
    d.cards("More of them", [("Running = healthy","may not serve","Check what it can really do."),("Bigger buffer = faster","more memory, more delay","Size has a price."),("Layer 4 always buffers","forwarding holds little","It is not automatic."),("Server is slow","it waits for readers","Look why the worker is busy.")])
    d.end("Find the bottleneck first", ["Say where sessions live","Write which routes stream","Uploads need the same thought"], "Then decide whether to add machines.")


run(build)
