#!/usr/bin/env python3
"""Story animation for note 0.23, section 15: Origin and why it has this name. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Why these names", [("Proxy","acts for another","Like a stand-in at a meeting."),("Reverse","acts for servers","The direction is flipped."),("Buffer","softens a shock","As between railway wagons."),("Backpressure","pushes back","A word from pipes and fluids.")])
    d.timeline("How it grew", [("1981","TCP windows","Receivers can say slow down."),("1997","HTTP/1.1","Proxies and gateways are defined."),("2000","HAProxy","Willy Tarreau starts it."),("2004","nginx","Igor Sysoev releases it."),("2011","Bufferbloat","Big queues get a name."),("2016","Envoy","Lyft opens its proxy."),("2022","TCP refresh","RFC 9293.")])
    d.end("Before the balancer", ["One name, several addresses","It spread requests","It could not notice a dead server"], "Check dates in the sources before quoting.")


run(build)
