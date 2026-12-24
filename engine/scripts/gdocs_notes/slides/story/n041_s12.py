#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("A tiny edge cache", ["item = cache.get(path)","if item and item[1] > now: hit","body = origin(path)","cache[path] = (body, now + ttl)"], [(0,0,"You look for a stored copy."),(1,1,"Still fresh, answer at once."),(2,3,"Otherwise fetch and keep it.")])
    d.code("Three requests", ["edge('/logo', 0)  -> miss","edge('/logo', 30) -> hit","edge('/logo', 61) -> miss","origin calls      -> 2"], [(0,0,"The first one asks the origin."),(1,1,"Thirty seconds later it is free."),(2,2,"After a minute it has expired."),(3,3,"Only two trips to the origin.")])
    d.end("Try it", ["Run edge_demo.py","Change the time limit","Predict the origin calls first"], "It is a teaching model, not a real CDN.")


run(build)
