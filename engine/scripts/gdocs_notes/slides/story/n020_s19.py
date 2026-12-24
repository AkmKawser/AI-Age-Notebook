#!/usr/bin/env python3
"""Story animation for note 0.20, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Choose by who must trust it", [
        ("Public website", "Automatic certificate", "Renewal automation."),
        ("Many subdomains", "Wildcard", "Shared key risk."),
        ("Internal services", "Private authority", "You run it."),
        ("Service to service", "Mutual TLS", "More certificates."),
        ("Local development", "Local authority", "Install it once."),
        ("Highest protection", "Hardware module", "Cost and delay.")], colour=ACCENT)
    d.end("A sensible default", ["TLS 1.3.", "1.2 only for older clients.", "Switch older versions off."],
          "Record who owns each certificate.")
    d.end("Put it in the design", ["Where does TLS end?", "Does a new domain have a certificate?", "Is it really end to end?"],
          "A load balancer can break end to end.")


run(build)
