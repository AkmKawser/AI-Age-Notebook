#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cols("Beginner surprises", ("You think", "In fact"), [
        ("STUN is enough", "Some need TURN", "Hotel networks."),
        ("Signalling included", "You build it", "Not in WebRTC."),
        ("TCP is safer", "Waiting is worse", "Late is useless."),
        ("No servers", "Signalling, relay", "Still needed."),
        ("Mesh scales", "Uploads explode", "Demo had three.")])
    d.end("Budget a relay early", ["Office tests pass, hotels fail.", "Design for a refused microphone too."],
          "Real customers find these first.")


run(build)
