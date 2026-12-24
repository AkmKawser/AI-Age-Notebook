#!/usr/bin/env python3
"""Story animation for note 0.23, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Who does the proxy act for?", [("Forward proxy","clients","Your office filter goes out on your behalf."),("Reverse proxy","servers","A site's front server answers for the site."),("Backend","behind it","The servers that do the real work.")])
    d.cards("Two layers of seeing", [("Layer 4","addresses and ports","It moves connections without reading them."),("Layer 7","the request itself","It can route by path or header."),("Upstream","the server behind","Config files often use this word.")])
    d.cards("Words for waiting", [("Buffer","memory for waiting bytes","A small block inside the proxy."),("Window","how much you accept","A shrinking window says slow down."),("Backpressure","slow the sender","It happens when the space is full.")])
    d.cards("Words for keeping users safe", [("Health check","is it alive?","Ask for /health again and again."),("Sticky session","same server","Your cart stays where it was."),("TLS","encryption","Often ended at the proxy.")])
    d.end("Keep three words apart", ["Buffer is the memory","Window is what the receiver accepts","Backpressure is the slowing down"], "Settings mix them freely, so you should not.")


run(build)
