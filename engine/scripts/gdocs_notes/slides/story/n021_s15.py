#!/usr/bin/env python3
"""Story animation for note 0.2.1, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.timeline("How TCP grew up", [
        ("1974", "Design", "V. Cerf and R. Kahn describe the design."),
        ("1981", "RFC 793", "TCP becomes a standard."),
        ("1983", "ARPANET", "The ARPANET moves to TCP/IP."),
        ("1984", "RFC 896", "The small packet problem is described."),
        ("2022", "RFC 9293", "The specification is refreshed.")])
    d.chain("Why the name", [
        ("Transmission", "sending data", "The protocol is about sending data."),
        ("Control", "order and pace", "It controls order, loss and speed."),
        ("Protocol", "agreed rules", "Both sides follow the same rules.")])
    d.end("Read the newer document", ["RFC 9293 gathers decades of fixes.", "Check dates in the sources before you quote them."],
          "TCP was once part of a larger protocol, later split from IP.")


run(build)
