#!/usr/bin/env python3
"""Story animation for note 0.6.3, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Stages and faults", [("Name lookup","DNS","Wrong or old record."),("Local delivery","ARP, switching","Wrong gateway."),("Routing","IP and BGP","Unreachable."),("Connection","TCP or QUIC","Refused, timeout."),("Security","TLS","Certificate error.")])
    d.cards("The last two", [("Request","HTTP","Error status."),("Rendering","browser engine","Slow or blank.")])
    d.end("See it yourself", ["502 or 504 usually comes from a proxy","The network panel shows timing bars"], "Use it as an index.")


run(build)
