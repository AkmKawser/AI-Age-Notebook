#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your server is far away", [("User","other side of world","You open a page from far away."),("Long cable","real time","Light in fibre takes time to cross."),("Your server","one country","Every step pays the long round trip.")])
    d.cards("Three troubles at once", [("Delay","far users wait","Each step of the page is slow."),("Load","same file, again","One place repeats the same work."),("Attack","a flood of traffic","Real users cannot get through.")])
    d.chain("Put copies close by", [("User","nearby city","You ask for the same picture."),("Edge","holds a copy","A server near you answers."),("Origin","rarely asked","Your own server stays calm.")])
    d.end("What a CDN buys you", ["Shorter paths","Less load on the origin","More room to absorb floods"], "Most requests never reach your own server.")


run(build)
