#!/usr/bin/env python3
"""Story animation for note 0.12, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Sending users to a site", [("GeoDNS","by resolver place","Caching delays it."),("Latency DNS","by measured delay","Same caching limit."),("Anycast","same address","Route may shift."),("Global balancer","at the edge","Provider dependence."),("Client choice","app picks","Needs logic.")])
    d.chain("DNS has memory", [("You change the answer","short time to live","A good start."),("Some clients","keep old answers","Longer than you asked."),("Users","move slowly","Plan for it.")])
    d.end("Anycast in one line", ["One address announced from many places","BGP takes each user to a near one"], "Each method acts at a different moment.")


run(build)
