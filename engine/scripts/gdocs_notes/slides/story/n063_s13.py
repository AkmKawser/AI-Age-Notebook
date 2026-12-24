#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Stop at the first failure", [("Unknown host","name","Check record."),("Timeout","path or firewall","Check route."),("Refused","nothing listening","Check service."),("Warning page","certificate","Name and expiry."),("5xx","server","Read logs.")])
    d.chain("Before changing", [("Locate the stage","diagnose","No random changes."),("Second network","phone link","Local or not?"),("Write it down","helps the next person","Shows patterns.")])
    d.code("Test the order", ["connect False -> connect","all True -> None","nothing -> name"], [(0,0,"First failing stage."),(1,1,"Healthy path."),(2,2,"Starts at name.")])
    d.end("Blank page too", ["A script error gives a broken page","Open the console"], "Change nothing until you know the stage.")


run(build)
