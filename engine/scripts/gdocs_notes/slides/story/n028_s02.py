#!/usr/bin/env python3
"""Story animation for note 0.28, section 2: Real-life analogy. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("A long water pipe", [("Width","bandwidth","How much flows each second."),("Length","latency","How long the first drop takes."),("Leak","packet loss","Water must be refilled."),("Water inside","BDP","Keep feeding it to stay full.")])
    d.chain("Ordering from across town", [("Bigger van","carries more","Helps large orders."),("Same road","same drive time","Distance stays."),("Call, pay, wait","extra trips","Ask for everything at once.")])
    d.chain("The phone call", [("Dial","wait","Someone answers."),("Check","right shop?","You can hear each other."),("Confirm","who you are","Then you may ask.")])
    d.end("Keep the line open", ["Five questions, one call","That is keep-alive","Several open lines are a pool"], "An open line still costs memory.")


run(build)
