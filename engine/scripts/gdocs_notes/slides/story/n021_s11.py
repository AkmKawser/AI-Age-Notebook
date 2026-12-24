#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("A caller reaches your server", [
        ("SYN arrives", "half open", "The first packet creates a half-open entry."),
        ("ACK arrives", "complete", "The third packet completes it."),
        ("Accept queue", "has a limit", "It waits in a queue. The limit is called the backlog."),
        ("accept()", "your program", "Your program takes it from the queue.")])
    d.chain("Your program is too slow", [
        ("Slow query", "blocks", "Your server waits on a database call."),
        ("No accept", "queue grows", "It stops accepting new callers."),
        ("Queue full", "dropped", "New callers are dropped or delayed."),
        ("Users", "see slowness", "Users blame the network, but the server is the cause.")])
    d.end("Also inside the system", ["A SYN flood fills the half-open list.", "SYN cookies keep the state in the number.", "Each connection has buffers and timers."],
          "Watch the queues, not only the processor.")


run(build)
