#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Likely questions", [("What is a CDN for?","copies near users","It also protects the origin."),("What is anycast?","one address, many places","Routing picks."),("Invalidate a cache?","purge or new name","Name change is surest."),("Never cache what?","personal or secret","Say it firmly."),("Handle a DDoS?","absorb, filter, limit","And hide the origin."),("Cache stampede?","many misses at once","Merge them.")], quiz=True)
    d.end("A strong answer", ["State rules per content type","Name one risk of each choice","Watch hit ratio, load, errors"], "Show the layers, not one tool.")


run(build)
