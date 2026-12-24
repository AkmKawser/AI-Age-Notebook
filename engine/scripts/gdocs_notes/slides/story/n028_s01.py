#!/usr/bin/env python3
"""Story animation for note 0.28, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Slow can mean four things", [("Distance","far away","Each reply takes long to arrive."),("Volume","big file","A narrow pipe takes long."),("Loss","packets vanish","A few can cut speed sharply."),("Guessing","wrong remedy","More bandwidth will not fix delay.")])
    d.seq("One small question", ("Your app","Far server"), [(0,"are you there?","A trip across the ocean."),(1,"yes, ready","And a trip back."),(0,"agree on keys","Encryption costs another."),(1,"keys agreed","Still no question asked."),(0,"the question","Now it can finally go.")])
    d.end("Measure, then change one thing", ["Find the limiting factor","Waiting for round trips often hurts most","Reusing connections is a cheap gain"], "A fast line does not promise a fast page.")


run(build)
