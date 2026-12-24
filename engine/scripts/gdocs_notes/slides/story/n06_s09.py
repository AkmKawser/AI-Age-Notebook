#!/usr/bin/env python3
"""Story animation for note 0.6, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("You watch your food arrive", ("Rider", "Your screen"), [
        (0, "position", "Sent every few seconds."),
        (0, "publish on order channel", "One topic per order."),
        (1, "marker moves", "An open event stream."),
        (1, "lift: signal lost", "Then you reconnect."),
        (0, "latest position", "Old ones do not matter.")])
    d.cols("Without and with", ("Without", "With"), [
        ("Ask every few seconds", "Updates arrive", "Less waste."),
        ("Same position repeated", "Only changes", "Less load.")])
    d.end("You only watch", ["One way is enough, so events fit.", "Old positions can be dropped.", "Reconnecting is normal."],
          "Direction decides the tool.")


run(build)
