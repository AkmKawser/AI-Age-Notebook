#!/usr/bin/env python3
"""Story animation for note 0.18, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("One file for the whole network", [
        ("New machine", "you add it", "You add one computer to an early network."),
        ("Edit the file", "names + numbers", "Someone edits the one file that lists every name."),
        ("Send it out", "to everyone", "Every computer has to copy the new file."),
        ("Too big", "cannot keep up", "As the network grows, this stops working.")])
    d.cards("Three problems", [
        ("Names vs numbers", "Look the number up", "You type a name, but a packet needs a number."),
        ("A service moves", "Change the record", "Users keep the same name after a move."),
        ("Billions of asks", "Share and cache", "No single server can answer them all.")])
    d.end("A shared, layered, cached directory", ["Each owner keeps its own records.", "Others remember answers for a while.", "Name first, then number."],
          "That directory is DNS.")


run(build)
