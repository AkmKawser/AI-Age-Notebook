#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cols("What people think, what is true", ("You think", "In fact"), [
        ("One send = one read", "TCP is a stream", "A message can arrive in two pieces."),
        ("TIME-WAIT is a bug", "Normal protection", "Do not force it away."),
        ("TCP encrypts", "It does not", "Add TLS for secrets."),
        ("Ping tests the port", "Ping is not TCP", "Ping uses ICMP.")])
    d.chain("The one that costs money", [
        ("send()", "no error", "Your send call returns without an error."),
        ("Buffer", "data waits", "The bytes may still sit in a buffer."),
        ("Crash", "never read", "The other program may never read them."),
        ("Reply", "the only proof", "Only an answer from the application proves the work was done.")])
    d.end("Write a clear protocol", ["State the length of each message,", "or end it with a clear marker."],
          "Small tests hide these mistakes. Load shows them.")


run(build)
