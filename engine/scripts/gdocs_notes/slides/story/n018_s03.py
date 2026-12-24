#!/usr/bin/env python3
"""Story animation for note 0.18, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words in every DNS guide", [
        ("Domain name", "shop.example.com", "A name in a tree."),
        ("Zone", "One owner's part", "The part one owner controls."),
        ("Record", "One fact", "An A record is one."),
        ("Resolver", "Finds answers", "It does the searching."),
        ("Authoritative server", "Holds the truth", "It owns the real records."),
        ("TLD", ".com, .org", "The top-level ending."),
        ("TTL", "Seconds to keep", "How long a copy may be used."),
        ("Delegation", "Points onward", "Pointing to the next owner.")], colour=ACCENT)
    d.chain("Read a name from right to left", [
        ("root", "the start", "The tree starts at the root."),
        ("com", "ending", "Then comes com."),
        ("example", "you register", "Then the name you pay a registrar for."),
        ("shop", "you create", "Then the part you create yourself.")])
    d.end("Time to live", ["TTL 300 means five minutes.", "The owner of the name chooses it.", "After that the copy is thrown away."],
          "Caching saves time but can show an old answer.")


run(build)
