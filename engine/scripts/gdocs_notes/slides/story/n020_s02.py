#!/usr/bin/env python3
"""Story animation for note 0.20, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("You send a valuable letter", [
        ("Lock", "secrecy", "You lock it in a box."),
        ("Seal", "integrity", "You seal it, so any opening shows."),
        ("ID card", "identity", "You check the receiver's card."),
        ("Trusted office", "issued it", "You trust it because an office you trust made it.")])
    d.seq("A copied card is not enough", ("You", "Receiver"), [
        (0, "show me your card", "You ask for the card."),
        (1, "here it is", "A thief could copy it."),
        (0, "answer this secret question", "You ask what only the real holder can do."),
        (1, "answered", "That is proving you hold the private key.")])
    d.end("Where the story stops", ["A fresh lock is made for every visit.", "Couriers still see the destination and size."],
          "Check the card before you hand over the box.")


run(build)
