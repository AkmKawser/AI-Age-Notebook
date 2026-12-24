#!/usr/bin/env python3
"""Story animation for note 0.4, section 16. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("3 AM: your phone rings, the site is slow", [
        ("Symptom", "slow pages", "You see slow pages and a stuck upload."),
        ("First ask", "what changed?", "You ask what changed tonight."),
        ("Find", "lowest layer", "You find the lowest layer that shows an error."),
        ("Cause", "one bad cable", "You find one link that loses data."),
        ("Fix low first", "then check above", "You replace the cable before you touch anything above it.")])
    d.cards("Faults you may meet: what do you do?", [
        ("Bad cable, layer 1", "Replace it", "You see errors rise on one link."),
        ("Switch loop, layer 2", "Disable a port", "Your network floods and stalls."),
        ("Wrong route, layer 3", "Withdraw it", "Some users cannot reach you."),
        ("Big transfers hang", "Lower the MSS", "Small requests work, but your large ones hang.")], quiz=True)
    d.cards("Faults higher up", [
        ("Ports used up", "Reuse connections", "Your server cannot open new connections."),
        ("Window too small", "Read faster", "Your transfer crawls. Let the receiver take more."),
        ("Certificate expired", "Renew, automate", "Your users see handshake errors.")], quiz=True)
    d.cols("Read two clues in a capture", ("What you see", "What it suggests"), [
        ("SYN, no reply", "Host filtered or down", "Your computer asks, and nobody answers."),
        ("SYN, then RST", "Nothing listens there", "The server answers at once: nothing listens on that port.")])
    d.end("Section 16 in one picture", ["Ask what changed.", "Find the lowest failing layer.",
          "Fix that one first."], "One low fault shows up as many symptoms higher up.")


run(build)
