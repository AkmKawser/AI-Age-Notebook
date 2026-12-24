#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("Open the connection", ("Client", "Server"), [
        (0, "SYN 1000", "The client sends its starting number."),
        (1, "SYN-ACK 5000, ack 1001", "The server answers with its own."),
        (0, "ACK 5001", "The client confirms.")])
    d.seq("Ask and answer", ("Client", "Server"), [
        (0, "100 bytes from 1001", "The client sends a request of 100 bytes."),
        (1, "ack 1101", "1001 plus 100: the server now expects 1101."),
        (1, "500 bytes from 5001", "The server sends its reply."),
        (0, "ack 5501", "5001 plus 500: the client now expects 5501.")])
    d.chain("If the reply is lost", [
        ("500 bytes", "lost", "The reply vanishes on the way."),
        ("Client", "still says 5001", "The client keeps asking for 5001."),
        ("Server", "sends again", "The server sends the bytes again."),
        ("Done", "ack 5501", "The gap is filled.")])
    d.end("Two counts in one connection", ["Each side numbers its own bytes.", "Each side confirms the other's.", "Number + length = next expected."],
          "MSS is 1460 bytes per segment. ISN is the first number.")


run(build)
