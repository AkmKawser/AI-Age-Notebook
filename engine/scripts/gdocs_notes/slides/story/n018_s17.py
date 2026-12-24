#!/usr/bin/env python3
"""Story animation for note 0.18, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cols("What people think, what is true", ("You think", "In fact"), [
        ("Changes are immediate", "Caches keep old ones", "You see the new, a colleague the old."),
        ("CNAME at the apex", "Not allowed", "Learn the rule before you design names."),
        ("DoH hides browsing", "Resolver still sees", "Addresses still show."),
        ("One server is enough", "Single point of failure", "Use more.")])
    d.cols("Four more", ("You think", "In fact"), [
        ("Clients obey TTL", "Some cache longer", "Check your programs."),
        ("One name, one server", "Maybe many places", "The answer can vary."),
        ("Page fails: server down", "Name may not resolve", "Check the name first."),
        ("Tiny TTL is free", "More load and delay", "Every short life means more questions.")])
    d.end("Check the TTL before you blame the change", ["The domain and hosting are separate services."],
          "Both users can be right for a while.")


run(build)
