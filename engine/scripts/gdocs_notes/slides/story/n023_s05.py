#!/usr/bin/env python3
"""Story animation for note 0.23, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Grow the front door", [("One server","any restart is an outage",1,"You start simple."),("Reverse proxy","ends TLS, static files",2,"A door appears in front."),("Two servers","requests are shared",3,"Now one server can restart."),("Two balancers","one takes over",4,"The door itself gets a spare."),("Global layer","region, then server",5,"Users are on many continents.")])
    d.stack("Grow the buffering", [("No proxy","slow clients hold workers",1,"Every slow phone costs you a worker."),("Pass-through","still occupied",2,"Spreading does not free them."),("Buffering","small replies absorbed",3,"Workers are freed quickly."),("Capped buffer","big files stream",4,"Memory no longer runs out."),("Live paths","buffering off",5,"Events must arrive at once.")])
    d.end("Each stage follows a new pain", ["Add a part only when it hurts","Measure busy workers","Measure proxy memory"], "Measure before and after every change.")


run(build)
