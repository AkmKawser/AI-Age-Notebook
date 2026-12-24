#!/usr/bin/env python3
"""Story animation for note 0.28, section 7: The parts. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("What can be the limit", [("Distance","latency","ping and traceroute."),("Link speed","throughput","Interface numbers."),("Loss","throughput","Retransmit counters."),("Queues","delay and jitter","Delay under load."),("Protocol","round trips","Packet capture."),("Application","everything","Tracing.")])
    d.stack("Where the wait hides", [("Name lookup","cache it",1,"Finding the address."),("Handshake","reuse, HTTP/3",2,"Opening and securing."),("Distance","copies nearby",3,"Travel time."),("Queueing","less load",4,"Buffers."),("Server time","faster code",5,"Doing work."),("Transfer","compress",6,"Sending bytes.")])
    d.cards("Cost of opening", [("TCP handshake","one round trip","Skipped when reused."),("TLS 1.3","one","Resume to save."),("TLS 1.2","two","Upgrade."),("Slow start","several","Warm connections help."),("Database login","one or more","Pooling.")])
    d.end("The weakest sets the pace", ["Improve the limit, not the rest","Say where you measured","Fix the largest part first"], "A new protocol cannot fix a slow server.")


run(build)
