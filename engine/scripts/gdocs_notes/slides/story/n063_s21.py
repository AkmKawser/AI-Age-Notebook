#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [("Finds the address?","DNS","Name lookup."),("Gateway hardware address?","ARP","Local."),("TLS checks?","certificate and name","Identity."),("A 504 means?","proxy waited","No timely reply."),("Last stage?","rendering","Pixels.")], quiz=True)
    d.end("Practise", ["Run the program on two sites","Open the network panel","Say the chain aloud"], "Explain the biggest difference.")


run(build)
