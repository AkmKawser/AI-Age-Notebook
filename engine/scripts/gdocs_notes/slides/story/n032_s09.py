#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your mail lands in spam", [
        ("Your server", "sends direct", "You send account mail straight from your server."),
        ("Receiver", "cannot verify", "It cannot tell you are allowed."),
        ("Spam", "or lost", "Your users never see it.")])
    d.cards("Prove you may send", [
        ("SPF", "Allowed senders", "A DNS record lists your servers."),
        ("DKIM", "Signature", "Each message is signed."),
        ("DMARC", "Policy", "What to do when a check fails.")], colour=ACCENT)
    d.chain("The fix", [
        ("Records", "in DNS", "You add SPF, DKIM and DMARC."),
        ("Mail service", "trusted", "You send through a reputable one."),
        ("Reports", "watch", "You read what receivers report.")])
    d.end("Read the error text", ["Sending and reading are different jobs.", "Test with a few providers."],
          "Trust is built over time.")


run(build)
