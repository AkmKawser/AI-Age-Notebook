#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 17: Common beginner mistakes. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Beginner beliefs", [("All faster","only static speeds up","Dynamic work still needs you."),("Purge is instant","it spreads slowly","The button is not magic."),("Cached is safe","personal data","Exclude it."),("Stops all attacks","costly requests pass","They look normal."),("Origin unknown","attackers find it","Restrict it.")])
    d.chain("The quiet attack", [("Few thousand","heavy searches","Each looks ordinary."),("Database","overloaded","Nothing seems wrong."),("Limit by cost","not count","Heavy work costs more.")])
    d.end("Write the list", ["Account pages","Checkout","Search results"], "Test that these are never cached.")


run(build)
