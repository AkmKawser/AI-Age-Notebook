#!/usr/bin/env python3
"""Story animation for note 0.23, section 4: The concept in detail. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Three official names", [("Proxy","chosen by the client","You appoint an assistant to ask for you."),("Gateway","acts as the origin","Also called a reverse proxy."),("Load balancer","spreads tasks","A guard sends each customer to a short queue.")])
    d.cards("How a server is picked", [("Round robin","take turns","Good when requests cost about the same."),("Least connections","fewest open now","Good when some requests run long."),("Consistent hashing","same key, same server","Good for caches.")])
    d.cards("Two depths of balancing", [("Layer 4","fast, any protocol","It cannot see which page you asked for."),("Layer 7","reads the request","One address can serve many services.")], colour=ACCENT)
    d.cards("Bytes while they wait", [("Pass-through","holds almost nothing","One TCP talk from end to end."),("Terminating","two connections","Only this one can buffer the stream."),("Backpressure","memory is full","The proxy stops reading.")])
    d.end("Key idea", ["Connections at layer 4 for raw speed","Requests at layer 7 for control","A buffer only delays backpressure"], "A balancer does not make slow code fast.")


run(build)
