#!/usr/bin/env python3
"""Story animation for note 0.18, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("3 AM: what you see", [
        ("Domain expired", "Renew, then wait", "All lookups fail."),
        ("Provider outage", "Second provider", "New users time out."),
        ("Bad zone push", "Roll back", "Records are wrong or missing."),
        ("DNSSEC key mistake", "Fix signatures", "Only some users fail."),
        ("Stale app pool", "Restart, re-resolve", "Calls go to the old address."),
        ("One resolver down", "They switch", "Only some users complain.")])
    d.chain("Look in this order", [
        ("Owner server", "true answer", "You ask the authoritative server first."),
        ("Resolvers", "cached answers", "Then several public resolvers."),
        ("Domain", "expiry, NS", "Then expiry and delegation."),
        ("Last change", "the zone", "Then what changed last.")])
    d.end("Failures spread wide and fade slowly", ["Keep a written copy of records.", "Alert on domain and certificate expiry.", "Put your status page on another domain."],
          "Caches hide the start and delay the recovery.")


run(build)
