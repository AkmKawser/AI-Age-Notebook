#!/usr/bin/env python3
"""Story animation for note 0.6.4, section 10: Where you will use it. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Where you meet it", [
        ("Video meetings", "Forwarder", "Group size drives design."),
        ("Support calls", "TURN", "Permissions matter."),
        ("Office phones", "SIP and RTP", "Carrier links."),
        ("Device control", "Data channel", "Low delay."),
        ("Cloud gaming", "Media over UDP", "Tight budget.")], colour=ACCENT)
    d.chain("Look inside a call", [
        ("Chrome", "internal page", "Open the WebRTC page."),
        ("Pairs", "candidates", "See which one won."),
        ("Data channel", "moves", "Resend or not, your choice.")])
    d.end("Each use has its own delay budget", ["Choose the tool that fits it."],
          "Calls are more than meetings.")


run(build)
