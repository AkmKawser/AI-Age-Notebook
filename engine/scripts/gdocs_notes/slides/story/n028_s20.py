#!/usr/bin/env python3
"""Story animation for note 0.28, section 20: Questions an interviewer may ask. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Speed questions", [("Latency or bandwidth?","delay or capacity","Different fixes."),("What is BDP?","bandwidth x RTT","Data in flight."),("Why p99?","shows slow users","Averages hide them."),("Far site?","fewer trips, nearer","Shorten the road."),("Loss on long paths?","slow recovery","A trip each step.")], quiz=True)
    d.cards("Protocol questions", [("HTTP/2 gives?","one connection, many","Shared."),("HTTP/3 gives?","no stream stalls","Over QUIC."),("Why UDP?","change without kernels","Deployable."),("New HTTPS request?","about three trips","With the answer."),("Why second is faster?","no handshakes","Reuse.")], quiz=True)
    d.end("A strong answer", ["Measure, isolate the limit","One change, its price, and a rollback","State your round trip time"], "Serverless starts cold: use a pooling proxy.")


run(build)
