#!/usr/bin/env python3
"""Story animation for note 0.28, section 14: Going deeper. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Sharper tools", [("Congestion algorithm","lossy paths","Test against the old."),("Queue control","low delay","Fair queueing."),("Compression","trade CPU for bytes","Helps slow links."),("Prefetch","spend to save","Measure it."),("Copies near users","big win","Consistency questions.")])
    d.chain("How big services do it", [("Edge near users","warm to origin","Short handshake."),("Important first","delay the rest","Feels faster."),("Time budget","passed down","Each call has a limit.")])
    d.cards("Care points", [("Early data","can be replayed","Only safe requests."),("Long connections","unbalance servers","Retire sometimes."),("Packet captures","hold private data","Handle carefully.")])
    d.end("Set a goal first", ["Which percentile, from where, by how much","Stop when it is met","Write it next to the result"], "Distance is paid less often, not beaten.")


run(build)
