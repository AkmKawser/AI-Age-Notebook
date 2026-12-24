#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Where you decide about TCP", [
        ("Requirements", "How many connections at once?", 2, "You first ask how fast it must be and how many connect."),
        ("High-level design", "Where do connections end?", 3, "You place load balancers and proxies."),
        ("Application", "What is the pool size? Which timeouts?", 4, "Here you decide reuse and timeouts. This is the main level."),
        ("Low-level design", "Do we disable delayed sends?", 5, "Rarely, you change socket options.")])
    d.chain("A load balancer ends your connection", [
        ("You", "open one", "Your browser connects."),
        ("Load balancer", "ends it here", "The load balancer ends your connection."),
        ("Warm links", "already open", "It uses a connection it already has open."),
        ("Server", "answers", "The server skips a new handshake.")])
    d.end("Always set two limits", ["A connect timeout.", "A read timeout.", "QUIC, over UDP, is a newer path."],
          "Without timeouts, a silent server holds your request for ever.")


run(build)
