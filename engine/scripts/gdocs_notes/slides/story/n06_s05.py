#!/usr/bin/env python3
"""Story animation for note 0.6, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("Your chat grows", [
        ("10 users", "ask often", "Simple and good enough."),
        ("Thousands", "long polling", "Empty replies were the load."),
        ("Typing", "WebSocket", "Each message needed a new request."),
        ("Second server", "load balancer", "One server is full.")])
    d.seq("Now Alice cannot reach Bob", ("Server 1", "Server 2"), [
        (0, "Alice is here", "Server 1 holds only Alice."),
        (1, "Bob is here", "Server 2 holds Bob."),
        (0, "publish message", "A shared channel carries it."),
        (1, "deliver to Bob", "The holder writes the socket.")])
    d.end("Each stage fixes the last", ["Add the next step only when this one breaks.", "Publish and subscribe joins your servers."],
          "Redis is one such channel.")


run(build)
