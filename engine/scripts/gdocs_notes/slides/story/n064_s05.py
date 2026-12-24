#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your help desk grows", [
        ("Same office", "local", "It works at once."),
        ("Customer at home", "add STUN", "The router hid the address."),
        ("Hotel", "add TURN", "Direct is blocked."),
        ("8 people", "forwarder", "Each upload of seven streams was too much."),
        ("Telephones", "SIP gateway", "Phone callers join.")])
    d.end("Add a part when you hit the wall", ["STUN, then TURN, then a forwarder, then a gateway.", "A forwarder sends each viewer a fitting quality."],
          "That forwarder is called an SFU.")


run(build)
