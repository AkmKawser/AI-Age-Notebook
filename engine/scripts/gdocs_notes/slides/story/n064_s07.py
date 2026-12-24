#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Parts, and failure", [
        ("Signalling", "Introduces", "No new calls."),
        ("STUN", "Your address", "Fewer direct calls."),
        ("TURN", "Relays media", "Hard networks fail."),
        ("Forwarder", "Copies to group", "Group drops."),
        ("Gateway", "Phone network", "No phone calls."),
        ("Client", "Captures, plays", "One person silent.")], colour=ACCENT)
    d.chain("Protect your relay", [
        ("New call", "new login", "Short-lived credentials."),
        ("TURN", "checks", "Strangers are refused."),
        ("Daily watch", "bandwidth", "A rise is a bill.")])
    d.end("An open relay costs you", ["Strangers will use it.", "You pay for it."],
          "Require credentials.")


run(build)
