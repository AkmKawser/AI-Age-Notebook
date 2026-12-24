#!/usr/bin/env python3
"""Story animation for note 0.18, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Neighbours of DNS", [
        ("Hosts file", "Local, wins first", "One machine behaves differently."),
        ("mDNS", "One local link", "Names without a server."),
        ("Load balancer", "After the address", "It spreads the requests."),
        ("CDN", "Content near you", "Often reached by a DNS name."),
        ("Service discovery", "Finds instances", "It can be faster than DNS.")], colour=ACCENT)
    d.chain("They work together", [
        ("DNS", "front door", "The name picks the front door."),
        ("CDN", "nearby copy", "The content network answers near you."),
        ("Load balancer", "picks the room", "It picks one server.")])
    d.end("A handy trick", ["Point one machine at the new server.", "Test it before the switch.", "Remove the line afterwards."],
          "A forgotten hosts line explains many strange bugs.")


run(build)
