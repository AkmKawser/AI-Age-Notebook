#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("More at the edge", [("Edge functions","small code near user","Redirects and checks."),("Tiered caching","edges ask each other","Fewer origin requests."),("Stale-while-revalidate","serve old, fetch new","Hides the delay."),("Signed URLs","only the invited","For private files.")])
    d.stack("Layers of protection", [("Network filtering","raw floods",1,"The pipe is protected."),("Rate limits","too many",2,"Greedy clients slow down."),("Application rules","bad patterns",3,"Attack shapes are blocked."),("Capacity","room to absorb",4,"Some traffic is simply taken.")])
    d.chain("Before the attack", [("Plan","contacts, steps","Write it now."),("Switch off","heavy search","Keep the rest up."),("Practise","time each step","No first reading in a crisis.")])
    d.end("No single filter stops all", ["Layer your defences","Providers can clean traffic near the source"], "Prepare before you need it.")


run(build)
