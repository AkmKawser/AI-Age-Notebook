#!/usr/bin/env python3
"""Story animation for note 0.20, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Other protections", [
        ("SSH", "Remote logins", "Trusts host keys."),
        ("VPN", "A whole tunnel", "Not per application."),
        ("End-to-end", "Server cannot read", "Between users."),
        ("Signed tokens", "Proves claims", "Does not hide them."),
        ("IPsec", "Host to host", "At the network layer.")], colour=ACCENT)
    d.chain("In a chat app", [
        ("You", "TLS", "Your line to the server is protected."),
        ("Server", "cannot read", "End-to-end hides the words from it."),
        ("Friend", "TLS", "Your friend's line is protected too.")])
    d.end("TLS protects the road", ["Not the places at either end.", "Your app still decides who may do what."],
          "An SSH key warning is worth checking, not deleting.")


run(build)
