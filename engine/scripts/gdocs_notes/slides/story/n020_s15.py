#!/usr/bin/env python3
"""Story animation for note 0.20, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.timeline("From SSL to TLS", [
        ("1976", "Public key", "Diffie and Hellman publish the idea."),
        ("1995", "SSL 2.0", "Netscape releases SSL."),
        ("1999", "TLS 1.0", "The name TLS appears."),
        ("2008", "TLS 1.2", "Version 1.2."),
        ("2018", "TLS 1.3", "Version 1.3."),
        ("2019", "ACME", "Automatic certificates are standardised."),
        ("2021", "Retired", "1.0 and 1.1 are retired.")])
    d.end("Why the names", ["TLS means Transport Layer Security.", "People still say SSL out of habit.", "The S in HTTPS means secure."],
          "Use current versions.")


run(build)
