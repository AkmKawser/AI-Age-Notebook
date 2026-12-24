#!/usr/bin/env python3
"""Story animation for note 0.20, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Core documents", [
        ("RFC 8446", "TLS 1.3", "Start here."),
        ("RFC 5280", "Certificates", "What they hold."),
        ("RFC 6797", "HSTS", "HTTPS only."),
        ("RFC 8555", "ACME", "Automation.")], colour=ACCENT)
    d.cards("Also useful", [
        ("RFC 9525, 6066", "Names and SNI", "Identity checks."),
        ("RFC 6962, 9162", "Transparency", "Public logs."),
        ("Ristic", "Bulletproof TLS", "The deep book."),
        ("Mozilla", "Server side TLS", "Settings to use.")])


run(build)
