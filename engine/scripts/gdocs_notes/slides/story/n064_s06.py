#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Design around delay", [
        ("Requirements", "Delay and group size", 2, "Two people or two hundred?"),
        ("High-level design", "Which servers?", 3, "Relay, forwarder, gateway."),
        ("Application", "Who is in the room?", 4, "Signalling and state."),
        ("Low-level design", "Codecs and buffers", 5, "How much buffering?")])
    d.cards("Delay and money", [
        ("About 150 ms", "One way", "For natural speech."),
        ("Servers nearby", "Less delay", "Place them close."),
        ("Relayed calls", "Cost bandwidth", "Budget them early.")])
    d.end("Watching is different from talking", ["For thousands of viewers, HTTP streaming is often cheaper.", "They can accept seconds of delay."],
          "Set the delay budget first.")


run(build)
