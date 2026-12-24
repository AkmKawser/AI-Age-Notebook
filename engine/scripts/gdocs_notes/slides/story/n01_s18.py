#!/usr/bin/env python3
"""Story animation for note 0.1, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Related words", [
        ("Internet", "network of networks", "It is global and has many owners."),
        ("World Wide Web", "pages over HTTP", "It runs on the Internet."),
        ("Intranet", "one organisation only", "Outsiders cannot enter."),
        ("Distributed system", "many programs as one", "It is software that needs a network.")], quiz=True)
    d.cols("The pair to remember", ("Network", "Distributed system"), [
        ("The road", "The delivery business", "The network is the road."),
        ("Carries data", "Does the job using it", "The system is the business that uses the road.")])
    d.end("Also", ["Email uses the Internet, not the Web.", "A bus inside a computer is not a network."], "Say which one you mean.")


run(build)
