#!/usr/bin/env python3
"""Story animation for note 0.12, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Routine care", [("RPKI records","keep current","Others can reject false ones."),("Watch prefixes","from outside","Alert on new origins."),("Small steps","auto rollback","Cancel unless confirmed."),("Drills","lose a region","While people are awake.")])
    d.chain("After an incident", [("What happened","write it","No blame."),("Seen first","what showed it","Improve alerts."),("Shortcut","what would help","Share it.")])
    d.end("Test the contact list", ["A number nobody answers is not a contact","Share lessons with provider and neighbours"], "Routing problems rarely belong to one party.")


run(build)
