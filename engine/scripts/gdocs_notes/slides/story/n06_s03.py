#!/usr/bin/env python3
"""Story animation for note 0.6, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words you will use", [
        ("Push", "Server sends unasked", "A new chat message."),
        ("Polling", "Client asks on a timer", "Every two seconds."),
        ("Full duplex", "Both send at once", "A phone call."),
        ("Frame", "Small packet on open line", "One message."),
        ("Heartbeat", "Proves line is alive", "A ping."),
        ("Backpressure", "Slow the sender", "A full queue refuses.")], colour=ACCENT)
    d.cols("Stateless and stateful", ("Stateless", "Stateful"), [
        ("Forgets you", "Remembers your line", "State lives on one machine."),
        ("Any copy answers", "Only the holder can write", "That makes scaling harder.")])
    d.end("Remember the socket", ["A socket is the open end of your connection.", "Only the server holding yours can write to it."],
          "Open connections are state.")


run(build)
