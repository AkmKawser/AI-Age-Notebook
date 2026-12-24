#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Words your tools will print", [
        ("Port", "Picks a program: 443", "A port is the number that picks a program."),
        ("Socket", "IP address + port", "A socket is the end your program reads and writes."),
        ("Segment", "A piece of TCP data", "TCP cuts your data into segments."),
        ("Sequence number", "Position of a byte", "It tells where a byte sits in the stream."),
        ("Acknowledgement", "Next byte expected", "It says what the receiver wants next."),
        ("SYN", "Starts a connection", "SYN opens."),
        ("FIN", "Ends one direction", "FIN says goodbye."),
        ("RST", "Aborts at once", "RST slams the door.")], colour=ACCENT)
    d.cols("One server port, many clients", ("Client", "Connects to"), [
        ("10.0.0.5 : 51000", "Server : 443", "Your laptop connects to port 443."),
        ("10.0.0.9 : 51000", "Server : 443", "Another laptop uses the same port number, from another address."),
        ("10.0.0.5 : 51001", "Server : 443", "Your second tab uses another port. Four values name each connection.")])
    d.end("No message boundaries", ["A stream is only bytes in a row.", "Your program marks where a message ends."],
          "If you send two messages, the other side may read them as one.")


run(build)
