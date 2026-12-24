#!/usr/bin/env python3
"""Story animation for note 0.12, section 1: The problem it solves. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("One wrong announcement", [("One network","says the wrong thing","A typing slip on a router."),("Others believe","and pass it on","Nobody is in charge of the whole."),("Services vanish","far away","Healthy servers, unreachable.")])
    d.cards("Three big problems", [("Choosing paths","different interests","Short may also be costly."),("Trust","old design","A false claim can be believed."),("Distance","worldwide users","No machine removes the delay.")])
    d.end("A route is a promise", ["You can check some promises, not all","Policy gives control","A policy mistake can spread far"], "That is why past incidents matter.")


run(build)
