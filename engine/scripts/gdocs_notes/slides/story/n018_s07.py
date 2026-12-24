#!/usr/bin/env python3
"""Story animation for note 0.18, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Who does what", [
        ("Stub resolver", "In your device", "It only asks."),
        ("Recursive resolver", "Searches and caches", "It walks the tree."),
        ("Root servers", "Point to .com", "The top of the tree."),
        ("TLD servers", "Point to yours", "They know who owns a name."),
        ("Authoritative server", "Holds your records", "It gives the real answer."),
        ("Cache", "Saves the work", "Stored answers.")], colour=ACCENT)
    d.cards("If one fails", [
        ("Resolver", "Users cannot resolve", "Your users see no names."),
        ("Root", "Caches still work", "Cached answers keep the net going."),
        ("Your server", "Your names vanish", "Nobody can find you.")])
    d.end("Do not rely on one machine", ["Use two or more authoritative servers.", "Put them in different places.", "The 13 root letters are many machines."],
          "DNS is a program running on real hardware.")


run(build)
