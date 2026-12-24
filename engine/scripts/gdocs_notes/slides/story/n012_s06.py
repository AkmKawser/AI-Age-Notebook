#!/usr/bin/env python3
"""Story animation for note 0.12, section 6: Where it fits in system design. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.cards("Levels of traffic decisions", [("Requirements","where are users?","Latency and availability."),("High level","two regions serve?","Replicas."),("Steering","which site?","DNS, anycast, balancer."),("Operations","tested?","Failover drills.")])
    d.chain("Data first", [("One data place","steering cannot help","Nowhere else to go."),("Read copy","cannot write","Not a full replacement."),("Real second region","data and capacity","Failover works.")])
    d.end("Decide before it happens", ["How long may you be down?","How much data may you lose?"], "Then test it.")


run(build)
