#!/usr/bin/env python3
"""Story animation for note 0.1, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Every level meets the network", [
        ("Requirements", "Must a reply arrive within 200 ms?", 7, "First you say how fast the reply must be."),
        ("High-level design", "Which machines talk, through which door?", 5, "Then you draw which machines talk. You are here."),
        ("App architecture", "Request and reply, or a live connection?", 4, "Next you pick how each service talks."),
        ("Low-level design", "What if the reply never comes?", 3, "In the code you set timeouts and retries.")])
    d.chain("Look inside one arrow", [
        ("User", "a box", "You draw a user box, an arrow and a server box."),
        ("The arrow", "cables + routers", "That arrow hides cables, routers and delay."),
        ("It can break", "plan for it", "A senior designer asks: how long, how much, and what if it fails?")])
    d.end("Read every arrow as a question", ["How long does it take?", "How much can it carry?", "What happens when it breaks?"],
          "Ask all three about every arrow you draw.")


run(build)
