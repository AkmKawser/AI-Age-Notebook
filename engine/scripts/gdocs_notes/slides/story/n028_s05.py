#!/usr/bin/env python3
"""Story animation for note 0.28, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Make one page faster", [("Far server","new connections",1,"Every file pays setup."),("Reuse and HTTP/2","fewer trips",2,"Setup paid once."),("Nearby edge","less distance",3,"Static files move close."),("Smaller files","fewer bytes",4,"Compress images."),("Budget","watch the slowest",5,"Keep it fast.")])
    d.stack("The checkout service", [("New each call","nobody notices",1,"Little traffic."),("Another region","waits grow",6,"Each call pays distance."),("Keep-alive","wait drops",2,"Reuse connections."),("Pool","fixed size",3,"Threads share."),("Pooling proxy","before database",4,"Hundreds of copies.")])
    d.end("Four levers", ["Trips, distance, bytes, attention","Record new connections per second"], "Measure before changing.")


run(build)
