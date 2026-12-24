#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Answer before Next", [
        ("Why UDP?", "Late data is useless", "Speed wins."),
        ("STUN does?", "Your public address", "A question."),
        ("TURN when?", "No direct path", "Relay."),
        ("ICE does?", "Tests and picks", "Best pair.")], quiz=True)
    d.cards("Groups and more", [
        ("Group calls?", "Forwarding server", "Not mesh."),
        ("Why not TCP?", "One late packet blocks", "Newer wait.")], quiz=True)
    d.end("A strong answer separates", ["Signalling from media.", "Estimate relay bandwidth.", "Show calls, bitrate, relay share."],
          "Your server may never see the media.")


run(build)
