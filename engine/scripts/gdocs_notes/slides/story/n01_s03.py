#!/usr/bin/env python3
"""Story animation for note 0.1, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words for the things", [
        ("Node", "any device on the network", "Your phone, printer and router are each a node."),
        ("Host", "starts or ends a message", "Your laptop is a host: you send and read messages on it."),
        ("Link", "the path between two nodes", "One cable or one Wi-Fi connection is a link."),
        ("Packet", "a small piece with an address", "Your laptop sends a large photo as many packets.")], quiz=True)
    d.cards("Words for the talking", [
        ("Data", "information as 0s and 1s", "Your photo is data."),
        ("Byte", "8 bits together", "One English letter takes one byte."),
        ("Protocol", "agreed rules", "Both sides say hello, wait, then ask."),
        ("Client / Server", "asks / answers", "Your browser asks; a server answers.")], quiz=True)
    d.cols("Client and server are roles", ("Your laptop asks", "Your laptop answers"), [
        ("You open a website", "A friend asks you for a file", "The same machine can ask at one moment and answer at another."),
        ("It is the client", "It is the server", "The name depends on what it is doing now.")])
    d.end("Before we go on", ["Host: an end of the road.", "Link: the road.", "Client asks, server answers."], "Say each one aloud once.")


run(build)
