#!/usr/bin/env python3
"""Story animation for note 0.27, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Books and guides", [("[1] Stallings","network security","The textbook."),("[2] NIST 800-41","firewall policy","Official guidance."),("[3] Cheswick et al","firewalls","The classic book."),("[4][5] RFC 4301, 7296","IPsec and IKE","The protocols.")])
    d.cards("More sources", [("[6] WireGuard paper","modern VPN","By Donenfeld."),("[7] NIST 800-207","zero trust","The architecture."),("[8]-[11] Product docs","PostgreSQL, bind, Redis","Real settings."),("[12]-[14] Definitions","RFCs and glossary","Official words.")])
    d.end("Check the claims", ["Each number points to a source","Read your provider's rules"], "Now you can decide who reaches what.")


run(build)
