#!/usr/bin/env python3
"""Story animation for note 0.4, section 20. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("The interviewer asks you", [
        ("What is encapsulation?", "Each layer adds a header", "You say it in one line."),
        ("Which layer is a router?", "Layer 3", "A router reads IP addresses."),
        ("Which layer is a switch?", "Layer 2, usually", "A multi-layer switch can also route."),
        ("Which are host layers?", "7, 6, 5 and 4", "These run inside your computer."),
        ("TCP or UDP: connection?", "TCP yes, UDP no", "TCP opens a connection first."),
        ("What changes at a router?", "The frame and MACs", "The IP addresses normally stay."),
        ("Header sizes?", "TCP 20 to 60, UDP 8", "Answer in bytes."),
        ("What names a connection?", "2 addresses, 2 ports", "Four values name one TCP connection.")], quiz=True)
    d.chain("Make your answer strong", [
        ("Fact", "byte stream", "You state the fact: TCP is a byte stream."),
        ("Consequence", "so what?", "You add what follows for your design."),
        ("Action", "mark the ends", "You say your program must mark where each message ends.")])
    d.end("Before the interview", ["Draw the seven layers from memory.", "Put one device or protocol beside each.",
          "OSI is a map; the Internet runs TCP/IP."], "Answer with what each part can see.")


run(build)
