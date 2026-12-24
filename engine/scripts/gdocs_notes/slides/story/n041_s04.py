#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Three official names", [("CDN","delivery machines together","Copies of your files near customers."),("Anycast","one address, many places","Routing takes you to one."),("DDoS","many hosts attack","A crowd blocks the shop door.")])
    d.seq("Your picture request", ("User","Edge"), [(0,"GET picture","You ask for the picture."),(1,"copy from cache","The edge has it and replies."),(0,"GET another","This one is not stored."),(1,"fetch, keep, reply","The edge asks the origin first.")])
    d.cards("Two rules of caching", [("Cache-Control","origin decides","How long, and may it be shared."),("Cache key","who shares a copy","A careless key leaks a page.")])
    d.cards("Flood layers", [("Network flood","fills the pipe","Raw volume."),("SYN flood","fills connections","Half open talks."),("Web flood","looks normal","Many costly requests.")])
    d.end("Key idea", ["Copies near users","One address in many places","Filtering before the origin"], "A CDN is not a backup.")


run(build)
