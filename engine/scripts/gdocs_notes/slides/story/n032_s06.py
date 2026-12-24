#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Where you choose a protocol", [
        ("Requirements", "Who must connect?", 2, "You start with users, partners and devices."),
        ("High-level design", "What sits in front?", 3, "You add gateways and brokers."),
        ("Application architecture", "Request or publish?", 4, "This is the main level: pick the protocol."),
        ("Low-level design", "Which versions and limits?", 5, "You set headers and timeouts.")])
    d.chain("A gateway can translate", [
        ("Outside", "HTTP", "Your users speak HTTP."),
        ("Gateway", "translates", "The gateway changes the language."),
        ("Inside", "gRPC", "Your services speak another one.")])
    d.end("Write down the open doors", ["Each port facing the Internet.", "Why it is open.", "Firewalls must allow it."],
          "Protocol choice shapes clients, firewalls and servers.")


run(build)
