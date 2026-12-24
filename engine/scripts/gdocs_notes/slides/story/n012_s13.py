#!/usr/bin/env python3
"""Story animation for note 0.12, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Large failures", [("Bad config everywhere","global outage","Stage changes."),("Shared management path","locked out","Separate access."),("Retry storm","fails again","Random backoff."),("One DNS provider","names fail","Add a second."),("Untested failover","does not work","Drill.")])
    d.code("Check announcements", ["ALLOWED = {'203.0.113.0/24'}","extra block -> refused","0.0.0.0/0 -> refused"], [(0,0,"Only your own prefixes."),(1,1,"An extra block is stopped."),(2,2,"So is a default route.")])
    d.end("Plan the way back", ["Your fix must not depend on the broken thing","Agree who decides to roll back","Add a second person's review"], "A long argument costs more than caution.")


run(build)
