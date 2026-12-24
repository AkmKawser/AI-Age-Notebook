#!/usr/bin/env python3
"""Story animation for note 0.28, section 3: Before you start: the basics. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Speed words", [("Latency","one way time","40 ms."),("RTT","there and back","80 ms."),("Bandwidth","capacity","100 Mbit/s."),("Throughput","what you get","70 Mbit/s."),("Jitter","uneven delay","Speech breaks up.")])
    d.cards("Connection words", [("Handshake","opening talk","Three messages for TCP."),("TLS","encryption","Used by HTTPS."),("Keep-alive","stay open","Next request is faster."),("Pool","ready connections","Borrow and return."),("Multiplexing","share one","Many requests together.")])
    d.cards("Counting words", [("p99","slowest one percent","The tail people remember."),("BDP","bandwidth x RTT","Data in flight."),("Loss","share lost","0.5 percent."),("TIME_WAIT","closed but held","Uses a port.")])
    d.end("Distance sets a floor", ["4000 km of fibre needs 40 ms round trip","Faster hardware does not shorten a path"], "Report the typical and the slow cases.")


run(build)
