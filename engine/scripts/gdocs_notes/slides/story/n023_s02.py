#!/usr/bin/env python3
"""Story animation for note 0.23, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("The restaurant host", [("Guests","one door","You arrive at a busy restaurant."),("Host","chooses","The host knows which waiter is free."),("Table","served","You are led there, not left to search.")])
    d.cards("What the host does for you", [("Shares work","no one waiter swamped","Guests are spread around the room."),("Skips absences","waiter went home","No one is seated in that section."),("Remembers","back for dessert","You return to your own table."),("Never cooks","only passes on","The balancer does not do the work itself.")])
    d.chain("The courier depot", [("Factory","ships fast","Boxes leave the factory quickly."),("Depot","shelves","The depot stores them so the truck can go."),("Small shop","unpacks slowly","The shop takes boxes at its own speed.")])
    d.end("The wait does not vanish", ["Store it and shelves cost memory","Or make the truck wait","Tell the sender how much room is left"], "The delay moves to whoever has to wait.")


run(build)
