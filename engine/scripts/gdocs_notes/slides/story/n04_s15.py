#!/usr/bin/env python3
"""Story animation for note 0.4, section 15. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Where the words come from", [
        ("Layer", "from lay", "Think of bricks: each course rests on the one below."),
        ("Capsule", "small container", "Encapsulation means putting something inside a capsule."),
        ("Header", "the head", "A header sits at the front of your data.")])
    d.timeline("How the layers got their names", [
        ("1974", "Cerf and Kahn design", "Vint Cerf and Bob Kahn describe how to join packet networks."),
        ("1980", "UDP", "Jon Postel writes down UDP."),
        ("1981", "IP and TCP", "The documents for IP and TCP are published."),
        ("1983", "ARPANET moves", "The ARPANET network moves to TCP/IP."),
        ("1984", "OSI model", "ISO publishes the seven-layer OSI model."),
        ("1989", "Host rules", "A standard describes the layers each Internet computer needs."),
        ("2022", "TCP updated", "The TCP rules are gathered into one new document.")])
    d.end("Section 15 in one picture", ["OSI: Open Systems Interconnection", "TCP/IP: named after two protocols",
          "The seven-layer words survived."], "Most OSI protocols were not adopted, but you still use its numbers.")


run(build)
