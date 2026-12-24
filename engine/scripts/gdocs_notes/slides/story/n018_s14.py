#!/usr/bin/env python3
"""Story animation for note 0.18, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Ways DNS is used at scale", [
        ("Anycast", "Same address, many places", "You reach a nearby copy."),
        ("Split-horizon", "Inside sees private", "The answer depends on who asks."),
        ("SVCB / HTTPS records", "How to connect", "They name the protocols."),
        ("Service discovery", "Short TTL, ask again", "Instances come and go.")], colour=ACCENT)
    d.cols("Two ways to reach the nearest", ("GeoDNS", "Anycast"), [
        ("Changes the answer", "Changes the route", "Large services often use both."),
        ("Waits for caches", "Follows routing", "Choose by how fast you must move.")])
    d.chain("Two DNS providers", [
        ("Provider A", "your records", "You add a second provider."),
        ("Provider B", "same records", "Both must hold identical records."),
        ("Automate", "copy changes", "Automation keeps them the same."),
        ("Compare", "alert if differ", "You ask both and alert on a difference.")])
    d.end("Do not rely on DNS for seconds", ["Health checks remove bad addresses slowly.", "Put a load balancer or anycast in front."],
          "Caches limit how fast anything changes.")


run(build)
