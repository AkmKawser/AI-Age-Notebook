#!/usr/bin/env python3
"""Story animation for note 0.18, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Jobs you give DNS", [
        ("New website", "A or CNAME", "Check the target and TTL."),
        ("Email", "MX and TXT", "SPF, DKIM and DMARC."),
        ("Load balancer", "Alias to its name", "Check the apex rule."),
        ("Failover", "Checked answers", "Old answers stay cached."),
        ("Global service", "Geo answers", "Public resolvers can mislead."),
        ("Prove ownership", "TXT record", "The value must be exact.")], colour=ACCENT)
    d.chain("Is it a DNS problem?", [
        ("Name", "fails", "The name does not open."),
        ("Address", "works", "The number works."),
        ("So: DNS", "look there", "Then the name lookup is the problem."),
        ("nslookup", "or dig", "Ask the question yourself.")])
    d.end("Plan hours ahead", ["Mail without policy records goes to spam.", "Check each change from outside."],
          "Do not count on DNS to move traffic in minutes.")


run(build)
