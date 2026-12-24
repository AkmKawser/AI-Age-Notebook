#!/usr/bin/env python3
"""Story animation for note 0.18, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Answer before you press Next", [
        ("Recursive resolver?", "Asks servers in turn", "It does the search."),
        ("TTL?", "Time it may be cached", "Seconds."),
        ("A or CNAME?", "Address or alias", "One is a number, one a name."),
        ("DNSSEC protects?", "Answer is genuine", "Not privacy.")], quiz=True)
    d.cards("Harder ones", [
        ("DoH protects?", "Question on the way", "Up to the resolver."),
        ("Why hours?", "Caches hold old answer", "The old TTL."),
        ("Anycast?", "One address, many places", "Routing picks one."),
        ("Region fails?", "Checks, routing, spare", "Plan all three.")], quiz=True)
    d.chain("What happens when you type a name?", [
        ("Lookup", "three caches", "Browser, system, resolver."),
        ("Connect", "to address", "Then you connect."),
        ("Encrypt", "check name", "Then you secure the line."),
        ("Request", "get page", "Then you ask for the page.")])
    d.end("A strong answer", ["Walk root to owner server.", "Name the caches.", "State one limit: not instant."],
          "For a failure, start from what the user sees.")


run(build)
