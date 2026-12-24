#!/usr/bin/env python3
"""Story animation for note 0.6, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cols("What goes wrong", ("Mistake", "Truth"), [
        ("Socket for everything", "News fits events", "Keep it simple."),
        ("No heartbeat", "Lines get dropped", "Real networks."),
        ("Retry at once", "Stampede", "Add jitter."),
        ("Memory only", "Offline lose", "Store first."),
        ("No queue limit", "Memory fills", "Slow phones.")])
    d.chain("During a deploy", [
        ("Deploy", "drops lines", "Servers restart."),
        ("Thousands", "return together", "No jitter."),
        ("Login", "overloaded", "A second failure.")])
    d.end("Test like your users", ["Poor networks and old phones.", "Write down every proxy timeout."],
          "The shortest timeout sets your heartbeat.")


run(build)
