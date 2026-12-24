#!/usr/bin/env python3
"""Story animation for note 0.1, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Answer aloud first", [
        ("What is a network?", "devices, paths, rules", "Start with the three parts."),
        ("Host or node?", "host starts or ends", "Every host is a node."),
        ("Switch or router?", "inside / between", "A switch works inside one network."),
        ("Latency or bandwidth?", "time / amount", "Give an example for each.")], quiz=True)
    d.cards("Two harder ones", [
        ("Why packets?", "share the path", "Only lost pieces are sent again."),
        ("Why is far slow?", "distance + round trip", "8,000 km needs about 80 ms there and back.")], quiz=True)
    d.end("A strong answer", ["Say it short.", "Add one example.", "If unsure, say what you would check."], "Clear beats long.")


run(build)
