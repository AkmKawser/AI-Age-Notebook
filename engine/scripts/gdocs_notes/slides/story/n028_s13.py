#!/usr/bin/env python3
"""Story animation for note 0.28, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Misleading habits", [("One test place","unhappy users","Test from their regions."),("Averages","hidden group","Track percentiles."),("Many changes","unknown cause","Change one thing."),("No baseline","nothing to compare","Record first."),("Load on production","outage","Use a test setup.")])
    d.cards("Pool problems", [("Exhausted","time outs","Fix slow use first."),("Leak","slowly empties","Return in finally."),("Stale","fails after idle","Check or retire."),("Ports used up","cannot connect","Reuse, do not reopen.")])
    d.code("Guard the budget", ["BUDGET p95 300, p99 800","p95 250, p99 900 -> fail","p95 400, p99 700 -> fail"], [(0,0,"Limits from what users accept."),(1,1,"A slow tail stops the release."),(2,2,"So does a slow typical case.")])
    d.end("Stay safe", ["Load tests need permission and a stop","Time limits on borrow and request","Retry only what is safe twice"], "Alert on the slow percentile.")


run(build)
