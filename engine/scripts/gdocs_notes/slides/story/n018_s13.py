#!/usr/bin/env python3
"""Story animation for note 0.18, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("When names fail", [
        ("Wrong record", "Fix, lower TTL early", "Users reach the wrong server."),
        ("Expired domain", "Auto-renew, monitor", "Everything fails at once."),
        ("Server outage", "Independent servers", "New lookups fail."),
        ("Stale app cache", "Resolve on reconnect", "An old address is used."),
        ("Stolen account", "Strong login, alerts", "Visitors are sent elsewhere.")])
    d.cols("Two different protections", ("DNSSEC", "DoH / DoT"), [
        ("Signs the answer", "Encrypts the path", "One proves, the other hides on the way."),
        ("Not privacy", "Resolver still sees it", "Know what each one does not do.")])
    d.chain("Check a change from outside", [
        ("Owner server", "true answer", "First, ask the server that owns the name."),
        ("Other resolvers", "cached?", "Then ask other resolvers."),
        ("The site", "certificate", "Then open the site and check the certificate.")])
    d.end("Do not depend on one provider", ["In 2016 an attack on one provider took many sites down.", "Keep the registrar login protected.", "Alert on surprise changes."],
          "Practise the recovery before you need it.")


run(build)
