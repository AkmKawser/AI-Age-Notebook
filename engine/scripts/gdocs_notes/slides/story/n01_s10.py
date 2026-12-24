#!/usr/bin/env python3
"""Story animation for note 0.1, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Where you meet the network", [
        ("Website or app", "watch: far-away delay", "Your users far away wait longer."),
        ("Service and database", "watch: timeouts", "Your service must stop waiting on a silent database."),
        ("Payments", "watch: double charge", "Your retry must not charge the customer twice."),
        ("Video call", "watch: loss and delay", "In a call, a late piece is as bad as a lost one.")])
    d.chain("Words that mean: network", [
        ("Slow", "why?", "A user says it is slow."),
        ("Timed out", "no reply", "The log says timed out."),
        ("Cannot connect", "no path", "The app says it cannot connect."),
        ("Works on mine", "first network", "It works on one laptop and fails between two.")])
    d.end("When you do not need it", ["Two functions in one program need no network.", "Adding one makes them slower.", "It also adds a new way to fail."], "Use a network only between separate processes.")


run(build)
