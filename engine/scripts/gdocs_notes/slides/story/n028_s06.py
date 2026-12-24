#!/usr/bin/env python3
"""Story animation for note 0.28, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Design levels", [("Requirements","what is fast enough?","Targets and regions."),("High level","how far is data?","Placement and cache."),("Application","calls per page?","Payload size."),("Low level","what is waiting?","Windows and timeouts.")])
    d.chain("A latency budget", [("Total 500 ms","the page","The limit."),("Network 200 ms","the trips","Travel takes its share."),("Servers 300 ms","the work","What is left.")])
    d.chain("Chains add up", [("Call 1","30 ms","Then wait."),("Call 2 to 10","one after another","They stack."),("Total 300 ms","before work","Run independent ones together.")])
    d.end("Move the long handshake", ["Name a percentile in targets","Count round trips on the diagram","End user connections near the user"], "Averages hide slow users.")


run(build)
