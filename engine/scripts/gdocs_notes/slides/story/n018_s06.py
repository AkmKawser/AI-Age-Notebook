#!/usr/bin/env python3
"""Story animation for note 0.18, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Where you decide about DNS", [
        ("Requirements", "How fast must failover be?", 2, "You first ask about uptime and regions."),
        ("High-level design", "Names, records, providers", 3, "This is the main level: one or two providers?"),
        ("Application", "How long do clients cache?", 4, "Some programs keep an address too long."),
        ("Low-level design", "What TTL before a move?", 5, "Here you set numbers and timeouts.")])
    d.chain("A long-running program", [
        ("Start", "resolves once", "Your service looks up the name when it starts."),
        ("Keeps it", "for ever", "It never asks again."),
        ("Server moves", "old address", "You move the service."),
        ("Errors", "still calling old", "It keeps calling the old address.")])
    d.end("Treat DNS as a key to the company", ["Keep the zone in version control.", "Decide who may change records.", "Plan what users see if a name fails."],
          "In your drawing, the request starts at the name.")


run(build)
