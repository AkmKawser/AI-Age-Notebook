#!/usr/bin/env python3
"""Story animation for note 0.3.2, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("Sending one mail, step by step", ("Client", "Server"), [
        (0, "hello", "You greet the server."),
        (0, "from: you", "You name the sender."),
        (0, "to: them", "You name the receiver."),
        (0, "data", "You send the message."),
        (0, "bye", "You end.")])
    d.cards("Every protocol has its order", [
        ("HTTP/1.1", "Ask, answer", "The connection may be reused."),
        ("SSH", "Keys, login, channels", "The server is checked first."),
        ("NTP", "Swap timestamps", "It works out offset and delay."),
        ("MQTT", "Keep a session", "Pings keep it alive.")])
    d.end("Order is part of the rules", ["A protocol is a state machine.", "A good message at the wrong time is an error."],
          "SMTP refuses data before a receiver is named.")


run(build)
