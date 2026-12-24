#!/usr/bin/env python3
"""Story animation for note 0.20, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Parts, and how each fails", [
        ("Certificate", "Name to public key", "Browser warning."),
        ("Private key", "Proves ownership", "Impersonation if stolen."),
        ("Intermediate", "Links to a root", "Some clients fail."),
        ("Trust store", "Trusted roots", "Unknown issuer."),
        ("Cipher suite", "Agreed methods", "No connection.")], colour=ACCENT)
    d.cards("When a key leaks", [
        ("Revocation", "Cancel early", "Checking it is uneven."),
        ("Short lifetimes", "Less time to abuse", "A growing answer."),
        ("Wildcard", "All names one level", "One key, many names.")])
    d.end("Guard the private key", ["Never in source code.", "Never in logs.", "Treat it like the building keys."],
          "Each part can fail on its own.")


run(build)
