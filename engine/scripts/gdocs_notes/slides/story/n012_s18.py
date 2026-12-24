#!/usr/bin/env python3
"""Story animation for note 0.12, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Name the fault", [("Hijack","false claim","Often wrong origin."),("Leak","passed wrongly","Policy broken."),("Anycast","one address many sites","Routing chooses."),("Unicast","one place","Normal."),("GeoDNS","answers by place","At lookup.")])
    d.chain("Different fixes", [("Hijack","remove announcement","Take it away."),("Leak","fix neighbour policy","Correct the passing."),("Filters","still needed","Origin checks miss leaks.")])
    d.end("Say it precisely", ["Say which fault it is","Then act"], "A correct origin can still leak.")


run(build)
