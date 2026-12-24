#!/usr/bin/env python3
"""Story animation for note 0.28, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Names", [("Latency","Latin for hidden","The wait."),("Bandwidth","radio band width","Capacity."),("QUIC","once an acronym","Now just a name."),("Handshake","agreement","Both say ready."),("HTTP/3","third major version","Same requests.")])
    d.timeline("A short history", [("1961","Queueing","Kleinrock."),("1981","TCP","RFC 793."),("1997","Keep-alive","HTTP/1.1."),("2012","QUIC starts","Google."),("2015","HTTP/2","RFC 7540."),("2021","QUIC","RFC 9000."),("2022","HTTP/3","RFC 9114.")])
    d.end("Formulas show direction", ["Reason with them, then measure","Check dates in the sources"], "Newer designs mostly remove waiting.")


run(build)
