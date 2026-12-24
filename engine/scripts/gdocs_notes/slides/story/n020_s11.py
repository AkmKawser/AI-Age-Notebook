#!/usr/bin/env python3
"""Story animation for note 0.20, section 11: What happens inside the tools. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("Inside the handshake", ("Client", "Server"), [
        (0, "temporary public key", "You make a key just for this connection."),
        (1, "temporary public key", "The server does too."),
        (1, "signature of the record", "The server signs what was said."),
        (1, "finished", "It proves it saw the same record."),
        (0, "finished", "So do you.")])
    d.end("Tampering is caught", ["Both compute the secret and derive several keys.", "A changed message fails the finished check.", "Early data can be replayed."],
          "An attacker cannot quietly weaken the choice.")


run(build)
