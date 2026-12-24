#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("3 AM: what you see", [
        ("Port exhaustion", "Reuse and pool", "Outbound calls fail with address errors."),
        ("Backlog full", "Accept faster", "New users see connect delays."),
        ("Pool exhausted", "Fix leaks, size it", "Requests of one service wait."),
        ("Dead peer", "Timeouts, keepalives", "Stuck requests pile up."),
        ("SYN flood", "SYN cookies, filter", "Many half-open connections appear.")])
    d.chain("Find the cause in order", [
        ("Count", "by state", "First, you count connections by state."),
        ("Who closes", "first?", "Then you find which side closes first."),
        ("Timeouts", "both ends", "Then you check the timeouts on both ends."),
        ("Slow code", "holding links", "Last, you look for slow code.")])
    d.cols("Two waiting states", ("CLOSE-WAIT", "TIME-WAIT"), [
        ("The other side closed", "You closed first", "Read who closed."),
        ("Your code forgot close()", "Usually normal", "Many CLOSE-WAIT entries point to a bug of yours.")])
    d.end("Pool size", ["Too small: requests queue.", "Too large: the database is overwhelmed."],
          "Set timeouts for connect, read and pool wait.")


run(build)
