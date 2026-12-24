#!/usr/bin/env python3
"""Story animation for note 0.1, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Pick the simplest that works", [
        ("One machine", "when load is small", "Your tool has few users: keep it on one machine."),
        ("Local network", "one is not enough", "You add machines and must handle timeouts."),
        ("Many regions", "users worldwide", "You gain closeness and pay in delay between regions."),
        ("Wired or wireless", "stay put or move", "Servers use cables. Phones use radio.")])
    d.cols("Every connection", ("You gain", "You pay"), [
        ("Sharing", "Delay", "Your machines can share work."),
        ("More capacity", "Failure", "Each new hop can fail."),
        ("Survive a dead machine", "Attackers", "Each new connection is also a way in.")])
    d.end("Before adding a hop, ask", ["How long may it take?", "What if it fails?", "Who may use it?"], "Put speed, failure and safety in the first drawing.")


run(build)
