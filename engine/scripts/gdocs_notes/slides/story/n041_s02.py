#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("The morning newspaper", [("Printing house","the origin","The real copy is made once."),("City depot","the edge","Stacks of today's edition wait there."),("Reader","walks nearby","You collect it from the closest one.")])
    d.cards("What the picture teaches", [("New edition","purge or expiry","Old stacks must be replaced."),("Crowded depot","others still serve","Spread copies spread the pressure."),("Nearest depot","anycast and naming","People are sent somewhere close.")])
    d.end("Where the picture stops", ["A depot only hands out copies","A CDN can also change content","It can even build content at the edge"], "Nobody drives to the printing house to read the news.")


run(build)
