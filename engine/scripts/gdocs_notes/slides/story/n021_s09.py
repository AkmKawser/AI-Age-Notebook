#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your team sees thousands of TIME-WAIT", [
        ("New link", "every request", "Your service opens a new connection for every request."),
        ("Close", "after reply", "It closes it after the reply."),
        ("TIME-WAIT", "piles up", "Each closed connection waits for a while."),
        ("Ports run out", "to that API", "Under load the temporary ports run short."),
        ("Errors", "cannot connect", "New connections now fail.")])
    d.cols("Two ways to react", ("Force it", "Fix it"), [
        ("Cut the waiting time", "Reuse connections", "You can attack the symptom, or remove the cause."),
        ("Risky settings", "Waiting count falls", "Reuse means fewer closes, so fewer entries.")])
    d.end("What to notice", ["TIME-WAIT is normal protection.", "Close less often: reuse.", "The side that closed is the one waiting."],
          "Look with ss -tan on Linux, or netstat -ano on Windows.")


run(build)
