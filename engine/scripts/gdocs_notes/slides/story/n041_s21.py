#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [("Where does a miss go?","origin or shield","Follow the request."),("What does anycast do?","routing picks near","One address."),("Header for caching?","Cache-Control","The origin speaks."),("Too many requests?","429","Back off."),("Safest new file?","a new name","No stale copy."),("Is a CDN a backup?","no","It only holds copies.")], quiz=True)
    d.end("Practise", ["Add a purge function","Check the next request misses","Read a popular site's headers"], "If one was hard, draw user, edge, origin.")


run(build)
