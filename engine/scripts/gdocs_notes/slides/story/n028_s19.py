#!/usr/bin/env python3
"""Story animation for note 0.28, section 19: When to use it and trade-offs. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Spend where the time goes", [("Many trips","reuse, parallel","Design effort."),("Far users","edge servers","Cost and consistency."),("Large transfers","bigger windows","Memory."),("Big payloads","compression","CPU time."),("Busy links","queues, capacity","Operations.")])
    d.cards("For connections", [("Frequent calls","keep-alive pool","Care and memory."),("Many copies, one database","pooling proxy","Extra hop."),("Far users","edge termination","Provider cost."),("Rare calls","new connection","Setup each time."),("Many parallel","HTTP/2","Shared fate on loss.")])
    d.end("A sensible default", ["Measure, cut trips, cache","Reuse with clear timeouts","Note pool size and why"], "Tune low level only with a reason.")


run(build)
