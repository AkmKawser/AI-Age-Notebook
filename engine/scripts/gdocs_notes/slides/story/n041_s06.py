#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("On your design diagram", [("Requirements","where are users?","Latency and regions."),("High level","what if CDN fails?","Edge, origin, failover."),("Application","is this personal?","Cache headers."),("Low level","which headers vary?","Keys and purge.")])
    d.chain("Even dynamic pages gain", [("User","nearby","The TLS talk ends close to you."),("Edge","warm link","It keeps a connection open."),("Origin","far away","The long trip is cheaper.")])
    d.end("Plan it on purpose", ["Choose cache rules yourself","Do not trust a framework default","Know a safe way to reach the origin"], "The edge is part of your system.")


run(build)
