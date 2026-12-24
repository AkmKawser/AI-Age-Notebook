#!/usr/bin/env python3
"""Story animation for note 0.23, section 8: How the parts cooperate. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.seq("One request, step by step", ("Browser","Balancer"), [(0,"ask DNS, connect","DNS gives the balancer's address."),(0,"TLS request","The balancer ends the encryption."),(1,"pick pool and server","It reads host and path, then chooses."),(1,"forward with client IP","The server learns who really asked."),(1,"reply","It records the result and the time.")])
    d.stack("A big reply, a slow client", [("Server writes","as fast as it can",1,"The server pours out the report."),("Proxy reads","into its buffer",2,"The buffer starts to fill."),("Client is slow","small window",3,"The phone takes only a little."),("Buffer full","proxy stops reading",6,"The limit is reached."),("Server blocks","waits to write",6,"The server hears of slowness last.")])
    d.end("Backpressure walks backwards", ["From the slowest reader to the writer","Space opens in the same order","A stuck connection needs a timeout"], "Never trust a client header from strangers.")


run(build)
