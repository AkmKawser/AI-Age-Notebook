#!/usr/bin/env python3
"""Story animation for note 0.20, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("The handshake, when you open a site", ("Browser", "Server"), [
        (0, "methods, random part, site name", "You say what you support and which site you want."),
        (1, "random part, certificate, signature", "The server proves it holds the key."),
        (0, "checks name, dates, chain", "Your browser checks the card."),
        (1, "same shared secret on both", "A watcher cannot work it out."),
        (0, "encrypted data", "Now fast encryption carries everything.")])
    d.cards("Three words that matter", [
        ("Forward secrecy", "Old traffic stays safe", "A stolen server key does not open it."),
        ("mTLS", "Both show certificates", "Good between services."),
        ("0-RTT", "Data in first message", "It can be replayed.")])
    d.end("The padlock is not a promise", ["It means private, and the name matches.", "It does not mean the site is honest.", "The server's address is still visible."],
          "HTTPS proves the name and protects the path.")


run(build)
