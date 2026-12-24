#!/usr/bin/env python3
"""Story animation for note 0.28, section 21: Check yourself. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Cover the right side", [("RTT?","round trip time","There and back."),("100 Mbit/s x 100 ms?","1.25 MB","The product."),("Slowest one percent?","p99","The tail."),("Small requests?","fewer round trips","Biggest help."),("Jitter?","delay variation","Uneven arrival.")], quiz=True)
    d.cards("Connection check", [("QUIC runs over?","UDP","Then adds streams."),("New QUIC connection?","one round trip","Fast start."),("HTTP/2 stalls?","TCP ordering","After loss."),("TCP handshake?","three messages","Then TLS adds one."),("Reuse cannot remove?","distance","The road stays.")], quiz=True)
    d.end("Practise", ["Ping near and far","Find the longest chain in developer tools","Time curl twice and compare"], "Count the host names on a page.")


run(build)
