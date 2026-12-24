#!/usr/bin/env python3
"""Story animation for note 0.18, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [
        ("IPv6 record?", "AAAA", "Four As."),
        ("Mail record?", "MX", "Mail exchange."),
        ("Port?", "53", "UDP and TCP."),
        ("Real answer from?", "Authoritative server", "The owner.")], quiz=True)
    d.cards("More", [
        ("CNAME at apex?", "No", "It cannot sit with others."),
        ("Missing name?", "Cached too", "Negative caching."),
        ("Walks the tree?", "Recursive resolver", "For you."),
        ("One address, many cities?", "Anycast", "Routing.")], quiz=True)
    d.end("Try it yourself", ["Run nslookup on a site you use.", "Use dig with trace.", "Look up a domain's MX records."],
          "If one was hard, draw the walk again.")


run(build)
