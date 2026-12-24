#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Which one is behind the task?", [
        ("Open a site", "HTTP → HTTPS", "The secure form is HTTPS."),
        ("Send mail", "SMTP + TLS", "Encrypt the line."),
        ("Read mail", "IMAP + TLS", "Encrypt it too."),
        ("Manage a server", "SSH", "Use keys."),
        ("Move files", "SFTP", "Built into SSH."),
        ("Set the clock", "NTP", "Authenticate where needed.")], colour=ACCENT)
    d.end("Two habits", ["A port in an error hints at the protocol.", "Never send a password in plain text.", "Switch off what you no longer use."],
          "Port 22 points to SSH or SFTP.")


run(build)
