#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Match the need", [
        ("Browser, public API", "HTTPS", "Request model only."),
        ("Internal calls", "HTTP/2 or gRPC", "More tooling."),
        ("Partner files", "SFTP", "Keys to manage."),
        ("Many small devices", "MQTT with TLS", "A broker to run."),
        ("Server admin", "SSH", "Protect the keys.")], colour=ACCENT)
    d.end("Start with HTTPS", ["Use something special only for a real need.", "Record why you chose it.", "Plan how to upgrade later."],
          "A weak link favours a small protocol with a session.")


run(build)
