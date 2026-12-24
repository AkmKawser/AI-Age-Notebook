#!/usr/bin/env python3
"""Story animation for note 0.12, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Risks at this scale", [("Cable cut","latency rises","Diverse routes."),("Route flapping","updates repeat","Damp and fix."),("Certificate expiry","all fail at once","Automate and alert."),("Shared dependency","many fail","Know them."),("No headroom","second outage","Shed load.")])
    d.stack("Shedding load", [("Rank","what matters",1,"Decide in calm times."),("Drop","least important",2,"Refuse it."),("Tell clients","wait",3,"Back off."),("Restore","in steps",4,"Slowly.")])
    d.end("Test the refusals", ["Write the rules down","Prove low priority work is refused"], "Refuse some to keep the rest alive.")


run(build)
