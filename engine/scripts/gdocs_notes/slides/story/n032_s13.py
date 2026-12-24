#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("What goes wrong", [
        ("Plain protocol", "Use TLS or SSH", "Passwords are exposed."),
        ("Blind retry", "Idempotency key", "Orders are doubled."),
        ("FTP and NAT", "Use SFTP", "The data channel fails."),
        ("Clock drift", "Run NTP", "Certificates look wrong."),
        ("No size limit", "Set limits", "Memory fills up.")])
    d.code("A safe retry", [
        "seen = {}", "def create_order(key, amount):", "    if key not in seen:",
        "        seen[key] = {\"amount\": amount}", "    return seen[key]", "",
        "create_order(\"abc\", 50)", "create_order(\"abc\", 50)"], [
        (0, 4, "A known key returns the old order."),
        (6, 7, "The second call creates nothing new.")])
    d.end("Keep the keys somewhere safe", ["Memory is lost on restart.", "Use a database with a unique constraint.", "Keep them longer than the slowest retry."],
          "Treat every outside message as untrusted.")


run(build)
