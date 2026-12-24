#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("A town full of messages", [
        ("Shop counter", "HTTP", "You ask, you get one answer."),
        ("Post office", "SMTP", "Your letter is stored and passed on."),
        ("Your mailbox", "IMAP", "You read letters that stay there."),
        ("Factory speaker", "MQTT", "Only those who asked hear it.")], colour=ACCENT)
    d.seq("You send a letter", ("You", "Post office"), [
        (0, "here is my letter", "You hand it over and leave."),
        (1, "stored", "The office keeps it."),
        (0, "later: any mail for me?", "The reader asks when ready."),
        (1, "here is your letter", "Both never had to be there together.")])
    d.end("Where the story stops", ["Computers answer in milliseconds.", "A conversation can repeat many times a second."],
          "Ask, forward, fetch and publish are different habits.")


run(build)
