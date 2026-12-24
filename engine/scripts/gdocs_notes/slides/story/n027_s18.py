#!/usr/bin/env python3
"""Story animation for note 0.27, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Often confused", [("Proxy","relays for a client","Application level."),("IDS and IPS","detect or block","Looks for patterns."),("WAF","reads web requests","Sees what a firewall cannot."),("DMZ","zone for exposed","A design, not a device."),("SASE","cloud delivered","Several functions.")])
    d.cards("Who versus what", [("Network rule","who can connect","Knows nothing of queries."),("Database role","what you may do","After login."),("Encryption at rest","stored files","Not live access."),("Audit log","evidence","Records only.")])
    d.end("No single control", ["Network rules keep strangers out","Roles limit those inside"], "Write down what still gets through.")


run(build)
