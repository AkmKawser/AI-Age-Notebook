#!/usr/bin/env python3
"""Story animation for note 0.12, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Countries carrying post", [("Announce","I can deliver here","A route announcement."),("Pass it on","if rules allow","Transit."),("Swap directly","no payment","Peering."),("False claim","letters go astray","A route hijack.")])
    d.chain("The more exact claim wins", [("Owner","says: whole block","The honest claim."),("Liar","says: one small part","It is more exact."),("Post","follows the liar","Most members must check.")])
    d.end("Where the picture stops", ["Routes change worldwide in seconds","Far faster than any treaty"], "It works because most tell the truth.")


run(build)
