#!/usr/bin/env python3
"""Story animation for note 0.6, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Core documents", [
        ("RFC 6455", "WebSocket", "Start here."),
        ("WHATWG HTML", "Server-sent events", "The standard."),
        ("grpc.io", "gRPC", "Introduction and HTTP/2.")], colour=ACCENT)
    d.cards("Also useful", [
        ("Redis docs", "Pub/Sub", "The shared channel."),
        ("W3C", "WebTransport", "The newer option.")])


run(build)
