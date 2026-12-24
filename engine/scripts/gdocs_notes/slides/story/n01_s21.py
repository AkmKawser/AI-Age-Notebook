#!/usr/bin/env python3
"""Story animation for note 0.1, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Can you say it?", [
        ("3 ingredients?", "devices, paths, rules", "Name them."),
        ("2 PCs, 1 cable?", "yes, a network", "Is it a network?"),
        ("6 devices, mesh?", "15 cables", "Count each pair."),
        ("6 devices, switch?", "6 cables", "One each.")], quiz=True)
    d.cards("Two more", [
        ("Your browser is?", "a client", "It asks."),
        ("Own address, Windows?", "ipconfig", "Type it in a terminal.")], quiz=True)
    d.end("The last test", ["Explain it to a friend.", "Use only your home router.", "If they follow, you know it."], "Teaching it proves it.")


run(build)
