#!/usr/bin/env python3
"""Story animation for note 0.20, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Thousands of certificates", [
        ("ACME", "Automatic issue", "No person needed."),
        ("Transparency logs", "Public record", "Spot one you did not ask for."),
        ("Private authority", "Short-lived", "For inner services."),
        ("Hardware module", "Key cannot be copied", "Signing happens inside."),
        ("Pinning", "Expected keys only", "A mistake locks everyone out.")], colour=ACCENT)
    d.chain("Each certificate has a life", [
        ("Request", "owner", "Someone asks for it."),
        ("Deploy", "install", "Someone installs it."),
        ("Watch", "date", "Someone watches its date."),
        ("Renew", "remove old", "Someone renews and removes the old key.")])
    d.end("Name an owner for every step", ["Write a short runbook.", "Encryption in transit does not protect stored data."],
          "A forgotten step is the usual cause of an outage.")


run(build)
