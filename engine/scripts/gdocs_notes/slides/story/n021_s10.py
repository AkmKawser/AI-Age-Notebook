#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Read the message you get", [
        ("Connection refused", "No program listens", "The machine is there, but nothing waits on that port."),
        ("Timed out", "Silence: firewall?", "Something dropped the packets, or the host is off."),
        ("Connection reset", "Other side aborted", "Read the server and proxy logs."),
        ("Address in use", "Port taken or waiting", "Find the running process.")])
    d.cards("And when you run out", [
        ("Too many open files", "Limit reached", "You leak connections, or your limit is too low.")])
    d.cols("Refused or timeout?", ("Refused", "Timeout"), [
        ("A quick answer", "No answer", "A refusal comes back fast. A timeout is silence."),
        ("Start the service", "Check the firewall", "Each one sends you to a different place.")])
    d.end("Test a port properly", ["Use a tool that opens TCP.", "Ping does not use TCP."],
          "A machine can answer ping while the port is closed.")


run(build)
