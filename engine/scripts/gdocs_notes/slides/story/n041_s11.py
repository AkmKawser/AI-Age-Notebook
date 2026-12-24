#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Inside an edge node", [("Accept and TLS","near the user",1,"The handshake is finished close by."),("Filter and limit","cheap rejection",2,"Obvious abuse stops here."),("Cache lookup","memory or disk",3,"Is there a copy?"),("Shield or origin","only on a miss",4,"Ask once if needed."),("Store and reply","by the rules",5,"The next user benefits.")])
    d.chain("The stampede", [("Popular item","expires","Thousands ask at the same moment."),("Edge","merges them","One fetch is sent."),("Origin","one request","Everyone else waits for it.")])
    d.end("Order matters", ["Cheap checks first","Merge simultaneous misses"], "The edge saves your origin from the crowd.")


run(build)
