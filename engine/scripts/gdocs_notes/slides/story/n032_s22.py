#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Books and web", [
        ("Kurose and Ross", "Chapter 2", "Networking basics."),
        ("RFC 9110, 9113", "HTTP, HTTP/2", "Start here."),
        ("RFC 9111", "HTTP caching", "Reusing replies."),
        ("RFC 3117", "Protocol design", "Why they look this way.")], colour=ACCENT)
    d.cards("The others", [
        ("RFC 5321, 9051", "SMTP, IMAP", "Mail."),
        ("RFC 959, 4251", "FTP, SSH", "Files and login."),
        ("RFC 5905", "NTP", "Time."),
        ("OASIS MQTT 5.0", "MQTT", "Devices."),
        ("RFC 7208, 6376, 7489", "SPF, DKIM, DMARC", "Mail trust.")])


run(build)
