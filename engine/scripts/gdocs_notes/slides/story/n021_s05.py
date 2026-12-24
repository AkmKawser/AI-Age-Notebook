#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your web page asks for more", [
        ("One file", "one connection", "Your browser opens a connection, gets one file and closes."),
        ("Fifty files", "50 handshakes", "For fifty files it pays for fifty handshakes."),
        ("Keep open", "reuse", "So it keeps the connection open and reuses it.")])
    d.chain("Now your service gets busy", [
        ("Pool", "ready links", "Your service keeps a pool of open connections to the database."),
        ("Spike", "many users", "Suddenly many users arrive."),
        ("Limit", "others wait", "The pool has a size limit, so extra requests wait."),
        ("Timeout", "close silent", "Silent connections are closed after a time limit.")])
    d.end("One new idea per problem", ["Reuse beats reopening.", "Every pool needs a size.", "Every wait needs a timeout."],
          "A tiny handshake becomes a design factor at scale.")


run(build)
