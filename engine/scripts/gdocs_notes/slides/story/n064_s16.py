#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("3 AM failures", [
        ("Relay region down", "Hard networks", "Shift region."),
        ("Signalling overload", "New calls", "Add capacity."),
        ("Credentials expired", "All relayed", "Issue new."),
        ("Forwarder crash", "Its meetings", "Move rooms.")])
    d.chain("Look in this order", [
        ("Start or drop?", "which", "First question."),
        ("Signalling", "check", "Can people join?"),
        ("Relay", "credentials", "Healthy?"),
        ("Region", "network type", "Compare.")])
    d.end("One number to watch", ["Share of attempts where media actually flowed.", "Alert when it falls."],
          "People are speaking, so they notice at once.")


run(build)
