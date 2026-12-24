#!/usr/bin/env python3
"""Story animation for note 0.20, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cols("What people think, what is true", ("You think", "In fact"), [
        ("Padlock = safe site", "Private, named link", "A fraud can have one."),
        ("TLS hides the site", "Address still visible", "A watcher sees who you contact."),
        ("Checks off in testing", "Reaches production", "The costliest mistake."),
        ("Encrypted = verified", "Separate check", "Both must be on.")])
    d.cols("Four more", ("You think", "In fact"), [
        ("Renew once", "Every period", "Automate it."),
        ("Edge covers all", "Inside may be plain", "Check each link."),
        ("Self-signed is fine", "Nobody vouches", "Use a private authority."),
        ("0-RTT is free", "Can be replayed", "Never for payments.")])
    d.end("Explain the padlock", ["It says the line is private.", "It says nothing about whether the shop delivers."],
          "Give test systems real certificates from a private authority.")


run(build)
