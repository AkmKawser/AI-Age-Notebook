#!/usr/bin/env python3
"""Story animation for note 0.20, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("TLS is in more than web pages", [
        ("Web", "Pages and forms", "HTTPS only."),
        ("Public API", "Keys and data", "Current versions."),
        ("Email", "Between servers", "Require TLS where possible."),
        ("Database", "Queries", "Verify the server name."),
        ("Services", "Internal calls", "Mutual TLS."),
        ("VPN", "A tunnel", "Client certificates.")], colour=ACCENT)
    d.cards("Read the error, then act", [
        ("Expired", "Renew", "The date passed."),
        ("Unknown authority", "Check issuer", "Not trusted."),
        ("Name mismatch", "Right names", "Wrong certificate.")])
    d.end("Each link has its own switch", ["HTTPS on the site does not protect the database.", "Some drivers encrypt but do not verify."],
          "List every certificate and its expiry date.")


run(build)
