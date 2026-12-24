#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Protocol and usual port", [
        ("HTTP", "80 and 443", "Web and APIs."),
        ("SMTP", "25 and 587", "Sending mail."),
        ("IMAP", "993 with TLS", "Reading mail."),
        ("FTP", "21 and data ports", "Old file transfer."),
        ("SSH / SFTP", "22", "Secure login and files."),
        ("NTP", "123 over UDP", "Setting clocks."),
        ("MQTT", "1883 and 8883", "Small device messages."),
        ("Port", "Picks the service", "A number on a host.")], colour=ACCENT)
    d.end("A status code", ["A number that says how it went.", "Your program can react without reading sentences."],
          "You will see these words in every protocol log.")


run(build)
