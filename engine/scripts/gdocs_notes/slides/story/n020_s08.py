#!/usr/bin/env python3
"""Story animation for note 0.20, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("One secure page load", ("Browser", "Server"), [
        (0, "DNS, then TCP", "You find the address and connect."),
        (0, "hello, I want shop.example.com", "That name is SNI."),
        (1, "here is that certificate", "The server picks the matching one."),
        (0, "name, dates, chain ok", "Your browser checks it."),
        (1, "request and reply, encrypted", "Then data flows.")])
    d.end("Good to know", ["SNI lets one address serve many sites.", "Later visits can resume and skip steps.", "A wrong name stops before any secret leaves."],
          "The first visit does the most work.")


run(build)
