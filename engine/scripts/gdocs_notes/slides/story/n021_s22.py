#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Books", [
        ("Kurose and Ross", "Networking basics", "Computer Networking, chapter 3."),
        ("Stevens and Fall", "Deep detail", "TCP/IP Illustrated, volume 1."),
        ("I. Grigorik", "Speed on the web", "High Performance Browser Networking.")], colour=ACCENT)
    d.cards("Standards", [
        ("RFC 9293", "TCP itself", "Start here."),
        ("RFC 6528", "Safe starting numbers", "Against forged data."),
        ("RFC 4987", "SYN floods", "Attacks and defences."),
        ("RFC 896", "Small packets", "The idea behind grouping writes."),
        ("RFC 7413", "TCP Fast Open", "Data in the opening exchange.")])


run(build)
