#!/usr/bin/env python3
"""Story animation for note 0.28, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Creeping trouble", [("Capacity reached","delay rises","Add or shed load."),("Cache lost","origin hammered","Warm and protect."),("Route change","one region slow","Call the provider."),("Retry storm","traffic jumps","Space retries."),("Pool exhaustion","timeouts","Find slow queries.")])
    d.chain("Slowness spreads", [("One slow part","callers wait","Threads are held."),("Queues grow","more wait","It moves upstream."),("Everywhere","worse than dead","Time limits save you.")])
    d.chain("Connection limit hit", [("Count per caller","who opened most?","Find the source."),("Stop growth","fix the leak","Then recover."),("Reconnect gently","random delay","Avoid a storm.")])
    d.end("Watch over weeks", ["Compare with a baseline","Which percentile and region changed?","Decide the fallback before it is needed"], "A few ms a week is a warning.")


run(build)
