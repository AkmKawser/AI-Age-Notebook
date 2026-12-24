#!/usr/bin/env python3
"""Story animation for note 0.27, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("One weak machine", [("Intruder","finds one door","Your network lets anything reach anything."),("Weak machine","taken over","One old laptop is compromised."),("Everything else","open path","From there the rest is reachable.")])
    d.cards("Three troubles", [("Exposure","database on the net","Bots probe it within hours."),("Travel","cafes and homes","Traffic crosses networks you do not control."),("Trust by place","inside means safe","A stolen laptop roams freely.")])
    d.chain("Protect your data", [("Who may knock","known machines","Only listed callers get in."),("Encrypted","in transit","No one reads it on the way."),("Verified","identity checked","You prove who you are.")])
    d.end("Three habits", ["Allow only what is needed","Protect it in transit","Verify who is asking"], "Being inside proves nothing.")


run(build)
