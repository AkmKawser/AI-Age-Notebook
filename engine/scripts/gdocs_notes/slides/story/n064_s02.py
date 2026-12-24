#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("You arrange to meet Sam", ("You", "Mutual friend"), [
        (0, "tell Sam I want to meet", "The friend carries the news."),
        (1, "here are Sam's ways", "Flat, cafe or post box."),
        (0, "I try each way", "Until one works."),
        (1, "I step away", "Now you talk directly.")])
    d.cols("Story and system", ("Story", "Call"), [
        ("Mutual friend", "Signalling server", "Only arrangements."),
        ("Ways to reach you", "Candidates", "Several."),
        ("Go-between", "TURN relay", "Costs effort."),
        ("Trying ways", "ICE", "Far faster than people.")])
    d.end("The introducer leaves", ["It swaps details only.", "Not the conversation."],
          "A go-between carries every sentence.")


run(build)
