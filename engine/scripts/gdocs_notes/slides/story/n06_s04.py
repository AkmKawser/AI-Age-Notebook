#!/usr/bin/env python3
"""Story animation for note 0.6, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Four ways", [
        ("Long polling", "Held question", "Works almost everywhere."),
        ("SSE", "One open reply", "Server to you only."),
        ("WebSocket", "Upgrade, status 101", "Small frames, both ways."),
        ("gRPC stream", "Binary over HTTP/2", "Between services.")], colour=ACCENT)
    d.seq("How a WebSocket starts", ("Browser", "Server"), [
        (0, "please upgrade", "An ordinary HTTP request."),
        (1, "101, agreed", "The server must agree."),
        (0, "frame: hello", "Then you both send."),
        (1, "frame: hi", "Headers are not repeated.")])
    d.end("The deeper change is state", ["A server must remember every open line.", "A silent line gets dropped, so send heartbeats.", "A WebSocket stores nothing for offline users."],
          "Events for news, sockets for talk, gRPC between services.")


run(build)
