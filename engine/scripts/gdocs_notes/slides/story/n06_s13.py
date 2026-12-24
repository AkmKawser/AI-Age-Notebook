#!/usr/bin/env python3
"""Story animation for note 0.6, section 13: Error handling and testing. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Problems and reactions", [
        ("All reconnect", "Load spike", "Wait a random time."),
        ("Silent dead line", "Messages vanish", "Heartbeat with limit."),
        ("Slow reader", "Memory rises", "Bounded queue."),
        ("Proxy closes idle", "Drops each minute", "Raise timeout, ping."),
        ("Channel down", "No cross delivery", "Retry, fetch from store.")], colour=ACCENT)
    d.code("Spread the retries", [
        "def delay(attempt):", "    return random.uniform(0, min(30, 2 ** attempt))",
        "values = [delay(10) for _ in range(1000)]", "assert max(values) <= 30",
        "assert len({round(v) for v in values}) > 10"], [
        (0, 1, "Random wait, capped at 30 seconds."),
        (3, 3, "Never more than the cap."),
        (4, 4, "Clients spread out.")])
    d.end("Test the unhappy path", ["Cut the network mid chat.", "Check nothing is lost on return.", "Retest after proxy changes."],
          "Random delay is called jitter.")


run(build)
