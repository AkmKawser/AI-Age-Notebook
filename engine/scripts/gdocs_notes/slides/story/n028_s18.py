#!/usr/bin/env python3
"""Story animation for note 0.28, section 18: Close relatives. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Not the same", [("Goodput","app data only","No overhead."),("Response time","whole request","Includes server work."),("Jitter","change in delay","Not the delay."),("Availability","works or not","Not speed.")])
    d.cards("Ways to speed up", [("Keep-alive","reuse","Saves handshakes."),("Compression","shrink","Saves transfer."),("Caching","keep a copy","Saves the request."),("CDN","copies near","Saves distance."),("Batching","many in one","Saves trips."),("Preconnect","open early","Saves waiting.")])
    d.end("They stack", ["The fastest request is the one never sent","Preconnect only to hosts you use"], "Say which term you mean in a target.")


run(build)
