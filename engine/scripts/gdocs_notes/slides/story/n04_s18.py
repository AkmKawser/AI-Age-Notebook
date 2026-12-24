#!/usr/bin/env python3
"""Story animation for note 0.4, section 18. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words that sound alike", [
        ("Protocol stack", "The running code", "Your computer's stack is software, not the diagram."),
        ("Tunnelling", "A packet in a packet", "Your VPN adds layers on purpose."),
        ("Multiplexing", "Many share one path", "Your many tabs share one network link."),
        ("Middleware", "Software in between", "It sits above transport, between programs."),
        ("Abstraction", "Simple face, hidden work", "Layers are one use of this idea.")])
    d.cols("Segment or datagram?", ("TCP stream", "UDP datagram"), [
        ("Called a segment", "Called a datagram", "You meet two names for two transports."),
        ("Your messages may be split", "One send, one receive", "UDP keeps your message in one piece."),
        ("Lost data is resent", "Lost means nothing arrives", "With UDP the server gets the whole thing or nothing.")])
    d.chain("The unit names, top to bottom", [
        ("Segment", "transport", "Your computer makes a segment."),
        ("Packet", "network", "It puts the segment in a packet."),
        ("Frame", "one link", "It puts the packet in a frame that lives on one link only.")])


run(build)
