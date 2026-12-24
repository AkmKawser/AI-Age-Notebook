#!/usr/bin/env python3
"""Story animation for note 0.6, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("Alice messages Bob", ("Alice side", "Bob side"), [
        (0, "open secure socket", "Both connect, on different servers."),
        (0, "save message", "First store it."),
        (0, "publish to Bob", "The channel carries it."),
        (1, "write to socket", "Bob's server delivers."),
        (1, "received", "Bob's app confirms.")])
    d.chain("If Bob is offline", [
        ("No socket", "kept in store", "Nothing is lost."),
        ("Bob returns", "asks", "Send everything after number N."),
        ("Catch up", "done", "He is current again.")])
    d.end("Save before you send", ["A crash after sending cannot erase history.", "Numbers let clients resume."],
          "Order of steps matters.")


run(build)
