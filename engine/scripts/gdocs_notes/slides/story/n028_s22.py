#!/usr/bin/env python3
"""Story animation for note 0.28, section 22: References. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Books and articles", [("[1] Gregg","systems performance","Method."),("[2] Kurose and Ross","networking","Textbook."),("[3] Grigorik","browser networking","Free online book."),("[4] Cheshire","latency essay","Classic."),("[6] Mathis et al","loss model","The formula.")])
    d.cards("Standards", [("RFC 9000, 9002","QUIC","Transport."),("RFC 9113, 9114","HTTP/2 and 3","Web."),("RFC 9293, 8446","TCP and TLS","Setup."),("RFC 7323, 8290","windows, queues","Tuning."),("RFC 2681, 1242","definitions","Official words.")])
    d.end("Check the claims", ["Each number points to a source","Then test on your own system"], "Measure, find the limit, change one thing.")


run(build)
