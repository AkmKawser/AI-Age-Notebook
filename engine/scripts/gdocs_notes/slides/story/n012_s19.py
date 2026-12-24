#!/usr/bin/env python3
"""Story animation for note 0.12, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Choose by downtime", [("One region","backups and a plan","Longer outage."),("Survive region loss","standby region","Idle capacity."),("Fast worldwide","many active","Data consistency."),("Fast steering","anycast or balancer","Skill or provider."),("Own routing","own AS, two providers","Ongoing work.")])
    d.chain("The sensible path", [("Managed provider","several zones","Start here."),("Second region","when proved","Pay when needed."),("Own BGP","clear reason only","Or do not.")])
    d.end("Write down the accepted risk", ["Test what you buy","Review each year"], "Pay for the level you need.")


run(build)
