#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your bank transfer crosses a careless network", [
        ("Your app", "send 500", "You tap Send. Your app gives the message to the network."),
        ("Lost", "one piece", "The network only tries. One piece of your message can vanish."),
        ("Twice", "a repeat", "Another piece can arrive two times."),
        ("Late", "wrong order", "A third piece can arrive after a later one.")])
    d.cards("Three things you still need", [
        ("Which program?", "A port number", "Your computer runs many programs. The bytes need the right one."),
        ("Did it arrive?", "A confirmation", "The other side must tell you what reached it."),
        ("Start and end?", "Fixed rules", "Both sides must agree when the talk starts and stops.")])
    d.end("TCP does the repairs once", ["Ports pick the program.", "Numbers keep the bytes in order.", "Lost bytes are sent again."],
          "Your program writes. TCP makes it arrive in order, or reports an error.")


run(build)
