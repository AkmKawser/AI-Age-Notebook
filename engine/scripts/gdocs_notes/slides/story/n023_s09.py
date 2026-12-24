#!/usr/bin/env python3
"""Story animation for note 0.23, section 9: Real-world example. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.chain("The sale day", [("Sale starts","traffic jumps","You add three servers to your shop."),("Sticky carts","one overloaded","Heavy shoppers pile onto one server."),("Restart","carts gone","That server restarts and carts vanish.")])
    d.chain("The fix", [("Shared store","carts move out","No server owns a shopper."),("Least connections","spread by load","The quiet server takes the next one."),("Health checks","skip the dead","Restarts lose nothing.")])
    d.chain("The slow report", [("20 MB report","mobile users","Every worker waits for a slow phone."),("Bigger buffer","plus disk spill","The proxy takes the whole reply."),("Workers freed","in moments","The proxy sends at the phone's pace.")])
    d.end("What to notice", ["State decided the first result","The servers did not get faster","The waiting moved, and it has a cost"], "Cap the disk spill so the proxy survives.")


run(build)
