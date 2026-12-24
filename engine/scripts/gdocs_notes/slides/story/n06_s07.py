#!/usr/bin/env python3
"""Story animation for note 0.6, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The parts, and failure", [
        ("Gateway", "Keeps connections", "No one connects."),
        ("Connection server", "Holds sockets", "Its users drop."),
        ("Registry", "Who is where", "Messages go astray."),
        ("Shared channel", "Server to server", "Cross delivery stops."),
        ("Message store", "History", "Offline users lose messages.")], colour=ACCENT)
    d.chain("Lines cost memory", [
        ("100,000 lines", "quiet", "Even silent lines cost."),
        ("Memory", "plan it", "Each keeps a record."),
        ("Open files", "limit", "The system has a ceiling.")])
    d.end("Each server subscribes for its own", ["The registry can be a table or the subscriptions.", "History lives in the store."],
          "Know which part failed.")


run(build)
