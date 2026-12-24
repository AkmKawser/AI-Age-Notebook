#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The parts and what they do", [
        ("Ports", "Pick the programs", "Ports are numbers at both ends."),
        ("Sequence numbers", "Order, detect loss", "Each byte has a position."),
        ("Acknowledgements", "Say what arrived", "They stop useless repeats."),
        ("Flags", "Open and close", "SYN, ACK, FIN and RST control the life."),
        ("Window", "Slows a fast sender", "The receiver says how much room it has."),
        ("Buffers", "Hold data in transit", "Each side keeps data in memory.")], colour=ACCENT)
    d.cards("When a part is wrong", [
        ("Wrong port", "Refused or wrong service", "You reach no program, or the wrong one."),
        ("Lost ACKs", "Needless resends", "The sender repeats data for nothing."),
        ("Bad flags", "Stuck connection", "The connection never finishes."),
        ("Full window", "Everything stalls", "A slow reader stops the sender.")])
    d.end("A few fields do all the work", ["The header is at least 20 bytes.", "It travels inside the IP packet.", "Your network card delivers, software listens."],
          "Every piece carries these fields.")


run(build)
