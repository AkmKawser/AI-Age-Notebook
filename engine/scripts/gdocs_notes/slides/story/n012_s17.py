#!/usr/bin/env python3
"""Story animation for note 0.12, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Comforting beliefs", [("Routes around anything","a saying","Policy and mistakes can block."),("Shortest path wins","sounds sensible","Policy comes first."),("RPKI stops all hijacks","security","Origin only."),("DNS failover is instant","record changed","Caches delay it."),("Two regions enough","looks redundant","Needs capacity and data.")])
    d.chain("The cold standby", [("Standby","never loaded","Looks ready."),("Real traffic","arrives at once","It may fail."),("Small steady share","keeps it warm","Watch closely.")])
    d.end("Send it some real traffic", ["Caches and connections stay ready","A standby is only real if used"], "Check yourself against these.")


run(build)
