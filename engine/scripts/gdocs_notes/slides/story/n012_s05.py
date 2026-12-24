#!/usr/bin/env python3
"""Story animation for note 0.12, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("A mistake grows", [("Small network","announces too much",1,"It should not."),("Provider","no filter",2,"Accepts it."),("Others","traffic turns",6,"It spreads."),("Owner","traffic falls",3,"Finds it in collectors."),("Contact and withdraw","more specific stopgap",4,"Recovery.")])
    d.chain("How long it lasts", [("Prepare","contacts up to date","Before the incident."),("Detect","watch from outside","See it quickly."),("Fix","reach a person","Minutes, not hours.")])
    d.end("Preparation sets the length", ["People must be reached","Kept contacts save a long search"], "Fix your list before you need it.")


run(build)
