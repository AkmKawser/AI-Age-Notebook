#!/usr/bin/env python3
"""Story animation for note 0.18, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.timeline("How DNS grew up", [
        ("1983", "RFC 882", "DNS is first described."),
        ("1987", "RFC 1034", "The core specification."),
        ("1998", "RFC 2308", "Negative caching is defined."),
        ("2005", "DNSSEC", "DNSSEC is revised."),
        ("2016", "DoT", "DNS over TLS."),
        ("2018", "DoH", "DNS over HTTPS.")])
    d.chain("Why the name", [
        ("Domain", "area of control", "A domain is a region of responsibility."),
        ("Name", "what you type", "It holds the names inside it."),
        ("System", "many servers", "Many owners work as one directory.")])
    d.end("Before DNS", ["One file, HOSTS.TXT, listed machines.", "Everyone copied it.", "Delegation replaced copying."],
          "Check dates in the documents before you quote them.")


run(build)
