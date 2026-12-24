#!/usr/bin/env python3
"""Story animation for note 0.18, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Choose by how often things change", [
        ("TTL one day", "Stable records", "Low load, slow changes."),
        ("TTL 1 to 5 minutes", "Moves, failover", "Quick changes, more queries."),
        ("GeoDNS", "Global audience", "Depends on the resolver's place."),
        ("Two providers", "High availability", "Survives an outage, needs sync."),
        ("DNSSEC", "Sensitive domains", "Protects answers, keys to manage.")], colour=ACCENT)
    d.end("A sensible default", ["A moderate TTL.", "Two or more authoritative servers.", "Automated zone changes."],
          "Add more only when a requirement asks.")
    d.end("Write it down", ["Who owns the domain and renewal.", "What each record is for.", "Review when users spread."],
          "Remove records nobody can explain.")


run(build)
