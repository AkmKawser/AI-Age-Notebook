#!/usr/bin/env python3
"""Story animation for note 0.20, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Monday: your payment page warns", [
        ("Weekend", "expired", "Your certificate expired."),
        ("Customers", "leave", "They see a warning."),
        ("Reissue", "install chain", "You install a new one and reload."),
        ("Automate", "+ 30-day alert", "So it does not happen next year.")])
    d.seq("Another day: a script fails", ("Your script", "Server"), [
        (0, "connect", "The browser works, the script does not."),
        (1, "leaf certificate only", "openssl s_client shows the gap."),
        (0, "connect again", "You send the full chain."),
        (1, "leaf + intermediate", "Now the script works.")])
    d.end("Fix the cause, keep the check", ["A browser success proves less than it seems.", "Alert on the live certificate.", "Never turn verification off."],
          "The warning is the protection.")


run(build)
