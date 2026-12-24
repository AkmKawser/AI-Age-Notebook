#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The night calls", [("Edge site down","nearby users","Anycast moves traffic."),("Bad rule","all users","Roll it back."),("Miss storm","origin spikes","Shield and merging."),("Large flood","everyone","Provider filtering."),("Cert expired","warnings","Renew it.")])
    d.chain("First moves", [("Edge or origin?","where","Find who is failing."),("Hit ratio","origin load","Look at both numbers."),("Last change","then provider","Send time and request IDs.")])
    d.end("Be ready", ["Status page hosted elsewhere","Record the origin address","Know who can reach it"], "A dead site cannot announce itself.")


run(build)
