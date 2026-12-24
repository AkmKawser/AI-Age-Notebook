#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Choose by need", [("One city","nearby server","Keep it simple."),("Global static","long cache","Purge discipline."),("Changing pages","short cache","More origin checks."),("Under attack","edge protection","Cost and tuning."),("Private files","signed access","Manage the keys.")])
    d.chain("A sensible start", [("Static files","versioned names","Put them on a CDN first."),("Then pages","only public ones","Add rules once you know."),("Measure","before and after","Prove the benefit.")])
    d.end("Watch the bill", ["Traffic charges grow with popularity","Review cost monthly","Small internal tools need none"], "Do not buy what you do not need.")


run(build)
