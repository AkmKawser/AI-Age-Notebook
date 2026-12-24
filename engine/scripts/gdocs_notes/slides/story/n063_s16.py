#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Blast radius", [("Wrong DNS record","every visitor","Fix, wait."),("Expired certificate","every visitor","Renew."),("Edge down","one region","Reroute."),("App bug","some pages","Roll back."),("Slow database","data pages","Cache, fix query.")])
    d.chain("At 3 AM", [("Who is affected?","first","Scope."),("Earliest failing stage","find it","Order."),("What changed?","check","Clue."),("Restore","then investigate","Calm.")])
    d.end("Know normal timings", ["Write them down","Practise a failure in a test system"], "Then the grown stage stands out.")


run(build)
