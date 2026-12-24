#!/usr/bin/env python3
"""Story animation for note 0.18, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Books and core standards", [
        ("Kurose and Ross", "Chapter 2", "Networking basics."),
        ("Liu and Albitz", "DNS and BIND", "The deep book."),
        ("RFC 1034, 1035", "The core", "Start here."),
        ("RFC 9499", "Words defined", "DNS terms.")], colour=ACCENT)
    d.cards("Topic by topic", [
        ("RFC 2308", "Missing names", "Negative caching."),
        ("RFC 5452", "Forged answers", "Defences."),
        ("RFC 4033", "DNSSEC", "Introduction."),
        ("RFC 7858, 8484", "DoT and DoH", "Encrypted lookups.")])


run(build)
