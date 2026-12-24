#!/usr/bin/env python3
"""Story animation for note 0.12, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [("Before path length?","local preference","Policy."),("Which prefix wins?","most specific","Forwarding."),("RPKI stops leaks?","not alone","Filters too."),("DNS failover limit?","caching","Time to live."),("Each of three regions?","half the peak","At least.")], quiz=True)
    d.cards("One more", [("QUIC runs where?","over UDP, in the app","Easy to change."),("RDMA lives where?","in the card","Data centre."),("2021 outage?","routes withdrawn","Names failed.")], quiz=True)
    d.end("Practise", ["Change preferences and predict","Add a shorter path with lowest preference","Say why it still loses"], "Explain 2008 and 2021 in your words.")


run(build)
