#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Bytes arrive. What do they mean?", [
        ("TCP", "moves bytes", "Your program receives bytes from another one."),
        ("Where does it end?", "structure", "You cannot tell where a request ends."),
        ("Did it work?", "errors", "You cannot tell how an error is reported."),
        ("Agree", "a protocol", "So both sides follow one written agreement.")])
    d.cards("Different jobs, different habits", [
        ("Web page", "Ask and get", "You ask, the server answers."),
        ("Email", "Store and forward", "The reader can be away."),
        ("Sensor", "Tiny readings", "It sends for years."),
        ("Two companies", "Same rules", "Their programs can still work together.")])
    d.end("Transport carries, protocol means", ["It fixes the messages.", "It fixes their order.", "It fixes what errors mean."],
          "That agreement is an application protocol.")


run(build)
