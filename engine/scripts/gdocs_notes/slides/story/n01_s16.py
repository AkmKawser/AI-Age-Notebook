#!/usr/bin/env python3
"""Story animation for note 0.1, section 16: How it breaks at 3 AM. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("How far does the damage reach?", [
        ("Cable dies", "one machine", "One server fails its health check."),
        ("Switch dies", "a whole rack", "Every machine plugged into it goes silent."),
        ("Only router dies", "the whole site", "All outside checks fail at once."),
        ("Provider outage", "everyone on that line", "Inside looks fine, outside fails.")], quiz=True)
    d.chain("The alarm rings", [
        ("How far?", "one, rack, all", "First find out how far the damage reaches."),
        ("What changed?", "new setting", "Then check what changed just before the alarm."),
        ("Restore", "use the spare", "Restore service on the spare path."),
        ("Study", "find the cause", "Study the cause only after users are back.")])
    d.chain("Remove the single point of failure", [
        ("Users", "want the server", "Your users want your server."),
        ("Router A", "failed", "Router A, the only door, fails."),
        ("Router B", "spare takes over", "With a spare, router B takes the traffic."),
        ("Server", "still reachable", "Your users never notice much.")])
    d.cols("Slow is worse than dead", ("Dead link", "Slow link"), [
        ("Noticed quickly", "Requests pile up", "A slow link keeps every request waiting."),
        ("Replaced", "Drags down healthy services", "So set timeouts and shed load.")])


run(build)
