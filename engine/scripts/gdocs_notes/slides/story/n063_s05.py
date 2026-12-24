#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("The site grows", [("One server","everything",1,"Name points to it."),("Database apart","internal hop",2,"Another step."),("Load balancer","many app servers",3,"Share work."),("CDN","static nearby",4,"For far users."),("Regions","name picks near",5,"Lookup steers.")])
    d.chain("The link stays", [("Same link","for the user","Nothing changes."),("Answers change","behind the name","Where it points."),("Path longer","or shorter","By design.")])
    d.end("Only the answers change", ["The user keeps clicking the same link","Each stage solves a new pressure"], "Grow one piece at a time.")


run(build)
