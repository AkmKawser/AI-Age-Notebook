#!/usr/bin/env python3
"""Story animation for note 0.12, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Who is who", [("Autonomous system","one routing policy","A network."),("AS number","its identifier","Like a passport number."),("Prefix","block of addresses","What is announced."),("AS path","networks passed","The trail.")])
    d.cards("Deals and faults", [("Transit","you pay","Reach everywhere."),("Peering","swap own customers","Direct."),("Hijack","no right","False origin."),("Route leak","policy broken","Passed where forbidden.")])
    d.end("Two tools", ["BGP: networks exchange announcements","RPKI: the owner signs who may originate"], "Two providers plus BGP keeps you reachable.")


run(build)
