#!/usr/bin/env python3
"""Story animation for note 0.28, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Four official words", [("Latency","delay","How long before the answer starts."),("Round trip","there and back","Send and get the reply."),("Throughput","rate with no drops","Cars through a gate."),("QUIC","a transport name","Carries data over UDP.")])
    d.cards("Where the time comes from", [("Propagation","over distance","Light: about 200 km per ms."),("Transmission","bits onto the link","Bandwidth matters."),("Processing","at each device","Small but real."),("Queueing","when busy","Waiting in line.")])
    d.seq("Old opening, TCP and TLS", ("Client","Server"), [(0,"TCP hello","First trip starts."),(1,"TCP ready","One round trip gone."),(0,"TLS hello","Second trip."),(1,"TLS keys","Two round trips before data."),(0,"request","Third passes before the answer.")])
    d.chain("Head of line", [("HTTP/1.1","one at a time","The queue waits."),("HTTP/2","shared connection","One lost packet stalls all."),("HTTP/3 over QUIC","own streams","Only that stream waits.")])
    d.chain("Reuse pays", [("New connection","about 300 ms","At 100 ms round trip."),("Keep-alive","stays open","Setup paid once."),("Reused","about 100 ms","Two thirds saved.")])
    d.end("Key idea", ["Latency, throughput and loss differ","Cut round trips first","Keep connections warm"], "A speed test is not your app's speed.")


run(build)
