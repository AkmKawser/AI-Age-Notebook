#!/usr/bin/env python3
"""Story animation for note 0.20, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("3 AM: what fails", [
        ("Expiry", "Renew, reload", "Everyone warned at once."),
        ("Key leak", "Revoke, replace", "Trust is broken."),
        ("Authority distrusted", "Move to another", "All its certificates."),
        ("Protocol change", "Restore, plan", "Old clients fail."),
        ("Wrong chain", "Fix it", "Some clients fail."),
        ("Client clock", "Correct it", "Valid seen as expired.")])
    d.chain("Look in this order", [
        ("What is sent?", "server", "See what the server really sends."),
        ("Dates, names", "certificate", "Check them."),
        ("What changed?", "deploys", "Check recent changes."),
        ("Elsewhere", "other network", "Test from another network.")])
    d.end("Be ready before it happens", ["Alert well before expiry.", "Test the renewal, not only the certificate.", "Practise replacing a key once."],
          "Tell users the truth quickly.")


run(build)
