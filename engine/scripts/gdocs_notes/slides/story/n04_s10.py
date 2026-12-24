#!/usr/bin/env python3
"""Story animation for note 0.4, section 10. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Your team asks: which layer?", [
        ("Pick a load balancer", "Layer 4 or layer 7", "You choose what the balancer can route on."),
        ("Write firewall rules", "Layers 3 and 4", "You allow traffic by address and port."),
        ("Debug an outage", "Start at layer 1", "You check the cable first, then move up."),
        ("Pick a transport", "TCP or UDP", "You choose completeness or freshness.")])
    d.cards("The error message tells you the layer", [
        ("No link light", "Layer 1", "You see a dark port light: check the cable."),
        ("No route to host", "Layer 3", "Your computer finds no way to that address."),
        ("Connection refused", "Layer 4", "The server says nothing listens on that port."),
        ("Error page", "Layer 7", "The web program answered, but with an error.")], quiz=True)
    d.cols("Choose how to send", ("All must arrive: TCP", "Newest matters: UDP"), [
        ("Firmware update", "Temperature each second", "You send an update with TCP, and a sensor reading with UDP."),
        ("Payment record", "Live position", "A lost payment hurts. An old position does not matter."),
        ("A file", "Voice", "Ask what happens if a piece is lost.")])
    d.end("Section 10 in one picture", ["Name the layer before you name the fix.", "Read the error to find the layer.",
          "Let the need pick the protocol."], "A web developer works at the top and goes down only when something breaks.")


run(build)
