#!/usr/bin/env python3
"""Story animation for note 0.28, section 12: See it in code. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.code("Numbers for your link", ["bdp_bytes(1000, 100) -> 12500000","window_limited_mbps(65536,100) -> 5.2","mean 40.6   p99 900"], [(0,0,"Data needed in flight."),(1,1,"A small window caps speed."),(2,2,"The average hides the slow ones.")])
    d.code("Load time: what dominates", ["base            -> 2.04 s","10x bandwidth   -> 2.00 s","half the trips  -> 1.04 s"], [(0,0,"Small page, far server."),(1,1,"A wider line saves almost nothing."),(2,2,"Fewer trips halves it.")])
    d.code("With and without reuse", ["rtt 1:    30 ms  vs  12 ms","rtt 100:  3000 ms vs 1200 ms"], [(0,0,"Nearby, hardly matters."),(1,1,"Far away, it matters a lot.")])
    d.end("A model, not a measurement", ["It ignores lookup and slow start","Real numbers are a bit higher"], "Use real data to decide.")


run(build)
