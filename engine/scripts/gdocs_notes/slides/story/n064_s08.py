#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("From click to voice", ("You", "Friend"), [
        (0, "allow microphone", "The browser asks you."),
        (0, "offer", "Through the signalling server."),
        (1, "answer", "Both gather candidates."),
        (0, "ICE tests pairs", "One is chosen."),
        (1, "encrypted media", "Keys first, then voice.")])
    d.chain("Things that happen later", [
        ("Trickle ICE", "send early", "Candidates go as found."),
        ("Wi-Fi to mobile", "restart ICE", "The call continues."),
        ("Hang up", "signal", "Camera and mic released.")])
    d.end("Faster starts", ["Do not wait for all candidates."],
          "Each stage follows the last.")


run(build)
